# CAD-RESYNC-LAST: the twin takes in the last strength edits (dry-fire gains, stronger cam)

## Why
DRYFIRE-GAINS and the stronger cam save his CAD after CAD-RESYNC-NEXT has run. The twin must show the parts he will cut. No export for machining (Gabriel 12-22).

## Inputs to use, not re-derive
- `run2/specs/CAD-RESYNC-NEXT.md` (steps, files, limits) and `docs/handoffs/CAD-RESYNC-NEXT.md` (what it did, its scripts).
- PULL-CHECK-ALIGN (audit, 12-22): `CAD_BENCH_REST_DEG = -0.80` in `px2_twin/sims/latch_contact/sim.py` is a fixed label. If the drawn trigger rest or the rest bush moved, set it from the CAD read-back (better: read it from the latch spec) and judge the pull minimum again at 331 N, mu 0.05, r 38 mm: about 0.3 N per 0.1 deg. PULL-CHECK-ALIGN is finished and audited but merges after this task (12-23): put the read-back rest angle in your handoff; its own rework sets it.
- TOY-SAFE (audit, 12-23): once SAFE-POCKET-CAD's R2.15 pocket is read in, check that Play's trigger pack reports `safety.available` true, shape 'pick' and stop 1.29 deg (Play draws the 12-22 pocket and stops at 1.87 deg until then). If the new mesh misses the 0.2 deg shape match, the switch refuses Safe instead of guessing: fix the pack, not the match limit.
- DRYFIRE-GAINS (12-23): eight parts and two assemblies (`A. Cam`, `MirrorA. Cam`); the axle to limb centre offset is now 7.86 mm (7.76 before) in the draw model (`TipGrip`, snapshot).

## Lock lines
`run2/lock/6_solidworks.md`; DESIGN_LOCK "CAD read-back first".

## Files
- Read: his CAD, read-only
- Change: as CAD-RESYNC-NEXT, for the parts saved since its read; `docs/cad/CAD-RESYNC-LAST/`, `docs/handoffs/CAD-RESYNC-LAST.md`
- Must not change: any CAD file; older mesh sets; `reference.json` accepts (write the commands, don't run them; the coordinator runs them after the audit and before the merge)

## Numeric rules
- Ledger #13, #19

## Steps
1. Read his CAD: what changed since CAD-RESYNC-NEXT's read. A change nobody listed is named first. Output: table.
2. Its step 2 for those parts: the twin's own STEP and meshes under a new id, in `data/` only. Nothing is written in `OneDrive\PX2\STEP`. Output: part, dates, volume against SolidWorks.
3. If the cam changed: re-derive what `cad_stale` lists behind it (cam outline, tracks, mass and inertia), bolt energy and string clearance old -> new. Energy stays over 11 J.

4. `px2_twin/twin/test_build.py::test_bolt190_cad_cam_fatigue_factor` temporarily accepts the twin's rows on the 12-20 cam beside the new one (`{before}`, CAM-STRONGER-CAD). Once the twin reads the new cam, remove `{before}` so the test accepts today's cam only. If DRYFIRE-GAINS rounded the groove's end corner, the new cam is that one, not 94c8d939.
5. Typed loads: SHOT-CORD's table of places that move to the new shot set (docs/handoffs/SHOT-CORD.md) misses two; do them too: `px2_twin/web/3d/test_twin_honest.py:152` (knob lip note "u 0.78" / "u 1.03" for 1376 / 3585 N) and `px2_twin/effort/test_effort.py:599` (design_case Ts_N scaled against 1415.7 N).

## Done when
`cad_stale` shows no live row behind the CAD except the reference row waiting on accepts.

## Size and budget
- Size: 1.5 agent-hours.
- Test budget: 30 min.
- Memory class: heavy
- needs_sw: read
- Audit tier hint: full

## Depends on
- DRYFIRE-GAINS, CAM-STRONGER and its CAD edit (the coordinator adds that task here).

## Out of scope; stop and park if
A changed computed value that is not explained by the edits.

## Added 12-23 16:55 (coordinator)
- AXLE-LENGTH-CAD: the cam axles are 26.1 mm (was 25), harder steel: shape and mass (+0.3 g) follow.
- CAM-DRYPROOF-CAD: both cams heavier by about 1.9 g: shape, mass, inertia and stress colours follow; bolt energy old against new (about -0.06 J), above 11 J.
- CUSHION-ONE-OP: the carriage cushions' flanges are longer; export their meshes and check that the cushions still follow their slots (CUSHIONS-BACK).

## Added 12-24 (coordinator, twin review finding 2)
- **The effort view's typed factors.** `px2_twin/effort/rows.json` holds stress factors typed by hand for the old cams, knob and limb clamps, and `test_effort.py` (about lines 595-601) pins 1.02 and 1.89, so nothing would warn. After the read-in, renew every row of a part that changed since its solve: cam window corners, and the older cam rows that take over when those change (`cam_post_root`, `cam_h1_boss_root` and others), knob lip, limb clamps (CLAMP-BORE gives 1.05 to 1.10 on the slot face, not 0.94: the unsafe side). Values come from the last solve of the saved shape, at the load DRYFIRE-SIGN gives. Print `effort_timeline.design_case()` beside the handoffs.
- Make it unable to go stale silently: each typed row names the part file and hash it was solved on, and `cad_stale` lists it when they differ. Add `px2_twin/effort/test_effort.py` to the tests you run.

## Added 12-24 (coordinator, CLOSER-CLEAR-CAD and TWIN-TRUTH-FIX)
- **The new closer bushing.** Take both bushing files into the latch export (`data/latch_export/`) and the mesh set, run `docs/latch_margin/study.py` again (expected: catches 0.45 mm before the stop, no pinch at nominal) and update the pinch expectation in `tests/test_latch_margin.py`, old against new. Until then the twin judges the old bushing (0.925 mm, 0.30 mm pinch).
- **End the one-time merge exception** in `docs/handoffs/TWIN-TRUTH-FIX.md` ("Merge exception"): answer the three open cad_sync refusals it lists (its notes say what was checked and what was not: the cams' four 3x10 dowels are still open). The coordinator accepts them before this task merges.
- 11 J at the bolt is a target since 12-24, not a limit: report old against new, no stop on it.

## Added 12-25 (coordinator): runs without the cable mount
- It no longer waits for DRYFIRE-PARTS-CAD: the mount (Tensioner, cable knob, knob screw) is being made slimmer and goes in his CAD after his yes. CAD-RESYNC-MOUNT reads those parts in. Leave them as they are in his CAD today; their typed effort rows (knob lip, Tensioner) stay on today's shape.
- Memory: it runs beside DRYFIRE-PARTS-SLIM, whose solves are on Winder. One twin build or one browser at a time here; anything over 3 GB goes through `tools.fe.pyjob`.
