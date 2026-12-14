"""FE-1212 session 4 (coordinator 17:53): screen the cam skin variants on ONE mesh each (pass-1 density), then converge
only the best one with run_cam1212.py.

The mesh is run_cam1212's pass-1 rule: its fields plus balls h 2*HP (0.06 mm) r R_BALL, here at b's pass-0 spot maxima
(cam1212.json), so every variant gets the same refinement. Each variant prints its spots and the top maxima in the
whole part with their locations, to sort maxima on a sharp edge (not quotable) from maxima on a real surface.

  PX2_CAM_VARIANT=web2 python docs/fe/fe1212/cam1212_screen.py      (and floor03, open, ...)
Results go to docs/fe/fe1212/cam1212_screen.json, one entry per variant. About 4 GB and 5 min each: one at a time.
"""

from __future__ import annotations

import gc
import json
import os
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

import numpy as np  # noqa: E402

from docs.fe.fe1212 import run_cam1212 as R  # noqa: E402
from tools import fe  # noqa: E402

OUT = Path(__file__).resolve().parent / "cam1212_screen.json"
HERE = Path(__file__).resolve().parent


def top_maxima(f, n: int = 8, sep_mm: float = 0.6) -> list[dict]:
    """The n highest von Mises nodes at least sep_mm apart (part frame)."""
    vm = f["vm"]
    X = R.B_to_part(f["nodes"])
    order = np.argsort(vm)[::-1][:20000]
    out: list[dict] = []
    for j in order:
        if all(np.linalg.norm(X[j] - np.array(o["at_part"])) > sep_mm for o in out):
            r = float(np.hypot(X[j, 0], X[j, 1]))
            out.append(dict(vm_MPa=round(float(vm[j]), 1), at_part=[round(float(v), 3) for v in X[j]],
                            r_mm=round(r, 3), polar_deg=round(float(np.degrees(np.arctan2(X[j, 1], X[j, 0]))), 1)))
            if len(out) >= n:
                break
    return out


def main() -> None:
    var = R.CAM_VARIANT or (Path(R.CAM_STEP).stem if R.CAM_STEP else "b")
    b = json.loads((HERE / "cam1212.json").read_text(encoding="utf-8"))
    b = b.get("E35", b)
    lc = R.load_case("E35")
    balls = [dict(at=v["at_B"], r=R.R_BALL, h=2 * R.HP) for v in b["spots_pass0"].values()]
    c, tf = R.make(f"fe1212_cam1212_screen_E35_{var}", lc, balls)
    r = fe.solve(c, where="local", timeout_s=1800)
    s = R.spots(r)
    f = r.fields()
    top = top_maxima(f)
    del f
    gc.collect()
    res = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
    res[var] = dict(key=r["key"], n_nodes=r["n_nodes"], mem_GB=r["mem_GB"], spots=s,
                    margins={k: round(R.SY / v["vm_MPa"], 3) for k, v in s.items()}, top_maxima=top,
                    label="simulated, one mesh (screening, not converged)")
    OUT.write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(f"[{var}] {r['key']} nodes {r['n_nodes']} mem {r['mem_GB']:.2f} GB: "
          + ", ".join(f"{k} {v['vm_MPa']}" for k, v in s.items()), flush=True)
    for t in top:
        print(f"[{var}]   max {t['vm_MPa']} at part {t['at_part']} r {t['r_mm']} polar {t['polar_deg']}", flush=True)


if __name__ == "__main__":
    os.environ.setdefault("PYTHONUNBUFFERED", "1")
    main()
