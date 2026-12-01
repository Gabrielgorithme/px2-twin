# Shipped presets before and after TRIG-01 (audit TRIG-01.1, N1)

Written by `python docs/trigger_v3/preset_results.py n1` (TRIG-18). Do not edit by hand: run the command again.

Every number is `simulated`: the 2D latch twin (rigid parts, Coulomb friction, quasi-static), one full run of
`latch_contact` per preset with its own upstream sims, at the preset's own friction and steps. Frame B, mm, N, deg.

- before: `d2976cb52e` (`origin/main` before the merge of TRIG-01, the base of audit TRIG-01.1). The break was found by
  the stepping loop of `relax()` and reported on the output grid (0.25 deg, 0.125 for the candidate).
- after: `a87b21e662`. The break comes from the contact-constrained statics on a 2^-12 deg lattice; the candidate's
  sear-trigger contact is exact (true circle on true lines and arcs); the presets without generator features
  (the three old ones and `asbuilt_2026_11_30`) keep the polygon contact.

A cell with one value did not change. `x → y` is before → after.

| preset | mu | break deg | latched nut angle deg | peak pull N | hold angle deg | latched N_ns N | latched N_st N | overtravel mm | string lift mm | mu_min | Hertz MPa | min push deg | corner check mm | contact model | checks that changed status |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `asbuilt_2026_11_30` | 0.15 | 7.9976 | -0.4634 | 17.63 | 1.83 | 951.3 | 602.2 | 2.3050 | 0.1679 | 0.0320 | 1624.0 | 18.342 | 0.0 | polygon | preset added after the base, no 'before' (FAIL after: latch_corner_contact, latch_hold_angle) |
| `cad_baseline` | 0.15 | 7.7500 → 7.7441 | -0.3905 → -0.4634 | 35.27 → 35.17 | 1.81 → 1.83 | 1938.0 → 1938.1 | 1226.8 → 1229.2 | 2.9168 → 2.9055 | 0.1755 | 0.0316 → 0.0320 | 1865.4 → 1865.5 | 15.557 | 0.0 | polygon (field absent) → polygon | none (FAIL after: latch_corner_contact, latch_hold_angle, latch_interference) |
| `frozen_2026_11_29` | 0.15 | 7.7500 → 7.9976 | -0.3994 → -0.4634 | 17.67 → 17.63 | 1.82 → 1.83 | 951.3 | 601.3 → 602.2 | 2.3149 → 2.3050 | 0.1755 → 0.1679 | 0.0317 → 0.0320 | 1661.1 → 1661.0 | 18.342 | 0.0 | polygon (field absent) → polygon | none (FAIL after: latch_corner_contact, latch_hold_angle) |
| `frozen_cad_nut_z16` | 0.15 | 7.7500 → 8.2520 | 10.6118 → 10.5626 | 11.51 → 11.48 | 1.81 → 1.83 | 791.7 → 791.6 | 382.1 | 3.3822 → 3.3672 | 0.2600 | 0.0316 → 0.0320 | 1515.3 | 26.153 | 0.004 | polygon (field absent) → polygon | none (FAIL after: latch_convergence, latch_corner_contact, latch_hold_angle, latch_interference) |
| `trigger_v3_candidate` | 0.15 | 3.3750 → 3.7571 | 0.0568 → 0.0039 | 27.67 → 27.51 | -4.68 → -4.50 | 753.2 → 753.1 | 216.5 → 218.2 | 2.2399 → 2.2007 | 0.2600 | 0.0000 | 1197.6 | 26.153 | 0.409 → 0.32 | polygon (field absent) → exact | none (FAIL after: none) |

Reading it:

- No check changes status in any preset that exists on both sides. The three old presets keep their FAILs; they are
  the design being replaced. `frozen_cad_nut_z16` keeps `latch_convergence` FAIL: its minimum push angle moves with
  the travel step (see `latching_step.md`), as on the base.
- `trigger_v3_candidate`: the R4 value read by `latch_corner_contact` went from 0.409 to 0.320 mm at mu 0.15 against
  a limit of 0.3. That 'before' is `origin/main`, not the faceted intermediate of the TRIG-01 branch (0.405 / 0.322 /
  0.292 at mu 0.05 / 0.15 / 0.30), which never was on main.
- `asbuilt_2026_11_30` did not exist on the base; its values are those of the current code only.
- The speed-up of TRIG-18 changes none of these numbers (`test_time.md`: every output field identical).

Files: dumps of both sides, with a full-precision solver trace, in `audit_out/trig18/n1/` (git-ignored).
