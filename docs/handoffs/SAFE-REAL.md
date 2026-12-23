# SAFE-REAL: today the safety stops 1.54 deg before the release (nominal); one round pocket in TriggerLeft makes it 2.12

## Result (session 2, 2026-12-23: random builds redone after the audit)
Status: ready. No CAD edit, no simulator or limit changed.
- **Today's parts, bow's load (408 N, friction 0.05): nominal 1.54 deg, SAFE-NEW's own stack 0.68 (was 0.85).** Random builds: 1 in 19 000 under zero;
  with the safety's hole and pocket at +-0.1 mm, 1.3 %. **Everything at its worst at once: -0.90 deg.**
- **New: Safe can refuse to go in.** The pocket has 0.08 mm of room round the bolt: too narrow in 6.0 % of random builds, 1 in 17 (34 % at +-0.1). SAFE-NEW moved the
  errors along the arc only. It fails to the visible side.
- **CAD change, for a CAD task before the halves are cut:** in `SafetyKeyholeSketch` of TriggerLeft, replace the R2.08 pocket (two ends) by
  **one round Ø4.30 pocket**; slot 3.00 and R0.3 waist stay. Place in the table below.
- **After it:** nominal 2.12, SAFE-NEW's stack 1.26 (1.01 even at 600 N), no random build of 100 000 under zero (least 0.29); pocket too narrow in none (6.1 % at +-0.1),
  Safe refuses by angle in 0.24 %.
- **Not solved, by any position of the pocket:** everything at its worst at once stays under zero (-0.49 deg), and Safe refuses in the all-worst build at the other end.
  Bench test 7a measures both on the real parts before the bow is used.
- **Bench sheet corrected:** 14 changes, each with its source ("Bench sheet" below).

**Corrected this session:** the first version read the random builds off an interpolated table that dropped builds which do fit (16 / 46 %).
`free_many()` now solves each build; no single-case margin changed.

Auditor first: `safe_real.py` `free_many()` / `mc()`, that the trigger pivot's error enters break and stop once, test 9 and 11's wording.
Break angles simulated (2D), stop angles computed from CAD, tolerance bands assumed. Nothing measured.

## Numbers
Margin = release angle less Safe stop angle (deg). Limits: none in the ledger for this margin; 0.85 is CAD-SAFE's own, 0.64 TRIG-HW's.

| Case (hole and pocket +-0.05 mm unless said) | Old: SAFE-NEW / CAD-SAFE | Today, 408 N | Today, 517 N bench | New pocket, 408 N | New pocket, 517 N |
|---|---|---|---|---|---|
| Release, nominal, from the frame zero | 2.80 | 2.62 | 2.45 | 2.62 | 2.45 |
| Safe stop, nominal | 1.07 | 1.07 | 1.07 | 0.49 | 0.49 |
| **Margin, nominal** | 1.73 | **1.54** | 1.38 | **2.12** | 1.96 |
| SAFE-NEW's stack (hole + pocket late, nominal latch) | 0.85 | **0.68** | 0.51 | **1.26** | 1.09 |
| Safety's own errors all worst (+ sleeve 3.98, hole 4.012, cut 0.02 wide) | not run | 0.05 | -0.12 | 0.50 | 0.33 |
| Same, worst of the 28 latch draws | not run | -0.39 | -0.56 | 0.02 | -0.15 |
| **Everything worst, latch too** | not run | **-0.90** | -1.06 | **-0.49** | -0.64 |
| Random builds: median / 1 in 1000 / least of 100 000 | not run | 1.62 / 0.25 / -0.14 | 1.45 / 0.09 / -0.31 | 2.15 / 0.75 / 0.29 | 1.98 / 0.58 / 0.13 |
| Random builds under zero | not run | 0.005 % | 0.04 % | 0 | 0 |
| **Hole and pocket at +-0.1:** SAFE-NEW's stack | about 0 | -0.17 | -0.34 | 0.40 | 0.24 |
| same, everything worst | not run | -1.72 | -1.88 | -1.41 | -1.57 |
| same, random builds under zero | not run | 1.3 % | 2.5 % | 0.05 % | 0.18 % |
| Safe refuses, random, +-0.05 / +-0.1: pocket too narrow | not run | 6.0 / 34 % | same | 0 / 6.1 % | same |
| Safe refuses, random, +-0.05 / +-0.1: rest outside the pocket (share of those that fit) | not run | 0.09 / 6.2 % | same | 0.24 / 13 % | same |

- At 331 N everything is 0.19 deg better than at 408; at 600 N (strength case) 0.25 worse: today 0.43, new 1.01 on SAFE-NEW's stack. All in `docs/safe_new/safe_real.json`.
- The review's all-worst -0.3 is SAFE-NEW's stack plus the latch at its worst (mine: -0.24). The rest of -0.90 is the thin sleeve, the hole play and the cut width: the bolt
  meets the pocket's two waist corners, so 0.01 mm of radius counts 0.015 mm of travel.
- The review's 0.07 mm alone gives 2.15 / 1.29, but leaves the 6.0 / 34 % too narrow. Hence the wider pocket.
- Random builds are counted among those Safe goes into. `free_many()` against `free()` on 2400 sampled builds: same fit verdict on all, ends within 0.001 deg,
  except one tight build that fits at two separate angles: there the later stop is used (least margin).
- A 150 N pull adds about 0.2 deg of travel: bolt bending 0.04 (beam), corners bedding in 0.16 (hand: 222 N/mm on R0.3 at 1380 MPa). Assumed.
- Bench rest setting drops out: turning the bushes moves neither the release nor the Safe stop in the frame.
- Wall between the pocket and the front arm's edge: 1.69 -> 1.62 mm (guideline 1.5).

| The pocket in the CAD | Today | New |
|---|---|---|
| Radius | R2.08, two ends | **R2.15, one circle** |
| Centre(s) from the trigger pivot, part frame (x, y) | (6.298, 1.847) and (6.350, 1.659) | **(6.308, 1.814)** |
| Same as angle on r 6.564, frame B with the trigger at rest 0 | -14.81 and -13.11 deg | **-14.51 deg** |
| Check after the edit: Safe stop from the drawn pose | 1.87 deg | 1.29 deg |

Rules used (`run2/lock/0_rules_and_sources.md`): #2 "Pull cap 45 N | guideline"; #4 "Creep to break >= 1.5 deg (real limit)"; #33, 34 "garage work +-0.1 mm | real limit";
#5, 6, 10-12 "walls >= 1.5 / 2.0 mm | guidelines". No over-travel row bears on the safety. None is missed.
Geometry: `TriggerLeft.SLDPRT` in OneDrive read today, SHA-256 938ab52d, the file TRIG-STOP-TRIM saved and exported; the mesh set gives 1.83 for its 1.87 (coarser facets).
The latch model repeats TRIG-TOL-REAL's nominal breaks to 0.001 deg. The random builds add the latch errors linearly: checked on the 28 draws, off by 0.04 deg at most.

## Bench sheet
| Place | Change | Source |
|---|---|---|
| top note | halves not cut before the pocket is redrawn | this result |
| §2 steps 5, 7-9, 11 | grease on nose dowel and pivots before the first loaded test; "dry" is now "unbonded"; pin ends degreased before Loctite | lock 3, 12-18; review finding 4 (trigger pivot) |
| §2 step 2 | trigger spring is a needed part | review finding 4, its statics checked by hand |
| §4 list | tests 2, 6, 7b wait for both soft stops | the sheet's own reason for 2b |
| test 0 | sear swung with the trigger on its rear stop, no touch | TRIG-INSERT option (b); TRIG-TOL-REAL |
| tests 2, 2b | "stays put" is friction: grease first; "creeps on" still goes to §3 | review finding 4 |
| test 3 | marker on wiped faces, load let off, then greased for the release | lock 3, 12-18 |
| test 6 | also at 331 N, on the bench only | replaces test 9's knock at full draw |
| test 7 -> 7a, 7b | travel at least 0.3 mm under test 5's break, was "<= 0.5 mm" (a nominal build moves 1.05) | this result |
| test 9 | bolt on the string whenever the trigger is touched, no mallet at full draw | spec step 3 |
| test 10 | bow not cocked | spec step 3 |
| test 11 | slow release 10/10 greased, 10 dry for information, on the lever | lock 3, 12-18; SEAR-CAD Part D 6 |
| §6 | letting down, hung bow | SEAR-CAD Part D 7 |
| §7 | three-line latched card | NUT-CATCH-REAL; SAFE-NEW F8; line 3 hand reasoning |

## Decisions
- 2026-12-23 Decided: one round Ø4.30 pocket; alternatives: the review's 0.07 mm move only, R2.20 (less margin for no gain). Why, at the corrected share: the move alone
  leaves 1 build in 17 (1 in 3 at +-0.1) with a pocket the bolt doesn't enter, against none (1 in 16) with R2.15. Counting the angle too, Safe refuses in 6.3 / 42 % against 0.24 / 18 %.
  It costs 0.03 deg of margin (2.12 against 2.15; least random build 0.29 against 0.47), and it is one circle in the same sketch, no harder to mill.
- 2026-12-23 Decided: not parked on the all-worst build; why: no random build reaches it, SAFE-NEW's margin is restored on its own stack, and test 7a finds a bad build unloaded.
- 2026-12-23 Decided: friction 0.05 and the light springs, where the trigger breaks earliest; why: higher friction only adds margin.
- 2026-12-23 Decided: 0.3 mm in test 7a, the review said 0.4; why: 0.3 mm (0.59 deg) covers the 0.2 deg of a 150 N pull and 0.1 mm of reading, and about 1 good build in 1000 fails it.
- 2026-12-23 Decided: SEAR-CAD's slow release "at 517 N" is done at the bow's own draw; why: the bow latches at 331-408 N.
- 2026-12-23 Decided: the card checks the nut by easing the lever, not by pulling the trigger on Safe; why: that pull at full draw is a dry fire if Safe is short.

## Next steps
- Coordinator: a CAD task for the pocket (table above), before the trigger halves are cut; then the twin's resync.
- Reproduce: `python docs/safe_new/safe_real_break.py` (about 9 min, 4 workers), then `python docs/safe_new/safe_real.py` (15 min on a busy PC).
