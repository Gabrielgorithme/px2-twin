# Audit TRIG-GLUE #1 — PASS-WITH-NOTES
Run 2, 2026-12-03T19:25:38+01:00, branch `run2/TRIG-GLUE`.

I find no C1 blockers. The verdict is **PASS-WITH-NOTES**.

**What I checked:**
- **Numbers vs. the file:** I pulled every governing value out of `docs/trigger_glue/tg_study.json` for all 3 joints, all 6 adhesive spread pairs, L1 and L2, at 600 N and 517 N. Every cell in the checks table (section 3) matches.
- **Recorded facts:** the L2 peel at 600 N is 176.4, 186.2 and 91.0 MPa and the shear is 90.6, 86.2 and 89.8 MPa, which matches the stated 91–186 and 86–90. The labels (simulated loads, assumed stresses) are correct.
- **Allowable:** 24.1 × 0.7 × 0.6 × 0.8 = 8.1 MPa, and × 0.3 = 2.4 MPa. 3500 psi is 24.1 MPa. It is labelled assumed.
- **My own hand estimate:** the G1 inboard face carries 1085–1500 N in tension over 2.63 × 6.55 mm. That is a 63–87 MPa *average* peel, about 2× under the FE peak of 176 MPa, which is plausible for peel. The average alone is already above the bulk tensile strength of any of the three adhesives, so "not feasible" is robust. Physically it makes sense too: the steel piece is pulled outboard along the hook path, so the inboard face opens, and the bond-lost run shows the same outboard slide.
- **Convergence:** bond values move less than 2 % from L1 to L2 and steel −5 to −6 %. The 7075 pocket corners are flagged as not converged and do not decide the verdict.
- **Bond-lost case:** I checked that the 7075 body is one connected piece in each geometry. In G3 it is a C-shape around the steel that is open on the outboard side. Nothing in the geometry holds it from moving inboard, so the "not fail-safe" conclusion holds.
- **Protected paths:** nothing under `run2/`, `ops/`, `CLAUDE.md` or `.gitattributes` changed.
- **Safety direction:** the outcome keeps the bought steel nut, so no margin is lowered and nothing becomes less safe.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "Handoff section 1 lists 'best case (600 N ...)' as peel 64-191 / shear 50-97 MPa, but 63.6 and 50.2 are 517 N L1 values (G3 tb0.20 Ea1.6); the 600 N ranges are 74-191 / 58-97 MPa. The verdict is unaffected.",
    "Handoff section 2 says the bond has '>= 5 element rows' across it. tg_fe.py gives nrow = max(nb, ceil(tb/h_min)), so at L1 (h_min 0.02, nb 2) t_b 0.05 has only 3 rows. The L2 nominal case has 10 rows and the 0.05 values sit within the reported spread.",
    "Section 3 convergence note calls the bond values 'face averages away from the ends'. They are cell maxima excluding one t_b at each face end (bond_faces 'ends_excl'), not averages. Please fix the wording.",
    "In the bond-lost solve, 7 of 12 runs stop at the it_max=25 active-set cap without converging (all of G3, some of G1/G2). The fail-safe conclusion rests on the >500 mm mechanism motion on the regularising stiffness, which does not depend on the active set settling. A sentence saying so would help.",
    "G3 bond-lost: the 7075 is one connected C-body (head + inboard wall + lower nose) that is open outboard. The mechanism is the whole 7075 body sliding inboard off the steel, not the head alone 'pulled off'. The 'not fail-safe' conclusion is the same."
  ],
  "summary": "Re-extracted every checks-table value and recorded fact from tg_study.json (match); recomputed the DP460 allowable chain; hand-estimated the G1 inboard-face average peel (63-87 MPa from F_n/area, consistent with the 176 MPa FE peak); checked L1->L2 convergence, the bond-lost mechanism geometry (7075 connectivity) and protected paths. The not-feasible verdict is robust by 1-2 orders of magnitude and lowers no margin; PASS-WITH-NOTES for wording/mesh-row/iteration-cap notes."
}
```
