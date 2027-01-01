# Audit CAD-RESYNC-REAR #1 — PASS-WITH-NOTES
Run 2, 2027-01-01T23:46:35+01:00, branch `run2/CAD-RESYNC-REAR`.

The branch passes with notes: I found no blocker, and I fixed one missing line in the handoff myself.

**The four flagged test changes are correct, not weakened checks:**
- **Rear holder 0.66 -> 0.57:** this is a result, 263.6 / 460 MPa on the saved part. The test also gained a check on the shot value.
- **Five -> six entries, and the extra part name:** the right outer plate now has its own solve, because it is no longer the left plate's mirror image.
- **New solve key:** it matches `outplate_rearstop.json`, 136.2 MPa, settled within 1.5 %.

**"Previous round" field:** it held a cut-off audit verdict although this is round 1. I did not rely on it; everything below is from my own checks.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "Handle key, second contact state: on one mesh of the saved shape the handle-down solve (400 N knock, assumed) settles with the key turned the other way, pressing the hook lip's front edge: lip u 6.3, key 2.9, left half 1.18 (handle_halves.json, downK_left_5_spot, and again at 95 % load). Two other meshes agree on u 0.72 to 0.77, so it is taken as a solver state, but the handoff says this is not proven. Before the key and the body middle are cut (both 'ready' in CUT_GATE.md), load the case in steps from the key's real seated position, with its play, and show that the key cannot reach that edge."},
    {"severity": "info", "text": "The four flagged test edits are justified. Rear holder 0.66 -> 0.57 is 263.6/460 from holder_import.json; 5 -> 6 entries and the new part name are the right outer plate's own solve; the new key is 08158abd64daf56e, 136.2 MPa, +1.5 %. A check on the holder's shot value was added."},
    {"severity": "info", "text": "The handoff's shape table left out LimbCushion (2127.6 -> 2105.0 mm3, SCREW-HEADS-CAD's Fitted configuration), because compare.py sees a renamed configuration as old and new parts, not as a shape change. Row added in the audit fix. The mesh set, mass and sync.py already had it right."},
    {"severity": "info", "text": "FE-MOVE3.json: governing_peak_note on both outer plates, including the right plate's new entry, still quotes the 12-20 plate's cycle peak, 262.3 MPa against 6061's 276 (u 0.95). On today's 460 that is u 0.57. The 150 MPa in the handoff is the station reference solve, not the cycle peak, which was not quoted again for the new shapes."},
    {"severity": "info", "text": "Front holder: 334 MPa goes with 844 N per cushion (front_flush.json, p7c:both:3600:el52:a), as the cut list now says; SCREW-HEADS-CAD's handoff labels it 765 N. The press test limit stays at 765 N."},
    {"severity": "info", "text": "Two of the three bow piece solves carry an equilibrium warning (4.3 and 8.4 %). At u 0.47 this does not change the verdict."},
    {"severity": "info", "text": "The audit prompt's 'Previous round' field held a cut-off audit verdict although this is round 1. It was not used as evidence; the orchestrator's template may need a look."}
  ],
  "summary": "Hashed the 244 CAD files against the read (all match), re-summed the mass (2045.92 g, part by part), ran cad_stale (exit 0), traced the holder, plate, riser and handle numbers to their result files, reviewed the test edits, and ran the riser, cocking, field shape and handle fold tests (46 passed). No protected file changed.\nPass with notes: one audit fix commit (a missing LimbCushion row in the handoff) and one follow-up, the handle key's second contact state."
}
```
