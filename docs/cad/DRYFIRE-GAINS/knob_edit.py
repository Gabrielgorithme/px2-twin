"""DRYFIRE-GAINS: cable knob, countersink one size smaller: mouth 12.6 -> 11.8 mm (same 90 deg cone, so it sits 0.4 mm higher).
The lip between the cable groove and the cone goes from 0.76 to 1.04 mm; the M6 head sits 0.4 mm higher."""
EDITS = ["Components/CableKnob.SLDPRT"]


def edit(root):
    d = open_doc(root + "/" + EDITS[0])
    mouth = "Near C'Sink Dia.@Sketch3"
    v0, grooves = mass(d)["volume_mm3"], len(find_faces(d, type="torus"))
    assert abs(v0 - 294.862) < 0.01, v0
    assert abs(dim(d, mouth)["value_mm"] - 12.6) < 1e-6
    set_dim(d, mouth, value_mm=11.8)
    assert not whats_wrong(d), whats_wrong(d)
    assert abs(dim(d, "Near C'Sink Angle@Sketch3")["value_deg"] - 90.0) < 1e-6
    assert abs(dim(d, "Thru Hole Dia.@Sketch3")["value_mm"] - 6.4) < 1e-6
    assert grooves and len(find_faces(d, type="torus")) == grooves      # cable groove untouched
    return {"volume_mm3": [v0, mass(d)["volume_mm3"]], "groove_faces": grooves}
