# REAR-HANDLE: three rear handle sketches (2026-12-13)

**In short, for Gabriel.**
- You were right. Today's rear grip (HandleSwivel between the lower cheeks of HandleLeft/HandleRight) is too short
  (98 mm), too fat (47 mm wide, 148–168 mm round against 100–125), too upright (10° against 15–20°), and the trigger
  is about 96 mm from the backstrap against roughly 72–80. With your web in the backstrap your finger tip barely
  reaches the trigger, so the hand slides down and the little finger falls off the bottom. The swivel also has no lock
  when you shoot.
- One thing decides every design: **the cocking arm swings right through the grip**. Its path covers all of the grip's
  side area in the middle 34 mm, so no fixed grip can sit there. The grip has to get out of the way for cocking.
- All three sketches use the same maple grip (18°, 115 mm clear, 32 × 42 mm oval, 76 mm reach, about 100 g) and only
  differ in how it gets out of the way: **A** folds back on a pin in a beavertail; **B** hooks on and comes off;
  **C** folds sideways and is then a side handle to hold the bow while you cock. Each one replaces 245 g of aluminium
  (swivel + lower cheeks) with about 120–150 g.
- Drawings: `docs/handles/rear_handle_concept_A.png`, `_B.png`, `_C.png`; numbers and pros/cons:
  `docs/handles/HANDLE_SKETCHES.md`. Nothing was changed in the CAD, the twin, a test or a limit.

| Concept | How it clears the arm | Clearance to the arm | Grip + hardware | Latch / pin load at 100 N | Main plus | Main minus |
|---|---|---|---|---|---|---|
| A rear fold | 130° back on a Ø6 pin at (x −332, z −34) | pivot 29.6 mm, folded 21.0 mm | 118 + 30 g | 85 N, wood margin 5.7 | one motion, nothing to lose | 54 mm beavertail; folded it sticks out 69 mm behind the bow |
| B hook-on | comes off: front ball-lock pin, rear hook pin at (−300, −30) | hook pin 3.6 mm | 103 + 20 g | 165 N, margin 11 | cheapest, lightest, the size is easy to try | off the bow at every cocking |
| C side fold | 90° to the right on a hinge along x (y −23, z −28) | knuckles 2.1 mm | 103 + 35 g | 155 N, margin 4.2 | when folded it is a handle for cocking; the hinge takes the main loads | asymmetric, tight 2.1 mm, sticks out 140 mm to the side |

Labels: geometry is CAD (export `2026-12-07_p2`, Load pose, frame B); hand data is sourced (ANSUR II 2012 male: hand
breadth 88 / 96 mm, length 193 / 210 mm at the 50th / 95th percentile); the arm sweep is simulated geometry (the arm's
CAD body turned about its pivot (−229.89, 6.0) from −7.0° to the −139.7° rear stop); the 100 N load, the 72–80 mm reach
target, the maple density and the section fill are assumed. Reproduce with
`C:/Users/gabri/.venvs/px2-twin/Scripts/python.exe docs/handles/rear_handle_sketches.py` (about 80 s); it writes the
three PNGs and `docs/handles/rear_handle_numbers.json`.

Cross-checks: the sweep puts today's swivel pivot bolt 5.4 mm from the arm, which matches TWIN-UI4-C's clash at
6.2 mm from the pivot. The swept front edge at z −30 is at x −291.0. A 3D vertex check of every other part against
the folded grip finds no hits for A or C.

## Decisions
- **What "rear handle" means: the whole pistol grip (HandleSwivel plus the lower cheeks of HandleLeft/Right below
  z −28).** The other candidates were HandleStock (hidden master body, not a part) and TopHandle (a rear cover and the
  swivel's stop; FE-HANDLE says no sim loads it). The hand holds the cheeks and the swivel together, so I measured
  and replaced them together. The upper cheeks (z > −28) stay as they are, which is HANDLES' wood study.
- **All three concepts get out of the arm's way instead of being fixed.** The alternative was a fixed grip behind the
  arm's rear-stop line, which would need a rake of 46° or more, or a grip more than 228 mm from the arm pivot (the bow
  about 100 mm longer). Neither is a pistol grip. Narrowing the arm would be a change outside this task.
- **One common grip body for all three**, so they can be combined or tried in stages (B first to try the size, then a
  hinge). The alternative was three different grip shapes, which would mix up the size question with the mechanism.
- **Sized for a 95th-percentile male hand (breadth 96 mm), with a 76 mm reach.** I don't have Gabriel's hand
  measurements. The 95th percentile leaves 16 mm spare on the 115 mm length, so a 50th-percentile hand fits too. The
  reach target (72–80) is assumed. If his reach is different, the backstrap moves by the difference in x. That does
  not change any concept, because the grip stays inside the arm's path either way (100 % of its area at x −290, 99.9 % at −294 and 100 % at −286).
- **A's pivot at (−332, −34), from a search over pivots.** Pivots closer to the backstrap (today's −304.7, −36.9, or
  −326, −30) either touch the arm or have no clear fold angle. (−332, −34) gives a 118–144° window, so a stop at 130°
  is forgiving.
- **The design load is 100 N at mid-grip (assumed)**, about 5 × the 19.9 N bow weight. It sets the pin sizes only, and
  every wood bearing margin is 4 or more against the HANDLES rule of 2 on the mean.
- **No card.** Choosing between A, B and C, or a mix, is Gabriel's call (the spec says so). If I had to pick, I would
  take C, because it gives a handle exactly when cocking needs one. I have not acted on that.
- **No "established" or "superseded" lines in the result block (rework 12-13).** This Tier 1 task has no audit, and
  when such lines are given the orchestrator writes `docs/established/REAR-HANDLE.md` with "audit round 0", which
  fails `tests/test_twin_ui.py::test_audits_parse_the_established_first_lines` at merge. The numbers stay in
  `docs/handles/HANDLE_SKETCHES.md` and `rear_handle_numbers.json`. The alternative was to edit the test or the
  orchestrator, but both are off limits.
