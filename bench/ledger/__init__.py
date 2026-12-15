"""The cost ledger, a hard spending cap: every paid call is reserved before and recorded after.

- A call is refused (``BudgetExceeded``) if spent + in-flight reservations + this call's
  worst-case cost would pass the bucket cap. Worst case = estimated input tokens plus the
  model's maximum output tokens, at the configured prices, so the cap can't be passed.
- A model without configured prices is refused (``UnpricedModel``).
- One process at a time holds the ledger (exclusive ``flock``), and a second process
  gets ``LedgerBusy``.
- Nonzero holds survive process death. Unsettled attempts count at worst case on restart.
"""

from __future__ import annotations

import fcntl
import json
import math
import os
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

from bench.config import ModelSpec

# Provider maximum output (thinking included) used when a model sets no max_output_tokens.
PROVIDER_MAX_OUTPUT = {"vertex": 65_536, "deepseek": 393_216, "fake": 4_096}


class BudgetExceeded(RuntimeError):
    pass


class UnpricedModel(RuntimeError):
    pass


class LedgerBusy(RuntimeError):
    pass


@dataclass
class Reservation:
    id: str
    spec: ModelSpec
    amount: float
    open: bool = True


def cost_usd(spec: ModelSpec, input_tokens: int, output_tokens: int) -> float:
    if any(p is None or not math.isfinite(p) or p < 0 for p in (spec.price_in, spec.price_out)):
        raise UnpricedModel(f"{spec.key}: price_in/price_out not configured")
    return input_tokens * spec.price_in / 1e6 + output_tokens * spec.price_out / 1e6


def estimate_input_tokens(*texts: str) -> int:
    # Include UTF-8 bytes, even for non-ASCII names, and room for message framing.
    return sum(len(t.encode("utf-8")) for t in texts) + 128


def max_output_tokens(spec: ModelSpec) -> int:
    return spec.max_output_tokens or PROVIDER_MAX_OUTPUT[spec.provider]


class Ledger:
    def __init__(self, path: Path | str, caps: dict[str, float]):
        self.path = Path(path)
        self.caps = dict(caps)
        if any(not math.isfinite(cap) or cap < 0 for cap in caps.values()):
            raise ValueError("invalid ledger cap")
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._lock_fh = open(self.path.with_suffix(self.path.suffix + ".lock"), "w")  # noqa: SIM115
        try:
            fcntl.flock(self._lock_fh, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as exc:
            self._lock_fh.close()
            raise LedgerBusy(f"another process holds {self.path}") from exc
        self._spent: dict[str, float] = {b: 0.0 for b in self.caps}
        self._pending_path = self.path.with_suffix(self.path.suffix + ".pending")
        self._pending = (
            json.loads(self._pending_path.read_text()) if self._pending_path.exists() else {}
        )
        recovered = bool(self._pending)
        if self.path.exists():
            for line in self.path.read_text().splitlines():
                if line.strip():
                    row = json.loads(line)
                    # A crash after the ledger fsync but before clearing the hold.
                    self._pending.pop(row.get("reservation_id"), None)
                    self._spent[row["bucket"]] = (
                        self._spent.get(row["bucket"], 0.0) + row["cost_usd"]
                    )
        self._reserved: dict[str, float] = {b: 0.0 for b in self.caps}
        self._fh = open(self.path, "a", encoding="utf-8")  # noqa: SIM115

        if recovered:
            for row in self._pending.values():
                self._spent[row["bucket"]] += row["cost_usd"]
                self._write_row(row)
            self._pending.clear()
            self._save_pending()

    def _save_pending(self) -> None:
        # Only the process holding the ledger lock can replace this snapshot.
        tmp = self._pending_path.with_suffix(".pending.tmp")
        with tmp.open("w", encoding="utf-8") as f:
            json.dump(self._pending, f)
            f.flush()
            os.fsync(f.fileno())
        tmp.replace(self._pending_path)

    def _write_row(self, row: dict) -> None:
        self._fh.write(json.dumps(row) + "\n")
        self._fh.flush()
        os.fsync(self._fh.fileno())

    # -- queries
    def spent(self, bucket: str) -> float:
        return self._spent.get(bucket, 0.0)

    def reserved(self, bucket: str) -> float:
        return self._reserved.get(bucket, 0.0)

    def totals(self) -> dict[str, float]:
        return dict(self._spent)

    # -- reserve / record
    def reserve(
        self,
        spec: ModelSpec,
        est_input_tokens: int,
        max_out: int,
        *,
        purpose: str = "contestant",
        ref: str | None = None,
    ) -> Reservation:
        if est_input_tokens < 0 or max_out <= 0:
            raise ValueError("invalid reservation token limit")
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
        res = Reservation(uuid4().hex, spec, amount)
        if amount:
            self._pending[res.id] = {
                "reservation_id": res.id,
                "ts": datetime.now(UTC).isoformat(timespec="seconds"),
                "model_key": spec.key,
                "model_id": spec.model_id,
                "bucket": spec.bucket,
                "purpose": purpose,
                "ref": ref,
                "input_tokens": 0,
                "output_tokens": 0,
                "cost_usd": amount,
                "estimated": True,
                "over_reservation": False,
                "usage": None,
                "error": "interrupted in flight",
            }
            self._save_pending()
        return res

    def release(self, res: Reservation) -> None:
        if res.open:
            self._reserved[res.spec.bucket] -= res.amount
            res.open = False
            if self._pending.pop(res.id, None) is not None:
                self._save_pending()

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
        self._spent[res.spec.bucket] = self._spent.get(res.spec.bucket, 0.0) + cost
        row = {
            "reservation_id": res.id,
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
        self._write_row(row)
        self.release(res)
        return cost

    def close(self) -> None:
        self._fh.close()
        fcntl.flock(self._lock_fh, fcntl.LOCK_UN)
        self._lock_fh.close()

    def __enter__(self) -> Ledger:
        return self

    def __exit__(self, *exc) -> None:
        self.close()
