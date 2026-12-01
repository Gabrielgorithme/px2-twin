# Audit STR-09 #2 — PASS
Branch `task/STR-09`, commit `cb435c9` (base `bf32bf2`; tree before the task `3fa52f1`), 2026-12-01, auditor AUD-W on WINDER.
Eight commits including two merges, all by `px2-winder@users.noreply.github.com`. Nine files changed, all inside the STR lane's paths plus its own report. No credential, personal address or outside path in the diff.

No finding. Audit #1's finding is fixed, and the fix holds against an independent check, a factor 32 in the solver steps and seven mutations. Three observations go to other tasks; they do not change the verdict.

All numbers are `simulated` with E `assumed` unless marked. "mine" is my own script. Scratch: `C:\PX2work\run\AUD-W.scratch\str09\`; `PY` is `C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe`.

## What it has to do (A.1, my words)

The carriage hooks pull the string from brace past the nut to the rear stop, the nut closes in front of the string, the carriage runs forward and leaves the string on the nut. Three states are asked for, and two different parts hold the string:

- **rear stop**: string in the two hook plates, carriage rear pin at −183.52. Hook force, limb strain and cam rotation peak here. The carriage was sized at 517 N nominal and 600 N overload.
- **latched**: string on the nut, carriage gone. The shot starts here, so limb energy above brace in this state is what BAL has.
- **full draw**: the CAD Load pose, string centre −183.643. It fixes the string length. Nothing has to hold the string there.

What holds the string fixes where it turns from "across the bow" to "towards the cam". One string, so a wider holder leaves less for the cams and winds them further at the same string x. The task is to solve limb, cam, string and cable at these states at E 30 / 35 / 40, list what is over 517 / 600 N, 1.0 % and 120°, give BAL the latched energy, and leave everything up to full draw as STR-01 had it. No part is designed, so section E has no object.

## Assumptions: mine vs the builder's

Derived before reading the report, from HANDOFF §3.1 and §3.4, `2026-11-29_baseline.json`, `2026-12-01_asbuilt.json` (`y_extents`, `string_seat`, `strings`), the presets and audit #1.

| Item | Mine (source) | Builder | Difference |
|---|---|---|---|
| Limb, cam tracks, cable post, frames | frozen snapshot | same | none |
| String | frozen preset: CAD Load half length at kink y 5.352 plus `delta_Lp_mm` 20 = 186.496; cable 165.02 | same, stated | none in scope; see O1 |
| Rear stop | rear pin −183.52 (handoff 3.4, document value); string x by two seats, −1.920 and −2.800, TRIG-13 open | both solved, quoted as open | none |
| Hook, where the string turns | `PlateSliderV3-4` y 8.1 to 10.0, 1.9 thick (`y_extents`). The seat is a 3 mm channel through the plate (`string_seat.seat_channel_C`), so the string lies in the plate along y and turns forward where it leaves it: the outer face. A Ø3 string round that corner has its centreline on an R 1.5 arc centred on the corner, y 10.0 | bracket 8.1 to 10.0, engine and limits on 10.0, `assumed` until CAD-11 | none. I reach the outer face by the channel, the builder by "flat-backed plate" |
| Nut, where the string turns | NutV2 side face 3.4 (`y_extents`); same construction gives arc centre y 3.4. The CAD sketch has 3.5236 (corner at face + 1.5, then a tangent R 1.5 arc; the turn is 85°, not 90°) | 3.5236 from the CAD sketch | 0.124 mm, see O2 |
| Limits | 517 / 600 N on the hooks, 1.0 % strain, 120° (assumed) | same, both force limits at every row | none |
| Shot energy | U(latched, on the nut) − U(brace) | same | none |

## Findings

| # | Finding | Numbers | Reproduce |
|---|---|---|---|
| — | none | | |

## Audit #1, finding 1: fixed

Its five points, each checked in the tree:

1. `baseline.md` §8.0, §8.1.2 and a note under §1 say what y 5.352 is. "Hook pin" is no longer claimed.
2. Rear stop and over-travel are solved on the hooks, latched on the nut, with one string: I rebuilt the half length analytically from each solved state (straight + arc + span + track arc length, no polyline) and find 186.49588 on all four holders at all four positions; cable 165.01300 on all. `points` unchanged (below).
3. Hooks as the bracket 8.1 to 10.0; the engine's list and the limit judgement are on the worse end.
4. §8.4, §8.5 and requests CORE-1796099295, TRIG-1796099299, BAL-1796099303 (+ correction 1796099327), SUP-1796099306 carry the new numbers and withdraw the old.
5. Twelve tests; they fail when the feature is broken (below).

## Checked and fine

**C. Reproduction.** `PY -m px2_twin.sims.string_opt.positions --out C:\PX2work\run\AUD-W.scratch\str09\rerun` (3 min 22 s): `positions_metrics.json`, `overtravel_curve_E35.csv` and `nut_hold_curve_E35.csv` are byte-identical to the committed files (`cmp`). Clone clean afterwards.

**Bit-identical to STR-01.** Tree `3fa52f1` extracted with `git archive`, then the whole engine (every sim, every check) on `frozen_2026_11_29`, `cad_baseline`, `asbuilt_2026_11_30`, `frozen_cad_nut_z16` and `trigger_v3_candidate` at that tree and at head: 0 differences; 8 keys exist only at head (`overtravel_points`, `overtravel_end_string_x_B`, `overtravel_note`, `kink_y_B`, `overtravel_kink_y_B`, `string_length_kink_y_B`, `strain_total_pct`, `axial_clamp_N`). `PY dump.py C:/PX2work/run/AUD-W.scratch/str09/base_tree base.json`, `PY dump.py C:/PX2work/wt/AUD-W head.json`, `PY cmp.py base.json head.json` (in the scratch folder). draw_force run time: 5.8 s before, 5.0 s after (`timing.py`, machine loaded).

**Independent physics on every holder** (`PYTHONPATH=C:\PX2work\wt\AUD-W PY indep.py 35`, output `indep35.out`). For the CAD Load kink, the nut (3.5236) and the hooks (8.1 and 10.0) at full-draw x, latched, −185.440 and −186.320 I took the twin's forces and cam angle and checked them with a DOP853 elastica (rtol 1e-12, my own root for the clamp moment) and closed-form geometry on the track segments:

| Check, 16 states | Worst |
|---|---|
| Axle position, mine against the twin | 5.0 × 10⁻⁶ mm |
| U, mine against the twin | 0.30 mJ in 23.77 J |
| Bending strain and bending + membrane strain | equal to 6 decimals (1.051473 / 1.061939 % at −185.440, outer face) |
| Cam force balance, moment balance | 7 × 10⁻⁹ N, 0 |
| Span line tangent to the R 1.5 arc centred (pin x, kink y) | 1.4 × 10⁻¹⁴ mm |
| Tangent point on the track segment (R6, flat or R33), cable on R28 | gap 1.3 × 10⁻⁵ mm; direction 2.1 × 10⁻³ rad, which is the 0.025 mm polyline on R 6 |
| Half length of the primary, cable length | 186.49588 and 165.01300 in every state |

Values, E 35, mine equal to the report: nut latched 490.536 N, ΔU 18.7655 J; hooks at −185.440 572.910 (inner) and 600.805 N (outer), ΔU 21.9874 and 22.9547 J; at −186.320 583.363 and 611.268 N. On the outer face at −186.320 the tangent point is on the R33 arc, at −186.320 on the inner face on the flat, as §8.3 says.

**D. Convergence, all three steps together, both directions** (`PY conv.py`, output `conv.out`; draw step / RK4 steps / cam polyline).

| Steps | Nut latched N | ΔU J | Hooks outer −185.440 N | ΔU J | strain b / total % | −186.320 N | −185.643 N (flat) | −186.143 N (R33) | Hooks inner −185.440 N | W − ΔU mJ (mine, brace interval included) |
|---|---|---|---|---|---|---|---|---|---|---|
| ×4 coarse (2.0 / 20 / 0.1) | 490.5375 | 18.76596 | 600.8065 | 22.95254 | 1.051474 / 1.061939 | 611.2680 | 603.3377 | 609.1913 | 572.9125 | +6.484 |
| ×2 coarse | 490.5361 | 18.76569 | 600.8057 | 22.95389 | 1.051474 / 1.061939 | 611.2678 | 603.3379 | 609.1915 | 572.9102 | +2.102 |
| nominal (0.5 / 60 / 0.025) | 490.5360 | 18.76554 | 600.8053 | 22.95471 | 1.051473 / 1.061939 | 611.2679 | 603.3380 | 609.1916 | 572.9101 | +0.527 |
| /2 | 490.5359 | 18.76550 | 600.8052 | 22.95491 | 1.051473 / 1.061939 | 611.2679 | 603.3380 | 609.1916 | 572.9100 | +0.132 |
| /4 | 490.5359 | 18.76549 | 600.8052 | 22.95497 | 1.051473 / 1.061939 | 611.2679 | 603.3380 | 609.1916 | 572.9100 | +0.034 |
| /8 | 490.5359 | 18.76549 | 600.8052 | 22.95498 | 1.051473 / 1.061939 | 611.2679 | 603.3380 | 609.1916 | 572.9100 | +0.009 |

Forces hold to 0.0025 N and energies to 2.4 mJ over a factor 32, including the two points where the string has left the R6 corner. Work on the hooks from brace equals the limb energy gain and the difference goes to zero with the step (tolerance 10 mJ). Slopes on the outer face: 12.48 N/mm up to −185.643, 11.71 and 11.73 N/mm after it, as the report says.

**Tests fail when the feature is broken.** Scratch copy of the head tree, one mutation of `draw_force/sim.py` at a time, then `pytest px2_twin/sims/string_opt/test_positions.py px2_twin/sims/draw_force` (`PY mutate.py <n>`, output `mutate.out`). Unmutated: 14 pass. Over-travel on the inner face: fails. Probes ignore the holder: fails. String length follows the holder: fails. Membrane term removed: fails. Over-travel left on the CAD Load kink: fails. Sweep ignores `kink_y`: fails. Over-travel ends at the nearer seat: fails. Seven of seven caught. The builder had not done this and said so.

**B. Rule as written.** Line 1: the list reaches −186.320, past −185.440, and the points up to −183.643 are bit-identical. Line 2: the seven quantities at the three positions at E 30 / 35 / 40 in §8.3, bending and membrane strain both; string x reference per sim in §8.1.1 (I agree it is one definition: the string runs straight along y between its two kinks, so the centre-plane x is the seat x); TRIG-13 quoted as open, both seats solved. Line 3: `limit_table` has 165 rows, 86 over; 517 and 600 N are both applied on every force row (33 each), strain both ways, 120° labelled assumed. Line 4: latched energy above brace and the hand work beyond it. Lines 5 and 6: above, and CORE-1796099295 names file and keys. The latched and rear-stop x come from a live latch_contact run (`latch_contact_positions` in the JSON: −183.126, −185.440, rear pin −183.520).

**Arithmetic in the write-up.** 600 / 600.8053 × 35 = 34.953; 600 / 611.2679 × 35 = 34.355; 517 / 600.8053 × 35 = 30.118; 21.9874 − 18.7655 = 3.2219 and 22.9547 − 18.7655 = 4.1892; 19.9277 − 18.7655 = 1.162. All as written.

**F. Gaming.** `git diff bf32bf2 HEAD --stat -- tests px2_twin/core data px2_twin/sims/draw_force/test_sim.py px2_twin/sims/string_opt/test_metrics.py` is empty. The checks block of `draw_force/sim.py` is untouched. `test_positions.py` is the task's own file; against the first submission (`git show 118fdbd:px2_twin/sims/string_opt/test_positions.py`) every earlier assertion is still there with the same tolerance, moved to `test_values_on_the_cad_load_kink` where the holder changed. Nothing is tuned to a limit: the task reports overruns, the hook case is judged on the worse end of its bracket, and 600.8 against 600 is called "on the line", which is the right reading.

**H. Provenance.** `simulated`; E, section, 120° and the hook kink y `assumed`; nut kink y CAD; rear stop a document value. "Validated" does not occur in the diff except `validation_level="simulated"` in context.

**Full suite.** See the last line.

## Observations (out of the task's scope; they do not change the verdict)

| # | Observation | Numbers | Reproduce |
|---|---|---|---|
| O1 | **The headline energy pairs today's nut with the 2026-11-29 string.** The kink y 3.5236 is read from today's CAD string sketch; the same sketch is 164.81 per half, 1.685 shorter than the handoff's 166.50 that every number here uses. The report says so and leaves it to STR-11, without a size. The size is as large as the correction this rework made (−0.731 J): with today's length the string on today's nut at the latched x holds +0.796 J more, and the hooks carry +19 N. Consistent pairs are: frozen design (handoff string, nut face 3.25) 488.9 N / 18.708 J, which the report gives; and today's CAD (today's string and nut), below. BAL should treat 18.766 J as "frozen string" until STR-11 is in. | E 35, `delta_Lp_mm` 20 − 1.685: nut latched **506.5 N, ΔU 19.562 J** (18.766); hooks at −185.440 **591.3 (inner) to 619.8 N (outer)** (572.9 to 600.8); at −186.320 601.4 to 630.3 N; brace and cable solved, not scaled. 600 N is then crossed at E 33.9 on the outer face at −185.440 (600 / 619.817 × 35) | `PYTHONPATH=C:\PX2work\wt\AUD-W PY indep.py 35 -1.685` (output `indep35_today.out`) |
| O2 | **Nut and hook kink are built two ways.** For the hooks the arc centre is on the face (10.0), which is a Ø3 string round a corner. For the nut it is the CAD sketch's 3.5236, which is the face plus 0.124 because the sketch puts the corner of the two tangent lines at face + 1.5 and the turn is 85°. On one construction the nut gives 0.05 J less, or the hooks 1.9 N more. Small against the bracket, but the hook value is 0.8 N from the 600 N line. CAD-11's read of the hook edge should say which construction it uses. | nut on its face 3.4: latched 489.17 N, 18.718 J (490.54 N, 18.766 J). Hook by the sketch construction, 10.1236: 602.70 N at −185.440, 613.16 N at −186.320 (600.81, 611.27) | `PY kinkdef.py` (output `kinkdef.out`) |
| O3 | **Side load on the hook plates, which no sim carries.** draw_force is XY and holds the string at a point; carriage_statics and latch_contact are XZ. At the kink the string turns about 83°, so each hook plate takes, besides its half of the hook force along x, a force along y towards the centre plane of Tp · (1 − \|u_y\|), with −u_x = hook / (2 Tp). The plates are 1.9 mm thick (under the 2.0 mm trigger of the audit standard, section E) and the seat is about 19.5 mm above the rear pin (handoff C(−2.8, 19.5)). I did not check what backs the plates at seat height in the CAD, so this is a load to carry into STR-04 / STR-12, not a failure claim. Gabriel rejected raised hooks for side loads. | per plate, towards y 0, **derived by me** from the simulated Tp and hook force, no friction: rear stop −185.440, E 35: 245 N (inner face) to 264 N (outer); −186.320, outer: 271 N; E 40: 280 to 310 N. Along x per plate: 286 to 306 N at E 35 | `PY -c "import math;[print(round(tp*(1-math.sqrt(1-(h/2/tp)**2)),1)) for h,tp in ((572.910,289.933),(600.805,302.864),(611.268,307.844))]"` (Tp and hook from `indep35.out`) |

Requests filed for these: see the end of the report.

## Not checked, and why

- **The hook's bearing edge and its break in the CAD.** Not a CAD task, and I am on WINDER without SolidWorks. I checked that the as-built snapshot's seat channel and plate band support the outer face; the exact edge is CAD-11's.
- **The hand-over from hooks to nut** (string on both, sliding between two kinks). Not modelled by the twin or by me. Only the end states are audited.
- **Whether the equilibrium branch is unique** past full draw. Two paths to the same state agree (kink moved at full draw, or the whole draw on the hooks from brace; tested and in my runs), energy matches force pointwise, and my clamp-moment scan finds the twin's root. For the limb alone three clamp moments satisfy the tip condition at the outer-face rear stop; I did not search the coupled system for other roots.
- **Interference at the over-travel pose** (cams 5° to 8° past the CAD Load pose on the hooks; the string centreline at y 11.5 running forward outboard of the hook plates, next to the outer sliders at y 10.5 to 14.5, whose heights I did not compare). Nobody has this pose in the CAD; SUP has put it on CAD-04.
- **Whether the cam has a groove on the flat and the R33 arc where the string lies at the rear stop on the hooks.** CAD-11.
- **Physics the model does not contain**: string and cable stretch, serving thickness, friction at the kink, the −y side, the third direction (O3).
- **carriage_statics, latch_contact, hand force at the lever**: unchanged by this task (shown bit-identical) and outside it.
- **The shot's force curve on the bolt nock**: not computed by the builder and not by me; BAL has been told by the builder.
- **Section E**: no physical part is designed or changed.
- **Screenshots / viewer**: the task changes no view.

Requests filed by this audit: STR-1796101779 (O1 for STR-11, O2 for CAD-11's users, O3 for STR-04 / STR-12) and BAL-1796101784 (O1: 18.766 J is on the handoff string; 18.7 to 19.6 J at E 35 until STR-11).

Full suite at `cb435c9` on WINDER, run alone as pytest: `PY -m pytest -q -p no:cacheprovider` exit code 0, no failure or error (log `C:\PX2work\run\AUD-W.scratch\str09\full_suite.log`; this configuration prints no count line). It took 15 min 26 s, partly beside my own convergence run; recorded with `event info`. Nothing was installed. Nothing in the clone was modified (`git status` clean at `cb435c9`).
