"""SKETCH-INTENT fold example: two of LeftCam's patches put back into the sketches they correct, on a COPY.
Run inside SolidWorks (sw_run_script). SRC is only read; the copy OUT is written, an existing one is never overwritten.
  Boss_ArmWide      -> Sketch2             the arm's own outline is moved out to the wider arm
  Boss_HubShelf_z06 -> Sketch_FloorCorner  the shelf becomes one more closed outline of the 0.6 mm floor sketch
Same solid within 0.001 mm after each, or the script stops before saving."""
import shutil

SRC = globals().get("SRC") or "C:/PX2work/sw_jobs/SKETCH-INTENT/Components/LeftCam.SLDPRT"
OUT = globals().get("OUT") or time.strftime("C:/PX2work/sw_jobs/SKETCH-INTENT/Fold_LeftCam_%H%M%S.SLDPRT")
assert not os.path.exists(OUT), OUT
shutil.copy2(SRC, OUT)
os.chmod(OUT, 0o666)
d = open_doc(OUT)
activate(d)
rebuild(d)
PATCHES = ("Boss_ArmWide", "Boss_HubShelf_z06")          # their own faces go with them; every other face must survive (mates)
faces = [f for b in body_list(d) for f in b.GetFaces() if cast(cast(f, "IFace2").GetFeature(), "IFeature").Name not in PATCHES]
snap = shape_snapshot(d, keep=faces)
kept = "shape kept exactly as it was in the patch"


def fold(sketch, patch, **edit):
    r = sketch_edit(d, sketch, **edit)
    assert r["status"] == 3 and not rebuild(d), (r, whats_wrong(d))
    fold_delete(d, patch)
    q = shape_compare(snap, d)
    print(patch, "->", sketch, q, "faces followed:", len(faces))
    assert q["ok"] and not whats_wrong(d)


fold("Sketch2", "Boss_ArmWide", remove=["Line33", "Arc37", "Line35", "Line36"],
     points={"Foot": (10.4, -2.2, 0), "B": (14.9, 1.0, 0), "Arc38.start": (16.3, 7.1, 0)},
     entities={"FootLine": ("c-line", "Foot", "Arc39.end"), "ArmFront": ("line", "Arc39.end", "B"), "ArmSide": ("line", "B", "Arc38.start")},
     relations=[("collinear", "FootLine", "ArmFront")],
     dims={"ArmCorner_X": ("x", "O", "B", 14.9), "ArmCorner_Y": ("y", "O", "B", 1.0), "ArmFoot_X": ("x", "O", "Foot", 10.4),
           "ArmFoot_Y": ("y", "O", "Foot", 2.2), "ArmTop_Y": ("y", "O", "Arc38.start", 7.0566)},
     why={"ArmTop_Y": kept + "; tangent to the post end would move the wall 0.05 mm"})

shelf = [(5, -3), (9, -5), (9.55, -5.4), (9.35, -18.3), (7, -18), (5, -14)]
n = len(shelf)
fold("Sketch_FloorCorner", "Boss_HubShelf_z06",
     points={"S%d" % (i + 1): (x, y, 0) for i, (x, y) in enumerate(shelf)},
     entities={"ShelfEdge%d" % (i + 1): ("line", "S%d" % (i + 1), "S%d" % ((i + 1) % n + 1)) for i in range(n)},
     dims={"Shelf%d_%s" % (i + 1, a): (a.lower(), "O", "S%d" % (i + 1), abs(v)) for i, p in enumerate(shelf) for a, v in zip("XY", p)})
print(save_verified(d), "features", snap["features"], "->", shape_snapshot(d)["features"])
swApp.CloseDoc(d.GetTitle())
