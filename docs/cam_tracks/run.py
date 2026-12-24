"""CAM-TRACKS: CAM-DRYPROOF's own checks and solves on the shapes of shape.py, as docs/cam_flow/run.py does (files written here).

  python -m docs.cam_tracks.run clear|price t1 ...
  python -m docs.cam_tracks.run fe scr|mid|fine|fine2|ep own|dry|shot t1 ...
A tag "t1@35" is t1 with every fine ball on the string post's foot blend, elements 0.035 mm there (level fine2).
"""
import json
import sys
from pathlib import Path

import numpy as np

from docs.cam_dryproof import clear, price, run_fe
from docs.cam_dryproof.shapes import POST
from docs.cam_flow.run import step_of as theirs
from docs.cam_flow.shape import U
from docs.cam_tracks.shape import SHAPES, step_of as mine

HERE = Path(__file__).resolve().parent
FOOT = {}                                                               # tag: places on the foot blend, from its own screen


def step_of(tag):
    tag = tag.split("@")[0]
    return mine(tag) if tag in SHAPES or tag[:1] == "t" and tag[1:].isdigit() else theirs(tag)


def foot_balls(tag, make):
    """The foot's round: from 200 to 332 deg about the post every 0.25 mm of arc would be too many; the hottest place of the mid mesh and its neighbours."""
    d = json.loads((HERE / "fe.json").read_text(encoding="utf-8"))
    s, h = tag.split("@")
    pk = [q["at_part"] for k, v in d.items() if k.startswith(s + "_own_") for q in v["peaks"]]
    near = [q for q in pk if 0.09 < q[2] < 0.65 and 3.9 < np.hypot(q[0] - POST[0], q[1] - POST[1]) < 6.0]
    P = near + [[*U(a, 4.12, POST), 0.42] for a in FOOT.get(s, (241, 236, 246, 231, 251))]
    return run_fe.R._balls(P, 0.24, int(h) / 1000)[:7]


if __name__ == "__main__":
    what, tags = sys.argv[1], sys.argv[2:]
    if what == "clear":
        clear.step_of, clear.__file__ = step_of, str(HERE / "clear.py")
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
        make = run_fe.R.make
        for t in tags[2:]:
            run_fe.R.make = make
            if "@" in t:
                run_fe.SAME[t] = t.split("@")[0]
                run_fe.R.make = lambda name, src, lc, h, balls, t=t: make(name.replace("@", "_foot"), src, lc, h, foot_balls(t, make))
            run_fe.solve(tags[0], tags[1], t)
