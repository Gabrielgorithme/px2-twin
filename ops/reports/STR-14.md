# STR-14 Cam redesign proposal: a fatter draw curve under the same peak force (geometry in the twin first)
Branch `task/STR-14`, rework 1: since the first submission (0523798), two merges of origin/main and 5 rework commits (this report's included), 2026-12-01, WINDER. The second merge (6e945ae) brought in STR-10's root option. It conflicted in `draw_force/sim.py` `_solve`, and both were kept: STR-10's `root` / `tip` and the 4-value return, plus STR-14's `cam_polylines`. The generator rerun on the merged tree gives the same 27,680 values (0 differences; only the runtimes differ). The first submission's doc is archived in `docs/strings/_archive/cam_proposal_submission1_0523798.md`.

Every force, energy, strain and hand force is `simulated`:
- draw_force 1.3.0, the whole system at every position, cams swapped through `cam_polylines`;
- carriage_statics for the hand force.

E is `assumed` (35 GPa, 30–40). Forces, energies and hand force scale exactly with E·I. The other `assumed` inputs are listed under Assumptions. The primary track is CAD-11's read (unaudited, in rework), confirmed here on the mesh where D uses it. Nothing is measured.

## Rework 1 (audit STR-14.1)

| Item | Answer |
|---|---|
| **F1.** B braces 7.0 mm forward of the catch seat; the catch was not in `valid` | **Fixed.** `valid` rejects a brace that is not 1.0 mm (`assumed`) behind x −38.01. **B is dropped** (−7.01 mm; kept as a rejected row). The variants are now one-track cams: today's primary with a cable circle on the axle. They brace 2.90 (C), 4.63 (D) and 4.73 mm (A) behind the seat. The auditor's plate sweep is in the generator: plate clearance 6.18 / 7.78 / 7.87 mm, and B reproduces at 0 mm with 6 intersecting samples. Test: `test_valid_rejects_a_brace_the_frozen_carriage_cannot_catch`. |
| **F2.** Hand force missing on the widened rows, and over 120 N there | **Fixed.** Every row's hand force is now the **cocking value with the string on the hook plates**, outer face y 10.0 with the inner face 8.1 beside it, over the whole travel to the rear stop (SUP 14:55 (b)). STR-12 is not merged, so this is computed with main's carriage_statics on `solve_at_string_x(kink_y=…)` plus its point solver over the over-travel. On STR-12's own case it gives 127.075 / 121.455 N and 84.80 N at the rear stop, against STR-12's 127.07 / 121.5 / 84.8 (test `test_hand_on_hooks_reproduces_str12`). Widened rows are sized to the first of 517 N or 120 N at E 35. **The hand force binds first on every cam, at E 30, 35 and 40 alike**: both caps scale with E·I, so their ratio does not depend on E. Each widened row gives peak, ΔU, hand and rear-stop force at E 30/35/40. B, widened on the hooks: 20.34 J at 38.85 mm (the auditor had 22.60 J on the `points` hand). |
| **F3.** New tracks have no cord termination; A's R17 runs through today's anchor | **Fixed for every new track.** Each of A, C and D has a tangent lead (16.0 / 17.5 / 18.0 mm) from the circle's fixed point to an R8 anchor hub with a full-circle groove (today's Cut-Revolve2, moved). The cable layer is re-cut, and today's R8 hub and the R28 / R5 track go. Checks per variant (doc §3): wall from the bore to the hub eye 2.72–2.88 mm and to the track groove 3.52–9.52 mm, on the auditor's bore R 5.983. The free cable over every solved state stays ≥ 9.4 mm from the lobe. No variant scales the primary, so today's primary dead end stays as it is. **Bore difference:** my mesh section at the cable groove's z gives R 4.967, not 5.983 (`PY -c "from px2_twin.sims.string_opt import cam_report as cr; import numpy as np; s=cr._mesh_section(21.29); print(np.hypot(s[...,0],s[...,1]).min())"`). The walls use the larger figure. |
| **F4.** Tests pass with `cam_polylines` ignored | **Fixed.** `test_cam_polylines_is_used` solves A's cam (R17 cable circle, 30 mm, dLp 51) and asserts ds = 17.000 ± 0.001 over the draw, peak 428.11 N and ΔU 15.970 J. In a scratch copy with `if cam_polylines is None:` → `if True:` in draw_force `_solve`, it **fails** (`np.abs(ds - 17.0).max() < 1e-3`, line 110). Reproduce: `tar -cf - px2_twin data pyproject.toml \| tar -xf - -C <dir>`, make the edit, then `PYTHONPATH=<dir> PY -m pytest -q px2_twin/sims/string_opt/test_cam_variants.py -k cam_polylines_is_used` → 1 failed. |
| O1 rear stop vs full draw | SUP ruled at 14:55: judged at full draw. The rear-stop strain sits beside every row (0.820–0.848 %). No row is re-sized to it. |
| O2 brace margin in mm of string | From solves at +2 and +5 mm of primary, E 30: slack after **A 7.6, C 21.0, D 32.1 mm** of primary creep; under the 10 N margin after 0.1 / 11.0 / 20.4 mm. A is shown as at its margin, and it is not the pick. Creep moves the brace rearward (D −0.35 mm per mm), away from the catch. Reproduce D at +5: `PY -c "import json; from px2_twin.core.cad_import import load_snapshot as L; from px2_twin.core.engine import load_preset as P; from px2_twin.sims.string_opt import cam_variants as cv; r0=[r for r in json.load(open('docs/strings/cam_proposal_metrics.json'))['rows'] if r.get('case')=='D' and r.get('width')==30.0][0]; r=cv.solve(r0['spec'],P(cv.PRESET),L(),30.0,'stadium',r0['dLp']+5,0.0); print(r['brace_Tp'],r['brace_x'])"` → 27.05, −44.466 (from 32.04, −42.644). |
| O3 unsearched one-track cam | Taken up: R13 is now variant C. It reproduces the auditor's 15.61 J, 379.1 N, Tp 24.5 N and brace −40.91. The auditor's 86.8 N is the `points` hand; on the hooks it is 97.2 N. The family was searched on to R9.5, and the pick is R11 (D). |
| O4 stack widening | Every row gives its widening per limb (CAD-10 §4: the strip grows outward). 30 mm is +5.0 mm, 0.5 mm over the ~4.5 mm Gabriel quoted; he asked for 30 mm by name. Every widened row is labelled outside his allowance: +7.5 / +11.6 / +13.4 mm. |
| O5 A's fill equals today's build | Yes: 0.265 against 0.266. C and D exceed it at 0.288 and 0.324. |
| O6 B's active primary is only the hub | B is dropped. |
| O7 A on unaudited geometry | D's primary leaves on CAD-11's R8 hub (88.0–95.4 mm of 108.264). On the export mesh, about (−8.1149, 21.3320), the groove bottom is 6.517 and the flange 8.000 from −20° to 130° (pitch 8.0 − 1.5 = 6.5): `PY -c "import numpy as np; from px2_twin.sims.string_opt import cam_report as cr; s=cr._mesh_section(25.51).reshape(-1,2)-[-8.1149,21.3320]; r=np.hypot(*s.T); a=np.degrees(np.arctan2(s[:,1],s[:,0])); print(r[(r<12)&(a>-20)&(a<130)].max())"` → 6.517 (27.30 instead of 25.51 → 8.000). |
| O8 wording | The ranges are restated from the data, once, in place: 14.9–16.0 J over the valid 30 mm rows, and 15.2–16.0 for A, C and D. The figures in the doc are copied from the metrics. |

## Result

- **Three one-track cam variants** with machinable geometry: today's primary and its dead end unchanged, plus a cable circle on the axle with a tangent lead and an R8 anchor hub.
  - **A**: R17. **C**: R13. **D**: R11, the pick.
  - All three are valid at 30 mm with taut strings and the catch. C and D are also valid at 25 mm.
- New in the code (`string_opt`):
  - the catch rule in `valid`;
  - `hand_on_hooks` (the cocking hand force);
  - `spec_cable` (lead start);
  - widened rows to the first cap;
  - anchor geometry with its checks;
  - the plate sweep;
  - a `convergence` mode;
  - the figure `docs/strings/cam_proposal_curves.png` (draw curves and normalised curves);
  - 4 new tests.
- draw_force is not touched in this rework.

E 35, 0.77 % at full draw, 30 mm limbs (E 30 / 40 and 25 mm in the doc):

| Cam | Peak N | ΔU J | Fill | Hand on the hooks N | Latched on the nut N | Brace Tp / Ts N | Behind catch mm | Rear-stop strain % / force N |
|---|---|---|---|---|---|---|---|---|
| Today's build (1.0 %, 20 mm, reference) | 511.8 | 19.83 | 0.266 | 131.6 | 506.6 | 20.7 / 27.7 | −0.15 | 1.087 / 630 |
| Today's cam at 0.77 % | 507.3 | 15.94 | 0.222 | 122.9 | 501.6 | **−9.8 / −13.5, slack** | 3.84 | 0.848 / 623 |
| A (R17) | 428.1 | 15.97 | 0.265 | 110.3 | 424.3 | 11.7 / 20.8 | 4.73 | 0.834 / 506 |
| C (R13) | 379.1 | 15.61 | 0.288 | 97.2 | 375.3 | 24.5 / 57.4 | 2.90 | 0.826 / 441 |
| **D (R11)** | **334.0** | **15.24** | **0.324** | **92.4** | **331.2** | 32.0 / 81.1 | 4.63 | 0.820 / 388 |

Widened until the first cap binds (the hand force, every time), E 35:
- A: 32.45 mm → 17.37 J;
- C: 36.56 mm → 19.27 J;
- **D: 38.35 mm → 19.80 J at 434 N.** That is today's build energy at 0.77 % instead of 1.0 %, with 120 N of hand against 131.6 N. It needs +13.4 mm of stack per limb, outside the ~4.5 mm allowance.

**Headline:** inside the allowance, the cam does not raise the energy. It lowers the peak and the hand force at a given energy, and only wider limbs turn that into energy.

**Noticed and handled in this task:**
1. The hand force of every row now uses the hooks. On the CAD string, today's build is 131.6 N at E 35 (125.7 N on the inner face), over 120 N. This is STR-12's finding (127.1 N on the handoff string). STR-03 judges it.
2. The cable layer of today's part is a lobe on the cable side only (mesh sections at seven z levels). The anchor lobe is placed with that in mind.
3. Bore R 4.967 on the mesh against the auditor's 5.983. The walls use the larger.
4. Line endings. `Path.write_text` on Windows writes CRLF, and this task's generated JSON were CRLF in submission 1. The generator now writes LF (`newline="\n"`), and every file touched in the rework is LF. `git diff 0523798 -- px2_twin/sims/string_opt` is a line diff, not a whole-file one.

**Noticed, for other lanes:**
1. Cable tension rises with the fatter cam. At full draw, E 35: D 502 N at 30 mm and 651 N widened (745 N at E 40), against 356 N for today's build. The CableKnob post, the Tensioner ear and the limb tip carry it. Listed for the CAD step.

## Acceptance

`PY` = `C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe`. Generator: `PY -m px2_twin.sims.string_opt.cam_variants report` (about 4 min, 4 processes). Rerun after the last code change: 2,282 values, bit-identical to the run before it.

| Line | Status | Number | Command |
|---|---|---|---|
| 1. Proposal, geometry in the twin; frozen cam stays the baseline; no preset or baseline edited | PASS | `git diff origin/main --stat -- data/` is empty. Cams enter only through `cam_polylines` (default None, bit-identical test). | `git diff origin/main --stat -- data/`; `PY -m pytest -q px2_twin/sims/string_opt/test_cam_variants.py -k bit_identical` |
| 2. ≥ 2 variants against today's cam on the CAD string: energy, peak at the nut, fill, strain (0.77), hand at the ArmSpacer (120), 25 and 30 mm, labelled | PASS | **3 variants (A, C, D)**, plus today's cam and today's build, at 25 and 30 mm, E 30/35/40 (doc §1). String: STR-11's CAD string (length kink y 3.5236). Peak at full draw and latched on the nut. Strain 0.770 % at full draw on every sized row. Hand on the hooks: 65.0–126.1 N over the valid rows at E 30–40. Over 120 N: A at 30 mm, E 40 (126.1 N), and today's cam at 30 mm (122.9 N at E 35, slack anyway) | metrics `rows[]`, keys `E_scaled`, `hand_N`, `hooks_8.1`, `latched_N`, `strain_total_full` |
| 3. Machinable 2D geometry (lines and arcs, groove ends, axle) in frame B, ready for CAD; CAD-11's groove ends cited | PASS | Doc §3. For each variant: the arc, fixed point, groove end, lead line, anchor hub, walls and clearances in the cam frame; the transform to B; axle_B and φ at brace and full draw; the fixed point and hub centre in B at full draw. CAD-11 cited: section 3.0 × 1.5; primary groove end 108.264, with D 12.9 mm inside it, on the R8 hub, mesh-confirmed; the cable R28 / R5 and the anchor hub are replaced | metrics `geometry.{A,C,D}` |
| 4. No threshold or test edited; full suite green | PASS | No limit, preset or check changed. Two changes are tightening only: the catch rule added to `valid`, and the anchor rules. In this task's own unmerged test `test_valid_rejects_slack_and_track_end`, the fixture gets `brace_x`, which the stricter `valid` needs; the assertions are unchanged | `git diff origin/main --stat -- tests px2_twin/core data` (empty); `PY -m pytest -q` |
| 5. SUP 14:55: (a) 0.77 % at full draw, rear-stop strain beside, nothing re-sized to it; (b) hand = cocking value on the hooks (STR-12 not merged: curve named); widened rows sized to the first of 517 N / 120 N at E 35 / 0.77 %, binding cap at E 30/35/40; (c) stack widening beyond ~4.5 mm stated and labelled | PASS | (a) Rear-stop strain 0.820–0.848 % beside each row; sizing at full draw only. (b) Hand on the hooks, y 10.0 [8.1], whole travel; the curve is named in the doc and the JSON note. Every widened row: binds = hand at all three E, at E 35 peak 434–495 N against 517. At E 40, hand 137.1 N; rear stop A 630 and C 623 N over 600, D 576 N. (c) +7.5 / +11.6 / +13.4 mm, labelled OUTSIDE; 30 mm +5.0 labelled 0.5 over | metrics `widened.*.{binds, at_E, stack}` |

**Convergence** (`PY -m px2_twin.sims.string_opt.cam_variants convergence`, writes `docs/strings/cam_proposal_convergence.json`). Every step is divided by 1, 2 and 4: draw step, RK4 steps, cam polyline step and carriage samples.

| Variant | k | Peak N | ΔU J | Hand on the hooks N [inner] | Brace Tp N | Brace x | Rear-stop force N |
|---|---|---|---|---|---|---|---|
| A | 1 / 2 / 4 | 428.10766 / 428.10766 / 428.10764 | 15.96961 / 15.96929 / 15.96921 | 110.31369 / 110.31381 / 110.31392 [106.16276 / 106.16194 / 106.16250] | 11.74803 / 11.74802 / 11.74802 | −42.73980 / −42.73979 / −42.73978 | 506.36181 / 506.36178 / 506.36177 |
| C | 1 / 2 / 4 | 379.10356 / 379.10360 / 379.10360 | 15.60510 / 15.60482 / 15.60475 | 97.19494 / 97.19602 / 97.19591 [93.94672 / 93.94825 / 93.94809] | 24.52487 / 24.52486 / 24.52486 | −40.91425 / −40.91423 / −40.91423 | 441.34307 / 441.34311 / 441.34311 |
| D | 1 / 2 / 4 | 333.96562 / 333.96573 / 333.96576 | 15.24204 / 15.24179 / 15.24173 | 92.38647 / 92.38775 / 92.38790 [89.56961 / 89.57113 / 89.57105] | 32.03599 / 32.03598 / 32.03598 | −42.64436 / −42.64435 / −42.64434 | 388.13592 / 388.13607 / 388.13611 |

ΔU moves by at most 0.40 mJ, hand by at most 1.4 mN, peak by at most 0.14 mN. Directions are mixed: ΔU goes down while hand and peak go up. Conservation |W − ΔU| ≤ 2.0 mJ on every row.

## Assumptions

- **E**: 35 GPa (30–40), `assumed`. μ 0.2 and the grip at R 216.77 on the ArmSpacer (preset `asbuilt_2026_12_01`): `assumed`.
- **Hook kink**: y 10.0 outer / 8.1 inner, CAD-11's read (branch). The handoff seat is C(−2.8, 19.5).
- **Limits and margins**, all `assumed`:
  - rotation 120° (lane brief), bolt efficiency 65 % (North Star);
  - brace margin 10 N at E 30 and catch margin 1.0 mm (this task);
  - anchor wall ≥ 2.0 mm, with 2.5 mm used to choose the lead; lobe wall 2.0 mm; lead ≥ 10 mm; free-cable gap ≥ 1.0 mm;
  - R8 anchor hub, today's size.
- **Catch seat** x −38.01 and the stow path: HANDOFF §3.3 and the handoff CSV, read-only. Plate outline: snapshot `plate_outer_C`.
- **Bore** R 5.983 (the auditor's read). The mesh gives 4.967, so the walls quoted are conservative.
- **Stack**: today's limb width in the stack is 25 mm and wider strips grow outward (CAD-10 §4). The ~4.5 mm allowance is Gabriel's.
- **Limb sections**: stadium 25 × 5 and 30 × 5; the widened rows use stadium sections with exact E·I scaling.

## Alternatives considered

| Cam (30 mm, E 35) | ΔU J | Peak N | Hand N | ΔU at 120 N, J | Brace behind catch | Brace slack after (E 30) | Wall | Rotation | Pick |
|---|---|---|---|---|---|---|---|---|---|
| B: primary ×1.3, R13 (submission 1) | 15.45 | 325.4 | 91.1 | 20.34 | **−7.01** | n/a | 5.5 | 93.6° | no: catch |
| s_p 1.1, R11 (scratch, not in the generator) | 15.14 | 315.6 | 90.1 | — | 1.23 | — | — | 102.1° | no: second track, 1.2 mm from the catch |
| A: R17 | **15.97** | 428.1 | 110.3 | 17.37 | 4.73 | 7.6 mm | 9.5 | 87.8° | alternative: the most energy inside the allowance, at its brace margin |
| C: R13 | 15.61 | 379.1 | 97.2 | 19.27 | 2.90 | 21.0 mm | 5.5 | 97.6° | alternative |
| **D: R11** | 15.24 | 334.0 | 92.4 | **19.80** | 4.63 | **32.1 mm** | 3.5 | 104.1° | **pick** |
| R9.5 (family edge) | 14.91 | 302.2 | 90.0 | 19.88 | 9.15 | — | **2.0** | 111.7° | no: on the wall rule, +0.4 % over D |

Pick D: it gives the most energy per newton of hand short of the wall limit, the largest brace margin, and the lowest load on the nut. A is the alternative if the stack stays at 30 mm and every joule counts: +0.73 J for +18 N of hand and +94 N at the nut.

## What I did not do or check

- **Cam stress.** The lobe root, the hub boss, the 0.71 mm flange under the cable groove (the same as today's part) and the M3 clamp screws were not checked. Cam mass and inertia were not computed.
- **The cable from the cam to the post.** Its wrap on the post and its clearance to the Tensioner and riser were not checked; only the cam's own lobe is checked against the free span. The higher cable tension at the CableKnob and the Tensioner ear was not checked either (see Noticed).
- **The return path** for a brace 2.9–4.7 mm behind the seat (STR-03 (b)), and the plate sweep against today's PlateSliderV3 in SolidWorks. The sweep uses the 2026-11-29 snapshot outline.
- **Not run:** the −y side, the two-support limb root (STR-10), the nut kink on CAD-11's read, 6 mm limbs, rising or eccentric cable laws, and a primary profile other than today's or a scale of it.
- **The hand force over the over-travel** is computed with carriage_statics' point solver, not STR-12's engine code; it matches STR-12 on its case to 0.005 N. The STR-12 branch itself was not merged or run.
- **The table of string lengths around the pick** is STR-03's, not done here. The first trims: dLp sensitivity is −0.0075 % strain and −1.0 N brace Tp per mm of primary for D.

## For the next lane

- **CAD (step 2):** the geometry is in `docs/strings/cam_proposal.md` §3 and in metrics `geometry.D` (A and C too). The CAD work:
  1. re-cut the cable layer to the R11 disc plus the anchor lobe;
  2. groove the arc and the lead (3.0 × 1.5);
  3. move the R8 hub and its revolve groove;
  4. leave the primary layer untouched.
  
  Then check the cable to the post, the Tensioner and CableKnob at 500–750 N, and the catch in the assembly.
- **STR-03:**
  - At 0.77 %, with stock widths up to 30 mm, every cam stores 14.9–16.0 J, so no build reaches 16.9 J stored (11 J at the bolt at 65 %). Widened, D gives 19.80 J at 38.35 mm (12.9 J at the bolt), outside the stack allowance. Gabriel's reading says to park that for him rather than relax the strain. That belongs with the pick, so it is not parked here.
  - Use the hook-held hand force, as here.
- **API:**
  - `cam_variants.solve(spec, base, cad, width, mode, dLp, dLs, hand=True)`, where `spec = dict(kind="variant", s_p=1.0, h_s=11, h_e=11, lead_from=-240)`;
  - `cam_variants.hand_on_hooks(design, cad, polys, ky, length_kink_y=3.5236)`;
  - `cam_report.cable_anchor(R, a_fix, a_end, states)`.

No package installed. PC: Winder shared with other lanes; at most 4 worker processes; no hang or slow tool.

Full suite on WINDER, `PY -m pytest -q -p no:warnings`:
- on dd3cdf3, the last rework code commit before the merge: exit code 0, **440 passed**, no failure, error, skip or xfail. It ran 16:18–16:49 with other lanes on the PC. An earlier run was stopped on purpose because code changed under it.
- on the merge 6e945ae, the submitted code (only this report changed after it): exit code 0, **449 passed** (the merge added STR-10's tests), no failure, error, skip or xfail. It ran 16:56–17:23.
