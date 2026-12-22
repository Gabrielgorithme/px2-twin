# DRYFIRE-REJUDGE: Gabriel picked his real cord (EA 313 kN) as the dry-fire load; there only the cams, knob screws and knob lip pass yield

## Result (session 2, 2026-12-22)
Status: ready. **Gabriel answered G3: his real cord.** Parts keep their size, those close to the limit get small gains (DRYFIRE-GAINS,
queued), and after any dry fire he checks the cams and replaces the knob screws. On main: ledger #28, `lock/2_build.md`.
Decided: "real cord" in the picture is EA 313 kN, the top of the cord's band (272) x the sourced 1.15 for shot speed.
- **Real cord, EA 313, cable 3481 N:** over yield: cams u 1.89, knob screws 1.40 (hand bound), knob lip 1.01. Under: limb clamp
  0.94, Tensioner 0.90, rear limb holder 0.86 (these three miss the 0.85 target), riser 0.75, Tensioner mount 0.47.
- **EA 1200, 7381 N:** u 1.58-4.9 on cams, knob, screws, Tensioner, clamp, holder and riser; the knob screw bends through (factor 0.63) and the cable is at 1.03 of its assumed
  strength, so something would break. Only the riser clamp and the string keep a real margin.
- **Strictly, "no yield" is not met:** the cams yield even at EA 222.5 (u 1.63). Gabriel accepts the cams' mark and the bent screws
  (12-13, 12-22); the knob lip (1.01) is DRYFIRE-GAINS' first job. Nothing is shown to break at the real cord: cam plastic strain 1.22 % at 3443 N (FE-1212, 12-13 cam, yield 503, one density), screw bend-through factor 1.34.
- **Cam margin 1.3 (#26):** lost on all nine spots in a dry fire, 0.53-0.82 at EA 313, 0.61-0.96 at EA 222.5.
- **Normal 190 gr shot, one load: Ts 1415.7 N at limb E 37.** 1348.7 N was E 35 (reproduced exactly); 1404.3 N was E 37 on the old limb root.
  **The cam is just over its fatigue limit: u 1.00** (339 on 338 MPa), top edge of the R4.5 window corner, part (-1.14, 14.85, 0.6).
  Tensioner fatigue: slot edge 0.50 -> 0.53, rear corner 0.46 -> 0.48.
- Auditor, check first: `shot_load.json`, the lip and screw functions in `rejudge.py`, the post root (trial 7 geometry).

## Numbers
Stress MPa / u. Loads: `docs/dryfire/ea_load/ea_load.json`, E 37, true peak (3005 / 3173 / 3481 / 7381 N of cable). All spots, with labels and
notes: `docs/dryfire/rejudge/table.md` and `results.json`. Limits: ledger #24; 6061-T6 276 MPa; 12.9 screws 1100 MPa.

| Part, worst spot | EA 222.5 | EA 256 (x1.15) | EA 313 | EA 1200 | Label; does scaling hold | Geometry date |
|---|---|---|---|---|---|---|
| Cam, R4.5 window corner | 749 / 1.63 | 791 / 1.72 | 868 / 1.89 | 1841 / 4.00 | simulated, converged; linear only, yields | CAD 12-20, current |
| Cam, string post root | 731 / 1.59 | 767 / 1.67 | 852 / 1.85 | 1762 / 3.83 | same | trial 7, 12-12; root unchanged |
| Cam, H1 cable boss root | 712 / 1.55 | 752 / 1.63 | 825 / 1.79 | 1749 / 3.80 | same | trial 18, 12-14; root unchanged |
| Tensioner, knob slot edge | 362 / 0.79 | 378 / 0.82 | 413 / 0.90 | 875 / 1.90 | simulated; contact, scaled above 3245 N | CAD 12-22, current |
| Tensioner, rear corner | 344 / 0.75 | 363 / 0.79 | 399 / 0.87 | 845 / 1.84 | simulated, converged; linear | CAD 12-22, current |
| Cable knob, thin lip | 418 / 0.91 | 434 / 0.94 | 463 / 1.01 | 893 / 1.94 | simulated, clamp assumed; not valid at 1200 (head lifts) | 11-30 export; part unchanged |
| Knob screw M6x20, 12.9 | 1375 / 1.25 | 1434 / 1.30 | 1543 / 1.40 | 5427 / 4.93 | assumed, hand upper bound; head lifts at 1200 | CAD 12-22 |
| Limb clamp, axle bore end | 375 / 0.82 | 396 / 0.86 | 433 / 0.94 | 911 / 1.98 | simulated; contact, scaling reads high | 12-14, current |
| Rear limb holder, slot corner | 208 / 0.75 | 219 / 0.79 | 237 / 0.86 | 502 / 1.82 | simulated, converged; its M4 slip | 12-05 STEP, unchanged |
| Riser, window end | 301 / 0.65 | 317 / 0.69 | 344 / 0.75 | 728 / 1.58 | simulated, converged; linear | 12-05 STEP, unchanged |
| Tensioner mount, two M4x12 | 0.41 | 0.43 | 0.47 | 1.00 | assumed, hand; slips, then shear | CAD, unchanged |

**M4 mount.** The list asks for **12.9**, from his kits ("maybe" buy K14), so the grade in hand is not confirmed. Every grade slips in every dry fire.

| After the slip | EA 222.5 | EA 256 | EA 313 | EA 1200 |
|---|---|---|---|---|
| Shear margin 12.9 / 10.9 / 8.8 | 2.46 / 2.10 / 1.43 | 2.33 / 1.99 / 1.36 | 2.13 / 1.82 / 1.24 | 1.00 / 0.86 / 0.58 |
| Bearing in the riser lip, MPa (u on plain yield 460) | 141 (0.31) | 149 (0.32) | 164 (0.36) | 348 (0.76) |

| Normal shot, 190 gr, EA 222.5 (simulated) | E 35 (old) | E 37 | Limit |
|---|---|---|---|
| Cable / string half / axle, N | 1348.7 / 615 / 1729 | 1415.7 / 646 / 1814 | - |
| Cam u, fatigue | 0.955 | **1.00** (1.02 with the x1.15 cord) | 338 MPa |
| Tensioner u, slot edge / rear corner | 0.50 / 0.46 | 0.53 / 0.48 | 338 MPa |

**Cam, what would bring it down** (for CAM-STRONGER, already queued; it needs -15 % at the window edge for u 0.85, -23 % for margin 1.3):
- Window edges (1.00): a thicker raised floor. FE-1212 measured about -11 % per 0.1 mm at z 0.4-0.5, so roughly +0.15 mm (estimate beyond z 0.6).
  The string side is blocked by the track and T-cutter plane at z 0.6.
- H1 root (0.99) and post root (0.97): a wide, low blend in place of R0.5; -14 % / -13 % needed. The same change at the hub gave -36 % on screens.
- Floor-to-lobe round (0.98): R0.75 away from the track, a few %. The peak there is compression, where the check is on the safe side.

## Decisions
- 2026-12-22 Decided: real cord = 313 kN; alternative 256 (nominal 222.5 x 1.15). His rule asks for the worst end of the band, and the cord's stiffness
  is not measured. All four loads are in the table.
- 2026-12-22 Decided: EA 1200 at its true peak, 7381 N. The rule was first judged at 3690 N, the brace crossing, half the real peak.
- 2026-12-22 Decided: knob lip from AS-SIZE-FE's combined solves (463 MPa), not BOW-PAPER's sum of two separate peaks (538-593), which adds peaks that sit apart.
- 2026-12-22 Decided: knob screw head counted as seated at EA 313 (friction 0.2 on the cone, assumed). With no friction it lifts at the low end of
  5.0-5.6 N·m: 2559 MPa, u 2.33. Kept visible in the table.
- 2026-12-22 Decided: geometry checked by file hash and recorded volume, no SolidWorks: the live files match the 12-21 read, or the 12-22 Tensioner save.

## Next steps
None here; for the coordinator:
1. CAM-STRONGER should use Ts 1415.7 N. `test_bolt190_cad_cam_fatigue_factor` still uses 1404.3 N; at 1415.7 its factor is 0.998, under its
   1.0 line. The test's load is the coordinator's call; nothing was changed here.
2. The cam bearing's shot figure used the E 35 load too: axle 1728.6 -> 1814 N, so Koyo HK0608 u 0.886 -> 0.93 (C0 1.95 kN) and the SKF
   spare 0.999 -> 1.05 (simulated load / catalogue rating). `SHOPPING_LIST.md` still has the old figures. The Koyo choice stands (ledger #27);
   the spare now sits over its static rating at every 190 gr shot.
3. `SHOPPING_LIST.md` says to replace a knob screw after a dry fire only if it is bent; Gabriel's answer is to replace them. Its M6x20 row also
   allows 10.9, whose bend-through factor at EA 313 is 1.10-1.17 against 1.34-1.40 for 12.9 (assumed, hand).
