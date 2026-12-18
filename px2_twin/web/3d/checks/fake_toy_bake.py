"""TOY-PLAY-FIX test stand-in for the toy pack bake child (px2_twin.api.toy_bake, PX2_TOY_BAKE_CHILD).

The real lever bake takes about 14 min of pure Python; the tests need the same shape in seconds: a CPU-bound process
(busy loop, one core, like the real bake) of FAKE_BAKE_S seconds that then writes a real, servable lever pack
(FAKE_BAKE_SRC, a pack the real bake wrote; FAKE_BAKE_SRCS, a JSON map part -> pack, overrides it per part) to
the path the server named, atomically as toy_pack.get_pack does.
Each start appends one line to FAKE_BAKE_COUNT, so a test can count the bakes.

    python fake_toy_bake.py <build> <part> <pack path>
"""

from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path


def main(argv: list[str]) -> int:
    build, part, out = argv[0], argv[1], Path(argv[2])
    count = os.environ.get("FAKE_BAKE_COUNT")
    if count:
        with open(count, "a", encoding="utf-8", newline="\n") as f:
            f.write(f"{build} {part} {os.getpid()} {time.time():.3f}\n")
    t_end = time.perf_counter() + float(os.environ.get("FAKE_BAKE_S", "10"))
    x = 0
    while time.perf_counter() < t_end:  # one core busy, as the real bake keeps it
        for i in range(20000):
            x = (x * 31 + i) % 1000003
    srcs = json.loads(os.environ.get("FAKE_BAKE_SRCS", "{}"))
    data = Path(srcs.get(part) or os.environ["FAKE_BAKE_SRC"]).read_bytes()
    tmp = out.with_suffix(f".{os.getpid()}.tmp")
    tmp.write_bytes(data)
    tmp.replace(out)
    print(f"fake bake {build} {part}: {len(data)} bytes to {out.name}", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
