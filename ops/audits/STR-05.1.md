# Audit STR-05 #1 — REWORK

Branch `task/STR-05`, commit `5dc3c92`, base `36a3885`, audited 2026-12-01 by AUD-M on MSI.
Scratch (scripts, source PDFs, extracted text): `C:\PX2work\run\AUD-M.scratch\str05\`.

The literature numbers are transcribed correctly and the calculator reproduces. The study is honest about its main gap. It is sent back because the limit is applied to the wrong place on the limb (the clamp edge), because the one acceptance check that says "in bending" is not met while flexural data are obtainable and point the unsafe way, and because two descriptions of the data are not true to the source.

## What it has to do (A.1, my words)

Give a strain number the string/limb optimisation can design to, for 10⁵ shots, for the real limb: a 5 mm pultruded E-glass strip of unknown resin, ripped from 25 to 20 mm (sawn edge), bent about its thin axis, held in a metal clamp at the root and a clamp at the tip. Each shot takes the surface strain from brace to full draw and back, with a hold at full draw while cocked, then an unloading transient. The number must hold where the limb is actually worst loaded, on both faces (tension and compression), and say how uncertain it is. It is literature, so `assumed`.

## Assumptions: mine vs the builder's

| Item | Mine, from primary sources | Builder | Difference |
|---|---|---|---|
| Strain demand | 0.135 % brace → 1.000 % full draw, R 0.135, `frozen_2026_11_29` (simulated, rerun) | same | none |
| Where the peak is | At s = 0, the rear edge of FrontLimbHolder (the clamp). M/M_max is 0.97 at 18 mm, 0.93 at 36 mm, 0.87 at 55 mm, 0.71 at 91 mm (simulated, `moment.py`) | "Only the outer fibres at one station reach the peak" | **Finding 1** |
| Clamp | HANDOFF fix #16 is "limb clamp fretting fix": fretting is a known open item at that station | not mentioned | **Finding 1** |
| Loading mode | Bending, thin axis, with 614 N axial compression per cam at full draw (simulated) | axial tension coupons applied to the bending face, called conservative | **Finding 2** |
| Axial strain | 614 N / (2 × 92 mm² × 35 GPa) = 0.0095 % | 0.0096 % | none |
| Material | UD pultruded strip, E assumed 35 GPa (30–40), resin unknown (HANDOFF §3.1) | same, resin unknown | none |
| Closest literature material | None matches: EE series is a [M/±45/0] blade skin at 27–29 GPa; aligned-strand is infused at V_f 64–68 %, about 48 GPa | EE called "the closest match to pultruded strips" | **Finding 3** |
| Hold at full draw | E-glass static fatigue, 3–4 %/decade for 0° material (SAND2002 §7) | 4 %/decade, not combined with cycling | none (stated as open) |
| Ripped edge | Sawn edge on a 20 mm strip | not mentioned | noted only: the MSU coupons are also cut-edge |

## Findings

| # | Finding | Numbers | Reproduce |
|---|---|---|---|
| 1 | **The peak strain is at the clamp edge, and the study never mentions the clamp.** The 1.000 % is not a mid-span value: it sits exactly where the limb leaves FrontLimbHolder, the station HANDOFF #16 already lists for fretting. The doc's argument for hidden margin ("only the outer fibres at one station reach the peak, so flexural life is plausibly longer") is wrong on the facts: a third of the free length is above 0.87 of the peak. The literature allowables are gauge-section failures of tabbed coupons and say nothing about a strip pinched by a metal edge at its peak-strain section. The proposed coupon jig is a three-point bend, which also has no clamp. Required: state where the peak is, say the limit applies to the free span only or carry a stated knock-down for the clamp edge (with a source, or labelled as an open unknown that governs), and make the jig a clamped cantilever with the real holder edge. If the clamp cannot be quantified, say plainly that the limit is an upper bound. | s_max = 0.0 of 182.0 mm; M/M_max 1.00 / 0.97 / 0.93 / 0.87 / 0.80 / 0.71 at s = 0 / 18 / 36 / 55 / 73 / 91 mm; axial −614 N per cam (simulated) | `python C:\PX2work\run\AUD-M.scratch\str05\moment.py` (uses the clone at `C:\PX2work\wt\AUD-M`) |
| 2 | **Acceptance 1 says "in bending"; no bending data is in the study, and it is marked PASS.** The report says no flexural source could be obtained after two failed fetches and that using axial data is "conservative". I obtained two flexural-fatigue sources on pultruded glass composites in one search, and the open-access one points the other way: in bending the compression face fails first (fibre microbuckling, then delamination) and the S-N curve is steeper than the axial tension curves the study relies on. The round bar with overwrap and the 40 % stiffness-drop criterion make it an imperfect match, so this does not give the limit. It does mean "conservative" is unproven and possibly wrong, and it is exactly the data the task asked for. Required: bring in flexural strain-life data (these two, Newaz 1985 on UD E-glass/epoxy at 48 % V_f in deflection-controlled bending, the constant-deflection pultruded polyester rod study, and Alajarmeh 2023), put the compression face on the same footing as the tension face, and re-derive the limit. If it still cannot be done, acceptance 1 is FAIL, not PASS with caveat. | Barcikowski et al., Materials 2021, 14(2):297, pultruded glass/epoxy Ø10 rod, four-point bending, R = 0.1: σ_max = 4692·N^−0.231 MPa, static 973 MPa. That gives 329 MPa at 10⁵ (34 % of static) and 193 MPa at 10⁶ (20 %) (assumed, literature; the two stresses are my arithmetic). The study's axial tension rows give 50 % at 10⁵ and 40 % at 10⁶ (b = 0.10). Liao, Schultheisz, Hunston, Int J Fatigue 21 (1999) 485: pultruded vinyl ester, UD roving plus mat, V_f 34 %, four-point bending at 85 / 65 / 45 / 30 % of flexural strength; dry run-out beyond 10⁷ only at 30 % | https://pmc.ncbi.nlm.nih.gov/articles/PMC7827852/ (Table 7, Table 4, §3 micrographs). https://tsapps.nist.gov/publication/get_pdf.cfm?pub_id=853705 then `pdftotext -layout`; my extract is `str05\nist.txt` lines 98–104, 138–143, 376–392 |
| 3 | **The EE series is described as something it is not.** The doc heads it "the closest match to pultruded strips" and says its low modulus "points to some off-axis content". The source gives the layup outright: [M/±45/0] blade skins, about 57–71 % 0°, 18–26 % ±45°, 11–17 % mat. The doc then argues (trends section) that "pultrusion has neither" fabrics nor stitching, which contradicts its own main dataset. The aligned-strand rows are given without their V_f (64–68 %) or implied modulus (582 MPa / 1.20 % = 48.5 GPa), so the reader cannot see that neither dataset sits in PX2's 30–40 GPa range. Eight of the eleven rows behind the headline 0.80 % are the EE material, each counted twice (two anchors). Required: state the layups and V_f from the sources, drop "closest match", and build the headline with one row per material. I checked that this does not move the number much: the median is 0.79 % (10⁶ anchor) or 0.84 % (static anchor) with seven rows, so this is a truthfulness fix, not a change of result. | EEAV 48 % [M/±45/0] 71 % 0° / 18 % ±45 / 11 % mat; EEAP 70 / 19 / 11; EEC 65 / 20 / 15; one row 57 / 26 / 17. AS laminates: "Fiber contents are about 64-68% by volume" | `grep -n "EEAV 48\|EEAP 49\|EEC 49\|57%" str05\sand97.txt` (lines 4242–4250); `sed -n 259,262p str05\aiaa2012.txt` |
| 4 | **The lives quoted at 1.0 % and 1.2 % are longer than the coupons in the cited report.** The doc uses the published fit constants with two anchors. The same report's appendix lists the EEAP coupons, with measured initial strain. At about 1.0 % they lasted a third to a tenth of what the doc states for EEAP, and less than the lower end of the doc's whole band. The doc also says the sources give "mean curves only"; the raw coupon tables are in the appendix and give the scatter directly. This strengthens the study's conclusion (1.0 % has no margin for such material) but the numbers in the answer table are off on the unsafe side. Required: use the raw coupon rows for the EE materials, or show them next to the fit. | EEAP, R = 0.1, 276 MPa, initial strain 0.90 / 1.04 / 1.03 %: 9 912 / 17 575 / 15 403 cycles (geometric mean 1.39·10⁴). Doc, EEAP at 1.0 %: 4.9·10⁴ to 1.39·10⁵; whole band 1.9·10⁴ to 2.9·10⁵. At 345 MPa, 1.15–1.24 %: 1 958 / 890 / 573 cycles; doc band at 1.2 %: 1.4·10³ to 3.5·10⁴. At 207 MPa, 0.73–0.74 %: 1.60·10⁶ / 2.48·10⁶. Log-linear between the two lower levels gives ε(10⁵) ≈ 0.89 % against the doc's 0.94–1.03 % for EEAP (assumed, literature; interpolation mine) | `sed -n 5183,5210p str05\sand97.txt` (rows 2800–2807); doc values from `python docs/strings/fatigue_calc.py` |

## Checked and fine

- `python docs/strings/fatigue_calc.py --twin` reproduces every number in the doc and the report.
- Source transcription, against the originals I downloaded: SAND97-3002 pultruded EE table (V_f, b, 10⁶ strains, UTS/UCS, static strains, E) matches; AIAA 2012 Table 7(a) AS rows (1369 / 1340 / 1382 MPa, B −0.072 / −0.088 / −0.123, 1.20 / 1.23 / 0.79 %) match; SAND2002-0771 Miner sum 0.1, 4 %/decade for 0° material and up to 9 % with ±45°, Table 18 slopes 4.6–7.4 %/decade match.
- Arithmetic: 10⁵ values, medians, the 0.70–1.23 % range, hold-time knock-downs (−14 % at 1 h, −20 % at 1 day), jig deflections (7.5 and 9.0 mm).
- Twin demand: 0.135 → 1.000 %, R 0.135; axle force 618 N per cam; axial strain about 0.0096 %, negligible.
- The factor 10 on life is presented as Claude's choice and labelled `assumed`. Miner 0.1 is a spectrum-loading recommendation, so it is a judgement, not a derivation; the doc says so.
- Provenance labels: material numbers `assumed (literature)`, twin demand `simulated`, nothing called validated.
- Gaming (F): the diff touches no test, threshold, check or tolerance. No limit was changed; the conflict with the 1.0 % default was filed to CORE (`ops/requests/CORE-1796077285.md`) and the ringing amplitude to BAL (`BAL-1796077288.md`).
- Commit identities: all six commits are `px2-winder@users.noreply.github.com`, author and committer.
- Old wip note moved to `ops/reports/_archive/`, not deleted. All files are in STR-owned paths or the report folder.
- Tests: `python -m pytest -q` on the audited commit exits 0 on MSI (log in `str05\pytest.log`; the log has no pass-count line, so I report the exit code only). The branch adds no test, and none is needed for a literature study.

## Out of scope, does not change the verdict

- `px2_twin/sims/string_opt/__init__.py` (one docstring line) rides on this branch. It is in STR's lane and holds no code.
- The headline of this study, if it stands after rework, is that the North Star 1.0 % default has no life margin for polyester or vinyl-ester strips. That goes to CORE-02 and probably to Gabriel; identifying the resin of his strips (datasheet, or a burn-off and a solvent rub) is worth more than any further reading.
- The Barcikowski flexural modulus (76.2 GPa) is not credible for glass/epoxy, so I converted nothing from that paper to strain.

## Not checked, and why

- Alajarmeh 2023, Newaz 1985 and the pultruded-rod constant-deflection study: not obtained or not read; time. The S-N points of Liao 1999 are in a figure I could not read from text, so only its load levels and run-out statement are used.
- EEAV, EEB and EEC raw coupon rows: only EEAP was compared with the fit (finding 4). The appendix text extraction is poor.
- S-N figures in all three reports (scatter, run-outs): text extraction only, no images viewed.
- Convergence of the twin's strain (standard D): the demand comes from `draw_force`, which is not this task's work; I did not halve its step.
- Whether any knock-down for the clamp edge exists in the literature: not searched. Finding 1 asks the lane to do it.
- Dynamic overshoot and ringing strain after the shot: no ballistics output exists yet.
- The actual strips: nothing physical was available.
