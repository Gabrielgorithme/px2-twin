"""STRING-RUB: each place on string_clearance's list for p2_sized, the cord as drawn against the CAD part's own section.

    python -m docs.string_rub.causes      -> docs/string_rub/results.json, causes.png   (about 3 min, the build warm)
"""
import json
import math
from importlib import import_module
from pathlib import Path

import numpy as np
import trimesh

from px2_twin.core.string_handover import teeth_seat
from px2_twin.twin.service import SERVICE

SC = import_module("px2_twin.web.3d.checks.string_clearance")  # "3d" is not an identifier
REPO, OUT = Path(__file__).resolve().parents[2], Path(__file__).resolve().parent
BUILD, MESH = "p2_sized", "px2_2027-01-01"
R_CABLE, R_STRING = 2.243 / 2, 1.895 / 2  # drawn radii (data/string_spec.json)
DISC = 10.621  # groove floor R9.5 + the bare cable's radius (docs/established/STR-MODEL.md)


class Cad:
    def __init__(self):
        self.sc = trimesh.load(REPO / f"data/meshes/{MESH}/px2.glb", force="scene")
        pm = json.loads((REPO / f"px2_twin/web/3d/twin/partmap_{MESH}.json").read_text(encoding="utf-8"))
        self.of = {n: (pid, np.linalg.inv(SC.pose_matrix(p["cad_pose"]))) for pid, p in pm["parts"].items() if p.get("animated") for n in p["nodes"]}
        self.t = {}

    def tri(self, n, poses):
        """Triangles of part n where the sample has it."""
        if n not in self.t:
            T, g = self.sc.graph[n]
            m = self.sc.geometry[g].copy()
            m.apply_transform(T)
            self.t[n] = SC.closed_mesh(m)[0]
        pid, ci = self.of[n]
        M = SC.pose_matrix(poses[pid]) @ ci
        return self.t[n] @ M[:3, :3].T + M[:3, 3]

    def deepest(self, n, s, sid, r, near=None):
        X = SC.densify(np.asarray(s["shapes"][sid]["points_B"], float), 0.2)
        t = self.tri(n, s["poses"])
        X = X[np.all((X > t.min((0, 1)) - 2) & (X < t.max((0, 1)) + 2), axis=1)]
        if not len(X):
            return None
        d, k, inside = SC.worst_depth(t, False, X, r)
        return round(float(d[k]), 3), X[k].round(2).tolist(), inside


def section(t, axis, at):
    m = trimesh.Trimesh(t.reshape(-1, 3), np.arange(3 * len(t)).reshape(-1, 3), process=False)
    return trimesh.intersections.mesh_plane(m, np.eye(3)[axis], np.eye(3)[axis] * at)


def main():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    C = Cad()
    SERVICE.warm(BUILD)
    raw = json.loads(SERVICE.timeline(BUILD, n=121))["samples"]
    view = json.loads(SERVICE.timeline(BUILD, n=241, ringdown=True, smooth=True))["samples"]
    res = {"label": "simulated poses on the CAD mesh", "mesh": MESH, "build": BUILD}
    row = lambda S, seg, n, sid, r: max((q for q in ((C.deepest(n, s, sid, r), i) for i, s in enumerate(S) if s["segment"] == seg and sid in s["shapes"]) if q[0]), key=lambda q: q[0][0], default=None)  # noqa: E731
    fig, ax = plt.subplots(1, 3, figsize=(15, 5), facecolor="white")

    # 1, slider tooth: the raw answer's string against the page's, same stage
    for nm, S in (("raw", raw), ("page", view)):
        for seg in ("close", "pull_away"):
            for n, sid in (("PlateSliderV3#1", "string_primary_left"), ("PlateSliderV3_M#1", "string_primary_right")):
                res[f"{nm}|{seg}|{n}"] = row(S, seg, n, sid, R_STRING)
    res["string_on_tooth_mm"] = teeth_seat().offset_mm
    s = raw[res["raw|close|PlateSliderV3#1"][1]]
    x = s["poses"]["carriage"]["origin_B"][0]
    v = min((q for q in view if q["segment"] == "close"), key=lambda q: abs(q["poses"]["carriage"]["origin_B"][0] - x))
    for a, b in section(C.tri("PlateSliderV3#1", s["poses"]), 1, 4.5):
        ax[0].plot([a[0] - x, b[0] - x], [a[2], b[2]], "k", lw=1.2)
    for q, c, lab in ((s, "tab:red", "raw answer"), (v, "tab:green", "what the 3D view plays")):
        p = q["shapes"]["string_primary_left"]["points_B"][0]
        ax[0].add_patch(plt.Circle((p[0] - q["poses"]["carriage"]["origin_B"][0], p[2]), R_STRING, color=c, alpha=0.6, label=lab))
    ax[0].set(xlim=(-7, 3), ylim=(20.5, 30.5), title="String on the slider's tooth, from the side")

    # 2, cable groove: the flats of the mesh against the true round
    s = view[20]
    cb, cam = s["shapes"]["cable_secondary_left"]["points_B"][-1], s["poses"]["cam_left"]["origin_B"]
    t = C.tri("LeftCam#1", s["poses"])
    u = np.array([cb[0] - cam[0], cb[1] - cam[1], 0.0])
    u /= np.linalg.norm(u)
    m = trimesh.Trimesh(t.reshape(-1, 3), np.arange(3 * len(t)).reshape(-1, 3), process=False)
    P = trimesh.intersections.mesh_plane(m, np.cross(u, [0, 0, 1]), cam)
    q = np.stack([P[..., 2], (P - cam) @ u], -1)
    keep = np.all((q[..., 1] > 8) & (q[..., 1] < 13.5) & (abs(q[..., 0] - 21.3) < 2.6), axis=1)
    for a, b in q[keep]:
        ax[1].plot([a[0], b[0]], [a[1], b[1]], "k", lw=1.2)
    zc, rc = 21.3, 9.5 + 1.5  # groove round: R1.5 about its own centre
    flat = [e for e in q[keep] if np.all(abs(np.hypot(e[:, 0] - zc, e[:, 1] - rc) - 1.5) < 0.01) and np.all(e[:, 1] < rc)]
    res["groove_flat_proud_mm"] = round(max(1.5 - math.hypot(*((a + b) / 2 - (zc, rc))) for a, b in flat), 4)
    ax[1].add_patch(plt.Circle((cb[2], DISC), R_CABLE, color="tab:green", alpha=0.6, label="cable, lying on the floor"))
    ax[1].set(xlim=(18.6, 24), ylim=(8.4, 13.8), title="Cable in the cam's groove, cut across")

    # 3, cable past brace
    for i, s in enumerate(view):
        if s["phase"] in ("launch", "after_shot"):
            T, c = s["shapes"]["cable_secondary_left"]["points_B"][-1], s["poses"]["cam_left"]["origin_B"]
            res["cable_end_off_disc_mm"] = max(res.get("cable_end_off_disc_mm", 0.0), round(abs(math.dist(T[:2], c[:2]) - DISC), 4))
    i = min((i for i, s in enumerate(view) if s["phase"] == "after_shot"), key=lambda i: view[i]["scalars"]["beta_mm"]["value"])
    s, c = view[i], view[i]["poses"]["cam_left"]["origin_B"]
    a, T = s["shapes"]["cable_secondary_left"]["points_B"]
    old = view[20]["shapes"]["cable_secondary_left"]["points_B"][-1]
    res["cable_end_moved_mm"] = round(math.dist(old, T), 3)
    o = json.loads(json.dumps(s))
    o["shapes"]["cable_secondary_left"]["points_B"][-1] = old
    res["cable_in_cam_after_shot_mm"] = {"old": C.deepest("LeftCam#1", o, "cable_secondary_left", R_CABLE), "new": C.deepest("LeftCam#1", s, "cable_secondary_left", R_CABLE)}
    for p, q in section(C.tri("LeftCam#1", s["poses"]), 2, 21.29):
        ax[2].plot([p[0], q[0]], [p[1], q[1]], "k", lw=1.0)
    for e, col, lab in ((old, "tab:red", "before: end kept from rest"), (T, "tab:green", "now: follows the cam")):
        d = np.subtract(e[:2], a[:2])
        n = np.array([-d[1], d[0]]) / np.hypot(*d) * R_CABLE
        ax[2].fill(*np.array([a[:2] + n, e[:2] + n, e[:2] - n, a[:2] - n]).T, color=col, alpha=0.5, label=lab)
    ax[2].set(xlim=(T[0] - 9, T[0] + 7), ylim=(T[1] - 9, T[1] + 7), title="Cable at the left cam just after the shot, from above")

    # also on the page's answer: the nut at release, the bolt guide in the ring-down
    for seg, n in (("trigger_pull", "NutV2#1"), ("release", "NutV2#1"), ("launch", "NutV2#1")):
        res[f"page|{seg}|{n}"] = row(view, seg, n, "string_primary_left", R_STRING)
    for z in ax:
        z.set_aspect("equal")
        z.legend(loc="upper right", fontsize=9)
        z.set_xlabel("mm")
    fig.tight_layout()
    fig.savefig(OUT / "causes.png", dpi=90)
    (OUT / "results.json").write_text(json.dumps(res, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(res, indent=1, default=float))


if __name__ == "__main__":
    main()
