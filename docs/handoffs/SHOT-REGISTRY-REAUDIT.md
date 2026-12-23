# SHOT-REGISTRY-REAUDIT: bolt and shot_dynamics re-audited; nose lift on the current guide 0.41 mm

## Result (session 3, 2026-12-22)
Status: ready. The coordinator accepted the nose lift number (12-22, option a), not a roll-out margin.

- **Nose lift on his current guide: 0.412 mm worst case** (B154, mu 0.2, slack bound "hold"), at the front end of the
  trough floor, x -12.81; exit angle +0.74 deg. Simulated, frozen build (not p2_sized; 190 gr not run). The auditor's
  own run gives 0.413.
- **Wall left beside the lifted bolt, two readings** (simulated lift taken off the CAD wall, 1.78 mm over x -20.14 to -18.21):
  - this task: **1.41 mm**, wall and lift both at x -20.1 (lift 0.368 there);
  - auditor: **about 1.37 mm**, the same full wall less the greatest lift, 0.413, which occurs at x -12.75, ahead of the wall.
  - On the end slopes either side of the full wall, less is left.
- **No roll-out margin is claimed.** BOLT-G's static check needs 1.35 mm and was not re-run with the bolt lifted and
  pitched; that is judged in BOLT-GUIDE-REAL.
- No limit exists for lift or exit angle. The accuracy effect is unknown; paper-tune shots will show it.
- **Superseded:** BOLT-G's 0.239 / 0.130 mm (B250, hold / rest) is now 0.330 / 0.195; this task's earlier 0.363 is withdrawn.
- **Speed, energy, peak loads: every move is explained and already reported** (tables below); 190 gr gives 12.6 J on
  p2_sized (limb E 35), 1.65 J over the 11 J limit (ledger #31).
- **Register:** `data/validation.json` names this task first for both sims. No sim code or test changed.

Auditor, first: the attribution table, then `git diff main -- data/validation.json`.

## Numbers (all simulated on assumed inputs)
"Before" = audited code (bolt a4eb67e2; shot_dynamics 116ff952 with its imported files), "after" = 5fe9677b, both on
today's draw_force, latch_contact and shot_energy.

| shot_dynamics, p2_sized | before | + cord radii | + limb frame = today |
|---|---|---|---|
| E_shot J | 15.41 | 15.45 | 15.45 |
| 154 gr m/s / J | 46.7 / 10.9 | 46.8 / 10.9 | 48.9 / 11.9 |
| 190 gr m/s / J | 43.6 / 11.7 | 43.6 / 11.7 | 45.3 / 12.6 |
| 250 gr m/s / J | 39.5 / 12.6 | 39.5 / 12.6 | 40.7 / 13.4 |
| 400 gr m/s / J | 32.7 / 13.8 | 32.7 / 13.9 | 33.3 / 14.4 |
| 190 gr peak Tp / Ts / axle N | 724 / 1681 / 2149 | 728 / 1690 / 2162 | 615 / 1349 / 1729 |
| dry fire at brace: m/s, Ts N | 107 / 1433 | 107 / 1471 | 116 / 1466 |

| other builds and outputs | before | after |
|---|---|---|
| shot_dynamics frozen, 154 / 250 / 400 gr m/s | 57.191 / 46.496 / 37.347 | identical (and as `docs/ballistics/shot_dynamics.md`) |
| shot_dynamics p2_pick, 190 gr | 46.3 m/s, 13.2 J, Ts 1123 N | identical |
| bolt frozen, 154 / 250 / 400 gr J | 16.54 / 18.16 / 18.87 | 16.54 / 18.16 / 18.88 |
| bolt p2_sized, 154 / 250 / 400 gr J | 11.93 / 13.12 / 14.32 | 12.84 / 13.88 / 14.64 (limb frame) |
| bolt tang stress / 7075 yield MPa | 134 / 503 (u 0.27) | 134 / 460 (u 0.29) |
| guide floor force peak N | 5.76 | 5.52 |
| 190 gr ring-down, p2_sized (before = E37-SWITCH's ringdown) | settled 108 ms | identical samples |
| dry fire past brace, p2_sized, EA 222.5: Tp / Ts N (before = E37-SWITCH's ringdown; the audited commit had none) | 1244 / 2717, table edge at 6.84 ms | 1418 / 2906, settled 169 ms (= `ring.json`) |

Nose lift, all with today's code, frozen build, mu 0.2, hold / rest. "Current guide": trough floor 23.614 + 0.003196 x (CAD-E
read-back), x -171.14 to -12.81, wall top from the STEP of the present file (SHA-256 4c4dbd6b..., the hash of his CAD on 12-22).

| Bolt | 11-30 guide, BOLT-G's bolts (then) | current guide, BOLT-G's bolts | current guide, today's bolts | exit deg |
|---|---|---|---|---|
| B154 lift mm at x -12.81 | 0.266 / 0.143 | 0.304 / 0.174 | **0.412 / 0.243** | +0.74 / +0.42 |
| B250 | 0.239 / 0.130 | 0.273 / 0.158 | 0.330 / 0.195 | +0.58 / +0.32 |
| B400 | 0.305 / 0.174 | 0.348 / 0.210 | 0.391 / 0.239 | +0.67 / +0.38 |

| Today's bolts, current guide, hold / rest | B154 | B250 | B400 |
|---|---|---|---|
| lift mm at the cradle middle, x -19.18 | 0.374 / 0.222 | 0.300 / 0.179 | 0.356 / 0.219 |
| wall left at x -20.13, mm, at the worst instant (static check: 1.35) | **1.41** / 1.56 | 1.48 / 1.60 | 1.43 / 1.56 |
| cradle still at 1.35 mm or more, mm | 3.2 / 4.6 | 4.1 / 5.0 | 3.6 / 4.7 |

Half step gives the same to 0.001 mm; mu 0.1 to 0.3 moves B154 by 0.002 mm. Both the guide (longer, 0.06 mm higher) and the
bolts (shorter rod, fletch at the back) raise the lift. Not run on p2_sized. Peak floor force on the current guide: 5.71 N at
mu 0.2 (B154, rest); the 5.52 N above is on the 11-30 guide, which the bolt sim still reads.

## Every change since the audited commits
| Change | Files | Effect |
|---|---|---|
| BOLT-G a4f0eb56 | bolt guide_g, guide_g_study (new), rail, test_rail | `Spring.preload_N`, default 0: BAL-05 runs unchanged |
| BOLT-VANES d3ad7d8a | bolts_v1, design, rail, schema, sim, test_sim | same complete mass, speed within 0.01 m/s; static margin added; **nose lift up, not reported there** (table above) |
| BOLT-NOCK 6ce335e9 | bolts_v1, design, schema, sim, test_sim | groove, CAD fletch mass 0.749 g; energy within 0.002 J; drawn pose only |
| TWIN-REVIEW-FIX dd1e4380 | bolt sim, test_sim | two WARN rows on parts no longer in the CAD removed; numbers stay in the output |
| LIMB-TWIN cc2c28a7 | bolt sim, shot_dynamics build | tip bodies in draw_force's limb frame, crown_tpu only: table above, reported there |
| ALLOWABLE-7075 fdcb9ba5 | bolts_v1, test_rail | 7075 yield 503 -> 460 MPa: no shot output |
| BOLTGUIDE-WALLS f55ad1e7 | bolt guide_g | comment only |
| TWIN-CHK 5410dc95, c0a3f016 | shot schema, sim; carriage_statics sim; build_pick | `v_nock_mps` added; strain check rows; no shot output |
| STR-SEAT 36ff3114 | shot sim; cam_variants | `nut_kink_r`, default none. With STR-MODEL: +0.03 J start energy |
| TWIN-RING ad1c0bf0, 76dde24d | losses, ringdown (new), test | options off by default: BAL-03 and BAL-11 runs unchanged |
| DRY-PAST c97d412e | past_brace (new), test | past-brace dry fire only |
| STR-MODEL a0d559b6 | shot build, sim | `nock_kink_r`, default none: "+ cord radii" column |
| E37-SWITCH 8515a494 | ringdown | end time carried in ms: no number moves |
| BOLT-190 b37c353f | shot test_sim | 190 gr assertions added, none changed |
| DRYFIRE-EA-LOAD 821e3dd7, 6f129b73 | past_brace, test | poses on the build's own limb root: reported there |
| DRYFIRE-RING 7c94d6ae..26b00d66 | past_brace, ringdown, test | dry fire runs to rest; bolts identical |
| LIMB-CLEAN 05f27b7d | core/sections | comments only |
| TWIN-MEAS b750e274 | build_pick | limb E labelled measured, value unchanged |
| BAL-05 + BAL-11 merge | shot model | `s_min`, `keep_mask`; defaults give the same table |

## Decisions
- 2026-12-22 Decided: old and new code compared on the same upstream sims; alternative, old commits whole; why: only that
  isolates these files from draw_force's own changes.
- 2026-12-22 Decided: only changed files are credited to this task, unchanged files keep their audit (as SHOT-REAUDIT);
  TWIN-5, TWIN-6 and STR-03 leave the shot_dynamics list because none of their files is still as they audited it.
- 2026-12-22 Decided: `commit` is 5fe9677b, the main commit whose bytes were audited, since no sim file changes here. So
  `credited_by` names the spec, and a later full `validation seed` would drop this entry (it credits only changed files or
  board `audits_sims`).
- 2026-12-22 (coordinator): nose lift accepted at 0.363 mm, as a small quirk that follows from the vanes Gabriel approved, with no
  limit on lift or exit angle. Reopened by the audit; accepted again at 0.412 mm on the current guide (option a). This accepts
  the number, not the margin.
- 2026-12-22 (coordinator): both wall readings are given with where each is measured; the roll-out margin goes to BOLT-GUIDE-REAL.
- 2026-12-22 Decided: the question's picture moved to `_archive/SHOT-REGISTRY-REAUDIT/`; why: the question is answered and its
  title ("still just enough") claims the margin that is not accepted.

## Next steps
- BOLT-GUIDE-REAL: BOLT-G's roll-out check (`GuideProfile.lateral_escape`) with the bolt lifted and pitched on the current
  sloped cradle. Its spec is on the coordinator branch
  `coord/run4-resume-queue`, not yet on main (12-22).
- The orchestrator writes `ops/audits/SHOT-REGISTRY-REAUDIT.1.md`, which `test_real_registry_names_passed_audits` needs.
- Scripts (not in git): `C:/PX2work/wt2/w3/scratch/srr/lift2.py` and `lift2_frozen_2026_11_29.json` (nose lift),
  `C:/PX2work/wt2/w2/scratch/srr/` (session 1).
