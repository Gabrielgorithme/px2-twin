# TWIN-12 handoff: hand stress rows for the loaded parts with no model

| Part | Worst case | Utilisation (governing row) |
|---|---|---|
| **Lever: crank pin (3x27 dowel, CAD "Alloy Steel")** | rear stop, E 40 (x 40/35) | **0.937** (581.1 / 620.4 MPa, `crank_pin_bending_alloy_steel`) **> 0.77: flagged for the coordinator** |
| Lever: crank pin, if it is a hardened ISO 8734 dowel | rear stop, E 40 | 0.447 (581.1 / 1300, `crank_pin_bending_dowel`) |
| Lever: pivot pin (3x33 dowel, CAD steel) | rear stop, E 40 | 0.526 (326.1 / 620.4, `lever_pivot_pin_bending_alloy_steel`) |
| Lever: PlateArm plates (6061-T6) | hand peak while cocking, E 40 | 0.333 (91.8 / 276, `lever_arm_bending`) |
| Trigger pivot pins (Ø3 h6 hardened, CAD-D4) | 600 N on the nut | 0.696 (834.6 / 1200, `trigger_sear_pin_bending`) |
| Slotted body plates (6061-T6) | rear stop, E 40 | 0.242 (66.7 / 276, `body_plate_pivot_bore_bearing`) |
| Midarm (PlateMidarmV2 pair, 7075-T6) | rear stop, E 40 | 0.107 (53.6 / 503, `midarm_shank`) |
| Riser, limb pocket, retainers and screws | — | **no model** (geometry not in any snapshot, section 3) |

At E 35 (the sim's own loads) the crank pin is 0.820 at the rear stop (508.5 MPa) and 0.797 at full draw on the hooks
(494.4 MPa): above 0.77 there too. Labels: loads `simulated` (carriage_statics / latch_contact on `p2_pick`, E 35;
the E 40 column is x 40/35, `assumed` as AS-SIZE did); geometry from CAD snapshots; methods and allowables `assumed`.
Nothing measured.

**For the coordinator (results, not redesign):** the crank pin is drawn as the library "3x27 Dowel" with SolidWorks
"Alloy Steel" (`2026-12-02_dowels_fits.json` dowel_material). As a simply supported Ø3 pin between the lever plates
carrying the midarm force over the midarm stack, it sits at 0.94 of that steel's yield at E 40. With a bought
through-hardened ISO 8734 dowel (AS-SIZE's 1300 MPa) it is 0.45. Same situation, lower, on the lever pivot pin (0.53 /
0.25). Neither is changed here.

## 1. What was built

- `docs/twin/hand_rows.py` writes `docs/twin/hand_rows.json` (23 rows: formula, every input with its file and key, k,
  allowable, cases with load / stress / u / margin, worst case) and `px2_twin/effort/rows_hand.json` (the same rows in
  the effort-table format, `derive.kind = twin12_hand`).
- Geometry: every dimension is read by key from `data/cad_snapshots` (11-30 trigger-zone outlines, CAD-03, CAD-C,
  as-built 12-01, dowels_fits, CAD-D1 to D4). A value built from several keys carries the keys and the expression.
  The midarm and lever sections are scans of the snapshot's own outlines, recomputed by the script.
- Loads: `run_build('p2_pick')` carriage_statics (hook-held stroke + overtravel to the rear stop) and latch_contact;
  latch cases at 517 / 600 N on the nut. k depends on the build only through `K_uneven` (1.1) and the lever pivot
  ratio |R|/C = 0.9745 (at the rear stop). Both are stored in `hand_rows.json`.
- `px2_twin/effort/model.py`: loads the second table (`load_hand_table`, `load_hand_rows`, `all_rows`).
  `utilisation()` uses both tables by default. `LOAD_NAMES` gains `slot_front_N`, `slot_rear_N` (|N1|, |N2| of
  carriage_statics). `parts_without_model(..., include_hand_rows=True)` gives the grey list that matches; the default
  stays TWIN-4's list. TWIN-4's rows and results are unchanged (tested).
- `px2_twin/effort/test_rows_hand.py` (147 tests): it derives k from `hand_rows.json`'s pairs. It also re-runs the
  row builder on the snapshots (5 s, no build) and gets the same k. Every cited input resolves at its key or
  derivation. Every allowable is one of the listed sources. TWIN-4 is unchanged, and missing loads give no value.

## 2. The rows (worst case of each)

| Row | Formula (per N of load) | Worst case: load → stress / allowable | u |
|---|---|---|---|
| midarm_shank | C/2 · max_s (1/A + e c/I), 0.05 mm scan, both plates | rear stop E40 645.2 N → 53.6 / 503 | 0.107 |
| midarm_rear_eye_bearing | C/2 · (4/π)/(5.0 · 2.5) | 32.9 / 503 | 0.065 |
| midarm_rear_eye_net | C/2 / ((2.2 + 3.65) · 2.5) | 22.1 / 503 | 0.044 |
| midarm_rear_eye_shear_out | C/2 / (2 · 2.2 · 2.5) | 29.3 / 290.2 | 0.101 |
| midarm_crank_eye_bearing / net / shear_out | (4/π)/(3 · 6.45); 24.93 mm²; 2 · 1.95 · 6.45 | 21.2 / 12.9 / 12.8 | ≤ 0.044 |
| crank_pin_bending_alloy_steel / _dowel | C/2 (a − w/4)/(πd³/32), a 8.0, w 12.9 | 581.1 / 620.4 ; / 1300 | **0.937** / 0.447 |
| lever_arm_bending | hand/2 · max_s m(s) c/I | hand 105.6 N → 91.8 / 276 | 0.333 |
| lever_inboard_axial | C/2 / A_min (bound) | 14.9 / 276 | 0.054 |
| lever_crank_bore_bearing | C/2 (4/π)/(3 · 7.0) | 19.6 / 276 | 0.071 |
| lever_pivot_bore_bearing | ρC/2 (4/π)/(3 · 4.3) | 31.0 / 276 | 0.112 |
| lever_pivot_pin_bending_alloy_steel / _dowel | ρC/2 · 2.75/(πd³/32) | 326.1 / 620.4 ; / 1300 | 0.526 / 0.251 |
| body_plate_pivot_bore_bearing | ρC/2 (4/π)/(3 · 2.0), OutPlateV2 alone | 66.7 / 276 | 0.242 |
| slot_flank_front / rear | K\|N\|/(2 · 3.0 · (2.0 + 4.0)) | 14.6 / 5.8 of 276 | 0.053 / 0.021 |
| trigger_nut / sear / trigger_pin_bending | TRIG-HW σ/F (bending, simply supported) | 600 N → 609.9 / 834.6 / 304.4 of 1200 | 0.508 / 0.696 / 0.254 |
| trigger_sear_bore_bearing | (R/F)(4/π)/(3 · 7.0) | 79.5 / 655 | 0.121 |
| trigger_halves_bore_bearing | (R/F)(4/π)/(3 · 10.5) | 19.3 / 250 | 0.077 |

Midarm shank: the link is curved, and the worst station is 110.9 mm from the crank pin (14.5 mm from the rear pin).
There the section centroid sits 9.11 mm off the pin line (A 52.8 mm², I 310.8 mm⁴). Lever: the worst section is
96.8 mm from the pivot, just outboard of the crank pin (A 53.8, I 265.1, moment arm 120.0 mm).

## 3. Still "no model" (listed)

- **Riser, limb pocket, limb retainers and their screws.** No snapshot gives the riser pocket walls or where the
  retainer post (Ø9.7) is held. CAD-B only has the post radius 4.85 and length 30.1. So the post span, the pocket
  bearing area and the screw group cannot be read, and the rows are left out (acceptance line 2).
  STR-08's crown contact pressure row (TWIN-4) still covers the limb side.
- Midarm tilt pins (Tilt1/2, 3x10, 3X11.9), ArmSpacer: no modelled load path. They stay in TWIN-4's midarm and lever
  groups.
- Trigger pivot holes in the body plates: no snapshot tabulates the plate stack each pin is bonded into.
  TRIG-HW §5 gives ≤ 109 MPa vs 250 at 600 N.
- Slotted plates: FrontSpacer, FrontLock and SliderBody_MidPlate2 have no row. With `include_hand_rows` MidPlate2
  appears as its own grey entry.

## 4. Sensitivity (rule 2)

- **Crank pin support** (the row above 0.77): simply supported 0.5 mm into the lever bores (TRIG-HW's convention)
  gives 0.9007 MPa/N. Both ends clamped gives M_end = C(3L² − b²)/(24L) = 1.567 C, i.e. 0.591 MPa/N: 381 MPa at E 40,
  u 0.61. The real pin sits between the two. It stays above 0.5 either way, and above 0.77 unless the lever bores
  clamp it. That is the input that matters.
- E 35 → E 40: × 1.143 on every static row (assumed scaling). Above 0.77 at both.
- Lever section model: the flat-face outlines are about 1 mm inside the plates' chamfered/rounded edges. On
  x_B −188…−166, where the exact mid-slab sections exist, they give A 70.1 vs 83.9 mm² and I 585 vs 1005 mm⁴.
  The lever rows therefore over-read (conservative); kept because no exact section exists beyond x_B −165.
- Midarm: the curved-beam inner-fibre factor is not applied (e/depth < 1 at the worst station, small). The rear eye
  uses the CAD-C least wall 2.2 for both the end and side ligaments (conservative).
- Trigger pin k is TRIG-HW's largest σ/F ratio over its cases. For the trigger pin that is the 331 N case (54 N
  constant finger term), so the row reads 304 vs TRIG-HW's 276.5 MPa at 600 N. Nut and sear pins reproduce TRIG-HW
  exactly (609.9, 834.5).
- Negligible, checked: slot flanks (u ≤ 0.053), midarm eyes (≤ 0.101), lever bores (≤ 0.112).

## Decisions

1. **Trigger pivot pins modelled now (not listed as "no model").** CAD-D4 is merged and drew them (Ø3 × 24 h6,
   hardened). TRIG-HW §5 had already sized them on the latched statics. The rows take TRIG-HW's own σ per N of string
   force on the nut and check its widths and pin Ø against the CAD-D1/D2/D3/D4 snapshots (within 0.025 mm).
   Alternatives: re-derive the latch reactions here (duplicates TRIG-HW's statics, against TWIN-PLAN rule 1), or list
   them grey (the geometry is final).
2. **Pins carried as both the CAD's library steel and a hardened dowel, both active**, as AS-SIZE / TWIN-4 did for the
   6x25 axle pin. The library steel governs until the BOM says otherwise. Alternative: assume the hardened dowel
   (hides the 0.94).
3. **Lever and midarm sections from the snapshot outlines, conservative where the outline data is partial.** The lever
   uses the flat-face outlines (a lower bound on the section). The midarm uses the 11-30 y-slab outlines, scanned
   only outside the CAD-C R4.75 rear eye disc. Alternative: the GLB mesh (not a snapshot, so not allowed by
   acceptance line 2).
4. **Lever pivot reaction from carriage_statics' own forces** (ρ = |C + H|/C = 0.9745, max over the hook-held stroke
   with C ≥ 0.2 C_max). It drives the pivot rows through `midarm_N`. Alternative: |R| ≤ C + hand (1.10, looser).
5. **Effort API: `utilisation()` uses both tables by default; `parts_without_model()` keeps TWIN-4's list unless
   `include_hand_rows=True`.** TWIN-4's test pins the default grey list (midarm, lever, slotted plates listed), and no
   test may be edited. Adding hand rows to `utilisation` changes no TWIN-4 part (tested). TWIN-8 should call
   `parts_without_model(..., include_hand_rows=True)`. Alternative: both opt-in (the hand rows would be unused unless
   every caller knows).
6. **New load names `slot_front_N` / `slot_rear_N`** (|N1|, |N2| of carriage_statics, the contract contacts'
   normal_force_N) live in `rows_hand.json`. `rows.json` is TWIN-4's file and stays untouched.
7. **No `docs/twin/hand_rows.md`.** TWIN-PLAN lists it, but acceptance does not, and the run's rule is no extra
   reports. The tables above and `hand_rows.json` carry it.
