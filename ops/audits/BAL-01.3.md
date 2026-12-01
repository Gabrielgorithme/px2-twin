# Audit BAL-01 #3 — PASS

Branch `task/BAL-01`, commit `8b2e402`, base `3fa52f1`, audited 2026-12-01 on the MSI by AUD-M. All commands run from the repository root with the task's interpreter (`python` = `C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe`). Scratch scripts are in `C:\PX2work\run\AUD-M.scratch\BAL-01.3\`; they need the repository root on `PYTHONPATH`.

The masses and the virtual mass are right, both findings of audit #2 are fixed, and I found no new finding. I recomputed the four large terms part by part from the CAD export with code of my own and got the builder's rigid terms to 0.003 g. BAL-02 and BAL-03 can build on `load_mass_model` and `virtual_mass`.

Three observations are listed at the end with their commands. They do not change a committed number and I do not count them as findings; a request to BAL carries them.

## What it has to do (A.1, my words)

At release the string drives the bolt, and everything tied to the string is accelerated with it: two cams turning on axles that travel with the limb tips, the clamp blocks, pin and screws on each tip, four limbs whose points each move at their own speed, the string and two cables. A launch model needs each one's mass or inertia, where it sits, and its speed per unit of bolt speed at every draw. Summed, that is the mass seen at the nock, m_eq(draw), with KE = ½ m_eq v². Each mass carries a source and a true label. Nothing has been weighed, so nothing is `measured`, and no code path may say so unless the caller states it and every input behind the number is.

## Assumptions: mine vs the builder's

From the export pack `data/cad_exports/2026-11-30_v1` (masses, both poses, meshes, groups), the snapshot, the frozen preset and a live `draw_force` run, before the builder's report.

| Item | Mine, from the primary sources | Builder | Difference |
|---|---|---|---|
| Frames, units | B, mm, g, g·mm². Draw rate = nock speed: d(string_x_B)/d(draw) = −1.000 on all 288 points | same | none |
| What rides with the tip | I compared the Load and Preload poses (cam turned 212°, clamp 30°): the centre of mass of every one of the 23 `limb_tip_left` parts stays fixed in the LimbClamp-1 frame to 0.000 mm and moves up to 26.5 mm in the cam frame. So the pin, the M3 countersunk screws (z 31.88 and 14.68, in the ExtLimbClamps) and the M4 sets all belong to the tip, none to the cam | 23 parts rigid with the tip, cam alone turns | none |
| Cam | 19.1679 g, CoM 2.43 mm from the axle, absolute angle φ | same | none |
| Tip rest | 43.8929 g; mirror side 43.8928 g | same | none |
| Tip frame | axle = limb end + (40.00, 7.76) in the tip frame at every draw point (0.005 mm, the rounding of `limb_xy`); CAD Load tip angle −25.00° | same | none |
| Limb | 2 per side, 182 mm free + 50 mm straight, section 119.6 × 20/25 mm², 1.90 g/cm³. CAD limbs are 25 mm wide (z 30.00–55.00 and −8.20–16.80), clamps z 27.88–62.50 | same; the 25 mm clamp now stated and run as a case | none |
| Kinematics | `draw_force` run live on the frozen preset: axle travel 64.26 mm in y, axle speed 0.940 per unit draw and cam rate 0.02128 rad/mm at full draw | 64 mm, 0.94, 0.0213 | none |
| Strings | Lp 186.5, Ls 165.0 mm per half; primary wrap on the cam 57.5–58.7 mm, secondary 14.8–39.8 mm, never negative | same | none |
| Provenance | every mass `assumed`; virtual mass `simulated` on `assumed` | same | none |

## Findings

| # | Finding | Numbers | Reproduce |
|---|---|---|---|
| — | None | | |

## Earlier findings

| Audit | Finding | Fixed? | How I checked |
|---|---|---|---|
| #1.1 | 50 mm "in the clamp" contradicts the CAD | Yes | generator prints grip 30.00–50.00, limb end 50.00; grip case 160.40 g (−0.1 %), 74.19 g at 100 mm |
| #1.2 | unlabelled override → `measured`; derived override dropped | Yes | `{'cam_mass': {'value': 22.0}}` raises; `cam_I_axle` 9999 comes back `9999.0 measured`, k reset to 22.84 mm `assumed` |
| #2.1 | derived limb items `measured` when the width scaling and free length are not | Yes | AUD-W's command now prints `limb_area 95.68 assumed, limb_free_mass_per_side 67.91 assumed, limb_tip_rigid_mass_per_side 18.66 assumed`. With every mass-file item `measured` (CAD export in), the only derived items that become `measured` are `tip_rest_mass`, `cam_I_axle` and `bolt_mass_candidates_g`, whose inputs are all items. I also ran every single item and every pair of items as `measured` (91 pairs): no derived item is `measured` unless all its inputs are |
| #2.2 | a foreign unit stored and ignored | Yes | AUD-W's command raises "given in unit 'kg/m^3'; the model uses 'g/cm^3' and does not convert" |
| #2, remarks | NaN, negative, zero values accepted | Yes | NaN, inf, 0, negative, string, bool, wrong-length list, unknown key, blank source, label `validated`: all raise (`probe3.py`, 23 cases) |

Commands: `python C:\PX2work\run\AUD-M.scratch\BAL-01.3\probe3.py` prints all of the above.

## Checked and fine

- **Reproduction (C).** `python -m px2_twin.sims.shot_energy.masses frozen_2026_11_29 <csv> <json> --draw-convergence` into scratch (31 s): CSV and resolved JSON identical to the committed files (`diff`, no output). Every table of `masses.md` §2 to §4, the grip-case line and the three convergence lines match the printed output.
- **Independent recomputation** (`indep3.py`). Each of the 24 CAD parts carried rigidly from its Load pose to every `draw_force` pose with its own Izz from the pack; the 50 mm straight integrated point by point along its length instead of the rigid-body formula; central differences; Simpson along the limb. Both sides, g, mine / committed CSV:

  | draw | limb_tip_rigid | tip_rest | cam | limb_free |
  |---|---|---|---|---|
  | 50.1 | 2.236 / 2.236 | 6.589 / 6.590 | 3.785 / 3.786 | 1.203 / 1.222 |
  | 100.1 | 11.777 / 11.777 | 34.846 / 34.844 | 19.778 / 19.777 | 6.306 / 6.295 |
  | 125.1 | 19.173 / 19.172 | 56.997 / 56.994 | 31.652 / 31.650 | 9.911 / 9.917 |
  | 144.1 | 25.347 / 25.347 | 75.775 / 75.774 | 40.872 / 40.871 | 12.642 / 12.650 |

  The free-limb term differs by up to 0.02 g in the rows shown and 0.06 g at 140 mm (0.04 % of the total there) because my two-point differences take in the 0.01 mm rounding of `limb_xy`; the builder's ±2 mm window is there to smooth it, and AUD-W showed in audit #2 that the unrounded value is 160.63 g against 160.57 g.
- **Convergence (D).** Reproduced the builder's lines: 160.572 / 160.590 / 160.604 g at draw steps 0.5 / 0.25 / 0.125 mm with elastica steps 60 / 120 / 240, window ±4 / ±8 / ±16 samples; 74.126 / 74.119 / 74.125 g at 100 mm. Window ±1 / ±2 / ±4 mm at the nominal step: 160.597 / 160.572 / 160.687 g. Change 0.07 % at most, no drift in one direction at 100 mm.
- **Arithmetic in the text.** 160.57 / 9.979 = 16.1; 48 / 26 / 16 / 8 / 1.8 %; 298 g physical; cam I 7 596.7 + 19.168 × 2.43² = 7 710 g·mm²; clamp case 2 × 8.506 × 5 / 34.62 = 2.46 g; 7075 / 6061 = +4.1 %. Clamp and limb z extents read from the meshes with my own code: as written.
- **Gaming (F).** `git diff 3fa52f1 HEAD --stat`: 8 files, all new, nothing else touched. Between the second and third submissions the test file gained 111 lines and lost none (`git diff fefb9d7 HEAD -- px2_twin/sims/shot_energy/test_masses.py`); `moving_masses_v1.json` is unchanged. The pinned 160.57 and 160.40 are regression values with a 0.5 g tolerance, not limits.
- **Tests fail when the code is broken.** 18 single-line mutations of `masses.py` in a scratch copy (`mutate3.py`): 16 are caught, among them the two label rules of audit #2, the unit check, the provenance and source checks, the > 0 check, a dropped derived override, the tip-rest inertia, the cam turning with the tip, a missing side, a dropped string term and the CAD tip angle. The two that survive are observation 2.
- **Provenance (H).** Every item of the resolved JSON is `assumed` and has a source. Virtual masses and the grip case are `simulated` on `assumed` masses. "Validated" appears nowhere in the added documents.
- **Lane, identity, public repository.** Files are in BAL's paths plus the task report. All 11 commits of `3fa52f1..HEAD` carry `px2-winder@users.noreply.github.com` as author and committer. No address or personal data in the added files.
- **Requests.** `CAD-1796091403`, `CORE-1796088856` and `BAL-1796077288` are all on the board and in `ops/decisions/SUP.md` on main.
- **Tests.** `python -m pytest -q px2_twin/sims/shot_energy`: 21 passed. `python -m pytest -q`: exit 0, 151 passing marks, no failure, 3 min 57 s (run once, alone, on the MSI). 151 is the builder's count.

## Not checked, and why

- **Part sanity (E).** No part is designed or changed by this task.
- **SolidWorks.** Not opened. This is not a CAD task; everything comes from the CAD-01 export pack, audited separately. The Preload pose I used for the grouping check is the pack's, which says SolidWorks solved it on activation and free mechanisms may drift; the 0.000 mm result says these parts did not.
- **`draw_force` itself.** Used as given. Audited as STR-01. In particular I did not check that the primary wrap on the cam (57.5 to 58.7 mm) is what the cam geometry gives; I checked only that it stays positive.
- **Unrounded `limb_xy`.** AUD-W's 160.63 g is quoted from audit #2, not rerun.
- **Out-of-plane motion and dynamic limb shape.** Plan view, static elastica at each draw. BAL-03's question.
- **Right-hand side pose.** Masses compared (43.8929 against 43.8928 g, cams equal); kinematics taken as the mirror image.
- **String wrap terms.** 1.8 % of m_eq. Mutation shows the tests see each string term; I recomputed none of them independently.
- **§5 one-degree-of-freedom launch.** Not rerun. No generator in the repository, labelled preliminary, replaced by BAL-02.
- **Real densities and materials.** Nothing is weighed; 6061 against 7075 for the cam and clamps is not recorded. The builder runs the case.
- **Main moved on.** Main is ahead of this branch (CAD-02 raw export, cycle code). `latest_cad_export` takes the newest folder that holds `mass_properties.json`; `2026-12-01_CAD-02_raw` on main holds none, so the result does not change at merge. I did not run the suite on a merged tree.

## Out of scope / observations (do not change the verdict)

1. **Two scalar items read from the CAD accept an override that does nothing.** `tip_angle_cad_load` and `tip_rest_aluminium_mass` are not `cad_*` records, so they can be overridden. The angle is then shown as given and labelled as given, while `tip_rest_com_local` was already placed with the CAD angle. Entered as −13.12° `measured`, the item reads `-13.12 measured` and the CoM stays (40.000, 2.576). Nobody measures the angle of a CAD pose, and no derived label changes, so I do not count it; refusing these two like the `cad_*` records would close it. Reproduce: `python C:\PX2work\run\AUD-M.scratch\BAL-01.3\q.py`, lines "tip angle override" and "Al override".
2. **Two tests are thinner than their names.** (a) With the cam CoM placed in the cam frame with the wrong sign of φ (`_rot(phi)` for `_rot(-phi)`, line 236), all 21 tests pass: m_eq moves by +0.02 g at full draw, inside the 0.5 g tolerance, but by −1.97 g (−2.7 %) at 100 mm, which no test pins. The code is right: my part-by-part carry agrees on the cam term to 0.002 g at every draw. (b) `test_derivative_window_is_in_mm_of_draw` passes with the window fixed at 4 samples, because it only runs the nominal 0.5 mm step. The feature works: the generator prints ±4 / ±8 / ±16 samples for the three steps. Reproduce: `python C:\PX2work\run\AUD-M.scratch\BAL-01.3\mutate3.py` (M14, M15), and `q.py` for the two m_eq values.
3. **The string band in the data file is not the one that was run.** `moving_masses_v1.json` and the resolved JSON give `range` [4.0, 6.0] g/m for both strings; `masses.md` §2 and the sensitivity table use 4.0–6.9. The wider one was run, so no number is affected. Also `masses.md` says each input has a range; several do not (the 25 mm section, the rigid tip length, the cam CoM, the bolt, the whole crossbow). Reproduce: `python -c "import json; print(json.load(open('docs/ballistics/moving_masses_resolved_frozen_2026_11_29.json'))['items']['string_primary_linear_density']['range'])"` → `[4.0, 6.0]`.
4. The mass lever (19.7 g of steel per side moving at 0.94 of bolt speed, tip rest 48 % of the bow's virtual mass) and the STR request on the 50 mm rigid tip stand as in audits #1 and #2.
