# TWIN-GAB5: limb colours follow the load, tip at the CAD clamp, weak-point colours, one mesh control

Branch `run2/TWIN-GAB5`. Spec `run2/specs/TWIN-GAB5.md` (Gabriel's twin list of 12-12). Labels: limb strains and loads
are `simulated` (draw_force / shot_dynamics on p2_sized, FE-LIMB, LIMB-ROOT), material `assumed` (nominal), geometry
from the CAD GLB `px2_2026-12-12`; distances, counts and frame costs read in the page are `measured`.

## Plain summary
- **Limb colours now ramp with the real load.** At every sample the twin already carries its own limb strain
  (`limb_strain_pct`: draw_force's elastica while cocking, shot_dynamics' while shooting). The limb shows the solved state
  (brace, full draw, rear stop, shot) whose strain is nearest, scaled by the sample's strain over the state's. At brace
  the limbs sit at 0.156 % (u 0.20), half-way through the draw 0.448 % (u 0.58), latched 0.744 % (u 0.96), at the rear
  stop 0.771 % (u 0.99), and they fall back through the launch. Before, they showed full draw (u 0.98) from the first
  sample to the release.
- **The rear-stop samples** (15 of 352) had no limb strain in the twin; they now carry draw_force's solved over-travel
  strain (the limbs are still drawn at full draw there, as before).
- **Tip at the clamp:** the tip field and its mesh now start at the CAD clamp mouth (s 212.16, was drawn at s 182),
  re-solved with the loads there. The end force passes about 2 mm before the mouth, so the clamp sees little bending:
  at full draw the tip's exit zone reads +0.014 / -0.054 % (was +0.125 / -0.177 %), and the band between s 182 and the
  mouth shows the beam strain (0.136 % at s 182 falling to about 0). Dense columns within 0.12 mm of the mouth and
  0.25 mm of the limb end on all four limbs.
- **Weak point** (new choice "FE scale: Margin | Weak point" under Colour in More): each part against its own maximum
  over the shown cycle, same 12-band rainbow, no dark red; the legend says it is not a margin; the selected part's panel
  gives its maximum (MPa, limbs % strain) and its margin. Margin stays the default.
- **Mesh:** one row Off / Auto / Black / White in place of "Mesh" (Off/On) plus "Mesh edges" (Auto/White/Black).

## 1. Limb colours follow the load

### Rule (`px2_twin/web/3d/limb_load.js`)
- Quantity: the bending fibre strain at the clamp (s = 0). The twin's scalar `limb_strain_pct` is exactly that
  (draw_force `strain_pct` and shot_dynamics `limb_strain_pct` are bending only); each solved state's key is the same
  quantity from its own solver: FE-LIMB `peak_bending_pct` (fe_limb_results.json, peak at s 0), LIMB-ROOT
  (|clamp.top| + |clamp.bot|) / 2 (loads.json). `test_limb_load.py` pins the keys to those files.
- Choice: nearest key among brace / full draw while loading (LIMB-ROOT's rear stop for the root and tip on the rear-stop samples, decision 16),
  plus the shot state in the launch and after the shot. Scale = sample strain / key: a uniform (`uFeScale`) on
  the limb's own material and on each limb's own patch material (same shader program): no upload, no draw, no program.
- Root, tip and free length always show the same solved state (the patch state is the FE-LIMB case's `case_map` state,
  or LIMB-ROOT's rear stop on the rear-stop samples themselves, where the string is past full draw; decision 16).
- A chosen case (case selector) or the baked view keeps the old behaviour (that case at 1.0x).

### Check: colour value against the twin's own limb strain (p2_sized, 250 gr, the twin's default request, 352 samples)
`scratch/gab5_ramp.py` (the rule mirrored in Python on `SERVICE.timeline`), `scratch/gab5_table.py`. The painted clamp
value is key x scale, equal to the twin's strain by construction; the columns show what each part of the limb paints.

| Sample (phase) | Twin limb strain, % | Free length: FE-LIMB case x scale (page) | Limb u peak (page, /0.78) | Root / tip: LIMB-ROOT state x scale (page) | Root max / min, % | Tip min, % |
|---|---|---|---|---|---|---|
| 0 brace (return) | 0.1555 | brace_E35 x 0.7943 | 0.200 | brace x 0.7942 | 0.144 / -0.187 | (new tip) |
| 87 mid draw | 0.4483 | brace_E35 x 2.2898 | 0.577 | brace x 2.2896 | 0.415 / -0.540 | |
| 144 full draw (stow, latched) | 0.7436 | latched_E35 x 0.9817 | 0.961 | full x 0.9970 | 0.673 / -0.698 | |
| 120 rear stop (latch) | 0.7714 | latched_E35 x 1.0184 | 0.997 | rear_stop x 0.9957 | 0.697 / -0.721 | |
| 225 launch | 0.5274 | latched_E35 x 0.6962 | 0.682 | full x 0.7071 | 0.477 / -0.495 | |
| 351 after the shot | 0.1557 | shot_peak_154gr_E35 x 0.8771 | 0.201 | shot x 0.9054 | 0.144 / -0.190 | |

Read in the page (`scratch/gab5_browser.py` -> `audit_out/twin_gab5_browser.json`, p2_sized, headless SwiftShader): the
same cases and scales on all four limbs (status `follows_limb_strain`), the limb material's `uFeScale` = scale x 0.987
(TWIN-GAB4's 0.77/0.78 display factor) and each limb's own patch material at the root/tip scale (never the shared one).
Before (same page, before the fix): `latched_E35` x 1.0 (u 0.979) at every sample from 0 to the release, `shot_peak`
(u 0.229) in the launch and after the shot.

All 352 samples carry a limb strain now (337 before; the 15 rear-stop samples 112-126 had none; those 15 carry it as
`limb_strain_overtravel_pct`, decision 16). Phases: return / catch
0.1555 % (brace), draw 0.1555 -> 0.4895 %, latch 0.5095 -> 0.7714 % (rear stop), stow / trigger / release 0.7436 %,
launch 0.7460 -> 0.1670 %, after the shot 0.1555..0.2688 % (ring-down).

### Error of the rule against the solved states (`scratch/gab5_err.py`)
At a solved state the scale is 1 and the field is that state's solved field exactly (brace, full draw, rear stop, shot).
Between states the shape error is bounded by a neighbouring solved field scaled to the other's clamp strain:

| Neighbour scaled -> solved state | Free length (beam) max error | Root tension max | Root compression min | Tip |
|---|---|---|---|---|
| brace x 3.869 -> full draw | 0.058 pts at s 82 (7.7 % of peak) | +2.3 % | -28 % (crown preload) | -3.5 / +1.0 % |
| full x 0.263 -> brace | 0.015 pts (7.7 %) | -2.3 % | +22 % | +3.7 / -1.0 % |
| full x 1.039 -> rear stop | — (same FE-LIMB field) | +0.2 % | -0.4 % | -1.0 / +0.8 % |
| shot x 1.139 -> brace | 0.0002 pts (0.1 %) | 0.0 % | -1.4 % | -0.4 / 0.0 % |
(tip column on LIMB-ROOT's s-182 tip fields, before section 2.)

With the switch at the mid strain (0.47 %) the error at the switch is about half of the end-to-end figures: beam free
length about 0.03 points (3.8 %), root tension face about 1 %, root compression face under the crown up to about 0.06
points (the crown's contact preload does not scale with the load: brace -0.236 % vs full-draw-shaped -0.18 %), tip
about 2 %. One colour band is 0.065 points (0.78 % / 12): every error is under one band. Between full draw and rear
stop, and between brace and the shot: under 1 %.

### Finding: the solved brace states are not today's brace
FE-LIMB's and LIMB-ROOT's brace states have 0.196 % at the clamp (bending); the twin's p2_sized brace today is
0.1555 % (draw_force `strain_pct`; `strain_total_pct` 0.1562 %), and its rear stop 0.7714 % in the cycle (draw_force's
largest over-travel point 0.7847 % total). The rule paints the twin's own value (brace field x 0.794); re-solving
LIMB-ROOT's brace on today's p2_sized would remove that scaling (idea below).

### Parts whose field stays at one load (status `not_scalable`)
| Part | Case | Why | Done |
|---|---|---|---|
| 4 limbs (FE-LIMB) | latched / brace / shot / dry fire | large-deflection elastica | **follow the load now** (this task) |
| NutV2 | L2_latched_600N_mu030_D2 | nonlinear nut-dowel contact, solved at 600 N mu 0.30 | panel: one fixed load |
| RearLimbHolder #1/#2, RiserLeft, RiserRight | shot_154gr_E40, dry_fire_EA300_E40 | bending pair and butt push do not scale together | panel: one fixed load (event peaks, shown in the launch only) |
| LeftCam | dry_fire_EA300_b_plastic | elastic-plastic dry fire | panel: one fixed load (dry fire only) |
| EccentricBush | trigger_overtravel_45N_bush | no twin channel for the pull force | panel: one fixed load |
| Tensioner | dry_fire_2300N_ep_c_leg2 | elastic-plastic | panel: one fixed load |
| LimbClamp | shot_peak_154gr_E40_c_assembly | 3-body contact | panel: one fixed load |
None of the others has solved states at other loads to choose from, so they cannot follow the cycle the same way; their
panel status now ends with "the colour is for this one fixed load: it does not follow the cycle".

## 2. Tip field and mesh at the CAD clamp

### Where the clamp is (CAD GLB px2_2026-12-12, `scratch/gab5_clamp.py`)
The limb and LimbClamp vertices projected on the limb's straight tip axis: the clamp mouth is 30.158 mm past the
viewer's s-182 point (s 212.158) and the limb end 16.85 mm inside it (s 229.009), identical on the four limbs. LIMB-ROOT's
tip model has its slot floor at a = 17: 0.15 mm from the CAD end. (The CAD grip, free length 212, is STR-10's; the
sizing model keeps 182, STR-03.)

### Loads at the real clamp exit (`docs/fe/limb_root/tip_cad.py`, statics, no fit)
On the straight tip the moment is M(s) = M(182) - Fn (s - 182) with the same end force; dM/ds = -Fn matches the
elastica's own 157 -> 182 slope within 1.2 % (ratio 0.987-0.998). The end force's line crosses the limb at s 209.8-209.97
(full, rear stop), 214.5 (brace, shot): about 2 mm before the CAD mouth at full draw. So at the mouth the bending
moment is almost zero (full draw +391 N mm, was -5001 at s 182). `rear_stop_E40`: LIMB-ROOT scaled its moments by
40/35 but not the end force tip2d loads with; scaled here too (decision 6).

### Tip re-solved: old / new (LIMB-ROOT tip2d base case, nominal material, mu 0.2, base mesh; 6 CalculiX 2D solves, local)
| State | M at exit, N mm: old (s 182) / new (s 212.16) | Exit zone max / min %, old | new (face) | Exit-round pressure, MPa old / new | Interlaminar tau max, MPa old / new | Beam check a -15 |
|---|---|---|---|---|---|---|
| brace | -1241 / -88 | 0.0317 / -0.0459 | 0.0039 (top) / -0.0053 (bot) | 0.6 / 2.3 | 3.8 / 0.8 | -2.3 % |
| full | -5001 / 391 | 0.1253 / -0.1767 | 0.0135 (bot) / -0.0536 (top) | 2.4 / 17.2 | 11.9 / 6.9 | -5.9 % |
| rear_stop | -5252 / 439 | 0.1314 / -0.1851 | 0.0148 (bot) / -0.0576 (top) | 2.6 / 19.5 | 12.2 / 7.4 | -6.0 % |
| shot | -1087 / -77 | 0.0278 / -0.0403 | 0.0034 (top) / -0.0047 (bot) | 0.5 / 2.1 | 3.4 / 0.7 | -2.4 % |
| full_E40 | -5716 / 447 | 0.1253 / -0.1756 | 0.0141 (bot) / -0.0547 (top) | 2.5 / 20.7 | 12.4 / 7.7 | -5.9 % |
| rear_stop_E40 | -6003 / 502 | 0.1454 / -0.2111 | 0.0154 (bot) / -0.0589 (top) | 3.0 / 23.2 | 16.0 / 8.2 | -6.0 % |

- The exit-zone strain drops by about 3x at full draw (the bending at the mouth is nearly gone); the largest value is
  now the top face's compression where the limb bears on the exit round (a 1.5, pressure 17.2 MPa at full draw,
  was 2.4). The exit-zone table now takes the max and min over both faces and names the face (decision 7);
  LIMB-ROOT's face-only values are kept (`exit_zone_faces`), and the s-182 rows with their mu / material / mesh rows
  are kept under `results.json` `tip_s182`; the old field files under `data/fe_fields/limb_root/_archive/`.
- The beam check at a -15 (s 197.2, 10 mm from the loaded cut) reads -2.3 % (brace) to -6.0 % (rear stop) against the
  beam; LIMB-ROOT's at s 167 read -1.7..-2.3 %. Larger because the moment there is small and the cut's St Venant zone
  (a < -19) is closer to it in relative terms; the drawn tip starts at a -2.66, far from it.
- The mu / material / mesh sensitivity rows were not re-run at the new exit (not needed for the picture; idea below).

### Drawn
- The tip field's a = 0 is at the CAD mouth (pack `tip_exit_s_mm` 212.158; `fe_limb_root.js` `patchBase`).
- New grip band between s 182 and the tip field's first column (s 209.5): the beam strain from the same end force,
  linear through the thickness, beam stations every 2 mm (drawn in the mesh view as section rings). Full draw: 0.136 /
  -0.124 % at s 182 falling to about 0 at s 209.5. It is a third patch in the same limb mesh (no draw call) and goes
  through the same per-limb scale.

### Check: dense tip columns against the CAD (page, all four limbs)
| Pose | a = 0 column to the CAD mouth | a = 17 column (slot floor) to the CAD limb end |
|---|---|---|
| before, CAD pose and full draw | 30.149 mm | 30.000 mm |
| now, CAD pose | 0.122 mm | 0.246 mm |
| now, full draw (posed, against the LimbClamp's own pose) | 0.122 mm | 0.246 mm |
(0.246 = the 0.15 mm slot-floor difference plus the 0.1 mm of the measured mouth; both within 0.5 mm.) The root was not
moved: its frame is the twin rig's contract root point, checked by LIMB-ROOT-TWIN (crown edges on the retainer);
not re-measured here (next steps).

## 3. Weak point
- `FEStressView.setColourMode("weak")` (PX2V `setFeColourMode`, More > "FE scale", URL `?fescale=weak`).
- Colour = the part's governing converged u at this sample / the part's highest over the whole shown cycle (every
  sample, the field and scale the view picks there; not-converged spots are not in `governing_peak`, and their mask
  stays). Computed once per payload from the payload and the scale samples already sent; a uniform per part (mode 1
  `uFeScale`, modes 2 / 3 `uFeInvAllow`): no request, upload or program per frame.
- The limbs' maximum includes their root and tip patches (`LimbRootView.cycleMaxU`), so the limb's red is its real
  weakest spot. A part with no load in the cycle is drawn neutral (its non-FE colour).
- Over-limit dark red is replaced by the top red in this mode (`uFeOver`). Legend and contour: "Weak point: each part's
  stress / its own maximum over this cycle. NOT a margin". The selected part's FE panel: "Weak point: ... maximum
  X MPa (limbs: X % strain), u, margin, at sample N".

Page numbers (p2_sized, Weak point on): 44 parts painted; each part's shown peak is 1.000 at its own maximum sample and
below elsewhere (limb #1: 0.201 at brace, 0.578 mid draw, 0.964 latched; its maximum is the rear stop, u 1.01 on 0.77 %
= 0.778 % strain, margin 0.99, sample 120: the accepted brief cocking peak). Over-limit colour in Weak point #ff0000
(top band), back to #8b0000 in Margin. Legend text contains "NOT a margin".

## 4. Menu: before / after
| Before | After |
|---|---|
| Mesh: Off / On | Mesh: Off / Auto / Black / White (Auto = `data-mesh="on"`, the switch tests and the overlay checkbox use) |
| Mesh edges: Auto / White / Black (remembered) | merged into Mesh (Black / White remembered as before; Auto resets to the theme colour) |
| (none) | FE scale: Margin / Weak point (not remembered; Margin on every load) |
Other rows checked for the same pattern (a switch plus a dependent setting, or two controls for one thing): Theme,
Colour (already one choice of Effort / FE stress / Materials), Fade support artefacts, Smooth band edges, Legend-true
colours, Outlines: each is one independent on/off, none depends on another; left as they are. Nothing reachable before
is lost: mesh on in the theme colour (Auto), white, black, off; the URL `?meshedge=` and `?femesh=` still work;
`PX2V.setFeMesh` / `setFeMeshEdge` unchanged.

## Decisions
1. **Limb colour = nearest solved state scaled by the twin's own clamp strain** (uniform only). Alternatives: a true
   blend of brace and full draw (two states per vertex and a mix: a new shader program against the FE self-check's
   limit of 4, or a per-step texture upload against FIX-PERF2's 0 uploads); re-solving every sample (not available in
   the page). The rule is exact at each solved state; the worst shape error between them is under one colour band.
2. **Key = bending strain at the clamp**, not total (bending + membrane): the twin's scalar is bending only (draw_force
   `strain_pct`), so both sides of the ratio are the same quantity (0.4-0.9 % difference otherwise).
3. **Root, tip and free length show the same solved state**; LIMB-ROOT's rear stop is used beside full draw when it is
   nearer (FE-LIMB has no rear-stop field).
4. **The rear-stop samples get draw_force's over-travel strain** (a scalar only; the drawn limbs stay at full draw there,
   as before). Without it the 15 rear-stop samples had no strain and kept the old picture.
5. **A chosen case or the baked view keeps the old behaviour** (that case at 1.0x), so nothing reachable before is lost.
6. **rear_stop_E40's end force scaled by 40/35 in the new tip loads**, as LIMB-ROOT scaled its moments: the old pair
   (scaled moment, unscaled force) gave a slope check of 1.128 instead of 0.987.
7. **Tip exit-zone extremes over both faces** (with the face named): at the mouth both faces carry both signs; the
   face-only values would understate the drawn field (-0.0072 vs -0.0536 % at full draw) and the pack refused them.
   The keys keep their names (`top_max_pct`, `bot_min_pct`) so the readers and the pinned test read the same thing;
   LIMB-ROOT's face-only values are kept beside them.
8. **Local CalculiX for the six 2D tip decks**: Winder was away (runner `winder_ok: False`); root2d's own local fallback
   (`PX2_ROOT2D_LOCAL=1`), the same deck. The coordinator cleared the 2D solve.
9. **Weak point max = the governing converged u over the shown cycle** (plus the limb's root/tip patches), computed once
   per payload; a part with no load is drawn neutral. Not remembered across visits (Margin always opens).
10. **Mesh row keeps `data-mesh="on"` for Auto** so `test_view_mesh.py` (which clicks it) is untouched.
11. **Numbers instead of screenshots.** The acceptance names screenshots; CLAUDE.md (Gabriel 12-05) says no pictures of
    what he can see in the twin, check with numbers. Every visual claim above is a number read from the page
    (`audit_out/twin_gab5_browser.json`); no screenshot was taken.
12. **New look items** (Gabriel asked by name): the FE scale row and the merged Mesh row. With Margin (default) the
    colours are unchanged except the limbs, which now follow the load (the bug fix asked for).

13. **The limb's brace / latched / shot fields load together** (`fe_stress.js`), and `ensureFieldData` returns the
    load already in flight instead of null. Found in the rework: test_perf failed on a count, not a time ratio:
    `desktop fe_stress: fe_uploads_per_step_vs_off[bufferData] = 0.067 > 0` (2 uploads in 30 steps), intermittent
    (passed on its own at 21:05, failed at 21:12 and in the orchestrator's 20:45 run). Measured in the page
    (`scratch/gab5_bd*.py`): the only FE-only uploads were the limbs' `feU` (4296 B) + `feFlag` (1074 B) of
    `brace_E35`, which now shows mid-cycle. It was fetched lazily on first show, so it could arrive during the measured
    steps and be uploaded there; the harness's preload got `null` for a load already running and did not wait.
    Alternatives: an interleaved per-limb field buffer (larger change); harness change (not allowed). No test or limit
    changed.
14. **The bolt follows the look** (`shot.js` `setLook`, called from `viewer.js` `setLook`): its metal / PLA
    MeshStandard materials in the realistic look, a double-sided Lambert of the same colour in the engineering look,
    like every part (`looks.js`). Cause of test_fe_tex `programs_ok` (5 new programs > 4) after merging main: probe
    `scratch/gab5_prog2.py` hooks `renderer.info.programs` push/splice inside fe_check's own run (`?fecheck=1`, no edit
    to fe_check.js) and logs each compile with its phase and owning meshes. The fifth program was
    `physical, no env map, flags 133122 (fog + double-sided + opaque)`, owned only by `bolt_tang_end` and
    `bolt_fletch`: the bolt's realistic materials drawn under the engineering look (no environment there). The bolt is
    hidden at the check's first sample and shows after the FE-off sample sweep, so it is first drawn in engineering in
    section 2. Before TWIN-STRINGS the plain realistic cord material (also MeshStandard, double-sided, opaque) was
    still on the cords during section 1's engineering render, compiled that same key and hid the bolt's need;
    TWIN-STRINGS restyles the cords to Lambert at once on a look change, so the key became the bolt's alone. After the
    fix the probe counts 4 (2 x `physical FE_MODE 1`, 2 x `lambert FE_MODE 1`), no bolt program. Nothing was removed
    from the realistic look.
    **Visual change (engineering look only): the bolt is drawn with a Lambert material instead of its metal / PLA
    MeshStandard materials.** Its colour is darkened (x0.77 linear, `BOLT_ENG_SHADE` in shot.js) so the mean drawn
    colour matches the old one. Page measurement (`scratch/gab5_bolt.py`, sample 166 "stow", same camera, mean
    over the bolt's pixels): engineering old RGB 108.9 / 87.7 / 77.2 (41 722 px), new 108.6 / 90.1 / 79.7
    (44 492 px; the double-sided Lambert also draws a few faces the single-sided shaft material culled). Realistic
    look unchanged: the same MeshStandard material objects as before (colours 9aa0a8 / c8642a, sides as built), mean
    174.1 / 153.5 / 141.9. Pictures, same camera and sample: `TWIN-GAB5/bolt_eng_old.png` (what main draws: the
    realistic materials put back under the engineering look) and `TWIN-GAB5/bolt_eng_new.png` (this branch).
    Alternatives: single-sided bolt end and fletch (the bolt sim's meshes are drawn as is, winding not checked); compile
    the program before the count (forbidden by the coordinator); edit the check (not allowed).

15. **test_perf failure of 12-13 01:20: no code change kept; the cause is a load race outside this task's code.**
    The orchestrator keeps only the last 1500 characters, so the failing number is lost. It fell after the desktop
    checks passed (desktop asserts before the phone page loads), so it was a phone_375 gate or the harness's count.
    Runs this session (same code as 803b0dea unless said): 01:24 error before measuring ("p2_sized did not warm", server
    warm-up on the loaded PC); 01:36 **passed** (desktop fe_stress draw calls 517, limit 517, the 4 limb-patch meshes
    over the other playback scenarios' 513; fe_on_vs_off 1.0009, limit 1.15; scen_d_vs_c 0.94, limit 1.3; FE programs
    4, limit 4; phone fe_stress upload delta 0, calls 513); 02:16 after the revert **passed** (exit 0; desktop
    fe_stress calls 517, FE programs 4, fe_on_vs_off 1.0256, scen_d_vs_c 1.0081, upload deltas 0; phone calls 513,
    upload delta 0).
    Tried and reverted (commit ff6fbe97, reverted after): a limb with brace / latched / shot fields stays "loading"
    until all three are in (aimed at a late field uploading mid-cycle). It failed 3 of 3 runs on
    **max_fe_shader_programs = 5 > 4**. Program probe (`scratch/perf_prog.py`, hooks `renderer.info.programs` on
    the `?perfcheck=1` page, no edit to the harness): before the change 4 new programs after FE on (realistic and
    engineering, FE_MODE 1 smooth + flat); with it a fifth, **realistic FE_MODE 3 (GPU-MOVE moving field)**. The
    moving lines (10.6 MB lite) attach in the background after the baked field (`_movingRec`, not awaited by
    `ensureFieldData` nor by the harness's preload). The longer wait let them arrive before the count. So on any run
    where they land before the count, the twin's own mode-3 program is counted; on a slow or loaded PC that is a
    race. It is in GPU-MOVE's loading, not in this task's limb code, so it is left as an idea (no limit, test or harness
    changed; the harness's count and "compile before the count" are not mine to change).

16. **Merge failure of 12-13 04:09 (test_effort_selftest_at_390): the rear-stop limb strain gets its own scalar,
    `limb_strain_overtravel_pct`.** Section 1 had put draw_force's over-travel strain into `limb_strain_pct` on the 15
    rear-stop samples (112-126), which main leaves empty (the "outside draw_force range" gap). `limb_strain_pct` is also
    the effort row's load: the limbs' effort peak moved to sample 120 (rear stop, 0.7714 %, the cycle maximum), and the
    effort self-test checks its "latch" pick (the limbs' peak sample) against the raw payload, while the page there
    shows TWIN-UI2's held values for the other parts: 10 of 15 legend parts differed at i 120 (`parts_shown` 5). Fix: the
    over-travel strain is written as `limb_strain_overtravel_pct`; `limb_load.js` reads `limb_strain_pct` and falls back
    to it. The FE limb colours ramp to the rear stop as in section 1 (same numbers in its table); the effort rows, their
    peaks and the HUD's limb strain are main's again on those samples (held). Alternatives: change the self-test's pick
    (not allowed); drop the rear-stop strain (loses the acceptance's rear-stop row). After: the test passed (13 min).
    Second failure, test_limb_root_twin_browser: at p2_pick's first launch sample (216) the limb strain was nearer
    LIMB-ROOT's rear-stop key (0.7748 %) than full draw's (0.7458 %), so the root and tip showed `rear_stop` while the
    case map (LIMB-ROOT-TWIN's contract) says `full`. The launch starts from full draw, not from the stop, so that pick
    was wrong physically too. Rule now: the rear-stop state replaces full draw only on the rear-stop samples (the sample
    carries the over-travel strain, `atRearStop` in limb_load.js); everywhere else the case map's state, scaled. Section
    1's table is unchanged (sample 120 is a rear-stop sample: rear_stop x 0.9957; 144 and 225 were already `full`).
    Alternative: nearest of the two keys everywhere (the old rule: breaks the case-map contract in the launch).

## Tests
- `python -m pytest tests/test_line_endings.py px2_twin/web/3d/test_limb_load.py px2_twin/web/3d/test_limb_root_twin.py -k "not browser"`: 10 passed.
- `python -m pytest px2_twin/web/3d/test_fe_tex.py` (after section 2): 17 passed, browser self-test included (FE programs and the sample-step gate).
- `python -m pytest px2_twin/web/3d/test_perf.py`: 5 passed (FE draw budget and the 0-upload gate included; one earlier run errored on "p2_pick did not warm", a server warm-up timeout while local CalculiX ran).
- Page check `scratch/gab5_browser.py` (one server, one browser, closed): numbers above, `audit_out/twin_gab5_browser.json`.

- Rework (12-12 evening): test_perf alone at 21:05: 5 passed; at 21:12: failed on the count above (bufferData 0.067).
  After the fix and merging main (TWIN-STRINGS, 3f9672ec), 22:39-23:21 with FE-1212's solve running:
  `python -m pytest tests/test_line_endings.py px2_twin/web/3d/test_perf.py px2_twin/web/3d/test_fe_tex.py px2_twin/web/3d/test_limb_load.py`:
  test_perf passed (all 5); **test_fe_tex browser self-test failed**: new_fe_programs 5 > 4, baked_peak_vertex index 3789
  (not a limb), dmesh legacy flat shading, gpu3 defaults_off. The same test passed on this branch before the merge
  (17 passed) and is red on main by itself (coordinator, 22:52): it comes from main (the merge brought only TWIN-STRINGS'
  animate.js into the twin), not from this task. No test or limit changed.

- **test_fe_tex red after merging main: fixed** (Decision 14, commit 3222778a). The extra program was the bolt's
  realistic material drawn under the engineering look; the twin's per-limb overlays and the cord shader were not
  involved. After the fix (12-13, merge suite running on the PC):
  `python -m pytest px2_twin/web/3d/test_fe_tex.py -v`: **17 passed** (1041 s, browser self-test included);
  `python -m pytest tests/test_line_endings.py px2_twin/web/3d/test_perf.py`: **9 passed** (448 s), run after the last
  code change (the bolt colour; a colour is a uniform and does not change a program key). An earlier combined run hit
  this session's own 25 min command timeout (no failure before the cut) and is not counted.

- Rework 12-13 (decision 15): `python -m pytest px2_twin/web/3d/test_perf.py tests/test_line_endings.py -q -s` on the
  final code (= 803b0dea's twin code) at 02:16: exit 0. test_fe_tex not re-run: the twin code is byte-identical to
  803b0dea, where it passed 17.

- Rework 12-13 04:09 merge failure (decision 16), main merged (243e03bb), each run once, one at a time:
  `python -m pytest px2_twin/web/3d/test_twin11.py::test_effort_selftest_at_390`: failed before the fix (i 120,
  parts_shown 5), **passed** after 44e9c0ce and again on 37eb1812. `python -m pytest px2_twin/web/3d/test_limb_root_twin.py`: failed on
  44e9c0ce (sample 216, rear_stop vs full), **passed** on 37eb1812 (state = case map on all 4 limbs at 0 / 206 / 216,
  drawn peaks = tables, distance p50 0.019-0.027, p95 0.147, max 0.147 mm; `audit_out/limb_root_twin_browser.json`).
  On 37eb1812: `tests/test_line_endings.py px2_twin/web/3d/test_perf.py` **passed**; `px2_twin/web/3d/test_fe_tex.py`
  **passed** (22 min); `tests/test_cycle_contract.py px2_twin/web/3d/test_limb_load.py -m "not slow"` 37 passed, 1 skipped.
  (pyproject's `-q` plus `-q` prints no count line; pass = exit with no FAILED / E line.)

## Next steps (not done here)
- Root: re-measure the crown edges against the retainer in the page as the spec's section 2 asks (the root frame was not
  moved; LIMB-ROOT-TWIN placed it).
- The tip's mu / material / mesh sensitivity rows at the new exit (`tip2d.solve_tip(state, loads=..., mu=..)`, decks cached
  by hash under scratch/limb_root).

## Ideas (not done)
- GPU-MOVE: count or load the moving lines before a moving part first shows (or show mode 3 only once they are
  in at warm-up), so test_perf's FE-program count does not depend on download speed (decision 15, probe
  `scratch/perf_prog.py`).
- Re-solve FE-LIMB's and LIMB-ROOT's brace on today's p2_sized (0.1555 % at the clamp, not 0.196 %), so the brace
  colour needs no scaling.
- A true blend between brace and full draw (two states per vertex and a mix uniform) would remove the up-to-one-band
  root-crown error at mid draw; it needs a shader change (a new FE program, gated by the FE self-check's limit of 4).
