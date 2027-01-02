"""CAD-RESYNC-BAR: least distance from the saved bar to every other part over the twin's whole cycle, on the new mesh set (stop block with its lip). Method: docs/tens_topo/whole/gaps.py; the faces the mount is held by are left out.

    python docs/cad/CAD-RESYNC-BAR/gaps.py      -> gaps.json. Simulated motion, twin meshes. The drawn cable's own check is px2_twin/web/3d/checks/knob_cable.py"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(REPO))
from docs.tens_topo import build as B  # noqa: E402
from docs.tens_topo import check as C  # noqa: E402
from docs.tens_topo import fit as F  # noqa: E402
from docs.tens_topo import judge as J  # noqa: E402
from docs.tens_topo import room as R  # noqa: E402

R.SET = "px2_2027-01-02"
J.SHAPES["saved"] = (HERE / "steps/Tensioner.step").relative_to(REPO).as_posix()


def main():
    bar, old = F.surface("saved", 0.8)[0], B.STEP
    B.STEP = B.HERE / "whole/step"
    try:
        mount = C.surface("keep_mount")
    finally:
        B.STEP = old
    out = {}
    for n, moves, x in C.parts_near():
        if not moves:
            x = x[C.signed(mount, x) > 0.35]
        if len(x) and (d := C.signed(bar, x)).min() < 3:
            out[n] = dict(moves=moves, mm=round(float(d.min()), 2), at=x[d.argmin()].round(1).tolist())
    out = dict(sorted(out.items(), key=lambda q: q[1]["mm"]))
    (HERE / "gaps.json").write_text(json.dumps(dict(label="simulated motion, twin meshes; mm; negative: inside", mesh_set=R.SET, gaps=out), indent=1) + "\n", encoding="utf-8", newline="\n")
    for n, v in out.items():
        print(n, v)


if __name__ == "__main__":
    main()
