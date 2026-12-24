"""CAM-FEET geometry checks of a shape: every cutter pass on the cable side against the finished solid (metal inside the tool must be 0), limbs and frame
(nothing reaches further out than the old cam, docs/cam_flow/checks.swept), inside corners of the shape and of its mirror (docs/cam_tracks/tracks.mirror).
  python -m docs.cam_feet.checks c1     -> checks.json"""
import json
import sys
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

from docs.cam_dryproof.clear import surf
from docs.cam_feet.shape import SHAPES, Z_FLOOR, _hub_axis, at, step_of
from docs.cam_flow import checks, passes
from docs.cam_flow.shape import H1, U
from docs.cam_tracks import shape as T, tracks


def ball(X, P, r, up=0.0):
    """Deepest surface point inside a ball mill of radius r (tip on the floor z -0.6 or `up` nearer the cable side, shank toward -z) moved along P."""
    rho = cKDTree(P).query(X[:, :2])[0]
    d = r - np.hypot(rho, np.maximum(X[:, 2] - (Z_FLOOR - up - r), 0))
    return dict(mm=round(float(d.max()), 3), at=X[int(d.argmax())].round(2).tolist())


def cutters(tag):
    s, X = SHAPES[tag], surf(step_of(tag), 0.12)[0]
    run = lambda *q: np.vstack([np.linspace(a, b, 600) for a, b in zip(q, q[1:])])  # noqa: E731
    P = T.paths(T.SHAPES["t5"])["cable"]
    a = s["hub_start"]
    b = 2 * T.CABLE_PULL - s["head_end"] + 5.0                            # comes in from outside, square to the post, beside the left leg
    post = passes.points([("line", U(b, 24.0, H1), U(b, P[2][2], H1)), ("arc", H1, P[2][2], b, s["head_end"] - 360.0)])[0]
    hub = passes.points([("line", tuple(np.add(U(a, 12.5), (-14.0, -2.0))), U(a, 12.5)), ("arc", (0.0, 0.0), 12.5, a, P[4][4]), *P[5:]])[0]
    c, d, n = np.array(H1), np.array(U(T.CABLE_PULL)), np.array(U(T.CABLE_PULL + 90))
    A, e, m = _hub_axis()
    R, r = s["hub_r"], 2.5                                                # the R5 hollow by parallel passes of a d 5 ball: a d 10 one would hit the post
    hollow = [ball(X, run(A - 5 * e + (R - r) * np.sin(w) * m, A + 17 * e + (R - r) * np.sin(w) * m), r, (R - r) * (1 - np.cos(w))) for w in np.radians(np.arange(0, 91, 6))]
    t = c + s["tip_at"] * d
    return {"groove cutter D6: in from the left, round the post, back out": passes.bites(X, post, -1),
            "groove cutter D6: in from the left, round the hub, out as t5": passes.bites(X, hub, -1),
            f"ball mill R2.5 in 16 parallel passes on the hub's R{R:g} hollow": max(hollow, key=lambda q: q["mm"]),
            f"ball mill R{s['post_r']:g} along the right leg": ball(X, run(at("right", s["post_t"], 0), at("right", 7.0, 0)), s["post_r"]),
            f"ball mill R{s['post_r']:g} along the left leg": ball(X, run(at("left", s["post_t"], 0), at("left", 9.0, 0)), s["post_r"]),
            "ball mill R1.5 along the right leg": ball(X, run(at("right", 1.2, 0), at("right", 8.0, 0)), 1.5),
            "ball mill R1.5 along the left leg": ball(X, run(at("left", 1.2, 0), at("left", 9.0, 0)), 1.5),
            f"ball mill R{s['tip_r']:g} across the post's tip": ball(X, run(t - 1.0 * n, t + 1.0 * n), s["tip_r"])}


if __name__ == "__main__":
    f = Path(__file__).with_name("checks.json")
    res = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
    tracks.step_of = step_of
    for t in sys.argv[1:]:
        res[t] = dict(label="geometry")
        for k, g in (("cutters", lambda: cutters(t)), ("mirror", lambda: tracks.mirror(t)), ("swept", lambda: checks.swept(step_of(t)))):
            res[t][k] = g()
            print(k, json.dumps(res[t][k], indent=0)[:2600], flush=True)
            f.write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8", newline="\n")
