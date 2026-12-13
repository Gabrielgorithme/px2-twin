# Audit HANDLES #1 — PASS-WITH-NOTES
Run 2, 2026-12-13T13:31:01+01:00, branch `run2/HANDLES`.

**Verdict: PASS-WITH-NOTES.** Nothing I found would give a wrong part, a wrong number or an unsafe mechanism.

**What I checked**
- **What changed:** only five new files under `docs/handles/` and `docs/handoffs/`. Nothing under `run2/`, `ops/`, `CLAUDE.md` or `.gitattributes`, and no CAD, twin, test or limit was touched.
- **Riser screws (main result):** I redid the sum myself. Both cables pull the Tensioner forward with 2 × 0.7703 × 3343 = 5150 N, so 2575 N per screw. On 8.78 mm² with yield shear at 0.577 Rp, that gives margins of 2.16 for 12.9 screws and 1.26 for 8.8. Lip bearing (4.69) and tear-out (3.61) also match.
  - The screw positions are in the CAD export: x -241.6, y +5.2 / -5.3.
- **Prying on the screws:** the builder's calculation leaves this out. The cable sits at z 20 and the riser face at z 23. Taking the riser's front edge as the pivot, each screw also sees about 1.3 kN of tension in a dry fire. Combined with the shear, the margins drop about 4 % (2.16 → about 2.08, 1.26 → about 1.21). That is under the 5 % threshold and changes no pass/fail.
- **FE numbers:** `tens_mount_fe.jsonl` holds C root 214.2 (L0) and 209.0 (L1) MPa per kN. DRY-FIX's T5 rows on main hold 214.5 and 212.8, so both facts match their files. The mesh check moves the result 2.4 %, the solve residual is 1e-10 and peak memory was 2.57 GB, under the 3 GB rule. The riser support really holds the part: 756 fixed nodes.
- **Wood:** all the strengths and densities match USDA Wood Handbook Table 5-3a. The neck bending (1.05 MPa), option A friction (1.23 normal shot, 0.61 dry fire) and seasonal movement (0.31 mm against 0.19 mm nut clearance) all recompute.
- **Decisions:** option B is the least disruptive choice, since nothing is machined. Keeping HandleMiddle in aluminium is the conservative choice, and no margin is lowered.

**Notes (none block)**
1. **The sketches are missing against the frozen acceptance.** The three rear handle sketches, `docs/handles/HANDLE_SKETCHES.md` and the hand-data comparison aren't on the branch. The coordinator moved them to REAR-HANDLE in main's spec commit 8a553ee9, quoting Gabriel. So this isn't the builder's fault, but the acceptance should be updated to match.
2. **The screw check should name the prying.** Add the moment from the 3 mm cable height (about 1.3 kN tension per screw in a dry fire, about 4 % off the margin).
3. **The lip check uses the full 4 mm.** The countersink takes 2.5 mm of it. With an effective thickness of about 2.75 mm, lip bearing falls to about 3.2 and tear-out to about 2.5, both still above 2.
4. **TopHandle is the swivel's stop.** So it and its M6 inserts may take some of the hand's cocking reaction, not "no load". Its wood verdict still stands.
5. **Two inputs are assumed, not sourced:** the seasonal swelling coefficient (0.0035 per % moisture) and the dowel strength.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "Frozen acceptance lists three rear handle sketches (PNG), docs/handles/HANDLE_SKETCHES.md and today's rear handle against hand data; none are on the branch. Main's spec commit 8a553ee9 (Gabriel 12-13, coordinator) moved them to REAR-HANDLE, so not a defect of this branch, but the acceptance line should be updated to match.",
    "Riser-screw check (handles_calc.py tensioner_paths) is pure shear; the cable at z 20 sits 3 mm below the lip face z 23, so with the riser front edge (x -235.6) as pivot each screw also takes about 1.3 kN tension in the dry fire. Combined margin about 2.08 (12.9) / 1.21 (8.8) instead of 2.16 / 1.26 (about 4 %, below materiality); worth stating.",
    "Lip bearing and tear-out use the full 4 mm, but the countersink takes 2.5 mm of it; with an effective thickness of about 2.75 mm, bearing is about 3.2 and tear-out about 2.5, still above 2.",
    "TopHandle is the HandleSwivel stop, so it and its M6 inserts can take part of the 120 N cocking hand reaction rather than 'no load'; the wood-yes verdict stands, but insert pull-out is unsourced.",
    "Seasonal coefficient 0.0035 per % MC and the Ø4 dowel shear 22.5 kN are assumed from memory, not sourced; neither changes a verdict (HandleMiddle stays 6061 either way, and dowels are only in option A)."
  ],
  "summary": "Recomputed the forward pull (2 x 0.7703 x 3343 = 5150 N), the M4 screw shear margins 2.16 / 1.26, lip, option A friction, wood checks and Wood Handbook values; matched the FE facts (214.2 / 209.0 vs DRY-FIX 214.5 / 212.8 MPa/kN), supports, memory and the screw positions in the CAD export; added a hand check of the prying from the cable height (about -4 %, not material). Docs-only diff with no protected paths touched; the sketches were moved out by main's spec, so PASS-WITH-NOTES."
}
```
