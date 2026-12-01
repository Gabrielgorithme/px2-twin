# BAL-06 Launch efficiency: what the 65 % assumption rests on
Branch `task/BAL-06`, second rework, after audits BAL-06.1 and BAL-06.2, 2026-12-01. First submission at 688b133, second at 354a803 (reports archived as `ops/reports/_archive/BAL-06.submission1.md` and `.submission2.md`); rework commits on top. Documents only.

## Result

`docs/ballistics/efficiency_evidence.md`, `docs/ballistics/efficiency_evidence.csv` (44 rows: 40 usable of which 28 distinct bows, 3 unusable, 1 PX2 reference), generator `docs/ballistics/efficiency_evidence_build.py` (reproduces the CSV byte for byte and prints every statistic in the document). Earlier versions in `docs/ballistics/_archive/`. The second rework changed the document and added two printed blocks to the generator (Kooi placement, hysteresis); the CSV is byte-identical (`cmp`).

| evidence set (all `assumed`) | rows (bows) | bolt gr/lbf | η, f 0.50 (f 0.543) | 65 % is |
|---|---|---|---|---|
| **pistol-class**: FF78000 / Cobra R9 / Cobra RX | 3 (3) | 1.25–1.50 / 1.83 / 2.00 | **0.34–0.41 / 0.63 / 0.75** (0.31–0.38 / 0.58 / 0.69) | above FF78000 and R9, below RX |
| heavy bolts: Adam recurves at 31 in + SCA crossbows | 36 (25) | 6.0–28 | 0.53–0.82, median 0.71 | below the median |
| compound hand bows, stated, no method | no rows | about 5 | 0.78–0.86 | below |
| Kooi's model with PX2's masses (`assumed`, extrapolated) | – | 1.32 | 0.54–0.58 tip concentrated; 0.61 tip spread (upper estimate) | above |
| PX2 (`simulated` E, `assumed` bolt) | – | **1.32** | – | – |

Findings for the supervisor (NORTH_STAR not edited; no preset, limit or check changed):
1. **On the published evidence 65 % is optimistic for PX2 at 154 gr.** The only bow at PX2's bolt-to-force ratio, the FF78000 (NORTH_STAR's own "classic 80 lb" row), implies 0.34–0.41. Kooi's model with PX2's mass ratio and its tip mass concentrated, as Kooi models tip mass, gives 0.54–0.58. The R9 at 1.83 gr/lbf (0.58–0.63) and Kooi with the tip mass spread along the limb (0.61–0.64) are upper estimates for PX2. The evidence mid, 0.54, gives 10.7 J, under the 11 J floor (η 0.557): the evidence cannot show that PX2 reaches 11 J at 154 gr.
2. **The literature route and BAL-02 disagree by a factor of two at 154 gr:** 0.35 by analogy with the nearest recurve pistol (0.54 by Kooi with PX2's masses) against 0.846 in BAL-02's upper estimate (branch `task/BAL-02`, not audited, no limb modes, hysteresis or friction). PX2's cam brings the referred mass to 0.49 g at brace (BAL-01), which a recurve cannot do. No published figure shows whether that recovers the light-bolt loss. BAL-03 has to settle it term by term; two chronograph bolt masses would settle it physically (document §7).
3. At a 232 gr bolt PX2 is at the RX's 2.00 gr/lbf, where the evidence gives 0.69–0.75 (Kooi with PX2's masses 0.65–0.70) and 65 % is not optimistic. The heavier bolt Gabriel chose is what puts PX2 inside the evidence.
4. The NORTH_STAR §3 Cobra R9 row (240 fps, 155 gr, 27 J) does not match the manufacturer (220 fps, 165 gr, 24.05 J); at the manufacturer's figure the aim needs 37 J stored at 65 %, not 41 J. Unchanged from the first submission. The "classic 80 lb" row is now traced to the FF78000 sheet and matches it.

Proposed BAL-02 bounds, none of them using BAL-02: **154 gr: 0.35 / 0.54 / 0.86** (6.9 / 10.7 / 17.0 J at 19.762 J). **230–260 gr: 0.55 / 0.70 / 0.86** (10.9 / 13.8 / 17.0 J). The 11 J floor needs η ≥ 0.557 at 19.762 J. BAL-02 against the band, as a result: its 0.846 at 154 gr (not audited) is inside, 0.31 above the evidence mid; its 2-DOF 0.870 is 0.01 above the ceiling.

Hysteresis corrected to the 0 → max → 0 cycle: nominal 1.2 %, band 0.75–3.3 % (was 3 %, 1.5–5 %); assumed losses in total 1–8 %, nominal 3.5 % (was 2–9 %).

## Answers to audit BAL-06.1

| # | Finding | Answer | Shown by |
|---|---|---|---|
| 1 | FF78000 row declared unusable; the sheet is public | **Fixed.** Sheet fetched (S7): 80 lbs, 6 in, 175 fps, 100–120 gr, fibreglass composite limbs. Row `FF78000` usable, curve shape assumed, bolt mass a range: η 0.340–0.408 (f 0.50), 0.313–0.376 (f 0.543). It sets the new low bound 0.35; the 0.55 low bound is withdrawn. | `grep FF78000 docs/ballistics/efficiency_evidence.csv`; doc §2.C, §6 |
| 2 | Adam rows: 31 in KE over the area to 32 in | **Fixed.** The 14 tabulated curves are in the generator (transcribed from the PDFs' comparison tables; each curve's last point equals the sheet's peak). Area to 32 in reproduces the printed stored energy within +0.17 to +0.88 % on all 14. η is now KE over the area to 31 in: unflagged **0.697–0.754**, flagged **0.610–0.633**; the auditor's figures (printed area minus the last segment) are 0.699–0.759 / 0.614–0.636, the difference being that 0.2–0.9 % integration offset. Printed η kept as `eta_alt`. Fill restated at 31 in: 0.543 (0.535–0.549). | generator's first printed block; `grep ADAM docs/ballistics/efficiency_evidence.csv` |
| 3 | SCA prod types are stated | **Fixed.** `bow_type` gives material, style and brace for all 22 rows. Medians by style (f 0.50 / 0.543): recurved 0.74 / 0.68, straight 0.66 / 0.61, reflex 0.75 / 0.69; reflex prods are preloaded, so f 0.50 overstates their η most. Table 1 effective masses reproduced: removing the 78 fps F-UHMW shot gives F 2.5 g (Table 1: 3), removing the 87 fps C-Baldar shot gives C 3.6 g (Table 1: 4). | generator's "SCA ... prods" lines; doc §2.B |
| 4 | Pooled statistics do not answer "for a bow of this size" | **Fixed.** Columns `bolt_class` and `distinct_bow`; the evidence is split into pistol-class (3 bows) and heavy (25 bows) and 65 % is placed against the pistol class. Kooi Table 3.10 placement done (see audit 2 answers for the tip-mass version that now sets the mid). | doc §3, §6; generator "pistol-class" lines |
| 5 | Hysteresis: strain range not stated | **Fixed.** §4 now says: tested at 120 to ±420 µε (amplitude-independent there), PX2 at 10 000 µε, 24 ×; same paper differs from two other labs by 9–69 % and 452–1023 %. Band kept `assumed` and called weakly founded (its value corrected after audit 2: 0.75–3.3 %); a let-down curve on PX2's limbs named as the measurement (§7). | doc §4 |
| 6 | BAL-01 label stale | **Fixed.** Quoted from main as audited and done (04:51). Numbers unchanged: 160.57 / 74.13 / 14.41 / 0.49 g. | `grep -n "bow total" C:\PX2work\main\docs\ballistics\masses.md` |
| 7 | Small errors | (a) gr/lbf ranges restated: pistol 1.25–2.00, heavy 6.0–28 (with the 31 in peak force). (b) Kooi's H bow called straight-limbed. (c) generator rewritten; no unused constant. (d) percentiles by linear interpolation (`pct` in the generator): one row per bow p10 0.615, p90 0.773. | generator output |

## Answers to audit BAL-06.2

| # | Finding | Answer | Shown by |
|---|---|---|---|
| 1 | Hysteresis 2π·η_loss is the fully reversed cycle; draw/release is 0 → max → 0 | **Accepted, fixed.** (π/2)·η_loss: 0.76 % (0 Hz), 1.15 % (50 Hz), 1.30 % (70 Hz), 3.24 % (320 Hz). §4: nominal 1.2 %, band 0.75–3.3 % over the source's tested frequency range; the 24× strain extrapolation stays a caveat, not a factor. Sum of assumed terms 1–8 %, nominal 3.5 % (1.2 + 0.75 + 1.5). | generator block "Hysteresis"; doc §4 |
| 2 | Mid 0.60 just above the floor, both reasons upper estimates | **Accepted.** Mid now from Kooi with PX2's limb (84.4 g) and concentrated tip (63.1 g) per side, elastic string: 0.542 linear in η (the auditor's figure, reproduced) or 0.575 linear in Kooi's virtual mass. Stated rule: the source with PX2's masses, at the end of its spread toward the bow at PX2's bolt ratio (FF78000, lower) → **0.54**, 10.7 J, 0.3 J under the floor. "Clears the floor by 0.9 J" removed; §1, §6 and this report now say the evidence cannot show 11 J at 154 gr. Same rule at 230–260 gr: Kooi 0.65–0.70 (232 gr), RX above at 0.69–0.75 → **0.70** (was 0.68). | generator block "Kooi placement of PX2"; doc §3, §6 |
| 3 | High 0.85 cites BAL-02 | **Accepted.** High **0.86** at both bolt masses, from evidence only (compound ceiling at heavier arrows; lighter bolts only lower η, Prescott 11/11, Kooi T3.10). BAL-02 removed from every reason; its position given as a result. | doc §6; `grep -n 0.846 docs/ballistics/efficiency_evidence.md` shows it only in result sentences |
| 4 | Rail lube percentages | **Fixed.** 1 fps of 321: 0.31 % speed, 0.62 % energy, a resolution-level "no detectable difference". Band 0–1.5 % kept, with its reason. | doc §4 |

## Acceptance

1. **Table with stored and bolt energy, sources, read vs computed, labelled assumed: PASS.** All three NORTH_STAR §3 bows present: FF78000 usable (spec sheet), R9 usable from the manufacturer and the NORTH_STAR figures shown beside it flagged as a contradicting retailer claim for the same bow, Ballista BAT unusable (no cam curve). Also Cobra RX (usable), Man Kung MK-80A4 (unusable, no bolt mass), BAT Reverse (unusable), 11 measured SCA crossbows (22 rows), 14 measured recurve curves. No pistol or compound crossbow with a published curve was found. Columns `sources`, `source_kind`, `stored_how`, `usable`, `provenance`; test-report rows say "the source's measurement". `python docs/ballistics/efficiency_evidence_build.py`.
2. **Range, mass ratio, where 65 % sits, unusable rows listed: PASS.** Pistol-class 0.34–0.75, heavy 0.53–0.82. Ratios: gr/lbf and g/J on every row, Prescott effective mass 3–35 g against 62–78 g bolts, PX2 placed on Kooi Table 3.10. 65 %: above the two pistol rows at ≤ 1.83 gr/lbf and above Kooi with PX2's masses (0.54–0.58), below the RX. Three unusable rows (MK-80A4, BAT, BAT-REV) listed with the reason; none estimated. Doc §1–3.
3. **Loss terms with magnitudes, sources, and which BAL-02/03 compute: PASS**, rail and axle friction weakly sourced and hysteresis extrapolated 24 × in strain (said so). Doc §4.
4. **Bounds with reasons; 65 % not edited; finding with numbers: PASS.** Doc §6 and findings 1–3 above. `git diff --stat origin/main...HEAD` lists only `docs/ballistics/` and this report.
5. **BAL-01 quoted from main; nothing under px2_twin/sims changed; pytest green: PASS.** 160.57 g at full draw from main's `masses.md`. `git diff --stat origin/main...HEAD -- px2_twin/` is empty. pytest: last line of this report.

## Assumptions

- Curve shape where none is published: linear from brace (f 0.50); alternative f 0.543, the mean of the 14 Adam curves from brace 8 in to the 31 in shot draw. `assumed`.
- Adam curves: linear from zero at the 8 in brace to the 13 in point (the sheets tabulate from 13 in). The match to the printed area (≤ 0.9 %) supports it.
- FF78000: bolt mass 110 gr (middle of the recommended 100–120 gr); the sheet does not say which bolt gave 175 fps. Extremes carried.
- Prescott bolt masses "about" 77.96 / 62.38 g as given; η from the appendix averages of all shots; C at the printed 92 lb (102 lb effect given).
- BAT bolt masses implied from printed speed and KE.
- PX2 placement on Kooi: per side limb 84.4 g and tip assembly 63.1 g (BAL-01 on main, `simulated` on `assumed` masses); Kooi's bow has no cam; Table 3.11 extrapolated 3.2× in tip mass, two ways (linear in η, linear in virtual mass); elastic-string correction −0.029 from Table 4.2 applied as a constant. Rough.
- Hysteresis 0.75–3.3 %, nominal 1.2 %: Jamaludin's rod data as (π/2)·η_loss for a 0 → max → 0 cycle, extrapolated 24 × in strain; release frequency not computed (BAL-03).
- PX2 reference: 517.01 N, 19.762 J, 145.6 mm (`simulated`, STR-01); bolt 9.979 g (`assumed`).

## Alternatives considered

| low bound at 154 gr | basis | kept? |
|---|---|---|
| 0.55 (first submission) | 10th percentile of a pool of heavy-bolt bows | no: the pool is not PX2's size, and the FF78000 at PX2's ratio is at 0.34–0.41 (audit finding 1) |
| 0.40 | top of the FF78000 range at f 0.50 | no: the measured recurve fill puts that bow at 0.31–0.38 |
| **0.35** | middle of the FF78000 range across both fills | **yes** |

| mid at 154 gr | basis | kept? |
|---|---|---|
| 0.65 (NORTH_STAR) | – | no: two of three pistol rows and every Kooi placement are below it at ratios equal to or heavier than PX2's |
| 0.60 (second submission) | R9 and Kooi with the tip spread along the limb | no: both are upper estimates for PX2 (audit 2 finding 2) |
| 0.58 | Kooi with concentrated tip, extrapolated linearly in virtual mass | no: the bow at PX2's ratio (FF78000, 0.31–0.41) lies below it; taken as the top of the mid's spread |
| 0.46 | mean of FF78000 (0.36) and Kooi tip (0.56) | no: averages a bow of unknown moving mass with a model; no source behind the number |
| **0.54** | Kooi with concentrated tip, extrapolated linearly in η | **yes**: the only estimate with PX2's own masses, at the end of its spread toward the bow at PX2's ratio |

High: 0.80 (first submission), 0.85 (second, partly from BAL-02), now **0.86**, the compound ceiling, from evidence only. The width of the band (0.35–0.86) is itself the finding.

## What I did not do or check

- Patents US 6,155,243, 7,891,348, 7,047,958: scans, no OCR, unread.
- Not read: the Outside magazine claim (login), Bergman and Kooi in *Antiquity* (403), Baugh's paper (certificate error), Brown lab notes (404), the Focus Camera Ballista bolt table (429). Rail-lube figure from a search summary only. Man Kung listings not fetched.
- The FF78000 PDF's text layer shifts values one line below their labels; I read the values in label order (80 lbs, 175 fps, 6 in, 19.5 in, 17 in, 1.3 lbs, 6.5 in, 100–120 grain), which is the only order consistent with the units. I did not render the page image.
- Whether the Adam 35–50 lb sheets were hand-shot too: not stated on those sheets.
- I did not derive a fill for the SCA prods from their dimensions; f 0.50 / 0.543 carried.
- Arrow drag between bow and chronograph ignored for every row.
- BAL-02's 0.846 and 0.870 are quoted from its branch report (`origin/task/BAL-02`), not rerun; not audited. BAL-02's report does not use BAL-06's bounds (checked by grep), so the changed numbers do not invalidate it.
- Kooi's Table 3.11 is extrapolated 3.2× beyond its range for the mid; the two extrapolations (0.54, 0.58) are the only measure of that error. I did not re-read Kooi's text beyond the tables audit 1 and 2 checked.
- The frequency that represents PX2's release, which picks a point in the 0.75–3.3 % hysteresis band, is not computed (BAL-03).

## For the next lane

- BAL-02: carry η 0.35 / 0.54 / 0.86 at 154 gr and 0.55 / 0.70 / 0.86 at 230–260 gr next to the computed η. BAL-02's 0.846 at 154 gr is inside the band, 0.31 above the evidence mid; 0.870 (2-DOF) is 0.01 above the ceiling. The assumed loss terms total 1–8 % of E, nominal 3.5 % (hysteresis 1.2 %, 0.75–3.3; rail 0–1.5; axles 0–3), not yet in BAL-02. The generator prints the Kooi placement and hysteresis figures.
- BAL-03: the deciding question is how much of the bow's kinetic energy near brace reaches the bolt and how much stays as limb vibration and string stretch; the literature cannot answer it for a cam pistol at 1.3 gr/lbf. Damping fit η_loss = 4.86e-3 + 4.92e-5·f is extrapolated 24 × in strain; the energy lost per draw/release is (π/2)·η_loss, not 2π·η_loss. Kooi's virtual mass K = m_a(1 − η)/η (eq. 3.90) lets BAL-03 compare PX2's referred mass with a recurve's on Kooi's scale.
- Calibration (doc §7): measured draw curve + chronograph with two bolt masses + a let-down curve.
- SUP: findings 1–4 above. NORTH_STAR not edited.

pytest: `python -m pytest -q -p no:cacheprovider` on 9d26442 (full suite, run once, alone, on WINDER, 09:39–10:03; the commit on top changes only this line of ops/reports): exit 0, 365 dots, no F or E, 100 %; warnings only (fastapi testclient deprecation, scipy IntegrationWarning in draw_force test_sections_ripped). Took 24 min.
