"""The cost ledger (NFR-1, FM-5): every paid call is reserved before and recorded after.

- A call is refused (``BudgetExceeded``) if spent + in-flight reservations + this call's
  worst-case cost would pass the bucket cap. Worst case = estimated input tokens plus the
  model's maximum output tokens, at the configured prices, so the cap can't be passed.
- A model without configured prices is refused (``UnpricedModel``).
- One process at a time holds the ledger (exclusive ``flock``), so in-memory reservations
  are complete; a second process gets ``LedgerBusy``.
- Totals are recomputed from the JSONL file on open, so they survive restarts.
"""

from __future__ import annotations

import fcntl
import json
import math
import os
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path

from bench.config import ModelSpec

# Provider maximum output (thinking included) used when a model sets no max_output_tokens.
PROVIDER_MAX_OUTPUT = {"vertex": 65_536, "deepseek": 393_216, "fake": 4_096}
CHARS_PER_TOKEN_LOWER_BOUND = 2  # conservative input-token estimate for reservations


class BudgetExceeded(RuntimeError):
    pass


class UnpricedModel(RuntimeError):
    pass


class LedgerBusy(RuntimeError):
    pass


@dataclass
class Reservation:
    id: int
    spec: ModelSpec
    amount: float
    open: bool = True


def cost_usd(spec: ModelSpec, input_tokens: int, output_tokens: int) -> float:
    if spec.price_in is None or spec.price_out is None:
        raise UnpricedModel(f"{spec.key}: price_in/price_out not configured")
    return input_tokens * spec.price_in / 1e6 + output_tokens * spec.price_out / 1e6


def estimate_input_tokens(*texts: str) -> int:
    return math.ceil(sum(len(t) for t in texts) / CHARS_PER_TOKEN_LOWER_BOUND)


def max_output_tokens(spec: ModelSpec) -> int:
    return spec.max_output_tokens or PROVIDER_MAX_OUTPUT[spec.provider]


class Ledger:
    def __init__(self, path: Path | str, caps: dict[str, float]):
        self.path = Path(path)
        self.caps = dict(caps)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._lock_fh = open(self.path.with_suffix(self.path.suffix + ".lock"), "w")  # noqa: SIM115
        try:
            fcntl.flock(self._lock_fh, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as exc:
            self._lock_fh.close()
            raise LedgerBusy(f"another process holds {self.path}") from exc
        self._spent: dict[str, float] = {b: 0.0 for b in self.caps}
        if self.path.exists():
            for line in self.path.read_text().splitlines():
                if line.strip():
                    row = json.loads(line)
                    self._spent[row["bucket"]] = (
                        self._spent.get(row["bucket"], 0.0) + row["cost_usd"]
                    )
        self._reserved: dict[str, float] = {b: 0.0 for b in self.caps}
        self._next_id = 0
        self._fh = open(self.path, "a", encoding="utf-8")  # noqa: SIM115

    # -- queries
    def spent(self, bucket: str) -> float:
        return self._spent.get(bucket, 0.0)

    def reserved(self, bucket: str) -> float:
        return self._reserved.get(bucket, 0.0)

    def totals(self) -> dict[str, float]:
        return dict(self._spent)

    # -- reserve / record
    def reserve(self, spec: ModelSpec, est_input_tokens: int, max_out: int) -> Reservation:
        amount = cost_usd(spec, est_input_tokens, max_out)  # raises UnpricedModel
        if spec.bucket not in self.caps:
            raise BudgetExceeded(f"{spec.key}: bucket {spec.bucket!r} has no cap configured")
        cap = self.caps[spec.bucket]
        committed = self._spent[spec.bucket] + self._reserved[spec.bucket]
        if committed + amount > cap:
            raise BudgetExceeded(
                f"{spec.bucket}: spent ${self._spent[spec.bucket]:.4f} + in flight "
                f"${self._reserved[spec.bucket]:.4f} + this call up to ${amount:.4f} "
                f"would pass the ${cap:.2f} cap"
            )
        self._reserved[spec.bucket] += amount
        self._next_id += 1
        return Reservation(self._next_id, spec, amount)

    def release(self, res: Reservation) -> None:
        if res.open:
            self._reserved[res.spec.bucket] -= res.amount
            res.open = False

    def record(
        self,
        res: Reservation,
        input_tokens: int,
        output_tokens: int,
        *,
        purpose: str,
        ref: str | None = None,
        error: str | None = None,
        charge_reservation: bool = False,
        usage: dict | None = None,
    ) -> float:
        """Close a reservation and append one ledger row. Returns the cost charged.

        ``charge_reservation`` charges the full reserved amount (used when the provider may
        have billed but returned no usage, e.g. a client-side timeout).
        """
        if not res.open:
            raise RuntimeError("reservation already closed")
        cost = res.amount if charge_reservation else cost_usd(res.spec, input_tokens, output_tokens)
        # Should be impossible (the request limit equals the reservation); if it happens the
        # row is flagged and the bucket total still includes it, so later reserves refuse.
        over = cost > res.amount + 1e-12
        self.release(res)
        self._spent[res.spec.bucket] = self._spent.get(res.spec.bucket, 0.0) + cost
        row = {
            "ts": datetime.now(UTC).isoformat(timespec="seconds"),
            "model_key": res.spec.key,
            "model_id": res.spec.model_id,
            "bucket": res.spec.bucket,
            "purpose": purpose,
            "ref": ref,
            "input_tokens": input_tokens,
            "output_tokens": output_tokens,
            "cost_usd": round(cost, 8),
            "estimated": charge_reservation,
            "over_reservation": over,
            "usage": usage,
            "error": error,
        }
        self._fh.write(json.dumps(row) + "\n")
        self._fh.flush()
        os.fsync(self._fh.fileno())
        return cost

    def close(self) -> None:
        self._fh.close()
        fcntl.flock(self._lock_fh, fcntl.LOCK_UN)
        self._lock_fh.close()

    def __enter__(self) -> Ledger:
        return self

    def __exit__(self, *exc) -> None:
        self.close()
