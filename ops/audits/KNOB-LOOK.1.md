# Audit KNOB-LOOK #1 — PASS-WITH-NOTES
Run 2, 2026-12-31T21:31:15+01:00, branch `run2/KNOB-LOOK`.

KNOB-LOOK passes with notes: I found no defect that blocks the merge. I read the models and re-derived the main numbers by hand, but re-solved nothing.

- **Load:** the solves react about 5060 N (B) and 5170 N (A) for the 5050 N asked, so A's load is about 2 % on the high side.
- **Stresses:** the stored results match the handoff. A's groove reads 381 / 385 MPa, B's hole edge 279 / 365 MPa and B's screw 510 / 638 MPa.
- **Bar geometry:** his CAD bar's mass of 80.16 g gives 28 527 mm³, which matches the volume in the README.
- **Scope:** nothing changed under `run2/`, `ops/`, `CLAUDE.md` or `.gitattributes`, and no CAD part file was touched.
- **Gap in B:** the blind M6 thread in B's knob has too little room to be drilled and tapped as drafted. This matters only if Gabriel picks B, and it can be fixed when the CAD is drawn.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "If Gabriel picks B, fix the knob's blind M6 thread before it goes in the CAD (docs/dryfire/knob_look/model.py `knob`, CableKnob_B.step). The M6 x 12 screw ends at z 21.4, the hole is flat at z 22.2 and the knob's top is at 23.5. That leaves 0.8 mm past the screw's end, less than a bottoming tap's lead (about 1.5 to 2 mm), so the screw can jam in the unfinished thread before it clamps. A normal 118 degree D5 drill point (1.5 mm long) taken to that depth would break through the visible top. Likely fix: a shorter screw (M6 x 10 leaves about 3.9 mm of thread, ample by hand estimate for 4.3 kN) or a ground-down one, with a flat-bottomed hole. Then re-check the thread and screw."},
    {"severity": "follow_up", "text": "If B is picked, solve its ringing on B's own bar before the CAD is final. The 0.88 at the low rear edge comes from A's holeless one-piece mesh with only the post's density changed (ring.py, case B_mass), on one density. Neither the handoff nor the README says so in its text. The real bar has a D13 / D6.4 hole and a contact joint, and the handoff itself says about 2 % of frequency makes the A to B difference. Until then read B as about 0.97, like A, not as better."},
    {"severity": "info", "text": "The recorded fact 'low rear edge 0.88 with B' should be read with that approximation: B's mass on A's shape, one density. It does not change a pass or fail, as A reads 0.97 / 0.98 and today's bar 1.00 in the same runs."},
    {"severity": "info", "text": "B's hole edge rises from 279 to 365 MPa between meshes at one contact node, while the element average is 256 / 269 MPa and no volume is over 391 MPa. This is disclosed, and u 0.79 is the cautious reading."},
    {"severity": "info", "text": "A at the top of the cable band (5350 N) reads u 0.88 on one density: over the 0.85 target but under yield. The design case is 5050 N, and the handoff reports it."}
  ],
  "summary": "Checked the diff, model code, stored results, ringing, fatigue, take-up, mass figures and the picture against the acceptance lines; hand checks of load balance (5060 to 5170 N reacted for 5050 N), bar volume, fatigue scaling and B's mass agree; nothing was re-solved.\nA (u 0.84) and B (u 0.79) are each solved at 5050 N on two meshes, failing variants are shown as failing, no CAD or protected file changed: PASS with two follow-ups that apply only if B is chosen."
}
```
