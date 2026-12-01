# STR-11 Primary string as the CAD has it today: the draw curve on the CAD's string path
Branch `task/STR-11`, 3 commits plus this report, 2026-12-01, WINDER. First submission.

Every force, energy and strain is `simulated`. E is `assumed` (35 GPa, 30–40), as are the hook bend y (plate band 8.1–10.0), the 120° cam limit and string EA. The string path is geometry read from the CAD (CAD-02 merged snapshot). Nothing is measured.

## Result

- **`draw_force` 1.2.0** takes the string path as an argument: `solve_at_string_x(design, cad, xs, kink_y=…, length_kink_y=…)`. `length_kink_y` is the kink y of the path on which the half length is measured at the CAD Load pose; the default (None, 5.352) is bit-identical.
- **Study** `px2_twin/sims/string_opt/cad_path.py` → `docs/strings/cad_string_path_metrics.json`.
- **Doc** `docs/strings/cad_string_path.md`; 5 tests in `test_cad_path.py`.

**The twin reproduces the CAD's present path from geometry**: 164.8100 per half at kink 3.5236 (CAD 164.810), against 166.4959 at 5.352 (read 166.495). The cam pose is unchanged, so the whole −1.686 mm is the kink move.

The build (Gabriel: today's CAD string), Lp 184.810 = 164.810 + 20, each state on the part that holds the string, E 30 / **35** / 40:

| State | Holder (kink y) | Force N | U above brace J | Strain bend / +membrane % | Cam rot. |
|---|---|---|---|---|---|
| Full draw −183.643 | hooks outer 10.0 — inner 8.1 | 513.0 / **598.5** / 684.0 — 489.1 / **570.6** / 652.1 | **22.830** — **21.869** | 1.0509 / 1.0613 — 1.0373 / 1.0473 | 91.3° — 89.2° |
| **Latched −183.135 (shot)** | nut 3.5236 | 434.2 / **506.6** / 578.9 | 16.771 / **19.567** / 22.362 | 0.9999 / 1.0089 | 83.9° |
| Rear stop −185.440 | hooks outer — inner | 531.3 / **619.8** / 708.4 — 506.9 / **591.4** / 675.8 | **23.925** — **22.914** | 1.0681 / 1.0788 — 1.0546 / 1.0650 | 93.7° — 91.5° |
| Rear stop hx seat −186.320 | hooks outer — inner | **630.3** — **601.4** (E 35) | 24.475 — 23.438 | 1.0764 / 1.0873 — 1.0631 / 1.0736 | 94.8° — 92.6° |

Against STR-01 (517.0 N, 19.762 J, 1.0004 %, stroke 145.596, fill 0.2625, 85.52°), whole draw at E 35:

| Run | Force at full draw | ΔU | Stroke | Fill | Cam rotation |
|---|---|---|---|---|---|
| CAD string on its nut | 511.8 N | 19.825 J | 145.784 | 0.2657 | 84.55° |
| CAD string on the hooks, outer face | 598.5 N | 22.830 J | 145.784 | 0.2617 | 91.32° |

Brace Tp / Ts at E 35: 20.75 / 27.66 N, against 18.68 / 24.99.

**Kink and length separated** (E 35, at full-draw x):

| Effect | Force |
|---|---|
| Length alone (−1.686 mm, kink held at 5.352) | **+16.99 N (+3.29 %)** |
| Kink alone (length held at 166.50 + 20) | **−21.29 N** |
| Both (the CAD path on its own nut) | −5.18 N |

The auditor's +2.5 % / +13 N (`assumed`) is 0.8 points low for the length alone. It describes no state of the build: on the hooks at full draw the build gives +15.8 %.

The auditor's figures are reproduced:
- at delta_Lp 20 − 1.685, latched at −183.126: 506.56 N / 19.566 J (auditor 506.5 / 19.562);
- hooks at the rear stop: 591.34 / 619.82 N, and 601.35 / 630.32 N at the hx seat (auditor 591.3 / 619.8 and 601.4 / 630.3);
- the auditor's own `indep.py` on this branch agrees to the digit.

Noticed and reported, not fixed:

1. **latch_contact's latched x moved −183.126 → −183.135 with the TRIG-16 merge** (3ae9fbb). STR-09's numbers use −183.126.
2. **The CAD string brings the nut's 517 N line down to E 35.72** (from 36.89). At E 35 the nut carries 506.6 N, 10.4 N under the nominal it is sized for; at E 40 it carries 578.9 N. The nut is not negotiable: listed only, for SUP and TRIG.
3. **The hooks cross 600 N at E 33.88 (outer face) at the rear stop.** At E 35 they carry 619.8 N.
4. **CAD-10's 2.12 mm / 0.63° is the handoff's known validation gap**: the CAD draws the Load limbs at constant curvature, not as an elastica. It is 2.123 mm / −0.635° on the old path and 2.110 / −0.598 on the new one, so not the string change.
5. **CAD-11** (unaudited, request STR-1796117535) reads the nut bend as R 2.0 about y 2.900, against the sketch's R 1.5 about 3.5236. Not run: it needs the kink radius as a parameter.

## Acceptance

`PY` = `C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe`; study: `PY -m px2_twin.sims.string_opt.cad_path` (11 min, one process).

| Line | Status | Number | Where / command |
|---|---|---|---|
| 1. Every draw_force input that differs from the CAD today, primary and secondary, both values and snapshot key; which segments make up 165.02 | PASS | 9-row table: kink centre y 5.352 → 3.5236, corner 6.750 → 4.900, straight −1.8284, arc −0.024, span +0.688, cam spline −0.520, half −1.685, z −0.121, meets-cam point; secondary 165.0199 (model) vs 165.0165 = 116.3911 + 31.5124 + 13.9621 + 3.1509 (post centre → cam end, two cam splines, construction spline to the fixed end); posts. The twin reproduces 164.8100 in closed form | doc §1; `PY -m pytest -q px2_twin/sims/string_opt/test_cad_path.py -k closed_form` |
| 2. Variant, default bit-identical, frozen presets untouched, request to CORE, whole mechanism solved, auditor's +2.5 % set beside the simulated | PASS | `bit_identity` all presets × modes × widths: 0 leaves differ, dump files byte-identical; STR-09 kink runs byte-identical. CORE-1796118437. Whole system at every point (no slope scaling). +2.5 % (assumed) vs +3.29 % length alone / −1.00 % on its nut / +15.8 % on the hooks (simulated) | `docs/strings/bit_identity_STR-11.txt`; `git diff origin/main --stat -- data/presets data/cad_snapshots` (empty); doc §2, §4 |
| 3. Against STR-01 at E 30/35/40, full draw, latched, rear stop: force, energy, fill, strain both ways, brace Tp/Ts, cam rotation, stroke; kink alone and length alone | PASS | doc §0, §3, §4; JSON `E_sweep.<E>.<string>.<holder>.{positions,curve}`, `separation_E35` | `PY -m px2_twin.sims.string_opt.cad_path` |
| 4. Every value above a limit listed against it; nothing changed | PASS (as a list; values are over) | doc §5; `limit_table` (both strings, 6 holders, 3 E; 0.77 % listed beside 1.0 %). Build at E 35: hooks rear stop +74.4 to +102.8 over 517, over 600 by +19.8 on the outer face (inner 591.4, under); hooks full draw +53.6 to +81.5 over 517; nut latched under both (E 40 +61.9 over 517); strain over 1.0 % on the hooks everywhere, nut 1.0089 % with membrane; cam ≤ 94.81° | `git diff origin/main -- px2_twin/sims/draw_force/sim.py` (checks block untouched) |
| 5. Kink move vs CAD change log, which part defines it, 0.12 mm z fault | PASS | No change-log entry for the string sketch. In context on a NutV2 vertex (D3@Sketch2 = 1.5); the recorded change is §4 "NutV2 boss: MidPlane, 6.8 mm". The nut defines it, not the carriage seat (TRIG-13). The z fault has no effect in a plan-view model. Not decided here; Gabriel has since named the CAD string | doc §6 |
| 6. Convergence ×2 ×2; W = ΔU within STR-01 tolerance on the variant | PASS | 6–7 significant figures over draw step, RK4 and cam polyline, singly and together, both directions; \|W − ΔU\| ≤ 0.99 mJ (tolerance 10 mJ) | doc §10; JSON `convergence_cad_today_E35` |
| 7. Provenance; request to CORE naming drift fields; pytest green | PASS (pytest: see last line) | Labels as in the header. CORE-1796118437: kink arc centre and r, span, cam spline, half length, secondary 165.0165, with keys and twin values | `ops/requests/CORE-1796118437.md` |
| 8. SUP 02:25: cite snapshot; secondary; posts and 0.100 asymmetry; z | PASS | Secondary unchanged (+0.0034). −Y post 0.1 further out: ΔTs −0.076 N latched (−0.022 %), −0.007 N at the rear stop with equal primary tension; −0.131 / −0.049 N at a fixed split. z: no effect, said | doc §1, §8 |
| 9. SUP 03:00: which part, how wide, which kink per phase; hooks a third kink and run; width bracketed if not given | PASS | Hooks \|y\| 8.1–10.0 (assumed; CAD-11 unaudited reads 10.000 sharp), kink 10.0 / 8.1; nut 6.8 wide, kink 3.5236 = the CAD string's. 5.352 holds nothing. Full draw and rear stop judged on hooks, latched on nut | doc §0 |
| 10. SUP 03:50: use STR-09's per-holder bend; CAD string on each holder incl. hooks; CAD-10's 2.1 mm / 0.63° explained | PASS | STR-09's `holders()` reused; hooks on today's length 591.4–619.8 N (higher, as the auditor expected); CAD-10 gap: elastica vs the CAD's drawn constant-curvature limb, 2.123 / 2.110 mm | doc §0, §7 |
| 11. SUP 06:55: latched and rear-stop values per holder on the CAD string at E 30/35/40; which pair is the build, others beside; auditor reproduced; loaded vs unstretched at EA 75–600 kN | PASS | Build = CAD string on NutV2 (Gabriel): 506.6 N / 19.567 J; other pairs listed. Auditor reproduced (above). EA table: build 19.512 / 19.458 / 19.351 / 19.140 J at 600 / 300 / 150 / 75 kN | doc §0, §9; `PY C:\PX2work\run\AUD-W.scratch\str09\indep.py 35 -1.685` with PYTHONPATH = clone |
| 12. SUP 07:15: one paragraph in docs/strings on loaded vs unstretched, implied EA; energy both ways; answer to BAL | PASS | Rigid (EA ∞); lengths fixed in every state; CAD lengths are drawn geometry that does not say slack or loaded. Auditor's 19.39 / 19.07 J reproduced as 19.390 / 19.065. BAL-1796119274 | doc §9 |
| 13. Gabriel: today's CAD string is the build's | PASS | Used as the build; +20 applied on top (decision logged) | doc §0 |

## Assumptions
- E 35 GPa (30–40): `assumed`. Section `scaled_25mm`, 20 × 5, as the frozen preset: `assumed` (STR-01).
- The build string = CAD path + 20 per half: the handoff 3.1 decision applied to today's CAD Load string, which was never lengthened (decision logged, reversible).
- Hook bend y 8.1–10.0, judged on 10.0: `assumed` (plate band; CAD-11's unaudited read agrees on 10.000).
- Nut bend 3.5236, R 1.5: CAD (sketch). CAD-11's R 2.0 at 2.900 is not used.
- Latched x −183.135 and rear stop −185.440: live latch_contact (`simulated`). Rear stop hx seat −186.320: carriage_statics seat, TRIG-13 open; both solved.
- Limits 517 / 600 N, 1.0 % (task) and 0.77 % (Gabriel, listed only), cam 120° (`assumed`).
- String EA 75–600 kN, the same for string and cable; the stretch length is the convention length: `assumed`.
- Cable asymmetry: frictionless slide of the primary across its holder, linearised: `assumed`.

## Alternatives considered
| Option | For | Against | Pick |
|---|---|---|---|
| Apply −1.685 as `delta_Lp` only (as the auditor did) | no code change | mixes the knob with the geometry; cannot run the CAD path on its own kink; −1.685 rounded | used only as the cross-check |
| **`length_kink_y` argument: the length measured on the CAD path at the Load pose** | the length is derived from geometry (164.8100 reproduced); kink and length separable; default bit-identical | one more argument until CORE adds a field | **yes** |
| Change `hook_pin_y_B` / a new snapshot | engine runs it directly | snapshot frozen, CORE's paths, every downstream number moves | no: requested from CORE as a field and a dated preset |

## What I did not do or check
- The nut bend on CAD-11's read (R 2.0 at y 2.900): not run, needs a kink-radius argument.
- The CAD-11 cam track beyond the R6 corner (tangent straight + R8 hub): the twin's track is unchanged.
- No CAD read of my own; all CAD values are from CAD-02's merged snapshot.
- carriage_statics and latch_contact still read `points` (the 5.352 kink, handoff string). Not changed (not my paths; SUP-1796099306 is open from STR-09).
- Hand-over hooks → nut, the shot on the nock, friction at the kinks, serving thickness, 3D effects.
- The asymmetry with friction at the holder (fixed split given as the other bound).
- No mutation run of the new tests.
- STR-1796117553 (CORE, carriage_statics row label): not STR-11's scope; not acted on.

## For the next lane
- **CORE** (CORE-1796118437): add `limbs_strings.primary_length_kink_y_B` (or similar) plus a dated preset with 3.5236; drift fields with keys and twin values.
- **BAL** (BAL-1796119274): the shot on the build string is **19.567 J at E 35** (16.771 / 22.362), latched x −183.135. STR-09's 18.766 J is on the handoff string. Unstretched-length variant in doc §9.
- **SUP** (SUP-1796119278): numbers for the pick. Nut 517 N at E 35.72; hooks 600 N at E 33.88 (outer). Nothing relaxed.
- **STR-03 / STR-12**: use `solve_at_string_x(..., length_kink_y=3.5236, kink_y=<holder>)` for the build string. `cad_path.solve_case` gives metrics per position.
- **TRIG**: nut load latched on the build string 434.2 / 506.6 / 578.9 N (E 30 / 35 / 40); 495.7 N at E 35 with the pivot at z 16.

No package installed. PC: Winder shared with other lanes; my runs used at most 3 processes; no slowdown or hang. Full suite: see below.

Full suite at the submitted tree (commit 765e000 + this report), run alone by this lane on WINDER: `PY -m pytest -q -p no:warnings` exit code 0, 370 tests passed, no failure or error.
