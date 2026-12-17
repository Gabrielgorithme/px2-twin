# Audit TOY-LATCH #1 — PASS-WITH-NOTES
Run 2, 2026-12-17T14:40:17+01:00, branch `run2/TOY-LATCH`.

The latest changes are safe to merge: **PASS-WITH-NOTES**, with no blockers. They only change how the lever tables are built; every number in them is the same.

**What I checked (last four commits, since `e027ad8`)**
- **Nothing protected was touched.** No file under `run2/`, `ops/`, `CLAUDE.md`, `.gitattributes` or `docs/established/` changed on the branch. No test file or threshold changed: the perf limit of 1.15 and the 0.2 ms held-frame target are both untouched.
- **The table values are unchanged.**
  - `tables.js` `leverTables` now passes exactly the same arguments through `leverSet()` and `leverTable()` as the old object literals held.
  - `latch.js` `latchedLeverTables` builds the latched set from `{...P, th_catch: thTeeth}`. `P` has exactly the nine keys plus `t` that `leverSet` reads, so nothing is lost.
  - The two tables are built from the same arguments as before (`th0`, `n`, `hcell`, `I`, `Qc`, `Qf`, `U`; `S.x0`, `ns`, `Is`, zeros).
- **The two dropped fields were never used.** I searched all of `px2_twin/web/3d` for any read of `latched` or `r` and found none.
- **The agreement test still covers the result.** The latched set is still compared field by field against Python (`test_toy_latch.py:361-367`), and the orchestrator ran it green on HEAD.
- **The two copies of the constructors match.** `latch.js` repeats the two constructors from `tables.js` because the purity test lets `latch.js` import only `lever.js`. The copies are identical text and fill the two tables the same way (start null, assign both), so both sets get the same object shape. That keeps the purity test intact.

**Notes (none block)**
1. **The recorded fact overstates its evidence.** It says the second object shape "made" the held frame slower, but the handoff's own Decision 17 says the cause was never measured in isolation. The evidence is timings before and after the fix under different PC loads. One post-fix run still failed, at 0.223 ms. The fact also calls browser timings "simulated". It should say "inferred, not isolated" and "measured by test_play_lever". This changes nothing that gets built.
2. **Last round's two "or True" asserts are still there** (`test_toy_latch.py:60` and `:338`), so neither can ever fail.
3. **The perf check fails on other branches too.** `ratio_fe_on_vs_off_max` came in above 1.15 (1.16–1.19) in this session's own runs. The handoff points to TOY-PLAY-FIX and LIMB-PATH runs failing the same check without this branch's `workstation.js` change. Expect reruns at merge, and say in the merge note that Decision 14 touches `ws/workstation.js`.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "Recorded fact overstates: it says the second hidden class 'made' the held frame slower, but handoff Decision 17 says the cause was not measured in isolation (before/after under different loads; one post-fix run failed at 0.223 ms). It also calls browser timings 'simulated'. Reword to 'inferred, not isolated; measured by test_play_lever'.",
    "test_toy_latch.py:60 and :338 still end in 'or True' (carried from the previous round); remove the 'or True' or the asserts.",
    "test_perf ratio_fe_on_vs_off_max failed at 1.16-1.19 (>1.15) in the fourth-rework runs; the handoff cites the same gate failing on TOY-PLAY-FIX/LIMB-PATH without this branch's workstation.js change. Expect reruns at merge, and name the Decision 14 ws/workstation.js change in the merge note."
  ],
  "summary": "Read the delta since e027ad8 (tables.js/latch.js shape refactor, handoff Decision 17) and checked that every lever-table field gets the same values, that 'latched' and 'r' are never read, that the duplicated constructors match, that the latched set is still compared to Python, and that no test, threshold or protected path changed. A shape-only refactor with no numerical change: PASS-WITH-NOTES (recorded fact overstated and mislabelled, 'or True' asserts remain, perf ratio check failing on other branches too)."
}
```
