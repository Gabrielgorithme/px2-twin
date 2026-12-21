# DRYFIRE-EA-LOAD: at shot speed the cord is about 1.15x stiffer; a dry fire loads the cable to 3005-3481 N at its true peak

## Result (session 1, 2026-12-21)
Status: ready.
Decided: factor 1.15 (band 1.04-1.25) from fibre and yarn tests; the past-brace fault repaired in `past_brace.py`; limb
E 37 GPa (design case) as the main table, E 35 beside it. The load case is not chosen: it is Gabriel's (G3).
- **Factor: 1.15, band 1.04-1.25, `assumed (sourced)`**, fibre data applied to a cord. Two independent yarn tests give
  1.14 (Cambridge, SK76) and 1.15 (Imperial / Oxford, SK75) from the slow test to the 8-25 1/s the cord sees here.
  No bowstring data exists. Quotes and links: `docs/dryfire/ea_load/SOURCES.md`.
- **Fault:** p2_sized moved to the crown + TPU limb root on 12-17 (LIMB-TWIN); `past_brace.py` still solved the old
  rigid-clamp limb, so poses and family were two different limbs. It now uses draw_force's own root table and tip grip.
- **Check:** on DRY-LOADS' build (b6a9d064) it returns DRY-LOADS' EA 222.5 row within 0.0004 %.
- **Loads (simulated, E 37, true peak, cable Ts):** 3005 N at EA 222.5, 3245 at 272, 3481 at 313 (272 x 1.15), 7381 at
  1200. Step and half step agree within 0.005 %.
- **The scaled peaks in TENSIONER-RESOLVE are low:** 2798 / 3117 N there, 3005 / 3245 N here (+7 / +4 %). Its loads
  are labelled E37, but 1466.3 / 1661.3 N are exactly this model's **E35** crossing values (E37: 1497 / 1697 N). The twin
  runs p2_sized's preset, E 35.
- Auditor, check first: `_shooter` in `past_brace.py`, SOURCES.md S1 (read off a plot) and the band.

## Numbers
Per side, N, all `simulated` on assumed inputs (EA, masses, damping, limb E), dt 0.25 us. Tp one string half, Ts one
cable, axle = cam on its pin, tip = tip assembly on the limb. Source: `docs/dryfire/ea_load/ea_load.json`.

| limb E 37 | EA kN | crossing Tp / Ts | axle | tip | **true peak Tp / Ts** | axle | tip | Ts peak / crossing |
|---|---|---|---|---|---|---|---|---|
| build's cord | 222.5 | 683 / 1497 | 1902 | 1605 | **1470 / 3005** | 3935 | 3285 | 2.01 |
| top of band | 272 | 776 / 1697 | 2159 | 1821 | **1584 / 3245** | 4237 | 3540 | 1.91 |
| top x 1.15 | 312.8 | 847 / 1849 | 2355 | 1984 | **1712 / 3481** | 4534 | 3753 | 1.88 |
| lock's case | 1200 | 1884 / 4082 | 5220 | 4383 | **3542 / 7381** | 9544 | 7939 | 1.81 |
| build's x 1.15 | 255.9 | 747 / 1634 | 2078 | 1753 | 1543 / 3173 | 4145 | 3463 | 1.94 |
| top x 1.04 | 282.9 | 796 / 1739 | 2212 | 1865 | 1619 / 3293 | 4297 | 3591 | 1.89 |
| top x 1.25 | 340 | 892 / 1946 | 2478 | 2088 | 1793 / 3654 | 4757 | 3939 | 1.88 |
| bottom of band | 140 | 504 / 1110 | 1405 | 1190 | 1233 / 2464 | 3253 | 2709 | 2.22 |

| limb E 35 | EA kN | crossing Tp / Ts | axle | tip | true peak Tp / Ts | axle | tip |
|---|---|---|---|---|---|---|---|
| build's cord | 222.5 | 670 / 1466 | 1864 | 1573 | 1418 / 2906 | 3802 | 3175 |
| top of band | 272 | 760 / 1661 | 2114 | 1783 | 1546 / 3137 | 4089 | 3417 |
| top x 1.15 | 312.8 | 829 / 1810 | 2305 | 1942 | 1671 / 3401 | 4428 | 3666 |
| lock's case | 1200 | 1840 / 3986 | 5097 | 4280 | 3450 / 7196 | 9303 | 7739 |

| Check | Value | Limit | Label |
|---|---|---|---|
| DRY-LOADS row reproduced, crossing and peak | 0.0004 % worst of 8 loads | - | simulated |
| Step 0.5 against 0.25 us, all 16 rows | 0.005 % worst | agree (ledger row 13) | simulated |
| Energy closure, worst row | 0.6 mJ | 16 mJ (0.1 % of 16.3 J) | simulated |
| First pose against the family's brace | 6e-10 mm; 36 limb points in both | - | simulated |
| Virtual work of the poses, to beta -10 mm | 2.1 % worst pose step | - | simulated |
| Seam width 0.5-2 mm, poses every 1 mm, held mass | 0.01 %, 0.02 %, +0.7 % on the peak loads | - | simulated |
| Peak not cut by the run's early end | 0.0 % on all rows | - | simulated |

**What it does to the Tensioner** (the one part with a current-CAD solve: wing 108.5 MPa/kN, u against 460 MPa no
yield; scaled, E 37, true peak): u 0.71 at EA 222.5, 0.77 at 272, **0.82** at 313, 0.86 at 340, 1.74 at 1200. Its root
0.6 mm from the edge (125.6 MPa/kN): 0.82 / 0.89 / **0.95** / 1.00 / 2.02, over the 0.85 target from 272 up. The other
dry-fire parts (cam posts, knob, limb clamp, riser) were not re-judged here.

**For G3** (derived on assumed inputs): fibres perfectly straight and equally loaded would give this cord EA 320 kN in a
slow test and 369 kN at shot speed (400 at the band's top). EA 1200 kN is about three times what it can reach.

Rules: ledger row 28 (one dry fire, no yield and no fracture: real limit; load case waits for him), row 13 (step and
half step agree: real limit). No limit, test threshold, twin value or established file was changed.

## Decisions
- 2026-12-21 Decided: factor 1.15 from the 1e-3 1/s tests, where both yarn studies measure the 113-116 GPa the EA band is
  built on. A home test with weights held for minutes would need about 1.4 instead (creep, SOURCES.md).
- 2026-12-21 Decided: HMPE rope data (1.42) stays out of the band: its rise is all below 1e-3 1/s, creep in the slow test.
- 2026-12-21 Decided: repair in `past_brace.py` on draw_force's stored root table, not a second root model. The rigid-limb
  path gives the same numbers as before. New test: poses on p2_sized's root start on the family's brace.
- 2026-12-21 Decided: runs end at 8.5 ms. The first stop is over by about 8 ms; the rebound after it is not modelled and
  can run the slack string off the table (as in DRY-LOADS A.2). `simulate`'s own early end was checked to cut no peak.
- 2026-12-21 Decided: TENSIONER-RESOLVE's files are left as they are; its E37 label and scaled peaks are corrected here.

## Next steps
None for this task. Gabriel chooses the dry-fire load case (G3) from the table above.
