# Audit BAL-06 #2 — REWORK
Branch `task/BAL-06`, commit 354a803 (base 23ab8d0 = main at task start), 2026-12-01, auditor AUD-W2 on WINDER.

Scratch: `C:\PX2work\run\AUD-W2.scratch\` (`dl\` source PDFs fetched today, `txt\` their text, `tools\` my scripts, `repro\` the regenerated CSV, `pylib\` pypdf installed with `--target` there only, nothing in the venv). PY = `C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe`.

## What it has to do (A.1, my words)

Every bolt-energy figure given to Gabriel is a simulated stored energy (19.762 J) times an `assumed` 65 %. The task has to show what that 65 % rests on for a bow like PX2: 517 N peak, 145.6 mm stroke, fill 0.263, a 154 gr bolt (1.32 gr/lbf), about 298 g of bow moving (BAL-01), tip-heavy, cams with no let-off whose referred mass falls to 0.49 g at brace. η = bolt KE at separation / energy stored from brace to the shot draw. Physically η is set by bolt mass against the moving mass (limbs, tips, cams, string), then by string stretch, hysteresis and friction. So the evidence only speaks to PX2 where the bolt-to-bow ratio is close. Required: a table of bows with both energies from named sources, the range, where 65 % sits *for a bow of this size*, the loss terms with magnitudes *as their sources give them*, and a low/mid/high band that BAL-02 carries next to its own result. That band is only useful if it is independent of the model it sits beside. Documents only.

## Assumptions: mine vs the builder's

| Item | Mine, from primary sources | Builder | Difference |
|---|---|---|---|
| PX2 reference | 517.01 N, 19.762 J, 145.6 mm; bolt 9.979 g `assumed`; 1.32 gr/lbf | same | none |
| PX2 moving mass | main `docs/ballistics/masses.md` l.58/80: 298 g; per side limb (132.3+36.4)/2 = 84.4 g, tip+cam (87.8+38.3)/2 = 63.1 g; referred 0.49 / 14.41 / 74.13 / 160.57 g; BAL-01 `done` | same, quoted from main | none (earlier finding 6 fixed) |
| Kooi's m_a | Table 3.10 header "mass of arrow 2m_a": m_a is half the arrow over one limb mass | same (4.99 / 149 = 0.034) | none |
| Kooi tip mass | Table 3.11 is concentrated tip mass at m_a 0.0769 (0.89 → 0.82 at m_t 0.23); Kooi calls tip mass disadvantageous | uses "whole moving mass as distributed limb" (0.61–0.64) for the mid bound; mentions the tip case but does not carry a number | finding 2 |
| Hysteresis | Jamaludin: material linear viscoelastic, "quadratic damping", loss factor η_l = D/(2πW) for a fully reversed cycle. A draw and release is 0 → max → 0, a cycle of amplitude max/2: loop = (π/2)·η_l·W_max | 2π·η_l (fully reversed cycle) taken as the launch share | finding 1 |
| BAL-02 | branch `task/BAL-02`, state `doing`, report: 0.846 / 0.870 / 0.747–0.903, 981 N, 1.96 J | same, labelled not audited | none; but used as a reason for its own bound (finding 3) |
| FF78000 | sheet text: 80 lbs, 175 fps, 6 in, 100–120 grain, fibreglass composite limbs | same | none |

## Findings

| # | Finding | Numbers | Reproduce |
|---|---|---|---|
| 1 | **Hysteresis loss overstated about 4× by the cycle conversion (§4, and the "2–9 %" sum carried to BAL-02).** The document converts Jamaludin's loss factor with 2π·η_l, the loss for a *fully reversed* cycle (−ε → +ε → −ε). The source says the material is linear viscoelastic with quadratic damping (loop area ∝ amplitude²). Draw then release is 0 → ε → 0, amplitude ε/2, so the loop, as a fraction of stored energy, is (π/2)·η_l. The task requires "the order of magnitude a source gives"; what this source gives for a draw/release is not what §4 states. The proposed band 1.5–5 % (nominal 3 %) starts above everything the source gives below 150 Hz. The amplitude extrapolation (24×) is a separate, already-stated uncertainty and can be kept as a reason to widen the band. It cannot be the reason the number is 4× the source. | η_l = 4.86e-3 + 4.92e-5·f. Doc: 3.05 % (0 Hz) to 5.22 % (70 Hz). Correct for 0 → max → 0: **0.76 % (0 Hz), 1.15 % (50 Hz), 1.30 % (70 Hz)**; 3.24 % only at the top of the tested range, 320 Hz. Doc nominal 3 % → about 1 %: +2 points of η in BAL-02's subtraction; the "2 to 9 %" sum of assumed terms becomes about 1 to 5.5 %. | `PY -I C:\PX2work\run\AUD-W2.scratch\tools\aud2_checks.py` (block F1). Source: `grep -n -E "quadratic damping\|visoelastic\|energy dissipated per cycle" C:\PX2work\run\AUD-W2.scratch\txt\jamal.txt` (l. 64–75). Doc: `grep -n "2π·η_loss" docs/ballistics/efficiency_evidence.md` |
| 2 | **The mid bound at 154 gr (0.60) sits 0.043 above the 11 J floor (η 0.557), and both of its stated reasons are, by the document's own arguments, upper estimates for PX2.** (a) R9: 0.63 at f 0.50, **0.58** at the recurve fill the document itself calls measured; and it is at 1.83 gr/lbf, a heavier bolt ratio than PX2's 1.32, where the document says η falls steeply. (b) Kooi: the 0.61–0.64 treats PX2's 63 g per side of tip, cam and pulley as distributed limb mass. Kooi says concentrated tip mass is worse, and the document notes m_t 0.23 already costs 7 points while PX2's is 0.75. Carried the way Kooi models it (limb 84.4 g plus a concentrated tip), the same tables give about 0.57, then 0.54 with the elastic string: below the floor. 0.60 is also exactly (0.35 + 0.85)/2. Standard F: a nominal just inside a limit, with its reasons pointing below it. This is not a demand for a specific number. The mid has to be argued from where its sources point after their stated biases, or labelled as a midpoint and not as evidence. Either way §1, §6 and the report must stop saying "the mid clears the 11 J floor by 0.9 J" as if that were an evidence result. | R9 at f 0.543: 24.04 / (0.543 × 400.34 N × 0.1905 m) = 0.581. Kooi, limb only: m_a 4.99/84.4 = 0.0591 → 0.798 (T3.10); m_t 63.1/84.4 = 0.748, T3.11 slope 0.07/0.231 extrapolated 3.2× beyond the table → −0.227 → 0.571; elastic −0.029 → **0.542** (rough, `assumed`, beyond Kooi's range, as the document itself says of the region). Mid 0.60 × 19.762 = 11.86 J vs 11 J. | `PY -I ...\tools\aud2_checks.py` (block F2). Kooi: `sed -n 2476,2515p C:\PX2work\run\AUD-W2.scratch\txt\kooi.txt`. Doc: `grep -n -E "mid \*\*0.60\|clears it by" docs/ballistics/efficiency_evidence.md` |
| 3 | **The high bound at 154 gr cites the model it is meant to be carried next to.** §6: "high 0.85: the compound-bow range (78–86 %) and BAL-02's own upper estimate (0.846)"; the report: "BAL-02's 0.846 at 154 gr sits on the high bound". A bound partly defined by the model's output cannot flag that output (standard F, a window chosen to contain the result). The evidence reason holds without it: compounds reach 0.86 with arrows about 4× heavier per lbf, and lighter bolts only lower η, so 0.86 is an evidence ceiling. That is also what the 230–260 gr high uses (0.86). Fix: give the high from evidence only (0.86, or lower with a reason), remove BAL-02 as a reason, and state BAL-02's position against the band as a result. On its own this finding would not have made the verdict rework; it is listed so the next round is complete. | §6 table, row "high"; report "For the next lane" line 1; 230–260 gr high 0.86 "top of the compound range" vs 154 gr high 0.85 | `grep -n -E "0\.846\|0\.85\b\|0\.86" docs/ballistics/efficiency_evidence.md ops/reports/BAL-06.md` |
| 4 | Small error of fact. §4 rail friction: "321–322 fps with and without rail lube (under 0.6 % in speed, 1.3 % in energy)". A 1 fps difference at 321 fps is 0.31 % in speed and 0.62 % in energy. The first submission explained the larger figures as a resolution argument ("no detectable change, so under..."); the rework dropped that clause, so the numbers no longer follow from the text. Source unread either way (L6). | 1/321 = 0.31 %; (322/321)² − 1 = 0.62 % | `PY -I ...\tools\aud2_checks.py` (block F4); `grep -n 321 docs/ballistics/efficiency_evidence.md docs/ballistics/_archive/efficiency_evidence.audit1.md` |

Consequence of 1–3 for the supervisor finding, which stands and gets stronger: with hysteresis at about 1 % and the mid argued from its sources, the evidence band at 154 gr is centred below 0.60, and 65 % is further from the evidence than §3 says.

## Earlier audit BAL-06.1: each finding re-checked

| # | Status | How checked |
|---|---|---|
| 1 FF78000 row | **Fixed.** Sheet fetched by me: 80 lbs, 175 fps, 6 in, 100–120 grain. Row usable; η 0.340–0.408 (f 0.50); 110 gr row 0.374. It now sets the low bound. | `ff.txt`; regenerated CSV |
| 2 Adam 31 in | **Fixed.** All 14 curves (280 values) in the generator match the PDFs' comparison tables exactly. Area to 32 in +0.17 to +0.88 % over the printed area; η at 31 in 0.697–0.754 / 0.610–0.633. | `PY ...\tools\adamcmp.py docs\ballistics\efficiency_evidence_build.py ...\txt\adam17.txt ...\txt\adam21.txt` → "14 mismatches: 0" |
| 3 SCA prod types | **Fixed.** Styles in `bow_type`; medians by style reproduce. The C and F outliers are confirmed from the appendix shot lists: C Baldar 1017/12 = 84.75, without the 87 fps shot 930/11; F UHMW 1011/12 = 84.25, without the 78 fps shot 933/11. Prescott p. 3: "two data points were identified as anomalous (P<0.001)". | `sed -n 55,64p` and `1421,1532p` of `txt\prescott.txt` |
| 4 Size-specific answer | **Fixed in structure** (pistol class separated, `distinct_bow`, Kooi placement). The reasoning of the mid and high bounds built on it has new problems: findings 2 and 3. | above |
| 5 Hysteresis strain range | **Fixed** as asked (120–±420 µε confirmed, l. 106 and 205 of `jamal.txt`). Re-reading the same paragraph exposed finding 1. | |
| 6 BAL-01 label | **Fixed.** Quoted from main, `ops/state/BAL-01.json` state `done`. | |
| 7 Small errors | **Fixed** (a)–(d). Percentiles reproduce: one row per bow p10 0.615, p90 0.773. | generator output |

## Checked and fine

- **Reproduction (C).** The generator, copied alone into scratch and run with `PY -I`, writes a CSV byte-identical to the committed one (`cmp`). 44 rows: 40 usable (28 distinct bows), 3 unusable, 1 PX2. Every statistic in §1, §3 and the report matches the printout: heavy 36 rows 0.530–0.823, median 0.714, 12 below 0.65; pistol 0.374 / 0.630 / 0.752, median 0.630 (0.580 at f 0.543); SCA by style; Adam groups.
- **Transcription.** FF78000 sheet, Adam tables (programmatic, all 280 values), Prescott C/F shot data and outlier note, Jamaludin strain range and eq. 5 coefficients, Kooi Tables 3.10 and 3.11 and the 2m_a definition, all against sources fetched today.
- **PX2 quotes.** BAL-01 masses from main; BAL-02 0.846 / 0.870 / 0.747–0.903 / 981 N / 1.96 J from `origin/task/BAL-02:ops/reports/BAL-02.md`, correctly labelled not audited.
- **Arithmetic.** 11/19.762 = 0.557; bounds' energies 6.9 / 11.9 / 16.8 and 10.9 / 13.4 / 17.0 J; Kooi m_a 0.0335 → 0.636; vibration residual 6.9 J at 65 %, 12.8 J at 0.35.
- **Acceptance 1, 2, 5** as written: table with sources, read vs computed, all `assumed`; unusable rows listed (MK-80A4, BAT, BAT-REV), not estimated; BAL-01 quoted from main.
- **Gaming (F) on the diff.** `git diff 23ab8d0 HEAD --name-status`: 8 files, all added, under `docs/ballistics/` and `ops/reports/` (the old versions moved to `_archive/`, nothing deleted). No test, threshold, check, preset, limit, NORTH_STAR or `px2_twin/` file touched. The archived generator is stored as `.py.txt`, so pytest does not collect it.
- **Provenance (H).** Rows `assumed`; test-report rows "the source's measurement"; PX2 `simulated` / `assumed`; "validated" not used.
- **Repository rules.** All 7 branch commits authored and committed by px2-winder noreply. No personal data or credentials in the diff (grep). Largest file 29.9 kB.
- **The supervisor findings** (65 % optimistic at 154 gr; R9 row in NORTH_STAR does not match the manufacturer; heavier bolt moves PX2 onto the evidence) follow from the table.
- **pytest.** `PY -m pytest -q -p no:cacheprovider` on 354a803, full suite, run once alone on WINDER: exit 0, no F or E, 100 %; one fastapi/starlette deprecation warning. About 34 min (08:48–09:22), consistent with the builder's 35 min event.

## Out of scope (does not change the verdict)

- Kooi's virtual mass (eq. 3.90, K_h = m_a(1 − η)/η) would let BAL-03 compare PX2's referred mass with a recurve's on Kooi's own scale. A suggestion, not a requirement.
- BAL-02 is back in `doing`; its 0.846 may move. The bounds should not depend on it (finding 3).

## Not checked, and why

- **A, D, E, G in their CAD/solver sense**: no geometry and no solver in this task. A was done on the PX2 inputs and the sources instead.
- **That the FF78000 is a recurve**: the sheet's text says "fibreglass composite" limbs, not the limb form. I did not render the page image. The row's curve shape (linear or recurve fill) is `assumed` either way.
- **Ek R9 / RX pages, Pyramyd BAT pages, Field & Stream, bowhunting.com**: not re-fetched by me. Audit #1 read them; the figures are unchanged from that submission (diff of the CSV rows against `_archive/efficiency_evidence.audit1.csv` not done row by row, only through the regenerated output).
- **Kooi's Tables 4.2, 4.4–4.6** (0.836 / 0.807, 7.3 / 8.4 / 3.6 %): not re-read; audit #1 checked them.
- **Prescott full tables beyond C and F**: the generator's inputs for the other nine bows were not re-transcribed by me; audit #1 checked them and they did not change.
- **Which frequency represents the release** for the hysteresis term. I gave 0–70 Hz, as the document does, plus 50 and 320 Hz. The limb's launch-time mode is BAL-03's to compute.
- **The patents, Outside, the rail-lube page, ASTM full text**: unread by the builder and by me.
- **Arrow drag** between bow and chronograph: ignored by the builder, not estimated by me.
