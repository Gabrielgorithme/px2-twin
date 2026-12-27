"""BODY-PINS 4 of 5, both carriage pins: his drawn head-and-clip pins get the sizes of the stock ejector pins (DIN 1530 A) with an E-clip against the outer pad;
the two loose 4 mm spacers leave A. Slider. Run after pivot_asm_edit.py (until then the lever pivot is the same file as the front pin).
The files keep their names (3x33 Dowel, 5x33 Dowel): the twin and the lists find them by it. NOT RUN YET: on a copy of the CAD folder first (sw_run_script)."""
EDITS = ["Fasteners/3mm/3x33 Dowel.SLDPRT", "Fasteners/5mm/5x33 Dowel.SLDPRT", "Assemblies/A. Slider.SLDASM"]
NEEDS = ["Components/*.SLDPRT", "Fasteners/**/*.SLDPRT"]
# his Sketch1: D1 head radius, D3 head height, D7 head to clip, D5 clip radius, D6 clip thickness, D2 tail past the clip            old, new, name
CLIP_IN = "groove 14.6 from the middle: 0.1 play on the 29.0 stack of the pads"
PINS = {EDITS[0]: {"D1": (2.5, 3.0, "Head_R"), "D3": (1.0, 3.0, "Head_H"), "D7": (33.0, 29.1, "Head_To_Clip"), "D5": (3.0, 3.15, "Clip_R"), "D6": (0.5, 0.6, "Clip_T"), "D2": (2.5, 1.5, "Tail")},
        EDITS[1]: {"D1": (4.0, 5.0, "Head_R"), "D3": (1.0, 3.0, "Head_H"), "D7": (33.0, 29.1, "Head_To_Clip"), "D5": (4.5, 4.65, "Clip_R"), "D6": (0.7, 0.7, "Clip_T"), "D2": (2.5, 1.5, "Tail")}}
SHANK = {EDITS[0]: 1.5, EDITS[1]: 2.5}
SPACERS = ["M3 4mm Thick Spacer-1", "M5 4mm Thick Spacer-2"]


def radii(d):
    return sorted({round(i["radius_mm"], 3) for _, i in find_faces(d, type="cylinder")})


def places(a):
    return {c.Name2: [round(v, 9) for v in cast(c.Transform2, "IMathTransform").ArrayData[:12]] for c in components(a, top_only=True)}


def edit(root):
    a = open_doc(root + "/" + EDITS[2])
    activate(a)
    assert not whats_wrong(a), whats_wrong(a)
    out, was = {}, places(a)
    for e, new in PINS.items():
        d = open_doc(root + "/" + e)
        activate(d)
        assert not whats_wrong(d), whats_wrong(d)
        got = {k: round(dim(d, k + "@Sketch1")["value_mm"], 4) for k in new}
        assert got == {k: v[0] for k, v in new.items()}, (e, got)
        for k, (_, v, _n) in new.items():
            set_dim(d, k + "@Sketch1", value_mm=v)
        assert not rebuild(d), whats_wrong(d)
        for k, (_, _v, n) in new.items():
            dim_rename(d, k + "@Sketch1", n, why=CLIP_IN if n == "Head_To_Clip" else "stock size")
        r = radii(d)
        assert len(body_list(d)) == 1 and {SHANK[e], new["D1"][1], new["D5"][1]} <= set(r), (e, r)
        out[e] = {"radii": r, "volume_mm3": mass(d)["volume_mm3"]}

    activate(a)
    a.ForceRebuild3(False)
    all_ = {m["name"]: [e["composant"] for e in m["entites"]] for m in mates(a)}
    theirs = {n for n, cs in all_.items() if any(x and x.split("/")[-1] in SPACERS for x in cs)}
    for n in SPACERS:
        a.ClearSelection2(True)
        assert comp(a, n).Select4(False, None, False) and cast(a.Extension, "IModelDocExtension").DeleteSelection2(0), n
    a.ForceRebuild3(False)
    assert set(all_) - {m["name"] for m in mates(a)} == theirs, "other mates went too"
    assert not whats_wrong(a), whats_wrong(a)
    now = places(a)
    # each pin's head lies on the left pad's outer face by its own mate; only the pins' origins may shift, by the head's height
    moved = {k: max(abs(p - q) for p, q in zip(was[k], now[k])) for k in now if max(abs(p - q) for p, q in zip(was[k], now[k])) > 1e-6}
    assert set(moved) <= {"3x33 Dowel-1", "5x33 Dowel-2"} and all(v < 0.0021 for v in moved.values()), moved
    for pin, pads in (("3x33 Dowel-1", ("2x2 Oblong Slider-1", "2x2 Oblong Slider-3")), ("5x33 Dowel-2", ("2x2 Oblong Slider-2", "2x2 Oblong Slider-4"))):
        out[pin] = {p: clearance(a, pin, p) for p in pads}
    return {**out, "mates_gone": sorted(theirs), "moved": moved}
