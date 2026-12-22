"""STRING-PATH-REAL: one picture, three places (CAD section, drawn line, real cord). Reads results.json's payload keys.

    python -m docs.string_path_real.picture      -> docs/string_path_real/places.png
"""
import json
import math

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import trimesh

from docs.string_path_real.measure import BUILD, OUT, R_BARE, R_DISC, R_EYE, R_SERVED, SC, Parts
from px2_twin.twin.service import SERVICE

RED, BLUE = "#c0392b", "#1f5fa8"


def section(P, n, z, poses=None, normal=(0, 0, 1), origin=None):
    m = trimesh.Trimesh(**trimesh.triangles.to_kwargs(P.tri(n)))
    if poses is not None and n in P.of:
        pid, ci = P.of[n]
        m.apply_transform(SC.pose_matrix(poses[pid]) @ ci)
    s = m.section(normal, origin if origin is not None else (0, 0, z))
    return s.discrete if s is not None else []


def band(ax, xy, r, c, label):
    """The cord as wide as it is: centreline and both edges."""
    xy = np.asarray(xy, float)
    t = np.gradient(xy, axis=0)
    nrm = np.c_[-t[:, 1], t[:, 0]] / np.linalg.norm(t, axis=1)[:, None]
    ax.fill(*np.vstack([xy + r * nrm, (xy - r * nrm)[::-1]]).T, color=c, alpha=0.25, lw=0)
    ax.plot(*xy.T, color=c, lw=1.6, label=label)


def main():
    P = Parts()
    SERVICE.warm(BUILD)
    raw, vw = (json.loads(SERVICE.timeline(BUILD, n=241, **k))["samples"] for k in ({}, dict(ringdown=True, smooth=True)))
    fig, ax = plt.subplots(1, 3, figsize=(15, 5.4), dpi=110)
    # knob: vertical cut along the cable
    s = raw[60]
    a, T = (np.array(q, float) for q in s["shapes"]["cable_secondary_left"]["points_B"])
    u = (T - a)[:2] / np.linalg.norm((T - a)[:2])
    nrm = (-u[1], u[0], 0)
    for n, c in (("CableKnob#1", "0.55"), ("M6x16 Countersunk#1", "0.2")):
        for q in section(P, n, 0, normal=nrm, origin=(*a[:2], 0)):
            ax[0].plot((q[:, :2] - a[:2]) @ u, q[:, 2], color=c, lw=1.2)
    ln = np.c_[np.linspace(0, 20, 50), np.full(50, a[2])]
    band(ax[0], ln, R_BARE, RED, "line in the timeline answer (starts at the knob centre)")
    for sg in (1, -1):
        w = np.linspace(0, 2 * math.pi, 60)
        ax[0].fill(sg * (6 + R_EYE) + R_EYE * np.cos(w), 20 + R_EYE * np.sin(w), color=BLUE, alpha=0.35, lw=0,
                   label="real cable eye in the knob groove (the viewer draws this)" if sg == 1 else None)
    ax[0].set(xlim=(-10, 20), ylim=(10, 27), title="Cable knob, cut along the cable")
    # tooth, plan, same sample
    i = 133
    z = 25.5
    for q in section(P, "PlateSliderV3#1", z, raw[i]["poses"]):
        ax[1].plot(q[:, 0], q[:, 1], color="0.35", lw=1.2)
    for S, c, r, l in ((raw, RED, R_SERVED, "raw answer: straight past the nut"), (vw, BLUE, R_SERVED, "viewer: round the nut, then the tooth (real)")):
        q = np.array(S[i]["shapes"]["string_primary_left"]["points_B"], float)
        q = SC.densify(q, 0.1)
        band(ax[1], q[q[:, 1] < 14][:, :2], r, c, l)
    x0 = raw[i]["poses"]["carriage"]["origin_B"][0]
    ax[1].set(xlim=(x0 - 6, x0 + 9), ylim=(0, 13), title="Slider tooth, from above, nut taking the string")
    # cam, plan
    s = max((q for q in raw if q["segment"] == "after_shot"), key=lambda q: q["poses"]["cam_left"]["angle_deg"])
    a, T = (np.array(q, float) for q in s["shapes"]["cable_secondary_left"]["points_B"])
    for q in section(P, "LeftCam#1", a[2] - 0.05, s["poses"]):
        ax[2].plot(q[:, 0], q[:, 1], color="0.35", lw=1.2)
    C = np.array(s["poses"]["cam_left"]["origin_B"][:2])
    v = a[:2] - C
    c0 = [math.atan2(v[1], v[0]) + k * math.acos(R_DISC / np.linalg.norm(v)) for k in (1, -1)]
    Tt = min((C + R_DISC * np.array([math.cos(c), math.sin(c)]) for c in c0), key=lambda p: np.linalg.norm(p - T[:2]))
    band(ax[2], np.linspace(a[:2], T[:2], 400), R_BARE, RED, "drawn (end point kept from rest)")
    band(ax[2], np.linspace(a[:2], Tt, 400), R_BARE, BLUE, "real cable, tangent to its groove")
    ax[2].set(xlim=(C[0] - 18, C[0] + 6), ylim=(C[1] - 12, C[1] + 12), title="Cam just after the shot, from above")
    for x in ax:
        x.set_aspect("equal")
        x.legend(fontsize=8, loc="lower center", bbox_to_anchor=(0.5, -0.27))
        x.set_xlabel("mm")
    fig.tight_layout()
    fig.savefig(OUT / "places.png")


if __name__ == "__main__":
    main()
