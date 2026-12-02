# BAL-08 Bolt design at 154, 250 and ~400 gr, nock for the 3 mm groove
Branch `task/BAL-08`, third rework, after audit BAL-08.3 and Gabriel's one authorised unpark (SUP-1796167662) (base e99c1ba; first submission 8 commits, rework 1 818e317 / b87d07b / 668114d, rework 2 up to b8d3d63, merge of origin/main 122f959, rework 3 on top), 2026-12-02, WINDER, lane BAL. Fourth session.

## Answers to audit BAL-08.3

| # | finding | answer | where |
|---|---|---|---|
| F6 | Forces, moments and hold-downs at string EA 300 kN only; "the bolt never sees 600 N" false at the top of the doc's own EA band (B400 754 N at 600 kN) | **Fixed, in the direction Gabriel gave.** New `docs/ballistics/bolt_bal03_ea_sweep.py` / `.txt`: BAL-03 (merged) at this nock, EA **150 / 300 / 600 kN × ζ 0.02 / 0.05 / 0.2 × 3 masses** (27 runs; ζ was the auditor's "not checked" item). It reproduces the auditor's figures exactly (ζ 0.05: snap 193/298/434, 263/400/580, 349/524/754 N; Ø5 largest 178/199/247, 176/228/330, 199/299/430 N·mm; hold 2.5/3.3/4.7 N at 600 kN). **Converged** at 600 kN, dt 0.5 / 0.25 / 0.125 µs: snap force within 0.1 N, Ø5 moment within 0.1 N·mm (ζ 0.02 and 0.05). Doc §3 now gives every force, Ø5/6/7 moment and hold-down with EA beside it; §5 is rewritten: "never sees 600 N" is withdrawn and replaced by "under 600 N at EA 300 kN (largest 571 N over ζ); B400 754 N at 600 kN, ζ 0.05; **819 N** at the band's worst point (600 kN, ζ 0.02)". **600 N is kept as a reference column and said plainly not to envelope the bolt; margins are restated against the band's largest force per mass (713 / 766 / 819 N).** New in the band corners: **B154 constant-load Euler 0.95 ×** (713 N at 600 kN, ζ 0.2, the model's dashpot step at take-up; falling-load case 1.80 ×); **B400 steel tang 1.14 ×** at Kt 2 (154 MPa nominal). **Ø5 stays**: smallest largest moment at all 27 points, smallest lead B154 150 kN ζ 0.05, 178 against 207 N·mm. A new test checks the file's 600 kN B400 row against BAL-03 and Ø5 < Ø6 < Ø7 on every row. | doc §0, §3, §5, §6.3, §7, §8; `bolts_v1.json` shaft.source |
| O7 | BAL-03 labelled "not merged, not audited" after it merged | Relabelled everywhere (doc, study header and its output line, the two `bolt_bal03_*` docstrings, `bolts_v1.json`, this report). BAL-03 is the second model on the §0 / Result table (already there, now labelled merged). The 65 % placeholder: both models now give numbers and are merged; replacing it in the North Star is not this lane's file and is left to SUP / Gabriel. | doc §0 |
| O8 | Ø6 guide phase gave only the nose-down value | The nose-up −16 / −76 / −158 N·mm at the 0.99 mm boundary is in the §3 table. | doc §3 |
| O9 | B154 guide-phase peak converged in draw step | Noted; nothing to change. | |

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

The plugin `bolt` (`px2_twin/sims/bolt/`) and `docs/ballistics/bolt.md` are as in the first submission, plus the above. Rework 3 changes no geometry, no launch row and no check: it adds the force, moment and margin figures over the string EA and ζ band. The three bolts, their launch rows and the nock geometry are unchanged. Launch is from BAL-02's energy balance as merged, on STR-11's build-string energy **19.567 J at 1.00 % strain** (E 35, EA 300 kN, ζ 0.05):

| | B154 7075-T6 | B250 Ti-6Al-4V | B400 carbon steel |
|---|---|---|---|
| length / mass (assumed) | 196.5 mm, 9.979 g = 154.0 gr | 201.9 mm, 16.202 g = 250.0 gr | 183.8 mm, 25.920 g = 400.0 gr |
| bolt speed (simulated) | 57.57 m/s (188.9 fps) | 47.35 m/s (155.3 fps) | 38.16 m/s (125.2 fps) |
| energy at the bolt (simulated, 1.00 % build) | 16.54 J | 18.16 J | 18.88 J |
| efficiency (simulated; EA 150–600 kN) | 0.845 (0.808–0.902) | 0.928 (0.876–0.952) | 0.965 (0.944–0.974) |
| at 0.77 %, this limb scaled by ε² (11.60 J stored, assumed) | 9.81 J | 10.77 J | 11.19 J |
| left in bow at exit / string peak per half | 2.86 J / 1151 N | 1.30 J / 707 N | 0.61 J / 425 N |
| 65 % placeholder (assumed) | 12.72 J, 50.5 m/s | 12.72 J, 39.6 m/s | 12.72 J, 31.3 m/s |
| BAL-03 at this nock, second model (simulated; merged 63c71c9, audit BAL-03.3 pass), EA 300 kN | 58.40 m/s, 17.02 J, 0.870 | 47.44, 18.23, 0.931 | 38.04, 18.76, 0.959 |
| BAL-03 bolt speed at EA 150 / 600 kN (ζ 0.05) | 56.17 / 59.79 m/s | 46.44 / 47.94 m/s | 37.67 / 38.20 m/s |
| peak force on the bolt, BAL-03, ζ 0.05, at the snap: EA 150 / **300** / 600 kN | 193 / **298** / 434 N | 263 / **400** / 580 N | 349 / **524** / 754 N |
| same, over the guide: EA 150 / **300** / 600 kN | 216 / **241** / 259 N | 213 / **254** / 370 N | 268 / **354** / 512 N |
| largest force over EA 150–600 kN × ζ 0.02–0.2 | 713 N | 766 N | 819 N |
| largest pitching moment, Ø5, walls as drawn, ζ 0.05: EA 150 / **300** / 600 kN | 178 / **199** / 247 N·mm | 176 / **228** / 330 N·mm | 199 / **299** / 430 N·mm |
| same, worst over the band | 406 N·mm | 436 N·mm | 568 N·mm |
| hold-down at mid-length, ζ 0.05: EA 150 / **300** / 600 kN; band worst | 1.8 / **2.0** / 2.5; 4.1 N | 1.7 / **2.3** / 3.3; 4.3 N | 2.2 / **3.3** / 4.7; 6.2 N |
| constant-load Euler (681 / 1019 / 2258 N) against EA 300 kN / band worst | 2.29 / **0.95 ×** (falling load 1.80 ×) | 2.55 / 1.33 × | 4.31 / 2.76 × |
| tang root at Kt 2 against yield: EA 300 kN / band worst | 4.6 / 1.9 × | 5.9 / 3.1 × | 1.80 / **1.14 ×** |

Reading, as advice: **B250**. Gabriel picks. B250 also keeps margin at every point of the string band; B154's shaft and B400's steel tang root are thin at the stiff end (table).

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
| 3 | per mass: speed, energy at the bolt and efficiency from the energy balance (and BAL-03 when merged), labelled; one table | PASS | Table above, unchanged rows (`-k launch_rows_are_shot_energy_unchanged`). BAL-03 is merged (63c71c9, audit BAL-03.3 pass) and is on the same table as the second model, labelled simulated, with its speeds at EA 150 / 300 / 600 kN. | `docs/ballistics/bolt_bal03_crosscheck.txt`, `bolt_bal03_ea_sweep.txt` |
| 4 | no threshold or test edited; full suite green | PASS on "no threshold or test edited". The CORE-37 blocker is closed: origin/main (with CORE-37, merge 15bfa3d) is merged into this branch (e03d76e) and `test_cad_inputs_cover_the_cad_files_sims_name` passes. Per the CPU rule the full suite is left to `merge-audited`; the package, validation, drift and line-ending tests pass (180 tests, rc 0). See Tests. | Rework 3 adds one test (`test_ea_sweep_file_and_the_diameter_pick`) and edits no existing test or check. Earlier rounds: No threshold or check limit changed. In my own package's tests (new on this branch, unmerged), the assertions on the wrong spring read (`nose_bottom_z > 30`, gap > 2.0, 3 findings) are replaced by the corrected values (hump 28.21 ± 0.05, gap 0.6 to 0.8, 4 findings). New assertions were added for F1, F3 and F4, and one new mutation (a 2 mm tall tang fails `bolt_string_on_tang` only over the stroke). `bolt_string_on_tang` was widened from the latch to the whole stroke, which makes it stricter. | `git diff b694469 -- px2_twin/sims/bolt/test_sim.py` |
| 5 | SUP 11:10: nock width and its y designed, labelled assumed, with the 3 mm groove and the string seat (STR-15) as constraints | PASS, with a note | As in the first submission: width 2.5, y 0.000, kink 0.585 equivalent, all `assumed`, in `bolts_v1.json`. STR-15 is not started; the nock's rear face follows the preset's latched x at run time. | study §1, §2 |
| 6 | SUP 03:05: once CORE-37 is merged, merge origin/main, run px2_twin/sims/bolt and tests/test_validation.py, resubmit; no other change | PASS | origin/main at bd3f32e (contains CORE-37 15bfa3d) merged in e03d76e; 180 passed, 0 failed. No file under the bolt package, docs or results changed in this round; only this report. | `python -m pytest -q px2_twin/sims/bolt tests/test_validation.py tests/test_drift.py tests/test_line_endings.py` |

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
| design load on the bolt | 600 N (nut overload), now a reference column only; the bolt's case is the band's largest force per mass, 713 / 766 / 819 N | assumed (600 N); simulated (band) | North Star §4; `bolt_bal03_ea_sweep.txt` |
| string EA / ζ for the bolt forces | 300 kN (band 150–600) / 0.05 (swept 0.02, 0.05, 0.2) | assumed | BAL-02 `shot_energy.md` §1 item 4 |
| moment forces | BAL-03's force history at this nock, m·dv/dt in contact: 298 / 400 / 524 N at the snap, 241 / 254 / 354 N over the guide at EA 300 kN, ζ 0.05; all 27 band points in the sweep file | simulated (BAL-03 merged, audited) | `bolt_bal03_moment.txt`, `bolt_bal03_ea_sweep.txt` |
| hand formulas | Euler, tang stress with Kt 1.5–2 | assumed | handbook; numbers, not checks |

## Alternatives considered

| question | options (key numbers) | pick |
|---|---|---|
| shaft OD (re-argued, F1, F5, F6) | largest pitching moment, B154 / B250 / B400, the larger of the snap envelope and BAL-03's guide-phase history, EA 300 kN, ζ 0.05: 4: tang in the floor, Euler 274 N · **5: 199 / 228 / 299 N·mm** (guide phase 199 / 208 / 291) · 6: 319 / 428 / 561 · 7: 468 / 628 / 823, and 1.82 mm into the spring, −0.44 on the CAD pose. EA 150 kN: 5: 178 / 176 / 199 · 6: 207 / 281 / 374 · 7: 304 / 413 / 549. EA 600 kN: 5: 247 / 330 / 430 · 6: 465 / 620 / 806 · 7: 682 / 910 / 1183. Ø5 smallest at all 27 EA × ζ points | 5 |
| bolt design load (F6) | (a) keep 600 N as the envelope: false for all three at the band's stiff end · (b) margins against the band's largest force per mass, 600 N as a reference column | b |
| BoltSpring vs string (O2) | walls drawn: no window for the Ø5 tang (27.52 < string top 27.85); Ø6 or a full Ø5 section gives 0.17, Ø7 0.67 · **walls cut: 0.63 for the Ø5 tang** | walls cut (proposal via SUP; not this lane's part) |
| tang width / end / length | unchanged from the first submission (doc §2) | 2.5, full round, 18 |
| material per mass | unchanged (doc §3) | 7075 / Ti / steel rods |

## What I did not do or check

- **No dynamic bolt model.** Pitch under the two-phase moment, whether the bolt lifts, buckling under a short impulse (B154 at 0.95 × constant-load Euler at one band corner), and how fast the string climbs onto the walls are BAL-05's.
- **ζ 0.2 snap.** At ζ 0.2 the snap peak sits at 0.00 mm of travel: the model's viscous term c·δ̇ steps up the instant the string comes taut. Whether a real cord's damping does this (viscous) or not (hysteretic) is unknown; I reported it, did not filter it, and did not extract its duration.
- **Walls-cut guide phase** was not swept over EA (only EA 300 kN; the snap governs there).
- **Euler for B154 at the corner** is a hand formula on assumed E; the carbon-tube variant (Euler 993 N) was not re-checked over the band beyond 993 / 713 = 1.39 ×.
- **The string's z** is static geometry. The cord is taken straight across the nock between its wall contacts. Its z under the spring is taken as its z at the nock. The slack phase is not modelled.
- **Wall-top edge breaks** not in the CAD would lower the string by up to their size. The mesh is a display tessellation.
- **`bolt_checks.py` / `bolt_checks.txt` were not rerun.** Their code and inputs are unchanged (they do not use `read_spring`). `bolt_bal03_crosscheck` was rerun on BAL-03 63c71c9 in this rework.
- **BAL-03's guide-phase force** (O5) is used as BAL-03 gives it. I did not audit BAL-03's contact model. The rigid energy balance and quasi-static figures bracket it (doc §3).
- **Hold-down lever.** It is half the bolt length, a stated convention, not a contact analysis of the bolt in the trough.
- **The 0.77 % energies are not simulated.** They are labelled `assumed`; STR-13 / STR-03 own them.
- **E 30 / 40, other strings, and the viewer** are not done, as before.
- **Speed.** The plugin now takes about 5 s on its own, against 0.5 s before (300 string stations over the guide mesh).

## For the next lane

- **BAL-05.**
  - The string's z at the nock per station is in `bolt.string_at_nock[*]` (stroke, axis z, z guide, band walls drawn / walls cut, binding point).
  - **Every figure depends on the assumed string EA; it is stated beside each.** The two-phase offsets and the moments are in doc §3. Ø5, B154 / B250 / B400, ζ 0.05:
    - Snap, nose-up, × 0.11–0.57: EA 150 kN 193 / 263 / 349 N, up to 110 / 150 / 199 N·mm; **EA 300 kN 298 / 400 / 524 N, up to 170 / 228 / 299 N·mm**; EA 600 kN 434 / 580 / 754 N, up to 247 / 330 / 430 N·mm.
    - Guide, nose-down, × up to 0.83: EA 150 kN 216 / 213 / 268 N, +178 / +176 / +192 N·mm; **EA 300 kN 241 / 254 / 354 N, +199 / +208 / +291 N·mm** at 114 / 10.5 / 11.7 mm; EA 600 kN 259 / 370 / 512 N, +214 / +303 / +420 N·mm.
    - Hold-down at mid-length, largest of the two phases: EA 150 kN 1.8 / 1.7 / 2.2 N; **EA 300 kN 2.0 / 2.3 / 3.3 N**; EA 600 kN 2.5 / 3.3 / 4.7 N. Worst over EA 150–600 × ζ 0.02–0.2: 4.1 / 4.3 / 6.2 N. Weight 0.10 / 0.16 / 0.25 N.
    - Bolt design force: the band's largest, 713 / 766 / 819 N, not 600 N (doc §5). Thin points at that force: B154 constant-load Euler 0.95 × (falling load 1.80 ×); B400 steel tang root 1.14 × at Kt 2.
    - The first rework's 107 N·mm and 1.2 N are withdrawn. At EA 300 and 600 kN the guide-phase peaks fall after the nock passes the spring (7.5 mm).
  - Per-station offsets: `docs/ballistics/bolt_string_offset_frozen_2026_11_29.csv`. Moments per OD and per mass: `bolt_bal03_moment.txt` (EA 300 kN), `bolt_bal03_ea_sweep.txt` (EA 150 / 300 / 600 kN × ζ 0.02 / 0.05 / 0.2).
  - The spring is over the bolt only for the first 7.5 mm.
  - Spring gap 0.68 at x −174.13; the string passes 0.35 under it.
  - Lateral play 1.068.
- **SUP / Gabriel.**
  - Walls cut or kept (SUP-1796141771).
  - Corrections to BAL-05's acceptance lines (SUP-1796141757).
  - Pick B154, B250 or B400.
- **BAL-12.** Unchanged: the nock width comes from DesignSpec.
- **BAL-03 / draw_force.** Nock kink 0.585, slack 2.245 mm per half, unchanged.
- **BAL-11 (string mass, limb modes).** The guide-phase force and the stiff-end snap (B400 754 to 819 N at 600 kN) are from a massless-string model; whether they survive string mass is yours.
- **CORE-37** (merged, 15bfa3d) registers this package's CAD inputs in `CAD_INPUTS`; it is merged into this branch.

## Tests

- **Rework 3, run on WINDER, 2026-12-02** (per lane.md CPU rule: own package + drift + line endings, no full suite): `python -m pytest -q -p no:cacheprovider px2_twin/sims/bolt tests/test_drift.py tests/test_line_endings.py tests/test_validation.py::test_cad_inputs_cover_the_cad_files_sims_name`. Bolt package **11 passed** (one new: `test_ea_sweep_file_and_the_diameter_pick`); `test_drift.py` and `test_line_endings.py` pass after the fix below. Log `C:/PX2work/run/BAL.scratch/tests_rw3.txt`.
- **Line endings (found here, fixed).** `test_no_cr_outside_legacy_list` failed on this branch after the merge of origin/main: `design.py`, `schema.py`, `sim.py` were committed with CRLF and `test_sim.py` was mixed. Converted to LF (byte change only; `git diff --ignore-cr-at-eol` on them is empty apart from the new test). The report was converted too. The test was not touched.
- **`tests/test_validation.py::test_cad_inputs_cover_the_cad_files_sims_name` now PASSES** (2026-12-02, after merging origin/main with CORE-37). Before that merge it failed: `bolt` reads CAD snapshots and exports but has no `CAD_INPUTS` entry in `px2_twin/core/validation.py` (not a BAL path). This is the known blocker SUP filed as **CORE-37** (request CORE-1796168982, from BAL); SUP's note says it strictly blocks BAL-08's merge. I did not edit the test or the core file. Once CORE-37 merges, the test passes with no change here.
- **Full suite** not rerun (lane.md: left to `merge-audited` on MSI). Last full run: audit #3 on b8d3d63, green (before origin/main brought the CAD_INPUTS and CR tests to this branch).
- **Reproduction.** `bolt_bal03_moment.py` rerun on merged BAL-03: byte-identical to `bolt_bal03_moment.txt`. Study rerun: identical except the relabelled BAL-03 header (`bolt_study_frozen_2026_11_29.txt`). `bolt_bal03_ea_sweep.py`: 167 s, one process.
