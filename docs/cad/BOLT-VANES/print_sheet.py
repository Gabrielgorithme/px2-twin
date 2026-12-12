"""BOLT-VANES: one-page print-and-glue sheet for BoltFletch (saddle + three vanes) and its stop gauge.

    C:/Users/gabri/.venvs/px2-twin/Scripts/python.exe docs/cad/BOLT-VANES/print_sheet.py

Writes print_and_glue.svg (A4 landscape, mm) next to this file. Every number is the CAD part's
(BoltFletch.SLDPRT, BOLT-VANES session 2): bore 5.1, wall 0.6, saddle cut flat 1.0 above the axis, 36 long,
trailing edge xi 29.0 from the tang rear face, vanes 0.8 at 0 / +-60 deg, tip radius 10.5, tip chord 12, root
chord 36 at r 2.5. Gauge geometry is this task's design (assumed).
BOLT-NOCK (2026-12-11): rod machining block added (Bolt_B250 D3 per configuration, Cut-NockGroove).
"""
from __future__ import annotations

import math
from pathlib import Path

HERE = Path(__file__).resolve().parent

RI, RO, H_CUT, L_S, XI_TE = 2.55, 3.15, 1.0, 36.0, 29.0
R_ROOT, R_TIP, T_V, C_TIP, C_ROOT = 2.5, 10.5, 0.8, 12.0, 36.0
R_ROD = 2.5
GAUGE_IN, GAUGE_WALL, TANG_SLOT_W = XI_TE, 4.0, 2.6

out: list[str] = []


def line(x1, y1, x2, y2, w=0.25, dash=None, col="#000"):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    out.append(f'<line x1="{x1:.3f}" y1="{y1:.3f}" x2="{x2:.3f}" y2="{y2:.3f}" stroke="{col}" stroke-width="{w}"{d}/>')


def poly(pts, w=0.3, fill="none", col="#000"):
    p = " ".join(f"{x:.3f},{y:.3f}" for x, y in pts)
    out.append(f'<polygon points="{p}" fill="{fill}" stroke="{col}" stroke-width="{w}"/>')


def text(x, y, s, size=2.6, anchor="start", bold=False):
    b = ' font-weight="bold"' if bold else ""
    out.append(f'<text x="{x:.2f}" y="{y:.2f}" font-family="Arial" font-size="{size}" text-anchor="{anchor}"{b}>{s}</text>')


def section(cx, cy, k):
    """Section A-A (looking forward, +y to the left as in frame B seen from behind... drawn with +y right)."""
    # saddle: annulus chord-cut at z = +H_CUT
    pts = []
    a0i, a0o = math.asin(H_CUT / RI), math.asin(H_CUT / RO)
    n = 60
    for i in range(n + 1):  # outer arc from right cut to left cut over the top
        a = a0o + (math.pi - 2 * a0o) * i / n
        pts.append((cx + k * RO * math.cos(a), cy - k * RO * math.sin(a)))
    for i in range(n + 1):  # inner arc back
        a = (math.pi - a0i) - (math.pi - 2 * a0i) * i / n
        pts.append((cx + k * RI * math.cos(a), cy - k * RI * math.sin(a)))
    poly(pts, fill="#f4c7a8")
    # vanes
    for phi in (0.0, 60.0, -60.0):
        p = math.radians(phi)
        ux, uy = math.sin(p), math.cos(p)  # radial direction (y right, z up)
        nx, ny = math.cos(p), -math.sin(p)
        h = T_V / 2
        q = [(RO - 0.05, -h), (R_TIP, -h), (R_TIP, h), (RO - 0.05, h)]
        poly([(cx + k * (r * ux + s * nx), cy - k * (r * uy + s * ny)) for r, s in q], fill="#f4c7a8")
    # rod (dashed) and axis
    out.append(f'<circle cx="{cx}" cy="{cy}" r="{k * R_ROD}" fill="none" stroke="#555" stroke-width="0.2" stroke-dasharray="1,0.6"/>')
    line(cx - k * 12, cy, cx + k * 12, cy, 0.15, "3,1,0.5,1", "#555")
    line(cx, cy + k * 4, cx, cy - k * 12, 0.15, "3,1,0.5,1", "#555")
    # print bed line
    line(cx - k * 4.5, cy - k * H_CUT, cx + k * 4.5, cy - k * H_CUT, 0.4, None, "#1f5fa8")
    text(cx + k * 4.7, cy - k * H_CUT + 1, "print bed (flat faces, 1.0 above axis)", 2.2)
    text(cx, cy + k * 4 + 4, "Section A-A, looking forward, scale 4:1", 2.8, "middle", True)
    text(cx + k * 3.3, cy - k * 2.2, "bore Ø5.1, wall 0.6", 2.2)
    text(cx + k * 0.6, cy - k * 10.9, "top vane, r 10.5", 2.2)
    text(cx + k * 7.9, cy - k * 5.6, "60°", 2.2)
    text(cx - k * 9.8, cy - k * 5.6, "60°", 2.2)
    text(cx - k * 11, cy + k * 2.4, "vanes 0.8 thick, root fused into the saddle wall", 2.2)


def side(x0, y0, k):
    """Side view of the bolt rear and the fletch (top vane planform), x from the tang rear face."""
    # rod outline (tang 18 long, shaft beyond); only xi 0..70 shown
    line(x0, y0 - k * 2, x0 + k * 18, y0 - k * 2, 0.25)
    line(x0, y0 + k * 2, x0 + k * 18, y0 + k * 2, 0.25)
    line(x0 + k * 18, y0 - k * 2.5, x0 + k * 70, y0 - k * 2.5, 0.25)
    line(x0 + k * 18, y0 + k * 2.5, x0 + k * 70, y0 + k * 2.5, 0.25)
    line(x0 + k * 18, y0 - k * 2.5, x0 + k * 18, y0 + k * 2.5, 0.25)
    line(x0, y0 - k * 2, x0, y0 + k * 2, 0.4)
    line(x0 + k * 70, y0 - k * 2.5, x0 + k * 70, y0 + k * 2.5, 0.15, "1,1")
    text(x0 + k * 9, y0 + 1, "tang (flats vertical)", 2.0, "middle")
    # saddle: from xi 29 to 65, from z 1.0 (cut) to 3.15
    poly([(x0 + k * XI_TE, y0 - k * H_CUT), (x0 + k * (XI_TE + L_S), y0 - k * H_CUT),
          (x0 + k * (XI_TE + L_S), y0 - k * RO), (x0 + k * XI_TE, y0 - k * RO)], fill="#f4c7a8")
    # top vane planform: TE at xi 29 from r 3.15 to 10.5, tip chord 12, LE line to root chord 36 at r 2.5
    le_at = lambda r: XI_TE + C_TIP + (C_ROOT - C_TIP) * (R_TIP - r) / (R_TIP - R_ROOT)
    poly([(x0 + k * XI_TE, y0 - k * RO), (x0 + k * XI_TE, y0 - k * R_TIP), (x0 + k * (XI_TE + C_TIP), y0 - k * R_TIP),
          (x0 + k * le_at(RO), y0 - k * RO)], fill="#f4c7a8")
    line(x0 - 3, y0, x0 + k * 72, y0, 0.15, "3,1,0.5,1", "#555")
    # dimensions
    yd = y0 - k * R_TIP - 6
    line(x0, y0 - k * 2, x0, yd - 1, 0.15)
    line(x0 + k * XI_TE, y0 - k * R_TIP, x0 + k * XI_TE, yd - 1, 0.15)
    line(x0, yd, x0 + k * XI_TE, yd, 0.2)
    text(x0 + k * XI_TE / 2, yd - 1, "29.0 tang rear face → saddle and vane trailing edges", 2.3, "middle", True)
    line(x0 + k * (XI_TE + L_S), y0 - k * RO, x0 + k * (XI_TE + L_S), yd + 4, 0.15)
    line(x0 + k * XI_TE, yd + 4, x0 + k * (XI_TE + L_S), yd + 4, 0.2)
    text(x0 + k * (XI_TE + L_S / 2), yd + 3.4, "saddle 36.0", 2.2, "middle")
    text(x0 + k * (XI_TE + 6), y0 - k * R_TIP - 1, "tip chord 12.0", 2.2, "middle")
    text(x0 + k * (XI_TE + 0.5), y0 - k * 6.5, "8 high", 2.2)
    text(x0 + k * 36, y0 + k * 2.5 + 5, "Side view (bolt in its gauge position), scale 2:1; ±60° vanes hidden", 2.8, "middle", True)


def gauge(x0, y0, k):
    """Stop gauge, side section on the centre plane: U channel r 2.55, end wall with tang slot, two teeth."""
    zb = -4.0  # gauge bottom below the axis
    # body: end wall (behind the rear face) + channel floor to the front face at xi 29
    poly([(x0 - k * GAUGE_WALL, y0 - k * zb), (x0 + k * GAUGE_IN, y0 - k * zb), (x0 + k * GAUGE_IN, y0 + k * RI),
          (x0, y0 + k * RI), (x0, y0 - k * 5.0), (x0 - k * GAUGE_WALL, y0 - k * 5.0)], fill="#d8e4f2")
    # teeth either side of the top-vane slot: forward of the front face, z 3.4..9.0
    poly([(x0 + k * GAUGE_IN, y0 - k * 3.4), (x0 + k * (GAUGE_IN + 5), y0 - k * 3.4), (x0 + k * (GAUGE_IN + 5), y0 - k * 9.0),
          (x0 + k * (GAUGE_IN - 3), y0 - k * 9.0), (x0 + k * (GAUGE_IN - 3), y0 - k * 3.4)], fill="#d8e4f2")
    line(x0 + k * (GAUGE_IN - 3), y0 - k * 3.4, x0 + k * (GAUGE_IN - 3), y0 + k * RI, 0.3)
    line(x0 - 3, y0, x0 + k * (GAUGE_IN + 7), y0, 0.15, "3,1,0.5,1", "#555")
    text(x0 - k * GAUGE_WALL / 2, y0 - k * 5.0 - 1.5, "end wall at 0; rear 18: slot 2.6 wide, floor 2.05 below axis (tang flats)", 2.1, "middle")
    text(x0 + k * GAUGE_IN / 2, y0 + k * RI + 4, "U channel R2.55 (Ø5.1), floor on the axis −2.55", 2.1, "middle")
    text(x0 + k * (GAUGE_IN + 1), y0 - k * 9.0 - 1.5, "two teeth, slot 0.9 for the top vane", 2.1, "middle")
    line(x0, y0 - k * zb + 3, x0 + k * GAUGE_IN, y0 - k * zb + 3, 0.2)
    text(x0 + k * GAUGE_IN / 2, y0 - k * zb + 7, "29.0 end wall → front face (= ξ 29)", 2.3, "middle", True)
    text(x0 + k * GAUGE_IN / 2, y0 - k * zb + 12, "Stop gauge (print in PLA, open side up), centre section, scale 2:1", 2.8, "middle", True)


def main():
    W, H = 297, 210
    out.append(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}mm" height="{H}mm" viewBox="0 0 {W} {H}">')
    out.append(f'<rect x="5" y="5" width="{W - 10}" height="{H - 10}" fill="white" stroke="#000" stroke-width="0.5"/>')
    text(10, 13, "PX2 BoltFletch: print and glue (BOLT-VANES, 2026-12-11)", 4.2, bold=True)
    text(10, 18, "PLA, 0.4 nozzle, 0.12 layers, 2 perimeters (the 0.6 wall and 0.8 vanes are solid), 100 % infill; "
         "part 556 mm³ ≈ 0.69 g + ≈ 0.06 g CA. Fits every bolt (B154 / B250 / B400: same Ø5 shaft).", 2.6)
    section(60, 85, 4.0)
    side(125, 62, 2.0)
    gauge(52, 152, 2.0)
    steps = [
        "1. Print the fletch standing on its two flat faces (arch and vanes up). No supports.",
        "2. Bore check: it must slide on a Ø5 shaft with light friction; open it with a hand-held 5.1 drill if tight.",
        "   (the opening below is 4.69 wide: slide the saddle on over the bolt tip, do not snap it over the shaft)",
        "3. Print the stop gauge. Lay the bolt in it: tang in the end-wall slot (flats vertical),",
        "   rear face against the end wall, shaft in the U channel.",
        "4. Degrease the shaft from 29 to 65 mm ahead of the rear face (IPA).",
        "5. Slide the fletch on from the tip, top vane up, back until its rear face touches the",
        "   gauge front face with the top vane in the 0.9 slot between the teeth: ξ 29.0, top vane",
        "   on the tang flats, ±60° vanes follow by themselves.",
        "6. Wick thin CA at both saddle ends (≈ 0.02 g per vane in the mass count), 1 min, lift out.",
        "7. Check: trailing edges 29.0 ± 0.3 from the rear face (calipers); top vane plane = tang flat plane.",
        "8. Weigh: complete bolt 154 / 250 / 400 gr ± 2 % (rod cut net of the fletch).",
    ]
    for i, s in enumerate(steps):
        text(125, 100 + 5.0 * i, s, 2.35)
    text(125, 168, "Clearances in PX2 Load (CAD): BoltHoldArm 2.13, NutV2 26.8 static (≥ 21.5 swept),", 2.2)
    text(125, 172, "string 7.13 at the latch, BoltGuide 1.72 minimum over the whole stroke.", 2.2)
    # BOLT-NOCK: the rod (Bolt_B250.SLDPRT, configurations B154 / B250 / B400)
    text(10, 178, "Rod machining (Bolt_B250, BOLT-NOCK 2026-12-11): overall length rear face to tip, Ø5, cone 10, "
         "tang 18 long, 2.5 thick (flats), 4.0 high, R1.25 full-round rear end in plan", 2.4, bold=True)
    text(10, 183, "B154 7075-T6: 183.0  ·  B250 Ti-6Al-4V: 193.3  ·  B400 C45 / 1045: 179.0 mm (± 0.2). Rod 9.23 / "
         "15.45 / 25.18 g; with the fletch (0.75 g) 154 / 250 / 400 gr.", 2.4)
    text(10, 188, "Nock groove (all three): tang lying on a flat, Ø3 end mill (tool axis across the flats), side cut into "
         "the rear face: groove R1.5, 0.35 deep at the apex,", 2.4)
    text(10, 193, "tool axis 0.45 below the bolt axis (toward the BoltGuide side) and 1.15 behind the rear face apex; "
         "chord z -1.41..+0.51 about the axis, runs out at |y| 0.87.", 2.4)
    text(10, 198, "Break both groove edges ≈ R0.2 (stone or fine file), no burr on the string side. Check: groove "
         "centre 0.45 ± 0.1 below the axis (loupe / height gauge on the flats).", 2.4)
    out.append("</svg>")
    (HERE / "print_and_glue.svg").write_text("\n".join(out) + "\n", encoding="utf-8", newline="\n")
    print("wrote", HERE / "print_and_glue.svg")


if __name__ == "__main__":
    main()
