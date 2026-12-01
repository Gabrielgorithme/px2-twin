# STR-12 Carriage statics to the rear stop: hand force and carriage loads over the last 2.7 mm
Branch `task/STR-12`, 4 commits on 815393d (plus this report), 2026-12-01, WINDER.

All values are `simulated` unless labelled. E `assumed` 30–40 GPa. μ `assumed`. Grip radius `assumed`: a point on the ArmSpacer, Gabriel 2026-12-01. Hook kink y 10.0 is CAD-11's read (`assumed` until CAD-11 merges); 8.1, the inner face, is the lower bound. Full write-up: `docs/strings/baseline.md` section 10.

## Result

`carriage_statics` (1.1.0) now runs to the rear stop. A new list, `overtravel_points`, runs from the full-draw rear pin −180.843 to the rear stop −183.520, on draw_force's `overtravel_points` (string on the hook plates). Five rear-stop check rows sit beside the old ones with the same limits and rules. Everything over the old range is bit-identical on the six presets. The one exception is the display of `lever_full_draw_angle`, which the task asked for.

Hand force at the grip, hook-held curve over the whole draw, worse face 10.0 (inner face 8.1 in brackets), handoff seat:

| Lever, grip | E 30 μ 0.1 / 0.2 / 0.3 | E 35 μ 0.1 / 0.2 / 0.3 | E 40 μ 0.1 / 0.2 / 0.3 | Hand at the rear stop, μ 0.2, E 30 / 35 / 40 |
|---|---|---|---|---|
| as-built 86.4 / 125.4, ArmSpacer 216.77 | 99.2 / 108.9 / 122.1 | 115.7 / **127.1** (121.5) / 142.4 | 132.2 / 145.2 / **162.8** (155.6) | 72.7 / 84.8 / 96.9 |
| frozen 85 / 126.75, 228.96 | 87.4 / 96.4 / 105.6 | 101.9 / 112.4 / 123.3 | 116.5 / 128.5 / 140.9 | 53.6 / 62.6 / 71.5 |
| frozen, at 216.77 | 92.3 / 101.8 / 111.6 | 107.7 / 118.7 / 130.2 | 123.0 / 135.7 / 148.8 | |

1. **The hand-force peak is mid-draw, not at the rear stop.** It sits at rear pin −158 to −162 (string draw about 123 to 127 mm of 145.6) on a flat top: within 1 % of the peak from −166.2 to −155.0. Over the last 2.677 mm the string force rises 579 → 611 N (E 35, hooks), but the crank nears toggle (as-built 133.7° → 139.7°, frozen 140.5° → 148.1°), so the hand force falls: 96.6 → 84.8 N as-built.
2. **Against Gabriel's 120 N, the as-built lever is over at the nominal case**: 127.1 N at E 35, μ 0.2 (121.5 N on the inner face). Against the North Star's 100 N: over at every E for μ ≥ 0.2. **Against the 150 N fail limit: over at E 40, μ 0.3 (162.8 N)**, and nowhere else.
3. **The hook-held curve raises the hand-force peak by 11.5 %** against the engine's `points` curve (127.1 against 114.0 N, as-built, E 35, μ 0.2). The scorecard row `carriage_hand_force` (100.9 frozen / 114.0 as-built) still reads `points`, which must stay bit-identical. It is low by that much. See "For the next lane".
4. Carriage loads at the rear stop (hook-held, outer face, E 30 / 35 / 40, μ 0.2):
   - frozen lever: F 523.9 / 611.3 / 698.6 N; midarm C 746.6 / 871.0 / 995.5 N; slot N1 567.7 / 662.4 / 757.0 and N2 −303.0 / −353.4 / −403.9 N; flank 17.3 / 20.2 / 23.1 MPa; pin bending 96.4 / 112.4 / 128.5 MPa.
   - worst case (as-built, E 40, μ 0.3): flank 24.3 MPa against the 30 target / 60 limit; pin bending 135.2 MPa against 500.
   - flank and pin bending peak at the rear stop in every case.
   - no jam in any case.
5. **No check passes at full draw and fails at the rear stop**, on any preset or study case. The only status change is `cad_baseline`'s strain: PASS 1.190 % → WARN 1.258 % (`draw_strain_rear_stop`). Frozen: 1.000 → 1.060 % bending (1.071 % with membrane), PASS.
6. **Hook plate side load** (Tp (1 − |u_y|), outer face): 250.9 N per plate at full draw and 271.0 N at the rear stop, E 35; 286.7 / 309.7 N at E 40.
   - Plate bending, `assumed` bracket: 225–450 MPa at E 35 and 257–515 MPa at E 40, against 276 MPa for the 6061-T6 the CAD assigns. **The notch edge may yield on 6061.**
   - Deflection is at most 0.083 mm, so the string cannot ride off the seat.
   - Pick: 7075-T6 plus a plate FE (request CAD-1796125316). Comparison in Alternatives.
7. Found on the way: the **0.65 N at the catch** (STR-04). draw_force has no point at the brace; its nearest point is 2.1 mm behind it (−40.143, 0.648 N). `np.interp` in carriage_statics holds that edge value from the brace to there. No result moves by more than 1 N. Left as is, because the old range must stay bit-identical; a code comment explains it.
8. Found on the way: `draw_strain_rear_stop` could not go into draw_force. It WARNs on `cad_baseline`, and the unedited test `draw_force/test_sim.py::test_draw_force_cad_baseline` asserts that every draw_force row passes. It is emitted by carriage_statics with the other rear-stop rows; the WARN is on the scorecard either way. draw_force is unchanged on this branch.

## Acceptance

`PY` = `C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe`. Study: `PY -m px2_twin.sims.carriage_statics.rear_stop_study` (about 6 min) → `docs/strings/carriage_rear_stop_metrics.json`.

| Line | Status | Number | Command |
|---|---|---|---|
| CORE-1796091155: extend carriage_statics to the rear stop −183.520 on draw_force's overtravel_points | PASS | `overtravel_points` runs from xR −180.843 to −183.520 (7 samples on the frozen preset, spacing 0.4876 mm, last exactly at the rear stop, F 611.3 N E 35) | `PY -m pytest -q px2_twin/sims/carriage_statics -k overtravel` |
| Old outputs bit-identical on the shipped presets, field by field; frozen presets untouched | PASS | 6 presets × 5 508 leaves: identical except `lever_full_draw_angle` limit / margin / note (the display change the task asks for). draw_force rows: none changed, none added. `git diff 815393d --stat -- data px2_twin/sims/draw_force` is empty | `PY -m px2_twin.sims.carriage_statics.bit_identity dump a.json` on 815393d and on the branch, then `... compare a.json b.json`; log `docs/strings/bit_identity_STR-12.txt`; `test_old_range_unchanged` |
| Hand force and carriage, pin and slot loads at the rear stop, E 30/35/40, frozen and as-built lever, against 100 / 150 N, peak position, μ 0.1 / 0.2 / 0.3 | PASS (values: over 100 N and 120 N at nominal, over 150 N at E 40 μ 0.3) | Result table, items 1–4; baseline.md 10.2–10.4 | JSON keys `carriage.<E>.<lever>|<seat>|mu<μ>.hook_outer|hook_inner.{rear_stop,full_draw,hand_peak}` |
| No check, threshold or test edited; rear-stop rows added; every check that passes at full draw and fails at the rear stop listed | PASS | `git diff 815393d -- tests px2_twin/core px2_twin/sims/carriage_statics/test_sim.py px2_twin/sims/draw_force` is empty. New rows: `carriage_{flank_pressure,pin_bending,hand_force,no_jam}_rear_stop`, `draw_strain_rear_stop`. Pass→fail list: none; pass→warn: `cad_baseline` strain | `test_rear_stop_rows_same_limits_as_existing` |
| 0.65 N at the catch explained if found | PASS (found) | item 7 | `PY -c "...DRAW_SIM.run(load_preset('frozen_2026_11_29'),...)"` shows the first point at −40.143, 0.648 N; brace −38.047 |
| Convergence: step halved twice; request to CORE naming keys; full suite green | PASS | Rear-stop F / hand / N1 / N2 / C identical to 9 digits for draw step 0.5 / 0.25 / 0.125 with samples 300 / 600 / 1200. Hand peak 112.4193 / 112.4213 / 112.4211 N (hook-held), 100.9300 / 100.9300 / 100.9299 (engine). Request **CORE-1796125312**. Full suite: last line of this report | JSON key `convergence` |
| SUP 03:50: carriage loads and hand force with the STR-09 hook force, string bent on the hook plates, both ends of the bracket, both seats, E 30/35/40; y 5.352 figures not used for a carriage load | PASS | The study uses the hook-held whole draw at 8.1 and 10.0, handoff seat and CAD-11 notch-bottom seat. The figures reproduce STR-09 / the auditor: 572.9–600.8 N at −185.440, 583.4–611.3 at −186.320 (E 35), 654.8–686.6 / 666.7–698.6 (E 40). The engine's old-range rows still read `points` (y 5.352) because they must stay bit-identical; nothing in this report quotes them as a carriage load at the end of the draw | JSON `hook_force_and_side_load` |
| SUP 03:50 O4–O6: rear-stop strain row beside draw_strain (bending and membrane, holder named), existing row bit-identical; design_sections / version / overtravel_note | PASS | `draw_strain_rear_stop`: 1.060 % frozen (note: 1.071 % with membrane, kink y 10.0, string x range), limits 1.2 / 1.5 as draw_strain. draw_force already lists `carriage` and `plates_sliders` (STR-09 rework, merged), its version is 1.1.1, and the empty over-travel note reads "no over-travel". draw_force is not changed here, so no version raise; carriage_statics 1.0.0 → 1.1.0. The `cad.latch` read in draw_force is CAD, not a design section, and the cache already includes it through the snapshot | `test_draw_strain_rear_stop_row` |
| SUP 05:50: carriage_statics on the hook-held curve to the rear stop beside the present result; hand force against 100 / 150 on the worse face | PASS | Item 3: 127.1 against 114.0 N; worse face 10.0 everywhere | JSON `carriage.*.engine` beside `.hook_outer` |
| SUP 06:55: side load per plate at full-draw x and at the rear stop at E 30/35/40; bending and tip deflection over the CAD-11 free height, labelled assumed, against yield with source; alternatives if it yields | PASS (finding: may yield on 6061) | Item 6; baseline.md 10.6; yields from ASM / MatWeb, ASTM B209 | JSON `plate` |
| Gabriel 2026-12-01: grip at ArmSpacer centroid, 120 N; crank 140°; plates empty between; above 600 N resize hooks / pins / sliders if needed | PASS | 216.77 used, 120 N reported; as-built lever at the rear stop 139.69° (under 140); no spacer proposed; pins and sliders at 611–699 N are within limits (item 4) | — |
| CAD-11 side-load backing keys | PASS | used from branch `task/CAD-11` (not merged), labelled | `git show origin/task/CAD-11:data/cad_snapshots/2026-12-01_cam_grooves_hooks.json` |
| STR-1796117553: lever row limit / margin show the 112 | PASS | frozen 140.5 / 112 / −28.5 / WARN; note names 135 and its margin −5.5; status rule unchanged | `test_lever_row_shows_the_bound_that_sets_its_status` |

Tests: `PY -m pytest -q px2_twin/sims/carriage_statics` → 11 passed (10 new in `test_rear_stop.py`, including the frictionless limit C·|u_x| = F and linearity in F).

Reproduction: a second run of `rear_stop_study` on the committed code regenerated `carriage_rear_stop_metrics.json` and `carriage_rear_stop_hand_E35.csv` byte-identical (`git status docs/strings` clean afterwards).

## Assumptions
- E 35 GPa (30–40): `assumed`. Each E is solved directly, not scaled.
- μ 0.1 / 0.2 / 0.3 on the slot flanks: `assumed`.
- Grip radius 216.77 (ArmSpacer centroid, Gabriel's choice of part; the point is `assumed`); frozen preset 228.96.
- Hook kink y 10.0 R1.5: CAD-11 branch read (CAD, not merged). 8.1 is the inner face, a lower bound.
- Seat: handoff C(−2.8, 19.5) (engine, `carriage.hx` / `zs`); CAD-11 notch bottom C(−2.656, 18.669) as the alternative.
- String: handoff Load string 166.50 + 20 (as STR-09), not today's CAD string 164.81 (STR-11; about +3 % force).
- Plate model: a cantilever strip with a 45° spread, spans 1.669 to 5.64 from CAD-11 (branch): an `assumed` hand formula.
- Yields: 6061-T6 276 typical / 240 minimum; 7075-T6 503 typical / about 455 minimum (ASM / MatWeb, ASTM B209): `assumed`. Al moduli 68.9 / 71.7 GPa: `assumed`.

## Alternatives considered

Where to put the rear-stop strain row:

| Option | Pick |
|---|---|
| In draw_force, beside `draw_strain` | no: WARN on cad_baseline breaks an existing test I may not edit |
| **In carriage_statics with the other rear-stop rows**, same limits and rule, holder in the note; draw_force unchanged | **yes** (decision logged) |

Hook plate, E 40 rear stop, σ bracket 257–515 MPa at t 1.9:

| Option | Result | Pick |
|---|---|---|
| 6061-T6 as assigned | upper bound 1.87 × yield | no |
| **7075-T6, t 1.9** | lower bound 0.51 × yield; upper bound at the typical yield | **yes, with a plate FE** |
| t 2.5 outward | 297 MPa; interferes 0.1 with out_inner_y 10.5; kink +0.6 mm, about +8 N on the hooks | if the FE says 7075 at 1.9 is not enough |
| t 2.5 / 3.0 inward | closes the 0.6 mm MidPlate gap | no |
| Spacer at seat height; raised seat | excluded by Gabriel | no |
| MidPlate as backing | never reached (0.083 mm against 0.6 mm) | no |

## What I did not do or check
- The scorecard's `carriage_hand_force` still reads `points` (CAD kink y 5.352): low by 11.5 %. A fix needs draw_force's `points` moved onto the hooks, which moves every full-draw result. Not done (see next lane).
- No plate FE. The bracket's factor 2 is the open question.
- The pull-away hand-over from hooks to nut, carriage tilt, and friction at the kink.
- Today's CAD string (STR-11).
- No CAD read of my own: the CAD-11 values come from its unmerged branch.
- The frozen lever past 140° is solved, but the CAD does not allow it (core row `lever_rear_stop_angle`).
- Mutation testing of the new tests: not done.

## For the next lane
- **CORE** (request CORE-1796125312): append `cs["overtravel_points"]` in `adapt_carriage_statics`. Its first row shares xR −180.843 with `points[-1]` at a different force (hooks), so do not join them silently.
- **STR-03 / supervisor**: the 120 N grip target is exceeded at the nominal case on the as-built lever (127.1 N), mid-draw. The ways down are lower μ, a longer grip or a different crank. The rear stop is not the issue. The engine row under-reads by 11.5 % until draw_force's `points` sits on the hooks; that is a draw_force change for a separate task, with its own bit-identity exception.
- **CAD** (request CAD-1796125316): PlateSliderV3 material (6061 → 7075 suggested) and a plate FE at 271–310 N per plate.
- **TRIG**: nothing new. The nut loads are STR-09's.

Decisions logged: rear-stop list kept separate; no plate check row (assumed formula); strain row placement in this report.

Full suite at the submitted tree, run on WINDER alongside one study run: `PY -m pytest -q` exit code 0, reached [100%], no FAILED or ERROR line (about 20 min; this configuration prints no count line). Nothing was installed. No tool or PC problem this session.
