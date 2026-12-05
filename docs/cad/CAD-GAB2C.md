# CAD-GAB2C change log: midarm pocket over the trigger, strings into their subassembly (2026-12-05)

Scope (`run2/specs/CAD-GAB2BC.md`, CAD-GAB2C): CAD-GAB2 item 4 (midarm pocket) and the string part of item 8. The
PlateSliderV3 / MidPlate2 rub and the carriage travel check moved to CAD-CARW; PlateSliderV3 and its mirror were not
touched. Frame B, mm. Snapshot: `data/cad_snapshots/2026-12-05_CAD-GAB2C_midarm_strings.json`.

Backups: `OneDrive\PX2\_backups\PX2_backup_2026-12-05_CAD-GAB2C_run2.zip` (12:55, before round 1's first edit) and
`..._run2_round2.zip` (14:49, after round 1). Round 1 drew the pocket, made A. Strings and saved; it hit the time limit
before writing anything in git. Round 2 found a contact the round-1 pocket left, fixed it, ran the checks and wrote these files.
Scratch: `C:\PX2work\cad_scratch\cad_gab2c\` (`py\clr_s3b.py` sweep, `py\scan_s3b.py` stress, `clr_s3b_*.txt` results).

## 1. Midarm pocket (item 4)

**Parts.** `PlateMidarmV2` (edited) and `PlateMidarmV2_M` (derived, Stock + Mirror1; rebuilt, follows). 7075-T6.

**Feature.** `TriggerPocketSketch` + `TriggerPocket`, the last features of PlateMidarmV2. The pocket is a blind cut 5.5 deep
from the inner face (the trigger side), down to the Boss-Extrude2 layer (0.96 floor). It is a separate machining
operation (a pocket at another depth), so it is its own feature (DESIGN_LOCK §6). Sketch1 is not edited. The pocket is
two closed regions:
- the **notch**: R21.5 / R5.5 tangent arcs and a 23.0 line, closed by lines in the air;
- the **scallop** under the eye: R14.1 about a centre 6.4 / 23.36 from the eye centre, a top line 12.1 below the eye
  centre, and an R1.5 corner between them.

Sketch dimensions (all in the sketch, fully defined, `sketch_audit` lists nothing for it):

| Dim | Value | What |
|---|---|---|
| D1 / D2 | R21.5 / R5.5 | notch arcs (tangent, Arc1 concentric to the plate's outline arc) |
| D4 | 23.0 | notch flank line |
| D3 | **R14.0 → R14.1** (round 2) | scallop arc |
| D5 / D6 | 6.4 / 23.36 | scallop centre from the eye centre |
| D7 / D8 | 8.5 / 6.0 | closing lines in the air |
| D9 | **12.1** (round 2, new) | scallop top line from the eye centre (y 42.816; was the edge intersection, y 40.074) |
| D10 | **R1.5** (round 2, new sketch fillet) | internal corner top line / scallop arc |

Round 2 also deleted one relation: Arc3's start coincident with the plate's edge. That relation tied the scallop top to the
edge intersection.

| | Before task | Round 1 | Final |
|---|---|---|---|
| PlateMidarmV2 volume / mass | 9174.558 mm³ / 25.781 g | 8140.052 | **8121.641 mm³ / 22.822 g** |
| PlateMidarmV2_M volume | ≈ 8983 (tessellated read) | 7946.96 | **7928.549 mm³ / 22.279 g** |

**Clearance over the trigger's travel.** The check is a layered sweep. It cuts 27 y-bands, one at every planar level of
the parts, and takes xz sections of the CAD bodies.
- The trigger group (TriggerLeft/Right, release block, block dowel, M3x4, M3x6) turns about B(−215.887, 6.0).
- The midarm is placed by the linkage (R 86.4, L 125.4) for each rear-pin position.
- Grid: rear pin B x −176 … −183.52 (the rear stop) in 0.25 steps, and −182.5 … −183.52 in 0.1 steps. Trigger 0 (rest)
  … 20.51° (overtravel stop) in 0.25–0.5° steps, plus 1.074° (Safe blocks it there).
- The static parts are checked at each pin position: SafetyBolt, SafetyStopBolt, pivot pin, eccentric bushes, plunger.

| Pair | Before the task | Round 1 | Final |
|---|---|---|---|
| Midarm ↔ trigger group, minimum over the travel | overlap 67 mm² per band (TriggerLeft, rear stop, rest) | **0.0** at the scallop top (sketch 5.9, 41.7: the edge left above the top line) | **0.525 mm**, rear stop, trigger at rest, lower notch arc (sketch 33.0, 8.5) |
| Scallop top | – | 0.0 | 0.457 with the top line raised, then > 0.525 with R14.1 |
| Midarm ↔ static parts (safety bolt Fire/Safe, stop bolt, pins, bushes, plunger) | – | – | > 9 (sweep cap) |

The clearance grows by about 1.2 mm per mm of forward rear-pin travel (4.4 mm at B −176). SolidWorks interference at the
saved Load pose (stow) is a cross-check: the midarm pair against 14 trigger-area parts gives no contact. The only overlaps
are the modelled threads TriggerLeft/M3x6 8.10 and /M3x4 7.02 mm³, as CAD-SAFE recorded. The rear-stop poses come from
the sweep, because the saved PX2 pose is stow.

**Sensitivity** (rule 2):

| Input | Change | Effect |
|---|---|---|
| Trigger over-push past the overtravel stop | 22.3° | 0.478 at B −183.5: negligible, checked |
| Tessellation | – | about 0.02 (round 1's 0.0 read 0.01 mm² of overlap) |
| Carriage past the rear stop | 0.08 / 0.18 / 0.28 mm | 0.340 / 0.108 / 0.0: **governs**, see the handoff decision |

**Machinable.** `flat_mill_check(d, "all")`: best axis z (the plate thickness) on both plates. The z items are the
pre-task ones (backup copies checked):
- PlateMidarmV2: FAIL Fillet7 R1.5 and Fillet10 R0.6 (rounds not along the tool), WARN Fillet_EyeJunction R1.0;
- PlateMidarmV2_M: the same three through Mirror1, plus one R0.6.

TriggerPocket adds none. Its internal corners are R1.5 / R5.5 / R14.1 / R21.5, so a Ø2 mill fits. It has no undercut and
is cut from the inner face. That face already had a recess under the outer layer before the task (646 mm² of the outer
layer over no inner material), so the plate needs no new set-up. Where the top line leaves the plate edge, the edge turns
by about 17°: that leaves a cusp of 0.01 × the mill radius, nothing to machine.

**Inventory.** Round 2, `inventory_diff`: no line for the corner edit. The R14 → R14.1 change gives
"concave R14.000 faces 1 → 0" (intended, the face is now R14.1). Sketch6, Sketch3 and Sketch11 were under-defined before
the task (backup copy) and were not edited.

**Strength** (TWIN-12's `midarm_scan`, 645 N shared by two plates, 7075-T6 Sy 503, assumed model):

| | Worst max(1/A + e·c/I) | Station from the crank pin | σ at 645 N |
|---|---|---|---|
| Before the task | 0.1673 /mm² | 110.9 mm | 53.9 MPa (TWIN-12: 53.6) |
| Final | 0.3156 /mm² | 105.05 mm | **101.8 MPa**, u = 0.20 |

The twin's `midarm_shank` row still reads the pre-pocket outline (see the handoff ideas).

## 2. Strings into their subassembly (item 8, string part)

- New `Assemblies\A. Strings.SLDASM` (round 1, 14:19), configurations **Load** and **Preload**. Each holds the three
  `*_ext` parts of its pose, fixed at identity, resolved there and suppressed in the other configuration (as CAD-STR
  had them at the PX2 top level).
- PX2: one component, `A. Strings-1`, fixed at the origin. It uses A. Strings Load in PX2 Load and Preload in Preload. The
  six top-level `*_ext-1` components are gone.
- The four in-context virtual strings (`LoadPrimaryString^PX2`, `LoadSecondaryString^PX2`, `PreloadPrimaryString^PX2`,
  `PreloadSecondaryString^PX2`; suppressed since CAD-STR) are removed from PX2. They were virtual parts: no file existed.
  The six files in `Components\Strings\` are unchanged.
- Positions: every string part sits at the transform it had at the top level, tol 1e-7. That is identity in Load, and
  x +231.72384 in Preload (PX2's shifted Preload world).
- `docs/cad/CAD-STR/HOWTO.md` now says where the parts live, for STR-MODEL.

## Assembly state

PX2 was reopened from disk after round 2 (`asm_check`):
- **Load and Preload: What's Wrong empty, zero mate errors**, 31 mates each.
- Without the virtual strings' InPlace mates, `asm_check` now runs on PX2.

Positions against round 1's pre-move read:
- Load: the string parts are identical, A. Arm ≤ 1.3 µm, A. Slider ≤ 0.2 µm. Fasteners spin about their own axes, and
  the sear needles roll.
- Preload: the left A. Cam is turned by 1.0e-3 rad (≤ 0.05 mm at the clamps). It is under-defined in Preload (CAD-GND).
  A configuration switch in memory turns it by 3.1° more, so PX2 was not re-saved in round 2: only the two midarm parts
  were.

No file renamed or deleted. No STEP of the midarm plates exists in `OneDrive\PX2\STEP`, so none was exported.
