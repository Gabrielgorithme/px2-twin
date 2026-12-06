# MID-BR design: MidPlateV2 stow groove, outer through-cut, FrontSpacer notch (for CAD-STOW)

Frame B (mm): x forward, z up, |y| from the centre plane. All outlines are x-z profiles, simplified to 0.05 mm and
kept outside the swept volume (`docs/carriage/MID-BR/groove_outline.json`, made by `groove_outline.py`). Draw them as
lines and tangent arcs (no splines) that stay outside the listed polygon by at most 0.1 mm; every internal corner of a
cut (seen along y) is R1.1 or larger (Gabriel's Ø2 end mill). Where an outline runs in air (slot, MidPocket, above
the body top z 23.0) it can be simplified freely: only the edges in material matter. Both sides (part and mirror).

## 1. Material change: SliderBody_MidPlateV2 and its mirror → 7075-T6
- Material 7075-T6 (plate, B209 T651 minimum Sy 455 MPa used). Was 6061-T6. No other change to the part's existing
  geometry. Why: handoff `docs/handoffs/MID-BR.md`, decision D1.

## 2. MidPlateV2 stow groove (both sides), a pocket from the inner face
- Depth: from the inner face |y| 3.50 to a flat floor at **|y| 6.20** (2.70 deep; 1.30 mm web left). Flat end mill
  Ø2; a corner-radius end mill (floor corner R ≤ 0.5) is allowed and slightly better (a R0.5 floor round enters the
  0.3 × 0.3 clearance corner by 0.21 mm on the diagonal, leaving ≥ 0.2 mm to a sharp tooth edge).
- Profile: the as-drawn tooth's stow sweep + 0.3 mm (CAD-CARW's 66.1 mm²), plus the knife-edge fin trim (1.83 mm²:
  the full-depth material between groove and curved slot that is under 1.0 mm wide is removed, so the groove opens
  into the slot between B (−11.81, 18.81) and (1.39, 9.43), i.e. 10°…60° from vertical about the arc centre
  (−15.192, 0)), plus R1.1 corner rounds placed toward the air (0.44 mm²). Area in material **68.41 mm²**,
  B x −24.33…+4.80, z 9.67…23.00.
- Polygon (B x, z), closed:
  (2.22, 10.68) (1.45, 10.19) (1.33, 10.00) (1.33, 9.74) (1.47, 9.47) (1.39, 9.43) (0.76, 10.51) (−0.38, 12.07)
  (−1.68, 13.50) (−3.11, 14.80) (−4.67, 15.95) (−6.34, 16.93) (−8.10, 17.74) (−9.93, 18.37) (−11.81, 18.81)
  (−11.80, 18.89) (−11.37, 18.87) (−11.13, 19.05) (−11.06, 19.39) (−11.26, 19.68) (−14.14, 20.89) (−17.00, 21.77)
  (−20.08, 22.42) (−22.25, 22.74) (−24.58, 22.96) (−24.58, 23.05) (−8.96, 23.05) (−8.95, 22.80) (−8.81, 22.56)
  (−6.80, 21.31) (−4.97, 19.98) (−3.24, 18.52) (−1.63, 16.92) (−0.14, 15.21) (1.71, 12.78) (2.27, 12.23)
  (4.39, 10.83) (4.59, 10.79) (5.03, 10.87) (4.84, 10.74) (4.48, 10.22) (3.95, 9.97) (3.53, 9.97) (3.14, 10.12)
  (2.83, 10.41) (2.66, 10.73) (2.57, 10.75) (2.22, 10.68)
- Reading it: the edge from (1.39, 9.43) to (−11.81, 18.81) lies on the curved slot's outer flank R19.1 (draw it as
  that arc, i.e. the groove is open to the slot there); the edge from (−8.96, 23.05) to (2.27, 12.23) runs along the
  MidPocket's rear wall (open to the pocket); the top edge z 23.05 is above the body top (open). The edges in
  material are: the top-strip curve (−11.26, 19.68) → (−24.58, 22.96) (the groove's rear tail, a smooth convex
  curve: one or two arcs), the blunt fin end (−11.81, 18.81) → (−11.26, 19.68) (R ≥ 0.5 convex end), and the
  lower-front corner (2.22, 10.68) → (5.03, 10.87) at the MidPocket's lower-front corner (R1.1 internal round).
- Suggested dimensions: floor |y| 6.20 from the inner face (2.70 deep); rear tail end x −24.58 at the top edge; fin
  end on the flank at 10.2° from vertical about the slot arc centre; lower-front round R1.1.

## 3. Outer-layer through-cut (both sides): local enlargement of the through MidPocket
The head's outer part (|y| 5.90–8.10) sweeps the outer layer |y| 6.20–7.50 in two small places. Cut them through the
whole plate (they lie inside the groove footprint, so from the inner face it is the same set-up) and through the
IgliCoating strip on the outer face (its own Cut-MidPocket gets the same outline).
- Piece A, lower-front corner of the MidPocket, **2.64 mm²**, B x 0.34…4.94, z 10.00…14.48 (0.3 clearance + R1.1):
  (0.24, 14.71) (1.71, 12.78) (2.27, 12.23) (4.29, 10.88) (4.71, 10.80) (5.12, 11.02) (5.16, 10.97) (4.98, 10.82)
  (4.74, 10.36) (4.42, 10.10) (3.88, 9.95) (3.46, 10.03) (2.98, 10.31) (2.73, 10.65) (2.61, 11.14) (0.16, 14.66)
  (0.24, 14.71). It moves the pocket's lower wall by at most 1.05 mm; the existing R0.5 corner there becomes R1.1.
- Piece B, top-rear corner of the MidPocket, **0.19 mm²**, B x −9.87…−8.56, z 22.34…23.00: (−8.96, 23.05)
  (−8.87, 22.63) (−8.33, 22.26) (−8.37, 22.18) (−9.84, 22.94) (−10.12, 22.96) (−10.12, 23.05). A small chamfer-like
  relief of the pocket's top-rear corner (draw as a line or R ≥ 1.1 arc that contains it).
- Bridge left in the outer layer (radial width from the slot flank to the pocket): ≥ **1.83 mm** at 50–61° (was
  1.98 as drawn; CAD-S's 1.966 flag). Flagged: under 2.0 mm, accepted by the FE check (handoff section 3).

## 4. FrontSpacer tuck-in notch (both sides), through its thickness
- Swept as-drawn PlateSliderV3 (lane |y| 8.1–10.0) + 0.5 mm against FrontSpacer (|y| 7.5–10.5): **34.57 mm²** (CAR-W
  34.1), B x 6.35…10.93, z 1.20…17.58, open at the rear face x 6.40. Cut through the whole thickness (a profile
  notch: one set-up; a partial-thickness pocket would leave a 0.5 mm skin and need a second set-up).
- Polygon: (6.51, 1.52) (6.44, 1.20) (6.35, 1.20) (6.35, 11.02) (6.97, 11.79) (7.44, 12.64) (7.77, 13.56)
  (7.93, 14.51) (7.93, 15.49) (7.77, 16.44) (7.38, 17.55) (7.46, 17.58) (8.99, 14.88) (9.61, 13.53) (10.32, 11.68)
  (10.65, 10.40) (10.89, 9.96) (10.93, 9.54) (10.82, 9.13) (6.51, 1.52).
- Walls to the M3 clearance holes (Ø3.18 at (10.3, 18.0) and (9.5, 1.0)): **1.10 and 1.32 mm**. Flagged: under
  2.0 mm. The spacer is clamped in compression by the M3x25s; these walls carry no tension (same as CAR-W's 1.15/1.33).
- Material unchanged.

## 5. Checks for CAD-STOW after drawing
- Stowed pose and the whole swing (CAR-W CAD kinematics): carriage plate vs MidPlateV2, IgliCoating and FrontSpacer
  interference 0 (CAD-CARW measured 46.96 / 0.38 / 46.18 mm³ before these cuts); least clearance ≥ 0.25 mm.
- `flat_mill_check(d, "all")` on MidPlateV2 (inner face up) and FrontSpacer: no new FAIL (the groove pocket, the
  through-cuts and the notch all reach with Ø2; MidPlateV2's other inner-face features are the rear step, same set-up).
- MidPlateV2 volume before/after in the change log: expected about −(68.41 × 2.70 + 2.83 × 4.0) ≈ −196 mm³ per plate.
