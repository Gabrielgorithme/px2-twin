# Audit TENS-OPT #1 — PASS-WITH-NOTES
Run 2, 2026-12-04T00:07:10+01:00, branch `run2/TENS-OPT`.

I'm passing this branch with notes. Nothing I checked gives a wrong part, a wrong number or an unsafe mechanism. The one real safety finding, that the Tensioner's S-shaped root fails at a 154 gr shot, is stated openly, today's part included. It goes to a new task, TENS-ROOT, under a coordinator decision I found in the orchestrator's applied inbox (the 23:37 unblock note recording the 23:45 split), and CAD-A3 waits on it.

What I checked:
- **Files touched:** the branch only changes files under `docs/`. Nothing in `run2/`, `ops/`, `CLAUDE.md`, `.gitattributes` or `tests/` is changed. The last commit only records the split in the handoff; no numbers changed.
- **Dry-fire table:** I re-ran `dryfire_r02.py` on a scratch copy and its output is byte-for-byte the committed file. The limits are 271 kN at (b), 266 kN at (c) and 280 kN today. My hand check of the log-linear rule at (b) gives 75 × 4^((1700−930)/(1762−930)) ≈ 270.5 kN.
- **Cable lengths:** projecting the knob move onto the full-draw cable line (29.6°) gives about −3.3 mm from today to (b), against −3.29 claimed, and about +4.9 mm from (b) to (c), against +5.13. Both agree once the wrap change is allowed for.
- **Slot geometry:** the two legs are 7.157 mm at 167.0° and 5.000 mm at −152.58°, as stated. The take-up leg is square to the hand-force gradient (dot product about 0), so it does run at constant hand force.
- **Wing masses:** net area × 5.1 mm × 2.70 g/cm³ gives 8.25 g for the new outline and 10.94 g for (b)'s widened wing. The −24 % root stress is 349 / 460 MPa per kN from the FE table.
- **Recorded facts:** all three facts the builder wants recorded match the files they name.

The acceptance line asked for the wing boss to be sized; it isn't. Sizing moved to TENS-ROOT under that coordinator decision, and Decision 15 records it.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "Acceptance asked for the reshaped wing boss to be 'sized (AS-SIZE method)'; it is not. Sizing was moved to TENS-ROOT by the coordinator's 23:45 decision (run2_state inbox, unblock_TENS-OPT), recorded as Decision 15. The 3D FE that triggers it (S-root fails at 154 gr, today's part included) is one mesh and not converged, and the handoff labels it a flag, not a sizing. TENS-ROOT must settle it before anything is built; until then the Tensioner, today's included, is not cleared for a 154 gr shot at E40.",
    "The dry-fire limits use a log-linear fit between the EA 75 and EA 300 band points. The EA 75 Ts values move unevenly along the slot (930 N at (b), 1037 N at mid-dial, 894 N at C), so the limits do not change monotonically (C 266 > s0.75 262; leg end 279). The 271 vs 266 kN difference between (b) and (c) is within that noise. The method is AS-SIZE's and none of the stated conclusions change.",
    "At E40 the cam H1 boss root's 154 gr shot margin falls below 1.0 at (b) (0.99) and at C (0.93). The handoff deals with it through the stiffest-limbs table (§8) and says Gabriel was told about the drop at E35. He should see the E40 figure too after the bench test.",
    "Today's wing clearance differs between sections: §3 gives 4.83 mm, §11/clearance.json gives 1.63 mm (+Y, M3×35 slider screw). They come from different methods. Both are ≥ 0.5 mm; CAD-A3 should use the clearance.json value.",
    "Hand checks agree: the knob move projected onto the 29.6° full-draw cable line gives −3.3 mm (claimed −3.29) and +4.9 mm (claimed +5.13); the leg direction is square to the hand-force gradient (dot ≈ 0); masses check from net area × 5.1 × 2.70 g/cm³."
  ],
  "summary": "Re-ran dryfire_r02.py (output byte-identical: 271/266/280 kN), hand-checked the cable-length deltas, the dog-leg geometry and iso-line, and the wing masses and stress ratio; confirmed only docs/ changed and the coordinator's split decision exists. The unsized and failing Tensioner root is stated openly and handed to TENS-ROOT, so no C1 defect: PASS-WITH-NOTES."
}
```
