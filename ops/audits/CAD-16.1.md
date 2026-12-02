# Audit CAD-16 #1 — PASS
Branch `task/CAD-16`, commit `adea094b` (base `818b0278`), 2026-12-02, AUD-M on MSI.

## What it has to do (A.1, my words)
This is a read-only answer for TRIG-22. The rear carriage pin (3x33 Dowel-2, Ø3) bends under the midarm pull, and whether it can stay Ø3 depends on its material. The read has to give:
- the material assigned in the four dowel files, with any grade, hardness or BOM/supplier note, or say plainly that there is none;
- the fit of the Ø3 pin in the PlateSliderV3 bores (d3.0) and in the midarm eye (d3.1), with any tolerance;
- for option A3 (a Ø5 pin with 6.2 slots), whether each of the four slotted body plates can take a 6.2 slot and how much wall is left, in frame B.

It must not change the CAD. The proof has to be the same as CAD-01's: ping first, no save, no configuration left switched, file times unchanged. The result goes in a new snapshot file, and every value is labelled "from CAD".

## Assumptions: mine vs the builder's
| Item | Mine (from primary sources) | Builder | Difference |
|---|---|---|---|
| Rear slot | z 6.0, cap centres x −184.9697 / −17.7297, width 4.2 (asbuilt pin_paths: rear stop = cap centre + 1.45, 7.1 slider) | same | none |
| What stops the carriage at the rear stop | The slider bottoms on the slot end. The 2x2 slider is 7.09 long and centred on the pin (CAD-01 mesh x −22.72..−15.63 about pin −19.18), so its rear end is at the cap centre − 2.095 at the rear stop | the slot end wall | none |
| A3 slot | Same axis and cap centres, 6.2 wide, R3.1 caps (TRIG-22 report: "slot 6.2") | same; stated as an assumption | none |
| MidPlateV2 rear band | CAD-03 (12-01) flipped Cut-MidRearRelief. The band behind x −189.5 is now at \|y\| 5.5..7.5. The CAD-01 mesh of 11-30 still shows it on the inner half | \|y\| 5.5..7.5 continues, \|y\| 3.5..5.5 ends at −189.5 | none (builder reads the current CAD) |
| Plates in the zone | Four slotted plates (OutPlateV2 ×2, MidPlateV2 ×2), **plus SliderBody_MidPlate2 ×2** at \|y\| 7.5..10.5, x ≤ −183.487. These are in the carriage plates' y band, with a slanted front edge just behind the rear stop | four plates only | Not part of the question (they are not slotted). Relevant to A3, see O1 |

## Findings
None blocking. The out-of-scope observations below do not change the verdict.

## Out of scope (observations, verdict unchanged)
| # | Observation | Numbers | Reproduce |
|---|---|---|---|
| O1 | **A3 carriage boss growth is limited by SliderBody_MidPlate2 at the rear stop.** The report does not mention this plate. It says A3 needs the carriage boss grown and declares the room for that unchecked, which is honest. With the carriage at the rear stop (rotated 55.11° from Load about the rear pin, front pin at (−163.52, 17.0)), the pin axis is **4.64 mm** from MidPlate2's slanted front edge. Boss clearance: R3.5 today **1.14**, R4.0 (1.5 mm wall at d5) **0.64**, R4.5 (2.0 mm wall) **0.14**. Elsewhere the carriage plate is already **0.58 mm** from MidPlate2 (near (−183.3, 14.5)). Derived from the CAD-01 meshes (display tessellation; MidPlate2 is unchanged since 11-29, and the boss R3.5 is confirmed by CAD-16's B-rep read), so these figures are approximate. TRIG-22/A3 should take this as a constraint. | 1.14 / 0.64 / 0.14 mm | `python` with scratch scripts `C:\PX2work\run\AUD-M.scratch\mp2.py` (mesh → B), then the inline rear-stop script (sections at y 8.5/9.0/9.5, rotation about the rear pin) |
| O2 | The headline "fits in all four" is literally true, but the least wall (1.43 mm, MidPlateV2 inner half, 6061-T6) is the wall the slider bottoms on at every rear stop. It is under the 2.0 mm investigation line. The report says so in the body and offers moving the cap forward 1.0 mm (keeps 2.43, costs 1.0 mm of travel). Whoever designs A3 must treat it as a loaded thin wall, not as "fits". | 1.43 mm over \|y\| 3.5..5.5; full 4 mm behind \|y\| 5.5..7.5 | `python data/cad_exports/tools/build_cad16.py` |
| O3 | "No tolerance dimensioned" rests on display-dimension tolerance type 0. A document-level general tolerance would not show up that way. There are no drawings, so nothing calls a fit anyway. | — | raw `plates_feats.json`, every `tt` = 0 |
| O4 | SolidWorks stopped answering (RPC server unavailable) about 80 min into my own edge-sampling script on PX2.SLDASM, which was opened read-only. No file changed: all 159 `*.SLD*` file times are identical before and after. Stale `~$` lock files remain in Assemblies/ and Bearings/; I did not delete them. Logged as a blocker event. **SolidWorks needs a restart before the next CAD task.** | — | `find <PX2> -iname "*.sld*" ! -name '~$*' -printf '%T@ %p\n' \| sort` vs `scratch/mt_before.txt` |

## Checked and fine
- **Dowel material, checked live in SolidWorks** (read-only OpenDoc6, closed, not dirty):
  - 3x33, 3x27 and 3x7.5 are "Alloy Steel" (SOLIDWORKS Materials), density 7700.
  - 3x22 has no material (density 1000).
  - Custom properties are empty at file and configuration level in all four files. Summary info 0..4 is empty.
  - No 3x22 instance in PX2.SLDASM. The dowel instances are Slider 3x33 -1/-2, 3x7.5 -1/-2, Arm 3x27-1 and Arm 3x33-1.
- **Assembly opened read-only:** configuration Load, not dirty, What's Wrong empty, 211 components.
- **Bore sizes, checked against the CAD-01 meshes** (an independent source): PlateSliderV3 vertex radii about the rear-pin axis are 1.5 (bore) and 3.5 (boss). PlateMidarmV2 gives 1.55 and 4.0. Line-to-line d3.0 and 0.1 clearance at d3.1 are confirmed. The d5 walls (1.00 and 1.50/1.45) follow.
- **Slot walls, from mesh sections** (an independent method; vertex-grid artefacts at 2.93 mm were checked and are interior tessellation points, not edges):
  - All four plates: bottom wall 3.9 → 2.9.
  - MidPlateV2 ×2: rear-end wall 2.43 → 1.43, on the half that ends at −189.5.
  - The nut-pivot hole is R1.5 on OutPlateV2-1 and R1.25 on its mirror, as the builder noted.
- **Reproduction:** `build_cad16.py --check` prints `identical`, and the table rows match the report.
- **Read-only proof:**
  - The builder's mtimes_before and mtimes_after are identical.
  - The PX2 file times now are identical to the builder's mtimes_after, so nothing was saved since either.
- **Gaming check:**
  - No test, threshold or check changed (`git diff 818b0278 HEAD --stat -- tests px2_twin` is empty).
  - `classification.json` only gained the two entries for the new snapshot and raw folder, as its own header asks of every CAD task.
  - No existing snapshot was edited.
- **Provenance:** the snapshot is labelled "from CAD", `measured_values` 0, and the library strengths are labelled assumed. "Validated" is not used.
- **Frame:** landmark residuals are 0.0033 mm. The slot axis and the walls are in B x-z, with the y bands stated.
- **Tests:** `python -m pytest -q tests/test_drift.py tests/test_line_endings.py` passes.

## Not checked, and why
- **Live B-rep re-read of bore diameters, slot edges and dimension tolerances.** SolidWorks crashed during my script (O4). I covered these with the CAD-01 meshes, the CAD-03 edit log and the builder's raw reads instead. Tolerance type 0 comes from the builder's raw data only.
- **Component-level material overrides in the assembly.** Not read. I checked the part files only, as the builder did.
- **The claim that the 3x22 file holds a 27 mm shank.** Not checked; the part is unused.
- **The iglidur W300 vs iglidur G slider material note.** Not checked; it is outside the task.
- **The front slot and front pin at d5.** Outside A3 as defined.
- **Room around the midarm eye for growth at d5.** Not checked; only the MidPlate2 constraint on the carriage boss was looked at (O1).
