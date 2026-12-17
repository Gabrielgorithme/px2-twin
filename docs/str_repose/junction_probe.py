"""STR-REPOSE: probe of the root segment end (s_junction) on the full-draw solve: python docs/str_repose/junction_probe.py <sj> <noseat|seat>.
noseat = string bent at the CAD Load kink (no move to the nut seat). Results in junction_probe.json (simulated)."""
import sys, json
sys.path[:0] = ['.', 'docs/fe/limb_root', 'docs/fe/limb_crown', 'docs/str_repose']
import solve as SV
from px2_twin.sims.draw_force.root import RootOption, TipGrip
from px2_twin.sims.draw_force.sim import SIM
import twin_compare as tc
B, defn, design, cad = SV._setup("p2_sized", 37.0, 0.715)
p = tc._profile("f_R300e")
sj = float(sys.argv[1]); mode = sys.argv[2]
root = RootOption(geometry=tc.ProfileGeometry(prof="f_R300e", crown_edge_s=tuple(p.crown_edge_s)), tpu_E_MPa=float(sys.argv[3]) if len(sys.argv) > 3 else 30.0, s_junction=sj)
seats = B.string_seats(defn)
kw = {"points_seat": seats["nut"].kink, "hook_seat": seats["sliders"].kink} if mode == "seat" else {}
try:
    out, ch, pr, ex = SIM._solve(design, cad, probe_string_xs=None, length_kink_y=float(B._v(defn, "length_kink_y")), root=root, tip=TipGrip(), cam_polylines=B.cam_polylines(defn, design), **kw)
    f = out.points[-1]; print(sj, mode, sys.argv[3:] or "tpu30", "OK", f.axle_xy, f.phi_deg, f.strain_pct, ex["points"][-1]["crown_s"], out.brace.axle_xy)
except Exception as e:
    print(sj, mode, "FAIL", e)
