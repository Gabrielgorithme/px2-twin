import sys, json
sys.path.insert(0, '.')
from tools import fe
from docs.fe.riser import run_fe_riser as R
lc = R.load_cases()["latched_E40"]
rf = fe.load("95285fe44378060e"); rc = fe.load("85618a2bb761641f")
at = [-281.19, 87.09, 30.22]  # the h 0.3 solve's peak, inside the h 0.15 line
chk = fe.check_convergence(rc, rf, at=at, tol_pct=5.0)
sp = R.post_spots(rf); sp.update(converged=bool(chk["converged"]), change_pct=float(chk["change_pct"]))
res = json.loads(R.OUT.read_text(encoding='utf-8'))
res['cases']['riser_FrontHolder1_latched_E40'] = dict(
    part="FrontLimbHolder#1", state="latched_E40", fe_key=rf["key"], load=lc, cushion=R.CUSHION_NOMINAL, **sp,
    convergence=dict(method="fe.check_convergence of two explicit solves (front_holder_case h 0.3 lock vs "
                     "front_holder_fine_case h 0.15 line) at the h 0.3 solve's peak; the outer-face line is a plateau "
                     "(154.0-154.4 MPa from s 8.6 to 13.3 in both meshes)", coarse_key=rc["key"], fine_key=rf["key"],
                     vm_coarse_MPa=chk["vm_coarse_MPa"], vm_fine_MPa=chk["vm_fine_MPa"], change_pct=chk["change_pct"],
                     at=chk["at"], radius_mm=chk["radius_mm"], coarse_edge_mm=chk["coarse_local"]["edge_in_ball_mm"],
                     fine_edge_mm=chk["fine_local"]["edge_in_ball_mm"]),
    reaction_audit=rf.get("reaction_audit"), warnings=rf.get("warnings") or [])
R.OUT.write_text(json.dumps(res, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")
print(sp, chk["change_pct"])
