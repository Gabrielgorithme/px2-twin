# Audit TRIG-CHK2 #1 — PASS-WITH-NOTES
Run 2, 2026-12-03T08:28:41+01:00, branch `run2/TRIG-CHK2`.

I'm returning **PASS-WITH-NOTES** on TRIG-CHK2: I found no C1 defects, so nothing blocks.

**What holds up:**
- **Files touched:** the branch changes only `docs/handoffs/TRIG-CHK2.md` and `docs/trigger_chk2/*`. Nothing under `run2/`, `ops/`, the tests or `CLAUDE.md` changed. The DESIGN_LOCK edit retiring R9c came in through the merge from `main`.
- **Hand checks on the main numbers:**
  - Shoulder: 0.30 × 1039.6 / (6.55 × 0.24) = 198.4 MPa. The FE resultant is 311.86 N, which is exactly μN, so the catch-face load really is square to the pocket.
  - Riser stop: 311.8 / (6.55 × 0.25) = 190.4 MPa.
  - Hook: 225.9 / (6.55 × 0.58) = 59.5 MPa.
  - Tip floor average: 1212 / (6.55 × 2.05) = 90 MPa.
  - Insert tip: 750.8 × 1.006 = 755.3 MPa.
  - A rigid-body balance gives about 100–110 N of heel lift with no floor gap. The FE's 226 N with the 0.02 tip gap is plausible, and the hook has a large margin either way.
- **Inboard stop as drawn really fails.** The slot under the hook is 0.85 mm (1.25 − 0.40), so neither a Ø1 cutter nor R0.5 corners fit. The straight wall left is 0.09 mm, which gives 529 MPa.
- **Decision P3-3 (heel riser as the inboard stop) is allowed.** Section 0 lets the builder decide this. It keeps the 250 MPa limit (190.4 MPa) and only changes a part that hasn't been cut yet.
- **Mesh convergence:** every resultant at levels 1 and 2 agrees within 1 %.
- **Bore ligament:** I re-ran the level-1 FE myself to see why 0.3 mm around the bore was left out. The 987 MPa all-cells peak sits 62° from the load direction, at the end of the fixed ±60° pin arc, so it comes from the boundary condition. Away from it the bore edge carries about 310 MPa or less, so the reported 318 / 362.6 MPa is a fair number.
- **Insert tip ratio uses the right reference.** TRIG-03 took the worst over its bond settings. In this mesh the worst is E_a 2 / t 0.08, which is the denominator used. Against the stiffer bond (E_a 3 / t 0.02) the ratio would be 1.04 and the tip would fail.
- **Closing (R12):** captured and released at every μ and load for both eye sizes, interference 0, push 32.93°.
- **The four recorded facts** match the files they cite.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "Decision P3-3 hook end-face chamfer 0.10x45 does not fully clear an R0.13 step root: at riser and hook clearances both 0 the fillet stands up to 3.5 um into the chamfer-to-face corner (R - sqrt(R^2-(R-c)^2)). CAD-D should use a chamfer >= the root radius (0.13-0.15) or state a minimum clearance of 0.005.",
    "Insert tip fatigue margin is 1.1 % and rests on a dry/bonded ratio (1.006, extrapolated about +0.002) whose maxima sit at different stations (dry s 1.092, E_a2/t0.08 s 0.56). The denominator is correct (TRIG-03 took the worst combo, the soft bond), but this is the thinnest margin in the latch and should be named for the CAD/bench task.",
    "Deep floor takes 764-804 N concentrated on <= 0.28 mm of contact (about 440 MPa over the contact, 46 MPa over the drawn 2.645 mm floor) and is not in the pass-3 table. Add it to the recommended brinelling inspection along with the hook face, riser and shoulder.",
    "Script drawn_flat('riser') returns 0.26 (183.1 MPa in the JSON) while the handoff and recorded fact use 0.25 (190.4 MPa). This is stated in P3.3 but the JSON and handoff disagree. Align the script on the next touch.",
    "Auditor check: bore-ligament FE re-run at level 1. The 987 MPa all-cells peak is at 62 deg from the pin reaction, at the end of the fixed +-60 deg pin arc (BC artifact). Bore-edge tension >= 75 deg from the reaction is <= 310 MPa, so the 0.3 mm exclusion band and the reported 318/362.6 MPa are defensible.",
    "chk2v2_closing.json rows show min_pin_gap_mm -0.0035 in every case without comment. It looks inherited from the twin; worth one line in the handoff."
  ],
  "summary": "Checked the diff (docs only, no run2/ops/test edits), hand-recomputed shoulder 198.4, riser 190.4, hook 59.5, tip floor 90 MPa and the tip ratio reference, a rigid-body heel-lift estimate, L1/L2 convergence, the 0.85 slot geometry behind P3-3, the R12 closing table, and re-ran the bore-ligament FE to confirm the excluded peak is the pin-arc BC artifact. Numbers and recorded facts hold and P3-3 keeps every margin: PASS-WITH-NOTES."
}
```
