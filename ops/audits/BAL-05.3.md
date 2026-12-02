# Audit BAL-05 #3 — REWORK

Branch `task/BAL-05`, commit `4b5d4acb3a23cdc436aeeb082632b2d5d24a4d9e` (base `70380b4c0926`; the rework since audit #2 is `77ca633f..4b5d4ac`: BAL-05's own commits `1e0f619`, `5644dd2`, `4b5d4ac`, plus the merges of `origin/main` and of BAL-08 rework 3). 2026-12-02, auditor AUD-M on MSI.

`PY` = `C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe`. `repro3\` = `C:\PX2work\run\AUD-M.scratch\repro3`, a `git archive` of 4b5d4ac. My scripts and logs are in `C:\PX2work\run\AUD-M.scratch\aud05r3\`. Run them from `repro3\` with `PYTHONPATH=".;../aud05r3"`. None of them changes the branch's code. They call `rail_study.Chain`, `history_from_bal03` and `pitch_run` as committed, and change only the input history where stated.

**Verdict in one paragraph.**
- **Fixed:** audit #2's F1. `rail.TautString` is the law asked for: f = 2T·max(dz/u, (dz − D)/U), the same law in the slip inverse. Two tests fail on the swap. The study reproduces byte for byte, and the walls-cut rows are unchanged.
- **New defect:** the walls-drawn headline is not produced by that law. It is produced by how `pitch_run` holds a **slack** string.
  - In BAL-03 the power string goes slack (Tp = 0) for about 7 mm right after the snap, while the nock stays on the tang. `history_from_bal03` still gives the bolt a residual 0.23–0.30 N of "string force" there.
  - Because F > 0, `pitch_run` skips its own "off the string: the string sits at its rest z" branch. With T = 0 the law gives f = 0, which is under the cap, so the contact point counts as **stuck** and freezes.
  - Meanwhile the string's rest z on the wall tops climbs 0.94 mm. When tension returns at 8.5–11 mm, the string is suddenly 0.94 mm under its wall-top rest, 2T/u saturates the face at μ_nock F, and the tail is thrown.
  - If the slack string is put at its rest z, which is the model's own branch for F = 0, the walls-drawn bolt is **not thrown at any μ_nock**: rear lift 0.09–0.40 mm, tang root ≤ 92 MPa.
- **Consequence:** the claims going to Gabriel rest on an unstated, untested modelling choice. These are "walls drawn: the tail is thrown 2.2–8.9 mm", "the bolt is not controlled", "a 24–50 N hold-down is needed", "walls cut is the only case in which the bolt is controlled" and "B400 tang 373 ×2 against 350 with the walls drawn". The builder's §3 anomaly (B400 μ 0.3: 0.37 against 8.24 mm) is this effect, not "the trajectory after the throw".
- **What still holds:** the walls-cut result holds under both treatments, so the walls-cut proposal stands. The B250 recommendation is not affected.

## What it has to do (A.1, my words)

Unchanged from audits #1 and #2. The bolt lies in the BoltGuide trough (R 3.57, x −172.15 to −16.0). At release the string rises from its latch z (24.93) toward its plane (25.39) and pushes the tang about 145 mm.

With the walls as drawn:
- the wall tops (|y| 3.4–3.9) carry the string up to 1.4 mm above its plane from 0.99 mm of travel.

For both cases, walls as drawn and walls cut below the string, side by side, the study has to give:
- the friction cost in J and m/s;
- the sign of the pitching moment;
- whether the bolt stays on the trough without the BoltSpring;
- the spring-to-string window;
- flex and stability for the candidate bolts;
- the walls cut as a proposal with numbers.

What decides the pitch answer is the vertical force the string exchanges with the tang face. It is capped at μ_nock F. Below the cap it is set by the string's transverse stiffness, the taut-string law. **The law is defined only while the string is taut.** BAL-03's own output says the string is slack for part of the stroke. There the law gives no information about where the string sits in z, and the model must make, and state, an assumption.

## Assumptions: mine vs the builder's

| Item | Mine (source) | Builder | Agree? |
|---|---|---|---|
| Trough, wall tops, step, hump | Export 2026-11-30_v1 via BAL-08's `read_guide` / `GuideClearance` (audited BAL-08.1–.3) | same | yes |
| Taut-string law at the nock | 2T·max(dz/u, (dz − D)/U), as audit #2 asked | same (`rail.TautString`) | yes |
| Force on the bolt, T(travel) | BAL-03 frictionless, EA 300 kN. **The power string is slack (Tp = 0, `contact` = 1, v_bolt = v_nock) over B154 1.1–8.5 and 11.5–15+ mm; B250 1.5–9.5 and 12.5–15+ mm; B400 2–10.5 and 14–15+ mm.** m·dv/dt there is 0.23–0.98 N, not a string push. | F = m·dv/dt wherever `contact` = 1, so 0.23–0.98 N in the slack windows | **no → F1** |
| String z at the nock while slack | Not determined by the law, because T = 0 gives no stiffness. Either bound needs stating: (a) the cord stays where it last touched the face; (b) the cord follows its rest z, which is `pitch_run`'s own F ≤ 0 branch. | (a), implicitly. Doc §0.3 says "it stuck where it touched at the latch"; neither the doc nor the report mentions the slack window. | **no → F1** |
| μ (wall, tang, floor), EA band, contact k | `assumed`, as stated | same | yes |
| Frames, units | B, mm, N, MPa, deg | same | yes |

## Findings

| # | Finding | Numbers | Reproduce |
|---|---|---|---|
| F1 | **The walls-drawn throw comes from freezing a slack string's contact point, not from the taut-string law.** (A.4: load path. B: the code's own rule, "off the string: the string sits at its rest z", `rail.py` ~l. 529, is bypassed by a residual force. F: a result that hinges on an unstated choice.)<br><br>**Mechanism, traced for B154, μ_nock 0.2:**<br>• From 1.08 to 8.26 mm of travel BAL-03 has Tp = 0 and F = 0.233–0.259 N. `cap` = 0.05 N.<br>• `TautString.force` = 0 because T = 0, which is ≤ cap, so the contact sticks and `eta` is frozen.<br>• Over the same window `zs("drawn")` rises from 25.41 to 26.35 mm (+0.94).<br>• At 8.56 mm tension returns (108 N at 9 mm). The string sits 0.94 mm under its wall-top rest, 2T/u ≫ μF, and the face saturates.<br>• The two runs diverge at exactly 8.56 mm. After that, the as-is rear gap climbs to 4.78 mm and the reset run stays ≤ 0.10 mm.<br><br>**The builder's §3 anomaly is this effect.** In B400 μ 0.3 pass 2, F reaches exactly 0.0 N at about 10 mm, inside the slack window. The F ≤ 0 branch resets `eta`, and the tail lifts only 0.37 mm. In pass 1, F stays at 0.30 N and the tail lifts 8.25 mm.<br>Scaling F by ±2 % moves every result smoothly (B154 μ 0.2: rear 4.67–4.90). So the outcome is not "sensitive to small changes in F(t)", as doc §0.3 says. It is binary on whether F is exactly zero in the slack window.<br><br>**Claims that fall** (they are stated as the result, not as one bound):<br>• doc §0.3: "Walls as drawn: no [it does not stay], unless the string slides almost freely" and the μ_nock table;<br>• doc §0.3: "what is robust is that at any realistic μ_nock (≥ 0.05) the string carries the tail out of the trough";<br>• doc §0.3: the face-margin / "partial loss of the string from the nock" and the 3 kN landing lines;<br>• doc §0.4: "the BoltSpring cannot hold down a tail thrown 2–9 mm", and "keeping the walls would need a hold-down … 24–50 N";<br>• doc §0.9 / l. 105: "the tail is thrown 2.2–8.9 mm … above the walls";<br>• report Findings 2, 3 (walls-drawn moment sign), 4, 5 and 10 ("the only case in which the bolt is controlled");<br>• the walls-drawn landing-friction totals in the Result table and §2;<br>• request SUP-1796177030's walls-drawn line.<br><br>**The walls-cut result is robust:** it stays down under both treatments. | No spring, floor μ 0.2, EA 300 kN, pass-1 history. Front / rear lift (mm), θ exit, tang root static (MPa). **As committed → F = 0 where Tp = 0:**<br><br>**Walls drawn:**<br>• B154, μ_nock 0.02 / 0.1 / 0.2 / 0.3: rear 0.34 / 2.23 / 4.78 / 7.46 → **0.09 / 0.15 / 0.15 / 0.15**; tang 62 / 118 / 165 / 202 → **50 / 47 / 47 / 47**<br>• B250, same μ_nock: rear 0.55 / 3.31 / 6.93 / 8.94 → **0.14 / 0.27 / 0.27 / 0.27**; tang ≤ 154 → **≤ 70**<br>• B400, same μ_nock: rear 0.49 / 3.01 / 6.11 / 8.24 → **0.19 / 0.40 / 0.40 / 0.40**; tang 81–186 → **92**; front ≤ 0.28; θ exit −0.29 to −0.52°<br>• dt 0.5 µs, μ_nock 0.2: 0.148 / 0.270 / 0.399 (unchanged).<br><br>**Walls cut** (any μ_nock 0.02–0.3):<br>• front 0.267 / 0.239 / 0.305 → **0.142 / 0.129 / 0.173**<br>• rear ≤ 0.017 → 0.000<br>• tang unchanged at 51 / 70 / 92<br><br>**The residual-F choice alone** (|F| < 0.5 N set to 0, 72 runs): every walls-drawn case falls to rear 0.10–0.36 mm. F × 0.98–1.02 moves them by ≤ 3 %. | `PY -u ../aud05r3/slackreset.py` (`slackreset.txt`, about 6 min, 4 workers).<br>`PY -u ../aud05r3/trace.py` (`trace.txt`: slack window, divergence at 8.56 mm, zs rise).<br>`PY -u ../aud05r3/slack.py` (`slack.txt`: BAL-03 Tp, contact and m·dv/dt by travel).<br>`PY -u ../aud05r3/probe_b400.py B400 0.3 0.2` (`probe_b400.txt`: pass 1 against pass 2, dt 1 / 0.5 / 0.25, and the F(t) samples).<br>`PY -u ../aud05r3/perturb.py` (`perturb.txt`).<br>Code: `px2_twin/sims/bolt/rail.py` `pitch_run`, stick/slip block (`if F_n <= 0.0: … elif abs(f_try) > cap`); `history_from_bal03` (F = m dv/dt where `contact`). |

**What would close it.**
- Make the slack phase explicit in `pitch_run`. Where BAL-03's tension is 0 (or below a stated small value), the string is not on its taut law. State what the string's z is then, and at re-tension.
- Show both bounds side by side:
  - (a) the cord stays where it last touched the face (today's numbers);
  - (b) the cord is at its rest z when tension returns (my `slack0` variant).
- Do not present (a) as the result while (b) is an equally supported model of the same physics. If the builder argues for one bound, it must say why with numbers. For example: the cord's own inertia and the time to re-tension (about 0.1–0.2 ms) against the 0.94 mm rise.
- Rewrite doc §0.3, §0.4, §0.9, §1, report Findings 2–5 and 10, and the Result table's walls-drawn rows, with the walls-drawn answer as the range the two bounds give. Amend SUP-1796177030.
- The walls-cut proposal can stay. With the walls cut, the bolt stays down under both bounds. With the walls drawn, the answer depends on an unmodelled slack-string state. That is itself an argument for the cut, and an honest one.
- Fix the §0.3 explanation of the §3 / §3a B400 discrepancy.
- Add a test: a history with a slack window (F small and positive, T = 0) during which the rest z changes. It must assert the stated behaviour, so that the choice cannot change silently.
- Rerun the walls-cut rows too. They change under (b): nose 0.13–0.17 against 0.24–0.31 mm. The proposal's "margin 0.06–0.13 mm to the 0.37 mm slope-following depth" should quote the range.

## Earlier findings

| Audit | # | Status | Evidence |
|---|---|---|---|
| BAL-05.2 | F1 (stiffness direction, walls drawn) | **Fixed.** `TautString.force` = 2T·max(dz/u, (dz − D)/U), u = U and D = 0 with no support, and `dz_at` is its exact inverse. `pitch_run` uses the law for the force, the slip position and the `sat` ratio. `Chain.coupling` builds D = zs_drawn − zs_cut and u from `u_sup`. The compliant rows match audit #2's independent piecewise law to the printed digit: B154 μ 0.2 2.473 / 4.780 / +0.378°, 165 MPa; B400 μ 0.3 4.436 / 8.243, 186 MPa. The `swapped#2` rows reproduce submission 2: 1.045 / 1.296, 1.110 / 1.312, 1.268 / 1.333. | `test_taut_string_law_takes_the_wall_wrap_below_and_the_leg_above`, `test_pitch_run_wall_wrap_direction` (both pass, and both assert the 10 N / 0.67 N split that the swap would invert); study §3a |
| BAL-05.2 | "say how the BoltSpring interacts with a thrown tail" | Done (§3d). The hump at x −174.13 is 7.50 mm ahead of the tang rear face at rest (−181.63). 0 N in every run. Its premise, the throw, now falls with F1. | study §3d |
| BAL-05.2 | O2 (§0.9 comparison line) | Redone, but on the walls-drawn throw, so it reopens with F1. | doc l. 105 |
| BAL-05.1 | F1–F4 | Closed in audit #2. The walls-cut rows and §4 / §4b are identical in this submission. | `diff` of the `^B… cut` rows: 54 rows identical |

## Checked and fine

- **C. Reproduction.**
  - `PYTHONPATH=. PY -m px2_twin.sims.bolt.rail_study frozen_2026_11_29 ../study3.txt` in `repro3\` ran in 841 s on MSI.
  - The output is identical to the committed `docs/ballistics/bolt_rail_frozen_2026_11_29.txt` except the run-time line (432).
- **D. Convergence of the committed walls-drawn rows.** B400 μ 0.2 / 0.3, dt 1 / 0.5 / 0.25 µs:
  - pass 1: 6.107 / 6.106 / 6.106 and 8.248 / 8.252 / 8.250;
  - pass 2: 8.315 ×3 and 0.368 / 0.367 / 0.368.
  - The numbers are converged. F1 is about the slack-string assumption, not numerics.
- **Walls-cut rows.** All 54 `B… cut` lines are identical to the audit-2 output. §2 friction in J and m/s, §4 / §4b flex and the EA band are unchanged. The 0.028 mm clearance at a 23.4 cut and the slope caveat are kept.
- **Law, edge cases.**
  - `parts()` falls back to u = U and D = 0 when u is NaN, ≥ U, or D ≤ 0.
  - `dz_at` returns 0 at T = 0. That is correct for the slip branch, but see F1 for the stick branch.
  - `u_of` takes the next mesh sample (`searchsorted`) rather than interpolating. The steps are 0.1 mm or less, so this does not matter at that resolution.
- **F. Gaming.**
  - `git diff 70380b4c0926 HEAD` touches only `px2_twin/sims/bolt/`, `px2_twin/sims/shot_dynamics/model.py` (the drag hook, audited in #1) and docs and reports, against the merge base with `origin/main`.
  - No test, threshold, tolerance or check definition was edited. The rework adds 2 tests and removes none.
  - The archive moves are copies: `docs/ballistics/_archive/bolt_rail_audit2.md` and `…_audit2.txt`.
- **H. Provenance.** Everything is `simulated` on `assumed` inputs. μ, spring k, contact k and EA are labelled `assumed`. Nothing is called measured or validated.
- **Tests.** `PY -m pytest -q -p no:cacheprovider px2_twin/sims/bolt tests/test_drift.py tests/test_line_endings.py` in the clone: exit 0, all passed (153 tests; the log `aud05r3\pytest.txt` shows the progress lines only).
- **Commit identity.** `git log 77ca633f..HEAD --format='%ae %ce'` shows only `px2-winder@users.noreply.github.com` (BAL-05 and merges) and `px2-msi@users.noreply.github.com` (ops-helper commits from `origin/main`). No personal address in the diff.

## Not checked, and why

- **Which slack-string bound is physical.** I did not model the cord's mass or its z while slack. Doing that is the builder's job (F1). My `slack0` variant is a bound, not the answer.
- **The `slack0` variant through the second pass (§3 drag rows), the preload tables, §3d and the EA band.** Not run, because the verdict is rework on F1 regardless.
- **Full suite.** Not run, per the auditor protocol. The builder reports one known failure waiting on CORE-37 (`test_cad_inputs_cover_the_cad_files_sims_name`). I did not check whether CORE-37 has reached `origin/main` since.
- **BAL-08's current audit state** (O1 of audits #1 and #2, merge order). Not checked.
- **BoltGuide mesh, read independently:** not done. I relied on BAL-08's readers, as audits #1 and #2 did.
- **The BoltSpring nose** (z 30.20 over x −172.4 to −169.9) as a contact for a lifted shaft, **the square rear step as a contact, yaw, the NutV2 under the tang:** out of the builder's stated scope and unchanged.
- **SolidWorks:** not opened (BAL lane, exports only). **No renders:** this is a 2D pitch model, checked numerically.

## Out of scope (does not change the verdict)

- **O1, for SUP (carried).** Merge BAL-05 only with or after BAL-08's resolution and CORE-37's `bolt` entry in `CAD_INPUTS`.
- **O2.** BAL-03's slack windows (Tp = 0 for 7 mm right after the snap and again around 12–15 mm) are a feature of the merged BAL-03 model. If the twin's viewer shows the string at the nock, it should show the slack. BAL lane to note it for BAL-03's owner.
- **O3.** This is the third rework, so the task parks. The fix is narrow: one explicit assumption and one more column. The walls-cut proposal and the B250 recommendation stand. Whoever picks it up should start from `aud05r3\slackreset.py`.
