# Audit CAD-02 #3 — PASS

Branch `task/CAD-02`, commit `f20fb20`, base `c041f40`, 2026-12-01. Auditor AUD-M on the MSI.

No finding. The three findings of audit #2 are fixed, and the two things this rework added on its own (the sear blind hole, the relations that place the primary string kink) hold against my own arithmetic on the raw reads. I would build on this file.

All numbers are geometry read from the CAD (nominal) unless labelled otherwise. Nothing is measured. I did not open SolidWorks in this round (see "Not checked"): the values I compare with are my own reads of audits #1 and #2, kept in `C:\PX2work\run\AUD-M.scratch\cad02\` and `...\cad02r2\`. `PX2.SLDASM` file time is still 1796018673 (2026-11-30 07:04:33), and no `.sld*` file under `OneDrive\PX2` is newer.

`PY` = `C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe`. Commands run from the clone root. Scripts of this round: `C:\PX2work\run\AUD-M.scratch\cad02r3\`.

## What it has to do (A.1, my words)

Unchanged. CAD-02 makes no part. It makes the one file the simulations take their geometry from, and they will not re-read the CAD behind it. So:

- every value is what the saved CAD holds today, with the dimension or entity it came from;
- a part that is a stack of layers is given with its layers, and a local cut is given with the y range it exists in;
- a value that is derived says so; a value that is not given says why, and the reason is true;
- a judgement ("reads as an error", "the kink moved because") rests on something that was read, and a judgement that was wrong is withdrawn where it was sent;
- nothing in the CAD is edited or saved, and nothing is called measured.

## Assumptions: mine vs the builder's

| Subject | Mine | Builder, rework 2 | Result |
|---|---|---|---|
| Sections not touched by this rework (frame, linkage, slots, pin paths, full-draw placement, offsets, cam z, materials, limb, nut pivot, y-layers, primary string segments) | as audits #1 and #2 | unchanged: key-by-key difference from commit `ea5f7ac` shows additions and reworded strings only, no changed number | agrees |
| Secondary string, handoff convention | 116.3911 + 31.5124 + 13.9621 + 3.1509 = 165.0165; handoff model 165.0199 | same four segments, same sum; model value labelled `simulated` | agrees |
| Cable on the knob | torus major 7.5, minor 1.5 at z 20.0001, lips z 18.0…18.25 and 21.75…22.0; the cable lies in the groove | same; the "error" is withdrawn in the snapshot, the change log, the report and by SUP-1796089500 | agrees |
| Trigger spot face | `Cut-Extrude3`, R 2.1, \|y\| < 2.1, floor 6.927 mm² per half, normal (0.147, 0, 0.989) | same; band 0 carries the exception and the straight edge that closes the notch from \|y\| 2.1 | agrees |
| Sear blind hole | my audit #2 read: Ø1.6, y ±0.8, box x −207.124…−204.182, z 10.171…13.109, floor at about (−204.78, 10.75); wall "about 1.0" (my rough estimate) | floor centre (−204.7788, 10.7464), depth 2.5; wall 1.849 along the axis, 1.167 least | agrees; my 1.0 was too low, see "Checked and fine" |
| What places the primary kink | not looked at in audit #2 | corner at y 4.9000 = NutV2 face 3.4 + `D3@Sketch2` 1.5; on 2026-11-29 6.750 = 5.250 + 1.5; not the nut angle | agrees, recomputed below |

## Findings

| # | Finding | Numbers | Reproduce |
|---|---|---|---|
| | None. | | |

## Checked and fine

- **Reproduction (C).** `git archive HEAD data` into a scratch folder, `USERPROFILE` and `HOME` pointed at an empty folder, `PY data/cad_exports/tools/build_cad02.py`: 57/57, exit 0, output byte-identical to the committed snapshot, sha256 `716df6dc…76d9` as reported.
- **What changed since audit #2.** `PY C:\PX2work\run\AUD-M.scratch\cad02r3\jdiff.py <snapshot at ea5f7ac> data/cad_snapshots/2026-12-01_asbuilt.json` (output in `jdiff.txt`): 13 new checks, the knob groove, the spot face, the sear hole, the secondary length, the kink explanation, three reworded strings. No number that was in the file before has changed. `build_cad02.py` shows 2490 changed lines; 244 without whitespace (line endings).
- **Audit #2 finding 1 (secondary length): fixed.** Value 165.0165 with its four segments, two marked construction, and the handoff model's 165.0199 beside it, labelled `simulated`. `PY C:\PX2work\run\AUD-M.scratch\cad02r2\chk_secondary.py` gives the same model output today (span 116.4167, wrap 48.6032).
- **Audit #2 finding 2 (knob groove): fixed.** `cable_posts.*.groove` equals my torus read (centre z 20.0001, major 7.5, minor 1.5, face z 18.526…21.475, lips 0.25). The "half the cable is inside the knob" statement no longer appears anywhere except as a withdrawal. SUP acted on SUP-1796089500 (decisions log, tick 02:56).
- **Audit #2 finding 3 (spot face): fixed.** `PY C:\PX2work\run\AUD-M.scratch\cad02r2\chk_layers.py` (last lines): the snapshot's notch corners and cylinder equal my read; band 0 says the notch is for \|y\| < 2.1 only and names `Cut-Extrude3`.
- **Sear hole wall, recomputed by hand** from the sear outline in the snapshot. Underside of the tail: line (−206.0978, 8.8145) → (−194.4413, 11.5382). Floor centre to that line 1.581 mm; along the hole axis (0.699, −0.715) that is 1.848. Floor edge point (−205.351, 10.187) to the line 1.167; to the R 1.25 inside radius about (−205.8134, 7.5973) 1.381. So 1.167 is the least, as given (derived, as labelled). Mouth to floor 2.5000 = `D1@Cut-Extrude1`.
- **Primary kink, recomputed by hand** from the sketch numbers. Span produced to the straight: today y 4.9000, 2026-11-29 y 6.7500. Arc centre 4.9 − 1.5·tan(85.079°/2) = 3.5236. Relation 16 of the raw read is a distance between two points, one outside the sketch, value 1.5 (`D3`). The correction of the earlier "free nut" reading is right: a y distance does not change when the nut turns. It went to STR (STR-1796089504) and SUP (SUP-1796089500), and SUP rewrote the lines on STR-11, CAD-06 and CAD-09 (tick 02:56). No "free to turn" wording is left in the strings section or the change log.
- **Gaming (F).** `git diff c041f407a2a3 HEAD --stat -- tests tools px2_twin data/presets ops/run ops/state` is empty. No frozen file in the diff. The three files of acceptance line 8 differ by one line each.
- **Provenance (H).** 0 hits of `"measured"` or "validated" in the snapshot; the report and the change log say "nothing measured". The handoff model number is `simulated`, the grip point and limb card `assumed`, sums and wall thicknesses derived.
- **Tests.** `PY -m pytest -q` on `f20fb20`: exit code 0, 132 dots, 0 F, 0 E (log in `cad02r3\pytest.log`; this run prints no count line).
- **Nothing saved.** File time above. The builder reports one read-only open in this rework.
- **Requests.** STR-1796089504, SUP-1796089500, TRIG-1796089507 exist under `ops/requests/done/` on main, each marked "not audited yet", and their figures equal the snapshot.

## Not checked, and why

- **No SolidWorks read in this round.** Every new CAD value in this rework either equals a read I made in audit #2 (knob torus, spot face, sear hole box and floor) or follows by arithmetic from values I read in audit #1 (string sketch). Two raw reads are therefore taken on the builder's word: the 19 relations of `Sketch2` as listed in `raw_primary_relations_v3.json` (I checked their numbers against the sketch geometry, not the relation types against SolidWorks), and the pairing of each secondary spline with its end points in `raw_secondary_segments_v3.json` (the lengths and end points equal my audit #1 read).
- **That the outside point of `D3` is the NutV2 vertex.** By elimination only: the sketch has five outside references (three LeftCam edges, the Right Plane, one NutV2 vertex, read by me in audit #2) and the raw relations show five outside entities, of which one is a point.
- **What the kink referred to on 2026-11-29.** Nobody kept that day's relations. The 5.250 is derived, and the snapshot says so.
- **No SolidWorks solve at full draw and no interference check there.** CAD-04's job.
- **Preload values** (string z 24.0…27.0, cam z 23.400, the 231.7239 shift). I did not switch configuration in any of the three audits.
- **Trigger fillet radii by edge**, and the rounded blade surfaces. On CAD-09.
- **Latch loops segment by segment.** Compared by level, exact face area and at the tab; not every line and arc.
- **The 51-point sampling check of the y 0 outline.** I did not write my own containment test; I relied on the face comparison of audit #2 and on the tab segments.
- **The 22 loose-ended spline edges** of the first raw read: not re-tessellated.
- **The drift detector.** No test or tool reads the new snapshot yet (CORE-09).

## Out of scope, no effect on the verdict

- **The NutV2 vertex of `D3` can be named.** The snapshot says "not identified" because the nearest vertex, B(−183.9204, 3.4, 10.9404), is 1.5254 mm from the corner in plan. That is hypot(0.2771, 1.5000): the vertex is exactly 1.5000 from the corner in y. `D3` reads as a dimension along y to that vertex. For CAD-09, which carries the open item.
- **Absolute paths with the Windows user name** (`C:\Users\gabri\OneDrive\PX2\...`) are in two files this branch adds: `data/cad_exports/2026-12-01_CAD-02_raw/backup_result.json` and `raw_string_dims_v2.json`. Six files already on main have the same (CAD-00 positions, the CAD-01 raw pack, the trigger-zone envelope, `ops/BOOTSTRAP.md`, `tools/runner/runner.py`), so this is not new with CAD-02. The repository is public: SUP may want one pass that makes these paths relative. `git grep -l "Users.*gabri" HEAD -- data docs ops tools`.
- **Sear tail, 1.17 mm behind the Ø1.6 hole**, 6061-T6 as assigned, in the part that holds the nut. Under the 2 mm look-closely line of the audit standard. CAD-02 reports it and does not judge it, which is right for a read-only snapshot; TRIG-14 has the check at 517 and 600 N. It should not be lost.
- **Still open from audit #2:** the `MirrorA. Cam-3` warning after a rebuild in memory, and `RearPin_TravelLimit` letting the rear pin go 1.0 mm past stow. Both are on CAD-09 and CAD-03.
