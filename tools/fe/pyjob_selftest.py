"""tools/fe/pyjob_selftest.py: a tiny job that checks tools.fe.pyjob end to end (standard library only, seconds).

Reads one input file from the FE cache, writes its SHA-256 and the Python version into
<cache>/pyjob_selftest/out.json plus a second file in the same folder, the way a real study writes its station cache.

    python -m tools.fe.pyjob tools/fe/pyjob_selftest.py <tag> --peak-gb 0.1 --in <cache>/pyjob_selftest/in.txt \
        --out <cache>/pyjob_selftest/out
"""

from __future__ import annotations

import hashlib
import json
import os
import platform
import sys
from pathlib import Path


def main(tag: str) -> int:
    cache = Path(os.environ.get("PX2_FE_CACHE") or Path(__file__).resolve().parents[2] / "scratch" / "fe_cache")
    src = cache / "pyjob_selftest" / "in.txt"
    data = src.read_bytes()
    out = cache / "pyjob_selftest" / "out"
    out.mkdir(parents=True, exist_ok=True)
    (out / "out.json").write_text(json.dumps({"tag": tag, "in_sha256": hashlib.sha256(data).hexdigest(),
                                              "python": platform.python_version(), "pyjob": os.environ.get("PX2_PYJOB", "")}),
                                  encoding="utf-8", newline="\n")
    (out / "lines.txt").write_text("\n".join(f"{i} {tag}" for i in range(1000)) + "\n", encoding="utf-8", newline="\n")
    print(f"selftest {tag}: {len(data)} bytes in, wrote {out}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1] if len(sys.argv) > 1 else "t"))
