"""CAM-FLOW: CAM-DRYPROOF's own checks and solves, unchanged, on the shapes of shape.py (files written here, not there).

  python -m docs.cam_flow.run cutter|clear|price f1 ...
  python -m docs.cam_flow.run fe scr|mid|fine|fine2|ep own|dry|shot f1 ...
"""
import json
import sys
from pathlib import Path

from docs.cam_dryproof import clear, cutter, price, run_fe
from docs.cam_flow.shape import SHAPES, step_of as mine

HERE = Path(__file__).resolve().parent
_theirs = cutter.step_of


def step_of(tag):
    return mine(tag) if tag in SHAPES or tag == "base" else _theirs(tag)


if __name__ == "__main__":
    what, tags = sys.argv[1], sys.argv[2:]
    if what == "cutter":
        f = HERE / "cutter.json"
        res = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
        for t in tags:
            m = cutter.mesh_of(step_of(t), 0.4)
            res[t] = {}
            for k, lead in (("string post", (True, True)), ("cable post", (False, True))):      # as for d13: that leg's run-out is a slot from the cable side
                res[t][k] = dict(cutter.room(m, cutter.POSTS[k], lead), head_3D=cutter.bite(m, cutter.POSTS[k], lead))
                print(t, k, json.dumps(res[t][k]), flush=True)
        res["label"] = "geometry; his cutter D6 R1.5 shank 2.7, head 3.0 mm thick"
        f.write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8", newline="\n")
    elif what == "clear":
        clear.step_of, clear.__file__ = step_of, str(HERE / "clear.py")            # its json goes beside its file name
        for t in tags:
            clear.main(t)
    elif what == "price":
        price.step_of, price.OUT = step_of, HERE / "price.json"
        sys.argv = ["price", *tags]
        price.main()
    elif what == "fe":
        run_fe.step_of = run_fe.R.step_of = step_of
        run_fe.HERE, run_fe.OUT, run_fe.CKPT = HERE, HERE / "fe.json", HERE / "fe_ckpt.json"
        solve, run_fe.MAX_NODES, run_fe.wait_for_memory = run_fe.fe.checkpoint_solve, 250_000, lambda gb: None       # solved on Winder
        run_fe.fe.checkpoint_solve = lambda *a, **k: solve(*a, **dict(k, where="winder"))
        for t in tags[2:]:
            run_fe.solve(tags[0], tags[1], t)
