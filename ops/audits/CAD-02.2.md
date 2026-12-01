# Audit CAD-02 #2 — REWORK

Branch `task/CAD-02`, commit `ea5f7ac`, base `223d608`, 2026-12-01. Auditor AUD-M on the MSI.

The six findings of audit #1 are fixed, and I checked each fix against my own reads of SolidWorks. Every number in the snapshot that I re-read is right. Three statements are not: one value is left empty with a reason that does not hold, one entry reports a CAD error that is not one, and one sentence about the trigger outline is wrong in one place. All three are small edits; the third rework parks the task, so the list below is everything I found.

All numbers are geometry read from the CAD (nominal), by me, read-only, unless labelled otherwise. Nothing is measured. PX2.SLDASM was opened read-only and closed without saving: file time 1796018673.264 (2026-11-30 07:04:33) before and after, and no SolidWorks file under `OneDrive\PX2` is newer. SolidWorks lock taken and released.

`PY` = `C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe`. Commands run from the clone root. My scripts are in `C:\PX2work\run\AUD-M.scratch\cad02r2\` (audit #1: `...\cad02\`).

## What it has to do (A.1, my words)

Unchanged from audit #1. CAD-02 makes no part. It makes the one file the simulations take their geometry from, and they will not re-read the CAD behind it. So:

- every value is what the saved CAD holds today, with the dimension or entity it came from;
- a part that is a stack of layers is given with its layers;
- a value that is derived says so; a value that is not given says why, and the reason is true;
- a judgement ("reads as an error") rests on something that was read;
- nothing in the CAD is edited or saved, and nothing is called measured.

## Assumptions: mine vs the builder's

| Subject | Mine, from HANDOFF, the handoff code and my reads | Builder, rework | Result |
|---|---|---|---|
| Frame, linkage, slots, pin paths, full-draw placement, offsets, cam z, materials | as audit #1 | sections byte-for-byte unchanged since audit #1, except additions | agrees |
| Trigger | stepped: y 0 face whole part (652.70 mm²), flat at y 3.75 (119.15), lobe face y 5.25 (340.62) | same faces, same areas to 0.0005 mm², with y bands | agrees, one local exception: **finding 3** |
| Nut and sear layers | nut faces y ±3.4 (111.304) and ±1.5 (11.200); sear ±5.25 (122.663) | same | agrees |
| Load primary string | 164.810 per half in the handoff convention, 166.495 on 2026-11-29 | same, to 1e-4 | agrees |
| Load secondary string, handoff convention | defined in `Handoff_2026-11-29/code/draw_force/strings.py`, `secondary()`: straight from the post centre to the tangent point on the cam, plus the wrap to the fixed point. HANDOFF 3.1 and TRANSLATION_SHEET say "from the post centre" | "cannot be recovered from the number", value null | **differs, finding 1** |
| Cable on the post | CableKnob is a revolved part with an R 1.5 groove on R 7.5 at z 20.0; the Ø3 cable drawn at R 7.5, z 20.0 sits in it | "reads as an error": half the cable inside the knob cylinder, "no groove was read" | **differs, finding 2** |
| Limb section | 25.0 × 5.0 from `D2@Sketch3`, `D1@Sketch3` | same | agrees |
| Nut pivot | z 16.0; the simulator's nut is another shape | same, wording corrected | agrees |
| Full draw in SolidWorks | not reachable by an API drag | same conclusion | agrees (detail under "Checked and fine") |

## Findings

| # | Finding | Numbers | Reproduce |
|---|---|---|---|
| 1 | **The secondary string length in the handoff convention is left empty, and the reason given does not hold.** `strings.Load.secondary.length_mm.handoff_convention_per_side` is null because the 165.02 convention "cannot be recovered from the number". It does not have to be recovered from the number: it is written in the handoff code (`strings.py`, `secondary()`: `L = span + s`, the span from `POST` to the tangent point and the wrap `s` along the secondary pitch curve to its fixed end) and in words in HANDOFF 3.1 and TRANSLATION_SHEET line 76 ("from the post centre"). The four segments are already in the snapshot. Acceptance line 3 asks for the Load string lengths and allows "not read" only for a value that cannot be read. The same sentence is in the change log (§12) and in the report (answer 3). The builder's fallback statement, that 165.02 still stands because every segment equals the 2026-11-29 read, is right; with the value it becomes a number the drift detector can compare. | Today's sketch: post-centre line 116.3911 (construction, post (−188.1868, 27.6769) to (−79.589, 69.5503)) + spline 31.5124 to (−50.278, 63.7701) + spline 13.9621 to (−51.0039, 51.5352) + spline 3.1509 (construction) to (−53.8337, 50.1962) = **165.0165**. Handoff model, run today: 165.0199 = span 116.4167 + wrap 48.6032, tangent point (−79.565, 69.559), fixed point (−53.836, 50.195). Difference 0.003 mm (the model uses arcs with rounded centres). R 8 arc of the model 17.118; 13.9621 + 3.1509 = 17.113. | `PY C:\PX2work\run\AUD-M.scratch\cad02r2\chk_secondary.py` (needs the OneDrive handoff folder, so on the MSI) |
| 2 | **The cable on the knob is reported as a CAD error, and it is not one.** Change log §12 lists as (c) of "three things that read as errors": the cable centreline radius equals the knob radius, "so as drawn half the cable section is inside the knob cylinder (no groove was read)". The snapshot note says the same, and the report lists "cable on the knob surface" among the CAD-03 candidates sent to SUP (SUP-1796087111). Only the knob's cylinders had been read. The knob has a groove made for this cable: a torus about the knob axis at z 20.0, major radius 7.5, minor radius 1.5. The Ø3 cable drawn at R 7.5, z 20.0 lies exactly in it. The R 7.5 cylinders are two lips 0.25 mm high. `cable_posts.*.source` "cylindrical face R 7.5" with `z_range_B` 18.0…22.0 also reads as a plain R 7.5 post over 4 mm, which it is not. Same pattern as finding 5 of audit #1: a judgement sent to another lane on geometry that was not read. | CableKnob-1: torus centre B(−188.1868, 27.6769, 20.0001), axis z, major 7.5, minor 1.5, face from z 18.526 to 21.475. Dimensions `D1@Sketch1@CableKnob` = 1.5, `D2@Sketch1` = 7.5, `D3` = `D4@Sketch1` = 0.5, `D1@Chamfer1` = 0.25. Cylinder faces R 7.5: z 18.0…18.25 and 21.75…22.0 only (11.78 mm² each). Groove floor at R 6.0. | Block 2 of `C:\PX2work\run\AUD-M.scratch\cad02r2\sw_reads_r2.py` (SolidWorks, read-only, under 5 s). `grep -n "knob" docs/cad/CAD_CHANGES_2026-12-01.md` ; `PY -c "import json;print(json.load(open('data/cad_snapshots/2026-12-01_asbuilt.json',encoding='utf-8'))['strings']['anchors']['secondary']['notes'][2])"` |
| 3 | **The trigger's y 0 outline is not the largest section everywhere, as the stack says it is.** `stack.bands[0]` gives the y 0 outer loop as the outline for \|y\| 0…3.75, and `not_prismatic` calls it "the mid-plane (largest) section". On the rear tab the y 0 loop has a rectangular notch 4.2 long and 1.0 deep. That notch is `Cut-Extrude3`: a Ø4.2 spot face centred on the mid-plane, so it exists for \|y\| < 2.1 only and narrows to nothing there. From \|y\| 2.1 to 5.25 the tab edge is the straight line the y 5.25 face shows. A contact model that takes the band as written removes material over 3.75 mm of width that is there over 1.65 mm of it. The spot face is 8 to 10 mm behind the trigger pivot, on top of the tab; what bears there (the spring, I expect: `assumed`) I did not establish. `Cut-Extrude3` is not named anywhere in the snapshot. | y 0 loop, B (x, z): (−222.047, 6.917) → (−222.195, 5.928) → (−226.349, 6.546) → (−226.202, 7.535). y 5.25 loop: one line (−221.482, 6.833) → (−226.272, 7.546). My read: `Cut-Extrude3` cylinder R 2.1, y 0…2.1, x −226.375…−222.021, z 5.817…7.646; floor plane area 6.927 mm² (= π·2.1²/2), normal (0.147, 0, 0.989), same as the tab face. | `PY C:\PX2work\run\AUD-M.scratch\cad02r2\chk_layers.py` (last five lines) |

What the rework needs, as I read it:
1. Fill `handoff_convention_per_side` with the sum and its four segments (two of them construction geometry, say so), state the handoff model value 165.02 next to it, and correct the sentence in the change log and the report.
2. Read the CableKnob torus into a raw file, put the groove in `cable_posts`, withdraw (c) from the change log and the "cable on the knob surface" candidate, and tell SUP by a correction request (CAD-09 currently carries "knob groove" as an open read).
3. Give the spot face its own y band (\|y\| < 2.1) or say in the band that the notch at B(−226.3…−222.0, 5.9…7.5) belongs to \|y\| < 2.1 only, and name `Cut-Extrude3`.

Nothing else in the file needs to change. If it helps: I read where the sear's `Cut-Extrude1` is (the snapshot says "not read"): a Ø1.6 blind hole on the mid-plane, y −0.8…0.8, drilled into the sloped top face of the sear tail, x −207.12…−204.18, z 10.17…13.11, flat floor of 2.011 mm² at about B(−204.78, 10.75). It changes no y-face outline. About 1.0 mm of material is left between the floor and the underside of the tail (my estimate from two face planes, `derived`, not a read thickness).

## Checked and fine

- **Reproduction.** `git archive HEAD data` into a scratch folder, `USERPROFILE` and `HOME` pointed at an empty folder, `PY data/cad_exports/tools/build_cad02.py`: 44/44, exit 0, output byte-identical to the committed snapshot (201 856 bytes). The builder reads nothing outside the repository (finding 6 of audit #1: fixed).
- **Gaming (F).** `git diff 223d608a5871 HEAD -- tests tools px2_twin data/presets ops/run ops/state` is empty. No frozen file is in the diff. The three modified files are the wording edits of acceptance line 8, one line each. The 44 self-checks are the builder's own.
- **Audit #1 finding 1 (trigger layers): fixed.** My own face read of the four latch parts gives the same y-faces and the same areas as `layers` (largest difference 0.0005 mm²): `chk_layers.py`. `trigger_finger` is now on the blade: lowest point z −42.935, reach 49.034, front edge R 26 from 12.54 to 45.92 mm. I recomputed one row of the moment-arm table by hand (point (−216.759, −19.981): 25.868, as given).
- **Audit #1 findings 2 and 3 (strings): fixed.** Anchors and segment lengths equal my audit #1 read to 1e-4; primary 164.810 against 166.495, each sum says what it contains, body figures are marked "not a length". Re-read today: the sketch dimensions (D1 12.0, D3 1.5, D4 1.5; secondary D1 14.0 twice) and the external references. The primary has five in-context references, one to a NutV2 vertex; `Plane2` of the secondary has two references with status 0 (CableKnob and Tensioner faces). As reported.
- **Audit #1 finding 4 (limb): fixed.** 25.0 × 5.0 from the two sketch dimensions.
- **Audit #1 finding 5 (nut wording): fixed** in the snapshot and the change log; TRIG-1796087102 says to replace polygon and pivot together, and SUP has acted on it (decisions log, tick 02:16).
- **Nut/sear contact width 6.8.** The snapshot says the edge breaks were not located. I located them: none shortens the contact in y. The nut shelf plane runs the full width (x −191.3723…−189.8725, y −3.4…3.4, 10.200 mm² = 1.5 × 6.8). The sear land runs y −5.25…5.25. Nut `Fillet1`, `Fillet4`, `Fillet5` are on the head, around the string slot (z 19.6 and above). Sear `Chamfer1` is two faces across the full width, at the nose (x −190.22…−190.02) and at the tail (x −207.29…−207.10): both are in the outline already.
- **Pin paths as drawn.** Master sketch rear line −183.5197…−19.1797; `PinPathsLocal` rear line −183.5197…**−18.1797** (165.34). `RearPin_TravelLimit` 164.342, +0.998 / −164.342. The builder is right. My audit #1 sentence that both sketches equal the derived paths was wrong for `PinPathsLocal`.
- **Full draw, drag claim.** I tried `IDragOperator` myself on PlateArm-1 (modes 0 and 2, transform types 0, 1, 2, rotations about the lever pivot). The midarm, the carriage plate and the rear slider did not move (0.0). PlateArm-1's own transform changes by the raw transform, off its pivot, and `EditRebuild3` returns it to the saved transform exactly. So a drag gives no solved pose; the builder's conclusion holds (its detail "no transform changes" differs from what I saw on the dragged part itself). A. Arm-1 and A. Slider-1 are flexible (`Solving` 1), as the snapshot says. SUP has answered SUP-1796087111 (CAD-04 may use one temporary mate in memory).
- **Unchanged sections.** `frame`, `linkage`, `slots`, `string_seat`, `y_extents`, `lever_grip`, `cam_and_string_z`, `midarm_and_handles_offsets`, `px2_mates_by_configuration`, `nut_stop_angles` and the `full_draw_pose` numbers are identical to the first issue, which I checked in audit #1.
- **Wording edits (line 8).** 0 hits of "measured from CAD" in the three files; 1 line changed in each.
- **Provenance (H).** No value is called measured or validated. The limb card and the grip point are `assumed`; sums and placements are marked derived.
- **Tests.** `PY -m pytest -q`: exit code 0 on `ea5f7ac`. The run prints no count line here either.
- **Requests.** TRIG-1796087102, STR-1796087108 and SUP-1796087111 exist and were handled by SUP (ops/decisions/SUP.md, tick 02:16).

## Not checked, and why

- **No SolidWorks solve at full draw and no interference check there.** Needs a mate edit in memory; that is now CAD-04's job.
- **Preload values** (string z 24.0…27.0, cam z 23.400, the 231.7239 shift). I did not switch configuration in either audit.
- **The trigger edge treatments**: `VarFillet1` "0 to 5 mm", `Fillet7` R 20, the 0.5 mm chamfers. I saw their faces (the fillet takes the front edge of the blade between \|y\| 2.75 and 3.75) but did not read the radii.
- **Which sketch relation puts the primary kink at y 3.5236.** The builder did not find it; neither did I. I did not look.
- **Latch loops segment by segment.** I compared faces by level and exact area and looked at the tab segments; I did not check every line and arc.
- **String sketch geometry** was not re-read today (dimensions and references were). The audit #1 read stands.
- **Materials** were not re-read today; audit #1 read them from the part documents.
- **The 22 loose-ended spline edges** of the first raw read: not re-tessellated.
- **The test count.** Exit code only.
- **The drift detector.** No test or tool reads the new snapshot yet.

## Out of scope, no effect on the verdict

- **`MirrorA. Cam-3` shows a warning after a rebuild in memory.** `whats_wrong` on the assembly as opened: empty. After `EditRebuild3` on the read-only document: one warning on `MirrorA. Cam-3` (code 1, unknown). Discarded with the document. For the CAD lane before its next saved pass.
- **`RearPin_TravelLimit` lets the rear pin go 1.0 mm past stow** (to x −18.18, the `PinPathsLocal` line), where the master path and the slot end cap stop at −19.18. Already in the builder's list for CAD-03.
- **Sear spring hole**, numbers above: for TRIG and CAD-09, which already carries "sear cut".
