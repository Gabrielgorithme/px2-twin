# SHOT-REGISTRY-REAUDIT: bolt and shot_dynamics re-audited; every change explained, the bolt's nose lift restated

## Result (session 2, 2026-12-22)
Status: ready. Session 1 parked on one unreported number; the coordinator accepted it on 12-22 (option a). No new study.

- **Nose lift in the guide: 0.363 mm worst case** (B154, slack bound "hold"; was 0.266), exit angle +0.68 deg (was +0.50).
  Simulated. BOLT-VANES and BOLT-NOCK caused it (shorter rod, fletch at the back). No limit exists for either; the effect
  on accuracy is unknown, and paper-tune shots will show it.
- **Superseded: BOLT-G's 0.239 / 0.130 mm** (B250, hold / rest; `docs/established/BOLT-G.md`). B250 is now 0.289 / 0.162 mm.
- **Wall left at the worst instant: 1.78 (CAD) - 0.363 = 1.42 mm**, above the 1.35 mm that BOLT-G's check, as applied by
  BOLTGUIDE-WALLS, needs to stop the bolt rolling out: **margin 0.07 mm**. This is a subtraction. That static check was
  not re-run with the bolt lifted.
- **Speed, energy, peak loads: every move is explained and already reported.** On the same upstream sims, today's
  shot_dynamics equals the audited code bit for bit on the frozen build and p2_pick (one added field, `v_nock_mps`).
  On p2_sized only the cord radii (STR-SEAT, STR-MODEL) and the limb frame (LIMB-TWIN) move the shot.
- **Bolt energy, read back (ledger #31):** 12.6 J at 190 gr on p2_sized (limb E 35), 1.65 J over the 11 J limit.
- **Register:** `data/validation.json` names this task first for both sims; both read `audited`. The chain stays closed on
  draw_force, latch_contact, stow_kinematics (not in this task). No sim code or test changed.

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

| nose lift mm, mu 0.2, hold / rest | before (BOLT-G) | after | half step |
|---|---|---|---|
| B154 | 0.266 / 0.143 | 0.363 / 0.202 | 0.363 / 0.202 |
| B250 | 0.239 / 0.130 | 0.289 / 0.162 | 0.289 / 0.162 |
| B400 | 0.305 / 0.174 | 0.343 / 0.199 | 0.343 / 0.199 |

B250 split, all on today's code: BAL-05's bare rod 0.239, BOLT-VANES' rod 0.297 (a little under 250 gr here), today's 0.289. With today's rod and no
vanes, 0.274: the shorter rod does most of it.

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
- 2026-12-22 Decided (coordinator): the nose lift is accepted as it is; alternative, study a fix; why: a small quirk that
  follows from the vanes Gabriel approved, with no limit on lift or exit angle. Picture: `docs/cards/SHOT-REGISTRY-REAUDIT_nose_lift.png`.

## Next steps
None. The orchestrator writes `ops/audits/SHOT-REGISTRY-REAUDIT.1.md`, which `test_real_registry_names_passed_audits` needs.
Scripts and outputs of session 1 (not in git): `C:/PX2work/wt2/w2/scratch/srr/` (`cmp.py`, `lift.py`, `ring.py`,
`register.py`, `guide_new.txt`).
