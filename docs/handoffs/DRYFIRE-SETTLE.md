# DRYFIRE-SETTLE: a dry fire pulls about 5050 N in the cable (4620-5350), not 3585; several parts yield and the cable may break

## Result (session 1, 2026-12-24, after audit 1)
Status: ready. All loads per side, `simulated` on `assumed` inputs; no dry fire has ever been measured.
- **One design load: cable 5050 N, band 4620-5350 N** (limb E 37, cord EA 313 kN). It replaces 3585 N and 4900 N. With it: string 2630 N, axle 4750 N, limb end 3920 N, each at its own instant.
- **Independent model** (`model.py`, no shared code with `free_check.py`): on the older inputs it gives 4903 N, the free model's 4838-4899 N. Energy kept within 0.07 %; half time step and finer meshes move the peak under 0.5 %.
- **Why the older two differ:** the 3585 N model makes two linked changes: it ties the cam to the limb and lends the cable's stretch to the string (string at 21 % of its stiffness). Cable, free / soft string only / tied cam only / both: 4903 / 3811 / 7511 / 3751 N. Neither alone is the reason; only both together keep the bow's total stiffness and give the older answer. The real bow has neither: the cam swings back 7 deg, the string goes nearly slack and the cable stops the limb.
- **At 5050 N rule 28 is not met:** over yield are the new cam (u 1.38 at the string post, 0.40 % permanent strain; 1.30 by the cable groove; a mark of the accepted kind), Tensioner (1.28, 0.29 %), knob lip (1.07-1.33), limb clamp (slot-face mark, accepted; cap's bore mouth 0.28 %); the knob screw bends through (1.10); the cable is over its assumed eye strength (1.06), so it could break.
- **How sure:** that the load is far above 3585 N, high (two separate models, checked against each other's assumptions). The value itself, about -8 / +6 %: cord stiffness and damping are not measured on his cord.
Nothing changed in the twin, the CAD, a limit or a test. Auditor first: README section 3 and `why.png` (reworked), `parts.md`, and the choice of loss 0.05.
Tests: `tests/test_line_endings.py` 4 passed.
Merge run of 09:35, 9 failures: main's own, not this branch's (docs only). 8 of them fail on a clean main (3c9c7e19) too, the ninth is in the run's red-main note: DRYFIRE-SIGN moved the shot loads (154 gr string 679.0 -> 656.5 N), the references are older. SHOT-SEAM repairs them.

## For Gabriel, in plain words
If the bow is ever fired without a bolt, the cable gets pulled about 40 % harder than we told you: roughly 500 kg instead of 365. The old calculation took two shortcuts: the cam and the limb always move together, and all the stretch is in the string, none in the cable. Without those shortcuts the string stops the cam first, the cam bounces back, the string goes loose, and the cable has to stop the limb almost alone. In a normal shot the new calculation gives slightly less load than before (checked at the cord's everyday stiffness, EA 222.5 kN; normal shots get their own task).
What holds a dry fire: the riser, the rear limb holders, the axles, the Tensioner's screws and the string. What does not, by calculation: the new cam, the Tensioner by the knob and the cable knob's lip bend a little for good, the limb clamps get small dents, the knob screws bend badly, and the cable itself might snap, because we only guess its strength. So "nothing breaks" is no longer something we can say: please treat a dry fire as something that can break the bow.
What we propose: make those parts a bit thicker or rounder where they are stressed, before you cut them; and pull one finished cable until it breaks, to know its real strength. A 2 g weight on the string would lower the pull by a fifth on paper, but it costs speed and the string would then hit the bolt guide, so we don't propose it.

## Numbers
| Quantity | Value | Limit / target | Margin or u | Label | Source file |
|---|---|---|---|---|---|
| Cable, dry fire, design | **5050 N** at 6.83 ms | - | was 3585 | simulated | `docs/dryfire/settle/runs.json` "real, cam t5, flat loss 0.05" |
| Low corner: EA 272, loss 0.1 / high: EA 340, loss 0.02 | 4620 / 5350 N | - | - | simulated | same |
| Outside the band: EA 222.5 / older damping 0.10 | 4350 / 4460 N | - | not the design cord / not defensible | simulated | same |
| String / axle / limb end, own peaks | 2630 / 4750 / 3920 N at 7.10 / 6.86 / 6.93 ms | - | - | simulated | same |
| At the cable's peak: string / axle / limb end | 0-350 / 4200 / 3620 N | - | - | simulated | same |
| Older model's two changes: soft string only / tied cam only / both | 3811 / 7511 / 3751 N | free 4903, its own 3585 | both +5 % | simulated | same, group "separate"; `why.json` |
| Cam free, 50 / 80 / 95 % of the cable's stretch moved to the string, same total stiffness | 5101 / 4672 / 4425 N | - | - | simulated | same |
| 190 gr shot, cable / bolt energy | 1240-1260 N / 14.4 J | sizing load 1376 N stays | > 11 J | simulated | same |
| Damping: fibre measured 0.01-0.03; used 0.05 | older 0.025 / 0.05 / 0.10 = 0.09 / 0.18 / 0.37 | - | only 0.025 defensible | measured (fibre) / assumed | README 4 |
| Published string force, normal shot | about 2x static; ours 2.1-2.9x | - | no dry fire published | measured, others' bows | README 5 |
| New cam, permanent strain: string post neck / by the cable groove | 0.40 % / 0.26 % | small mark accepted on the cams | yields | simulated, one density (linear u on two: neck 1.275 / 1.315, groove 1.302 / 1.299) | `parts_fe.json` |
| Tensioner in contact, elastic-plastic, at 5050 N | 0.29 % at the knob slot, 12 mm3 yielded, also at its root; none at 2525 N, 0.14 % at 4420 N | no yield | yields | simulated, one density | same |
| Clamp at axle 4750 N, mesh 0.40 / 0.28 mm: slot face over the bore | 0.14 / 0.22 % at a node (0.06 / 0.10 % in the element) | about 0.1 %, told up to 0.20 % (12-23) | mark; not converged | simulated | same |
| Clamp cap, mouth of the bore, same axle load and meshes | 0.289 / 0.278 %, over 0.1 % down to 2.4 mm deep | not named among the marks he accepted | yields | simulated, two meshes | same |
| The spot 0.15 mm under the dent's rim, same meshes | 0.58 -> under 0.10 % in tension | - | a mesh artefact, not a crack starter | simulated | same |

**Parts in one dry fire, u** (over 1 yields; cords: breaks). Full table: `docs/dryfire/settle/parts.md`.

| Part, spot | 3585 | 4620 | **5050** | 5350 | Verdict | Smallest change to try |
|---|---|---|---|---|---|---|
| New cam (CAM-TRACKS t5), string post neck | 0.93 | 1.17 | **1.38** | 1.37 | **yields** | thicker neck, larger round (CAM-FEET, at these loads) |
| Same, round by the cable groove | 0.93 | 1.19 | **1.30** | 1.38 | **yields** | larger foot round (same) |
| Tensioner, knob slot edge / rear corner | 0.91 / 0.82 | 1.18 / 1.06 | **1.28 / 1.15** | 1.36 / 1.22 | **yields** | about 1.2x thicker at the slot, larger rear fillet |
| Knob lip, rope wrap / cos law (upper) | 0.79 / 0.97 | 0.99 / 1.23 | **1.07 / 1.33** | 1.12 / 1.40 | **yields** | lip 1.15-1.25x thicker |
| Knob screw M6 12.9, bending through | 0.78 | 1.01 | **1.10** | 1.17 | **bends through** | M8, about 0.5 (room not checked) |
| Cable on 4777 N (eye) / 7200 N | 0.75 / 0.50 | 0.97 / 0.64 | **1.06 / 0.70** | 1.12 / 0.74 | **may break** | break test first; else 18 strands, 0.91 |
| Limb clamp, slot face / wall by the slot | 1.13 / 0.98 | 1.05 / 0.91 | **1.15 / 0.99** | 1.15 / 1.00 | mark, accepted 12-23 | slot 0.10 mm further out |
| Limb clamp cap, mouth of the bore | - | - | **0.28 % strain** | - | **yields**, solved at 4750 N only | larger bore-mouth round (DRYFIRE-PARTS) |
| String on 3091 N (cam post) | 0.57 | 0.72 | **0.85** | 0.84 | holds, at target | - |
| Rear limb holder / riser | 0.81 / 0.77 | 0.75 / 0.71 | **0.83 / 0.78** | 0.87 / 0.83 | holds | - |
| Cam axle / Tensioner M4 screws | 0.56 / 0.49 | 0.51 / 0.63 | **0.56 / 0.68** | 0.57 / 0.72 | holds | - |

The cam rows are solved at the loads of one instant: groove at string 150 / cable 5050 N, neck at 2630 / 2170 N. The string's peak at the post is a short wave: 2420-2630 N over the meshes and cams run. Tensioner, clamp and axle rows are scaled contact solves: estimates (the strains above are solved). The saved 12-20 cam is not judged again: it was already worse than the new one at 4900 N. The limb has no dry-fire u above 0.85 on record and is not solved here. The 4620 and 5350 columns use each run's own loads. The changes are hand estimates (bending goes with 1 / thickness squared), not solved.
**The rule broken**, ledger row 28 (real limit, Gabriel 12-03, 12-13, 12-22, 12-23): "One accidental dry fire: no yield, no fracture, at his real cord's stiffest: EA 313 kN [...] Accepted: the cams keep a small permanent mark, the knob screws may bend and are replaced after a dry fire; the limb clamps' slot face may keep about 0.1 % strain if no easy fix is found". Beyond what he accepted: Tensioner, knob lip, clamp cap's bore mouth, screw bending right through, cable. The cam's 0.40 % is a mark of the kind he accepted (1.22 % computed on the 12-13 cam, DRYFIRE-REJUDGE), but far over the 0.85 target.
**Does the cable eye deserve better data? Yes:** 4777 N is a retailer's strand figure times two assumed factors, and it alone decides between u 1.06 and 0.70.
**Cheaper ways to lower the load** (README 6): none works alone. 2 g on the string gives 3970 N but 12.7 J, and the string would reach the BoltGuide's cradle in every shot.

**A check on the finished bow, no dry fire** (190 gr shot): how far the string flies in front of its rest line. Older 3585 N model: **4.8 mm**; this model: **8.1-8.5 mm**; older free model 8.8 mm. Paper tabs every 1 mm in front of the string record it. It tests the mechanism, not the 5050 N itself.

**Typed loads for CAD-RESYNC-LAST (listed, not changed):** `px2_twin/effort/rows.json` design_case.dry_fire: Tp 1767.7 -> 2630, Ts 3584.8 -> 5050, axle 4675.9 -> 4750, clamp 3870.8 -> 3920 N; its label -> "cable 5050 N, 4620 to 5350"; `source_file` -> `docs/dryfire/settle/runs.json`. Same file: the notes giving validity "at 3585 N" for the Tensioner, knob lip and knob screw rows (the lip and screw chords stop at 3550 N: refit to 5350). Pins that follow: `px2_twin/effort/test_effort.py` (dry-fire u, lip line to 3590 N), `px2_twin/web/3d/test_twin_honest.py:152`. The shot loads stay. For the coordinator: rule 28's 3585 N in `run2/lock/0_rules_and_sources.md`.

## Decisions
- 2026-12-24 Decided: design load 5050 N; alternatives 4903 (older damping, rigid ends), 5350 (worst corner); why: best sourced damping and real supports, with the corners shown beside it.
- 2026-12-24 Decided: loss factor 0.05, constant with speed; alternatives 0.02 (bare fibre), 0.1; why: twisted waxed cord loses more than fibre, and no source supports the 0.18 that the older damping means here. The whole range moves the load by 4 %.
- 2026-12-24 Decided: EA stays 313 kN, his 12-22 load case.
- 2026-12-24 Decided: each part is judged at its own load's peak, the cam at the cable's instant; why: the string is nearly slack then, so adding both peaks would be wrong.
- 2026-12-24 Decided: no question to Gabriel; why: the limit is unchanged, and thickening parts is already allowed (12-21). He should be told that a dry fire can break the bow.
- 2026-12-24 Decided: the string weight is not proposed; why: speed, and it reaches the bolt guide.
- 2026-12-24 Decided: the reason is given as the older model's pair of changes, with the two separating runs shown (audit 1); before, only the cam was named and the softened string was not disclosed.
