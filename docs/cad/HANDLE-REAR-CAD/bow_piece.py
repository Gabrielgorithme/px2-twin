"""HandleBowPiece (block that bolts the folding handle to the bow): its two ends take the handle side's own outline (docs/handles/rear/CAD.md).
The plate's own sketch keeps the middle; the ends are one straight loft between two end outlines, each corner one conic. state["rear_save"]: save at the end."""
exec(open(r"C:/PX2work/wt2/w6/docs/cad/HANDLE-REAR-CAD/lib.py", encoding="utf-8").read())
d = begin("HandleBowPiece")
S = (1, -1)
SIDE, FACE = plane_facing(d, "y"), plane_facing(d, "x")
T, TOP, LOW, E, W = 10.0, 7.1, -16.7, 9.2, 23.45
both = lambda *p: [(x, s * y, z) for x, y, z in p for s in S]
state["bow_inv"] = inventory(d)


def end(name, plane, x, low):
    """one end's outline: from the ear out along the top, round the top corner, down the outside, round the low corner, back to the ear"""
    a = {"i": (x, E, TOP), "a": (x, 19.4, TOP), "ta": (x, W, 5.1), "b": (x, W, 0), "c": (x, W, low + 2.3), "tc": (x, W, low), "e": (x, 17, low), "f": (x, E, low)}
    SK(name, plane, a, {"Top": ("line", "i", "a"), "TopRound": ("conic", "a", "ta", "b", .3), "Side": ("line", "b", "c"), "LowRound": ("conic", "c", "tc", "e", .55), "Low": ("line", "e", "f"), "AtEar": ("line", "f", "i")},
       [("along_y", "Top"), ("along_z", "Side"), ("along_y", "Low"), ("along_z", "AtEar"), ("same_y", "ta", "b"), ("same_y", "tc", "c"), ("same_z", "tc", "e"), ("same_z", "O", "b")],
       {"Ear_Y": ("y", "O", "f", E), "Half_W": ("y", "O", "b", W), "Top_Z": ("z", "O", "i", TOP), "TopStart_Y": ("y", "O", "a", 19.4), "TopAim_Z": ("z", "O", "ta", 5.1), "TopBulge": ("rho", "TopRound", .3),
        "Low_Z": ("z", "O", "f", -low), "LowRound_Z": ("z", "c", "tc", 2.3), "LowStart_Y": ("y", "O", "e", 17), "LowBulge": ("rho", "LowRound", .55)})


NOTE = ("Three clampings: rear, one side, other side; 2 mm and 4 mm flat cutters reach every face, 4 mm 45 degree mill for the bevels. Seat (rear side of the nose) and both pin holes in the same clamping. Pin holes 8.02 to 8.03: the pins turn here. Slot 8.4 wide, 30 deep: a long 4 mm cutter; clearance only, up to 0.15 wider a side at the mouth is fine. "
        "Both ends follow the handle side's own outline; their underside runs on at the handle's slope (2 mm in 10). Outer two screws M6x18, middle M6x20. File only the nose's two upright front edges (0.3); the slot's low inside edges stay square. The plate's top edge against the bow stays square: it carries when the handle is knocked backwards. Folded, only the nose stops the short link: fit the link's flat, not the seat. Low corner between the ends and the ears: R2, 3 mm ball end mill from the side, reaching 14.3 down past the plate's end.")
def slot_mouth():
    """Slot_C again without the slot's low side, which no mill reached: square there now"""
    bar("Sketch_M6")
    drop(d, ["Slot_C"])
    chamfer("Slot_C", both((41.2, 4.2, -15.71)) + [(38.895, 0, -10.3)] + both((39.467, 3.585, -10.915)), 0.5, "Slot_C", tangent=False, kind=2)
    bar()
    c = cast(cast(feature(d, "Slot_C"), "IFeature").GetDefinition(), "IChamferFeatureData2")
    print("Slot_C edges", c.GetEdgeCount(), mass(d)["volume_mm3"], rebuild(d))


with quiet():
    slot_mouth()
    drop(d, ["Mirror_FrontLow"])
    drop(d, ["Corner_C"] if feature(d, "Corner_C") else [])
    for n in ("Edge_C_Plate", "Front_C_Ends", "Fillet_LowFoot"):
        if feature(d, n) is not None:
            drop(d, [n])
    print("out", mass(d)["volume_mm3"], rebuild(d))
    bar("Sketch_Pivots")
    set_dim(d, "Half_W@Boss_Plate", value_mm=E); set_dim(d, "Half_W_Back@Boss_Plate", value_mm=E)
    plane_new("Plane_EndBack", FACE, T, "Plate_T")
    end("Sketch_EndFace", FACE, 0, -12.0)
    end("Sketch_EndBack", "Plane_EndBack", T, -14.0)
    loft("Boss_Ends", ["Sketch_EndFace", "Sketch_EndBack"], [(0, 12, TOP), (T, 12, TOP)])
    mirror_features("Mirror_Ends", SIDE, ["Boss_Ends"])
    chamfer("Edge_C_Plate", [(T, 0, LOW)] + both((T, 14, -14), (T, 21.999, -13.4825), (T, W, -5), (T, 22.015, 4.045)), 1.0, "Edge_C", tangent=False, kind=2)
    print("plate", mass(d)["volume_mm3"], len(bodies(d)), rebuild(d))
    bar()
    set_dim(d, "Out_L@Cut_FrontLow", value_mm=5.3)                   # the middle only: the ends' front edge is square now
    bar("Plane_SlotFloor")
    mirror_features("Mirror_FrontLow", SIDE, ["Cut_FrontLow"])
    bar()
    eq = cast(d.GetEquationMgr(), "IEquationMgr")
    for i in range(eq.GetCount() - 1, -1, -1):
        if "Edge_C_Plate" in eq.Equation(i):
            eq.Delete(i)
    assert eq.Add2(-1, '"Edge_C@Edge_C_Plate" = "Edge_C"', True) >= 0
    print("bevel dims", [cast(q, "IDimension").Name for q in [d.Parameter(k + "@Edge_C_Plate") for k in ("Edge_C", "Edge_C_OtherFace", "Edge_C_Angle")] if q is not None])
    if d.Parameter("Edge_C_OtherFace@Edge_C_Plate") is not None:
        assert eq.Add2(-1, '"Edge_C_OtherFace@Edge_C_Plate" = "Edge_C"', True) >= 0
    v = mass(d)["volume_mm3"]                                       # Gabriel, 1 January 2027: R2 in the corner between the ends' underside (and its bevel) and the ear's side; was 1.0
    done(fillet_named(d, "Fillet_LowFoot", 2.0, near=both((4.5, E, -12.9), (11, E, -12.17)), radius_name="LowFoot_R", tangent=False))
    print("low foot R2 adds", mass(d)["volume_mm3"] - v)
    print("end", mass(d)["volume_mm3"], len(bodies(d)), rebuild(d))
    print(len(tree_names(d)))
    print("Slot_C edges", cast(cast(feature(d, "Slot_C"), "IFeature").GetDefinition(), "IChamferFeatureData2").GetEdgeCount())
    print("bevel's edges", [[round(v * 1e3, 2) for v in e["mid"]] for _, e in find_edges(d) if abs(abs(e["mid"][1]) * 1e3 - 23) < .6 and e["curve"] == "line"])
    if state.get("rear_save"):
        save(d, NOTE)
    step_out(tag="_a")
