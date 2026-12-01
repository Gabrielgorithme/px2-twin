# Audit BAL-01 #2 — REWORK

Branch `task/BAL-01`, commit `fefb9d7`, base `35dae1b`, audited 2026-12-01 on WINDER by AUD-W. All commands run from the repository root with the task's interpreter (`python` = `C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe`). Scratch scripts are in `C:\PX2work\run\AUD-W.scratch\BAL-01\`.

The masses and the virtual mass are right, and both findings of audit #1 are fixed. I recomputed the bow virtual mass part by part from the CAD export with my own code and got the builder's rigid terms to 0.001 g; the fully converged total is 160.63 g against the 160.57 g reported (0.04 %). BAL-02 and BAL-03 can use `load_mass_model` and `virtual_mass` as they are.

The rework is for the override path again, the one "one measurement updates everything" will go through. It can still put `measured` on a number nobody measured, and it accepts a unit it does not use. No committed number is affected. Both are fixes of a few lines.

## What it has to do (A.1, my words)

At release the string pushes the bolt, and everything tied to the string is dragged along: two cams that turn about their axles while the axles travel with the limb tips, the clamp blocks, pin and screws bolted to each tip, four limbs whose every point moves at its own speed, the string and the two cables. A launch model needs, for each of those, how much it weighs or its inertia, where it is, and how fast it goes per unit of bolt speed at each draw. Summed, that is one mass seen by the nock, m_eq(draw), with KE = ½ m_eq v². Every mass must carry its source and a truthful label. Nothing has been weighed, so nothing is `measured`, and no code path may make it so without a measurement.

## Assumptions: mine vs the builder's

From the export pack `data/cad_exports/2026-11-30_v1` (masses, poses, meshes, groups), the snapshot, the frozen preset and `draw_force`'s code, before the builder's report. `HANDOFF.md` holds no mass; the handoff-side inputs come from the fix list.

| Item | Mine, from the primary sources | Builder | Difference |
|---|---|---|---|
| Plane, frames, units | B, mm, g, g·mm². Cam and LimbClamp z axes are B z to 2e-6 in Load. Inertia tensors are on B axes | same | none |
| Draw coordinate | d(string_x_B)/d(draw_mm) = −1.000 over all 288 points, so draw rate = nock speed | same | none |
| Cam angle | `phi_deg` of `draw_force` is the absolute cam angle in B (it starts from the CAD Load pose angle), not relative to the limb | absolute | none |
| Tip frame | CAD Load: axle (−69.2591, 47.3174), φ 79.9212°, tip −25.000°. `draw_force`: axle = limb end + (40.000, 7.760) in the tip frame at every point (scatter ±0.006 mm, the rounding of `limb_xy`) | same | none |
| What moves, per side | cam 19.1679 g; 23 tip parts 43.8929 g; 2 limbs; string; cable; plus the bolt. Mirror side 63.0607 g. Nothing else within 60 mm of the axle belongs to the tip (midarm, body plates, bolt guide are other groups) | same | none |
| Cam | mesh × 2.70: 19.19 g, Izz about CoM 7 594 g·mm² (pack: 19.168 g, 7 596.7) | pack values | none |
| Limb at the tip | limb ends 50.00 mm past the free-length end; clamp parts cover 30.00 to 50.00 | same, now stated | fixed (audit #1, finding 1) |
| Limb width | **CAD limbs and clamps are 25 mm (limb z 30.00–55.00); the preset is 20 mm** | limb mass scaled to 20 mm; clamps taken as drawn, not mentioned | observation 1 |
| Strings, bolt | Ø3, density unknown; no bolt in the CAD | 5 g/m, 4.0–6.9; 154 gr and a sweep | none |
| Kinematics source | `draw_force` run live on the frozen preset | same | none |
| Provenance | every mass `assumed`; virtual masses `simulated` on `assumed`; an override must not produce `measured` unless every input is | true in the documents; not in the override path | **Finding 1** |

## Findings

| # | Finding | Numbers | Reproduce |
|---|---|---|---|
| 1 | **A derived item is labelled `measured` when inputs it depends on are not.** "Derived values keep the weakest label among their inputs" (`masses.md` §6) counts only the items of the mass file. The preset and snapshot inputs are left out. (a) `limb_area` is `limb_area_25mm_stadium × 20/25`: the section of the **25 mm stock** scaled by a rule. Measure the stock and the **20 mm** limb section comes out `measured`, 95.68 mm², while the ripped strip is 94.6 to 100 mm² depending on how it is cut (G-03, open; the builder's own band, +1.1 % on m_eq). (b) `limb_free_mass_per_side` = 2 × λ × 182 mm comes out `measured` once density and section are, although `masses.md` §2 labels the 182 mm `assumed` and the CAD limb is free for 212. Its twin `limb_tip_rigid_mass_per_side` stays `assumed` in the same call because its length is counted. The test `test_measured_override_changes_label_and_value` checks only the case where one input stays `assumed`. | density and 25 mm section overridden as `measured` → `limb_area` 95.68 **measured**, `limb_free_mass_per_side` 67.91 g **measured**, `limb_tip_rigid_mass_per_side` 18.66 g assumed | `python -c "from px2_twin.core.cad_import import load_snapshot as S; from px2_twin.core.engine import load_preset as P; from px2_twin.sims.shot_energy.masses import load_mass_model as L; M={'provenance':'measured','source':'audit'}; m=L(P('frozen_2026_11_29'),S(),overrides={'limb_density':{'value':1.95,**M},'limb_area_25mm_stadium':{'value':119.6,**M}}); print([(k,round(m.items[k].value,2),m.items[k].provenance) for k in ('limb_area','limb_free_mass_per_side','limb_tip_rigid_mass_per_side')])"` |
| 2 | **An override may state a unit; the unit is stored and shown, and the number is used as if it were in the model's unit.** `overridden()` takes `d.get("unit", unit)` with no check and no conversion. A bolt entered as 300 gr is displayed "300 gr, measured" and computed as 300 g; the table looks right and the model is wrong by 15×. The key is not in the docstring, so it is reachable only by someone who assumes it works; it was already there in the first submission. | `limb_density` 1900 `kg/m^3` → `limb_free_mass_per_side` 66 172 g. `bolt_mass` 300 `gr` → item `(300.0, 'gr', 'measured')`, and `virtual_mass(...).bolt_g` = 300 | `python -c "from px2_twin.core.cad_import import load_snapshot as S; from px2_twin.core.engine import load_preset as P; from px2_twin.sims.shot_energy.masses import load_mass_model as L; M={'provenance':'measured','source':'audit'}; m=L(P('frozen_2026_11_29'),S(),overrides={'limb_density':{'value':1900.0,'unit':'kg/m^3',**M},'bolt_mass':{'value':300.0,'unit':'gr',**M}}); print([(k,round(m.items[k].value,1),m.items[k].unit,m.items[k].provenance) for k in ('limb_density','limb_free_mass_per_side','bolt_mass')])"` |

What I would expect from the rework, without prescribing how:

1. A derived item is `measured` only if everything it is computed from is. For the limb items that means the width scaling and the free length count as `assumed` inputs (or the 20 mm section and the limb masses are the things one overrides directly, which already works). A test where every mass-file input is `measured` and the derived limb items are still not.
2. A unit that differs from the item's own is refused (or converted; refusing is enough). A test.
3. Nothing else needs to change. Please do not touch the nominal model: it is verified below.

While there, same function, not counted as findings: an override value of NaN or a negative density is accepted (`cam_mass` NaN gives NaN masses with no error; `limb_density` −1.9 gives −66.17 g). `probe.py` in my scratch folder prints all of these.

## Earlier findings (audit #1)

| # | Finding | Fixed? | How I checked |
|---|---|---|---|
| 1 | 50 mm "in the clamp" contradicts the CAD; the 40 / 60 case varied the limb length | **Yes.** Item renamed and sourced as `draw_force`'s convention; `cad_tip_clamp_grip` read from the six clamp meshes (30.00 to 50.00); the 40 / 60 row is gone; the grip case reruns `draw_force` at 212 mm free, 20 mm rigid and gives 160.40 g (−0.1 %), 74.19 g at 100 mm, the same as AUD-M's script B. §4 conclusion corrected | generator output, `test_cad01_tip_clamp_grip`, `test_grip_case_virtual_mass`; clamp z and along-limb extents from my own mesh read |
| 2 | override without provenance → `measured`; override of a derived item dropped | **Yes, as stated.** AUD-M's command now raises for the unlabelled override, and `cam_I_axle` 9999 comes back `9999.0 measured` with k reset to 21.32 mm (`assumed`, since the cam mass is). Unknown item, missing source, disagreeing pair, I below m·c² all raise. What remains is findings 1 and 2 above, which audit #1 did not look at | `probe.py`, cases 1a, 1b, 4d |

## Checked and fine

- **Reproduction (C).** `python -m px2_twin.sims.shot_energy.masses frozen_2026_11_29 <csv> <json> --draw-convergence` into scratch (70 s): CSV and resolved JSON identical to the committed files (`diff`, no output). Every table of `masses.md` §2 to §4 and the convergence lines match the printed output digit for digit.
- **Independent recomputation** (`indep.py`). Each of the 24 CAD parts carried rigidly from its Load pose to every `draw_force` pose (tip parts with the tip angle, the cam with φ), own Izz from the pack, cubic-spline derivatives, Simpson along the limb. Both sides, g:

  | draw | limb_tip_rigid | tip_rest | cam | limb_free | builder (same order) |
  |---|---|---|---|---|---|
  | 50 | 2.226 | 6.560 | 3.769 | 1.204 | 2.23 / 6.56 / 3.77 / 1.22 |
  | 100 | 11.751 | 34.768 | 19.735 | 6.287 | 11.75 / 34.77 / 19.73 / 6.28 |
  | 145.6 | 25.869 | 77.377 | 41.621 | 12.465 | 25.87 / 77.38 / 41.62 / 12.79 |

  The free-limb term differs at the end point because `limb_xy` is rounded to 0.01 mm and a spline derivative at the last sample takes all of that noise. See the next line for the true value.
- **Convergence (D), in value.** With the rounding of `limb_xy` switched off in a scratch monkeypatch (`probe.py`), the full-draw total is **160.630 g, free limbs 12.853 g**, at draw steps 0.5 / 0.25 / 0.125 mm with elastica steps 60 / 120 / 240, and at windows ±0.5, ±1 and ±2 mm (160.637 at ±4 mm, the one-sided quadratic starting to bias). At 100 mm 74.124 g, at 50 mm 14.411 g. So the shipped 160.572 / 160.590 / 160.604 g sequence is the rounding floor closing in on 160.63 from below, 0.04 % in all, as the builder says. The numbers the builder gives for the old sample-count window reproduce: 13.222 g (0.125 mm, ±4 samples), 13.683 g (0.25 mm, ±2 samples).
- **Limiting cases.** Rayleigh 33/140 and the two span limits are tests and pass. Near brace the bow falls to 0.49 g, as it must.
- **Frames and CAD cross-checks (G).** Table above. Cam mass and inertia from the mesh agree with the pack to 0.14 % and 0.03 %. Steel in the tip 19.746 g; M4 screw CoMs 8.1 mm and nuts 15.6 mm from the axle, as written.
- **Arithmetic in the text.** 16.1 × the bolt, 48 / 26 / 16 / 8 / 1.8 %, 298 g physical, −2.1 % against the handoff-only model, CAD string lengths 461 and 579 mm, 0.40 g for μL/3: all recomputed.
- **Station spacing.** `virtual_mass` assumes the 31 limb stations are evenly spaced. They are for 60, 120, 240 elastica steps. At 100 steps the spacing is 5.45 to 7.28 mm and the total moves by 0.006 g. No effect.
- **Gaming (F).** `git diff 35dae1b HEAD --stat`: 8 files, all new. Between the two submissions the test file lost three lines, all for the rename or a comment (`git diff d5babb4 HEAD -- px2_twin/sims/shot_energy/test_masses.py`); no tolerance or pinned value changed; five tests added. The pinned 160.57 and 160.40 are regression values with 0.5 g tolerance, not limits.
- **Provenance (H) in the documents.** Every item of the resolved JSON is `assumed`; virtual masses and the grip case are `simulated` on `assumed` masses; "validated" appears only as a refused label in a test.
- **Lane, identity, public repository.** Files are in BAL's paths plus the task report. All seven commits carry `px2-winder@users.noreply.github.com` as author and committer. No address or personal data in the added files.
- **Requests.** `CORE-1796088856` (masses into `CalibrationData`) exists in `ops/requests` on main.
- **Tests.** `python -m pytest -q px2_twin/sims/shot_energy`: 17 passed, 19 s. Full suite: see the last line of this report.

## Not checked, and why

- **Part sanity (E).** No part is designed or changed by this task.
- **SolidWorks.** Not opened: this is not a CAD task and I am on WINDER. Everything is from the CAD-01 export pack, audited separately.
- **`draw_force` itself.** Used as given, apart from the step halving and the rounding switch. Audited as STR-01.
- **Out-of-plane motion and dynamic limb shape.** Plan view, static elastica at each draw. BAL-03's question; BAL-01 cannot answer it.
- **Right-hand side pose.** Masses compared (63.0607 g against 63.0608); kinematics taken as the mirror image, as the export advises.
- **String model.** 1.8 % of m_eq. I recomputed none of the wrap terms; AUD-M bounded the primary term in audit #1.
- **§5 one-degree-of-freedom launch.** Not rerun. No generator in the repository, labelled preliminary, reproduced by AUD-M in audit #1, replaced by BAL-02.
- **Mutation of the tests.** I read the 17 tests against the code and did not break the code to see them fail.
- **Real densities and materials.** Nothing is weighed; 6061 against 7075 for the cam and clamps is not recorded anywhere. The builder runs the case.

## Out of scope / observations (do not change the verdict)

1. **The tip clamps in the CAD are drawn for 25 mm limbs; the preset limbs are 20 mm.** Limb z 30.00–55.00 and −8.20–16.80; each LimbClamp (8.506 g) spans 34.6 mm in z. The limb mass is scaled to 20 mm and the clamp mass is not, and neither `masses.md` nor the report says the 43.9 g tip rest belongs to the 25 mm clamp. If the clamps are narrowed by the same 5 mm, the two LimbClamps lose at most about 2.5 g per side (4 % of the tip assembly), inside the ±10 % band already run (±4.8 % on m_eq). One sentence in §7 would cover it. Reproduce: `clamp.py` in my scratch folder prints the z extents and masses.
2. **The full-draw value is taken with a one-sided derivative on rounded data**, which is why it sits 0.04 % under the converged 160.63 g. If `draw_force` ever exposes unrounded limb shapes, the window question disappears.
3. **Overriding `cam_mass` alone leaves `tip_assembly_total` at the CAD value**, so a heavier measured cam makes the tip rest lighter by the same amount. Defensible (the total is its own input) but worth a line in the docstring before CORE links measurements to it.
4. The mass lever (19.7 g of steel per side moving at 0.94 of bolt speed) and the STR request on the 50 mm rigid tip stand as in audit #1.

Full suite: `python -m pytest -q` on `fefb9d7` → exit 0, 149 passing marks, no failure or error, one deprecation warning from fastapi's test client (run once, alone, on WINDER; the quiet output prints no summary count here, and the builder's report says 147 collected, a difference of two that I did not chase).
