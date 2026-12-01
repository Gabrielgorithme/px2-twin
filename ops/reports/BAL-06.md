# BAL-06 Launch efficiency: what the 65 % assumption rests on
Branch `task/BAL-06`, 2 commits, 2026-12-01. Documents only.

## Result

`docs/ballistics/efficiency_evidence.md` (the evidence and its reasoning), `docs/ballistics/efficiency_evidence.csv` (44 rows: 38 usable, 5 unusable, 1 PX2 reference) and `docs/ballistics/efficiency_evidence_build.py` (it writes the CSV from transcribed source figures; reproducible).

| evidence set (all `assumed`) | rows | η range | 65 % is |
|---|---|---|---|
| all usable rows | 38 | 0.53–0.82, median 0.67 | at the median (14 of 38 below) |
| Ek Cobra R9 / RX, manufacturer figures, f 0.50 (f 0.532) | 2 | 0.630 (0.593) / 0.752 (0.707) | between them |
| recurve hand bows with a measured curve (Adam Archery) | 14 | 0.57–0.70 | at the median 0.65 |
| SCA crossbows, measured force, stroke and chronograph (Prescott / Faust) | 22 | 0.53–0.82 (f 0.50) | below the median |
| compound bows, stated by magazines, no method | no rows | 0.78–0.86 | below the range |

Findings for the supervisor (NORTH_STAR not edited, no preset, limit or check changed):
1. **65 % is the median of the evidence.** For PX2 at 154 gr it is on the optimistic side. The bolt is 1.33 gr/lbf, lighter per unit of force than every usable row (1.7–28). η falls with bolt mass in every source that varies it. 90 % of PX2's referred mass is at the tips, which Kooi (1983) names as disadvantageous with an elastic string.
2. **The Cobra R9 row in NORTH_STAR §3 (240 fps, 155 gr, 27 J) does not match the manufacturer.** Ek's page gives 220 fps with 165 gr, 24.05 J. NORTH_STAR's named source returns 404. At the manufacturer figure, the "Cobra class" aim needs 37 J stored at 65 %, not 41 J. The "classic 80 lb pistol" row could not be traced; taken as printed it implies η 0.34–0.41.
3. Proposed BAL-02 bounds at 154 gr: **low 0.55, mid 0.65, high 0.80** (reasons in §6 of the document). An η that BAL-02 computes outside them is a finding.

Noticed and handled within the task: Prescott's published "efficiency" m/(m+M) is not KE over stored energy. It folds all losses that do not scale with bolt mass into the back-solved energy. The document separates the two (0.69 against 0.57 on bow A) and turns that into the two-bolt chronograph plan (§7).

## Acceptance

1. **Table of crossbows and bows with stored energy and bolt energy, sources, read vs computed, labelled assumed: PASS.** The NORTH_STAR three are all present: R9 usable from the manufacturer, the NORTH_STAR R9 figures and the classic 80 lb listed as unusable (source not found again), Ballista BAT unusable (cam curve unpublished). Two more pistols (Cobra RX usable, Man Kung MK-80A4 unusable), 11 measured crossbows and 14 measured recurve curves. Test-report rows say "the source's measurement"; none is called PX2 `measured`. No pistol or compound crossbow with a published curve was found; three patents that may hold curves are scanned images and were not read. Shown by `python docs/ballistics/efficiency_evidence_build.py` (prints every row) and the CSV columns `sources`, `source_kind`, `stored_how`, `usable`, `provenance`.
2. **Efficiency range, mass ratio, where 65 % sits, unusable rows listed: PASS.** 0.53–0.82, median 0.67. Mass ratios: gr/lbf and g/J for every row, Prescott's effective mass 5–35 g against 62–78 g bolts, Kooi's η against arrow mass. No pistol source publishes a moving mass. Document §2 and §3.
3. **Loss terms with magnitudes, sources, and which BAL-02/BAL-03 compute: PASS**, with two terms weakly sourced. Limb and tip KE 7.3 %, string KE 8.4 %, extra potential energy 3.6 %, string elasticity −3 points (Kooi). Hysteresis 1.5–5 %, from a measured pultruded glass/epoxy loss factor (Jamaludin 1992). Rail friction: no controlled source; under 1.3 % from a review seen only in a search summary. Axle friction: no source found, `assumed` 0–3 %. Vibration: the residual (1 − η)E. Document §4.
4. **Low/mid/high bounds with reasons; 65 % not edited; finding stated with numbers: PASS.** Document §3 and §6. `git diff origin/main --stat` shows only new files under `docs/ballistics/` and this report.
5. **BAL-01 referred mass quoted as not audited; nothing under px2_twin/sims changed; pytest green.** BAL-01 is in `needs_audit` after two reworks and not merged. Quoted from branch `task/BAL-01` as not audited: 160.57 g at full draw, 74.13 g at 100 mm, 14.41 g at 50 mm. `git diff origin/main --stat -- px2_twin/` is empty. pytest: see the last line of this report.

## Assumptions

- Curve shape where none is published: linear from brace (f 0.50) for recurve crossbows and the SCA prods. Alternative f 0.532, the mean of the 14 measured Adam recurve curves taken from brace (8 in) to 32 in. `assumed`.
- Adam stroke taken from 8 in to 32 in (the last tabulated point). The sheet lists the draw length as 31 in. η on those rows is the sheet's own number and does not depend on this choice; only f does.
- Prescott bolt masses "about" 77.96 g and 62.38 g, as the source gives them. Crossbow C taken at the printed 92 lb; the effect of the 102 lb correction is given.
- Classic 80 lb row: bolt mass taken at the 110 gr middle of the 100–120 gr range; the extremes are in the notes.
- BAT bolt masses implied from the printed speed and KE.
- Hysteresis: Jamaludin's rod data extrapolated below its 70–320 Hz range and applied to strips. The share of the loop paid at launch is a judgement (1.5–5 %).
- PX2 reference: 517 N, 19.8 J, 145.6 mm (`simulated`, STR-01); bolt 9.979 g (`assumed`).

## Alternatives considered

The 50–60 % low bound was weighed. 0.50 would include the worst SCA row (UHMW on bow A at f 0.532: 0.498). 0.55 was picked because it sits below the 10th percentile (0.567–0.575) and still covers the R9 at the measured recurve fill (0.593). The extra margin is for PX2's lighter bolt per lbf. For the high bound, 0.85 (the top of the compound claims) was rejected: those bows shoot arrows 3.8 times heavier per lbf, and no pistol row exceeds 0.75.

## What I did not do or check

- Patents US 6,155,243, 7,891,348 and 7,047,958 were downloaded as scans; no OCR was run, so any curve in them is unread.
- Not read: the Outside magazine 87–89 % claim (login wall), the Bergman and Kooi paper in *Antiquity* (403), Baugh's efficiency paper (certificate error), the Brown University lab notes (404), the Focus Camera Ballista bolt table (429). The rail-lube figure comes from a search summary only.
- NORTH_STAR's tenringarchery and FF78000 sources were not found again; I did not decide which R9 figure is true beyond preferring the manufacturer's.
- No compound crossbow row: no published curve found.
- Arrow drag between bow and chronograph is ignored for every row. Prescott's chronograph was close to the bow; the Adam distance is unknown.
- I did not check the Adam sheets' area-under-curve integration (their stored-energy values are used as printed).

## For the next lane

- BAL-02: carry η_low 0.55, η_mid 0.65 and η_high 0.80 next to the computed η at 154 gr, and report all three at each bolt mass of the sweep. The assumed loss terms total about 2 to 9 % of stored energy: hysteresis 3 % nominal (1.5–5), rail 0–1.5, axles 0–3. The terms BAL-02 must compute are limb, tip, cam and string KE and string stretch. A rigid-string model is known to give 95 % (BAL-01 §5).
- BAL-03: needs a damping model (fit to η_loss = 4.86e-3 + 4.92e-5·f), rail and axle μ (`assumed`), and pin radii from the CAD.
- Calibration plan (document §7): a measured draw-force curve plus chronograph shots with two bolt masses separate mass-scaled losses from fixed losses and check BAL-01's referred mass.
- SUP: the two NORTH_STAR §3 discrepancies above.

pytest: `python -m pytest -q` on c360782 (full suite, run once, alone, on WINDER): no failure or error, only the fastapi testclient deprecation warning; the quiet output prints no summary count. It took over 10 minutes. The task notes allow it, but it is slow.
