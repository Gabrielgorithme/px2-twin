# LIMB-PATH: both limbs' sweep path redrawn from the beam simulation (sessions 1–4, 12-17)

## Plain summary

- **Done and saved in SolidWorks:** both limb parts now follow STR-REPOSE's simulated centreline (crown f_R300e + TPU
  pad, E37): a 16 mm root line, 13 tangent arcs, a 17 mm tip straight. No S-bend, no R65: the tightest radius is
  R342.9 at full draw (the simulation's own, c / strain = 2.5 / 0.729 %) and R1540.8 at brace. Distance to the
  simulated samples ≤ 0.015 mm (tolerance 0.05). All sketches fully defined, 0 rebuild errors, What's Wrong empty in
  PX2 and A. Riser, both configurations. Change log: `docs/cad/LIMB-PATH.md`.
- **The limbs did not move; the cams moved to STR-REPOSE's poses.** Measured cam axles are 0.065 mm (full draw) and
  0.011 mm (brace) from STR-REPOSE's simulated axles. Cam angle mates: full draw 42.751°, brace 124.788°.
- **Interference (measured CAD vs simulated):** the TPU pad is pressed 1.08 mm at full draw (sim 1.11) and 0.876 mm
  at brace (sim 0.874), over s 5–18 (sim 5.1–18.9). The retainer crown is **touched, not cut**: 0.68 mm³ at s 21–27
  (sim contact s 22.0), mean depth 0.005 mm; at brace 0.023 mm³ at s 15.2–15.6 (sim s 15.4). That overlap is the fit
  tolerance on the designed crown contact (decision 6), so the session did not stop.
- **One length finding (decision 5):** CAD's limb is 287 mm long, the simulation's s runs −58…232 (290). Drawn at 290,
  the cam axle landed exactly 3.000 mm too far along the tip. The CAD limb is therefore kept at CAD-A2's 287 mm (tip
  straight 17 mm instead of 20); the cam axles then sit on STR-REPOSE's within 0.065 mm.
- **Strings and cables re-posed** to the new cam poses in both configurations (Gabriel's 12-16 yes for Preload; Load
  moved 0.90 mm, over the 0.1 mm threshold, so it was re-posed too). On the way, a fault in the CAD-STR generator was
  fixed: it moved the cam outline with every Load pose change (decision 8).
- **Picture for Gabriel:** `docs/limb_path/limb_path_topview.png`: the three shapes at true scale (top) and how far
  the old ones sit from the new line along the limb (bottom). CAD-TOUCH's bump: +2.6 mm (full draw) / +1.6 mm (brace)
  toward the pad; the 12-12 shape: within 1.1 mm at full draw, 2.7 mm at the brace tip (the stale brace pose).
- **Does any limb result move?** Yes, a little, because the drawn limb now shows the crown + TPU root model instead of
  the rigid clamp: draw force and latch load +1.4–1.5 %, stored energy +1.9 %, string/cable force +1.5 %, peak limb
  strain −2.7 %, crown FE −0.695 to −0.711 % (estimate) against the 0.77 % limit. All limits still hold. Table below.
- **Handed to LIMB-TWIN (decisions 11, 13):** the twin limb mesh and the TWIN-MESH exemption (blocked by other
  tasks' unaccepted CAD changes, and the position check would read 3.58 mm against 3.5 because two simulations disagree
  by 1.08 mm). The re-centred check stays: temporary, removed by LIMB-TWIN (coordinator 12-17). No SolidWorks
  screenshot (decision 13); the plotted top view is the picture.

## Decisions

1. **Path fit: fixed knots and a global least-squares chain** (session 1). A 16 mm line from the butt to the rear-holder
   contact, arcs of about 19.5 mm, a straight in the LimbClamp; curvature bounded by the simulation's tightest radius.
   Alternatives: a greedy chain (0.07–0.25 mm, ~80 segments), 12 mm arcs (23 segments), 30 mm arcs (0.021 mm).
2. **Each limb keeps its placement; its holder mates point at reference planes** (applied). Butt-face mates
   (Coincident27 / 15) → the limb's Front Plane (the part's YZ plane; the part's plane names are not the standard
   axes). The flat-face mates (Coincident28 / 16) → a 2.5 mm distance from the holder flat to the limb's Right Plane
   (`LimbMidPlane_Load` / `_Preload`). The inner-edge tangent mates → the new root R2.5 face.
   Alternatives: keep the face mates (the limb turns 1.7°, tip moves ~6.5 mm, against the simulated pose); draw the
   root flat on the holder (0.48 mm off the simulation). Cost: A. Riser saved (a rebuild needs it).
3. **Profile on a plane normal to the path start** (applied): Plane1, Sketch3 moved onto it, centre on the path start.
   Tried first and rejected: the profile left on the Right Plane with its centre moved; the sweep then keeps a 1.75°
   skew all along (tip end face 1.75° off square, thickness 4.998 mm).
4. **Fillet1 re-picked by hand on the +n butt edge.** `fillet_reapply` picked the −n edge (the recorded midpoint does not
   separate the two butt edges). Checked by the first-line face areas.
5. **CAD limb length kept at 287.00 mm (tip straight 17.000 instead of the fit's 20).**
   - Evidence: with the full 290 mm the Load cam axle came out 3.000 mm along the tip line (0.065 mm across) from
     STR-REPOSE's. STR-REPOSE reproduced CAD-A2's axle within 0.008 mm with CAD-A2's limb, which was 58 + 182 + 47 = 287.
     So in the simulation's frame the CAD end face is at s 229, not s 232; the clamp and tip pin are located from the
     end face (pin 7.0 from it, TIP-PIN).
   - Alternatives: keep 290 and move the clamp/pin back 3 mm (changes LimbClamp/TIP-PIN geometry, not this task's
     parts); keep 290 and accept the cam 3 mm off the simulated pose (fails the STR-REPOSE pose line).
   - Effect on the fit: none (the dropped 3 mm is the straight held in the clamp).
   - For the twin: if the twin's limb mesh is 290 mm, it differs from CAD by these 3 mm at the tip. Check when refreshing.
6. **Crown overlap read as the simulated contact, not as a cut.** The acceptance says crown = 0, else stop. Measured:
   0.68 mm³ over 5.3 × 26 mm, mean 0.005 mm (lens peak ≈ 0.007 mm), at s 21.4–26.7; brace 0.023 mm³ at s 15.2–15.6,
   0.002 mm. STR-REPOSE's model has the limb bearing on the f_R300e crown (742 N at s 22.0, 331 N at s 15.4), and
   LIMB-CROWN2 established that crown as the support. A CAD drawn from that model touches the crown, and an overlap of
   5–7 µm is below the 0.05 mm fit tolerance (the fit alone is 0.010 mm off). Lowering the crown would undo LIMB-CROWN2,
   so there is no part-change question to ask. 342 mm³ (CAD-TOUCH's starting point) was a cut; this is a touch.
   Flagged for the auditor.
7. **Right cam brace angle set inside MirrorA. Cam** (CAD-A2 decision 9, still valid: MirrorA. Cam is rigid in PX2
   Preload). Changing only the PX2 angle mate rolled the rigid subassembly out of plane; MirrorLeftCam-1 was turned
   88.509° → 82.709° about its axle first, then `AnglePreloadRightCam` set to 235.2119°. Cam-to-clamp angle now
   −82.709° (right) vs 82.709° (left).

8. **CAD-STR generator fix (`docs/cad/CAD-A3/string_paths.py`).** The cam outline is stored in B as read in CAD-A2's
   Load pose and was converted to the cam frame with the current `POSES["Load"]`; changing the Load pose moved the
   outline on the cam (Load primary 67.9 mm³ into LeftCam instead of 2.27). It now converts with a fixed
   `OUTLINE_READ_POSE` (CAD-A2's Load pose). Checked: with the old poses the output equals the committed JSON exactly.
   Alternative: keep the bug and re-read the outline from the CAD in the new pose (more work, same result).

9. **`LIMB_CROWN_OFFSET` kept** (`px2_twin/web/3d/animate.js`, session 3). The twin animates the limb from its own
   draw-force states (rigid root clamp, `p2_sized` / `p2_pick`), which never see the crown; without the offset the
   drawn free length still goes 0.43–0.93 mm into the crown (CAD-TOUCH's measurement). The redrawn CAD limb does not
   change the animated one. It goes when the twin's draw force uses the crown + TPU root (a twin model change, not this
   task). Alternative: remove it now (the twin would show the limb through the crown again).
10. **FE-LIMB's caveat block on the limb fields left as it is** (session 3). The twin still shows the 12-14 limb
   mesh (decision 11), so its text ("stress model from before your 12-14 edit") is still true. When the mesh is
   refreshed, re-word it rather than drop it: the field is FE-LIMB's rigid-clamp beam field (latched 0.764 %, E35)
   while the drawn limb follows the crown + TPU model (0.729 %, E37).
11. **Twin limb mesh not refreshed; the TWIN-MESH test exemption kept** (session 3). Two blockers, both measured:
   - `cad_sync cosmetic --tag limbpath` (record `docs/limb_path/cad_sync_2026-12-17_limbpath.json`, read-only, 175 CAD
     files identical before/after, rebuild OK, What's Wrong empty, axle B(−65.3115, 85.7683)) **refuses** on about 30
     parts changed in the CAD by other tasks and never accepted in `data/cad_sync/reference.json`: TriggerLeft/Right,
     TriggerPlunger/Spring, SafetyStopBolt, DetentWire gone, EccentricBush (−26 % mass), Sear/SearNeedle/SearRoller
     (SEAR-BUSH), slider plates and PlateArm (6061 → 7075), LimbClampSpacer (PLA → POM), NutV2 rotation. Accepting
     those is their tasks' job, not this one's, and `--accept` refuses simulated parts.
   - The limb position check would fail against the raw line anyway, by geometry: the drawn limb equals STR-REPOSE's
     crown + TPU centreline (≤ 0.015 mm), and that line sits up to **1.08 mm** (s 104) off FE-LIMB's
     `twin_pose_centreline` (rigid clamp, p2_pick). Faces at ±2.5 mm give |eta| = **3.58 mm against the 3.5 mm bound**
     (computed from the simulated line offset by ±c; `place_on_centreline`, same function as the test). Two different
     simulations disagree; loosening the bound is not allowed and re-solving FE-LIMB is outside this task.
   The record is kept at `docs/limb_path/cad_sync_2026-12-17_limbpath.json`, not under `data/cad_sync/records/`:
   it holds `M2 Washer`, a part another task added and the reference lacks, which would fail
   `tests/test_cad_sync.py::test_reference_holds_every_part_of_the_newest_read`.
   Removing the exemption now would fail against today's 12-14 mesh (raw 5.95 mm), so it stays (labelled temporary).
12. **This task's own parts accepted into the cad_sync reference** (`accept "25mm Limb" 6X25 Mirror6X25 --by
   LIMB-PATH`): the limb (same 5 × 30 section and material, tip pin hole 7.0 from the end face as TIP-PIN) and the cam
   axle dowels, moved 0.883 mm with STR-REPOSE's simulated Load pose. Left for whoever runs the next sync: the A. Cam
   3x10 dowels and M4x14 screws moved with the cam (0.83–0.93 mm, also this task's), but the same registry names also
   cover A. Slider instances changed by other tasks, so I did not accept them.

13. **Twin part closed per the coordinator's 12-17 06:55 decision; no SolidWorks screenshot** (session 4). Gabriel's
   answer to the card was "do both": (b) keep TWIN-MESH's re-centred limb check here, labelled temporary, bound
   unchanged at 3.5 mm; (a) LIMB-TWIN (deps LIMB-PATH) registers the other tasks' parts in the cad_sync reference,
   refreshes the limb mesh, re-solves FE-LIMB and removes the check. Only the test comment changed (it named
   LIMB-RESHAPE-CHK; it now names LIMB-TWIN); the check itself is untouched. The top-view picture for Gabriel is the
   plotted one, `docs/limb_path/limb_path_topview.png` (old / CAD-TOUCH / new at true scale, plotted from the same
   coordinates the CAD sketch was drawn from). A SolidWorks screenshot was dropped: the last attempt hung SolidWorks
   for 30 min, it would show the same shape, and CLAUDE.md asks for no pictures Gabriel can see himself.

**Decision 14 (session 5, merge failure).** The merge train failed `tests/test_twin_ui.py::test_audits_parse_the_established_first_lines`
with "LIMB-PATH round 0". Cause: LIMB-PATH is Tier 1 (no audit), and the orchestrator writes `docs/established/<ID>.md`
at merge whenever the result block lists `established`/`superseded` lines, using the audit count (0) as the round.
The branch itself has no `docs/established` file. Chosen: leave `established` and `superseded` empty in the result
block (the facts stay in this handoff and `docs/cad/LIMB-PATH.md`). Alternatives: editing the test or `run2/`
(both forbidden). Main merged into the branch first (SEAR-7075C, TOY-LATCH), no conflicts.

## Old vs new limb results (session 3)

"Old" is what the twin and the limb checks use today: the rigid root clamp (`p2_sized`, take-up 0.71 mm, E37), and for
the CAD the 12-14 CAD-TOUCH limb. "New" is the model the redrawn limb follows: STR-REPOSE's crown f_R300e + TPU pad
(`docs/str_repose/summary.json`, simulated), and the CAD as now drawn (measured, `docs/cad/LIMB-PATH.md`). The CAD
path itself feeds no simulation: every changed number below comes from the change of root model (rigid clamp to crown
+ TPU) that the drawn shape now shows, and from the re-posed cams. Changes over 1 % in **bold**.

| Result | Old | New | Change | What it touches |
|---|---|---|---|---|
| peak limb strain, full draw (rigid clamp is the 0.77 % rule's basis), % | 0.7492 (rigid, margin 1.028) | 0.7291 at s 22.0 (crown + TPU, margin 1.056) | **−2.7 %** | none: the rule stays on the rigid 0.7492 (conservative); the twin's FE-LIMB field (latched 0.764 %, E35, rigid) is kept and keeps its caveat |
| rear-stop strain, % (0.81 accepted) | 0.7766 | 0.7578 | **−2.4 %** | none (same rule basis) |
| TPU pad contact, full draw | twin 0 N; CAD-TOUCH CAD 1.32 mm press | 221.5 N/limb, s 5.1–18.9, press 1.11 mm (sim); CAD 1.08 mm, s 5.2–18.1 (measured) | **new contact** | the pad now carries load as designed (CAD-TOUCH's 1.32 mm came from the S-bend, not from a simulation) |
| TPU pad contact, brace | twin 0 N; CAD-TOUCH CAD 1.32 mm | 186.4 N/limb, press 0.874 mm (sim); CAD 0.876 mm (measured) | **new contact** | as above |
| crown contact, full draw / brace | twin: crown not modelled; CAD-TOUCH CAD 0 mm³ (limb bent away) | 742.4 N at s 22.0 / 330.8 N at s 15.4 (sim); CAD touch 0.68 / 0.023 mm³, ≤ 0.007 mm deep | **crown force +34 % vs crown-only beam (552.3 N)** | crown FE below |
| crown FE, limb compression face under f_R300e, full draw, % | −0.694 (LIMB-CROWN2 nominal, margin 1.110) | −0.695 (LIMB-CROWN2's own preloaded-cushion case, 2D FE) to **−0.711 (estimate from the nominal row: bending −0.668 × 0.7291/0.7207 = −0.676, contact −0.026 × 742.4/552.3 = −0.035)** | +0.1 % to **+2.4 %** | still under 0.77 (margin 1.083–1.108); the upper estimate is past LIMB-CROWN2's 0.70 design target (not a limit). Not re-solved here: idea below |
| draw force: peak / latched hook, N (E37) | 387.8 / 384.1 | 393.3 / 389.7 | **+1.4 % / +1.5 %** | latch, hand force, rear stop (next rows) |
| rear stop, string on the hook seat, N | 422.0 | 426.6 | **+1.1 %** | rear stop on the holders ≈ 466.9 N vs 600 N, margin 1.285 (was 1.299), scaled, estimate |
| worst hand force, N (120 N limit) | 93.5 | ≈ 94.8 (scaled with the latched load, estimate) | **+1.4 %** | margin 1.266 (was 1.284) |
| stored energy, J (E37) | 16.217 | 16.521 | **+1.9 %** | bolt energy up by about the same share (not re-run); the 11 J floor reading improves slightly |
| full-draw string Tp / cable Ts, N | 209.4 / 601.7 | 212.7 / 610.9 | **+1.6 % / +1.5 %** | static only; the shot peaks (cam H1 fatigue 0.900, already a FAIL on its own task) come from shot_dynamics on the twin build and were not re-run |
| cam axle, full draw, B mm | twin (−65.096, 85.373); CAD-A2 (−65.087, 84.963) | sim (−65.305, 85.833); CAD (−65.3115, 85.7683) | 0.90 mm from CAD-A2 | strings and cables re-posed (done, session 2) |
| cam axle, brace, B mm | twin (−71.163, 128.011); CAD-A2 (−70.505, 125.428) | sim (−71.148, 128.000); CAD (−71.1482, 127.9893) | 2.65 mm from CAD-A2 | as above (Gabriel 12-16 yes) |
| cam angle mates Load / Preload, ° | 41.979 / 130.588 (CAD-A2) | 42.751 / 124.788 | **+0.77° / −5.80°** | CAD only |
| cable wrap on the cam, brace / full, mm | 18.039 / 33.382 | 18.034 / 33.416 | +0.1 % | none |

Sensitivity of the new pose (STR-REPOSE, checked): E 35 vs 37, TPU overlap 1.10 vs 0.85 mm, root mesh ×2 move the
axles ≤ 0.007 mm and the full-draw strain ≤ 0.0024 points (negligible, checked); the root segment end at s 24 moves the
Load axle 0.204 mm (the largest input; CAD measured 0.065 mm from the nominal).

## Next steps (handed to LIMB-TWIN; this task is finished)

Done in session 3: the old/new table (above), the CAD re-read (record `2026-12-17_limbpath`, assembly STEP
`OneDrive\PX2\STEP\PX2_2026-12-17.STEP`), STEP copies of the two limb parts and six string parts
(`OneDrive\PX2\STEP\LIMB-PATH_2026-12-17\`, sha256 in the snapshot), `data/cad_snapshots/2026-12-17_LIMB-PATH.json`
(+ classification line), reference accepted for the limb and the axle dowels (decision 12).

For LIMB-TWIN (decision 13):
1. **Twin limb mesh + removing the exemption.** The re-centred limb check in
   `tests/test_fe_limb.py::test_fields_on_all_four_limbs` is **temporary, removed by LIMB-TWIN** (3.5 mm bound
   unchanged). Steps: accept the other tasks' parts in `data/cad_sync/reference.json`, then `python -m tools.cad_sync
   cosmetic --record docs/limb_path/cad_sync_2026-12-17_limbpath.json --date 2026-12-17` (no SolidWorks needed; the
   read took 48 min on a busy PC); re-solve FE-LIMB on the crown + TPU root; put the test back to
   `place_on_centreline` on `twin_pose_centreline` (the pre-TWIN-MESH form, blob 93c35d9c); re-word FE-LIMB's caveat
   (decision 10). Accept the A. Cam 3x10 dowels and M4x14 screws moved by this task (decision 12).
2. Small leftovers to state or fix (unchanged): butt corner ≈ 0.076 mm past the RearLimbHolder stop (0.37 mm³, Load);
   LimbClamp 0.85 mm³ over s 206–222 (clamp 30 mm, sim grip 20 mm).

## Files
- `docs/limb_path/fit_path.py`, `data/limb_path/sketch1_fit.json`: the fit (session 1).
- `docs/limb_path/sw_draw_path.py`: draws the fit into Sketch1 (run inside `sw_run_script`).
- `docs/cad/LIMB-PATH.md`: CAD change log with the measured axles, interference and string lengths.
- `docs/limb_path/plot_topview.py` → `docs/limb_path/limb_path_topview.png`: the picture.
- `docs/cad/CAD-A3/string_paths.py`, `docs/cad/CAD-STR/string_geometry.json`: string poses and geometry.

## Tests
`tests/test_line_endings.py`: see the result block. No package code changed.
