# BAL-06 Launch efficiency: what the 65 % assumption rests on
Branch `task/BAL-06`, rework after audit BAL-06.1, 2026-12-01. First submission 2 commits at 688b133 (report archived as `ops/reports/_archive/BAL-06.submission1.md`); rework commits on top. Documents only.

## Result

`docs/ballistics/efficiency_evidence.md`, `docs/ballistics/efficiency_evidence.csv` (44 rows: 40 usable of which 28 distinct bows, 3 unusable, 1 PX2 reference), generator `docs/ballistics/efficiency_evidence_build.py` (reproduces the CSV byte for byte and prints every statistic in the document). First submission's files in `docs/ballistics/_archive/`.

| evidence set (all `assumed`) | rows (bows) | bolt gr/lbf | η, f 0.50 (f 0.543) | 65 % is |
|---|---|---|---|---|
| **pistol-class**: FF78000 / Cobra R9 / Cobra RX | 3 (3) | 1.25–1.50 / 1.83 / 2.00 | **0.34–0.41 / 0.63 / 0.75** (0.31–0.38 / 0.58 / 0.69) | above FF78000 and R9, below RX |
| heavy bolts: Adam recurves at 31 in + SCA crossbows | 36 (25) | 6.0–28 | 0.53–0.82, median 0.71 | below the median |
| compound hand bows, stated, no method | no rows | about 5 | 0.78–0.86 | below |
| PX2 (`simulated` E, `assumed` bolt) | – | **1.32** | – | – |

Findings for the supervisor (NORTH_STAR not edited; no preset, limit or check changed):
1. **On the published evidence 65 % is optimistic for PX2 at 154 gr.** The only bow at PX2's bolt-to-force ratio, the FF78000 (NORTH_STAR's own "classic 80 lb" row), implies 0.34–0.41. The R9 at 1.83 gr/lbf gives 0.58–0.63. Kooi Table 3.10 with PX2's mass ratio (m_a 0.034) gives about 0.61–0.64.
2. **The literature route and BAL-02 disagree by a factor of two at 154 gr:** 0.35 by analogy with the nearest recurve pistol against 0.846 in BAL-02's upper estimate (branch `task/BAL-02`, not audited, no limb modes, hysteresis or friction). PX2's cam brings the referred mass to 0.49 g at brace (BAL-01), which a recurve cannot do. No published figure shows whether that recovers the light-bolt loss. BAL-03 has to settle it term by term; two chronograph bolt masses would settle it physically (document §7).
3. At a 232 gr bolt PX2 is at the RX's 2.00 gr/lbf, where the evidence gives 0.69–0.75 and 65 % is not optimistic. The heavier bolt Gabriel chose is what puts PX2 inside the evidence.
4. The NORTH_STAR §3 Cobra R9 row (240 fps, 155 gr, 27 J) does not match the manufacturer (220 fps, 165 gr, 24.05 J); at the manufacturer's figure the aim needs 37 J stored at 65 %, not 41 J. Unchanged from the first submission. The "classic 80 lb" row is now traced to the FF78000 sheet and matches it.

Proposed BAL-02 bounds: **154 gr: 0.35 / 0.60 / 0.85** (6.9 / 11.9 / 16.8 J at 19.762 J). **230–260 gr: 0.55 / 0.68 / 0.86** (10.9 / 13.4 / 17.0 J). The 11 J floor needs η ≥ 0.557 at 19.762 J.

## Answers to audit BAL-06.1

| # | Finding | Answer | Shown by |
|---|---|---|---|
| 1 | FF78000 row declared unusable; the sheet is public | **Fixed.** Sheet fetched (S7): 80 lbs, 6 in, 175 fps, 100–120 gr, fibreglass composite limbs. Row `FF78000` usable, curve shape assumed, bolt mass a range: η 0.340–0.408 (f 0.50), 0.313–0.376 (f 0.543). It sets the new low bound 0.35; the 0.55 low bound is withdrawn. | `grep FF78000 docs/ballistics/efficiency_evidence.csv`; doc §2.C, §6 |
| 2 | Adam rows: 31 in KE over the area to 32 in | **Fixed.** The 14 tabulated curves are in the generator (transcribed from the PDFs' comparison tables; each curve's last point equals the sheet's peak). Area to 32 in reproduces the printed stored energy within +0.17 to +0.88 % on all 14. η is now KE over the area to 31 in: unflagged **0.697–0.754**, flagged **0.610–0.633**; the auditor's figures (printed area minus the last segment) are 0.699–0.759 / 0.614–0.636, the difference being that 0.2–0.9 % integration offset. Printed η kept as `eta_alt`. Fill restated at 31 in: 0.543 (0.535–0.549). | generator's first printed block; `grep ADAM docs/ballistics/efficiency_evidence.csv` |
| 3 | SCA prod types are stated | **Fixed.** `bow_type` gives material, style and brace for all 22 rows. Medians by style (f 0.50 / 0.543): recurved 0.74 / 0.68, straight 0.66 / 0.61, reflex 0.75 / 0.69; reflex prods are preloaded, so f 0.50 overstates their η most. Table 1 effective masses reproduced: removing the 78 fps F-UHMW shot gives F 2.5 g (Table 1: 3), removing the 87 fps C-Baldar shot gives C 3.6 g (Table 1: 4). | generator's "SCA ... prods" lines; doc §2.B |
| 4 | Pooled statistics do not answer "for a bow of this size" | **Fixed.** Columns `bolt_class` and `distinct_bow`; the evidence is split into pistol-class (3 bows) and heavy (25 bows) and 65 % is placed against the pistol class. Kooi Table 3.10 placement done: whole moving mass per side (149 g) as limb gives m_a 0.034 → 0.64 (0.61 with the elastic string); limb only (84.4 g) gives m_a 0.059 but a tip mass m_t 0.75, three times Table 3.11's largest. Bounds re-reasoned on that. | doc §3, §6; generator "pistol-class" lines |
| 5 | Hysteresis: strain range not stated | **Fixed.** §4 now says: tested at 120 to ±420 µε (amplitude-independent there), PX2 at 10 000 µε, 24 ×; same paper differs from two other labs by 9–69 % and 452–1023 %. Band kept `assumed` 1.5–5 % and called weakly founded; a let-down curve on PX2's limbs named as the measurement (§7). | doc §4 |
| 6 | BAL-01 label stale | **Fixed.** Quoted from main as audited and done (04:51). Numbers unchanged: 160.57 / 74.13 / 14.41 / 0.49 g. | `grep -n "bow total" C:\PX2work\main\docs\ballistics\masses.md` |
| 7 | Small errors | (a) gr/lbf ranges restated: pistol 1.25–2.00, heavy 6.0–28 (with the 31 in peak force). (b) Kooi's H bow called straight-limbed. (c) generator rewritten; no unused constant. (d) percentiles by linear interpolation (`pct` in the generator): one row per bow p10 0.615, p90 0.773. | generator output |

## Acceptance

1. **Table with stored and bolt energy, sources, read vs computed, labelled assumed: PASS.** All three NORTH_STAR §3 bows present: FF78000 usable (spec sheet), R9 usable from the manufacturer and the NORTH_STAR figures shown beside it flagged as a contradicting retailer claim for the same bow, Ballista BAT unusable (no cam curve). Also Cobra RX (usable), Man Kung MK-80A4 (unusable, no bolt mass), BAT Reverse (unusable), 11 measured SCA crossbows (22 rows), 14 measured recurve curves. No pistol or compound crossbow with a published curve was found. Columns `sources`, `source_kind`, `stored_how`, `usable`, `provenance`; test-report rows say "the source's measurement". `python docs/ballistics/efficiency_evidence_build.py`.
2. **Range, mass ratio, where 65 % sits, unusable rows listed: PASS.** Pistol-class 0.34–0.75, heavy 0.53–0.82. Ratios: gr/lbf and g/J on every row, Prescott effective mass 3–35 g against 62–78 g bolts, PX2 placed on Kooi Table 3.10. 65 %: above the two pistol rows at ≤ 1.83 gr/lbf, below the RX. Three unusable rows (MK-80A4, BAT, BAT-REV) listed with the reason; none estimated. Doc §1–3.
3. **Loss terms with magnitudes, sources, and which BAL-02/03 compute: PASS**, rail and axle friction weakly sourced and hysteresis extrapolated 24 × in strain (said so). Doc §4.
4. **Bounds with reasons; 65 % not edited; finding with numbers: PASS.** Doc §6 and findings 1–3 above. `git diff --stat origin/main...HEAD` lists only `docs/ballistics/` and this report.
5. **BAL-01 quoted from main; nothing under px2_twin/sims changed; pytest green: PASS.** 160.57 g at full draw from main's `masses.md`. `git diff --stat origin/main...HEAD -- px2_twin/` is empty. pytest: last line of this report.

## Assumptions

- Curve shape where none is published: linear from brace (f 0.50); alternative f 0.543, the mean of the 14 Adam curves from brace 8 in to the 31 in shot draw. `assumed`.
- Adam curves: linear from zero at the 8 in brace to the 13 in point (the sheets tabulate from 13 in). The match to the printed area (≤ 0.9 %) supports it.
- FF78000: bolt mass 110 gr (middle of the recommended 100–120 gr); the sheet does not say which bolt gave 175 fps. Extremes carried.
- Prescott bolt masses "about" 77.96 / 62.38 g as given; η from the appendix averages of all shots; C at the printed 92 lb (102 lb effect given).
- BAT bolt masses implied from printed speed and KE.
- PX2 placement on Kooi: PX2's moving mass treated as Kooi limb mass (149 g per side, BAL-01, `simulated` on `assumed` masses); Kooi's bow has no cam and an inextensible string. Rough.
- Hysteresis 1.5–5 %: Jamaludin's rod data extrapolated in frequency and 24 × in strain.
- PX2 reference: 517.01 N, 19.762 J, 145.6 mm (`simulated`, STR-01); bolt 9.979 g (`assumed`).

## Alternatives considered

| low bound at 154 gr | basis | kept? |
|---|---|---|
| 0.55 (first submission) | 10th percentile of a pool of heavy-bolt bows | no: the pool is not PX2's size, and the FF78000 at PX2's ratio is at 0.34–0.41 (audit finding 1) |
| 0.40 | top of the FF78000 range at f 0.50 | no: the measured recurve fill puts that bow at 0.31–0.38 |
| **0.35** | middle of the FF78000 range across both fills | **yes** |

Mid: 0.65 (NORTH_STAR) was weighed and not proposed, because two of the three pistol rows and the Kooi placement are below it at ratios equal to or heavier than PX2's; 0.60 is the R9 / Kooi figure. High: 0.80 (first submission) raised to 0.85, because PX2 is a cam bow whose referred mass at brace is 0.49 g, which the compound range (78–86 %) and BAL-02's model (0.846) both speak to. The width of the band (0.35–0.85) is itself the finding.

## What I did not do or check

- Patents US 6,155,243, 7,891,348, 7,047,958: scans, no OCR, unread.
- Not read: the Outside magazine claim (login), Bergman and Kooi in *Antiquity* (403), Baugh's paper (certificate error), Brown lab notes (404), the Focus Camera Ballista bolt table (429). Rail-lube figure from a search summary only. Man Kung listings not fetched.
- The FF78000 PDF's text layer shifts values one line below their labels; I read the values in label order (80 lbs, 175 fps, 6 in, 19.5 in, 17 in, 1.3 lbs, 6.5 in, 100–120 grain), which is the only order consistent with the units. I did not render the page image.
- Whether the Adam 35–50 lb sheets were hand-shot too: not stated on those sheets.
- I did not derive a fill for the SCA prods from their dimensions; f 0.50 / 0.543 carried.
- Arrow drag between bow and chronograph ignored for every row.
- BAL-02's 0.846 is quoted from its branch report, not rerun; it is not audited.

## For the next lane

- BAL-02: carry η 0.35 / 0.60 / 0.85 at 154 gr and 0.55 / 0.68 / 0.86 at 230–260 gr next to the computed η. BAL-02's 0.846 at 154 gr sits on the high bound. The assumed loss terms total 2–9 % of E (hysteresis 3 % nominal, 1.5–5; rail 0–1.5; axles 0–3), not yet in BAL-02.
- BAL-03: the deciding question is how much of the bow's kinetic energy near brace reaches the bolt and how much stays as limb vibration and string stretch; the literature cannot answer it for a cam pistol at 1.3 gr/lbf. Damping fit η_loss = 4.86e-3 + 4.92e-5·f is extrapolated 24 × in strain.
- Calibration (doc §7): measured draw curve + chronograph with two bolt masses + a let-down curve.
- SUP: findings 1–4 above. NORTH_STAR not edited.

pytest: `python -m pytest -q -p no:cacheprovider` on e5da6ce (full suite, run once, alone, on WINDER; the report commit on top changes only ops/reports): exit 0, every test dot, no F or E, 100 %; warnings summary only (fastapi testclient deprecation). Took about 35 minutes; logged as an event.
