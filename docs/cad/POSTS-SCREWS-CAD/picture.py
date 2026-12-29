"""Old against new, one picture per change, from the STEPs of the files before and after the save: python docs/cad/POSTS-SCREWS-CAD/picture.py <folder with step_old and step_new> -> pictures/*.png"""
import sys
from pathlib import Path

import gmsh
import numpy as np
import pyvista as pv

HERE, W = Path(__file__).resolve().parent, Path(sys.argv[1])
(HERE / "pictures").mkdir(exist_ok=True)
pv.OFF_SCREEN = True
# name: title, note old, note new, old part, new part, view, up, ring centres (old, new) with radius
P = {"1_limb_post": ("Limb post (the limb presses against it)", "two small screw holes", "two pin holes, thicker back", "TopCylLimbRetainer", (0.5, -0.55, -1), (1, 0, 0), None),
     "2_riser": ("Riser, where the limb post sits", "big hole, three screw holes", "two pin holes, small hole, flat side", "RiserLeft", None, None, None),
     "3_front_holder": ("Front limb holder (holds the limb cushions)", "4 mm plate", "6 mm plate, round corners", "FrontLimbHolder", (0.55, -0.75, 0.6), (0, 0, 1), None),
     "4_cushion": ("Limb cushion (printed, soft)", "low", "2.3 mm taller, same place on the limb", "LimbCushion", (0.6, -0.9, 0.35), (0, 0, 1), None),
     "5_bracket": ("Bolt hold bracket (carries the arm on the bolt)", "short ear, three screws", "ear along the whole side, two screws", "BoltHoldBracket", (0.45, 0.8, 0.75), (0, 0, 1), None),
     "6_hold_arm": ("Bolt hold arm (presses on the bolt)", "hinge hole 2 mm", "hinge hole 3 mm", "BoltHoldArm", None, None, None),
     "7_body_front": ("Bow body, front end: lower hole", "3.1 hole for a screw", "3.0 hole for a pin", "SliderBody_OutPlateV2", None, None, None),
     "8_middle_arm": ("Lever's middle arm", "two screws, thin neck", "one screw, thicker neck", "PlateMidarmV2", (0.0, 0.0, 1), (0, 1, 0), None)}
if len(sys.argv) > 2:
    P = {k: v for k, v in P.items() if k in sys.argv[2:]}
CLOSE = {"2_riser": 26.0, "7_body_front": 16.0, "6_hold_arm": 7.0, "8_middle_arm": 44.0, "4_cushion": 10.5}


def mesh(f):
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    gmsh.model.occ.importShapes(str(f))
    gmsh.model.occ.synchronize()
    for k, v in (("MeshSizeMax", 4.0), ("MeshSizeMin", 0.08), ("MeshSizeFromCurvature", 36), ("MeshSizeExtendFromBoundary", 0)):
        gmsh.option.setNumber("Mesh." + k, v)
    gmsh.model.mesh.generate(2)
    out = []
    for _, s in gmsh.model.getEntities(2):                               # one piece per face: sharp edges stay sharp
        t, X, _ = gmsh.model.mesh.getNodes(2, s, includeBoundary=True)
        ix = {int(a): i for i, a in enumerate(t)}
        F = np.array([ix[int(a)] for a in gmsh.model.mesh.getElementsByType(2, s)[1]]).reshape(-1, 3)
        out.append(pv.PolyData(X.reshape(-1, 3), np.c_[np.full(len(F), 3), F].ravel()))
    gmsh.finalize()
    m = out[0].append_polydata(*out[1:]).clean(tolerance=1e-4, absolute=True)
    return m.compute_normals(split_vertices=True, feature_angle=20), m.extract_feature_edges(20, boundary_edges=False, non_manifold_edges=False)


VIEW = {"2_riser": ((0.25, -0.3, 1), (1, 0, 0), None), "7_body_front": ((0.12, -0.3, 1), (-1, 0, 0), None), "6_hold_arm": ((0.15, -1, 0.25), (0, 0, 1), None)}
F7 = (0.0, 240.0, 1.0)
AT = {"2_riser": (9.53, -65.77, 6.5), "7_body_front": F7, "6_hold_arm": (1.5, -1.5, -1.0), "8_middle_arm": (5.0, 14.0, 0.0), "4_cushion": (0.0, 0.0, 2.0)}
for name, (title, old, new, part, view, up, _) in P.items():
    ms = [mesh(W / s / f"{part}.step") for s in ("step_old", "step_new")]
    p = pv.Plotter(shape=(1, 2), window_size=(1200, 700), border=False)
    p.set_background("white")
    if view is None:
        view, up, _ = VIEW[name]
    for j, (m, lines) in enumerate(ms):
        p.subplot(0, j)
        p.add_mesh(m, color="#b9bec6", smooth_shading=True, specular=0.2)
        p.add_mesh(lines, color="#30343a", line_width=1.8)
        p.enable_parallel_projection()
        p.view_vector(view, up)
        if name in CLOSE and AT[name] is not None:
            p.camera.focal_point = AT[name]
            d = np.array(view, float) / np.linalg.norm(view)
            p.camera.position = np.array(AT[name]) + 300 * d
            p.camera.parallel_scale = CLOSE[name]
            p.reset_camera_clipping_range()
        else:
            p.camera.parallel_scale = max(b.length for b, _ in ms) * 0.42
        p.add_text((title + "\n" if j == 0 else "\n") + ("OLD: " + old if j == 0 else "NEW: " + new), font_size=14, color="black", position="upper_left")
    p.screenshot(str(HERE / "pictures" / f"{name}.png"))
    p.close()
    print(name, [np.round(m.bounds, 1).tolist() for m, _ in ms])
