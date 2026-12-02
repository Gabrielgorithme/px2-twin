# CAD-16 Read-only CAD read: dowel material and carriage pin bore fits (for TRIG-22's pin fix)
Branch `task/CAD-16`, 3 commits (this one included), 2026-12-02. MSI, SolidWorks 33.5.0. Read-only: no SolidWorks file saved, no configuration switched.

## Result
New snapshot `data/cad_snapshots/2026-12-02_dowels_fits.json`, built by `data/cad_exports/tools/build_cad16.py` from the raw reads in `data/cad_exports/2026-12-02_CAD-16_raw/`. The build is deterministic: `--check` gives `identical`. Every value is **from CAD**: nominal model geometry and file data. Nothing is measured. The strength figures are SolidWorks library entries for the assigned material name, so they are `assumed`.

| Question | Answer (from CAD) |
|---|---|
| Material of 3x33, 3x27, 3x7.5 Dowel | **Alloy Steel** (SOLIDWORKS Materials), 7700 kg/m³. This is a generic library name. Its library values are yield 620.4 MPa, UTS 723.8 MPa, E 210 GPa (`assumed`) |
| Material of 3x22 Dowel | **None assigned** (density 1000 = SolidWorks default). The file is not used in PX2. It actually holds a 27 mm shank, the same as 3x27 |
| Hardness, grade, standard, supplier, BOM note | **None** in any of the four files. Custom properties are empty at file and configuration level, and the summary title, subject, keywords and comment are empty |
| Rear pin in the carriage plates (PlateSliderV3, _M, 7075-T6) | Bore d3.0 on a d3.0 pin: **line-to-line, no tolerance, no fit stated** |
| Rear pin in the midarm (PlateMidarmV2, _M, 7075-T6) | Bore d3.1: **0.1 diametral clearance, no tolerance** |
| Crank pin in the midarm / front pin and closer rods in the carriage | d3.1, 0.1 clearance / d3.0 line-to-line. No tolerance |
| Drawings | None for any PX2 part. The only SLDDRW is the legacy `SDSliderTest/Drawings.SLDDRW` → `SliderPlatesAssembly` |
| A3: 6.2 slot in the 4 slotted plates | **Fits in all four.** Least wall at 6.2: **1.43 mm** at the MidPlateV2 rear end (inner 2 mm of the 4 mm plate only), **2.9 mm** to the plate bottom edge along the whole slot (all four plates) |
| A3: d5 rear pin in the carriage and midarm bores | **Too thin as drawn.** The carriage boss R3.5 leaves **1.00 mm**. The midarm eye R4.0 leaves **1.50 mm** at d5.0 (1.45 at d5.1). Both must grow |

Rear slot (z 6.0, end-cap centres x −184.9697 and −17.7297, the same in all four plates). The A3 slot keeps the same axis and cap centres: 6.2 wide with R3.1 ends. Walls in mm, at 4.2 → at 6.2:

| Plate (6061-T6) | y faces B | Bottom edge z 0 | Rear end | Front end | Other |
|---|---|---|---|---|---|
| SliderBody_OutPlateV2-1 (2 mm) | 10.5..12.5 | 3.9 → **2.9** | open plate behind (bottom-edge row governs) | 7.15 → 6.15 (front-curve wall R14.9) | nut-pivot hole R1.5: 6.45 → 5.45. Front slot z 14.9: 6.8 → 5.8 |
| MirrorSliderBody_OutPlateV2-2 (2 mm) | −12.5..−10.5 | 3.9 → **2.9** | same | 7.15 → 6.15 | nut-pivot hole is **R1.25** on this plate: 6.70 → 5.70 |
| SliderBody_MidPlateV2-1 (4 mm) | 3.5..7.5 | 3.9 → **2.9** | 2.43 → **1.43** to the step x −189.4997 (y 3.5..5.5 only; y 5.5..7.5 continues to x −235.9) | 4.71 → **3.71** (front-curve / closer-branch opening at (−14.6, 12.05)) | |
| MirrorSliderBody_MidPlateV2-2 (4 mm) | −7.5..−3.5 | 3.9 → **2.9** | 2.43 → **1.43** (same, mirrored) | 4.71 → **3.71** | |

The rear end of the slot is the carriage's rear stop: the PinPaths rear line is at x −183.5197, which is the cap centre plus 1.45 (`2026-12-01_asbuilt.json`). So the 1.43 mm MidPlate end wall is the wall that stops the slider, over half the plate thickness. One alternative keeps the rear extremity of the slot fixed by moving the cap centre forward 1.0 mm to x −183.9697. That keeps the 2.43 mm wall and costs 1.0 mm of rear travel. I did not evaluate it.

Things noticed (in the snapshot `notes`):
1. **Retaining clip.** The 3x33 and 3x27 files model the clip as a ring that is part of the pin: R3.0 × 0.5 at 33 mm under the head, trimmed to a clip-like outline. No groove is cut in the shank. On the rear pin the ring sits at y −18.5..−19.0, outboard of the spacer and of the outer plate (y −12.5). A real groove would therefore lie outside the plate supports. The CAD gives no groove size.
2. **Slider material.** The rear-pin sliders are **iglidur W300**. The handoff skill file says iglidur G. They are d4.1 ends in the 4.2 slot, so A3 also needs new sliders.
3. **Nut-pivot hole size differs between the two OutPlates.** It is R1.5 (d3.0) on the left plate and R1.25 (d2.5, possibly a tap drill) on the mirror plate. This is outside this task; it is passed on below.
4. **No tolerance or fit is dimensioned anywhere** on the parts read (tolerance type 0 on every dimension, no hole-wizard fit). Fix list #12 "Dowel hardness" cannot be closed from the CAD.

## Acceptance
- **Material of the 3x33, 3x27, 3x22 and 3x7.5 Dowel, with hardness or grade and any BOM/supplier note: PASS.**
  - Alloy Steel ×3. 3x22: "none assigned".
  - Hardness, grade and BOM/supplier note: "none", said plainly.
  - `python -c "import json;d=json.load(open('data/cad_snapshots/2026-12-02_dowels_fits.json',encoding='utf-8'))['dowels'];print({k:(v['material_assigned'],v['hardness_or_grade'][:4],v['bom_or_supplier_note'][:4]) for k,v in d.items()})"`
- **Fit of the d3.0 PlateSliderV3 bores and the d3.1 midarm bores, with tolerance if dimensioned; room for a 6.2 slot in each of the four slotted plates, with the wall left, in frame B: PASS.**
  - Fits are in `fits`, with "none dimensioned".
  - Slot room is in `A3_slot_6_2` (per plate: axis in B, the 8 nearest edges with their B point, wall now and wall at 6.2).
  - The d5 bore room is in `A3_rear_bores_d5`.
  - `python data/cad_exports/tools/build_cad16.py` prints the table rows. `--check` gives `identical`.
- **Read-only (ping first, no save, no configuration left switched, same proof as CAD-01; a new snapshot file, no edit to an existing one): PASS.**
  - `sw_ping` answered before the first call.
  - Every document was opened with `OpenDoc6` options Silent|ReadOnly and was not dirty at close. They were closed with `CloseDoc` / `CloseAllDocuments(True)`.
  - The assembly was opened twice in its saved configuration, Load. No configuration was ever switched, and What's Wrong was empty both times.
  - First opening: all 211 transforms were identical between open and close (no component moved).
  - The modification times of all 159 `*.SLD*` files under PX2 were identical before and after: `diff data/cad_exports/2026-12-02_CAD-16_raw/mtimes_before.txt data/cad_exports/2026-12-02_CAD-16_raw/mtimes_after.txt` prints nothing.
  - Existing snapshots: only `classification.json` gained its two required entries (`git diff main --stat -- data/cad_snapshots`).
- **Every value labelled as read from the CAD: PASS.**
  - `provenance.label` is "from CAD", and `measured_values` is 0.
  - The library strengths are labelled `assumed (SolidWorks library)`.
  - `grep -n -i "measured" data/cad_snapshots/2026-12-02_dowels_fits.json` shows only the provenance statements.

Frame check (Load world = B): the nut-pivot hole (−185.9867, 16.0), trigger-pivot hole (−215.8867, 6.0) and lever-pivot hole and dowel axis (−229.8867, 6.0) each have a **0.0033 mm** residual to the reference landmarks (`frame_check`).

Tests: `python -m pytest -q tests/test_drift.py tests/test_line_endings.py` passes (lane CPU rule: not the full suite). `python -m tools.drift` exits 1 with the same DRIFT rows as main `1f6ef4cf` (row-for-row diff is empty). Those rows are pre-existing, and none comes from this task.

## Assumptions
- Library strengths of "Alloy Steel" (620.4 / 723.8 MPa) and of the plate alloys: `assumed`. They are values from the SolidWorks library file, attached to a material name. They are not a purchased grade.
- The A3 slot is taken as the same axis and the same cap centres, widened to 6.2 (1.0 per side and per end), as TRIG-22 stated: "slot 6.2". The d5 bore is taken as coaxial with the existing bore, at d5.0 and at d5.1 (keeping the midarm's 0.1 clearance).
- Walls are 2D distances in the B x-z plane, taken over every y-normal planar face of each plate (including the MidPlate rebate floor at |y| 5.5 and the midarm eye face at |y| 2.5). Lines are exact. Arcs concentric with the bore use their exact radius. Other curves are tessellated at 0.001 mm chord.

## Alternatives considered
None needed: this is a read. The rear-stop cap position (keep the 2.43 mm end wall at a cost of 1.0 mm of travel) is noted for whoever designs A3.

## What I did not do or check
- I did not map which sketch dimension drives each bore face (D2 or D15@Sketch1 on PlateSliderV3). The bore diameters were read from the cylinder faces.
- I did not check the room for **growing** the carriage boss and the midarm eye around a d5 bore (neighbours, sweep, the nut and closer rod). That is the A3 design, not this read.
- I did not evaluate the front slot or front pin at d5. A3 concerns the rear pin. The front-slot walls are partly visible in the snapshot rows.
- Session 2 (the edge-exact re-read) did not compare transforms between open and close. It was read-only, not dirty at close, and the file times are unchanged.
- No stress, fit or clip-groove calculation.

## For the next lane
- **TRIG-22 / CORE:**
  - Take the dowel material as "Alloy Steel, generic, no grade or hardness in the CAD".
  - A3 is geometrically possible in the slotted plates, with a 2.9 mm bottom wall and a 1.43 mm MidPlate rear-stop wall over half the plate thickness.
  - A3 is **not** possible in the carriage plates or the midarm without growing the boss (1.00 mm left) and the eye (1.50 mm left).
  - Keys: `dowels`, `fits`, `A3_slot_6_2`, `A3_rear_bores_d5`, `notes`.
- Request filed: CORE-1796197871 (the answer to CAD-1796174679, for TRIG-22).
- **CAD:** the R1.5 / R1.25 nut-pivot hole difference between SliderBody_OutPlateV2 and its mirror, and the iglidur G / W300 wording in the handoff skill, are left for a CAD pass. Neither was edited (read-only task).
- Drift: both new entries are classified `not read yet` / `not read directly`. No drift reader is needed today.
