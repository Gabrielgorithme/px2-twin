# Audit TRIG-03 #3 — REWORK

Branch `task/TRIG-03`, commit `3d28fca` (base `da920a8`), 2026-12-01, auditor AUD-M2 on MSI. This is a re-audit after #1 (AUD-W2) and #2 (AUD-W), both rework.

All loads are `simulated` (2D latch twin, TRIG-01 solver, merged with TRIG-11). Every stress below, mine and the builder's, is an `assumed` hand calc. Nothing is validated.

**Scripts.** They are in `C:\PX2work\run\AUD-M2.scratch\`. Run them from a clone root at `3d28fca`:
- `cd C:\PX2work\wt\AUD-M2`
- `set PY=C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe`
- `set S=C:\PX2work\run\AUD-M2.scratch`

My reruns used a `git archive` export of HEAD in `%S%\src`, so the clone was never written to.

## What it has to do (A.1, my words; written before I read the report)

The 7075 nut's catch face is now a hardened ground steel insert, 1.0 thick (Gabriel, option A, 11:24). A 0.35 rebate on its back leaves a 0.65 tip, which sits on a 7075 step. The insert's shoulder bears on the step face, so the 7075 backs it outboard. The pocket end wall backs it inboard.

The sear's Ø3 nose dowel bears on the tip at N_ns up to 823.8 N (517 N) and 956.0 N (600 N, μ 0.30). These are pre-merge figures; merged they are 817.9 / 949.2 N. Under that load the dowel slides along the face:
- creep: in 0.015, then out 0.018;
- release: out to s 1.345.

Friction (≤ 286.8 N) drags the insert along its length. Requirements:
- **R9c:** bond shear ≤ 10 MPa in both directions, at 517 and 600 N.
- **Walls:** a 7075 wall in each drag direction that can carry the drag on a real flat (R9b ≤ 250). That is the backup if the bond lets go: "the backing wall carries the load, not the adhesive", brief 2.1.
- **Load direction:** the load presses the insert in.
- **Geometry rules:** R5, R11, and R10 (no sharp corner at a loaded root).
- **Nothing new in the dowel's path.**
- **Hardened insert:** no unchecked stress raiser at a loaded section.
- **Build:** makeable, assemblable and inspectable with his means. The pocket depth sets the face, and the fit closes in the stated order.

## Assumptions: mine vs the builder's

| Item | Mine (primary sources) | Builder | Diff |
|---|---|---|---|
| Loads | N_ns max 823.8 / 956.0 (pre-merge), 817.9 / 949.2 merged (my rerun) | same | none |
| Bond line under the heel | 0.05 ± 0.03 (D12; the builder's own tip model, `LINES`) | 0.02 / 0.05 / 0.08 in the tip model; **0** in the shoulder-flat calc | **F1** |
| Load through the rebate root | the drag not taken by the tip's bond line (heel bond share and shoulder bearing); all of it if the bond lets go | bending from N_ns only (beam has no axial term) | **F2** |
| Root radius | ≤ 0.02 (spec), no minimum; root surface milled before hardening, not lapped | "any radius passes", allowable with ground-surface ka 0.83 | **F2** |
| Fit sequence | rebate milled 0.35; step accepted 0.31–0.39; lapping the tip back only deepens the rebate | "rebate lapped to the measured step, 0.00..+0.02" | **F3** |
| Deep floor | Ø2 profile pass (tool axis y, R 1.0) reaches 0.885 of 2.645; the rest is in the tool's corner fillets | "deep floor and step top: Ø2 finishing pass; only the step face, its root and the inboard wall root filed" | **F3** |
| Inspection and heat treatment | no microscope and no heat treatment in his stated means (NORTH_STAR 4, brief Gate 0) | "measuring loupe / USB microscope"; "harden ~HRC 58 and temper" | **F4** |
| Insert | 1.0 / h 0.35 / tip 0.65 (Gabriel); s_in 3.4 bounded by R11 (3.5 gives 1.471) | same | none |

## Findings

| # | Finding | Numbers | Reproduce |
|---|---|---|---|
| F1 | **The shoulder bearing flat leaves out the bond line under the heel (B: R9b on the real bearing face, as audit #1 F1; F: the band passes only on the builder's calc).** The insert sits on its heel bond line, 0.05 ± 0.03: D12, and the builder's own `LINES` in `trig03_tip_root.py`. Its shoulder face therefore starts b above the deep floor, but the 7075 step face starts at the floor. The overlap is h − c_top − b − sb; `shoulder()` computes h − c_top − sb. The generator draws the insert seated with no line, so the drawing hides it. The acceptance line "a 7075 wall backs the insert" rests on this flat carrying all the drag, and the 0.04 ± 0.01 band (decision TRIG 15:05) was sized on it. | All 286.8 N, 600 N μ 0.30:<br>• Builder, h 0.31, breaks 0.05: 206.9 MPa.<br>• Same case with b 0.02 / **0.05** / 0.08: 228.7 / **271.6** / 334.3 MPa.<br>• h 0.33: 206.9 / 241.4 / 289.7.<br>• Nominal h 0.35, breaks 0.04: 173.8 / 197.5 / 228.7.<br>• h 0.35, breaks 0.05, b 0.08: **255.6**.<br>At h 0.31 the pass needs b ≤ 0.036. Generator geometry confirms the drawn flat is 0.27 (n 0.69–0.96) and that it shrinks 1:1 with b. TRIG-12 envelope, h 0.31, b 0.05: 279.9. | `%PY% %S%\shoulder_bondline.py` (generator geometry, then the band table); render `%PY% %S%\render_shoulder.py %S%\shoulder.png` (my copy: `%S%\shoulder_bondline.png`) |
| F2 | **The rebate root in the hardened insert carries the drag in tension, and the root check leaves it out (B: the root rule checked on a subset of loads; E: stress raiser at a loaded root; SUP 15:40).** `solve()` is a bending beam with no axial term. Yet everything the tip's bond line does not take passes through the root to the heel's bond and the shoulder: 28–58 % of the drag with the bond intact and no shoulder contact (more with contact), 100 % if the bond lets go. The report's conclusion "with the sharp-notch bound any root radius passes, so none is required" fails under the builder's own bound once the tension is added. The bound then needs r ≥ 0.027, but the spec caps the root at ≤ 0.02 so that it clears the 0.03 minimum step-top break, which leaves no window. The builder rejected "rebate 2.0" because it "needs a defined minimum root radius"; A4 now needs one too.<br>Two more points:<br>• The root surface is milled before hardening and not lapped. The fatigue allowable uses the ground-surface factor; as milled it is 585, not 764.<br>• The root is a sharp re-entrant corner at a 35 % section step in a part hardened after machining: the classic quench-crack site. Answered under "SUP 15:40". | Worst back fibre at the root is at s 1.34, end of the release slide (`no_wedge`, E_a 3, line 0.02 + 0.02). It is axial plus the builder's own bending at the same position and row.<br>**Bond intact, no shoulder contact:**<br>• 517 N: 27.9 + 35.0 = 62.9 MPa nominal → sharp bound r 0.01 (12.83): **807 > 764**.<br>• 600 N, shoulder k 1e6: 80.8 → **1036 > 1000**.<br>**Bond lost:**<br>• 600 N: 66.9 + 40.6 = 107.4 → **1378** (r 0.01) and **1006** (r 0.02, Kt 9.37), against 1000.<br>• 517 N: 92.6 → 1188 / **867** against 764.<br>Builder's own figure, bending only: 533 / 459.<br>With the builder's stepped-bar fit (Kt 3.79 at r 0.02, 3.32 at r 0.03): 238–407, a pass even against 585. So a real radius works; the spec does not guarantee one. | `%PY% %S%\root_tension.py` (vectorised, about 20 s; uses the builder's `geometry()`, `solve()`, `kt_root()` and `kt_sharp_bound()`) |
| F3 | **The build sequence cannot deliver the fit across the accepted step band, and it files more of the seating floor than it says (E: assembly in the stated order; tolerance realism).**<br>(a) The rebate is milled 0.35 before hardening. Lapping the tip back afterwards can only deepen it. For a step measured at 0.31–0.32, which is inside the accepted 0.31–0.39, rebate − step is already +0.04 / +0.03, outside 0.00..+0.02, and the stated method makes it worse. The tip then floats on more epoxy than the +0.02 the tip study covers. The alternative, lapping the heel, moves the face that the deep floor is meant to set.<br>(b) For steps 0.35–0.39 the fit thins the tip to 0.59–0.65. The tip study runs 0.65 only.<br>(c) The Ø2 profile pass cannot reach 0.76 of the deep floor next to the step face, nor 1.0 next to the inboard wall. So 67 % of the heel's seating floor is filed (D12 ±0.05), not milled (±0.02). The filed strip under the shoulder lifts it exactly like the bond line in F1 if it is left high. The spec does not say to file it as a relief below the milled floor. | (a) Step 0.31 / 0.32 → +0.04 / +0.03 before lapping.<br>(b) Unnotched maximum, all 48 rows, tip 0.65 / 0.61 / 0.59: 600 N 750.6 / 803.6 / 835.4; 517 N 646.8 / 692.5 / **719.9** against 764. That is a pass, with 6 % margin at 0.59 before the drag tension of F2 (+63 MPa with the bond lost → about 783).<br>(c) Milled 0.885, filed 1.760 of 2.645. | `%PY% %S%\tip_lapped.py` (builder's `study()` at h 0.35 / 0.39 / 0.41, then the fit table and the milling reach) |
| F4 | **The build spec relies on means that are not stated and on a check that the named instrument cannot make (SUP 15:40; NORTH_STAR 5.6; E: tolerance realism).**<br>• **Breaks.** The pass in F1 depends on two breaks held to 0.04 ± 0.01. A 10× measuring loupe (0.1 mm graticule) cannot tell 0.03 from 0.05. A calibrated microscope at about 50× or more can. Neither is in the stated means, and the spec names the loupe first.<br>• **Root.** The ≤ 0.02 root needs a square end mill with an unchamfered corner, and many carbide end mills carry a 0.02–0.1 corner chamfer or hone. Not named.<br>• **Heat treatment.** Gabriel decided a "hardened ground steel insert". The spec turns that into home hardening of "O1 / 1095 class" after milling: no steel chosen, no austenitising temperature, no quench medium (oil vs water decides the crack risk at F2's root), no decarb protection on the surfaces that are not lapped (root, shoulder), no tempering temperature, and no flatness or crack check after hardening. | Inspection: ±0.01 on a 0.04 break is ±25 % of the feature. The primary sources list no microscope and no heat treatment. | `grep -rniE "loupe\|microscop\|quench\|heat.?treat" TRIGGER_AGENT_BRIEF.md ops/NORTH_STAR.md docs/trigger_v2/00_constraints.md` (no hits); `grep -n "Harden\|loupe" docs/trigger_v3/trig03_rework2.md ops/decisions/TRIG.md` |

### What would close it (my view; the lane decides)

- **Undercut reliefs instead of breaks at the shoulder.** Put a radiused groove (e.g. R 0.1) into the insert's tip back at the rebate root, and a relief in the deep floor in front of the step face. Then neither mating corner needs a break that eats the flat, and the insert root gets a real radius made before hardening: about Kt 2 instead of an unbounded sharp corner.
  - Flat ≈ h − b − 0.02, which is 0.21 even at h 0.31 and b 0.08 (207 MPa).
  - This fixes F1 and F2 together, inside Gabriel's 1.0 / 0.35 / 0.65.
  - Recheck the tip section at the groove, with the axial term.
- **Add the axial term to the root check.** Use the bond-intact share and the bond-lost case, at 517 and 600 N, with an as-milled surface factor if the root is not lapped.
- **Fit sequence.** Mill the pocket first, measure the step, then mill the rebate to step + 0.00..0.01 before hardening, or mill it shallow and lap down. Run the tip study at the thinnest tip the sequence allows. File the corner strips of the deep floor as a relief (0.02–0.05 below the milled floor).
- **Build spec.** Name the inspection instrument and its resolution, the end mill corner requirement, and the heat-treat route. My suggestion: O1, oil quench, foil wrap or anti-scale, temper at once, then a flatness and crack check under the microscope before bonding.

### Earlier findings

| Audit | # | Status |
|---|---|---|
| #2 | F1 tab beyond R8 | **Fixed.**<br>• Step clipped to the R_p sector. 7075 outside the released outline 1.3e-5 mm²; r max near the catch edge 8.0549 (released 8.0552).<br>• Dowel path rerun on the merged code, μ 0.05 / 0.15 / 0.30, identical to released: break 3.378 / 3.759 / 4.311°, pull 18.15 / 27.14 / 36.67 N, min push 26.1526 / 26.1525°, interference 0. Largest frame difference 0.034° in the approach. |
| #2 | F2 tip bending at a sharp root | **Moved off the contact path** (bending 41.5 MPa nominal, reproduced). The drag the same root carries was not checked: **F2** here. |
| #2 | F3 bands | **Logged** (TRIG 15:05, tightening only). The pass it buys does not hold with the bond line (**F1**), and the inspection is not credible as written (**F4**). |
| #2 | F4 as-built bond area | **Fixed.** Floors 4.6146; R9c bond alone 9.42 / 9.56 / 9.71 at w 6.6 / 6.5 / 6.4 (600 N μ 0.30), reproduced. |
| #2 | F5 one seating geometry | **Fixed** in the contours and the text. The fit procedure itself fails part of the band: **F3**. |
| #2 | F6 CRLF | **Fixed.** 36 text files `i/lf`, 2 PNGs. |
| #1 | F3 (wall-stiffness dependence) | **Closed** by bond alone 9.71 MPa (no wall credit). |

## SUP 15:40 questions answered

| Question | Answer |
|---|---|
| 0.04 ± 0.01 stoned breaks on the hardened insert | **Makeable** by hand with a fine stone, approaching from below with a check between passes. The 7075 step-top edge can be filed the same way; it sits in an open pocket. **Inspectable** to ±0.01 only with a calibrated microscope (about 50× or more, edge viewed end-on at the part's side faces). A 10× measuring loupe cannot. No such instrument is in his stated means (**F4**). |
| Rebate root ≤ 0.02, milled before hardening | **Makeable** with a square end mill whose corner is unchamfered (must be named), at the school mill. **Inspectable** at the insert's two ends in profile with the same microscope. **But** the spec gives no minimum, and with the drag included the root needs one (**F2**). |
| Sharp inside corner hardened afterwards: quench-crack site? | **Yes.** A sharp re-entrant corner at an abrupt section change (1.0 → 0.65) is the standard quench-crack initiator in hardening guidance (`assumed`, general heat-treating references, not computed).<br>• Risk is low for 1 mm O1 quenched in oil and high for water-quenched 1095. The spec allows either.<br>• The root carries 63–107 MPa nominal tension (**F2**). A 0.05–0.20 mm quench crack there gives K ≈ 0.9–3.0 MPa√m (`assumed` edge-crack formula). That is about the fatigue threshold of hardened high-carbon steel (about 2–5, `assumed`) and far below K_IC.<br>• Probably not a sudden fracture, but not shown to be safe. It cannot be seen once bonded. A radiused relief removes the question. |

## Checked and fine

- **Reproduction (C).** In a clean export, `trig03_bond_asbuilt.py`, `trig03_tip_root.py`, `trig03_tip_root_convergence.py`, `trig03_dowel_path.py` and `trig03_optA_spec_and_render.py` regenerate every committed table, all four spec JSONs and the render **bit-identically** (`git status` clean).
- **True runs.** `r9c_runs.py` on A4, 4 processes, merged code: N_ns max 749.3 / 775.3 / 817.9 / 869.6 / 899.8 / 949.2 N (the report's 817.9 / 949.2), breaks 3.378–4.311°.
- **R11 and s_in.** R11 1.5586 at s_in 3.4. s_in is set by R11, not tuned to R9c: s_in 3.5 gives R11 1.471 (fail) and 3.3 gives 1.647. Bond alone at 600 N μ 0.30, w 6.4: 9.93 / 9.71 / 9.51 for s_in 3.3 / 3.4 / 3.5 (`%PY% %S%\shoulder_bondline.py`).
- **R5, lip.** R5 behind the heel 2.895; lip on the face 0.
- **Tip thinned by the fit (F3 b).** Still within the builder's limits on unnotched bending: 719.9 / 835.4 against 764 / 1000.
- **7075 step root.** Filed square, so sharp. R10's text says "never at a load-bearing 7075 root", but the step is stubby, 0.35 × 2.2 × 6.6. Even with the bond lost: base shear 19.8 MPa, base bending 10.8 MPa (`%PY% %S%\shoulder_bondline.py`, last line). The released nut's pocket ends are square filed corners too ("square ends: ENGRAVE + FILE"), and the review agreed R10 on that design. Not a finding.
- **Gaming (F).**
  - The diff to code is `trigger_v3.py` (opt-in parameters; released params regenerate unchanged, tested) plus new files.
  - No test, threshold or check from main is touched.
  - The post-merge edit to the branch's own tests (f844548) excludes one point, the catch-face line's inboard start, which follows `ns_blade_len_in_mm`, and asserts its position exactly. That is justified.
  - `LIMIT_BOND` 10, `LIMIT_BEAR` 250.
  - The 0.04 band has its own decision entry and tightens only (see F1 and F4 on whether it delivers).
- **Provenance (H).** Loads `simulated`, stresses `assumed`. "Validated" is not used.
- **Commit identity.** All commits `da920a8..HEAD`: author and committer px2-winder@users.noreply.github.com.
- **Tests.** `python -m pytest -q -p no:cacheprovider` on `3d28fca`, MSI, 16:01–16:31, alongside my reruns:
  - 474 passed, 0 failed, exit 0;
  - warnings only: StarletteDeprecationWarning, and scipy IntegrationWarning in `draw_force/test_sections_ripped.py`;
  - log `%S%\pytest_full.log`.

  The TRIG-03 tests pass. None of them looks at the heel bond line at the shoulder, the axial load at the root, or the fit sequence.

## Not checked, and why

- **No FE.**
  - F1 is a bearing calc on the overlap.
  - F2 is a 1D axial shear-lag bar plus the builder's Winkler beam, with chart and Inglis Kt and an `assumed` shoulder stiffness swept from 0 to 1e6 N/mm. The finding stands on the builder's own bound, not on a converged peak.
  - Notch sensitivity of hardened steel at r 0.01–0.02 is not applied; it would lower a fatigue peak, not a static brittle one.
- **Quench-crack probability.** No data. Stated qualitatively, with a K estimate.
- **Third direction.** Dowel tilt of 2–5.6 mrad loads one y end of the tip and of the shoulder flat. Not computed; it makes F1 and F2 worse.
- **Convergence (D) of N_ns.** Not redone: it is TRIG-01 / TRIG-11's solver, audited there. The merged code moves N_ns by −0.7 %. The beam grid convergence reproduces bit-identically.
- **Tolerance Monte Carlo on the A4 spec.** Not run. The face, edge and dowel path are identical to released.
- **CAD.** Not a CAD task; no SolidWorks lock taken. The nut outline outside the insert equals the released one.
- **Bond-intact share at the inboard wall during inward creep.** Not modelled. Bond alone covers it: 9.71.

## Out of scope (does not change the verdict)

- **R9c at TRIG-12's envelope N_ns 985.3 N** (SUP 14:55: "if this round can"; the report does not give it). Bond alone on A4's floors: **10.01 / 9.85 / 9.71 MPa** at w 6.4 / 6.5 / 6.6, against 10.
  - At the brief's narrowest width it is over 10 by 0.1 %. s_in cannot grow (R11).
  - TRIG-09 judges it. Command: `%PY% %S%\shoulder_bondline.py` ("R9c bond alone" table, with the s_in sweep).
- **Peel and epoxy compression** in the Winkler model: A4 56.7 / 697 MPa, released 58.1 / 700. Pre-existing; TRIG-09.
- **Nut polygon voids.** The A4 nut polygon has 3 internal voids of 0.0003–0.0006 mm² (epoxy pockets at the shoulder corners); the released nut has none. The spec export carries the exterior only, so no effect today. Worth knowing for any code that reads `nut.interiors`.
