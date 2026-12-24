# Audit HANDLE-ERGO #1 — PASS-WITH-NOTES
Run 2, 2026-12-24T04:19:45+01:00, branch `run2/HANDLE-ERGO`.

The branch meets its acceptance line, and I found no blocker. I made one text-only commit, `0756e6f1`, on `ERGO.md`: it now says what the lock torque leaves out.

- **Arm model:** I read the sign conventions and torque balance in `arms.py` and they hold.
- **Lock torque:** my own calculation gives 15.8 N·m pulled square and 21.5 N·m for the stroke scaled to 120 N. The wrist torque pulled square is 19.1 N·m, matching the concept.
- **150° fold, new search seeds:** worst shares are 0.97 level, 0.97 nose down, 1.07 nose up and 0.90 on its side. The builder has 0.95, 0.94, 1.08 and 0.89.
- **Today's loop, new seeds:** 1.28 level and 1.36 nose down, against the builder's 1.32 and 1.39. My run hit its time limit before the loop's other two postures and the plain bar, so I did not re-solve those.
- **Clearances:** the 150° row equals the concept's `interface.json`.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "Fold lock load in HANDLE-DESIGN-1 to -4: the 15.8 and 21.5 N·m cocking torques (HANDLE-CONCEPT interface.py loads() and this task) leave out the bow's own weight. Hand check with the bow level: 1.99 kg x 106 mm from pin to balance point adds about 2.1 N·m in the same unfolding direction, so about 17.9 pulled square and 23.6 at 120 N. A jammed lever at 120 N gives 33.1 N·m (interface.json), so 21.5 is not the worst case at 120 N. Nothing fails today: the assumed 55.4 N·m knock governs most parts and the concept's fatigue case uses 21.5. Add the weight to the cocking case when the chosen design is sized, above all for any part where cocking fatigue governs."},
    {"severity": "info", "text": "The 'yes if' on comfort (0.95 level, 0.94 nose down) uses an assumed 60 deg forearm-turn limit. With the DGUV 40/55 deg limits it cites, 150 deg gives 1.08 level, 1.06 nose down and 1.28 nose up, so slightly over the limit. ERGO.md and the handoff both say so. Later tasks should quote it as 'at the edge of the limits', not 'comfortable'."},
    {"severity": "info", "text": "'From 170 deg the lever hand needs his full 120 N' is true level and nose up. The best poses at 170 deg nose down and on its side use 109 N, and nose up already reaches 120 N at 150 deg. The band's upper edge is still reasonable: hand-to-bow room falls to 12 mm at 170 deg and the level share rises to 0.99."},
    {"severity": "info", "text": "Fresh-seed check: 150 deg was re-solved in four postures and today's loop in level and nose down only. The run timed out before the loop's nose up and on-its-side cases and before the plain bar, so those rows rest on the builder's solves. The nose up gap (1.08 against 1.17) is close to the stated search noise of 0.05."},
    {"severity": "info", "text": "Audit fix commit 0756e6f1 changes one line of ERGO.md: it removes 'the bow is in balance' as the reason and states that the bow's weight and a jammed lever are not in the lock torque. The same old wording remains in the lock 'why' text of result.json and ergo.py."}
  ],
  "summary": "Checked the arm model's signs and torque balance, recomputed lock torque (15.8 / 21.5 N·m) and wrist torque (19.1 N·m), re-solved 150 deg in four postures and today's loop in two with new seeds (within 0.04 of the builder), and compared the clearances with HANDLE-CONCEPT.\nThe 150 deg angle, 130 to 165 deg band and 'yes if' answer hold as simulated on assumed postures; one text-only audit fix committed (ERGO.md, what the lock torque leaves out). Verdict: pass with notes."
}
```
