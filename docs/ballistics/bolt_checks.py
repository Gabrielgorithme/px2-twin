"""BAL-08 checks quoted in docs/ballistics/bolt.md sections 2 and 9 that are not plugin checks.

    python docs/ballistics/bolt_checks.py            (from the repository root; about 3 min on Winder)

1. CAD neighbours: every visible part of the newest CAD export, Load pose, searched for mesh vertices inside the
   bolt's envelope (tang box, Ø5 shaft to x +21, the tang swept forward to brace), inset 0.02 mm.
2. Tang length: string-to-shaft clearance (smallest over latch..brace) against tang length on three presets and
   on the CAD's drawn Load pose.
3. Time step of the launch rows: BAL-02's closure at dt 2 / 1 / 0.5 us and its reference at 1 / 0.5 us.
Provenance: CAD reads (display meshes), simulated string path and launch on assumed inputs.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from px2_twin.core.cad_import import load_snapshot  # noqa: E402
from px2_twin.core.engine import TwinEngine, load_preset  # noqa: E402
from px2_twin.sims.bolt.design import (  # noqa: E402
    _stl_triangles, bolts_from, load_designs, string_shaft_clearance)
from px2_twin.sims.bolt.sim import CAD_POSE_CAM_POINT  # noqa: E402
from px2_twin.sims.draw_force.sim import SIM as DRAW  # noqa: E402
from px2_twin.sims.shot_energy.elastic import ElasticFields  # noqa: E402
from px2_twin.sims.shot_energy.energy import ShotPath, launch  # noqa: E402
from px2_twin.sims.shot_energy.masses import latest_cad_export, load_mass_model, virtual_mass  # noqa: E402

X_LATCH = -183.135
doc = load_designs()
tang = doc["tang"]
xr = X_LATCH + 1.5
lt = tang["length_mm"]

print("## 1. CAD parts with mesh vertices inside the bolt envelope")
exp = latest_cad_export()
tr = json.loads((exp / "transforms.json").read_text(encoding="utf-8"))["components"]
ins = 0.02
hits = 0
for name, c in tr.items():
    L = c["Load"]
    if L.get("suppressed") or L.get("hidden") or not c.get("mesh"):
        continue
    v = _stl_triangles(exp / c["mesh"]).reshape(-1, 3) @ np.array(L["R_rowvec"]).reshape(3, 3) + np.array(L["T_mm"])
    za = 23.554 + 0.00304 * v[:, 0] + 2.5  # bolt axis: trough bottom line (plugin read) + radius
    box = (np.abs(v[:, 1]) < 0.5 * tang["thickness_mm"] - ins) & (v[:, 2] > za - 2.0 + ins) & (v[:, 2] < za + 2.0 - ins)
    in_tang = box & (v[:, 0] > xr + ins) & (v[:, 0] < xr + lt)
    in_shaft = (v[:, 0] >= xr + lt) & (v[:, 0] < 21.0) & (np.hypot(v[:, 1], v[:, 2] - za) < 2.5 - ins)
    swept = box & (v[:, 0] > xr + lt) & (v[:, 0] < -38.0 + lt)
    n = int(in_tang.sum()), int(in_shaft.sum()), int(swept.sum())
    if any(n):
        hits += 1
        pts = v[in_tang | in_shaft | swept][:2].round(3).tolist()
        print(f"  {name}: tang {n[0]}, shaft {n[1]}, swept {n[2]}; e.g. {pts}")
print(f"  {hits} part(s) with vertices inside")

print("## 2. String to shaft end against tang length (Ø5, R 1.25 end)")
eng = TwinEngine()
lengths = (12.0, 14.0, 15.0, 16.0, 17.0, 18.0, 20.0)
print("  case                 " + "  ".join(f"{x:5.0f}" for x in lengths))
for pre in ("frozen_2026_11_29", "frozen_cad_nut_z16", "cad_baseline"):
    res = eng.run(load_preset(pre), targets=["shot_energy"], preset_name=pre)
    df = res.sims["draw_force"]
    xl = res.sims["shot_energy"]["latched_string_x_B"]
    pts = [p for p in df["points"] if p["string_x_B"] >= xl - 1e-9]
    xs = np.array([p["string_x_B"] for p in df["points"]])
    ty = np.array([p["primary_tangent_xy"] for p in df["points"]])
    o = np.argsort(xs)
    T = np.array([np.interp(xl, xs[o], ty[o, 0]), np.interp(xl, xs[o], ty[o, 1])])
    row = []
    for L_t in lengths:
        c = min([string_shaft_clearance(xl + 1.5, 1.25, L_t, 5.0, T, 1.25)] +
                [string_shaft_clearance(p["string_x_B"] + 1.5, 1.25, L_t, 5.0, np.array(p["primary_tangent_xy"]), 1.25)
                 for p in pts])
        row.append(c)
    print(f"  {pre:20s} " + "  ".join(f"{c:5.2f}" for c in row) + f"   (cam tangent point at the latch {T.round(2)})")
row = [string_shaft_clearance(xr, 1.25, L_t, 5.0, np.array(CAD_POSE_CAM_POINT), 1.25) for L_t in lengths]
print(f"  {'CAD drawn Load pose':20s} " + "  ".join(f"{c:5.2f}" for c in row))

print("## 3. Launch rows against the time step (frozen preset, E 19.567 J, EA 300 kN)")
d = load_preset("frozen_2026_11_29")
cad = load_snapshot()
out, _ = DRAW.run(d, cad, {})
mm = load_mass_model(d, cad)
vm = virtual_mass(out, mm, d.limbs_strings.secondary_post_B, cad.limb.free_length_mm, cad.hook_pin_y_B)
p = ShotPath(out, vm)
f = ElasticFields(p)
s = p.s_at_x(X_LATCH)
for b in bolts_from(doc):
    m = b.mass_g()
    cl = [launch(p, m, s, e_shot_j=19.567, fields=f, dt_us=dt)["v_mps"] for dt in (2.0, 1.0, 0.5)]
    rf = [launch(p, m, s, e_shot_j=19.567, fields=f, use="reference", dt_us=dt)["v_mps"] for dt in (1.0, 0.5)]
    print(f"  {b.id} {m:.3f} g: closure dt 2/1/0.5 us " + " / ".join(f"{v:.4f}" for v in cl) +
          "; reference dt 1/0.5 us " + " / ".join(f"{v:.4f}" for v in rf) + " m/s")
