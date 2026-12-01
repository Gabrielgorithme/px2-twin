# BAL-08 Bolt design at 154, 250 and ~400 gr, nock for the 3 mm groove
Branch `task/BAL-08`, 8 commits on e99c1ba (the report commit last), 2026-12-01, WINDER, lane BAL, one session.

## Result

New plugin `bolt` (`px2_twin/sims/bolt/`: `bolts_v1.json` design data, `design.py`, `sim.py`, `schema.py`, `study.py`, `test_sim.py`; requires draw_force, latch_contact, shot_energy). New docs: `docs/ballistics/bolt.md`, the study tables `bolt_study_frozen_2026_11_29.txt`, and a cross-check on BAL-03's submitted model (`bolt_bal03_crosscheck.py` / `.txt`).

**The three bolts.** One drawing in three materials: a Ø5 solid rod, a flat-tang nock milled on it, a 10 mm cone point. Each length is set to its mass. Launch from BAL-02's energy balance as merged, on STR-11's build-string energy **19.567 J** (E 35, EA 300 kN, ζ 0.05):

| | B154 7075-T6 | B250 Ti-6Al-4V | B400 carbon steel |
|---|---|---|---|
| length / mass (assumed) | 196.5 mm, 9.979 g = 154.0 gr | 201.9 mm, 16.202 g = 250.0 gr | 183.8 mm, 25.920 g = 400.0 gr |
| bolt speed (simulated) | 57.57 m/s (188.9 fps) | 47.35 m/s (155.3 fps) | 38.16 m/s (125.2 fps) |
| energy at the bolt (simulated) | 16.54 J | 18.16 J | 18.88 J |
| efficiency (simulated; EA 150–600 kN) | 0.845 (0.808–0.902) | 0.928 (0.876–0.952) | 0.965 (0.944–0.974) |
| left in bow at exit / string peak per half | 2.86 J / 1151 N | 1.30 J / 707 N | 0.61 J / 425 N |
| 65 % placeholder (assumed) | 12.72 J, 50.5 m/s | 12.72 J, 39.6 m/s | 12.72 J, 31.3 m/s |
| BAL-03 at this nock (not merged; scratch run of its submitted code) | 58.38 m/s, 17.01 J, 0.869 | 47.43, 18.22, 0.931 | 38.04, 18.76, 0.959 |
| peak force on the bolt (same run) | 298 N | 400 N | 524 N |

Reading, as advice: **B250**. It recovers 1.62 of the 2.34 J between B154 and B400, and cuts the string peak by 39 %. Gabriel picks.

**The nock.** A flat tang, **2.5 thick × 4.0 tall × 18 long**, with a **full-round end R 1.25 in plan**, centred on **y 0.000**. At the latch its rear apex is at x −181.635, on the string, with its z band 23.50 to 27.50.

- **Fit in the 3.00 groove.** A clearance (sliding) fit: **0.25 per side nominal**, 0.20 at ±0.05 machining bands, 0.10 with the bolt axis 0.10 off centre. The BoltGuide trough locates the bolt; the groove does not.
- **Floor.** The tang bottom clears the groove floor by 0.28 mm.
- **Kink for the string models.** The round end bends the string as draw_force's sharp kink at **y 0.585**, not 1.25. It leaves 2.245 mm of slack per half at release, against 1.823 for a square end. BAL-03's model prices that difference at +0.007 / −0.008 / −0.039 J (154 / 250 / 400 gr); in return the cord's bend radius is 1.25 instead of 0.2.
- **Length.** 18, not the CAD log's 12. With 12 the string crosses the shaft end on `cad_baseline` (−0.24 mm) and on the CAD's drawn pose (−0.09). With 18 it clears every preset by at least 0.32, and the build by 2.92.

**Noticed and reported** (outside this lane; requests filed):

1. **The BoltSpring does not reach the bolt.** Its nose is at z 30.20; the tang top under it is 27.54, a gap of 2.66 mm. The spring height matches a Ø7 bolt (CAD-1796133400).
2. **The string rides on the BoltGuide walls.** The wall tops are 0.98 to 1.88 mm above the string's underside over the whole power stroke, a friction and wear interface that no model carries (CAD-1796133406).
3. **The string pushes 0.11 to 0.57 mm below the bolt axis.** That gives a nose-up moment, for BAL-05.
4. **The nock width now has two sources.** They are `bolts_v1.json` and the DesignSpec field the drift row and BAL-03 read (CORE-1796134722).

Plugin checks on all 7 presets: 5 PASS (fit, floor, string on tang, string clears shaft, masses) and 2 WARN (findings 1 and 2), no FAIL.

## Acceptance

| # | line | verdict | number | command |
|---|---|---|---|---|
| 1 | Gabriel: 154, 250, ~400 gr side by side; he picks; 65 % stays an assumed placeholder | PASS | Table above and doc §0. The 65 % appears only as a labelled `assumed` row. NORTH_STAR is not edited. | `python -m px2_twin.sims.bolt.study frozen_2026_11_29 out.txt` §3 |
| 2 | nock width designed as part of the bolt for the NutV2 3 mm groove, fit stated | PASS | 2.5 in 3.0: clearance fit, 0.25 / 0.20 / 0.10 per side (nominal / bands / plus position); floor 0.28 | `pytest px2_twin/sims/bolt/test_sim.py -k plugin_frozen`; check `bolt_nock_fits_groove` |
| 3 | per mass: speed, energy at the bolt and efficiency from the energy balance (and BAL-03 when merged), labelled; one table | PASS | Table above. Each row's `method` is closure. BAL-03 is not merged: its submitted numbers, and a scratch run of its submitted code at this nock, are on the table, labelled not merged and not audited. The rows equal `shot_energy.launch` called directly. | `-k launch_rows_are_shot_energy_unchanged`; `docs/ballistics/bolt_bal03_crosscheck.txt` |
| 4 | no threshold or test edited; full suite green | PASS: 430 passed, 0 failed, exit 0 | `git diff origin/main --stat` touches only new files under `px2_twin/sims/bolt/` and `docs/ballistics/`, plus this report. No existing test, threshold or check changed. | `python -m pytest -q` |
| 5 | SUP 11:10: nock width and its y designed, labelled assumed, with the 3 mm groove and the string seat (STR-15) as constraints; Gabriel can override | PASS, with a note | Width 2.5, centre y 0.000, kink y 0.585 equivalent (1.25 square), all `assumed`, in `bolts_v1.json` (a data edit overrides; it also changes the engine cache key, test `test_editing_the_bolt_file_changes_the_cache_key`). Constraints used: the 3.0 groove and its floor (CAD); the string where the nut holds it at the latch, x −183.135, z 24.928 (latch_contact), with the bearing line at −181.635 (STR-11) and the CAD sketch z 25.389. **Note:** STR-15 is not started. Its "string seat" C(−2.656, 18.669) (CAD-11) is the carriage hook seat, which sets the string at the rear stop, not on the nut. The nock's rear face is computed from the preset's latched x at run time, so if STR-15 or TRIG-14 move it, the nock follows. | study §1, §2 |

## Assumptions

| input | value | label | source |
|---|---|---|---|
| bolt geometry: Ø5 shaft, tang 2.5 × 4 × 18, R 1.25 end, 0.2 edge breaks, 10 mm cone, lengths | `bolts_v1.json` | assumed | BAL-08 design; tang thickness from CAD_CHANGES §10 |
| densities / E / yield | 7075 2.81 / 71.7 / 503; Ti-6Al-4V 4.43 / 113.8 / 880; carbon steel 7.85 / 205 / 350 | assumed | handbook |
| machining bands | groove ±0.05, tang ±0.05, bolt axis to groove ±0.10 | assumed | Genmitsu feature tolerance (AUDIT_STANDARD E) |
| string Ø3, string z at the latch | 24.928 (latch_contact) to 25.389 (CAD sketch) | simulated / CAD | latch_contact; snapshot |
| energy for the shot | 19.567 J above brace, E 35, applied on the frozen preset's draw_force path via `launch(e_shot_j=...)` (as BAL-02's energy cases; the balance is path-independent) | simulated, E assumed | STR-11 metrics `E_sweep.35.cad_today.nut_asbuilt.positions.latched` |
| masses of the bow, EA 300 kN (150–600), ζ 0.05, limb E 35 | as BAL-02 | assumed | BAL-01, BAL-02 |
| design load on the bolt | 600 N (nut overload) | assumed | North Star §4 |
| buckling and tang stress | hand formulas (Euler; 18.6 EI/L² for a load falling to zero; Kt 1.5–2 at the tang root) | assumed | handbook; shown as numbers, not checks |
| BAL-03 figures | at this nock and masses | simulated, not merged, not audited | scratch worktree of `task/BAL-03` (2c23975). BAL-03 went to rework during this session (audit BAL-03.1). Its F1 (the engine's start energy) and F2 (axle and cable loads without cam inertia) do not touch what is used here: the cross-check starts from 19.567 J, and only bolt speed, energy and the force on the bolt are taken |

## Alternatives considered

Full tables in doc §2, §3 and study §5 to §7.

| question | options (key numbers) | pick |
|---|---|---|
| tang width | 2.0: 0.35 worst-case clearance, bend R 1.00 · **2.5: 0.10, R 1.25** · 2.8: −0.05 worst case, floor −0.01 | 2.5 |
| end shape | square 0.2 break: slack 1.823, bend R 0.2 · R 0.5: 1.944, R 0.5 · **full round: 2.245, R 1.25**; BAL-03 run: ≤ 0.04 J between them | full round |
| tang length | 12: −0.24 on cad_baseline, −0.09 on the CAD pose · 15: 0.04 / 0.23 · **18: 0.32 / 0.55** · 20: 0.50 / 0.77 | 18 |
| shaft OD | 4: tang in the floor, Euler 274 N · **5: string 0.11–0.57 below axis** · 6: 0.61–1.07 · 7: 1.11–1.57, fails the CAD pose | 5 |
| material per mass | 154: **7075 rod** / carbon tube + steel point (FOC 26 %, bonded) · 250: **Ti rod** / 7075 + 63 mm steel nose · 400: **steel rod** / brass (Euler 1247 against 2258 N) | as bold |

## What I did not do or check

- **No dynamic bolt model here.** The peak force on the bolt (298 / 400 / 524 N) comes from BAL-03's submitted code, which is not merged. Bolt flex, buckling and stability are BAL-05's; the hand formulas are not checks.
- **Flight.** No fletching and no flight stability. The solid rods balance at the middle (FOC +0.5 %).
- **String path.** The string-to-shaft clearance uses draw_force's cam tangent points on its default kink. The string during the slack phase after release is not straight and is not checked.
- **Nut rotation.** Checked by direction only, not by swept volume: it turns top forward and the floor drops away.
- **Roll of the flat tang in the groove.** About 7° allowed; set by hand when loading.
- **Friction of the string on the BoltGuide.** Not computed: finding 2, BAL-05.
- **E 30 / 40 and other strings.** Not rerun for the bolts; doc §4 cites BAL-02.
- **Viewer.** No viewer panel for the bolt. The viewer was not opened.
- **Checked against current main.** `origin/main` moved 77 commits during the session (latch_contact changed, TRIG-11). The plugin, copied onto a scratch worktree of `origin/main` 53f6ffc and run through the engine on the frozen preset, gives identical results: x_r −181.635, kink 0.5852, clearance 2.919, 57.568 / 47.346 / 38.163 m/s, the same 5 PASS and 2 WARN. The branch was not merged with main; all its files are new.
- **Scratch left in place.** Detached worktrees of `task/BAL-03` and `origin/main` remain at `C:\PX2work\run\BAL.scratch\BAL-08\bal03` and `\mainck` (scratch, not committed); they were not deleted, per the no-delete rule.

## For the next lane

- **BAL-03 (next rework) and draw_force callers.** Use the nock kink `bolt.nock.kink_y_equivalent_B` = 0.585 for this nock; 1.25 is the square end. The slack at release is 2.245 mm per half (geometric; BAL-03's own value is 2.251). The bolt masses are in `bolt.rows[*].mass_g`.
- **BAL-04.** String peaks per mass (closure): 1151 / 707 / 425 N per half.
- **BAL-05.** Extend this package (same plugin name `bolt`, owned outputs). Inputs:
  - peak force on the bolt 298 / 400 / 524 N, about 0.15 ms after the string comes taut;
  - Euler against that peak, 2.3 / 2.5 / 4.3 ×;
  - the string meets the nock 0.11–0.57 mm below the axis, and the trough rises 0.174°;
  - the string rides on the guide walls (0.98–1.88 mm overlap);
  - the BoltSpring gap;
  - the trough's front 10 mm sits 0.055 above its line.
- **CAD.**
  - CAD-1796133400: the BoltSpring's design intent, or the bolt diameter.
  - CAD-1796133406: the guide walls against the string.
  - If Gabriel picks a bolt, the CAD can model it from `bolts_v1.json`: tang 2.5 × 4 × 18 at y 0, rear face x −181.635, axis z 25.50 at the nock.
- **CORE-1796134722.** One source for the nock width (the drift row reads the DesignSpec field).
- **Gabriel.** Pick B154, B250 or B400. Say whether the bolt is Ø5 (this design) or Ø7 (what the BoltSpring and trough suggest).

## Tests

- **Own package.** `python -m pytest -q px2_twin/sims/bolt/test_sim.py`: 8 passed, 13 s. They cover the masses, CAD reads, path limits, clearance signs, the plugin on frozen, the rows against `launch`, three mutations (fit, floor and string–shaft each FAIL when broken) and the cache key.
- **Full suite.** `python -m pytest -q` from the repository root on WINDER, commit 0925ce0 (the last code commit; the later ones change docs and this report only): **430 passed, 0 failed, 0 errors, exit 0**, 15:18:31 to 15:38:07 (19.6 min). Warnings only: the starlette/httpx deprecation, and scipy quad roundoff in the draw_force section tests. Output in `C:\PX2work\run\BAL.scratch\BAL-08\full_suite3.txt`.
- **Earlier runs.** Two were stopped by their PID because the code under test had changed (cache key, tang length). They were slow, 51 to 64 tests in about 16 min, while my own study and cross-check runs shared the PC with other lanes; no event was logged for that.
