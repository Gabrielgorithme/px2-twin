"""Geometry checks of the saved cam's export (LeftCam_saved.step), with the checks t5 went through:
  cutter   metal left inside head or shank of his D6 groove cutter on the three drawn paths (docs/cam_tracks/tracks.cutter): must be 0
  swept    nothing reaches further out than the old cam at any height (docs/cam_flow/checks.swept)
  ribs     step 2a: the two leftovers of f4 on the cable side, by sections: loops of the section and vertices of each at z -0.55, -0.3, 0, 0.3
  python docs/cad/CAM-FLOW-CAD/check.py     -> check.json"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(REPO))
from docs.cam_flow import checks  # noqa: E402
from docs.cam_tracks import tracks  # noqa: E402

STEP = "docs/cad/CAM-FLOW-CAD/LeftCam_saved.step"


def sections():
    """Edges of the horizontal section round the first window and the cable post: a chip or a step line shows as an edge under 0.6 mm."""
    import gmsh
    out = {}
    for name, step in (("saved", STEP), ("f4", "docs/cam_flow/geom/f4.step")):
        gmsh.initialize()
        gmsh.option.setNumber("General.Terminal", 0)
        try:
            o = gmsh.model.occ
            for z in (-0.55, -0.3, -0.05, 0.3):
                gmsh.clear()
                v = [d for d in o.importShapes(str(REPO / step)) if d[0] == 3]
                box = o.addRectangle(-20, 0, z, 30, 32)
                r, _ = o.intersect([(2, box)], v)
                o.synchronize()
                L = [(round(o.getMass(*e), 3), [round(q, 2) for q in o.getCenterOfMass(*e)[:2]]) for e in gmsh.model.getEntities(1)]
                out.setdefault(name, {})[f"z {z}"] = dict(pieces=[round(o.getMass(*d), 2) for d in r if d[0] == 2], edges=len(L), short=sorted(x for x in L if x[0] < 0.6))
        finally:
            gmsh.finalize()
    return out


if __name__ == "__main__":
    tracks.step_of = lambda t: STEP
    res = dict(label="geometry", step=STEP, cutter=tracks.cutter("t5"), swept=checks.swept(STEP), sections_mm=sections())
    (HERE / "check.json").write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8", newline="\n")
    for k, v in res["cutter"].items():
        print(k, v["metal_inside_head"], v["metal_inside_shank"])
    print({k: v for k, v in res["swept"].items() if k != "layers"})
    print(json.dumps(res["sections_mm"], indent=0))
