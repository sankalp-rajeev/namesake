"""OFAC SDN name-collision check, so no fictional name matches a sanctioned individual.

Case generation fails until the name-key file below has been derived from the cached lists.

The raw lists (sdn.csv, alt.csv) are downloaded once to data/cache/ofac/ (git-ignored). A
derived file of normalised, order-insensitive name keys for every SDN *individual* (primary
names and aliases) is committed with a manifest, so the check is reproducible offline and in
CI. A generated name collides if its key equals an SDN key: same tokens after diacritic
stripping, case folding and transliteration-variant canonicalisation, in any order.
"""

from __future__ import annotations

import csv
import hashlib
import json
from datetime import date
from functools import cache
from pathlib import Path

from bench.config import ROOT
from bench.gen.names import canonical, tokens

SOURCES = {
    "sdn.csv": "https://www.treasury.gov/ofac/downloads/sdn.csv",
    "alt.csv": "https://www.treasury.gov/ofac/downloads/alt.csv",
}
CACHE_DIR = ROOT / "data" / "cache" / "ofac"
KEYS_PATH = ROOT / "data" / "sdn" / "sdn_individual_name_keys.txt"
MANIFEST_PATH = ROOT / "data" / "sdn" / "manifest.json"


def name_key(name: str) -> str:
    """Order-insensitive canonical key: 'HASSAN, Mohammed' == 'Muhammad Hassan'."""
    return " ".join(sorted(canonical(t) for t in tokens(name.replace(",", " ")) if len(t) > 1))


def derive(cache_dir: Path = CACHE_DIR, fetched: str | None = None) -> dict:
    """Build the committed key file + manifest from the cached raw CSVs."""
    sdn_path, alt_path = cache_dir / "sdn.csv", cache_dir / "alt.csv"
    individuals: dict[str, str] = {}
    with open(sdn_path, encoding="latin-1", newline="") as fh:
        for row in csv.reader(fh):
            if len(row) > 2 and row[2].strip().lower() == "individual":
                individuals[row[0].strip()] = row[1]
    names = list(individuals.values())
    n_alias = 0
    with open(alt_path, encoding="latin-1", newline="") as fh:
        for row in csv.reader(fh):
            if len(row) > 3 and row[0].strip() in individuals:
                names.append(row[3])
                n_alias += 1
    keys = sorted({k for k in (name_key(n) for n in names) if k})
    KEYS_PATH.parent.mkdir(parents=True, exist_ok=True)
    KEYS_PATH.write_text("\n".join(keys) + "\n", encoding="utf-8")
    manifest = {
        "sources": SOURCES,
        "fetched": fetched or date.today().isoformat(),
        "sha256": {f: hashlib.sha256((cache_dir / f).read_bytes()).hexdigest() for f in SOURCES},
        "individuals": len(individuals),
        "individual_aliases": n_alias,
        "name_keys": len(keys),
        "keys_sha256": hashlib.sha256(KEYS_PATH.read_bytes()).hexdigest(),
    }
    MANIFEST_PATH.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return manifest


@cache
def sdn_keys() -> frozenset[str]:
    if not KEYS_PATH.exists():
        raise FileNotFoundError(
            f"{KEYS_PATH} missing: download the OFAC lists to {CACHE_DIR} and run derive() (§5.7)"
        )
    return frozenset(KEYS_PATH.read_text(encoding="utf-8").split("\n")) - {""}


def collides(name: str) -> bool:
    return name_key(name) in sdn_keys()
