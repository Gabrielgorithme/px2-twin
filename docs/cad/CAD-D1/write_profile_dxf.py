"""Write the wire-EDM profile of the steel nut (NutV2 Sketch1 read back from SolidWorks) as an R12 DXF.

  python docs/cad/CAD-D1/write_profile_dxf.py docs/cad/CAD-D1/nut_readback.json <out.dxf>
Frame: part model x, y (x = -sketch v, y = sketch u), origin on the bore centre, mm. That is the drawing's main view,
within 0.75 deg of frame B (x forward, z up). Lines, arcs (CCW from start to end angle) and the bore circle only.
"""
import json, math, sys


def xy(p):
    return (-p[1], p[0])


def main(src, out):
    segs = [s for s in json.load(open(src)) if not s.get("cons")]
    ents = []
    for s in segs:
        if s["t"] == "line":
            (x0, y0), (x1, y1) = xy(s["p0"]), xy(s["p1"])
            ents.append(["LINE", "8", "PROFILE", "10", x0, "20", y0, "30", 0.0, "11", x1, "21", y1, "31", 0.0])
        elif s.get("circle"):
            cx, cy = xy(s["c"])
            ents.append(["CIRCLE", "8", "PROFILE", "10", cx, "20", cy, "30", 0.0, "40", s["R"]])
        else:
            (cx, cy), a, b = xy(s["c"]), xy(s["p0"]), xy(s["p1"])
            a0 = math.degrees(math.atan2(a[1] - cy, a[0] - cx)); a1 = math.degrees(math.atan2(b[1] - cy, b[0] - cx))
            if s["dir"] < 0:          # clockwise in the sketch -> swap ends for the CCW DXF arc
                a0, a1 = a1, a0
            ents.append(["ARC", "8", "PROFILE", "10", cx, "20", cy, "30", 0.0, "40", s["R"], "50", a0 % 360, "51", a1 % 360])
    lines = ["0", "SECTION", "2", "HEADER", "9", "$INSUNITS", "70", "4", "0", "ENDSEC", "0", "SECTION", "2", "ENTITIES"]
    for e in ents:
        lines += ["0", e[0]]
        for k in range(1, len(e), 2):
            v = e[k + 1]
            lines += [e[k], f"{v:.9f}" if isinstance(v, float) else str(v)]
    lines += ["0", "ENDSEC", "0", "EOF"]
    with open(out, "w", newline="\n") as f:
        f.write("\n".join(lines) + "\n")
    print(out, len(ents), "entities")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
