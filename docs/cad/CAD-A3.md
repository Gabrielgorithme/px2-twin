# CAD-A3 change log: strings on the pick's poses, -y cable to CableKnob-2, Tensioner per TENS-ROOT2 (2026-12-04)

Backup before the first edit: `OneDrive\PX2\_backups\PX2_backup_2026-12-04_CAD-A3_run2.zip` (195 files, testzip None,
newer than every SolidWorks file at the start). Snapshot: `data/cad_snapshots/2026-12-04_CAD-A3_strings_tensioner.json`.
Positions of all 225 resolved components in Load and Preload before the edit: `docs/cad/CAD-A3/positions_before.json`.
String paths as numbers (reusable tool): `docs/cad/CAD-A3/string_paths.py` → `string_paths.json`. Decisions and what is
left: `docs/handoffs/CAD-A3.md`. Frame B, mm, deg; geometry from CAD (SolidWorks 33.5, nominal). PX2's Preload world is
B shifted −231.7238 in x; the shift is removed below.

Round 1 stopped on a SolidWorks hang (~12:17, while reading the string sketches through PX2). Round 2 (section 4) finished the job: PX2 re-saved at 12:26:10 with the knobs at (b), Preload checked, positions compared, Tensioner STEP exported. Final saves: `Tensioner.SLDPRT` 12:11:56, `A. Handles.SLDASM` 12:12:58, `PX2.SLDASM` 12:26:10. No file was renamed or deleted.

## 1. Strings (PX2 virtual parts, in context)

Each string sketch now references only parts that are not free in the pose it draws: the LeftCam / MirrorLeftCam
pitch outlines (converted top / bottom face edges of the lobe and cable layer, projected on a plane 2.1 mm from the
cam face, i.e. the groove centre), the NutV2 +y side face (a converted straight edge of that face, a y-reference that
a turn of the nut does not change), and the CableKnob R7.5 edge. All sketches are fully defined (status 3) with
design-intent dimensions; every segment is a line or an arc.

| Part | Plane(s) | Sketches | Path and dimensions |
|---|---|---|---|
| LoadPrimaryString | Plane1: 2.1 below the LeftCam lobe top face (z 25.417) | Sketch2 (main), Sketch10 (eye) | centre point on the part's y 0 plane, x_B −183.643 from the origin (the pick's full-draw string x); kink: virtual corner 1.5 from the NutV2 side face (y 3.3125 → 4.8125), R2.0 bend; tangent onto the R8 H1 hub; wrap R8, line, R6, line, R33 to the fixed point (R33/R10); R10 to the leave point; tail 19.82; throat 12.0 from the R4.0 post centre; eye legs tangent to R4.0 (Sketch10: legs + 218.9° wrap). Sweeps Ø3 (circular profile), Mirror1 about y 0 |
| PreloadPrimaryString | Plane1: 2.1 below the lobe top face (z 25.450) | Sketch11, Sketch12 | free string along y from the y 0 plane, tangent to R8 at its front point; same wrap, tail, throat and eye |
| LoadSecondaryString | Plane1: 2.1 above the cable-layer bottom face (z 21.217); Plane2: 2.0 above the CableKnob-1 base (z 20.0, the knob groove) | Sketch2 (+y), Sketch13 (−y), Sketch14/15 (H1 eyes), Sketch16/17 (knob eyes) | knob eye throat 14.0 from the knob centre on the span line through the knob centre, span tangent to R11, R11 wrap to the fixed point (tangent from the H1 centre), lead, throat 12.0 from H1, legs tangent to the R8 pitch (263.6° wrap); knob eye legs tangent to R7.5 (Plane2). **−y side drawn to CableKnob-2 and MirrorLeftCam-1 themselves** (the old Mirror2 about y 0 is gone). Six sweeps Ø3 |
| PreloadSecondaryString | Plane1 (z 21.250), Plane2 (z 20.0) | Sketch45–50 | same construction at brace |

Removed (broken or superseded, replaced by the above): in the Load primary the old spline sketch content and the
corrupt Sweep1 (re-created, Mirror1 re-created with it); in the secondary strings Sweep1–5, Mirror2 (wrong mirror about
y 0), 3DSketch1/3, Sketch3/5/6 and the old mid-plane / two-face planes that could not be redefined (re-created with the
same names where kept). PX2 rebuilt with only the pre-existing `MirrorA. Cam-3` warning in Load and Preload.

### Lengths (cord centre line) against STR-03 section 8

`cad_read` = read from the CAD sketches; `(b)` = `string_paths.py` on CAD-read positions with the knobs at (b) (the tool
reproduces every `cad_read` value to 0.001 mm). `simulated` = STR-03 / TENS-OPT.

| Segment | CAD Load (full draw) | CAD Preload (brace) | STR-03 §8 / TENS-OPT | Difference, why |
|---|---|---|---|---|
| Primary half, centre → fixed point (as drawn, R2.0 bend) | **230.655** | **230.565** | Lp 230.573 | +0.082 / −0.008 mm. Load: bend R2.0 about the frozen nut's side face (3.3125 + 1.5 corner) vs the twin's R1.5 arc centred at y 3.5236 (the 12-01 CAD kink); sharp-corner value 230.984 |
| Fixed point → throat (R10 15.027 + tail 19.82) | 34.847 | 34.847 | 34.85 | 0.003 (rounding) |
| Primary eye loop (legs 2 × 11.314 + R4.0 wrap) | 37.912 | 37.912 | 37.91 | – |
| Cable, knob centre → R11 fixed point, knobs at (a), +y / −y | 160.861 / 160.812 | 160.860 / 160.791 | 160.87 | −0.01; −y 0.05–0.07 shorter: the knobs mirror about y −0.05, the cams about y 0 |
| Cable, knob centre → H1 eye throat, (a), +y | 168.859 | 168.858 | 168.87 | −0.011 |
| Cable lead (fixed point → throat) / H1 eye loop | 7.998 / 54.697 | same | 19.998 − 12.0 / 54.70 | – |
| **Cable, knob centre → fixed point, knobs at (b), +y / −y** | **157.943 / 157.901** | **155.331 / 155.266** | TENS-OPT (b) 157.58 | full draw +0.36 mm; brace −2.25 mm: CAD-A2's poses are the pick's poses for the anchor at (a); with the knob at F (0.53 mm from (b)) the solved full draw moves 0.67 mm / 0.45° and the brace 2.6 mm / 5.1° (TENS-OPT `slot_dial.json`, simulated), so the CAD's two poses no longer close on one cable length |
| Cable, knob centre → H1 throat, (b), +y | 165.941 | 163.328 | 165.58 | as above |
| Knob eye loop (throat 14.0, legs 2 × 11.82 + R7.5 wrap) | 55.685 | 55.685 | "as today's cable" | – |

At (a) the CAD's Load and Preload give the same cable length (160.86) and the same primary (230.57–230.66): the poses
are consistent with the pick. At (b) they differ by 2.6 mm on the cable; drawing the limbs in (b)'s poses is not in this
task (idea in the handoff).

The cable plane at the cam is the cam's cable-groove centre (z 21.217 Load) and the knob eye is in the knob groove
(z 20.0); the 1.217 mm step is taken at the knob throat. Effect on the drawn length: +0.006 mm (1.217² / 2 / 119),
negligible, checked.

## 2. Tensioner (Components\Tensioner.SLDPRT), TENS-ROOT2 section 6

Edited in place, originating features, saved after each step, zero rebuild errors at every save. Part frame: origin at
B(−247.487, −0.05, 23.0); dimensions "from the origin" in y are from the mirror plane y −0.05 (y 13.90 ↔ 13.95).

| # | Feature | Change |
|---|---|---|
| T1' | Sketch7 → Cut-Extrude1 | straight 5.0 slot → **dog-leg slot**: centre line F B(−189.98, 38.38) (57.507 / 38.43 from the origin), dial 7.158 at 167.005°, leg 5.000 at a 40.415° bend (C B(−196.955, 39.990), L B(−201.393, 37.687)), width R3.05 (×3 equal), outer bend arc R3.05 about C, inner corner sharp (139.6° material edge). Point **(b)** on the dial, 0.53 behind F: B(−190.496, 38.499) |
| T2'' + R2 | Sketch10 → Boss-Extrude5 | the old R7.5 ear outline → **wing T2'' + lower root block R2** in one profile: inner face y 13.90, front face x −203.50, concave R3.0 into the root line y 17.03, root line to x −195.50, inner edge tangent to R7.45 about F, R7.45 about F and C (equal, centres on the slot centre line), R9.45 about L, rear edge at 75.394° (dimensioned 104.606° to the inner face) tangent to R9.45. Extrusion 5.0 down + **0.1 up** (z 12.9–18.0; was z 12.9–17.9 under the S) |
| R1 | Sketch6 → Boss-Extrude4 | the S ear (z 23 → 13.9 "up to vertex") → **top root block R1**, Blind 5.1 (z 17.9–23.0): plate-front R16.5 arc (the old Fillet23, kept as sketch geometry, centre 61.5 / 3.314 from the origin) to y 9.0, line to (−201.20, 13.00) with **R3.0**, line to (−196.54, 15.50), inner-edge line (collinear with Sketch10) to y 19.50, outer face y 19.50, rear face collinear with the wing's rear edge, **R2.0** into the plate side y 10.5, closing inside the plate |
| D1 | Cut-Extrude5 + Sketch11, Fillet11, 14, 16, 17, 18, 19, 23, 25 | **deleted: the S-joggle** (its carving cut and its fillets). Boss-Extrude3 (the S top block, y 10.5 → 21.5) shortened 11.0 → **2.0**, inside R1 (deleting it removes Sketch6's plane) |
| F3 | new Fillet_RootIn, Fillet_RootOut (before Mirror1) | r_in **R1.5** at z 17.9 along R2's inner face, front face, R3.0 corner and the root line to x −195.50 (4 edges); r_out **R1.5** at z 18.0 along R1's outer face y 19.50 |
| F1 | Chamfer1 (re-created, same name) | 1.0 × 45° on 50 edges: wing outline top (z 18) and the whole lower-layer outline bottom (z 12.9), slot top, both wings |
| F1 | Chamfer2 (new) | 0.3 × 45° edge break on 10 convex vertical edges (R2 corners (−217.36, 13.9), (−203.5, 13.9), (−195.5, 17.03); R1 (−215.90, 19.5), (−193.82, 19.5); both sides) |
| – | Fillet21 (re-created, same name) | R2.5 on the plate's front top edge chain (front line + both R16.5 arcs), as before |
| T3' | material | 6061-T6 (SS) → **7075-T6 (SN)** |
| – | Sketch3, 5, 13 (untouched, under-defined before) | fully defined with `sketch_define` (nothing moved; added dims are as-built positions, some non-round) |

Result: volume 11968.745 → **15746.918 mm³**, mass **44.25 g** (7075-T6; TENS-ROOT2: 45.1 g without chamfers and the
plate-front round). Every sketch fully defined (`sketch_audit` empty).

`inventory_diff` against the before-inventory, every line:
- Fillet23 (R16.5), 14 (R5), 16 (R3), 17 (R5), 18 (R2.5), 19 (R4.5), 11 (R10, 2 edges), 25 (R2, 2 edges) disappeared:
  the S-joggle's fillets (D1). Fillet23's R16.5 plan arc is now in Sketch6 (concave R16.5 faces still 2).
- B-spline faces 38 → 9, blend 4 → 0, concave R5 2 → 0, convex R10 2 → 0, convex R3 2 → 0: the S fillets' faces.
- convex R7.5 2 → 0: the old ear nose about the knob, now R7.45 (×4) and R9.45 (×2).
- Chamfer1 4 → 50 edges, Fillet21 2 → 2 (re-created). New: Fillet_RootIn (4), Fillet_RootOut (1), Chamfer2 (10).

`flat_mill_check(d, "all")`: best set-up lying flat (tool along B z), 9 FAILs, all explained: the R1.5 r_in / r_out
fillets (×4 per side, horizontal concave rounds: TENS-ROOT2 §5 makes them with a Ø6 R1.5 corner-radius cutter in set-ups
1 and 2) and the rear block's R12 underside (Boss-Extrude1, unchanged). INFO: the r_in torus at the R3.0 corner (same
cutter), the M4×30 cross hole (set-up 3, unchanged). The 152° convex vertical edge at (−196.54, 15.5) has no 0.3 break
(SolidWorks refused it; a 152° edge needs none).

## 3. Assemblies

| Assembly | Change |
|---|---|
| A. Handles | `Coincident14` (knob base on the wing top) re-pointed to the new wing top face; `Concentric13` (knob to the old slot end) re-pointed to the (b) sketch point in Sketch7. CableKnob-1 → **B(−190.496, 38.499)**, CableKnob-2 (MirrorComponent1) → **B(−190.496, −38.599)**; screw, washer and nut follow their mates. Zero errors |
| PX2 | strings as section 1; re-saved 12:26:10 with the knobs at (b), only the `MirrorA. Cam-3` warning in Load and Preload (section 4) |

Interference after the knob move (Load, Tensioner + knobs + M6 hardware + strings against the 47 parts around them,
volumes mm³): nothing between the new root, wing, knobs or strings and any neighbour. Tensioner overlaps all lie in
features this task did not edit: M4x12 Countersunk-1/-2 32.3 each (riser screws in the Ø3.3 M4 tap-drill holes of
Cut-Extrude2: thread overlap, 4.01 mm² × 8.05 mm), M3x8 Countersunk-1/2/3 11.0–12.0 (BoltSpring screws in the Ø2.5 M3
tap-drill holes of Cut-Extrude6: 2.16 mm² × 5.5 mm), SliderBody_MidPlateV2-1 and its mirror 4.06 each (x −226.3…−220.2,
z 13.5–17.1: the rear block, behind R2 and below R1), HandleMiddle-1 3.24 (the rear face x −250.69), RiserLeft/Right
0.31. Preload: section 4.

## 4. Round 2 (same day, after the SolidWorks restart)

Backup first: `OneDrive\PX2\_backups\PX2_backup_2026-12-04_CAD-A3_run2_round2.zip` (301 files, testzip None, newer
than every SolidWorks file). No feature or sketch was edited in round 2.

- **External references option:** `swExternalReferencesDisable` reads **on** after the restart, as at the start of round 1.
- **PX2 re-saved with the knobs at (b)** (12:26:10). Load and Preload each rebuilt (`EditRebuild3`): only the
  pre-existing `MirrorA. Cam-3` warning, no mate in error in either configuration.
- **Nothing else moved:** against `positions_before.json`, in both configurations, only CableKnob-1/-2 and their
  M6x16 countersunk screws, M6 washers and M6 nuts moved, 10.8223 mm each (the (a) → (b) shift), rotation unchanged
  (< 3e-15). The other 217 components are within 1e-7 m.
- **Strings followed the knobs:** read as solid volume / (π·1.5²) (sketches were not read through PX2: that is where
  round 1 hung). Secondary string bodies Load 260.347 / 260.321, Preload 257.715 / 257.767 mm-equivalent. The bodies
  include the eye overlaps, so only the difference counts: Load − Preload 2.55–2.63 mm per body against
  `string_paths.py` at (b), 2.612 (+y) / 2.635 (−y). The in-context cable sketches re-solved to (b) as section 1's
  table gives. Primary 602.761 (Load) / 602.536 (Preload).
- **Interference in Preload** (Tensioner, knobs, M6 hardware and both strings against the 54 leaf parts whose boxes
  come within 2 mm): the same Tensioner overlaps as in Load (section 3: M4x12 32.308, M3x8 11.0–12.0,
  MidPlateV2 4.063, HandleMiddle 3.238, risers 0.313; all in features not edited), plus:
  - M6x16 Countersunk vs M6 Nut, 41.645 mm³ each side: the screw's thread in the nut's minor bore. This is the
    hardware model, not geometry from this task.
  - PreloadPrimaryString vs BoltGuide-1, 2.022 mm³ each side (B x −44.2, z 23.95–25.26). The walls stand into the
    string line at brace. This is BAL-05's wall cut (DESIGN_LOCK 6, done last; TWIN-1B: 1.86 mm), not this task's.
  - Primary string vs LeftCam / MirrorLeftCam, 0.15 mm³ in both Load and Preload, spread over the whole 57–70 mm wrap.
    That is a cross-section of about 0.002 mm²: the Ø3 cord touching the groove bottom along its pitch line, not a clash.

  The new root, wing, knobs and secondary strings touch no neighbour.
- **STEP:** `OneDrive\PX2\STEP\Tensioner.step` (AP214, 12:27:30, after the part's last save at 12:11:56;
  15746.918 mm³, zero rebuild errors, `sketch_audit` empty).
- Part files other than PX2 read "modified" after the configuration switches (rebuild only, no geometry change). They
  were **not** re-saved, which keeps the audit diff to the files this task edited.

## 5. Not done here

- The coordinator's method for strings (one external part per string built from `string_paths.py`'s numbers, no live
  references). The in-context strings now open, rebuild and save cleanly, and they meet the acceptance. The external
  parts are proposed as a separate task (handoff, ideas).
