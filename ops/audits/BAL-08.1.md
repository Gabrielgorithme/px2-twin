# Audit BAL-08 #1 — REWORK

Branch `task/BAL-08`, commit `b6944690f2306b53a60ae4be91bb406397375dd6` (base `e99c1ba0d7e7`), 2026-12-01, auditor AUD-W2 on WINDER.
`PY` = `C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe`. Run every command from `C:\PX2work\wt\AUD-W2` (the audited commit). Scripts are in `C:\PX2work\run\AUD-W2.scratch\bal08\`.

The plugin, study and checks reproduce byte for byte, on the branch and on current `origin/main` (72a61a4). The launch table is BAL-02's merged energy balance, called unchanged. No test, threshold or check is edited. Four findings, all in what the bolt is said to do against the CAD around it:
- **F1.** The string's height at the nock is right only at the latch. From 4 mm after release to brace, the BoltGuide walls lift the string 0.61 to 0.82 mm **above** the Ø5 axis. The builder flags those walls itself. The doc and report say "0.11 to 0.57 mm below, nose-up through the stroke". That figure is the stated reason for Ø5 over Ø7, and SUP and BAL-05 have already taken it up.
- **F2.** The BoltSpring was read at its upturned lead-in lip. Its contact hump sits 2 mm lower and over the tang. The real gap is 0.69 mm, not 2.66. The proposed remedy (bend the spring 3 mm down) would drive it 2.3 mm into the tang.
- **F3.** The stated fit assumes the trough centres the bolt. A Ø5 rod in the R 3.57 trough has 1.07 mm of radial play.
- **F4.** The joules are on a 1.00 %-strain build that Gabriel's 0.77 % cap now rules out. The doc still says the 11 J floor is cleared, without that caveat.

## What it has to do (A.1, my words)

A bolt that lies in the BoltGuide trough (A. Slider, x −172.15 to −15.99, between the MidPlates). Its rear end reaches back through the 3.0 mm slot in the NutV2 head, between the two 1.9 mm claws, and touches the front of the string where the claws hold it at the latch. At release the nut turns top-forward about B(−185.99, 16.0). The string first takes up the slack between the claw path and the nock path. It then pushes the bolt about 145 mm, from x −183.1 to brace at −38, while the string's line of action sits in the cam-groove plane (z ≈ 25.4). The bolt has to:
- stay on the trough and under its hold-down (BoltSpring, A. Handles);
- keep the string on its nock face for the whole stroke, not only at the latch;
- carry the force at the nock (about 500 N class at the snap, 600 N design) in the tang, the shaft and at the tang root;
- be made with Gabriel's tools.

Gabriel picks a mass (154, 250 or about 400 gr) from speed, energy at the bolt and efficiency, so those must be on a build he would build. The nock width and its y are designed here and labelled `assumed`; the CAD has no bolt (CAD_CHANGES §10, CAD-11).

## Assumptions: mine vs the builder's

Primary sources: CAD-01 export meshes and transforms (Load pose), snapshot `2026-12-01_asbuilt`, `Handoff_2026-11-29/HANDOFF.md` §2, `CAD_CHANGES_2026-11-29.md` §4 and §10, `docs/cad/CAD-09_second_read.md` §4, Gabriel's answers of 2026-12-01.

| Item | Mine (primary source) | Builder | Agree? |
|---|---|---|---|
| Nut slot | 3.0 wide at \|y\| ≤ 1.5, full-round R 1.5 floor; floor z 22.5004 with the nut axes parallel to B, 22.52 to 22.59 in the saved pose (CAD_CHANGES §10, CAD-09 §4); claws 1.9 each to ±3.4; head front x −179.23 to −179.40 | 3.000, floor 22.552 (wall face −1.5), front −179.40 | yes. Floor clearance is 0.24 to 0.33 across the two poses (builder 0.28) |
| Nock intent | "2.5 × 12.0 flat-tang bolt nock, not modelled" (CAD_CHANGES §10) | 2.5 thick kept; length 12 → 18; 4.0 tall | yes, with the change explained (string to shaft end, reproduced) |
| BoltGuide trough | R ≈ 3.57 channel; bottom 23.07 (x −170) to 23.29 (x −100); walls to ±3.4 with tops 24.85 to 25.07 (my mesh sections) | R 3.568, bottom 23.554 + 0.00304·x, wall tops 24.87 to 25.31 | yes |
| String at the nock | Latch: 24.93 (latch_contact) to 25.39 (CAD sketch). **Over the guide the string cannot pass through the wall tops at \|y\| ≈ 3.4, so its z at the tang end is set there: 26.12 to 26.76** | 24.93 to 25.39 everywhere | **no → F1** |
| BoltSpring | Hidden in Load, 6061-T6, 4.75 g. **Underside hump at z 28.21, x −174.25, \|y\| ≤ 5.4, over the tang**; upturned lead-in lip 29.1 to 30.9 at x −172.4 to −169.9 | lowest point of the front 2.5 mm only, z 30.20 | **no → F2** |
| Lateral location of the bolt | Ø5 in R 3.568: radial play 1.068; the trough centres the rod only by gravity | "the trough locates the bolt", ±0.10 assembly band | **no → F3** |
| Energy for the shot | Gabriel 2026-12-01: strain cap 0.77 %. STR-11's 19.567 J case is at 1.00 % bending strain (1.009 % with membrane) | 19.567 J, E 35; strain not stated | **no → F4** |
| Load on the bolt | Draw force at the latch about 507 to 512 N; nut overload 600 N (North Star §4) | 600 N design; BAL-03 (unmerged) peak 298 / 400 / 524 N | yes |
| Frames, units | B, mm, N, g | same | yes |

## Findings

| # | Finding | Numbers | Reproduce |
|---|---|---|---|
| F1 | **Where the string meets the nock is computed at the latch only. Over 97 % of the stroke it is on the other side of the Ø5 axis** (standard A.4 and B).<br>• `bolt_string_on_tang` (sim.py l. 140–142, 303) and finding 3 use the string's free z, 24.93 to 25.39.<br>• The tang's rear face is flat in z (R 1.25 in plan only), so nothing holds the string at that height. Once the nock is over the BoltGuide, the cord has to pass over the wall tops at \|y\| ≈ 3.4, 2 to 3 mm from the tang end. This is the builder's own finding 2 ("the string rides on the guide walls"). That sets its z at the nock.<br>• The doc and report say: "the string pushes the nock 0.11 to 0.57 mm below the bolt axis… nose-up moment through the stroke" (bolt.md l. 167, report l. 34). The Ø5 choice rests on it: "the smallest stock size whose axis is not below the string" and "Ø7 puts the string 1.1 to 1.6 mm under the axis, three times the nose-up moment" (bolt.md l. 111–113; `bolts_v1.json` shaft.source).<br>• SUP 15:47 confirmed Ø5 on exactly that sentence. BAL-05's acceptance (SUP 15:40) now quotes "the string acting 0.11 to 0.57 mm below the axis (BAL-08)".<br>• Two of the builder's findings (2 and 3) cannot both hold as drawn.<br>• The latch-phase figure is still right where BAL-03's (unmerged) peak force falls, 0.1 mm into the stroke. So both phases must be reported, not one. | Frozen preset, Ø5 axis following the trough line (builder's fit):<br>• **String centre needed at the nock: 26.12 at 4 mm after release, 26.34 at 7.5 mm, rising to 26.76 at brace.**<br>• That is **0.61 to 0.82 mm above the moving Ø5 axis** (nose-down), from string x −179.1 to −38.6.<br>• **Tang-top margin 0.98 mm** (with the 0.2 break), against the reported 1.23.<br>• At 4× the sampling density (string, wrap and section grid): 0.63 to 0.83 above, margin 0.97 (`string_lift_fine.py`).<br>• `cad_baseline`: 0.82 to 0.83 above, margin 0.97, from 0.5 mm after release.<br>• Same walls, other diameters (the wall-set z does not depend on OD):<br>&nbsp;&nbsp;– Ø4: 1.11 to 1.32 above<br>&nbsp;&nbsp;– Ø6: 0.11 to 0.32 above<br>&nbsp;&nbsp;– **Ø7: 0.18 to 0.39 below**<br>• By the builder's own criterion ("smallest stock whose axis is not below the string"), the pick is Ø5 at the latch and Ø7 over the guide.<br>• If the walls are cut as asked in CAD-1796133406, the builder's figures apply again. That dependency is not stated. | `PY C:\PX2work\run\AUD-W2.scratch\bal08\string_lift.py frozen_2026_11_29` and `... string_lift.py cad_baseline`. Uses the plugin's own `string_path_round`, `read_guide` and `_section_x` with draw_force's cam tangent points. For each nock position it finds the lowest cord-centre z clearing the BoltGuide section, over the wrap and the first 30 mm of the string |
| F2 | **The BoltSpring was read on the wrong feature** (standard A.3, G).<br>• `read_spring` (design.py l. 147) takes "the lowest point of the front 2.5 mm", which is the upturned lead-in lip. Its underside is 28.43 at x −173, 29.10 at −172, 30.10 at −171 and 30.90 at −170.2; the builder's vertex read over the front 2.5 mm gives 30.20.<br>• The spring's underside dips to **z 28.21 at x −174.25** (\|y\| ≤ 5.4), directly over the tang in both the 12 mm and the 18 mm versions. The lip rises from there.<br>• Everything built on the 30.20 read is off:<br>&nbsp;&nbsp;– the WARN value of `bolt_spring_reaches_bolt`;<br>&nbsp;&nbsp;– finding 1 and its "spring matches a Ø7 bolt (30.04)";<br>&nbsp;&nbsp;– the "spring gap" column of §6;<br>&nbsp;&nbsp;– the remedy "bend the spring down about 3 mm (0.3 to 0.5 preload)";<br>&nbsp;&nbsp;– request CAD-1796133400, and SUP's BAL-05 line "a 7 mm shaft's top would be 30.04, still 0.16 clear".<br>• The part is hidden in Load and carries 6061-T6, so its free shape says little about intent either way. | Lowest gap over the delivered bolt: **+0.685 mm** at x −174.25 (stated +2.66).<br>At the hump:<br>• Ø5 full-height (5 mm) tang: +0.19<br>• Ø7 with a 4 mm tang: −0.32 (preload)<br>• **Ø7 shaft or full-height tang: −1.82** (stated "0.16 clear")<br>Bending the spring 3 mm down puts the hump about 2.3 mm into the delivered tang. | `PY C:\PX2work\run\AUD-W2.scratch\bal08\spring_gap.py` (export mesh, Load pose, \|y\| ≤ 1.25, every x from −182 to −169.8). Section check: `PY -c "import sys;sys.path.insert(0,'.');from px2_twin.sims.bolt.design import _part_B,_section_x;from px2_twin.sims.shot_energy.masses import latest_cad_export as e;t=_part_B(e(),'/BoltSpring-1');[print(x,_section_x(t,x)[:,1].min().round(3)) for x in (-178,-176,-175,-174,-173,-172,-171)]"` |
| F3 | **The stated fit assumes a lateral location that the trough does not give a Ø5 bolt** (acceptance line 2, "with its fit stated").<br>• The doc says "the groove does not guide the bolt; the BoltGuide trough does", with a ±0.10 axis-to-groove band (bolt.md l. 51, report l. 25).<br>• A Ø5 rod in the R 3.568 trough has 1.068 mm of radial play and is centred by gravity only. At a cant φ its axis moves 1.068·sin φ.<br>• The consequence is small: the tang meets a groove wall with a fraction of the bolt's weight, for its ~2.2 mm of engagement. But the statement is false as written, and the vertical side is open too (F2). | Axis shift:<br>• **0.10 mm at 5.4°**<br>• 0.20 at 10.8° (the worst-case clearance at the bands is used up)<br>• 0.25 at 13.5° (the nominal clearance is used up)<br>Past these cants the groove guides the tang. | Trough R from study §1 (`BoltGuide trough radius 3.568`); `PY -c "import math;[print(a,round((3.568-2.5)*math.sin(math.radians(a)),3)) for a in (5.4,10.8,13.5)]"` |
| F4 | **The joules Gabriel picks from are on a build over his 0.77 % strain cap, and the doc does not say so** (standard A.4, H).<br>• Energy basis: STR-11 `E_sweep.35.cad_today.nut_asbuilt.positions.latched`. Its bending strain is 0.99987 % (1.0089 % with membrane).<br>• STR-11's doc (l. 125): every one of its builds is over 0.77 %.<br>• Neither the doc nor the report gives the strain. Doc l. 30 says "The North Star floor is 11 J at the bolt; all three clear it at E 35."<br>• Whether 11 J is reached at 0.77 % is exactly what Gabriel asked to have parked if not (answers 2026-12-01). The efficiencies and the mass comparison carry over; the joules do not. | 19.567 J above brace at 1.000 % (bending) / 1.009 % (with membrane), against the 0.77 % cap.<br>Bolt energies 16.54 / 18.16 / 18.88 J are on that build. | `PY -c "import json;p=json.load(open('docs/strings/cad_string_path_metrics.json'))['E_sweep']['35']['cad_today']['nut_asbuilt']['positions']['latched'];print(p['U_above_brace_J'],p['strain_bending_pct'],p['strain_with_membrane_pct'])"`; `grep -n "0.77" docs/strings/cad_string_path.md`; `grep -n "clear it" docs/ballistics/bolt.md` |

**What would close them.**
- **F1.**
  - Compute the string's z at the nock along the stroke, with the guide as drawn and with the walls cut (CAD-1796133406). Run `bolt_string_on_tang` over the stroke.
  - In §6, give per OD the offset in both phases: near the latch, where the peak force falls, and over the guide. Give the spring gap from F2 beside it.
  - Correct finding 3, the §3 reasoning and `bolts_v1.json` shaft.source.
  - Send a correction to SUP and BAL-05 replacing "0.11 to 0.57 below, nose-up through the stroke". Ø5 may well stay; the reason has to be the right one.
- **F2.** Read the spring's lowest underside over the bolt's x span, not the lip. Correct the check value, finding 1, the §1 and §6 rows and the remedy, and file a correction to CAD-1796133400 (and SUP's BAL-05 line).
- **F3.** State the bolt's lateral play and the cant at which the groove takes over.
- **F4.** State the strain of the energy case beside the 19.567 J. Qualify the 11 J sentence: at 0.77 % the stored energy is not yet simulated (STR-13 / STR-03); the efficiencies carry over, and the joules scale with the build chosen.

## Checked and fine

- **C. Reproduction.**
  - `PY -m px2_twin.sims.bolt.study frozen_2026_11_29 <out>` is byte-identical to `docs/ballistics/bolt_study_frozen_2026_11_29.txt` (40 s).
  - `PY docs/ballistics/bolt_checks.py` is byte-identical to `bolt_checks.txt` (1 min 49 s).
  - On a scratch copy of `origin/main` 72a61a4 with the branch's bolt package overlaid, the study is byte-identical again. latch_contact has changed on main since the base; the result has not.
- **Plugin on all 7 presets** through `TwinEngine` (`C:\PX2work\run\AUD-W2.scratch\bal08\all_presets.py`): 5 PASS and 2 WARN on each, as reported. Frozen 57.57 / 47.35 / 38.16 m/s at 19.567 J. `cad_baseline` string-to-shaft 0.3185 (the tang-length reason holds). `frozen_cad_nut_z16` and `trigger_v3_candidate` have string-on-tang margins of 0.795 / 0.799 at the latch.
- **Masses, by hand.** B154: tang 177.3 + shaft 3308.5 + cone 65.4 = 3551.3 mm³ × 2.81 → 9.979 g = 154.0 gr. Densities 2.81 / 4.43 / 7.85 g/cm³ are handbook values. Euler for B154: π²·71 700·30.68/178.5² = 681 N, as stated.
- **Launch rows.** These are `shot_energy.launch(..., e_shot_j=19.567)` unchanged (test `test_launch_rows_are_shot_energy_unchanged`). The closure at dt 2 / 1 / 0.5 µs moves by < 0.001 m/s. It lies 1.44 / 0.36 / 0.10 % under the reference, inside BAL-02's stated band. Every row is `method` = closure at EA 300 kN, and labelled simulated on assumed inputs. The 65 % row is 0.65 × 19.567 = 12.72 J, labelled assumed. BAL-03 figures are labelled "not merged, not audited".
- **Energy source.** 19.567 J is read at run time from STR-11's merged metrics (`U_above_brace_J` 19.5667), not copied into a preset.
- **Groove fit and floor (y and z, centred bolt).**
  - Clearance 0.25 / 0.20 / 0.10 per side, from the CAD slot 3.000.
  - Floor clearance 0.28 at \|y\| 1.25 on the R 1.5 floor: 0.24 to 0.33 across the saved and latched poses.
  - Nut rotation: a point of the floor in front of the pivot moves down as the nut turns top-forward, dz/dθ = −dx, with dx 1.6 to 6.8. So the floor drops away, as stated.
- **Tang length 18.** The 12 mm tang crosses the shaft end on `cad_baseline` (−0.24) and on the CAD-drawn pose (−0.09), as reported. The plan-view check ignores z and is conservative: the shaft half-width at the string's z is ≤ 2.5.
- **Neighbour check (§9).** It reproduces: only the BoltGuide front end, 7 vertices. It skips hidden parts, so the BoltSpring is not in it; it is read separately.
- **F. Gaming.** `git diff --name-status e99c1ba0d7e7 HEAD` gives 14 files, all `A`. No test, threshold, tolerance or check definition changed anywhere else. The mutation tests (2.85 tang, 5.0 tall tang, 2 mm tang) fail the right checks. No nominal sits on a limit: the closest are fit 0.10, floor 0.28, cad_baseline string 0.32.
- **E. Part sanity, as designed.**
  - Tang 2.5 thick (above the 2.0 look-closely line), root at R 1.0 with the Ø2 cutter, a solid rod with no bonded joint.
  - Flats in a V-block: 7075 on the Genmitsu; Ti and steel on the school mill at low speed. Point filed or turned in a drill. Possible with his tools.
  - The tang at 600 N with the F1 offset of 0.82 mm: 60 + 73.8 = 134 MPa nominal (stated 112). With Kt 2 that is 268 MPa, against 350 for the steel rod (1.3 ×) and 503 for 7075 (1.9 ×). Lower than stated, still under yield. To be restated with F1.
- **H. Provenance.** Dimensions, materials and bands are `assumed`; the CAD reads are labelled as reads; launch is `simulated`; hand formulas are `assumed` and not used as checks. Nothing is `measured` or "validated".
- **Commit identity.** All 8 commits are `px2-winder@users.noreply.github.com`. No personal data in the diff.
- **Full suite** (`PY -m pytest -q -p no:cacheprovider` on b694469): 430 tests, all dots, no F or E, exit 0, the same count as the builder's. Warnings only: starlette/httpx, and the scipy quad roundoff in `test_sections_ripped`. It took 30 min (15:47 to 16:17) with three other pytest runs on Winder; that is load, not a fault. Log: `C:\PX2work\run\AUD-W2.scratch\full_suite.txt`.
- **D. My own F1 script.** At 4× the sampling, the results move by ≤ 0.02 mm.

## Not checked, and why

- **BAL-03 cross-check** (`bolt_bal03_crosscheck.py`). Not rerun: it needs a checkout of `task/BAL-03`, which is unmerged and in rework. Its figures are quoted as labelled.
- **Dynamics of the bolt.** Not modelled: pitch under the two-phase moment of F1, lift without a working hold-down, and how fast the string climbs onto the walls in the first 4 to 7 mm (the slack phase is not a straight string). That is BAL-05's work, which needs F1 and F2 corrected first.
- **The BoltGuide's rear end.** A square step: wall tops reach 24.6 to 24.85 within 0.1 to 0.4 mm of its rear face at x −172.15, with no ramp, and the string's underside is at 23.43 to 23.89. The string meets that face edge-on in the first few mm of travel. Measured from mesh sections, not modelled. Listed under "Out of scope" for CAD.
- **Swept volume of the rotating nut.** Not computed; direction only, as the builder did.
- **Cams and limbs at brace.** Not checked against the bolt; only the stowed Load pose was searched. In that pose the cams are at \|y\| ≥ 14.84 within the bolt's z band, from my mesh read, against the bolt's ≤ 2.5. The Preload export's floating frame was not resolved for this check.
- **String flattening and wrap on the R 1.25 end.** Not modelled, here or by the builder.
- **SolidWorks.** Not opened: Winder, read-only lane. Whether the BoltSpring in the CAD is a free or a deflected shape cannot be told from the export.
- **No images rendered.** The geometry was checked numerically from mesh sections, not by looking at a render.

## Out of scope (do not change the verdict)

- **O1, CAD (add to CAD-1796133406).** The BoltGuide's rear end is a vertical step. The wall tops (24.6 to 24.85 at \|y\| 3.0 to 3.4) start within 0.1 to 0.4 mm of x −172.15, with no lead-in, 1.0 to 1.4 mm above the string's underside. The string reaches it edge-first in the first 4 to 7 mm of travel. If the string is to ride on the walls, that end needs a ramp; if not, the walls come down (the request already asks).
- **O2.** The string riding over the walls passes 0.35 mm under the BoltSpring hump (cord top 27.86 at x ≈ −174 against 28.21). Any spring change for F2 has to keep the string clear as well as the bolt.
- **O3.** The frozen-preset gate `abs(e_own − 19.501) < 0.01` (sim.py) switches the energy basis silently if draw_force moves by 10 mJ (e.g. STR-15). The basis string records it, but nothing warns. Same pattern as BAL-02.3 out-of-scope 3.
- **O4.** Flight: the solid rods have FOC +0.5 % and no vanes. Out of scope, and the builder says so.
