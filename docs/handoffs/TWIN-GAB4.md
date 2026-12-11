# TWIN-GAB4: Gabriel's twin requests of 12-10 and 12-11

Branch `run2/TWIN-GAB4`. Spec: `run2/specs/TWIN-GAB4.md`. Items 2 to 5 are done. Item 1 (strings drawn round the cams
and knobs) is not started; see `## Next steps`.

## Plain summary
- **Sear stress after the shot (item 4), found and fixed.** The twin colours a latch part from its FE field, which was
  solved at 600 N latched, scaled by the live latch force. After the release the latch force is not in the twin's
  answer at all, and the old fallback then showed the field **at its full 600 N reference**. So the sear went from its
  real latched u 0.35 to u 0.70 at the release frame and stayed there for the whole shot and after it (and also at
  rest before cocking). It now shows zero load (the rest colour) wherever the latch is not loaded. The trigger halves,
  the release block and the nut had the same fault and are fixed the same way.
- **FE mesh (item 3).** It turns on when you enter FE stress and off when you leave it. You can still switch it inside
  a mode. A new "Mesh edges" row (Auto / White / Black) sits under the Mesh row.
- **Limb colours at 0.78 % (item 2).** These are display only. The limbs' colour is now strain / 0.78 %. Every check
  still judges 0.77 %. At the latched peak this changes the limb's u from 0.966 to 0.954, which is still the top (red)
  band of the 12-band scale. Strain / 0.78 % cannot take the limbs out of red: that would need u under 0.917.
- **Release block (item 5).** The `docs/fe/trig/loads.py` allowables are now 7075-T6: 503 MPa static and 303.4 MPa
  fatigue. FE-TRIG's 172.6 MPa uses 34 % and 57 % of them.

## Before / after tables

### Item 4: the latch parts through the shot (p2_sized, 250 gr, twin answer n 241 with ring-down, `simulated` loads)
The load and peak come from the twin's own channels (`sample_loads` of each sample). They are run through
`compute_fe_scales` before and after the fix (scratch script `scratch/sear_table.py`, output
`scratch/sear_table_p2_sized.json`, not committed). The peak is u = the field's governing twin peak × the live scale.
Sear allowable 655 MPa (4140 Q&T `assumed`), so MPa = u × 655.

| When | Sample | Phase / t | String on | N_ns (N) | N_st (N) | Sear u before → after | Sear peak MPa before → after |
|---|---|---|---|---|---|---|---|
| Latched (last trigger-pull sample) | 206 | trigger_pull | nut | 503.4 | 174.0 | 0.347 → 0.347 (scaled 0.497×) | 227 → 227 |
| Release frame (first) | 207 | release | nut | — | — | **0.698 → 0** | **457 → 0** |
| Launch t = 0 (string leaves the nut) | 216 | launch 0.0 ms | free | — | — | 0.698 → 0 | 457 → 0 |
| +1 ms | 218 | launch 1.2 ms | free | — | — | 0.698 → 0 | 457 → 0 |
| +5 ms | 226 | launch 4.75 ms | free | — | — | 0.698 → 0 | 457 → 0 |
| +20 ms | 254 | after_shot 20.7 ms | free | — | — | 0.698 → 0 | 457 → 0 |
| Rest, end of the after-shot | 325 | after_shot 93.7 ms | free | — | — | 0.698 → 0 | 457 → 0 |
| Rest, brace (start of the cycle) | 0 | return | brace | — | — | 0.698 → 0 | 457 → 0 |

Before the fix, 0.698 was the field's baked peak at its 1012.4 N reference (`no_load`: "no live N_ns_N in this phase,
showing baked reference"). That is 2.0× the latched value, held from the release frame to the end of the cycle.

Other latch parts at the same samples (u before → after):

| Part (field) | Channel | Latched (206) | Release frame (207) | t = 0 to rest (216 to 325) and brace (0) |
|---|---|---|---|---|
| TriggerLeft / TriggerRight (`L2_latched_600N_mu030_7075`, 503 MPa) | N_st_N | 0.182 → 0.182 | 0.398 → 0 | 0.398 → 0 |
| TriggerReleaseBlock (`..._O1_D2`, 1000 MPa) | N_st_N | 0.074 → 0.074 | 0.161 → 0 | 0.161 → 0 |
| NutV2 (`L2_latched_600N_mu030_D2`, not scalable) | nut_string_N | 0.459 → 0.459 | 0.459 → 0.459 (the nut still holds 313.5 N) | **0.459 → 0** |

No sample in return, catch, draw, launch or after_shot keeps a non-zero latch u after the fix (checked over all 326
samples).

**Why.** `px2_twin/twin/fe_fields.py evaluate_field_scale` gave a linear field whose channel is absent from a
sample's loads the status `no_load`, with scale 1.0 and therefore the baked reference. latch_contact exports N_ns_N
and N_st_N only while the sear holds the nut (latch pull-away, stow, trigger pull). From the release frame on (and
before the latch closes) the channel is absent, so the sear was painted at its 600 N latched field. Of the spec's four
candidates, this is "the field held at its … reference value", made worse by the reference being 600 N rather than the
live 503 N. The load was keyed to the right phase, there is no release interpolation (the release frames are separate
samples), and no real load stays behind.

**Is any of it real (springs)?** No. The twin carries no sear or trigger spring channel. The only other load in the
trigger-pull frames is the finger force (`trigger_finger` 2.98 N, `simulated`), and it is gone after the release. A
sear return spring of a few newtons against the 1012 N reference gives u under 0.003, the bottom (rest) band. So
"unloaded" is shown as zero, which is the rest colour (blue #0000FF, band 0).

**Fix.** `LATCH_CHANNELS = (N_ns_N, N_st_N, nut_string_N)` in `fe_fields.py`. A latch-chain field whose channel is
absent, or the nut while the sample's `string_holder` is not the nut, gets the new status `unloaded`: scale 0, u 0, and
the reason "latch unloaded … rest colour". Fields on every other channel keep `no_load` exactly as before (tests
`test_fe_live`, `test_fe_move` and `test_fe_tex` still see their `no_load` rows). The nut's field is not scalable. It
still shows its baked 600 N value wherever the nut holds the string (latch to the release frames 207 to 211), as
before and labelled "not scalable".

### Item 2: limb colour (p2_sized, `simulated` strain; 0.78 `measured` first damage, display only)
| | Strain | Before: u = strain / 0.77 | After: colour u = strain / 0.78 | Colour, banded (12 bands) |
|---|---|---|---|---|
| Effort colour, latched (sample 206) | 0.7440 % | 0.966 | 0.954 | top band red #FF0000 → the same |
| Effort colour, peak over the answer (sample 127, pull-away) | 0.7488 % | 0.972 | 0.960 | red → red |
| FE colour, `latched_E35` limb field peak | (0.992 × 0.77 = 0.764 %) | 0.992 | 0.979 | red → red |
| Rear-stop reading on older builds (STR-08 0.7834 %) | 0.7834 % | 1.017 (over, dark red #8B0000) | 1.004 (still over) | dark red → dark red |

- **Checks still judge 0.77 %.** `rows.json limb_strain` keeps `allowable` 0.77. `row_value` keeps `u` and `margin` on
  0.77 (`test_effort.py::test_str08_crown_and_limb`: u 1.00 at 0.770 %, passing). The draw_force and carriage_statics
  check rows (`draw_strain`, `limb_strain_target`, `draw_strain_rear_stop`) read `limits.limb_strain_*` and were not
  touched. The FE limb fields keep `allowable_MPa` = 0.77 % × E (269.5 / 308.0 MPa; `tests/test_fe_limb.py`
  passing).
- **Labels.**
  - The effort part list adds "· colour on 0.78 % (display only; check u 0.97)".
  - The effort row block adds "· colour 0.95 (/ 0.780 %, display only)", with the basis in its tooltip.
  - The FE panel's allowable line adds "· colour: display only, strain / 0.78 %", with the basis in its tooltip.
- **Where.** The server owns the number (`rows.json` `display_allowable` 0.78 + `display_basis`). `model.row_value`
  adds `u_display`. `effort_timeline._entry` keeps `u` as the judged value (so peaks, governing and
  `test_twin_consistency::test_d_no_effort_without_a_row` still see `row_value` u) and adds `u_display`,
  `display_allowable` and `display_basis` (effort block version 1.2.0). `effort.js nodeState` and the legend list
  colour on `u_display` when it is there. The tag, "over the allowable" and the sort order stay on the judged u. The
  viewer's own self-test (`viewer.js expColour`) now expects the same colour: the governing part by judged u,
  coloured on its display u. Acceptance line 2 authorises that change to the expected colour, and nothing else in the
  self-test changed. `fe_fields.py` sends `u_display_factor` 0.987179 = 0.77 / 0.78 and `display_allowable_pct`. These
  go to the FE fields whose `allowable_name` cites `rows.json limb_strain`, which is the 25 mm limb fields only.
  `fe_stress.js` multiplies the shown u by that factor. The MPa shown stays the load-scaled stress (`state.scale` is
  the load scale; `displayFactor` is kept beside it).

### Item 3: FE mesh default
| | Before (VIEW-MESH) | After |
|---|---|---|
| Entering FE stress (Colour row, Inspect checkbox, `?fe=1`, `?colour=fe`, remembered colour "fe") | mesh stays as it was (off) | **mesh on** |
| Leaving FE stress (Effort or Materials) | mesh stays on if it was on | **mesh off** |
| Mesh toggled by hand inside a mode | kept | kept until the next mode change |
| Edge colour | by theme: #cfd6de at 0.55 on Dark/Black, #1b2129 at 0.5 on Light | new "Mesh edges" row: **Auto** (default, the same theme rule), White #ffffff 0.6, Black #000000 0.55 (remembered, `?meshedge=`) |
| `?femesh=0` | — | FE view without its mesh |
| Lazy loading | nothing fetched until on | the same; the fetches start when FE stress is entered |

- **How.** An overlay definition may now carry `followsMode: "<key>"` (`overlays.js`). `fe_mesh` follows `fe_stress`:
  when `fe_stress` changes state, `fe_mesh` is set to the same state. The Inspect checkboxes are re-synced after each
  change (`viewer.js`), and the More panel's Mesh row follows (`va_look.js setColour`).
- **Default edge choice: Auto.** Light edges on Dark and Black, dark edges on Light. On the rainbow, the mesh lines
  must also read where the part's own colour is near the background's. The theme rule keeps the edge colour opposite
  to the background, so silhouettes and the dark blue / red bands read in both. White and Black are there for anyone
  who wants one colour everywhere.
- **Open-time cost** (only when the twin opens in FE stress, i.e. `?fe=1` or a remembered "FE stress" colour; the
  default page opens on Effort and fetches nothing): see the test numbers under `## Tests` (`load_ms`, `bytes_fetched`
  and frame time with the mesh on, from `audit_out/view_mesh_browser.json`).

### Item 5: release block allowables (`docs/fe/trig/loads.py`, all `assumed`)
| Allowable | Before (O1/D2 58-62 HRC) | After (7075-T6) | Source |
|---|---|---|---|
| `block_static` | 1000.0 MPa | **503.0 MPa** | 7075-T6 Sy, handbook (ASM / MatWeb typical; the same value as `al_Sy` and DESIGN_LOCK 3) |
| `block_fatigue` | 763.5 MPa | **303.4 MPa** | largest max stress at 1e5 cycles, R = 0, machined: Basquin σf' 1466 MPa, b −0.143 (Dowling Table 9.1) → σar 255.9; Marin ka 0.838 (Shigley, machined, Su 572) → 214.6; SWT σmax = √2 × 214.6. Goodman gives 312.1, so SWT is the lower. The same model as `plate_notch_fe.fatigue_7075`. |

FE-TRIG release block, converged at ≥ 0.6 mm from its bonded seat (`simulated`, steel block; FE-TRIG notes a 7075
block is no stiffer):

| Case | Stress | Limit | Use | Margin (limit / stress) |
|---|---|---|---|---|
| 600 N static | 172.6 MPa | 503 | 34 % | 2.91 |
| 517 N fatigue (linear 172.6 × 517 / 600 = 148.7 MPa, von Mises used for the max stress) | 148.7 MPa | 303.4 | 49 % | 2.04 |
| 600 N against the fatigue limit (bound) | 172.6 MPa | 303.4 | 57 % | 1.76 |

- **What changes in the twin.** Nothing. No twin check reads `ALLOWABLES["block_*"]` (no consumer in the repository).
- **What does not change.** The twin's block field `TriggerReleaseBlock#1 / L2_latched_600N_mu030_O1_D2` keeps
  `allowable_MPa` 1000. `tests/test_fe_trig.py` pins that value (FIELDS line 21) and the meta must match the
  manifest. Changing it needs a re-export and an authorised test edit (see Decisions). Against 503 MPa its colour
  would read u 0.146 at the latched 503 N instead of 0.074 (latched 0.0736 × 1000 / 503). It stays in the lower bands.
- The 906 MPa roller-contact pressure against the 1162 MPa shakedown limit is TRIG-NOBLOCK's and is unchanged.

## Default-view changes (DESIGN_LOCK 1)
- With the page opened as before (Effort, Light, no URL flags), the picture is unchanged except for one thing: the
  limbs' effort colour is computed on 0.78 % (u 0.966 → 0.954 latched). It stays the same red band.
- Asked for by name:
  - FE stress now opens with the mesh on.
  - The More panel has one new row, "Mesh edges" (Auto by default, which is the old look).
- A correction: the latch parts (sear, trigger halves, release block, nut) show the rest colour in FE stress wherever
  the latch is unloaded. Before, they showed their 600 N field there.
- Options added: Mesh edges White / Black (`?meshedge=white|black`, remembered); `?femesh=0`.

## Decisions
- **D1. Mesh "mode" = the Colour mode FE stress.** The twin's "viewing modes" are the Colour row (Effort / FE stress /
  Materials), the same switch as the Inspect drawer's "FE stress" overlay. The look (realistic / engineering) and the
  theme are not modes here, and changing them leaves the mesh alone. Alternative: also follow the look. That was
  rejected, because Gabriel tied the mesh to "viewing FE stress".
- **D2. Following is done in the overlay registry (`followsMode`), not in one UI.** Both pages (`index.html` Inspect
  checkboxes and the ws_v More panel) then get the rule. The alternative, in `va_look.js` only, would miss the drawer
  and `?fe=1`.
- **D3. Edge default Auto (by theme), with White and Black as choices.** Auto is VIEW-MESH's tested pick
  (`test_view_mesh` asserts it per theme). Forcing one colour by default would change that look and needs that test
  edited, which is not authorised.
- **D4. Display allowable on the server, not on the page.** The page computes no allowable (fe_stress.js rule). The
  0.78 lives in `rows.json` beside 0.77. The FE side derives its factor from the same row, so the two colour paths
  cannot drift apart. The alternatives were changing `allowable` to 0.78 or re-exporting the limb fields on 0.78 %.
  Both would move what the checks and tests judge (`test_effort`, `test_fe_limb` pin 0.77), so they were rejected.
- **D5. Unloaded latch = scale 0 by channel, not a new manifest key.** The fix keys on the latch-chain channel names
  (plus the nut's string holder) in `fe_fields.py`. The alternative, an `absent_means_unloaded` flag in each manifest
  entry, means re-exporting five field metas, and `tools/fe` checks the metas against the manifest. That is more
  churn for the same result. Fields on any other channel are untouched.
- **D6. The twin's block field allowable stays 1000 (item 5).** The spec asks only for `loads.py`. Moving the field's
  `allowable_MPa` to 503 needs a re-export and an edit of `tests/test_fe_trig.py`'s pinned 1000, which the acceptance
  does not authorise. Its colour would go from u 0.074 to 0.146 at the latched load (lower bands either way). Listed
  in ideas.
- **D7. Item 1 handed over, not shrunk.** Items 2 to 5 were finished and tested first, because they were small and
  fully specified. Item 1 is the largest: wrap polylines on both cams and both knobs, posed per frame, a length check
  ≤ 0.5 mm and frame-time numbers. It continues in a new session from the notes below.

## Tests
- `tests/test_line_endings.py tests/test_fe_trig.py tests/test_fe_limb.py px2_twin/effort`: **367 passed** (after
  items 2-5).
- Background run `tests/test_twin_ui.py tests/test_twin_consistency.py px2_twin/web/3d/test_view_mesh.py
  px2_twin/web/3d/test_twin_ui2.py px2_twin/web/3d/test_fe_tex.py`, first pass:
  - test_twin_ui 5/5 passed.
  - test_twin_consistency 13/17: the 4 parametrizations of `test_d_no_effort_without_a_row` failed. The effort entry's
    `u` was then the display u, and the test requires `row_value` u. Fixed afterwards by keeping `u` judged and adding
    `u_display` (above). A rerun (`-k "test_d_no_effort or opt_in"`) did not finish in 590 s, because every edit under
    `px2_twin/twin` changes the build cache fingerprint and the builds rebuild cold on a loaded PC. **It must be rerun.**
  - test_view_mesh 5/5 passed. The browser numbers are below.
  - test_twin_ui2 all passed.
  - test_fe_tex: the non-browser tests passed. **`test_fe_tex_browser_selftest` FAILED with a timeout.** `#va-fe-check`
    was still empty after the harness's 600 s wait. The run total was 5 failed, 44 passed in 2953 s, on a PC also
    running a merge suite and other agents. The cause is not known yet. Candidates:
    (a) the fe check now enters FE stress with the mesh on, adding 8.2 MB of fetches and slower frames (×1.39 in
    SwiftShader), on top of a check FE-COCK measured at 303-321 s under load;
    (b) the load on the PC alone;
    (c) `effort.js` / `viewer.js` were edited (the u_display rework, commit f7521e58) while this test was loading its
    page.
    Next session: rerun it alone. If (a) holds, the spec's rule applies: hand in `needs_human` with the numbers, and do
    not edit the 600 s wait. The alternative would be to keep the mesh off on the check page only, which is a choice
    for Gabriel.
- **Mesh numbers** (`audit_out/view_mesh_browser.json`, headless SwiftShader software rendering on a PC shared with a
  merge suite, so only the ratio means anything):
  - Turning the mesh on fetches 82 requests and 8.24 MB, and all 40 FE parts draw in 8.7 s.
  - Frame median: 2830 ms off, 3939 ms on (×1.39 in software rendering; VIEW-MESH measured ×1.092 on the GPU).
  - **Open-time cost in FE stress = those fetches (8.2 MB, 82 requests) once.** It is paid only when the twin opens
    in FE stress (`?fe=1` or a remembered FE colour). The default page (Effort) fetches nothing (`requests_off` 0).
  - No budget was edited. The perf budgets (`test_perf.py`, not targeted) were not run here. `perf_check.js` switches
    to FE stress, which now also loads the mesh: check `fe_on_vs_off` there at merge.

## Next steps
**First, rerun the targeted tests** on this branch (the build caches rebuild cold after the `px2_twin/twin` edits):
`C:/Users/gabri/.venvs/px2-twin/Scripts/python.exe -m pytest tests/test_line_endings.py tests/test_twin_ui.py
tests/test_twin_consistency.py tests/test_fe_limb.py tests/test_fe_trig.py px2_twin/web/3d/test_view_mesh.py
px2_twin/web/3d/test_fe_tex.py px2_twin/web/3d/test_twin_ui2.py px2_twin/effort px2_twin/twin/test_effort_timeline.py`.
`test_d_no_effort_without_a_row` should pass now that the effort `u` is the judged one. `test_fe_tex_browser_selftest`
timed out in this session: diagnose it as described under `## Tests` before item 1.

### Item 1: strings round the cams and knobs
Nothing is written yet. What the next session needs:
- **Cam tracks in the cam frame are already served.** `GET /api/twin/mechanism_geometry` → `cam.primary` and
  `cam.cable` are point lists in the cam frame, with point_B = axle_B + R(cam_phi) p. The left cam is served and the
  right cam is its y-mirror. The polylines come from `px2_twin/twin/build.py cam_polylines` (STR-MODEL sized-cord
  centrelines, `core/string_model.cam_d_polylines`).
- **The drawn string ends today at the cam tangent point.** That is the last point of `string_primary_<side>`, and of
  `cable_secondary_<side>` from `secondary_post_B` (`core/cycle_adapters.py` ~1310-1361; the notes say "cam wrap not
  drawn").
- **The model's wrapped length** is `s_wrap` in `sims/draw_force/sim.py _primary_wrap / _secondary_wrap`. It is the
  cumulative arc length `s_cum` at the tangent station (`_tangent_from_point_cam`). So the wrapped part is the track
  from its first point (index 0, the anchor) to the tangent point, in the cam frame. The cam pose that moves the cam
  mesh is `cam_left` = RigidPose(origin axle_xy, angle cam_phi_deg) (`core/cycle_adapters.py` ~1281 and ~1723); the
  right cam is the mirror (angle −phi). The ≤ 0.5 mm check is drawn wrap
  polyline length vs `s_wrap` (or vs `string_model` lengths `p_brace/p_load/s_brace/s_load`,
  `core/string_model.py` ~163-186).
- **Plan:**
  1. In `animate.js`, after `drawTube` gets its points, append the track points from the tangent station to the
     anchor end. Transform them with the cam part's posed matrix: `S.anim.rigid` cam entry `M` composed with the cam's
     CAD pose, which keeps "pose from the twin's own posed geometry" so a CAD-GAB3 export needs no code change. Use the
     primary track z for the string and the secondary z for the cable. Do not append the wrap to the contract
     shape `string_primary_<side>` on the server: `_tension_forces` takes the leg direction from `lp[-2]`, and the
     tests count the shape's points. Draw it as a separate polyline per tube on the page instead.
  2. Knob: the cable's fixed end is a point post in draw_force. Its wrap round the CableKnob groove comes from
     `docs/cad/CAD-STR/string_geometry.json`, posed with the knob part's matrix.
  3. Numbers: wrap angle (track tangent turn between the tangent station and the anchor) at brace, full draw and rear
     stop; drawn vs model length; frame time before and after (`V.frameTime(20, true)` as in `test_view_mesh`).
- **Preliminary numbers** (`scratch/wrap_probe.py`, not committed; p2_sized, left cam). The method: the tangent point
  of each shape is taken into the cam frame with the `cam_left` pose, then located on the served track. The wrap
  length is the arc from the track's first point to there, and the angle is the turn of the track's direction over
  that arc. Unchecked: verify the anchor end and the angle method against `_primary_wrap` before quoting them.

  | State (sample) | String wrap | Cable wrap | Tangent point off the served track |
  |---|---|---|---|
  | brace (0) | 95.03 mm, 199.8° | 17.62 mm, 94.7° | 0.77 / 0.69 mm |
  | latch close (92) | 92.24 mm, 179.8° | 27.41 mm, 147.6° | 0.000 |
  | full draw latched (206) | 88.38 mm, 151.4° | 34.21 mm, 183.6° | 0.000 |

  The brace tangent sits 0.7-0.8 mm off the served (decimated, ≤ 360 points) track while the drawn states sit on it.
  Find out why first (decimation, or the brace shape built from another cam phi), because it is above the 0.5 mm
  length tolerance.
- Tests to add: a browser check in the style of `test_view_mesh.py` that reads the tube vertices (numbers, no
  screenshots).
