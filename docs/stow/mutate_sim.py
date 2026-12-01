"""STOW-01 mutation runs on stow_kinematics/sim.py: python docs/stow/mutate_sim.py out.json
(writes sim.py back at the end; run git checkout -- px2_twin/sims/stow_kinematics/sim.py afterwards for its LF bytes)."""
import subprocess, sys, json, pathlib
root = pathlib.Path(__file__).resolve().parents[2]; sim = root/"px2_twin/sims/stow_kinematics/sim.py"
orig = sim.read_text(encoding="utf-8")
M = {
 "M1 rear-pin branch flipped": ("d2x = d1x - math.sqrt(pitch * pitch - h * h)", "d2x = d1x + math.sqrt(pitch * pitch - h * h)"),
 "M2 tilt sign flipped": ("th_rad = math.atan2(h, d1x - d2x) - math.atan2(dz, cg.dx)", "th_rad = -(math.atan2(h, d1x - d2x) - math.atan2(dz, cg.dx))"),
 "M3 closer rod placed upright": ("closer_b = c_to_b(cg.closer_rod_C, d2x, cg.zR, th_rad)", "closer_b = c_to_b(cg.closer_rod_C, d2x, cg.zR, 0.0)"),
 "M4 arc swept to 105 deg": ("ph = math.radians(sw.arc_deg * i / n_steps)", "ph = math.radians(105.0 * i / n_steps)"),
 "M5 crank margin at catch pose": ("q_stowed = c_to_b((cg.qx, cg.qz), last.rear_pin_x_B", "q_stowed = c_to_b((cg.qx, cg.qz), samples[0].rear_pin_x_B"),
 "M6 stowed plate rotated by -tilt": ("affinity.rotate(q_poly, last.tilt_deg, origin=(0.0, 0.0))", "affinity.rotate(q_poly, -last.tilt_deg, origin=(0.0, 0.0))"),
 "M7 string centre at zs - zR": ("str_circle = Point(brace_x, cg.zs)", "str_circle = Point(brace_x, cg.zs - cg.zR)"),
 "M8 tilt exclusion 0.5 deg": ("abs(s.tilt_deg) > 2.0", "abs(s.tilt_deg) > 0.5"),
 "M9 no tilt exclusion": ("abs(s.tilt_deg) > 2.0", "abs(s.tilt_deg) > -1.0"),
 "M10 slot half-width left out of floor": ("min(s.front_pin_z_B - ps.slot_width_mm / 2.0 - 1.5 for s in under_lever)", "min(s.front_pin_z_B - 1.5 for s in under_lever)"),
 "M11 stow_steps ignored (30)": ("n_steps = max(30, int(design.solver.stow_steps))", "n_steps = 30"),
 "M12 catch = brace + hx": ("x_catch = brace_x - cg.hx", "x_catch = brace_x + cg.hx"),
 "M13 sim plate from as-built outline": ("p0 = Polygon(cad.plate_outer_C).buffer(0)", "from px2_twin.sims.stow_kinematics.asbuilt_plate import load_asbuilt_plate_C; p0 = Polygon(load_asbuilt_plate_C()[0].exterior)"),
}
res = {}
try:
    for name, (a, b) in M.items():
        assert orig.count(a) == 1, name
        sim.write_text(orig.replace(a, b), encoding="utf-8")
        r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "px2_twin/sims/stow_kinematics/"], cwd=root, capture_output=True, text=True)
        failed = sorted({l.split("::")[1].split(" ")[0].split("[")[0] for l in r.stdout.splitlines() if l.startswith("FAILED")})
        res[name] = {"rc": r.returncode, "failed": failed, "tail": r.stdout.strip().splitlines()[-1] if r.stdout.strip() else r.stderr[-300:]}
        print(name, res[name]["tail"], failed, flush=True)
finally:
    sim.write_text(orig, encoding="utf-8")
json.dump(res, open(pathlib.Path(sys.argv[1]), "w"), indent=1)
