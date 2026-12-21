# Audit notes in IDEAS.md: what is real and still open (notes_triage, 2026-12-21)

Source: `run2_state/IDEAS.md` (667 KB, read 12-21). Parser: `notes_triage/scripts/parse_notes.py` (writes `notes.jsonl`,
one record per note with task, timestamp, text, drop reason, and `read_0..5.txt`, the kept notes grouped by task).
Checked against `C:\PX2work\main` at 35c9c689 (read-only greps of tests, `run2/DESIGN_LOCK.md`, `run2/lock/`,
`docs/established/`, `docs/handoffs/`, `docs/margin_sweep/REPORT.md`, `docs/trigger_hw/bench_sheet.md`,
`run2/QUEUE.json`, `run2_state/state.json`). Nothing was run. No physics re-derived: every number below is the note's
or the cited file's.

Useful finding first: **MARGIN-SWEEP (12-20, `docs/margin_sweep/REPORT.md`) is already a roll-up of every check at
u >= 0.90 at today's design case** (190 gr, E37, EA 222.5 kN, knob at (b)). It closes or re-labels a large share of the
early margin notes (dry fire at EA 270/300, knob setting (c), 6061 plates, 154 gr rows). Whatever it lists as
"stale" or "owned by" another task is where the open items are.

## 1. Safety or margin points still open or unclear

**1.1 Trigger pull at the real string force is under the 15 N floor in the twin (open, unclear which model is right).**
- Notes: TWIN-SEAR-1219 12-20 [1336, 1361] "p2_sized peak pull 12.29 N under the 15 N floor; needs its own task";
  TOY-TRIG 12-17 [1238, 1242] 11.9 N; TWIN-REVIEW-FIX 12-14.
- Checked: `docs/handoffs/TWIN-SEAR-1219.md:40,144` (12.29 N, "TRIG-FIX geometry"); `TWIN-REVIEW-FIX.md:32,152`
  (twin holds the build's real 363 N string force, design rows use 517/600 N; "scaled linearly, TRIG-HW's lowest 15.58 N
  at 517 N would be about 10.9 N at" the real load). SEAR-CAD's own pull-floor rows are judged at **517 N mu 0.05**
  (`SEAR-CAD.md:1327,1486`: 15.81-18.50 N, pass). No queued or merged task brings the twin's latch spec onto SEAR-CAD's
  design or judges the floor at the real 363 N load; TRIG-INSERT's spec (running now) does not mention pull.
- Established: the 15 N floor is Gabriel's (lock 3, 12-03 / 12-14). The design passes it at 517 N. Only a note's claim
  (and a linear scaling in TWIN-REVIEW-FIX) says the built bow, at its real string force, pulls about 11-12.3 N.
- Why it matters: the floor exists so a light touch or a jar does not fire a cocked crossbow. If the floor is meant at
  the real string force, the as-designed trigger may not meet it. A question of which load the rule is judged at is
  Gabriel's (lock section 0: a limit); the computation to put in front of him is a 1 h task (pilot candidate C).

**1.2 Sear to MidPlateV2 walls 0.07 mm over the whole swing, against the 0.2 mm moving-part rule (unverified, open).**
- Note: SEAR-BACKER 12-20 [1357] "Sear to both MidPlateV2 walls is 0.07 mm over the whole swing (moving-part rule 0.2).
  This edit did not change it, but no handoff I read flags it." Also SEAR-EDGE 12-21 [1404]: S1 spring wire clears the
  +y lug-flank round by about 0.01 mm (hand section), "CAD-RESYNC-1220 should confirm".
- Checked: no later handoff (SEAR-EDGE, SLOT-TBONE, CAD-RESYNC-1220, SEAR-BACKER) reports or accepts the 0.07 mm wall
  clearance; lock 7 line 147 makes a one-off 0.175 mm acceptance for the S1 leg edge only, not the sear-to-wall gap.
  SEAR-EDGE reports 0 mm3 interference over the swing (interference, not clearance).
- Why it matters: a sear rubbing the plate walls adds friction to the release and creep path that every latch rule
  assumes frictionless at the side faces; 7075 on 7075 can gall. Small, but it is the release part. Pilot candidate A.

**1.3 Tensioner stress rows are stale against today's CAD (open).**
- Notes: BOW-CAD 12-15 [1051, 1060] CAD strip +326 mm3 over DRY-FIX's FE outline, "rests on a containment argument
  labelled assumed"; DRY-FIX 12-13 [914, 915] T6 not CAD-verified, fold capacity proven only for the old part.
- Checked: `docs/margin_sweep/REPORT.md` "Stale rows": FE rows solved on a 15 747 mm3 Tensioner, CAD today 19 773 mm3;
  at (b) u 0.79 / 0.78 on the old shape, "stale, not re-derived ... re-solving it is an FE task". No such task in
  `QUEUE.json` (titles read to TRIG-INSERT).
- Why it matters: the Tensioner carries the full cable load (Ts about 1349 N at the 190 gr shot, twin) and the dry fire.
  Added material usually lowers stress, but the peak can move; today no number is computed on the part he will cut.

**1.4 RearLimbHolder in a dry fire: thin and optimistic, but mostly superseded by the real string (unclear, low).**
- Notes: FE-RISER 12-09 [648, 653] past yield (~350 MPa > 276) at EA 600; [647, 654] E35 push used unscaled for E40,
  ~250-271 MPa; [650, 655] the M4 joint is modelled without slip although the handoff's own estimate says it slips.
- Checked: limb holders stay 6061-T6 (lock 2, "retainers, limb holders and RiserClamp stay 6061-T6"). FE-RISER table:
  237.5 / 239.5 MPa, margin 1.16 / 1.15, at dry fire EA 300. The build string is EA 222.5 kN, band 140-272
  (`run2_state/STRING_EA_2026-12-10.md`), so EA 600 is outside the real cord; MARGIN-SWEEP has today's dry fire at u 0.69
  on the cam and does not list the RearLimbHolder. The no-slip assumption and the dynamic (millisecond) stiffening of
  HMPE that STRING_EA mentions are not quantified anywhere.
- Why it matters: lock 2 asks for one dry fire with no yield. On the real cord this most likely holds; the remaining
  doubt is the load path (slip) and the E37 scaling, not the EA 600 point.

**1.5 Sear cocking balance 1.48 at the worst corner, target 1.5 (known to Gabriel, bench-gated; listed for completeness).**
- Notes: SEAR-CAD 12-19/20 [1289, 1308], HW-LIST5 [1316], SEAR-MARGIN [1344].
- Checked: SEAR-MARGIN handoff line 18: still 1.48 (1.63 nominal), "no change found inside the room". Bench sheet §5
  item 8 carries the gate (latch closing measured 40.5-43.1 N mm). Gabriel informed (lock 7 line 141).
- Why it matters: the failure mode is the sear not dropping in (no latch), which fails safe. Not a new task; the open
  part is only HW-LIST5 [1315]: item 8 does not say where to press and what kg reading passes (see 2.2).

Fixed or superseded among the safety-looking notes (so nobody re-raises them): TRIG-HW release impact on Ø2 pins
"would not survive" [181] -> TRIG-STOPS / STOPS-CAD soft stops, then SEAR-CAD's 98A block with bench gate §5 item 7;
SEAR-BUSH lock-pin wall 0.12 mm [1206] -> SEAR-CHK (fails R11, option A) and SEAR-CAD lock-pin hole u <= 0.21
(`SEAR-CAD.md:845`); SEAR-ASM backer 487-635 MPa vs 460 [1319] -> HSS flat, u 0.71 at 600 N, 0.738 at 408 N
(SEAR-MARGIN, HSS-FATIGUE established); FE-SEAR R0.25 steps [1386] -> SEAR-EDGE R0.75, max u 0.598; cam H1 boss u 1.12
[862] and post root yield at dry fire [111] -> FE-1212 / CAM-FLOOR / GAB-CAM-EDIT, dry fire at EA 222.5 u 0.69;
FE-MOVE3 u 1.007 [1002] and PlateSlider window 517 MPa [608] -> PLATE-FIX 7075, u 0.81-0.896; PLA LimbClampSpacer [397,
877, 1007] -> BOW-PAPER black POM at 1.0 N m; LimbClamp sharp blind bore [916] -> BOW-CAD R0.5; CableKnob M6 [968,
1009] -> BOW-PAPER torque band, K17 12.9 preferred on the shopping list; HK0608 static [1003, 1332] -> Koyo HK0608
(Gabriel 12-20), still 2.66 vs Schaeffler's 3x, decided; Tensioner at knob (c) fatigue FAILs [277, 913, 1202] -> (c)
is not the build setting (MARGIN-SWEEP); riser slot end [652] -> 7075 risers; carriage screw oiled [447, 743] -> lock 4;
test_fe_pick eased to >= 90 [1363] -> back to >= 91 (`tests/test_fe_pick.py:24`).

## 2. Other real points still open, ranked by value (each a proposed task)

1. **BENCH-SHEET-FIX (0.5 h).** `docs/trigger_hw/bench_sheet.md` §2 still tells Gabriel to ream **Ø2 H7** for the sear
   stop, nut stop and pins C and D (line 18) and lists "Pins C, D, sear stop and nut stop: Ø2" and PETG spacers
   6.05 / 1.15 mm (line 24); today pins C/D/nut stop are Ø3 (STOPS-CAD), the sear stop has no dowel, spacers are
   4.975 / 0.425 (lock 7 line 147). Note: HW-LIST5 12-20 [1317]. Also add the item 8 procedure (where to press, what kg
   passes) [1315]. Done: every pin size and spacer length on the sheet matches lock 7 and the shopping list; item 8 has a
   kg-at-radius pass value.
2. **TENSIONER-RESOLVE (1.5-2 h, Winder).** Re-solve the Tensioner on the current CAD STEP at (b), 190 gr shot and the
   EA 222.5 dry fire; register the field. Done: MARGIN-SWEEP's stale rows replaced by converged values on the 19 773 mm3
   part. (Section 1.3.)
3. **TOY-LATCH-ORTRUE (0.5 h).** `px2_twin/web/3d/test_toy_latch.py:60` and `:338` still end in `or True` (TOY-LATCH
   12-16/17 [1182, 1223, 1236], three audit rounds). Make both assertions real or delete them. Done: no `or True` in any
   test; the two checks fail when broken by a deliberate mutation.
4. **PLAY-CUSHIONS (1 h).** Play leaves the three cushion bodies at rest while the lever moves (TOY-ACC 12-20 [1373,
   1383], exception E5, up to 171 mm / 104 deg; `docs/handoffs/TOY-ACC.md:56,129`). Move them with the carriage as the
   timeline does and remove E5 from the exception table. Done: the agreement walk passes with E5 gone.
5. **TOY-ACC-PER-QUANTITY (0.5-1 h).** Exceptions match per unit, so E1's 21.5 N bound also covers
   `force.hand_on_lever` (actual 3.06 N); E9 covers Tp/Ts in the ring-down though only v_nock needed it [1371, 1380,
   1381]. Done: each exception names its quantities and segment; a hand-force regression of 5 N fails the walk.
6. **SHOT-REGISTRY-REAUDIT (1 h).** SHOT-REAUDIT 12-19 [1273]: `bolt` and `shot_dynamics` were already "changed" in the
   sim registry and "still need their own re-audit task to turn the chain green". Not traced to a later task. Done:
   both entries audited at the current commit, registry green.
7. **TWIN-PULL-REAL-LOAD (1 h, after TRIG-INSERT merges).** See 1.1 / pilot C. Done: pull at 363 N on SEAR-CAD's latch
   twin and on the twin build, side by side, with a card for Gabriel on which load the 15 N floor is judged at.
8. **STOW-RULE-TEST (0.5 h).** `px2_twin/twin/test_twin1b.py:97` asserts the stow_lever_floor status equals its own
   value comparison, so it guards nothing (TWIN-COCK 12-09 [668, 677]). Pin PASS (4.05 vs -2.4) or assert the margin
   sign. Done: the test fails if the lever floor goes negative.
9. **DMESH-LITE-PEAK (1 h).** FE-EXPORT 12-09 [682]: `tests/test_fe_dmesh.py:146-157` only checks the lite peak when it
   is on a corner node; the phone (lite) level shows MidPlateV2 at 102.3 of 115.26 MPa (-11 %), and MAINRED-1219 [1280]
   108.83 vs 135.78. Add the governing mid-side node to lite or mark lite as under-reading. Done: lite shows the
   governing peak within 0.1 %, or carries a click-marker saying it reads low.
10. **TOY-LOADS-MAX (0.5 h).** TOY-LOADS 12-18 [1250]: the trigger-still loads are called a "bound" but return-sense loads
    are up to 1.27x higher; "now" u can show 0.33 where 0.42 is possible. Use max(pull, return). Done: live loads equal
    the larger sense in every pack row.
11. **SAFETY-PROCESS small items (0.5 h, docs):** Play gauge labels 150 N as "limit" while the lock's hand limit is 120 N
    (TOY-LEVER [1170], not traced further); PlateSliderV3 r0.75 window-corner note "on no drawing yet" (PLATE-FIX [1138],
    MARGIN-SWEEP counts on r0.75: confirm it is in the CAD or on the drawing, fold into pilot A).

## 3. Counts

| | notes |
|---|---|
| bullet lines in IDEAS.md | 2896 (1481 builder ideas, not audit notes, out of scope) |
| audit notes parsed (`- \`ID\` audit note (ts): text`) | **1415**, 219 tasks, 12-02 to 12-21 |
| dropped by rule | **60**: 18 exact duplicates within a task, 38 wording/rounding-only, 4 process-only |
| read (all of them, grouped by task) | **1355** |
| flagged as engineering, numerical, safety or test-integrity | about 150 notes (estimate by one reader), collapsing to **about 45 distinct points**: later audit rounds repeat the same point 2-4 times ("carried from round 1") |
| of the 45 distinct points, traced | **fixed or superseded: 27** (listed at the end of section 1); **still open: 14** (section 1.1-1.4 and section 2 items 1-10); **known and bench-gated: 1** (1.5); **cannot tell: 3** (TRIG-22 150 N hand overshoot 516 MPa [21], CAD-GAB2C midarm 0.28 mm past the rear stop [443], SAFE-SOURCE OD 3.98 sleeve check [1012]: not traced to a current file in the time) |
| the other ~1200 read notes | accuracy or provenance of a stated number (largest share), display-only, test timing under load, process/backup hygiene, wording that the drop rule did not catch; no task proposed |

Limits: the class split is one reader's judgement over a fast read of 1355 notes, not a per-note tag file; a second
reader would move some points between "open" and "low". The regex drop rule is conservative (it drops only 4 %).

## 4. Pilot candidates (about 1 agent-hour each, independent, no decision from Gabriel)

- **A. SolidWorks read-only: sear clearances over the swing.** Read back from the current A. Slider the sear to both
  MidPlateV2 walls (note says 0.07 mm vs 0.2 rule), the S1 wire to the +y lug-flank round (note says ~0.01 mm), and the
  PlateSliderV3 window-corner radius (r0.75 counted on by PLATE-FIX/MARGIN-SWEEP), each over -50..+50 deg; report table
  plus one picture. Read only, closed unsaved. Wait until TRIG-INSERT has released SolidWorks.
- **B. Twin/UI: Play cushions follow the carriage (section 2 item 4).** Remove exception E5 from TOY-ACC's table; the
  agreement walk is the done-criterion. (Alternative of the same size: TOY-LATCH-ORTRUE, item 3.)
- **C. Numerical: trigger pull at the real string force (section 1.1 / item 7).** Run SEAR-CAD's latch twin and the
  twin build at 363 N, mu 0.05-0.30, report the peak pull against the 15 N floor and the cause of any difference; the
  result is a card, the rule question stays Gabriel's. Depends on TRIG-INSERT merging (it rebuilds the trigger outline).
  If that dependency is unwanted, swap in TENSIONER-RESOLVE scoped to the (b) shot case only.
