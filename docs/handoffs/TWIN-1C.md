# TWIN-1C: the twin build on the drawn cam D's mass and inertia

**Plainly.** The drawn cam D (7075-T6, after CAD-FIX) is 9.5 % lighter than the frozen 6061 cam the build used, has
15 % less inertia about its axle, and its centre of mass sits 6.57 mm off the axle instead of 2.43 mm. `p2_pick` now
uses it. Bolt speeds rise by 0.04–0.20 %, the dry-fire nock by 0.51 %. Peak loads move by −2.1 % to +4.8 %. The
largest moves are the dry-fire axle (+3.9 %) and tip-clamp (+4.8 %) peaks. All 53 checks keep their status
(48 PASS, 5 WARN, 0 FAIL). Two `shot_dynamics` checks change value, and no margin falls below 3.4 points.
`p2_pick_strbal` keeps the frozen cam and still reproduces STR-03 and BAL-04.

Labels: the cam values are read from CAD (geometry) × the SolidWorks database density. That makes them `assumed`,
since nothing was weighed. Speeds and loads are `simulated` (E 35 GPa, EA 300 kN; `assumed` inputs).

## 1. What was read (SolidWorks, read-only, 2026-12-04)

Record: `data/cad_exports/2026-12-04_TWIN-1C_cam/cam_mass_properties.json` (+ `README.md`). Format: CAD-01's cam
entry (frame B, about the CoM), plus the part-frame values and the Load transform. The old export
`data/cad_exports/2026-11-30_v1` is untouched.

| | LeftCam (used) | MirrorLeftCam (cross-check) | frozen cam, CAD-01 export (before) |
|---|---|---|---|
| material as set | 7075-T6 (SN), 2.81 g/cm³ | 7075-T6 (SN), 2.81 g/cm³ | 6061-T6 (SS), 2.70 g/cm³ |
| volume | 6170.655 mm³ | 6170.647 mm³ | 7099.237 mm³ |
| mass | **17.3395 g** | 17.3395 g (Δ 1.3 ppm) | 19.1679 g |
| CoM, part frame xy (= model cam frame, origin on the axle) | **(−6.4229, 1.3800) mm**, 6.57 mm off the axle | (−6.4229, 1.3800), z mirrored | (−2.3940, 0.4257), 2.43 mm |
| I about the axle (part z through the origin) | **6556.90 g·mm²** | 6556.89 g·mm² | 7710.05 g·mm² |
| radius of gyration | 19.446 mm | 19.446 mm | 20.056 mm |
| CoM in B, Load (pose φ 174.609°, CAD-A2 pick) | (−58.822, 82.986, 24.076) mm | (−58.822, −82.986, 24.076) mm | (−70.097, 45.035, 23.724) at the old pose |

How it was read: `CreateMassProperty2` (IMassProperty2, system units) and `part_check(rebuild=False, sketches=False)`,
which found no rebuild errors and one body. The axle axis is the part's Ø10.000 bore, a full concave cylinder R5.0
on the z axis through the origin. A parallel-axis check holds: Izz,CoM + m·r² = I(origin) to 0.01 g·mm². The Load
transform is the component's `Transform2` in the open PX2.SLDASM (Load active). Per DESIGN_LOCK 6: no named view,
no equation read, no rebuild, no save, no configuration switch. No window was opened, so none had to be closed.
Both parts were already marked modified in the session before the read; they were left as they were. The cams'
mass agrees with CAD-FIX's 17.34 g.

## 2. Before / after (`p2_pick_strbal` = before, `p2_pick` = after; simulated)

E_shot **15.068 J → 15.068 J** (unchanged: the stored energy and the latched x are static and do not depend on the cam's mass).

| | v m/s | Tp peak N | Ts peak N | axle peak N | clamp peak N | t_exit ms |
|---|---|---|---|---|---|---|
| 154 gr | 50.216 → **50.315** (+0.20 %) | 679.0 → 668.4 (−1.55 %) | 1310.9 → 1321.8 (+0.83 %) | 1702.0 → 1740.7 (+2.27 %) | 1407.1 → 1449.7 (+3.03 %) | 7.494 → 7.521 |
| 250 gr | 41.177 → **41.221** (+0.11 %) | 447.1 → 437.8 (−2.07 %) | 869.2 → 870.5 (+0.14 %) | 1128.6 → 1145.7 (+1.52 %) | 937.0 → 957.8 (+2.22 %) | 8.054 → 8.079 |
| 400 gr | 33.262 → **33.275** (+0.04 %) | 270.2 → 264.7 (−2.03 %) | 547.8 → 542.8 (−0.93 %) | 713.1 → 710.8 (−0.32 %) | 643.7 → 640.8 (−0.45 %) | 8.846 → 8.871 |
| dry fire (nock) | 122.968 → **123.600** (+0.51 %) | 858.4 → 861.9 (+0.40 %) | 1657.2 → 1704.5 (+2.85 %) | 2146.0 → 2230.5 (+3.94 %) | 1774.8 → 1859.1 (+4.75 %) | 6.338 → 6.366 |

KE at the bolt: 154 gr 12.582 → 12.632 J, 250 gr 13.734 → 13.763 J, 400 gr 14.338 → 14.350 J.

**Checks that change** (all others are identical in value, margin and status; 48 PASS / 5 WARN / 0 FAIL before and after):

| check | before | after | limit | margin before → after |
|---|---|---|---|---|
| `shot_dynamics_vs_energy_balance` | 1.34 % PASS | 1.54 % PASS | 5 % | 3.66 → 3.46 |
| `shot_dynamics_energy_conserved` | 0.00037 J PASS | 0.00012 J PASS | 0.01507 J | 0.0147 → 0.0150 |

Every other sim's output is byte-identical between the two builds (tested). That includes draw_force, the latch,
the stow, the carriage and the bolt, and shot_energy's BAL-02 rows. The STR-03 statics are identical too: stored
15.237 J, full draw 333.9 N, latched 331.1 N, hooks 370.7 N, rear stop 388.0 N, hand 92.4 N.

### Sensitivity, one input at a time (dry fire and 154 gr; `scratch/twin1c/sens.py`; simulated)

| change from the frozen cam | dry v / Ts / axle / clamp | 154 gr v / Tp / axle / clamp |
|---|---|---|
| mass only, k kept (TWIN-1B's estimate) | +0.85 / +2.60 / +2.65 / +2.29 % | +0.29 / −2.23 / −0.12 / −0.45 % |
| inertia only (7710 → 6557 g·mm²) | +0.58 / +4.33 / +3.22 / +3.60 % | +0.20 / −1.53 / +1.30 / +1.68 % |
| CoM only (2.43 → 6.57 mm off the axle) | −0.58 / −1.37 / +0.14 / +1.22 % | −0.18 / +1.35 / +2.13 / +3.17 % |
| all three (= `p2_pick`) | +0.51 / +2.85 / +3.94 / +4.75 % | +0.20 / −1.55 / +2.27 / +3.03 % |

The no-override case reproduces BAL-04 exactly, and "mass only" reproduces TWIN-1B's +2.65 %. TWIN-1B's ≤ 3.4 %
bound was therefore the mass alone. The inertia and the CoM offset, which were never exported before, add about
1–2 points.

### Effect on the established sizings near their limits (linear scaling of the stress with its driving load; estimate, not re-run)

| item (source) | driving load | before | after (scaled) |
|---|---|---|---|
| cam primary post root, dry fire EA 300 (AS-SIZE, R0.25) | Tp +0.40 % | 478 MPa, margin 1.05 | 479.9 MPa, 1.048 |
| same, TWIN-4 effort row `cam_post_root` (R0.2) | Tp | u 0.814 (154 gr) / 1.029 (dry) | u 0.801 / 1.033 |
| cam H1 boss root, dry fire EA 300 (AS-SIZE) | Ts +2.85 % | 445 MPa, 1.13 | 457.7 MPa, 1.10 |
| LimbClamp wall 3.0, dry fire / 154 gr (AS-SIZE) | clamp +4.75 / +3.03 % | 125 / 99 MPa (4.01 / 5.06) | 131 / 102 MPa (3.83 / 4.93) |
| cam bore Ø10 bearing, dry fire (AS-SIZE) | axle +3.94 % | 32 MPa | 33 MPa |

The governing item, the cam post root in dry fire, is driven by Tp, which moves by +0.40 %. Its standing, already
known as "dry fire only to EA about 320 kN (AS-SIZE) / u 1.03 at EA 300 (TWIN-4)", changes by less than 0.5 %. No
established verdict flips. The EA-band "largest EA" values and the Tensioner's EA 361 kN (Ts +2.85 % in dry fire)
were not recomputed.

## 3. What changed in the code and data

- `data/cad_exports/2026-12-04_TWIN-1C_cam/` (new) and its entry in `data/cad_snapshots/classification.json`
  (drift: "not read by drift", reader named).
- `data/twin/builds/p2_pick.json`: new `cam_mass_properties` entry (file, component, source, `assumed`).
- `data/twin/builds/p2_pick_strbal.json` (new): `p2_pick` before this task, unchanged but for name, label and note.
- `px2_twin/twin/build.py` 1.2.0: `cam_mass_overrides(defn, design, cad)` turns the record into the moving-mass
  overrides `cam_mass`, `cam_I_axle`, `cam_com_local` and `tip_assembly_total`. These go to shot_dynamics as its
  existing `calibration` argument. The record's hash is in the cache key, and the overrides are reported in
  `summary.build.shot_mass_overrides`.
- `px2_twin/twin/service.py`: the shot family the service caches for the bolt slider gets the same overrides, so
  that a slider re-run equals `run_build`. `tests/test_twin_api.py` builds its direct family with the same
  inputs (it mirrors `run_build`).
- `px2_twin/twin/test_build.py`: STR-03 / BAL-04 reproduction, cycle model and cache tests now run on
  `p2_pick_strbal` (acceptance line 2). New tests: the LeftCam / MirrorLeftCam record agrees with itself and with
  CAD-FIX's 17.34 g; the CAD-01 export is untouched and still the "auto" export; `p2_pick` uses the record; and
  `p2_pick` differs from `p2_pick_strbal` only in shot_dynamics.
- No sim code or sim version changed, so the engine output hashes are unchanged.

## Decisions

1. **The record is not named `mass_properties.json`.** `shot_energy.masses` (cad_export "auto") reads the newest
   export folder that holds that file. The engine, the bolt sim and every preset run use it. A same-named file
   would have silently swapped the cam into every run and moved the engine hash tests and BAL-04 itself.
   Alternatives: a full CAD-01-style pack (a whole-assembly export, not asked for and mostly stale for the other
   parts), or editing the old export (forbidden by the acceptance). Chosen: a cam-only record read by name from
   the build definition.
2. **The cam enters the build as shot_dynamics mass overrides**, through its existing `calibration` argument. That
   is the route CORE-03 calibration items already take (shot_energy items reach shot_dynamics only). Alternatives:
   add a mass-override argument to shot_energy and bolt. Those sims' checks do not depend on the cam's mass
   (energy floor; bolt geometry), and the change would bump their versions and move the engine hash tests.
   Consequence, stated as a seam: `shot_energy`'s BAL-02 comparison rows stay on the frozen cam, so
   `shot_dynamics_vs_energy_balance` now compares cam D's time-domain speed with the frozen cam's energy balance.
   Its 1.34 → 1.54 % move is that difference (cam D is 0.20 % faster at 154 gr), well under the 5 % limit.
3. **Only the cam is replaced.** `tip_assembly_total` = the CAD-01 export's total − its cam + cam D (61.2324 g), so
   the rest of A. Cam (`tip_rest_mass` 43.8929 g, its CoM and inertia) stays the CAD-01 export's, as the spec asks.
   The drawn LimbClamp (7075, CAD-B / CAD-FIX) also differs from CAD-01, but it is outside this task (see ideas).
4. **The cam frame is the part frame.** The model's `cam_com_local` is the CoM in the cam frame (origin on the axle,
   x along the part x). The CAD-01 path derives it the same way from the part's Load pose. The part origin is the
   axle-bore centre (read), and cam D's pitch curves and the CAD's cam share the LeftCam part frame (CAD-A drew cam D
   in it; the R11 cable disc is centred on the origin, read). So the part-frame values are used directly, and no
   pose enters.
