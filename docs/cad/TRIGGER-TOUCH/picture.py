"""TRIGGER-TOUCH: old against new at the rear stop, in the worst case (python docs/cad/TRIGGER-TOUCH/picture.py -> old_new.png)."""
import json

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import shapely  # noqa: E402
from shapely import affinity  # noqa: E402

import shapes as S  # noqa: E402
import touch as T  # noqa: E402

j = json.loads((S.HERE / "touch.json").read_text())
L = {k: S.layers(k) for k in S.FILES}
fig, ax = plt.subplots(1, 2, figsize=(12, 7.4), facecolor="white")
for x, tag in zip(ax, ("today", "new")):
    p = T.Pair({k: L[k] for k in "LR"}, {k: L["T" + k] for k in "LR"}, tag == "new")
    w, b = {k: v for k, v in j["worst"].items() if k != "out"}, j[tag]["bend_per_kN"]
    F = T.pull(150)
    E = S.STOP - [w["past"], 0]
    C = T.crank(E, T.ARM_L + w["dL"] + F * b["crank_out"], T.LEVER + w["dR"], T.PIVOT + [w["px"], w["pz"]])
    a = T.math.degrees(T.math.atan2(*(C - E)[::-1]) - T.math.atan2(*(S.CRANK - S.STOP)[::-1]))
    u = S.arm_to_b([[b["toe"][0] * F, b["toe"][1] * F]])[0] - S.arm_to_b([[0, 0]])[0]
    hole = shapely.Point(S.arm_to_b([T.SCREW if tag == "new" else S.G.SCREW])[0]).buffer(1.25)
    arm = affinity.translate(affinity.rotate(p.A["L", 1.6].difference(hole), a, origin=tuple(S.STOP)), *(E - S.STOP + u))
    trig = affinity.rotate(p.T["L", 0.6], 0.30, origin=tuple(S.TPIV))
    for g, c in ((arm, "#8fa9c4"), (trig, "#e2b35c")):
        for q in shapely.get_parts(g):
            x.fill(*q.exterior.xy, fc=c, ec="#333", lw=1.1)
            for r in q.interiors:
                x.fill(*r.xy, fc="white", ec="#333", lw=.8)
    hit = arm.intersection(trig)
    for q in shapely.get_parts(hit):
        if q.geom_type == "Polygon":
            x.fill(*q.exterior.xy, fc="#d33", ec="#d33")
    x.set(aspect="equal", xlim=(-238, -176), ylim=(-54, 13))
    x.axis("off")
    x.set_title("Before: the lever presses the trigger" if tag == "today" else f"After: {min(j['new']['worst case']['150 N'].values()):.1f} mm left", fontsize=17, color="#b22" if tag == "today" else "#287a3c")
    x.text(-198, -33, "lever arm", fontsize=13)
    x.text(-217, -8.3, "trigger", fontsize=13)
fig.suptitle("Lever pulled hard to the stop, everything at its worst", fontsize=15)
fig.tight_layout()
fig.savefig(S.HERE / "old_new.png", dpi=100)
