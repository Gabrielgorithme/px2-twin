"""CARRIAGE-TAPE-CAD, both carriage plates and the spacer between them. Runs inside SolidWorks (sw_run_script).
state["tape_root"]: CAD folder (a copy, or his own for the replay); state["tape_save"]: save at the end.
Lane 1.90 -> 2.25: one dimension, the depth of the plate's first extrusion (outer face fixed on the Top Plane, so only the inner face moves; head and tooth
start at their own offsets from that same plane and stay). Right plate is a mirror of the left one: it follows; its round 1.2 -> 1.0. Spacer 7.80 -> 8.00."""
ROOT = state["tape_root"]
def tbl(d):
    zs = {}
    for fa, _ in find_faces(d, "plane"):
        pp = cast(cast(fa, "IFace2").GetSurface(), "ISurface").PlaneParams
        if abs(pp[2]) > 0.9999:
            k = round(pp[5] * 1e3, 3); zs[k] = round(zs.get(k, 0) + cast(fa, "IFace2").GetArea() * 1e6, 1)
    return sorted(zs.items())
def named(d, old, new, note):
    dim_rename(d, old, new)
out = {}
JOB = {"PlateSliderV3": [("D1@Boss-Extrude1", 2.25, "Lane_T"), ("D1@Plane2", 7.85, "LaneToMiddle")],
       "PlateSliderV3_M": [("D1@Fillet_LaneToHead_R1.2", 1.0, "LaneToHead_R")],
       "SliderSpacer": [("D1@Boss-Extrude1", 8.0, "Spacer_W")]}
for n, L in JOB.items():
    d = activate(open_doc(ROOT + "\\Components\\" + n + ".SLDPRT"))
    i0, z0, v0 = inventory(d), tbl(d), mass(d)["volume_mm3"]
    e0 = whats_wrong(d)
    with quiet():
        for dn, v, new in L:
            print(n, dn, set_dim(d, dn, value_mm=v)); dim_rename(d, dn, new)
        if n == "PlateSliderV3_M": feature(d, "Fillet_LaneToHead_R1.2").Name = "Fillet_LaneToHead_R1.0"
        rebuild(d)
    print(n, "volume", v0, "->", mass(d)["volume_mm3"], "bodies", len(bodies(d)), "errors before/after", len(e0), len(whats_wrong(d)))
    print("  faces across the thickness", z0, "->", tbl(d))
    print("  diff", inventory_diff(i0, inventory(d)))
    print("  check", part_check(d))
    if state.get("tape_save"): print(save_verified(d))
    out[n] = [v0, mass(d)["volume_mm3"]]
result = out
