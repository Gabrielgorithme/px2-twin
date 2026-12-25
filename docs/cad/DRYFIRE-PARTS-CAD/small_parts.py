"""DRYFIRE-PARTS-CAD: the knob, and the three M8 parts made from copies of his M6x16, M6 Nut and M6 Washer. mm."""


def ring(e):
    c = cast(cast(e, "IEdge").GetCurve(), "ICurve")
    return (round(c.CircleParams[6] * 1e3, 3), round(c.CircleParams[2] * 1e3, 3)) if c.IsCircle() else None


def cable_knob(d):
    """D18 x 5 with D16 under the groove (Sketch1), bored D10.05 for the shoulder (in place of the M6 countersink)."""
    ext = cast(d.Extension, "IModelDocExtension")
    d.ClearSelection2(True)
    assert feature(d, "CSK for M6 Countersunk Flat Head Screw1").Select2(False, 0)
    assert ext.DeleteSelection2(C.swDelete_Absorbed | C.swDelete_Children)
    d.ClearSelection2(True)
    assert feature(d, "Chamfer1").Select2(False, 0) and ext.DeleteSelection2(0)      # its two edges are redrawn: made again below
    for n in ("Sketch2", "Sketch3"):
        assert feature(d, n) is None, n
    sketch_edit(d, "Sketch1", remove=["Arc1", "Line1", "Line2", "Line3", "Line4"],
                points={"F": (8, 0), "G": (8, 0.882), "GC": (9, 2), "H": (9, 3.5), "T": (9, 5), "Line5.end": (0, 5)},
                entities={"Foot": ("line", "Line5.start", "F"), "FootSide": ("line", "F", "G"), "Groove": ("arc", "GC", "G", "H", "cw"),
                          "Side": ("line", "H", "T"), "Top": ("line", "T", "Line5.end")},
                relations=[("along_y", "Foot"), ("along_z", "FootSide"), ("along_z", "Side"), ("along_y", "Top"), ("same_y", "GC", "H")],
                dims={"Foot_R": ("y", "O", "F", 8), "Knob_R": ("y", "O", "T", 9), "Knob_H": ("z", "O", "T", 5), "Groove_R": ("rad", "Groove", 1.5), "Groove_Z": ("z", "O", "GC", 2)})
    s = sketch_from_intent(d, "Sketch_Bore", "Front Plane",
                           points={"A": (0, 0, -1), "Z": (0, 0, 7), "P": (0, 0, 0), "Q": (0, 6.025, 0), "RC": (0, 6.025, 1), "R": (0, 5.025, 1), "S": (0, 5.025, 4.5), "U": (0, 5.525, 5), "V": (0, 0, 5)},
                           entities={"Axis": ("c-line", "A", "Z"), "Foot": ("line", "P", "Q"), "Round": ("arc", "RC", "R", "Q", "ccw"), "Bore": ("line", "R", "S"), "Break": ("line", "S", "U"),
                                     "Top": ("line", "U", "V"), "Centre": ("line", "V", "P")},
                           relations=[("along_z", "Axis"), ("coincident", "O", "Axis"), ("coincident", "P", "O"), ("along_y", "Foot"), ("along_z", "Bore"), ("along_y", "Top"), ("along_z", "Centre"),
                                      ("tangent", "Bore", "Round"), ("tangent", "Round", "Foot")],
                           dims={"Bore_R": ("y", "O", "R", 5.025), "Bore_Round_R": ("rad", "Round", 1), "Knob_Top_Z": ("z", "O", "U", 5), "Break_W": ("y", "S", "U", 0.5), "Break_A": ("angle", "Bore", "Break", 135)},
                           why={"Bore_R": "bore D10.05 on the D10 shoulder"})
    revolve_named(d, s, "Cut_Bore", cut=True)
    d.ClearSelection2(True)
    es = [e for e in cast(bodies(d)[0], "IBody2").GetEdges() if ring(e) in ((8.0, 0.0), (9.0, 5.0))]
    assert len(es) == 2, len(es)
    for e in es:
        assert cast(e, "IEntity").Select4(True, None)
    f = cast(d.FeatureManager, "IFeatureManager").InsertFeatureChamfer(0, 1, 0.3e-3, math.pi / 4, 0, 0, 0, 0)
    cast(f, "IFeature").Name = "Chamfer1"
    dim_rename(d, "D1@Chamfer1", "Edge_W")
    dim_rename(d, "D2@Chamfer1", "Edge_A")
    rename(d, "Sketch1", "Sketch_Knob")


def shoulder_screw(d):
    """ISO 7379 D10 x 12, M8, from his M6x16: head D16 x 7, hex 5."""
    set_dim(d, "D3@Sketch1", value_mm=7)
    set_dim(d, "D4@Sketch1", value_mm=8)
    sketch_edit(d, "Sketch1", remove=["Line3", "Line4", "Line5"],
                points={"A": (5, -7), "B": (5, -19), "C": (4, -19), "D": (4, -32), "Line6.start": (0, -32)},
                entities={"Seat": ("line", "Line2.end", "A"), "Shoulder": ("line", "A", "B"), "Step": ("line", "B", "C"), "Thread": ("line", "C", "D"), "End": ("line", "D", "Line6.start")},
                relations=[("along_y", "Seat"), ("along_z", "Shoulder"), ("along_y", "Step"), ("along_z", "Thread"), ("along_y", "End")],
                dims={"Shoulder_R": ("y", "O", "A", 5), "Shoulder_L": ("len", "Shoulder", 12), "Thread_R": ("y", "O", "C", 4), "Thread_L": ("len", "Thread", 13)})


def nut(d):
    set_dim(d, "D1@Sketch1", value_mm=13)
    set_dim(d, "D2@Sketch1", value_mm=6.65)
    set_dim(d, "D1@Boss-Extrude1", value_mm=6.8)


def washer(d):
    set_dim(d, "D2@Sketch1", value_mm=24)
    set_dim(d, "D1@Sketch1", value_mm=8.4)
    set_dim(d, "D1@Boss-Extrude1", value_mm=2)
