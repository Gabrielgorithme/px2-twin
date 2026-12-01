import sys, os, json, copy, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", ".."))
from px2_twin.core.cad_import import load_snapshot
from px2_twin.core.engine import load_preset
from px2_twin.sims.draw_force.sim import SIM
cad = load_snapshot()
base = load_preset("frozen_2026_11_29")
# STR-02 map.md section 5 (branch task/STR-02 c76c4d3): post, Lp_half, Ls absolute
cases = {
 "today": None,
 "cad": ((-188.187, 27.677), None, None),
 "maxenergy_-165_-15": ((-165.0, -15.0), 195.49, 171.66),
 "maxfill_-115_45": ((-115.0, 45.0), 217.57, 76.79),
 "hand_-95_75": ((-95.0, 75.0), 206.50, 49.05),
 "whatif12_-95_60": ((-95.0, 60.0), 196.50, 61.80),
}
res = {}
out0, _ = SIM.run(base, cad, {})
Lp0, Ls0 = out0.Lp0_mm, out0.Ls0_mm
print("Lp0", Lp0, "Ls0", Ls0, "Lp", out0.Lp_mm, "Ls", out0.Ls_mm)
for name, c in cases.items():
    t = time.time()
    if c is None:
        out = out0
    else:
        d = base.model_copy(deep=True)
        ls = d.limbs_strings
        ls.secondary_post_B = list(c[0]); ls.delta_Lp_mm = (c[1] - Lp0) if c[1] else 0.0; ls.delta_Ls_mm = (c[2] - Ls0) if c[2] else 0.0
        out, _ = SIM.run(d, cad, {})
    pts = [dict(pin_x=p.pin_x_B, draw=p.draw_mm, axle=p.axle_xy, phi=p.phi_deg, st=p.secondary_tangent_xy, pt=p.primary_tangent_xy, hook=p.hook_N, tip=p.tip_deg, limb=p.limb_xy) for p in out.points]
    b = out.brace
    res[name] = dict(post=(c[0] if c else ls_post) if False else (list(c[0]) if c else [-188.187, 27.677]),
                     Lp=out.Lp_mm, Ls=out.Ls_mm, peak=out.peak_hook_N, U=out.stored_energy_J,
                     brace=dict(x=b.x_B, axle=b.axle_xy, phi=b.phi_deg, st=b.secondary_tangent_xy, pt=b.primary_tangent_xy, tip=b.tip_deg, limb=b.limb_xy),
                     points=pts)
    print(name, "Lp", round(out.Lp_mm,2), "Ls", round(out.Ls_mm,2), "peak", round(out.peak_hook_N,1), "U", round(out.stored_energy_J,2), "brace x", round(b.x_B,2), "n", len(pts), round(time.time()-t,1), "s")
json.dump(res, open("sims.json", "w"))
