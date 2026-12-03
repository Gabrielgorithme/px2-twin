"""TRIG-HW: frame-B geometry of the latch parts and the side plates, for placing the stops, springs, safety and pins.

Sources (read only):
- trigger: CAD-D3's TriggerLeft faces after the edit (docs/cad/CAD-D3/trigL_faces_after.json), mapped to frame B with
  CAD-D3's frame (B = T + Rot(PHI)(x_m, -y_m), PHI 1.5346 deg as built, T = pivot (-215.89, 6.0)); split face y 0 and
  cheek face (union of all outer loops = the silhouette seen along y);
- sear and nut: docs/trigger_fix/trigfix_spec.json rest pose (sear body + nose dowel rings), the nut replaced by
  TRIG-NUT's one-piece steel nut outline (tn_latch.steel_spec);
- side plates: data/cad_snapshots/2026-11-30_trigger_zone_envelope.json silhouettes (CAD-12/CAD-03 notes: the latch
  zone outlines did not change, only MidPlateV2's y band at x <= -189.5).
Angles are the latch twin's (frame N): + = trigger pull, sear + = closing, nut + = opening. In frame B (x right,
z up) a twin angle d is a rotation by -d about the part pivot.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from shapely import affinity
from shapely.geometry import MultiPolygon, Point, Polygon
from shapely.ops import unary_union

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
for q in (ROOT, ROOT / "docs" / "trigger_nut", ROOT / "docs" / "trigger_mfg", ROOT / "docs" / "trigger_v3",
          ROOT / "docs" / "trigger_fix", ROOT / "docs" / "trigger_chk1", ROOT / "docs" / "trigger_chk2"):
    if str(q) not in sys.path:
        sys.path.insert(0, str(q))

SPEC = json.loads((ROOT / "docs" / "trigger_fix" / "trigfix_spec.json").read_text(encoding="utf-8"))
PIV = {k: tuple(v) for k, v in SPEC["pivots_B"].items()}
PHI_CAD = 1.5345558350306845


def _chain(loop):
    E = [np.array(e) for e in loop["edges"]]
    chain = [E.pop(0)]
    while E:
        end = chain[-1][-1]
        d = [(min(np.linalg.norm(e[0] - end), np.linalg.norm(e[-1] - end)), i) for i, e in enumerate(E)]
        dm, i = min(d)
        e = E.pop(i)
        if np.linalg.norm(e[-1] - end) < np.linalg.norm(e[0] - end):
            e = e[::-1]
        chain.append(e)
    return np.vstack(chain)


def _m2B(pts):
    c, s = math.cos(math.radians(PHI_CAD)), math.sin(math.radians(PHI_CAD))
    x, y = pts[:, 0], -pts[:, 1]
    T = PIV["trigger"]
    return np.c_[c * x - s * y + T[0], s * x + c * y + T[1]]


def trigger_faces():
    """{part z level: polygon in B} for TriggerLeft (outer loops minus inner loops)."""
    F = json.loads((ROOT / "docs" / "cad" / "CAD-D3" / "trigL_faces_after.json").read_text(encoding="utf-8"))
    out = {}
    for z, loops in F.items():
        polys = []
        for lp in loops:
            for l in (lp if isinstance(lp, list) else [lp]):
                P = Polygon(_m2B(_chain(l))).buffer(0)
                polys.append((l["outer"], P))
        outer = unary_union([p for o, p in polys if o])
        inner = unary_union([p for o, p in polys if not o]) if any(not o for o, _ in polys) else Polygon()
        out[z] = outer.difference(inner)
    return out


def trigger_B():
    """Silhouette of a trigger half seen along y (union of its faces), rest pose, with the pivot bore removed."""
    f = trigger_faces()
    return unary_union(list(f.values()))


def trigger_mid_B():
    """Trigger outline at the split face (y 0, full lever outline)."""
    return trigger_faces()["-5.25"]


def sear_B():
    """Sear silhouette (three plates + nose dowel), rest pose."""
    T = np.array(PIV["sear"])
    body = Polygon(np.array(SPEC["profiles_rel_B"]["sear"]) + T).buffer(0)
    rings = [Polygon(np.array(r) + T).buffer(0) for r in SPEC["profiles_rel_B"]["sear_vs_nut"]]
    return unary_union([body] + rings)


def roller_B():
    return Point(-201.8642, 0.6512).buffer(3.0, 128)


def nut_B():
    try:
        import tn_latch
        sp = tn_latch.steel_spec()
        pr = sp["profiles_rel_B"]["nut"]
    except Exception:  # pragma: no cover - fall back to the TRIG-FIX nut
        pr = SPEC["profiles_rel_B"]["nut"]
    return Polygon(np.array(pr) + np.array(PIV["nut"])).buffer(0)


def place(geom, part, twin_deg):
    """Rotate a rest-pose part geometry to the twin angle (frame N sign) about its pivot, in frame B."""
    return affinity.rotate(geom, -twin_deg, origin=PIV[part], use_radians=False)


def sweep(geom, part, a0, a1, step=0.25):
    n = max(1, int(math.ceil(abs(a1 - a0) / step)))
    return unary_union([place(geom, part, a0 + (a1 - a0) * k / n) for k in range(n + 1)])


def plates():
    env = json.loads((ROOT / "data" / "cad_snapshots" / "2026-11-30_trigger_zone_envelope.json").read_text(encoding="utf-8"))
    out = {}
    for n in env["neighbours"]:
        if n["name"] in ("SliderBody_MidPlateV2-1", "SliderBody_OutPlateV2-1", "SliderBody_MidPlate2-1",
                         "TriggerSpringSupport-1", "Tensioner-1", "HandleLeft-1"):
            ps = [Polygon(p["exterior"], p.get("interiors", [])).buffer(0) for p in n["silhouette_B_clipped"]]
            out[n["name"]] = unary_union(ps)
    return out


def plate_material():
    """Region (x, z) where all three plates of a stack have material: a cross pin needs all three."""
    p = plates()
    return p["SliderBody_MidPlateV2-1"].intersection(p["SliderBody_OutPlateV2-1"]).intersection(p["SliderBody_MidPlate2-1"])


def sear_vs_nut_B():
    """The sear as the nut sees it (|y| <= 3.33: centre plate with the lock pin, and the nose dowel), rest pose."""
    T = np.array(PIV["sear"])
    return unary_union([Polygon(np.array(r) + T).buffer(0) for r in SPEC["profiles_rel_B"]["sear_vs_nut"]])
