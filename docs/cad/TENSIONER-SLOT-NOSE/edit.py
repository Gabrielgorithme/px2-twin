"""TENSIONER-SLOT-NOSE: the edit of Components/Tensioner.SLDPRT, run inside SolidWorks (sw_run_script), the part open alone.
Sketch10 D2, the outer radius round the knob slot's end, 7.45 -> 10.0 mm; every other dimension and feature follows.
Set the value first and rebuild once on the freshly opened file: on copies where fillet_record / inventory had opened Chamfer1
before the change, or where the value went through 7.5, Chamfer1 lost 4 of its 68 edges and repairing it by script crashed
SolidWorks. Saves only when the part is clean and its volume equals the solved copy's."""
P = r"C:\Users\gabri\OneDrive\PX2\Components\Tensioner.SLDPRT"
STEP = r"C:\PX2work\wt2\w1\docs\fe\inputs\Tensioner_2026-12-22_nose.step"
WANT = 21310.371
assert not list(docs()), "another document is open"
with opened(P) as d:
    d = as_specific(d)
    m = cast(d, "IModelDoc2")
    x = cast(m.Parameter("D2@Sketch10"), "IDimension")
    old = x.GetSystemValue3(1, None)[0] * 1e3
    x.SetSystemValue3(0.010, 1, None)
    m.ForceRebuild3(False)
    c = part_check(d)
    print("D2", old, "->", x.GetSystemValue3(1, None)[0] * 1e3, c)
    assert c["clean"] and c["bodies"] == 1 and abs(c["volume_mm3"] - WANT) < 0.01, "not as the solved copy: nothing saved"
    print(save_verified(d))
rb = {}
with opened(P) as d:                      # read back from disk
    d = as_specific(d)
    m = cast(d, "IModelDoc2")
    c = part_check(d)
    rb = dict(volume_mm3=c["volume_mm3"], mass_g=c["mass_g"], bodies=c["bodies"], feature_errors=c["feature_errors"],
              whats_wrong=c["whats_wrong"], underdefined_sketches=c["underdefined_sketches"], material=c["material"], dims_mm={})
    for q in ("D2@Sketch10", "D3@Sketch10", "D7@Sketch10", "D1@Sketch7", "D4@Sketch7", "D5@Sketch7", "D12@Sketch6",
              "D1@Fillet_RearCornerEdge", "D1@Fillet25", "D1@Fillet_RootIn", "D1@Fillet_RootOut"):
        rb["dims_mm"][q] = round(cast(m.Parameter(q), "IDimension").GetSystemValue3(1, None)[0] * 1e3, 4)
    print(export_step(d, STEP))
    new = inventory(d)
with opened(r"C:\PX2work\wt2\w1\scratch\tn\probe.SLDPRT") as d:      # byte copy of the file before the edit
    rb["inventory_diff"] = inventory_diff(inventory(as_specific(d)), new)["items"]
json.dump(rb, open(r"C:\PX2work\wt2\w1\docs\cad\TENSIONER-SLOT-NOSE\readback.json", "w", newline="\n"), indent=1)
print(rb)
print("open after:", [t.GetTitle() for t in docs()])
