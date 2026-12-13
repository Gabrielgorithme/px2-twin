# Audit TWIN-GAB5 #1 — PASS-WITH-NOTES
Run 2, 2026-12-13T06:58:18+01:00, branch `run2/TWIN-GAB5`.

**Verdict: PASS-WITH-NOTES.** I found nothing that blocks: no wrong part, wrong number or unsafe mechanism.

- **Protected files and tests:** nothing under `run2/`, `ops/`, `CLAUDE.md`, `.gitattributes` or `docs/established/` changed. No existing test, budget or threshold changed; the only test file in the diff is the new `test_limb_load.py`, and its 3 tests pass.
- **Tip loads at the clamp mouth (my hand check):** I recomputed M = M(182) − Fn·(212.158 − 182) for all six states straight from `loads.json`. The mouth moments match `loads_tip_cad.json` exactly (−88.1, 390.9, 438.9, −76.9, 446.7, 501.6 N·mm). The slope check against the limb's own 157→182 slope comes out at 0.987–0.998. Scaling `rear_stop_E40`'s end force by 40/35 (decision 6) is correct, because LIMB-ROOT had scaled only the moments.
- **What the tip re-solve leaves untouched:** the root, crown-contact and mesh-3 results are identical to main, and the old s 182 tip rows are kept unchanged under `tip_s182`. The new exit-zone values match the handoff's table.
- **Physical sense:** the largest tip value is now about −0.054 % strain and 17 MPa contact pressure at full draw. That is far below the root's roughly 0.7 %, so the tip does not govern anything.
- **Limb colour rule:** the strain each limb colour is scaled against comes from the solvers' own files and is pinned by the new test. The over-travel strain has its own name (`limb_strain_overtravel_pct`), so the effort rows keep their behaviour on main. Nothing in the colour rule touches a margin or a limit.

Notes, none of them blocking:
- Screenshots were replaced by numbers read from the page, following CLAUDE.md (decision 11).
- In the engineering look the bolt now uses a different material. Its mean colour stays within about 3 RGB levels of the old one.
- The colour at mid draw is the brace state scaled by about 2.3. The handoff bounds the error at the root crown to just under one of the 12 colour bands.
- The tip's mu / material / mesh sensitivity runs were not repeated at the new exit; the handoff lists this as a next step.
- The solved brace (0.196 %) is not today's brace (0.1555 %); the handoff records it.
- The "previous round" block in my prompt held another audit's text even though this is round 1.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "Acceptance names screenshots; the builder substituted page-read numbers per CLAUDE.md 12-05 (decision 11). Accepted.",
    "Decision 14 changes the bolt's material in the engineering look (Lambert, colour x0.77 to match the old mean RGB within ~3 levels); a small visual change outside the limb fix, documented with numbers and old/new images.",
    "Mid-draw colours are the brace state scaled by about 2.3 (root crown compression shape error up to ~0.06 strain points, just under one 0.065 band); display only, documented, a true blend listed as an idea.",
    "Tip mu / material / mesh sensitivity rows not re-run at the CAD mouth (next steps). The tip is far from governing (-0.054 % / 17 MPa contact pressure at full draw vs root ~0.7 %), so not material.",
    "Solved brace states (0.196 %) differ from today's p2_sized brace (0.1555 %); the twin scales the field by 0.794. Recorded finding; re-solve listed as an idea.",
    "The prompt's 'previous round' field held another audit's text although this is round 1; ignored."
  ],
  "summary": "Recomputed the tip loads at the CAD mouth by hand from loads.json (all six states match, slope ratio 0.987-0.998, E40 force scaling correct); root/contact/mesh3 results identical to main and the old tip rows kept under tip_s182; colour-rule keys pinned by the new test (3 passed); no protected file, test or threshold changed. No C1 defect: PASS-WITH-NOTES."
}
```
