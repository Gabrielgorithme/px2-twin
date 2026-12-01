# Audit CAD-09 #2 — PASS
Branch `task/CAD-09`, commit c1a168a (base 3e7c02d), audited 2026-12-01 on the MSI by AUD-M. Re-audit after rework 1.

All six findings of audit #1 are fixed, and I checked each fix against the raw reads, the CAD-01 mesh pack or SolidWorks, not against the builder's text. The new tip clamp read is right for the two left limbs. The snapshot rebuilds byte for byte and the CAD was not touched. One thing the next lanes must know is under "Out of scope": **on the right side the tip clamps sit 0.09 mm into the limbs**; the builder did not read the right-hand parts and says so.

## What it has to do (A.1, my words)
Nothing is built here. The task reads the as-built SolidWorks model without changing it and hands other lanes numbers they will treat as the CAD: how the limb is held at its root and at its tip (what touches which face, where, with what radius and squeeze), where the string sits in the carriage hook, the carriage pins and slots, the edge treatments at the nut, sear and trigger contacts, and the fields the drift detector still types from documents. It is right if each number is the CAD's, in frame B, Load configuration, with its source named, and if every sentence that goes beyond a read is physically true or labelled `assumed`.

## Assumptions: mine vs the builder's
| Subject | Mine, from primary sources | Builder (rework 1) | Difference |
|---|---|---|---|
| Frame, configuration | B = PX2 Load world; mm | same; transforms equal CAD-01 to < 1e-3 mm | none |
| Screw M3x6 seat | head on the TPU counterbore floor (n 6.0), 3.5 mm TPU to the holder, 2.5 mm thread, through hole; nothing in the CAD stops it backing out | same, answer now "can reach the limb", mechanisms `assumed` | none (was finding 1) |
| String in the hook | one wall on the +x side, tilted 10.18°, quarter arc at each end, open to the rear; slides down only for μ < 0.180 | same, two seats with the condition, choice `assumed` | none (was finding 2); no-sliding seat differs by 0.001 mm from mine (different anchor) |
| Latch face normals | outward, from the body | outward, sign from the CAD-01 mesh, 90 faces, none unsigned | none (was finding 3) |
| Limb tip, left | slot walls at m ±2.5 on a 5.0 limb, a −20…0, sharp exit edges, slot-end seat 0.1213 off the limb edge axis (clear upper, overlapping lower) | same | none |
| Limb tip, right | MirrorLimbClamp-1/-2 are 0.0906 mm off the right limbs across the thickness | not read, stated | **out of scope 1** |

## Findings
None.

| # | Finding | Numbers | Reproduce |
|---|---|---|---|
| – | none | – | – |

## Earlier findings (audit #1), each checked
`PY` = `C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe`; commands from the clone root; my scripts are in `C:\PX2work\run\AUD-M.scratch\`.

| # | Was | Now | How I checked |
|---|---|---|---|
| 1 | "creep cannot close the gap" | Fixed. Doc §1 and `limb_root.screw_M3x6`: head on TPU (underside n 6.0, 3.5 mm TPU, thread 2.5, hole through); "yes, the CAD does not prevent it"; back-out 1.0 / 0.3 turn (pitch 0.5 `assumed`), lift-off 0.15 to 0.50 mm; both labelled `assumed`; old sentence withdrawn in both files | read the two texts; `grep -n "can_it_reach_the_limb" -A14 data/cad_snapshots/2026-12-01_asbuilt_2.json`; numbers equal audit #1's mesh values |
| 2 | one seat for "any +x pull", "channel 3.0 wide" | Fixed. One wall `Line14` 2.0905, tilt 10.18°, arcs −79.8…10.2° and 10.2…100.2°, nothing behind within 3.0 mm; seats C(−2.6559, 18.6693) for μ < 0.180 and C(−2.7851, 19.3888) above; 0.72 mm apart in z; handoff point 0.112 from the no-sliding seat | `PY C:\PX2work\run\AUD-M.scratch\seat.py` (my own derivation from the raw sketch: tilt 10.18°, tan 0.180, no-sliding C(−2.7844, 19.3888), 0.731 up the wall) |
| 3 | normals not outward, three faces misnamed, contacts hidden | Fixed. Sear nose underside (−0.101, 0, −0.995), nose end face (+1.0, 0, −0.014), nut sloped top (−0.416, 0, 0.909), sear sides −y / +y. Contacts by surface: nut corner (lobe flat × R 5.4652) on the sear's concave R 1.25 about (−191.261, 15.780), 0.247 past a 0.918 mm flat; trigger `Fillet1` R 0.25 in the sear's concave R 1.25 about (−205.813, 7.597) | `PY C:\PX2work\run\AUD-M.scratch\latch_normals.py` (mesh normals, independent of the snapshot) against the snapshot's `latch.treatments.Sear.Chamfer1` and `NutV2.Fillet1` joins |
| 4 | a check that was `True` | Fixed. `closer_rod_C_computed_vs_CAD02` computes C(5.3225, 11.0000) from the pin axes (tilt −55.1091°, pitch 22.8254) and compares with CAD-02 | `grep -n "closer_rod_C_computed_vs_CAD02" data/cad_exports/tools/build_cad09.py`; read the code, lines 452–462 |
| 5 | drift fields typed | Fixed. `dim()` reads each dimension from the raw part files; plate band from faces; clearance from slot faces and slider dims; groove floor from the raw face. What is still typed is either a selector that the faces must match (stow-curve centre), a point given by a request (latch_contact's (−1.921, 18.813)), or text that a check compares with the raw dims | read `build_cad09.py` in full; JSON diff of the two submissions: `PY C:\PX2work\run\AUD-M.scratch\cad09r1_diff.py` → 53 numeric changes = 52 normal signs + the outer-curve clearance 0.05 → 0.04995. No number read from the CAD changed |
| 6 | LimbClamp not read | Read (left side). Verified below | `PY C:\PX2work\run\AUD-M.scratch\cad09r1_tip2.py`; SolidWorks read, `C:\PX2work\run\AUD-M.scratch\cad09r1_sw_limbclamp.txt` |

## Checked and fine
- **Reproduction.** `git archive HEAD data/cad_exports data/cad_snapshots docs/cad` into scratch, `PY data/cad_exports/tools/build_cad09.py`: `34/34 checks pass`, snapshot sha1 7cf5eeac215b24f288bc034971b7aea1d123561d before and after, both figures identical (56000a96…, 4101de56…).
- **Scope and gaming.** `git diff 3e7c02dfeda2 HEAD --name-status`: 50 files, all added, all under `data/cad_exports/`, `data/cad_snapshots/2026-12-01_asbuilt_2.json`, `docs/cad/CAD-09*` and `ops/reports/CAD-09.md`. No test, threshold, preset, frozen file or ops state. CAD-02's snapshot not edited. The two self-checks that disappeared (`3x33_shank_33_dia3`, `closer_rod_C_5.323_11`) are replaced by stricter ones.
- **Read-only.** `PX2.SLDASM` mtime 1796018673.264 (2026-11-30 07:04:33), still the newest of the 159 SolidWorks files under PX2; no `~$` file. `cd C:\Users\gabri\OneDrive\PX2 && find Assemblies Components Fasteners Bearings -type f -newer Assemblies/PX2.SLDASM` prints nothing, before and after my own read. `part3_*.json` carry `mtime_before` = `mtime_after`.
- **Tip clamp, left, from the CAD-01 mesh pack** (independent of the builder's `part3_*.json`; limb tip frame rebuilt from the sweep dimensions): LimbClamp-1/-2 planes at m −2.5000 (facing +m) and +2.5000 (facing −m), a −20.0…0.0; outer faces m −4.5 and +4.5, so both walls 2.0; boss to m 7.5, ExtLimbClamp m 7.5…13.5 on the tension side; Ø6.05 bore about (a −10, m 7.75), 172 mesh vertices on it. Slot-end seat R 2.5000 at w +10.1213 (upper left, limb edge axis +10.0: 0.1213 clear) and w −9.8787 (lower left, limb edge axis −10.0: **0.1213 overlap**). Limb z extent at the lower left tip to 16.8003. Triangles touching each exit edge line (a −20, m ±2.5, |w| < 9.5) carry two normals only, the wall and the end face: sharp.
- **Tip clamp, in SolidWorks** (`LimbClamp.SLDPRT`, lock taken and released, `OpenDoc6` options 3, read-only True, closed, mtime unchanged): `D2@Sketch1` 5.0, `D3@Sketch1` 2.0, `D1@Sketch1` 25.0, `D1@Boss-Extrude1` 20.0, `D1@Sketch2` 6.05, `D2@Sketch3` 12.0, `D3@Sketch3` 4.1, `D1@Fillet1` 3.0, `D1@Fillet2` 4.0, `D1@Chamfer1/2` 0.5, all driving; material 6061-T6 (SS). No fillet or chamfer face at |y| 2.5 on the end faces within the limb's width (Fillet2 is at the leg corners z 16.1…20.1, Chamfer2 at |y| ≥ 4.0).
- **Clamp screws not through the limb.** Ø4.1 holes at part z 14.07…18.17 against the limb edge at 12.5 (raw faces); the limb part has no hole (features Sketch1, Sketch3, Sweep1, Fillet1). "Limb hole" in the CAD-02 change log is loose wording.
- **0.1213** is the same offset as PX2 `Parallel2` in `docs/cad/CAD_CHANGES_2026-12-01.md` line 26.
- **Midarm boxes and slot summary text** equal the raw booleans and the computed slot entries (end caps R 2.133 at (0.9062, −5.5136), R 2.1433 at (−6.3507, 6.6837), front slot ends −164.9697 / −179.6497).
- **Drift deltas**: 164.810 − 166.50 = −1.69; 165.0165 − 165.02 = −0.0035.
- **Requests** named in the report exist in `ops/requests/` (STR-1796101137, TRIG-1796101133, CORE-1796101143, BAL-1796101147, SUP-1796101152).
- **Provenance.** "validated" 0 times in the doc, the report and the snapshot; mechanisms, seat choice, pitch and masses `assumed`; derived values say so.
- **Tests.** `PY -m pytest -q -x -p no:cacheprovider` in the clone at c1a168a: exit 0, 219 passed, no F or E (this run prints no count line; I counted the dots), about 15 min with a second pytest (merge-audited) running beside it. Output in `C:PX2work
unAUD-M.scratchd09r1_pytest.txt`. `tests/test_drift.py` and `test_twin_fixes.py` (the two that glob `data/cad_snapshots/`) also run alone: pass.
- Everything listed under "Checked and fine" in audit #1 that the rework did not touch (limb root from the mesh pack, crown dimensions and stray retainer in SolidWorks, pins, plates, slots, sliders, groove floor, interference volumes, Preload primary) stands: the JSON diff shows those values unchanged.

## Not checked, and why
- **Right-hand tip clamp parts in SolidWorks** (MirrorLimbClamp, MirrorExtLimbClamp, MirrorLimbClampSpacer): my numbers for the right side come from the CAD-01 meshes and transforms only.
- **Body boolean of LimbClamp-2 against the lower left limb**: needs PX2.SLDASM open; the supervisor's note forbids assembly-wide work after two kills. The 0.1213 is from face axes (builder) and mesh extents (me).
- **Anything else that needs PX2.SLDASM**: the D3 attachment vertex on NutV2, the MirrorA. Cam-3 warning (the builder's first-session print is the only source), the Preload switch. Same reason as in audit #1.
- **CAD-02 values cited** (knob groove, sear blind hole, trigger spot face, pin paths, travel limit, string lengths): taken as merged and audited.
- **Which of `D2` / `D8` / `D14@Sketch1@Sear`** drives each R 1.25 notch arc: the builder lists it as not read; all three are 1.25, so the radius does not depend on it.
- **TriggerSpringSupport seat position and angles**, rear holder blend R 4→15: not recomputed (as in audit #1).
- **Convergence (D)**: no solver. **Under-load behaviour** (screw back-out, which seat the string takes, limb in the clamp): outside a geometry read; the snapshot labels these `assumed`.
- **Figures**: unchanged since audit #1 (same hashes), not looked at again.

## Out of scope (does not change the verdict)
1. **Right side: the tip clamps are 0.09 mm into the limbs.** Relative to 25mm Limb-3 and Limb-4, MirrorLimbClamp-1/-2 have their slot walls at m −2.5906 and +2.4094 (limb faces ±2.5): the tension-side wall overlaps the limb by **0.0906 mm** over the 20 × 20 mm flat (about 36 mm³ per limb, from meshes, no boolean), the compression side is 0.0906 clear, and the clamp sits 0.0423 past the limb's end. Cause: the riser's right side is mirrored about y −0.05 (clamp points y +72.7404 / −72.8404, already in the doc) while MirrorA. Cam-3 mirrors about y 0; 0.1 mm × cos / sin of the tip direction gives 0.0906 / 0.0423. Across the width the right side repeats the left (0.1213 clear upper, 0.1213 overlap lower). So `limb_tip_clamp` ("gap 0, no squeeze") holds for the left limbs only. The builder says the right-hand parts were not read; the consequence was not known. Reproduce: `PY C:\PX2work\run\AUD-M.scratch\cad09r1_tip2.py` (blocks `upper_right`, `lower_right`). For CAD (edit candidate with the 0.1213 z offset) and STR-10 (tip boundary condition). Request filed: CAD-1796104425.
2. **Tip clamp, part sanity, for a design task**: the limb leaves a zero-clearance 6061 slot over two sharp edges, on walls 2.0 mm thick. The builder reported it (SUP-1796101152). A radius on the exit edges costs nothing; whether 2.0 mm of 6061 is enough is STR-10's to compute.
3. **Drift detector after merge**: `2026-12-01_asbuilt_2.json` is not in `KNOWN_SNAPSHOTS`, so `python -m px2_twin drift` will stop with exit 3 until CORE classifies it. That is the designed behaviour and the builder's request CORE-1796101143 covers it; `tests/test_drift.py` passes either way.
4. **Nut–sear engagement** (audit #1, note 1) is now in the snapshot and requested from TRIG (TRIG-1796101133). Still the first thing TRIG-13 should look at.
5. One sentence of the builder's report is garbled ("Tests: `PY -m pytest -q` on the rework commit: No test, threshold…"). The content is there in the next paragraph.
