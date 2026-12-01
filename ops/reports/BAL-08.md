# BAL-08 Bolt design at 154, 250 and ~400 gr, nock for the 3 mm groove
Branch `task/BAL-08`, second rework, after audit BAL-08.2 (base e99c1ba; first submission 8 commits, rework 1 818e317 / b87d07b / 668114d, merges of origin/main, rework 2 commits on top), 2026-12-01, WINDER, lane BAL. Third session.

## Answers to audit BAL-08.2

| # | finding | answer | where |
|---|---|---|---|
| F5 | The over-guide pitching moment used the stroke-mean force (129 N), not the force while the string rides the walls | **Fixed.** The force now comes from BAL-03's own history (m·dv/dt while the string is on the nock, BAL-03 at 63c71c9, rework 3), multiplied station by station by the plugin's offset. New script `docs/ballistics/bolt_bal03_moment.py`, its input `bolt_string_offset_frozen_2026_11_29.csv` (from `bolt_string_offset_dump.py`, the plugin's `string_at_nock`; a new test checks that the CSV is the plugin's output), and its output `bolt_bal03_moment.txt`. **Ø5, guide phase, nose-down: 199 / 208 / 291 N·mm** (B154 / B250 / B400) at 113.95 / 10.45 / 11.68 mm (241 / 254 / 354 N). These are the auditor's figures, reproduced exactly, and the same at 1 µs and 0.5 µs recording. **Snap, nose-up, envelope: 170 / 228 / 299.** For B154 the guide phase governs. **Ø5 still gives the smallest largest moment at every mass:** 199 / 228 / 299 against Ø6 319 / 428 / 561 and Ø7 468 / 628 / 823. For B400 it wins by 299 against 561 (Ø6), and its own two phases differ by only 3 % (299 / 291). "Wins by a factor of 3" is withdrawn. **Hold-down at mid-length:** nose-down 2.0 / 2.1 / 3.2 N; nose-up 1.7 / 2.3 / 3.3 N; weight 0.10 / 0.16 / 0.25 N. The BoltSpring covers none of the guide-phase peaks. The tang root is "conservative once": 354 N × 0.82 gives 79 MPa nominal. Corrected: doc §3 (two phases, moment table, hold-down, tang root), §5, §6.3, `bolts_v1.json` shaft.source, this report, decision log (superseding line). | doc §3, §5, §6 |
| O5 | BAL-03's separation and re-strike over the guide | Taken as BAL-03 gives it, and flagged in doc §3: if BAL-03's audit finds it to be a contact artefact, the guide phase falls towards the rigid energy balance (241 / 208 / 180 N·mm, auditor's run). The quasi-static bound is 366 N·mm. | doc §3 |
| O6 | B400 at 0.77 % "clears" 11 J by 0.19 J on an assumed figure | Now worded "sits at it (0.19 J over, inside that scaling's error)". | doc §0 |
| – | Found in passing | BAL-03 moved to 63c71c9 (rework 3). `bolt_bal03_crosscheck` was rerun on it: speeds move by up to 0.013 m/s and the peak forces stay at 298 / 400 / 524 N. The doc, study and crosscheck file were updated. The doc's "BAL-03 agrees within 2.6 % on efficiency" was wrong for 154 gr: it is 2.9 % (0.870 against 0.845), now stated. | doc §0, study §3 |

## Answers to audit BAL-08.1

| # | finding | answer | where |
|---|---|---|---|
| F1 | The string's z at the nock was taken at the latch only; over the guide the walls lift it 0.61 to 0.82 above the Ø5 axis | **Fixed.** New `GuideClearance` / `string_z_at_nock` in `design.py` find the lowest cord-centre z that clears the BoltGuide mesh along the wrap and the first 30 mm of the string, at 300 stations from the latch to brace (14 fine stations in the first 10 mm). Results reproduce the auditor's: lift-off at 0.99 mm of travel, crosses the Ø5 axis at 1.49 mm, **+0.62 at 4 mm, +0.82 to +0.83 from 7.5 mm to brace** (auditor: 0.61, 0.82). `bolt_string_on_tang` now runs latch to brace: margin **0.97** (auditor 0.97 to 0.98; 1.23 at the latch alone and with the walls cut). Both phases and the walls-cut case are given per OD (doc §3, study §6 and §7). The Ø5 reason is restated as the peak pitching moment, force × offset: **Ø5 299 N·mm** at the snap (524 N × 0.57), 107 over the guide; Ø6 561; Ø7 823. Ø5 stays, on the new reason (decision logged). Tang stress now uses the 0.83 offset: 135 MPa nominal at 600 N (auditor 134). `bolts_v1.json` shaft.source, finding 3 and doc §3 are corrected. | `sim.py` (stations, phases, check), `design.py`, doc §3 and §6.3, study §6 and §7; correction SUP-1796141757 |
| F2 | The BoltSpring was read at its lead-in lip | **Fixed.** `read_spring` now takes the lowest point of each x-section, every 0.25 mm from the nock to the front end. **Hump at z 28.20, x −174.13; gap 0.68** to the Ø5 tang (auditor 0.685); full Ø5 section 0.18; Ø7 4-tall tang −0.32; **Ø7 shaft −1.82**. The "drawn for Ø7" reading and the "bend 3 mm down" remedy are withdrawn. The check value, finding 1, doc §1 and §6 and the per-OD column are corrected. Added: O2, the string passes **0.35 mm** under the hump as the nock goes by (walls as drawn; 1.31 walls cut). With the walls as drawn there is no spring height that holds a Ø5 tang and clears the string; with the walls cut the window is 0.63 mm (doc §6.1 table). | `design.py read_spring`, `sim.py`, doc §6.1; correction SUP-1796141757 (CAD-1796133400 is closed into BAL-05, whose line quotes 2.66 and "0.16 clear") |
| F3 | "The trough locates the bolt" is false: 1.068 mm radial play | **Fixed.** The fit text now states it is for a level bolt, gives the radial play **1.068 mm**, and gives the roll angle at which the tang meets a groove wall: **13.5° / 10.8° / 5.4°** (nominal / bands / bands + position). The side load past that is about 0.06 N (B400 at 13.5°). New fields `lateral_play_mm`, `cant_groove_contact_deg`. The check `bolt_nock_fits_groove` is unchanged. | doc §2, `NockDesign.fit` |
| F4 | The joules are on a 1.00 %-strain build, over Gabriel's 0.77 % cap, with no caveat | **Fixed.** The strain, **1.000 % bending / 1.009 % with membrane**, is now in the energy basis string, in `E_shot_strain_pct`, in a plugin note and in doc §0. The 11 J sentence is qualified. Rough figures at 0.77 %, labelled `assumed` and multiplied by the simulated efficiencies: this limb scaled by ε² gives 11.60 J stored, **9.81 / 10.77 / 11.19 J** at the bolt, under 11 J for B154 and B250. The interview's 25 mm (15 to 18 J) and 30 mm (18 to 21 J) figures give 12.7 to 20.3 J. | doc §0, study §3 |
| O1 | Guide rear end is a square step | Recorded in doc §6.2, and sent to SUP for the walls question (SUP-1796141771). No CAD change from this lane. | |
| O2 | String under the spring hump | Computed in the plugin (`spring_string_clearance_mm`), finding 4, doc §6.1 | |
| O3 | The frozen-preset energy gate switches silently | The gate is kept as it was. When the frozen preset's own energy has moved, the basis string now starts with "WARNING" and a note says the STR-11 energy was not applied | `sim.py` |
| O4 | Flight | Unchanged, out of scope | |

## Result

The plugin `bolt` (`px2_twin/sims/bolt/`) and `docs/ballistics/bolt.md` are as in the first submission, plus the above. The three bolts, their launch rows and the nock geometry are unchanged. Launch is from BAL-02's energy balance as merged, on STR-11's build-string energy **19.567 J at 1.00 % strain** (E 35, EA 300 kN, ζ 0.05):

| | B154 7075-T6 | B250 Ti-6Al-4V | B400 carbon steel |
|---|---|---|---|
| length / mass (assumed) | 196.5 mm, 9.979 g = 154.0 gr | 201.9 mm, 16.202 g = 250.0 gr | 183.8 mm, 25.920 g = 400.0 gr |
| bolt speed (simulated) | 57.57 m/s (188.9 fps) | 47.35 m/s (155.3 fps) | 38.16 m/s (125.2 fps) |
| energy at the bolt (simulated, 1.00 % build) | 16.54 J | 18.16 J | 18.88 J |
| efficiency (simulated; EA 150–600 kN) | 0.845 (0.808–0.902) | 0.928 (0.876–0.952) | 0.965 (0.944–0.974) |
| at 0.77 %, this limb scaled by ε² (11.60 J stored, assumed) | 9.81 J | 10.77 J | 11.19 J |
| left in bow at exit / string peak per half | 2.86 J / 1151 N | 1.30 J / 707 N | 0.61 J / 425 N |
| 65 % placeholder (assumed) | 12.72 J, 50.5 m/s | 12.72 J, 39.6 m/s | 12.72 J, 31.3 m/s |
| BAL-03 at this nock (not merged; scratch run of its submitted code, 63c71c9) | 58.40 m/s, 17.02 J, 0.870 | 47.44, 18.23, 0.931 | 38.04, 18.76, 0.959 |
| peak force on the bolt (same run): at the snap / over the guide | 298 / 241 N | 400 / 254 N | 524 / 354 N |
| largest pitching moment, Ø5, walls as drawn (same run × plugin offset) | 199 N·mm (guide) | 228 N·mm (snap) | 299 N·mm (snap; guide 291) |

Reading, as advice: **B250**. Gabriel picks.

**Nock.** A flat tang, 2.5 × 4.0 × 18, with a full-round R 1.25 end, on y 0.000. Rear apex at x −181.635 at the latch.
- **Fit.** Clearance 0.25 / 0.20 / 0.10 per side for a level bolt. The bolt has 1.068 radial play in the trough; the groove takes the tang past 13.5° / 10.8° / 5.4° of roll.
- **Floor.** 0.28 mm.
- **String on the tang, latch to brace.** Margin 0.97 mm.

**Checks on frozen:** 5 PASS, 2 WARN (`bolt_spring_reaches_bolt` 0.68; `bolt_string_clears_guide`), no FAIL. **On all 7 presets** through `TwinEngine` (the auditor's `all_presets.py`, rerun on b87d07b): the same 5 PASS / 2 WARN on each.
- `bolt_string_on_tang` margin: 0.97 on six presets, 0.80 on `trigger_v3_candidate` (latch-limited there).
- Spring gap 0.676 to 0.679.
- Launch rows unchanged from the first submission.

**Noticed and reported** (findings in the plugin and doc §6):

1. **The BoltSpring hump is 0.68 mm above the Ø5 tang.** The string passes 0.35 mm under it. With the walls as drawn, no spring height both holds a Ø5 tang and clears the string.
2. **The string rides on the BoltGuide walls** from 0.99 mm of travel to brace. The guide's rear end is a square step.
3. **Where the string bears on the nock changes sign.** It is 0.11 to 0.57 below the axis at the latch, then up to 0.83 above from 1.5 mm (walls as drawn). With the walls cut it is below throughout.
4. **Cutting the walls (CAD-1796133406) resolves 1, 2 and 3 together.** Sent to SUP as one item for Gabriel (SUP-1796141771).

## Acceptance

| # | line | verdict | number | command |
|---|---|---|---|---|
| 1 | Gabriel: 154, 250, ~400 gr side by side; he picks; 65 % stays an assumed placeholder | PASS | Table above and doc §0. The 65 % appears only as a labelled `assumed` row. The strain of the energy case is now stated. | `python -m px2_twin.sims.bolt.study frozen_2026_11_29 out.txt` §3 |
| 2 | nock width designed as part of the bolt for the NutV2 3 mm groove, fit stated | PASS | 2.5 in 3.0: clearance 0.25 / 0.20 / 0.10 per side, level bolt. Lateral play 1.068; groove contact at 13.5 / 10.8 / 5.4° of roll. Floor 0.28. | `pytest px2_twin/sims/bolt/test_sim.py -k plugin_frozen`; study §2 |
| 3 | per mass: speed, energy at the bolt and efficiency from the energy balance (and BAL-03 when merged), labelled; one table | PASS | Table above, unchanged rows (`-k launch_rows_are_shot_energy_unchanged`). BAL-03 is not merged; its figures are labelled. | `docs/ballistics/bolt_bal03_crosscheck.txt` |
| 4 | no threshold or test edited; full suite green | PASS | No threshold or check limit changed. In my own package's tests (new on this branch, unmerged), the assertions on the wrong spring read (`nose_bottom_z > 30`, gap > 2.0, 3 findings) are replaced by the corrected values (hump 28.21 ± 0.05, gap 0.6 to 0.8, 4 findings). New assertions were added for F1, F3 and F4, and one new mutation (a 2 mm tall tang fails `bolt_string_on_tang` only over the stroke). `bolt_string_on_tang` was widened from the latch to the whole stroke, which makes it stricter. | `git diff b694469 -- px2_twin/sims/bolt/test_sim.py` |
| 5 | SUP 11:10: nock width and its y designed, labelled assumed, with the 3 mm groove and the string seat (STR-15) as constraints | PASS, with a note | As in the first submission: width 2.5, y 0.000, kink 0.585 equivalent, all `assumed`, in `bolts_v1.json`. STR-15 is not started; the nock's rear face follows the preset's latched x at run time. | study §1, §2 |

## Assumptions

| input | value | label | source |
|---|---|---|---|
| bolt geometry: Ø5 shaft, tang 2.5 × 4 × 18, R 1.25 end, 0.2 edge breaks, 10 mm cone, lengths | `bolts_v1.json` | assumed | BAL-08 design; tang thickness from CAD_CHANGES §10 |
| densities / E / yield | 7075 2.81 / 71.7 / 503; Ti-6Al-4V 4.43 / 113.8 / 880; carbon steel 7.85 / 205 / 350 | assumed | handbook |
| machining bands | groove ±0.05, tang ±0.05, trough centre to groove ±0.10 | assumed | Genmitsu feature tolerance (AUDIT_STANDARD E) |
| string z at the latch / after release | 24.928 (latch_contact) to 25.389 (CAD string plane); 25.389 once released, unless the guide lifts it | simulated / CAD | latch_contact; snapshot |
| string z over the guide | lowest cord-centre z clearing the BoltGuide display mesh; cord straight across the nock | CAD read + geometry | `GuideClearance` |
| BoltSpring | underside of the hidden part as exported (free shape, intent unknown) | CAD read | export 2026-11-30_v1 |
| energy for the shot | 19.567 J above brace at 1.000 % strain, E 35 | simulated, E assumed | STR-11 metrics |
| energies at 0.77 % | ε² scaling of this limb; interview figures 15–18 / 18–21 J | assumed, not simulated | doc §0 |
| masses of the bow, EA 300 kN (150–600), ζ 0.05 | as BAL-02 | assumed | BAL-01, BAL-02 |
| design load on the bolt | 600 N (nut overload) | assumed | North Star §4 |
| moment forces | BAL-03's force history at this nock: 298 / 400 / 524 N at the snap, 241 / 254 / 354 N over the guide | simulated, not merged, not audited | BAL-03 63c71c9 scratch run, `bolt_bal03_moment.txt` |
| hand formulas | Euler, tang stress with Kt 1.5–2 | assumed | handbook; numbers, not checks |

## Alternatives considered

| question | options (key numbers) | pick |
|---|---|---|
| shaft OD (re-argued, F1, F5) | largest pitching moment, B154 / B250 / B400, the larger of the snap envelope and BAL-03's guide-phase history: 4: tang in the floor, Euler 274 N · **5: 199 / 228 / 299 N·mm** (guide phase 199 / 208 / 291) · 6: 319 / 428 / 561 · 7: 468 / 628 / 823, and 1.82 mm into the spring, −0.44 on the CAD pose | 5 |
| BoltSpring vs string (O2) | walls drawn: no window for the Ø5 tang (27.52 < string top 27.85); Ø6 or a full Ø5 section gives 0.17, Ø7 0.67 · **walls cut: 0.63 for the Ø5 tang** | walls cut (proposal via SUP; not this lane's part) |
| tang width / end / length | unchanged from the first submission (doc §2) | 2.5, full round, 18 |
| material per mass | unchanged (doc §3) | 7075 / Ti / steel rods |

## What I did not do or check

- **No dynamic bolt model.** Pitch under the two-phase moment, whether the bolt lifts, and how fast the string climbs onto the walls are BAL-05's.
- **The string's z** is static geometry. The cord is taken straight across the nock between its wall contacts. Its z under the spring is taken as its z at the nock. The slack phase is not modelled.
- **Wall-top edge breaks** not in the CAD would lower the string by up to their size. The mesh is a display tessellation.
- **`bolt_checks.py` / `bolt_checks.txt` were not rerun.** Their code and inputs are unchanged (they do not use `read_spring`). `bolt_bal03_crosscheck` was rerun on BAL-03 63c71c9 in this rework.
- **BAL-03's guide-phase re-strike** (O5) is used as BAL-03 gives it. I did not audit BAL-03's contact model. The rigid energy balance and quasi-static figures bracket it (doc §3).
- **Hold-down lever.** It is half the bolt length, a stated convention, not a contact analysis of the bolt in the trough.
- **The 0.77 % energies are not simulated.** They are labelled `assumed`; STR-13 / STR-03 own them.
- **E 30 / 40, other strings, and the viewer** are not done, as before.
- **Speed.** The plugin now takes about 5 s on its own, against 0.5 s before (300 string stations over the guide mesh).

## For the next lane

- **BAL-05.**
  - The string's z at the nock per station is in `bolt.string_at_nock[*]` (stroke, axis z, z guide, band walls drawn / walls cut, binding point).
  - The two-phase offsets and the moments are in doc §3. Snap: 298 / 400 / 524 N × 0.11–0.57, nose-up, up to 170 / 228 / 299 N·mm. Over the guide: BAL-03's re-strike, 241 / 254 / 354 N × 0.82, nose-down, **199 / 208 / 291 N·mm** at 114 / 10.5 / 11.7 mm of travel. The first rework's 107 N·mm and 1.2 N are withdrawn.
  - Hold-down at mid-length: nose-down 2.0 / 2.1 / 3.2 N; nose-up 1.7 / 2.3 / 3.3 N; weight 0.10 / 0.16 / 0.25 N. The guide-phase peaks all fall after the nock passes the spring (7.5 mm).
  - Per-station offsets: `docs/ballistics/bolt_string_offset_frozen_2026_11_29.csv`. Moments per OD and per mass: `bolt_bal03_moment.txt`.
  - The spring is over the bolt only for the first 7.5 mm.
  - Spring gap 0.68 at x −174.13; the string passes 0.35 under it.
  - Lateral play 1.068.
- **SUP / Gabriel.**
  - Walls cut or kept (SUP-1796141771).
  - Corrections to BAL-05's acceptance lines (SUP-1796141757).
  - Pick B154, B250 or B400.
- **BAL-12.** Unchanged: the nock width comes from DesignSpec.
- **BAL-03 / draw_force.** Nock kink 0.585, slack 2.245 mm per half, unchanged.

## Tests

- **Own package.** `python -m pytest -q px2_twin/sims/bolt`: 10 passed. One new test, `test_offset_csv_is_the_plugins`: the CSV behind the moment table equals the plugin's `string_at_nock` within 1e-3 mm, and the offset over the guide is above 0.8.
- **Full suite.** `python -m pytest -q -p no:cacheprovider` on commit db6aacc (the later commit 9a6a72d changes only two sentences of bolt.md): **all passed**: dots only, no F or E, exit 0. It ran from 18:57 to 19:42 on WINDER, with other lanes sharing the CPU. Warnings only: the starlette/httpx deprecation, and scipy quad roundoff in `test_sections_ripped`. Log: `C:/PX2work/run/BAL.scratch/BAL-08/full_suite_rw2.txt`.
