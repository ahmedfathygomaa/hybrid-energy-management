"""Check that the data file and checkpoints are present and match SHA256SUMS.

Usage:  python scripts/verify_files.py
Files are only hashed; no checkpoint is loaded and no data value is read.
"""
import hashlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OPTIONAL = {"checkpoint_phase7_tekrar.pt"}


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while block := f.read(1 << 22):
            h.update(block)
    return h.hexdigest()


ok = True
for line in (ROOT / "SHA256SUMS").read_text().splitlines():
    digest, name = line.split(maxsplit=1)
    path = ROOT / name
    if not path.exists():
        state = "missing (optional)" if name in OPTIONAL else "MISSING"
    else:
        state = "ok" if sha256(path) == digest else "HASH MISMATCH"
    ok &= state in ("ok", "missing (optional)")
    print(f"{name:35s} {state}")
sys.exit(0 if ok else 1)
