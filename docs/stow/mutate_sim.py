"""STOW-01 mutation runs on stow_kinematics/sim.py, in a scratch copy of the tree (the working tree is not touched).

    python docs/stow/mutate_sim.py OUT.json SCRATCH_DIR [--tests PATH ...] [--only NAME_PREFIX ...]

Copies px2_twin/, data/ (without meshes), pyproject.toml and tests/test_golden.py into SCRATCH_DIR, applies each
mutation alone to the copy's sim.py, runs pytest on the chosen tests (default: the stow package and
tests/test_golden.py::test_end_to_end_golden_presets) and records which tests fail. M1..M13: first submission.
A1..A7: audit STOW-01.1 block B (A5 and A6 as the auditor gave them).
"""
import argparse
import json
import pathlib
import shutil
import subprocess
import sys

root = pathlib.Path(__file__).resolve().parents[2]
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
    "A1 stow_return_clearance status always PASS": ('status="PASS" if min_clr > 0.0 else "FAIL",', 'status="PASS",'),
    "A2 penetration reported positive": ("clr = -float(placed.intersection(str_circle).area ** 0.5)", "clr = float(placed.intersection(str_circle).area ** 0.5)"),
    "A3 stow_top_height status always PASS": ('status="PASS" if stow_zone_clear and stowed_top <= sw.zmax_mm else "FAIL",', 'status="PASS",'),
    "A4 stow_crank_margin status always PASS": ('status="PASS" if reach_margin >= lim.crank_min_reach_margin_mm else "FAIL",', 'status="PASS",'),
    "A5 stowed top only within brace + 20": ("x_lim = brace_x + sw.overshoot_zone_mm", "x_lim = brace_x + 20.0"),
    "A6 tilt window 2 -> 3 deg": ("abs(s.tilt_deg) > 2.0", "abs(s.tilt_deg) > 3.0"),
    "A7 stow_lever_floor status always PASS": ('status="PASS" if slot_bottom_min_under_lever >= sw.lever_top_z_B else "FAIL",', 'status="PASS",'),
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("scratch")
    ap.add_argument("--tests", nargs="*", default=["px2_twin/sims/stow_kinematics", "tests/test_golden.py::test_end_to_end_golden_presets"])
    ap.add_argument("--only", nargs="*", default=None)
    a = ap.parse_args()
    dst = pathlib.Path(a.scratch)
    if dst.exists():
        raise SystemExit(f"{dst} exists: give an empty scratch path")
    shutil.copytree(root / "px2_twin", dst / "px2_twin", ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copytree(root / "data", dst / "data", ignore=shutil.ignore_patterns("meshes"))
    (dst / "tests").mkdir()
    shutil.copy2(root / "tests" / "test_golden.py", dst / "tests" / "test_golden.py")
    shutil.copy2(root / "pyproject.toml", dst / "pyproject.toml")
    sim = dst / "px2_twin" / "sims" / "stow_kinematics" / "sim.py"
    orig = sim.read_bytes().decode("utf-8")
    res = {}
    for name, (x, y) in M.items():
        if a.only and not any(name.startswith(o) for o in a.only):
            continue
        assert orig.count(x) >= 1, name
        sim.write_bytes(orig.replace(x, y).encode("utf-8"))
        r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", *a.tests], cwd=dst, capture_output=True, text=True)
        failed = sorted({l.split(" ")[1] for l in r.stdout.splitlines() if l.startswith("FAILED ")})
        res[name] = {"rc": r.returncode, "failed": failed, "tail": r.stdout.strip().splitlines()[-1] if r.stdout.strip() else r.stderr[-300:]}
        print(name, "|", res[name]["tail"], flush=True)
        sim.write_bytes(orig.encode("utf-8"))
    pathlib.Path(a.out).write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
