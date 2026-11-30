# PX2 Trigger & Latch v3 — Gate 4 hand-off to CAD

2026-11-30. Spec: `data/cad_snapshots/trigger_v3_spec_B.json`. It holds the generator, the parameters and the profiles, and its `handoff` block repeats every number below. Preset: `trigger_v3_candidate`. Picture: `04_handoff_parts.png`. Frame B (mm): x forward, z up, y lateral. Angles are CCW from +x in the x–z view. Sketch with true lines and arcs. The profiles in the spec are only for checking.

## Parts and materials
| Part | Stock | Inserts / pins (buy) |
|---|---|---|
| Nut | 7075-T6, **6.6** thick | SK5/1095 blade 0.65 × 3.05 × 6.6, ground face |
| Sear | 7075-T6, 3 plates: centre **7.0** (y ±3.45), cheeks **2 × 1.75** (\|y\| 3.55–5.30) | ISO 8734 Ø3×10 (nose), Ø2×6 (tail), Ø1.5×10.6 (plate lock) |
| Trigger | today's TriggerLeft/Right (2 × 5.25, 3.75 steps kept) | SK5/1095 blade 0.65 × 2.58, ≥ 6.5 wide, centred on y 0 (pocket spans both halves) |
| Pivots | Ø3 H7 reamed in nut, sear and trigger. Ø3 h6 hardened ground pins held in the plates | one Ø3 H7 machine reamer |

## Sketch dimensions (B)
**Nut**: pivot (−185.99, 16.00). CAD NutV2 outline, with four changes:
- Periphery arc R8.00 about the pivot, from −159.22° to −107.22°.
- Notch recess from −204.22° to −159.22°: material outside R3.30 and in front of the insert face is removed.
- Catch insert face through (−192.072, 13.692), face normal 92.50°. Insert runs 1.60 inboard of that point and 1.45 outboard (3.05). Pocket 0.50 deep, so the face stands 0.15 proud. Square ends, engrave + file.
- Closer face (front, at (−180.67, 15.61)) set back **0.06**.

**Sear**: pivot **(−195.436, 9.590), new plate hole** (today (−195.093, 14.313)). Boss R3.05.
- Centre plate: boss, tangent lines, seat R2.00 about the tail dowel (−199.935, 0.122). The Ø2 dowel stands 0.6 proud of the seat toward the trigger. Front edge trimmed by the arc centre (−189.02, −1.10), R9.40 (midarm keep-out).
- Cheeks: boss, tangent lines, R3.30 about the nose dowel (−192.137, 15.191). Nothing in front of x −188.60.
- Lock lobe on all three plates: R2.30 about the lock pin (−199.477, 11.061), tangent to the boss.
- Levers: pivot→nose dowel 6.500, pivot→tail dowel 10.482.

**Trigger**: pivot (−215.89, 6.00). Today's outline, with four changes:
- Insert face through (−198.971, −0.144). Face normal 164.54°, face direction 74.54°. Insert 1.60 below the contact and 0.98 above (top edge = blade spine, stoned R0.1). Pocket 0.50 deep, square ends, engrave + file. **7075 stays 0.15 behind the face within R3.5 of the contact.**
- Pad behind the insert (backing 1.2). A bridge (two R1.6 lobes) runs under the tail dowel into today's body. The pad tip is cut by the line through (−195.798, −3.798), direction (0.817, 0.577).
- **Web under the hook** (filled after your review): material between the pad, the bridge and the body, down to the line through (−208.00, −10.79) with direction (0.877, 0.481), i.e. the midarm keep-out. Hull vertices are at (−211.5, −10.9), (−208.0, −10.79) and (−197.0, −4.75). The tail dowel's whole coupled motion + 0.3 stays clear.
- Clearance for the sear's motion: today's outline minus the swept sear + 0.3, per the spec profile. This only touches the area right around the hook.
- Pivot→contact radius 18.000.

All parts: edge break 0.1 (verified 0.05–0.20). Milled inside corners ≥ R1.05 (Ø2 mill). Sharper corners only on the two insert pockets.

## Assembly
- Inserts bonded (DP460 / EA9492). Every load presses the insert into its pocket.
- Nose and lock pins: press fit. Tail dowel: bonded in its seat.
- Trigger return spring **150 N·mm** at rest. Sear spring **15 N·mm**.

## Plate / neighbour requirements (CAD agent)
| # | Requirement | Why |
|---|---|---|
| P1 | Sear pivot hole Ø3 H7 at (−195.436, 9.590) in both plates. Delete today's hole. | new layout |
| P2 | MidPlateV2 inner faces at \|y\| ≥ 5.5 for x ≤ −189.5, as CAD_CHANGES says. Today's CAD still has material at \|y\| 3.5–5.5 there. | today's 10.5 parts already need it; 168 mm² (trigger), 89 mm² (cheeks) overlap in the export |
| P3 | Local relief to \|y\| ≥ 5.6 forward to x −188.2, z 12.0–18.0, R ≥ 1 corners | sear cheek nose swept over −34…+2° (+0.3) |
| P4 | Nut 6.6 in the 7.0 gap (0.2 per side) | D2 |
| IF-1 | **Decide what closes the nut.** At the rear pin, in the nut's band (\|y\| ≤ 3.3), the export has only the midarm eye (R 3.97, y −2…3). The twin's closer is the closer-rod bushing. Today's NutV2 already overlaps the eye at the rear stop (1.1 mm², 0.95 deep); this nut at −5.5° overlaps it ≈ 1.6 mm² (0.5 more). | pre-existing; affects R12 numbers |
| IF-2 | The midarm pocket must clear the trigger finger blade near the rear stop: today's trigger overlaps it by 25 mm² at 0° (the tooling agent saw first contact at rear pin −181.68). The new trigger turns only 0–5.2° there during cocking (today's goes to 23.7°). | pre-existing |
| IF-3 | Trigger vs TriggerSpringSupport gap 0.39 at 4.3° (R13 asks ≥ 0.5). Same outline as today. | pre-existing |
| — | Safety pin: deferred (your call). The 0.15 mm lug is coded (`safety_lug`). | |

## Verified (Gate 3, `03_tolerances.md`)
- Tolerance bands (D12): insert faces ±0.08, dowels ±0.02, outlines ±0.02, edge break 0.05–0.20, pivots ±0.02 (part) ±0.02 (plate) + H7/h6, μ 0.05 and 0.30.
- Nominal (μ .05 / .15 / .30), all PASS and converged (R14): break 2.38 / 3.38 / 3.88°, pull 18.6 / 27.7 / 37.3 N, hold −4.68°, R1 1.38, R3 0.94, R4 0.57 / 0.41 / 0.33, nut overtravel −5.5°, push 26.2°.
- Monte Carlo, 300 as-built instances: all rules pass at μ 0.15, except R3 on 7 stack outliers (0.75–1.04).
- Dry μ 0.30: R4 fails on 10/300 (min 0.282) and R7 on 11/300 (4.125°). **Oil the sear–trigger contact.**
- The twin counts a 0.03–0.04 mm string-seat squeeze (CAD NutV2) as interference in 26 % of instances, under its 0.05 limit.
