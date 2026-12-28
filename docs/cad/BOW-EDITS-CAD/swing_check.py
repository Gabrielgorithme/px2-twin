"""Full swing of the lever on the edited CAD against the CAD before (docs/cad/SMALL-EDITS-CAD/swing.py's method), how far the bigger hub covers the stop bolt and
the trigger pin (docs/cad/BODY-PINS/stop_cover.py's measure, on the CAD's own triangles), and the folded gap between the round magnets.
    python docs/cad/BOW-EDITS-CAD/swing_check.py <new.npz> <old.npz> [out.json]  -> swing.json      simulated on CAD geometry, nominal, frame B, mm"""
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
import shapely

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2]))
spec = importlib.util.spec_from_file_location("small_swing", HERE.parent / "SMALL-EDITS-CAD/swing.py")
S = importlib.util.module_from_spec(spec)
spec.loader.exec_module(S)
from tools import pad_room as R  # noqa: E402
from tools.trigger_room import layer  # noqa: E402

S.CHANGED += ("3x31.4", "3x33", "5x33", "Safety")
_group = S.group


def group(n):
    s = n.replace("~", "/").split("/")[-1]
    return "static" if "A. Arm" in n and s.startswith("3x31.4") else _group(n)


S.group = group


def cover(parts):
    """how deep the hub's outline reaches into the end circle of the still pins, over the travel"""
    F0, F = R.frames(*R._PATH[-1]), [R.frames(*p) for p in R.poses(3.0)]
    arms = {n: t for n, t in parts.items() if n.replace("~", "/").split("/")[-1].startswith("PlateArm")}
    out = {}
    for n, t in parts.items():
        s = n.replace("~", "/").split("/")[-1]
        r = 2.0 if s.startswith("SafetyStopBolt") else 1.5 if s.startswith("TriggerPivotPin") else None
        if r is None:
            continue
        p = t.reshape(-1, 3)
        c = np.array([[(p[:, 0].min() + p[:, 0].max()) / 2, (p[:, 2].min() + p[:, 2].max()) / 2]])
        for a, u in arms.items():
            y = np.sign(u[..., 1].mean()) * 13.65
            g = layer(u, y)
            q = [r - g.distance(shapely.Point(R.xf(c, f["lever"], F0["lever"])[0])) for f in F]
            if max(q) > 0:
                out[f"{n} under {a}".replace("~", "/")] = dict(least_mm=round(max(0.0, min(q)), 2), most_mm=round(max(q), 2))
    return out


def magnets(parts):
    m = {n: t.reshape(-1, 3) for n, t in parts.items() if "Magnet 6x2" in n}
    v = sorted(m.values(), key=lambda p: p[:, 2].mean())
    return {"count": len(v), "gap_z_mm": round(float(v[1][:, 2].min() - v[0][:, 2].max()), 3) if len(v) == 2 else None,
            "boxes": {n: [p.min(0).round(3).tolist(), p.max(0).round(3).tolist()] for n, p in m.items()}}


out = dict(label="simulated on CAD geometry, nominal, mm", layers=len(S.LAYERS))
for tag, f in zip(("new", "old"), sys.argv[1:3]):
    P = dict(np.load(f))
    out[tag], out["poses"] = S.run(P)
    out["ring_" + tag], out["cover_" + tag], out["magnets_" + tag] = S.ring(P), cover(P), magnets(P)
(Path(sys.argv[3]) if len(sys.argv) > 3 else HERE / "swing.json").write_text(json.dumps(out, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")
for k in ("cover_new", "cover_old", "magnets_new", "magnets_old"):
    print(k, out[k])
print("ring", [(n, v["gap"]) for n, v in list(out["ring_new"].items())[:4]])
for n, r in out["new"].items():
    o = out["old"].get(n)
    if o is None or abs(o["gap"] - r["gap"]) > .02 or abs(o["overlap_mm2"] - r["overlap_mm2"]) > .02:
        print(r["gap"], r["overlap_mm2"], "old", o and (o["gap"], o["overlap_mm2"]), n, r["at"])
print("gone", [n for n in out["old"] if n not in out["new"]])
