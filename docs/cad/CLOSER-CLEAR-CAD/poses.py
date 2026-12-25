"""CLOSER-CLEAR-CAD: where the nut, midarm and closer bushing stand at the rear stop, for sw_pinch.py (frame B, mm).

    python docs/cad/CLOSER-CLEAR-CAD/poses.py     (from the repo root)
Same lever closure and closer pin as px2_twin/sims/latch_contact/latch_margin.py's pinch(), put on the CAD's own part
placements (docs/cad/TWIN-TRUTH-FIX/placements.json). Row vectors: B = p . R + T. Writes poses.json."""
import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(REPO))
from px2_twin.sims.latch_contact import cad_contact as CC, latch_margin as L  # noqa: E402
from px2_twin.twin.build import build_design, load_definition  # noqa: E402


def turned(T, src, dst, deg):
    """The placement T turned deg in the x-z plane (x towards z) about src, then src put at dst."""
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    M = np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])            # row vectors
    R, t = np.array(T[:9]).reshape(3, 3), np.array(T[9:12])
    a, b = np.array([src[0], 0, src[1]]), np.array([dst[0], 0, dst[1]])
    return [*(R @ M).ravel().tolist(), *((t - a) @ M + b).tolist()]


ds = build_design(load_definition("p2_sized"))
P = json.loads((REPO / "docs/cad/TWIN-TRUTH-FIX/placements.json").read_text(encoding="utf-8"))["placements"]
sc = CC._scene(CC.MESH_SET)
e0 = L._centre(sc, L.REAR_DOWEL, 5.0)
far = np.vstack([np.asarray(e) for e in CC._mesh(sc, L.MIDARM).section(plane_origin=[0, 1.5, 0], plane_normal=[0, 1, 0]).discrete
                 if abs(np.ptp(np.asarray(e)[:, 0]) - 3.1) < 0.05])[:, [0, 2]]
j0 = (far.max(0) + far.min(0)) / 2
lv, cg = ds.lever, ds.carriage
(px, pz), r, Lm = lv.pivot_B, lv.crank_radius_mm, lv.midarm_length_mm
ex, ez = cg.rear_stop_x_B, cg.zR
D = math.hypot(ex - px, ez - pz)
a = (r * r - Lm * Lm + D * D) / (2 * D)
h = math.sqrt(r * r - a * a)
jx, jz = px + a * (ex - px) / D + h * (ez - pz) / D, pz + a * (ez - pz) / D - h * (ex - px) / D
turn = math.degrees(math.atan2(jz - ez, jx - ex) - math.atan2(j0[1] - e0[1], j0[0] - e0[0]))
pin0 = L._centre(sc, L.CLOSER_DOWEL, 5.0)
pin = L.drawn_closer(ds)["pin_C"]
at = (ex + float(pin[0]), ez + float(pin[1]))
bush = P["A. Slider-1/2x1 Oblong Slider Trimmed-1"]["T"]
nut = P["A. Slider-1/NutV2-1"]["T"]
out = {"rear_pin_B": [ex, ez], "closer_pin_B": at, "nut_pivot_B": [nut[9], nut[11]], "nut": nut,
       "midarm": turned(P["A. Arm-1/PlateMidarmV2-2"]["T"], e0, (ex, ez), turn),
       "bush": turned(bush, pin0, at, L.BUSH_TURN_DEG), "bush_other_way_round": turned(bush, pin0, at, L.BUSH_TURN_DEG + 180.0)}
(HERE / "poses.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
print(json.dumps(out))
