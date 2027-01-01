"""TRIG-HW: frame-B geometry of the latch parts and the side plates, for placing the stops, springs, safety and pins.

Sources (read only):
- trigger: CAD-D3's TriggerLeft faces after the edit (docs/cad/CAD-D3/trigL_faces_after.json), mapped to frame B with
  CAD-D3's frame (B = T + Rot(PHI)(x_m, -y_m), PHI 1.5346 deg as built, T = pivot (-215.89, 6.0)); split face y 0 and
  cheek face (union of all outer loops = the silhouette seen along y);
- sear and nut: docs/trigger_fix/trigfix_spec.json rest pose (sear body + nose dowel rings), the nut replaced by
  TRIG-NUT's one-piece steel nut outline (tn_latch.steel_spec);
- side plates: data/cad_snapshots/2026-11-30_trigger_zone_envelope.json silhouettes (CAD-12/CAD-03 notes: the latch
  zone outlines did not change, only MidPlateV2's y band at x <= -189.5).
CAD-STALE (12-19): every source above is loaded through data/cad_sync/derived.json (px2_twin.cad_stale): a source
behind Gabriel's CAD is refused unless told (PX2_ALLOW_STALE_GEOM=1, or ALLOW_STALE = True in this module). The
trigger, the plates, the sear body and the roller now come from CAD-STALE's 12-19 read-back of his untouched CAD
(docs/cad/CAD-STALE/*_2026-12-19.json). A script that must reproduce a historical row on the old files passes
historical=True (it says so on stderr); the pivots stay TRIG-FIX's (equal to the 12-17 read to 0.0001 mm).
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

from px2_twin.cad_stale import require_current  # noqa: E402

SPEC = json.loads((ROOT / "docs" / "trigger_fix" / "trigfix_spec.json").read_text(encoding="utf-8"))
ALLOW_STALE = False
# CAD-RESYNC-NEXT 12-22: TRIG-STOP-TRIM's stop window supersedes docs/cad/CAD-STALE/trigL_faces_2026-12-19.json (kept).
TRIGGER_FACES = "docs/cad/CAD-STALE/trigL_faces_2026-12-29.json"
# SEAR-BACKER 12-20: the MidPlateV2 backer slot re-cut (4.05 x 2.05 + r0.75 reliefs) supersedes
# docs/cad/CAD-STALE/trigger_zone_envelope_2026-12-19.json (old 8-sided slot hole); the rest of that file is unchanged.
# CAD-RESYNC-1220 12-21: SLOT-TBONE's T-bone slot (envelope) and SEAR-EDGE's rounded Sear (rest silhouette, nut slice)
# supersede docs/cad/CAD-STALE/trigger_zone_envelope_2026-12-20.json, docs/cad/CAD-STALE/sear_rest_2026-12-19.json and
# docs/cad/CAD-RESYNC-1219/sear_vs_nut_2026-12-20.json (kept; superseded_by in data/cad_sync/derived.json).
# CAD-RESYNC-NEXT 12-22: the slot-nose Tensioner and HandleLeft's nose break supersede
# docs/cad/CAD-STALE/trigger_zone_envelope_2026-12-21.json (kept).
# CAD-RESYNC-LAST 12-25: the safety pocket (trigL_faces), DRYFIRE-GAINS' Tensioner (envelope) and SEAR-ROUNDS-CAD's sear supersede the
# 12-22 and 12-21 files (kept).
# CAD-RESYNC-MOUNT 12-27: the new cable mount (envelope, +122.6 mm2 of Tensioner) supersedes the 12-25 envelope (kept); its handle is still the one of 12-25.
# CAD-RESYNC-BOW 12-29: the halves' redrawn tips and web edge, the pads in the sear, the magnet slot and the folding pocket supersede the 12-25 and 12-27 files (kept).
ENVELOPE = "docs/cad/CAD-STALE/trigger_zone_envelope_2027-01-01_trim.json"
SEAR_REST = "docs/cad/CAD-STALE/sear_rest_2026-12-29.json"
SEAR_VS_NUT = "docs/cad/CAD-RESYNC-BOW/sear_vs_nut_2026-12-29.json"
OLD = {"trigger": "docs/cad/CAD-D3/trigL_faces_after.json",
       "plates": "data/cad_snapshots/2026-11-30_trigger_zone_envelope.json",
       "sear": "docs/trigger_fix/trigfix_spec.json"}


def _load(rel, historical=False):
    """A derived geometry file, checked against Gabriel's CAD first (CAD-STALE)."""
    if historical:
        print(f"hw_geom: historical run on {rel} (not checked against the current CAD)", file=sys.stderr)
    require_current(rel, allow_stale=historical or ALLOW_STALE)
    d = json.loads((ROOT / rel).read_text(encoding="utf-8"))
    return d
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


def trigger_faces(historical=False):
    """{part z level: polygon in B} for TriggerLeft (outer loops minus inner loops)."""
    F = _load(OLD["trigger"], True) if historical else _load(TRIGGER_FACES)["faces"]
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


def trigger_B(historical=False):
    """Silhouette of a trigger half seen along y (union of its faces), rest pose, with the pivot bore removed."""
    f = trigger_faces(historical)
    return unary_union(list(f.values()))


def trigger_mid_B(historical=False):
    """Trigger outline at the split face (y 0, full lever outline)."""
    return trigger_faces(historical)["-5.25"]


def sear_B(historical=False):
    """Sear silhouette (all plates + nose dowel hole region), rest pose."""
    if not historical:
        d = _load(SEAR_REST)
        return unary_union([Polygon(q["exterior"], q.get("interiors", [])).buffer(0) for q in d["sear_B"]])
    _load(OLD["sear"], True)
    T = np.array(PIV["sear"])
    body = Polygon(np.array(SPEC["profiles_rel_B"]["sear"]) + T).buffer(0)
    rings = [Polygon(np.array(r) + T).buffer(0) for r in SPEC["profiles_rel_B"]["sear_vs_nut"]]
    return unary_union([body] + rings)


def roller_B(historical=False):
    if historical:
        _load(OLD["sear"], True)
        return Point(-201.8642, 0.6512).buffer(3.0, 128)
    r = _load(SEAR_REST)["roller_B"]
    return Point(*r["centre"]).buffer(r["r"], 128)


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


def plates(historical=False):
    env = _load(OLD["plates"], True) if historical else _load(ENVELOPE)
    out = {}
    for n in env["neighbours"]:
        if n["name"] in ("SliderBody_MidPlateV2-1", "SliderBody_OutPlateV2-1", "SliderBody_MidPlate2-1",
                         "TriggerSpringSupport-1", "Tensioner-1", "HandleLeft-1"):
            ps = [Polygon(p["exterior"], p.get("interiors", [])).buffer(0) for p in n["silhouette_B_clipped"]]
            out[n["name"]] = unary_union(ps)
    return out


def plate_material(historical=False):
    """Region (x, z) where all three plates of a stack have material: a cross pin needs all three."""
    p = plates(historical)
    return p["SliderBody_MidPlateV2-1"].intersection(p["SliderBody_OutPlateV2-1"]).intersection(p["SliderBody_MidPlate2-1"])


def sear_vs_nut_B(historical=False):
    """The sear as the nut sees it (|y| <= 3.33: the material in the nut's plate, and the nose dowel), rest pose.
    CAD-RESYNC-1219 / CAD-RESYNC-1220: read from the Sear as saved (12-21: SEAR-EDGE's rounds,
    docs/cad/CAD-RESYNC-BOW/sear_vs_nut_2026-12-29.json, holes kept, the Ø3 nose dowel added last); historical=True gives TRIG-FIX's spec outline."""
    if not historical:
        d = _load(SEAR_VS_NUT)
        T = np.array(d["pivot_B"])
        rings = [Polygon(np.array(r) + T).buffer(0) for r in d["profiles_rel_B"]["sear_vs_nut"]]
        holes = [Polygon(np.array(r) + T).buffer(0) for r in d.get("interiors_rel_B", [])]
        body = unary_union(rings[:-1])
        if holes:
            body = body.difference(unary_union(holes))
        return unary_union([body, rings[-1]])
    _load(OLD["sear"], historical)
    T = np.array(PIV["sear"])
    return unary_union([Polygon(np.array(r) + T).buffer(0) for r in SPEC["profiles_rel_B"]["sear_vs_nut"]])
