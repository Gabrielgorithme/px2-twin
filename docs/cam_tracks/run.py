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


def step_of(tag):
    tag = tag.split("@")[0]
    return mine(tag) if tag in SHAPES or tag[:1] == "t" and tag[1:].isdigit() else theirs(tag)


def foot_balls(tag, make):
    """Balls on the string post's foot: its peaks on the coarser meshes and the place CAM-FLOW's audit found; from 0.03 mm down only the
    three hottest places of the 0.035 mesh, or the deck passes the node cap (seven at 0.018: 468 000 nodes, not solved)."""
    d = json.loads((HERE / "fe.json").read_text(encoding="utf-8"))
    s, h = tag.split("@")
    if int(h) < 30:
        near = [q["at_part"] for q in d[f"{s}@35_own_fine2"]["peaks"] if 0.09 < q["at_part"][2] < 0.65 and np.hypot(q["at_part"][0] - POST[0], q["at_part"][1] - POST[1]) < 6.0]
        return run_fe.R._balls(near[:3], 0.18, int(h) / 1000)
    pk = [q["at_part"] for k, v in d.items() if k.startswith(s + "_own_") for q in v["peaks"]]
    near = [q for q in pk if 0.09 < q[2] < 0.65 and 3.9 < np.hypot(q[0] - POST[0], q[1] - POST[1]) < 6.0]
    P = near + [[*U(a, 4.12, POST), 0.42] for a in (241, 236, 246, 231, 251)]
    return run_fe.R._balls(P, 0.24, int(h) / 1000)[:7]


if __name__ == "__main__":
    what, tags = sys.argv[1], sys.argv[2:]
    if what == "clear":
        clear.step_of, clear.__file__ = step_of, str(HERE / "clear.py")
        surf = clear.surf

        def off_seat(step, h):
            """Without the string groove's lower side wall by the string post and that wall's edge (z 0.6, R4.5): the served eye rests on it, as on f4's R4.0."""
            P, T = surf(step, h)
            return P[~((np.abs(P[:, 2] - 0.5) < 0.102) & (np.hypot(P[:, 0] - POST[0], P[:, 1] - POST[1]) < 4.7))], T
        for t in tags:
            clear.surf = surf
            clear.main(t)
            clear.surf = off_seat
            clear.main(f"{t}@off its seat")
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
