# Notes: measurements and before/after lists

All runs on copies in `C:\Users\gabri\AppData\Local\Temp\px2_scratch\sketch_tool\` (2026-12-03). Nothing
saved, nothing touched under `OneDrive\PX2`. Raw reports: `final_master.json`, `final_parts.json`,
`results\<Part>.json`, `errors_scan.json`, `usage.json` in that folder.

## Final test (fresh script, fresh copies of all 52 Components parts, one call per part)

| Part | Time | Sketches defined | Max point move | Volume change | Errors after | Derived children |
|---|---|---|---|---|---|---|
| NutV2 | 5.8 s | 1 | 0 | 0 | none | none |
| PlateSliderV3 | 14.5 s | 3 (+1 unused skipped) | 0 | 0 | none | PlateSliderV3_M, SliderSpacer: 0 change, no error |
| PlateArm | 24.8 s | 3 (+1 unused skipped) | 7e-17 m | 3e-21 m3 | none | ArmSpacer 0; PlateArm_ M +0.459 mm3 (see stale bodies) |
| PlateMidarmV2 | 23 s | 3 defined, 3 unused deleted | 4e-17 m | 3e-21 m3 | none | PlateMidarmV2_M: 0 change, no error |
| SliderBody_SlotMaster, define | 51 s incl. 7 child snapshots | 6 | 2e-16 m | 0 | none | see below |
| SliderBody_SlotMaster, 2 spline redraws + child recheck | 38 s | 2 | n/a (redrawn) | 0 in master (sketches used only by children) | none | see below |

Batch on 22 parts (older run, `results\`): 4 to 39 s per part, every non-spline sketch reaches fully defined,
no point moved, volume change about 1e-21 m3.

## Spline redraw

| Sketch | Splines | Tolerance | Result | Max deviation | Radii | Added | Time |
|---|---|---|---|---|---|---|---|
| SlotsMidOnly | 2 open | 0.01 mm | 18 arcs | 0.00999 mm | 12.1 to 177.8 mm | 28 relations, 46 dimensions | 12 s |
| MidPocket | 1 closed | 0.05 mm | 3 lines + 22 arcs | 0.0496 mm | 0.41 to 45.5 mm | 24 relations, 48 dimensions | 13 s |

Arc count against tolerance (offline fit): MidPocket 46 arcs at 0.01, 22 at 0.05, 16 at 0.1 mm. Each
SlotsMidOnly wall: 8 arcs at 0.01, 6 at 0.05 mm.

Derived children after define + both redraws in the master (master not saved), all with zero rebuild errors
and 1 body before and after:

| Child | Volume change |
|---|---|
| FrontLock, FrontSpacer, SliderBody_OutPlateV2, MirrorSliderBody_OutPlateV2 | 0 |
| SliderBody_MidPlateV2 | +0.708 mm3 of 14460.6 |
| MirrorSliderBody_MidPlateV2 | +0.115 mm3 (its saved body was already 0.59 mm3 stale) |
| IgliCoating | +0.109 mm3 of 1480.4 |

## Problems found in the saved files (before any tool action)

- Stale saved bodies: a plain forced rebuild changes PlateArm by -1.163 mm3, RiserClamp by -0.263 mm3;
  PlateArm_ M then changes by +0.459 mm3.
- Opened alone (isolated copy, no assembly): HandleLeft (2 cut errors), HandleRight (5 errors and warnings),
  HandleSwivel (4, Sketch4 "no solution") fail to rebuild, HandleMiddle changes volume. They are in-context
  parts. Check them from the assembly before concluding.
- SliderSpacer alone goes from 1 to 2 bodies (+229 mm3) with no error flag; with its parents in the folder it
  is fine.
- TriggerSpringSupport was not scanned.
- Near misses: PlateSliderV3 Sketch_FrontPinBar Arc2 centre is 0.4167 um off the origin's vertical axis.
  PlateArm Sketch_StowClearance radii 11.250004 / 5.783002 / 3.650001 mm (coordinate noise from the agent).
- BoltGuide Sketch2: the tool added 15 relations for 1 dimension. Read that list before accepting it.

## Unused sketches (no feature depends on them, here or in derived parts)

PlateMidarmV2 Sketch3, Sketch11, Sketch13. SliderBody_MidPlateV2 Sketch3, 6, 7, 14, 15, 16.
SliderBody_OutPlateV2 Sketch3, 6, 9. PlateSliderV3 Sketch_FrontPinBar. PlateArm Sketch7, 8, 9. Sear Sketch3.
IgliCoating Sketch1 (45 dimensions). PlateArm_ M Sketch6, 7.
False positive: SliderBody_OutPlateV2 PinPathsLocal (carries the A. Slider path mates).
Deleting PlateMidarmV2 Sketch3, 11, 13 on a copy: volume change 0, no error, child unchanged.

## Before / after lists

### 1. Simple: SliderBody_SlotMaster / FrontBolts (2 circles)

Before: 0 dimensions, 0 relations, under-defined. After: fully defined, 6 dimensions, 0 relations.

- D1 = 3.2 mm diameter, Arc1 (hole diameter)
- D2 = 3.2 mm diameter, Arc2
- D3 = 245.387 mm horizontal, origin to Arc2 centre
- D4 = 1 mm vertical, origin to Arc2 centre
- D5 = 0.8 mm horizontal, Arc2 centre to Arc1 centre
- D6 = 17 mm vertical, Arc2 centre to Arc1 centre

(The two diameters are kept as two dimensions: equal is only assumed inside one closed contour.)

### 2. Plate profile with slots and arcs: SliderBody_SlotMaster / Slots (6 arcs, 5 lines)

Before: 0 dimensions, 0 relations. After: fully defined, 11 dimensions, 16 relations.

Relations added: horizontal on Line1, Line2, Line3, Line5; tangent at 10 joints (Arc1-Line1, Arc1-Line2,
Arc2-Line1, Arc2-Line2, Arc3-Line4, Arc3-Arc4, Arc4-Arc5, Arc5-Line5, Arc6-Line5, Arc6-Line3); equal
Arc1 = Arc2 (same slot); Arc3 centre level with the origin.

Dimensions added:

- D1 = 4.2 mm, Line2 to Line1 (slot width)
- D2 = 4.2 mm, Line5 to Line3 (slot width)
- D3 = 19.166048 mm radius, Arc3 (not round)
- D4 = 14.9 mm radius, Arc5
- D5 = 220.677 mm horizontal, origin to Arc3 centre
- D6 = 169.76 mm horizontal and D7 = 6 mm vertical, Arc3 centre to Arc1 centre
- D8 = 20 mm horizontal, Arc1 centre to Arc6 centre
- D9 = 167.24 mm horizontal, Arc1 centre to Arc2 centre (slot length)
- D10 = 3 mm horizontal, Arc3 centre to Line3 end
- D11 = 4.823169 mm vertical, Arc3 centre to Arc4 end (not round)

### 3. Existing dimensions kept: NutV2 / Sketch1 (10 segments + 20 construction)

Before: 12 dimensions, 38 relations, under-defined. After: the same 12 and 38, plus 3 dimensions.

- D4 = 0.413488 mm horizontal, Arc31 centre to Line26 end
- D12 = 5.016122 mm vertical, Arc2 centre to Line11 end
- D14 = 1.428519 mm vertical, Arc13 centre to Line5 end

All three are non-round: they close a degree of freedom Gabriel left open, and probably stand for a missing
relation only he knows. Flagged for him.

### 4. Agent-made cut: PlateArm / Sketch_StowClearance (3 arcs, 4 lines)

Before: 0 dimensions, 0 relations. After: 10 dimensions, 7 relations (2 perpendicular corners, 5 tangent).
Radii 11.250004, 5.783002, 3.650001 mm; Arc4 centre 19.366447 / 102.38565 mm from the origin; five more
non-round locating dimensions. Fully defined, but every value is non-round: this sketch was drawn from
computed coordinates and should be folded into the original profile (see SCOPE.md).

### 5. Previously spline: SliderBody_SlotMaster / SlotsMidOnly

Before: 10 segments of which 2 splines, 0 dimensions, 0 relations. After: the 2 splines replaced by 18
tangent arcs, fully defined, 46 dimensions, 28 relations. First entries: horizontal Line1, Line2; vertical Line3; tangent at every joint;
D1 = 4.2 mm slot width; then radii 177.84258, 86.368868, 65.722986, 61.587338, 53.146316, 37.674711 mm ...
All fitted radii are non-round by nature. Full list in `final_master.json`.
