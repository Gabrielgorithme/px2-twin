# Audit TRIG-03 #1 — REWORK

Branch `task/TRIG-03`, commit `b6af38c` (base `d053bd8`), 2026-12-01, auditor AUD-W2 on Winder.
Scratch scripts: `C:\PX2work\run\AUD-W2.scratch\` (`tip_support.py`, `shoulder.py`, `compliance_budget.py`,
`double_seat.py`). Run them from the clone root with the venv python: `cd C:\PX2work\wt\AUD-W2` then
`%PY% C:\PX2work\run\AUD-W2.scratch\<script>`.

Every number below is a hand calc with `assumed` constants on `simulated` loads (2D latch twin). Nothing is validated.

## What it has to do (A.1, my words)

The 7075 nut carries a hardened SK5 blade (0.65 thick, 6.6 wide, bonded with toughened epoxy) as its catch face. The
sear's Ø3 nose dowel bears on it at N_ns ≈ 800 N (517 N string) to 956 N (600 N, μ 0.30, peak held). The dowel slides
along the blade face under that load:
- during the trigger creep, a few hundredths of a mm both ways;
- at release, outward about 1.48 mm, over the catch edge.

Friction μN_ns (up to 287 N) drags the blade along its length in the direction of the slide. Brief §2.1 and R9(c):
- the load presses the blade in, never peels it;
- the backing 7075 carries the load, not the adhesive;
- any residual bond shear stays ≤ 10 MPa.

So the pocket needs a 7075 wall at each end that the blade is dragged toward. Each wall must:
- have a real flat bearing face;
- carry the whole drag within R9b (≤ 250 MPa) if the bond lets go;
- stay out of the dowel's path, which rolls off the blade's outboard end onto the R8 periphery;
- leave the tip under the release load adequately supported (R9b);
- be machinable and assemblable, with the face position still set by the pocket depth.

## Assumptions: mine vs the builder's

| Item | Mine (from primary sources) | Builder | Diff |
|---|---|---|---|
| Rule | Brief R9(c): bond shear ≤ 10 MPa. R9(b): 7075 under each insert ≤ 250. D5: at 517 and 600 N. D12: μ 0.05–0.30, edge breaks 0.05–0.20, faces ±0.08 | same limits, both loads, three μ | none |
| Loads | N_ns from true runs | reproduced exactly (table below) | none |
| Release slide under full load up to the catch edge | follows from the builder's own bound (nut cannot turn until the dowel clears) | used for R9c, **not used for R9b at the tip** | F2 |
| Shoulder bearing face | 0.25 step minus edge breaks on both mating corners: 0.16 flat in the generated part, 0.05 with the builder's own build note (0.1 + 0.1), none at the D12 upper break of 0.20 | 0.25 × 6.6 full face | F1 |
| 7075 under the tip | wedge cut by R8: 1.10 deep at s = 1.0, 0.40 at s 1.30, 0.22 at the edge (s 1.40) | half-space, symmetric 45° spread | F2 |
| Wall stiffness | step-to-blade contact compliance and blade axial compliance in series | rigid blade, block in base shear only | F3 |
| Seating | two floors (deep floor + step top) both under the blade | "pocket depth sets the face" carried over unchanged | F4 |

## Findings

| # | Finding | Numbers | Reproduce |
|---|---|---|---|
| F1 | **The step's bearing face is mostly edge breaks (E: load on corners; B: R9b on the real face).** The blade shoulder's outside corner and the step's top edge are each broken 0.1, per the builder's build note, so they clear each other's inside corners. That leaves 0.25 − 0.2 = **0.05 mm** of flat bearing. The generator itself breaks only the blade corner and leaves a 0.16 flat (depth 0.40 → 0.56). At D12's 0.20 break there is no flat: corner on corner. The report's "step face if it takes all the drag 173.8 MPa (≤ 250)" uses the full 0.25. That is also the case the report relies on if the bond yields ("the blade bears on 7075 both ways"). | All the drag, 286.8 N (600 N, μ 0.30): **272 MPa** on the generated 0.16 flat, **869 MPa** on the specified 0.05, 290 MPa with 0.05 breaks. Limit 250. | `shoulder.py` (first block: generated shoulder interface points, then the per-break table) |
| F2 | **R9b under the thinned tip is checked mid-blade, not where the release slide ends (B, as review B2).** The 161.3 MPa = 956 / (6.6 × (0.098 + 2 × 0.40)) is a full symmetric 45° spread, with no script in the branch. At the end of the slide the contact is at the start of the 0.1 edge break (s = 1.345), 0.1 from the blade end. With the same model truncated at the blade end, the step raises the tip bearing from 181 MPa (0.65 tip, as released) to **264 MPa > 250**. That 7075 is also only a 0.22–0.40 mm wedge down to the R8 line, which the model does not count. The step's own outboard corner is that wedge. | 600 N: s 1.20 / 1.30 / 1.345 → 209 / 244 / **264 MPa**. 517 N: 227 MPa. Open pocket: 153 / 172 / 181. 7075 depth under the tip: s 1.0 → 1.10, 1.30 → 0.40, 1.40 → 0.22 mm. | `shoulder.py` (second block); `tip_support.py` (`step` table) |
| F3 | **The R9c pass (8.65 / 8.81 MPa, 12 % margin) rests on a stiffness model whose omitted terms all act on the unsafe side.** With the builder's own constants (worst corner E_a 3.0 GPa, bond 0.02), the bond stays ≤ 10 MPa only if the wall path has less than **7.4e-7 mm/N** of extra series compliance: **0.21 µm** at full drag. The 0.445 mm of full-section blade between the creep contact and the shoulder uses **67 %** of that budget (4.9e-7 mm/N). An order-of-magnitude strip-contact compliance on the shoulder gives 12.6–13.0 MPa. The inboard wall rests on the same model, so creep (inward, under full load) is in the same position. The acceptance line "≤ 10 MPa during creep and at release" is therefore not shown. The pass also depends on two hand-fit conditions (blade seated hard on the step during cure; inboard gap ≤ 0.01). On a part that holds the string, that is a "passes only if". | k_b 1.09e6 N/mm; builder k_wall 7.10e5; needed ≥ 4.66e5. Strip-contact estimate: k_wall 1.05–1.45e5 → bond 12.6–13.0 MPa (order of magnitude). | `compliance_budget.py` |
| F4 | **The stepped pocket seats the blade on two floors (E: assembly, tolerance realism).** The specified rebate is 0.25 ± 0.03 (hand-ground, hardened). Any mismatch with the milled step height means one of two things: (a) the blade rocks on the step and the catch face tilts; or (b) the tip floats on adhesive, unsupported by 7075 under the release load. The note does not say which floor sets the face. D12's tolerance set and the builder's tests move the face only in translation (±0.08), never in tilt. A face tilt changes the nut–sear contact normal, which the latch layout is built on (`ns_face_tilt_deg`). | Mismatch 0.01 / 0.03 / 0.05 → face tilt up to 0.28° / **0.84°** / 1.40° (inboard end on the deep floor, tip on the step, over 2.045 mm), or that much extra bond line under the tip. | `double_seat.py` |
| F5 | **The generator was rewritten from LF to CRLF.** `.gitattributes` is `* -text` (byte-for-byte), and the base file had 0 CRs. A 42-line change shows as 1072 changed lines, so any other lane's edit to `trigger_v3.py` will conflict on every line. | `git diff --stat d053bd841476 HEAD -- px2_twin/sims/latch_contact/trigger_v3.py` (554/518) vs `git diff --ignore-cr-at-eol --stat ...` (39/3); `git ls-files --eol px2_twin/sims/latch_contact/trigger_v3.py` → `i/crlf` | as given |

### What would close it (my recommendation, the lane decides)

- Make R9c hold without load sharing: bond alone ≤ 10 MPa needs ≥ 28.7 mm² of bond, i.e. a blade ≥ 4.35 long (3.045 today).
- The builder already found the free strength: lengthen the blade inboard (2.6 inboard gives 10.7 MPa; about 2.9 is needed). Then the walls are a second line of defence, not the pass condition. Check the inboard room against the pivot bore and the recess floor.
- Give the outboard wall a real flat (step height minus both breaks), sized for all the drag at ≤ 250 MPa.
- Check R9b at the end of the release slide with the real tip support.
- Specify which floor seats the blade, and add face tilt to the tolerance cases if the answer allows rocking.
- Restore LF.

## Checked and fine

- **Reproduction (C).** `r9c_runs.py` (4 processes, 81 s) + `r9c_bond.py` with the step parameters reproduce every number in the report:
  - N_max 753.9 / 780.4 / 823.8 / 874.9 / 905.6 / 956.0 N;
  - breaks 3.358–4.307°;
  - creep in / out 0.0146–0.0148 / 0.0019–0.0180 mm;
  - release slides 1.475–1.491 mm;
  - bond alone 14.27 MPa;
  - outward g 0 / 0.01 / 0.02 / 0.05: 8.65 / 10.43 / 11.35 / 12.58 MPa;
  - inward 7.22 / 8.81 / 9.82 / 11.40 MPa.
  - The 600 N μ 0.30 latched N_ns of 922.6 N matches review B5/B3 (922.7).
- **Sliding directions.** The finding that the dowel slides both ways during the creep (inward then outward) under full load is real and was missing from the review. Good catch.
- **Rejected alternatives.**
  - An end wall beyond the blade stands in the dowel's roll-off path. Shortening the blade by w drops R1 to 1.445 − w.
  - R8 → R9 overlaps the sear boss.
  - I agree a wall outboard of the catch edge is not possible without a redesign.
- **Gaming (F).**
  - No existing test, threshold or check is changed; only a new test file.
  - `LIMIT_BOND` 10 and `LIMIT_BEAR` 250 match the brief.
  - The parameter is opt-in and the candidate regenerates unchanged (tested).
  - h = 0.25 is not tuned to a limit within the builder's model: it is the best of 0.25 / 0.30 / 0.35 on both bond and tip bearing.
- **Provenance (H).** Loads are labelled `simulated` and hand calcs `assumed`. "Validated" is not used.
- **Commit identity.** All three commits are px2-winder@users.noreply.github.com (author and committer).
- **Geometry (my own probes).** The step lies inside the old blade footprint, ≥ 0.40 below the face. The face and the contact path are unchanged up to s 0.40; the tip is 0.40 thick from s 0.445.
- **Render.** `trig03_nut_step.png` is consistent with the generator.
- **Tests.** `px2_twin/sims/latch_contact` tests: see "Not checked" for the run status.

## Not checked, and why

- **Full `pytest -q`: not rerun.** Winder load note: one pytest at a time, and the builder reports 34 min. I ran the `px2_twin/sims/latch_contact` package only; result in the appendix.
- **No FE on the wall/bond load share.** F3's strip-contact compliance is an order-of-magnitude closed form, not a converged number. The finding stands on the budget (0.21 µm) and the blade term alone, not on that estimate.
- **R9a on the 0.40 tip's edge break, roll-off dynamics over the edge: not checked.** The builder assigns these to TRIG-02 / TRIG-11. The release slide is not simulated (the frames stop at the break).
- **Hardened-blade fracture at the ground rebate's inside corner: not computed.** The tip is supported, so bending is small, but the corner radius of a diamond-disc rebate is not specified.
- **Effect of a 0.3–1.4° face tilt (F4) on the latch: not run.** `ns_face_tilt_deg` re-derives the layout, so it is not a like-for-like as-built deviation; this needs a tilt term in the as-built tolerance parameters.
- **Convergence (D) on N_ns: not redone.** TRIG-01's solver step is used; the N_ns values are smooth across μ and force (×1.1607 scaling at every μ).
- **Third direction (dowel tilt 2–5.6 mrad loading one y end of the blade and the shoulder): not computed.** It makes F1–F3 worse, not better.
- **CAD.** No SolidWorks check (Winder, not a CAD task). The nut outline differs from the released one by 0.094 mm only.

## Out of scope (does not change the verdict)

- **Pre-existing (TRIG-09).** The R8 periphery cuts diagonally under the blade's outboard end on the released geometry too. The full 0.65 tip there sits on 7075 thinning to 0.02 at s 1.35 (`tip_support.py`, `open` table). The builder flagged it.
