"""TriggerLeft: the stop-pin slot goes into Sketch1, the outline it is milled with; TriggerRight, derived from it, follows.

Before: Boss-Extrude1 with the pivot hole, then `TriggerLeft slot`, a cut through the full height. After: Sketch1 draws the slot.
Both configurations are compared (Default, and RightBlank that TriggerRight is made from). Safety keyhole and Safety slot stay:
each is on in one configuration only. Same solids within 0.001 mm. Nothing is saved here (tools/cad_rehearse.py does that)."""
EDITS = ["Components/TriggerLeft.SLDPRT", "Components/TriggerRight.SLDPRT"]
PATCH = "TriggerLeft slot"
SKETCH = "SlotSketch"
CONFIGS = ["RightBlank", "Default"]           # the active one last
PIVOT = "slot about the pivot: pin circle and end positions from the solved trigger travel"


def in_slot(f):
    """The slot's own four faces in TriggerRight: made by another feature now, no mate uses them."""
    x = [v * 1e3 for v in cast(f, "IFace2").GetBox()]
    return x[0] > -9.6 and x[3] < -4.4 and x[1] > -3.0 and x[4] < 4.3


def show(d, cfg):
    d.ShowConfiguration2(cfg)
    rebuild(d)
    assert not whats_wrong(d), (cfg, whats_wrong(d))


def edit(root):
    d = open_doc(root + "/" + EDITS[0])
    right = open_doc(root + "/" + EDITS[1])
    rebuild(right)
    snap_right = shape_snapshot(right, keep=[f for b in body_list(right) for f in b.GetFaces() if not in_slot(f)])
    activate(d)
    snap = {}
    for cfg in CONFIGS:
        show(d, cfg)
        snap[cfg] = shape_snapshot(d, keep=[f for b in body_list(d) for f in b.GetFaces()
                                            if cast(cast(f, "IFace2").GetFeature(), "IFeature").Name != PATCH])
    r = sketch_edit(
        d, "Sketch1",
        points={"OutC": (0, 0, 0), "InC": (0, 0, 0), "UpC": (-6.898455, 1.793593, 0), "LowC": (-7.108377, -0.525968, 0), "OutLow": (-9.302379, -0.688308, 0),
                "OutUp": (-9.027665, 2.347186, 0), "InUp": (-4.769245, 1.24, 0), "InLow": (-4.914375, -0.363628, 0)},
        entities={"SlotOut": ("arc", "OutC", "OutLow", "OutUp", "cw"), "SlotUp": ("arc", "UpC", "OutUp", "InUp", "cw"),
                  "SlotIn": ("arc", "InC", "InUp", "InLow", "ccw"), "SlotLow": ("arc", "LowC", "InLow", "OutLow", "cw")},
        relations=[("concentric", "SlotOut", "Arc1"), ("concentric", "SlotIn", "Arc1"), ("tangent", "SlotOut", "SlotUp"), ("tangent", "SlotUp", "SlotIn"), ("tangent", "SlotIn", "SlotLow"),
                   ("tangent", "SlotLow", "SlotOut"), ("equal", "SlotUp", "SlotLow")],
        # the lower end sits on the pin point Sketch1 already holds, so two dimensions define the whole slot
        dims={"StopSlot_End_R": ("rad", "SlotUp", 2.2), "StopSlot_Up_Y": ("y", "Arc1.center", "UpC", 1.7936)},
        why={"StopSlot_Up_Y": PIVOT})
    assert r["status"] == 3 and not r["relations_not_added"], r
    for name, mm in (("StopSlot_End_R", 2.2), ("StopSlot_Up_Y", 1.7936)):       # 2 = in all configurations, so an edit moves both
        cast(d.Parameter(name + "@Sketch1"), "IDimension").SetSystemValue3(mm / 1e3, 2, None)
    rebuild(d)
    fold_delete(d, PATCH)
    if feature(d, SKETCH) is not None:
        fold_delete(d, SKETCH)
    out = {}
    for cfg in CONFIGS:
        show(d, cfg)
        out[cfg] = shape_compare(snap[cfg], d)
    rebuild(right)
    assert not whats_wrong(right), whats_wrong(right)
    out["TriggerRight"] = shape_compare(snap_right, right)
    assert all(q["ok"] for q in out.values()), out
    return {k: {n: q[n] for n in ("features", "max_gap_mm", "volume_change_mm3")} for k, q in out.items()}
