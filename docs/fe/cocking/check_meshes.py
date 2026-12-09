"""Quick local mesh & selector verification (no solving) for all FE-COCK parts."""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))

from px2_twin.twin.build import run_build  # noqa: E402
from tools import fe  # noqa: E402
from tools.fe.case import normalise  # noqa: E402
from tools.fe.mesh import build_mesh, face_mask  # noqa: E402
from tools.fe.twin import interpolate, part_mesh  # noqa: E402

META = json.loads((REPO / "docs" / "fe" / "cocking" / "geom_meta.json").read_text(encoding="utf-8"))


def check_outplate():
    c = normalise(dict(
        name="chk_outplate",
        geometry={"step": "docs/fe/inputs/SliderBody_OutPlateV2_frameB.step"},
        material="6061-T6",
        h=3.0,
        fix=[fe.fix(fe.cyl([-229.887, 0, 6.0], [0, 1, 0], 1.5, tol=0.05))],
    ))
    mesh, h = build_mesh(c, c["h"], [])
    print(f"OutPlateV2 mesh: {len(mesh.nodes)} nodes, {len(mesh.tets)} tets, h={h:.3f}")
    sels = {
        "lever_pivot": fe.cyl([-229.887, 0, 6.0], [0, 1, 0], 1.5, tol=0.06),
        "trigger_pivot": fe.cyl([-215.887, 0, 6.0], [0, 1, 0], 1.5, tol=0.06),
        "sear_pivot": fe.cyl([-195.46, 0, 9.58], [0, 1, 0], 1.5, tol=0.06),
        "nut_pivot": fe.cyl([-185.99, 0, 16.0], [0, 1, 0], 1.5, tol=0.06),
        "rear_m2_a": fe.cyl([-216.0, 0, 13.22], [0, 1, 0], 1.0, tol=0.06),
        "rear_m2_b": fe.cyl([-207.98, 0, 11.99], [0, 1, 0], 1.0, tol=0.06),
        "rear_m2_c": fe.cyl([-200.06, 0, 14.43], [0, 1, 0], 1.0, tol=0.06),
        "rear_m2_d": fe.cyl([-191.01, 0, 20.21], [0, 1, 0], 1.0, tol=0.06),
        "front_m3_top": fe.cyl([10.28, 0, 18.0], [0, 1, 0], 1.6, tol=0.08),
        "front_m3_bot": fe.cyl([9.52, 0, 0.98], [0, 1, 0], 1.6, tol=0.08),
        "front_flank": {"box": [[-165.02, 10.0, 14.5], [-162.02, 13.0, 15.3]], "normal": [0, 0, 1], "tol": 0.05, "centroid": True},
        "rear_flank": {"box": [[-185.02, 10.0, 8.7], [-182.02, 13.0, 9.5]], "normal": [0, 0, -1], "tol": 0.05, "centroid": True},
    }
    for k, s in sels.items():
        m = face_mask(mesh, s)
        print(f"  {k}: {m.sum()} faces, area={mesh.bf_area[m].sum():.2f} mm2")
    # Check GLB vertex distance to FE tetrahedra
    X = np.asarray(part_mesh("SliderBody_OutPlateV2#1", merged=False).vertices, float)
    _, dist = interpolate(mesh.nodes, mesh.tets, np.zeros(len(mesh.nodes)), X)
    print(f"  GLB->tet dist med={np.median(dist):.4f}, p95={np.percentile(dist,95):.4f}, max={dist.max():.4f}")


def check_midarm():
    for fn, node, sgn in [
        ("docs/fe/inputs/PlateMidarmV2.step", "PlateMidarmV2#1", 1),
        ("docs/fe/inputs/PlateMidarmV2_M.step", "PlateMidarmV2_M#1", -1),
    ]:
        c = normalise(dict(
            name="chk_midarm",
            geometry={"step": fn},
            material="7075-T6",
            h=2.5,
            fix=[fe.fix(fe.cyl([-144.133, 0, -4.549], [0, 1, 0], 1.55, tol=0.08))],
        ))
        mesh, h = build_mesh(c, c["h"], [])
        print(f"{node} STEP mesh: {len(mesh.nodes)} nodes, {len(mesh.tets)} tets, h={h:.3f}")
        for k, s in [
            ("crank_bore", fe.cyl([-144.133, 0, -4.549], [0, 1, 0], 1.55, tol=0.08)),
            ("rear_bore", fe.cyl([-19.178, 0, 6.0], [0, 1, 0], 2.55, tol=0.08)),
            ("y0_face", fe.plane("y", 0.0, tol=0.02)),
        ]:
            m = face_mask(mesh, s)
            print(f"  {k}: {m.sum()} faces, area={mesh.bf_area[m].sum():.2f} mm2")
        X = np.asarray(part_mesh(node, merged=False).vertices, float)
        _, dist = interpolate(mesh.nodes, mesh.tets, np.zeros(len(mesh.nodes)), X)
        print(f"  GLB->tet dist med={np.median(dist):.4f}, p95={np.percentile(dist,95):.4f}, max={dist.max():.4f}")


def check_plateslider():
    R = np.array(META["carriage"]["R_c2b"])
    t = np.array(META["carriage"]["t_c2b"])

    def c2b(xc, zc):
        v = R @ np.array([xc, zc]) + t
        return float(v[0]), float(v[1])

    # Seat center in C: (-2.7851, 19.3888) (no_sliding) and channel bottom: let's check both
    sx_b, sz_b = c2b(-2.7851, 19.3888)
    sb_x, sb_z = c2b(-1.285, 19.3888)
    print(f"PlateSliderV3 seat C(-2.785, 19.389) -> B({sx_b:.3f}, {sz_b:.3f}), rear wall B({sb_x:.3f}, {sb_z:.3f})")

    for node, y_sign in [("PlateSliderV3#1", 1.0), ("PlateSliderV3_M#1", -1.0)]:
        c = normalise(dict(
            name="chk_ps",
            geometry={"part": node},
            material="7075-T6",
            h=1.2,
            fix=[fe.fix(fe.cyl([-19.133, 0, 6.013], [0, 1, 0], 2.49, tol=0.08))],
        ))
        mesh, h = build_mesh(c, c["h"], [])
        print(f"{node} GLB mesh: {len(mesh.nodes)} nodes, {len(mesh.tets)} tets, h={h:.3f}")
        for k, s in [
            ("rear_bore", fe.cyl([-19.133, 0, 6.013], [0, 1, 0], 2.49, tol=0.08)),
            ("front_bore", fe.cyl([1.296, 0, -4.139], [0, 1, 0], 1.494, tol=0.08)),
            ("m3_hole", fe.cyl([3.37, 0, 14.87], [0, 1, 0], 1.245 if y_sign > 0 else 1.5, tol=0.35)),
            ("notch_ball", fe.ball([sx_b, y_sign * 9.5, sz_b], 1.6, centroid=True)),
            ("notch_outer", {"ball": [sx_b, y_sign * 10.0, sz_b, 1.8], "normal": [0, y_sign, 0], "centroid": True}),
            ("spacer_inner", {"plane": ["y", y_sign * 8.10], "tol": 0.05, "box": [[1.0, -11, 11.2], [6.8, 11, 19.0]], "centroid": True}),
        ]:
            m = face_mask(mesh, s)
            print(f"  {k}: {m.sum()} faces, area={mesh.bf_area[m].sum():.2f} mm2")


def check_spacer():
    c = normalise(dict(
        name="chk_sp",
        geometry={"part": "SliderSpacer#1"},
        material="7075-T6",
        h=1.0,
        fix=[fe.fix(fe.cyl([3.37, 0, 14.87], [0, 1, 0], 1.494, tol=0.08))],
    ))
    mesh, h = build_mesh(c, c["h"], [])
    print(f"SliderSpacer#1 GLB mesh: {len(mesh.nodes)} nodes, {len(mesh.tets)} tets, h={h:.3f}")
    for k, s in [
        ("m3_bore", fe.cyl([3.37, 0, 14.87], [0, 1, 0], 1.494, tol=0.08)),
        ("face_pos_y", {"plane": ["y", 8.10], "tol": 0.03}),
        ("face_neg_y", {"plane": ["y", -8.10], "tol": 0.03}),
    ]:
        m = face_mask(mesh, s)
        print(f"  {k}: {m.sum()} faces, area={mesh.bf_area[m].sum():.2f} mm2")


def check_platearm():
    for node, y_sign in [("PlateArm#1", 1.0), ("PlateArm_ M#1", -1.0)]:
        c = normalise(dict(
            name="chk_arm",
            geometry={"part": node},
            material="6061-T6",
            h=2.5,
            fix=[fe.fix(fe.cyl([-229.887, 0, 5.973], [0, 1, 0], 1.52, tol=0.08))],
        ))
        mesh, h = build_mesh(c, c["h"], [])
        print(f"{node} GLB mesh: {len(mesh.nodes)} nodes, {len(mesh.tets)} tets, h={h:.3f}")
        for k, s in [
            ("pivot_bore", fe.cyl([-229.887, 0, 5.973], [0, 1, 0], 1.52, tol=0.08)),
            ("crank_bore", fe.cyl([-144.133, 0, -4.55], [0, 1, 0], 1.495, tol=0.08)),
            ("grip_h1", fe.cyl([-8.71, 0, -6.79], [0, 1, 0], 1.25 if y_sign > 0 else 1.55, tol=0.1)),
            ("grip_h2", fe.cyl([-14.88, 0, -6.81], [0, 1, 0], 1.25 if y_sign > 0 else 1.55, tol=0.1)),
            ("grip_inner_face", {"plane": ["y", y_sign * 4.5], "box": [[-28.0, y_sign * 4.5 - 0.1, -12.0], [-3.0, y_sign * 4.5 + 0.1, 0.0]], "tol": 0.05}),
        ]:
            m = face_mask(mesh, s)
            print(f"  {k}: {m.sum()} faces, area={mesh.bf_area[m].sum():.2f} mm2")


if __name__ == "__main__":
    check_outplate()
    check_midarm()
    check_plateslider()
    check_spacer()
    check_platearm()
