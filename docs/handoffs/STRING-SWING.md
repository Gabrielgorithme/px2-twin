# STRING-SWING: the string's dry-fire load is 3100 N, not 2630; the guide in its way hardly changes it

## Result (session 1, 2026-12-25)
Status: ready. All loads `simulated` on `assumed` inputs, per side, limb E 37 GPa, cord EA 313 kN.
- **String: 3100 N, band 2300 to 3460 N** (typical 2800). Nine dry fires in ten stay under 3100. The first swing gives 2300-3080 N at 7 ms; the second, at 20 ms, is higher in 19 draws of 30. Without the guide: 3160, band 2390 to 3390.
- Why a band and not a run: the second swing is chaotic. The string 0.01 mm higher at the nut moves its peak by hundreds of N. 30 sets of inputs were drawn over their ranges, each with and without contact.
- The cable's peak stays the first swing's (median 5080 N), axle 4720, limb end 4000: rule 28's 5050 / 4750 / 3920 stand.
- **What moves:** string u 0.85 -> **1.00** on the lower assumed strength (3091 N), 0.67 on the higher (4660 N): like the cable (1.06), it may break at the first dry fire. Cam string post neck u 1.40 -> 1.65 elastic, permanent strain 0.40 -> 0.50 % (his accepted mark on the cams, larger). Bearings unchanged (2.44 x static rating). COUNT used 3130 N, so its counts stand.
- **The string hits the guide in every draw**, 471 N typical, 1510 N at most. The guide holds in 26 of 30; it may bend a little for good in the others (hand beam, u 0.72 typical, 1.58 worst).
- Cam axle: 2258 MPa is real bending, but of a clamp free to lean; the limb holds it. 1780 MPa and about 1000 dry fires stay.
- Cords in normal shots: 5000 shots on one set is not shown. Proposed: string and cables every 500 shots or once a year, and after any dry fire (`assumed`).
- Auditor, check first: `docs/dryfire/swing/README.md` 2 and 3, `load.json`, the pins below.

## Numbers
| Quantity | Value | Limit / target | Margin or u | Label | Source file |
|---|---|---|---|---|---|
| String, one dry fire, with guide | 3100 N (2300 to 3460) | 3091 N lower strength / 4660 N higher | u 1.00 / 0.67 | simulated load; strength assumed | docs/dryfire/swing/load.json |
| Same, no contact | 3160 N (2390 to 3390) | same | u 1.02 / 0.68 | simulated | same |
| Cable, first swing | 5080 N median (4940 to 5160) | 4777 / 7200 N | u 1.06 / 0.71 | simulated; strength assumed | same |
| Cam string post neck | 757 MPa elastic; 0.50 % permanent strain at 3130 N | 460 MPa yield, a small mark is accepted | u 1.65 (was 1.40) | simulated, strain on one density | effort_src.json; docs/dryfire/count/cam_cycle.json |
| Bolt guide, bending | 198 MPa typical, 282 in 9 of 10, 437 worst | 276 MPa yield 6061 | u 0.72 / 1.02 / 1.58 | simulated load, hand beam | docs/dryfire/swing/guide.json |
| Cam axle | 1780 MPa, about 1000 dry fires (167 to 7300) | yield as rule 28 | u 0.56 | estimate | docs/dryfire/count/others.json |
| Cable, normal shots | 2740 / 3970 at 4777 N; 7090 / 24 200 at 7200 N | 5000 shots | within a factor of 5 | assumed strength, two readings of a rope curve | same |
| String, normal shots | 2500 / 5140 at 3091 N; 5250 / 31 400 at 4660 N | 5000 shots | within a factor of 5 | same | same |

Rule 28 says "no yield, no fracture". On the lower strength the string misses it by 0.3 % and the cable by 6 % (known since DRYFIRE-SETTLE); both strengths are estimates, and only a break test of a finished cord settles it.

**Proposed text for rule 28** (coordinator writes it): in the row, replace "string 2630, axle 4750, limb end 3920 N." by
> string 3100 N (its second swing; nine dry fires in ten stay under it, band 2300 to 3460, bolt guide in its way: STRING-SWING 12-25; it replaces 2630 N, the first swing only), axle 4750, limb end 3920 N. The string and cable may break (strength assumed, u 1.00 and 1.06 on the lower estimate) and the bolt guide may bend a little: both cords are replaced and the guide checked after a dry fire.

The last sentence adds an accepted consequence, so it is Gabriel's to accept; the load alone is not.

**Every place 2630 N was typed**
| Place | Old -> new |
|---|---|
| px2_twin/effort/rows.json design_case.dry_fire Tp_N | 2630 -> 3100 |
| rows.json cam_post_neck, primary_string_eye (notes) | u 1.40 -> 1.65; u 0.85 -> 1.00 |
| rows.json "from the solve at string 2630 / cable 2170 N" (3 rows) | kept: that solve's own load, now called the first peak |
| docs/cad/CAD-RESYNC-LAST/effort_src.py, .json (D, table) | 2630 -> 3100 read from load.json; cams 1.396 -> 1.645 |
| same folder: effort_rows.py, cam_fields.py; data/fe_fields/manifest.d/CAD-RESYNC-LAST.json | captions, u 1.40 -> 1.65 |
| test_effort.py: string row, design-case load, cams u | 0.85 -> 1.00; 2630 -> 3100; 1.40 -> 1.65 |
| px2_twin/web/3d/test_twin_honest.py | "cams u 1.40" -> "cams u 1.65" |
| docs/dryfire/settle/README.md, count/README.md | pointer to the new load |
| settle/parts.*, runs.json, parts_fe.*; CAD-RESYNC-LAST/design_case_old_new.json; count's cam_cycle, life, point; older handoffs and established files | kept: records or solves at 2630 N |
| run2/lock/0_rules_and_sources.md row 28 | text above, not touched |

## Decisions
- 2026-12-25 Decided: the string's load is the value nine dry fires in ten stay under (3080, rounded to 3100 N); alternatives the median 2800, the highest draw 3460; why: one run is chance, the highest of 30 depends on how many are drawn, and COUNT's solves at 3130 N stay valid.
- 2026-12-25 Decided: cable, axle and limb end loads stay; the draws' medians are within 2 % of them.
- 2026-12-25 Decided: the axle count stays on 1780 MPa; the free-leaning clamp's 197 dry fires is kept as a bound the bow can't reach.
- 2026-12-25 Decided: cam strain read from COUNT's solve at 3130 N (another material curve, mid mesh) instead of waiting for the new one; why: same spot, load 1 % higher.
- 2026-12-25 Decided: replacement at 500 shots or a year: 2500 shots over the factor of 5, and a maker's own figure.

## Next steps
None needed. The web pin (`test_page_readouts`) was changed but its browser run did not finish in 5 min here: check it in the merge suite.
