# FE-CYL-PLANE: a wrong clamp in the FE tool made loud, and every study that could have it re-checked

## Why
HANDLE-GRIP's audit (12-27) found that `tools/fe/ccx.py` `write_inp`, when a `fix(..., cyl=...)` and a plain plane fix share nodes, silently applies the plane's direction in the cylindrical axes. The bore is then clamped against turning (3470 N mm in the handle's tongue case), which can hide load and make a part look better than it is. Studies of the sear, hook, cam and older handle options use the same pattern. Rule 1: scientifically honest.

## Inputs to use, not re-derive
- `docs/handoffs/HANDLE-GRIP.md` and its audit note; `tools/fe/ccx.py`, `case.py`, `twin.py`, `test_fe.py`
- Files with `cyl=`: docs/fe/cam/cam_loads.py, docs/fe/crosscheck/{fe_bow,limb_clamp}.py, docs/fe/sear_1219/latched.py, docs/fe/sear_stop/stop.py, docs/handles/fold/, docs/sear_7075c/cheek_fe.py, docs/sear_7075d/hook_fe.py, docs/sear_cad/{flatface_fe_s17,hook_fe,tooth3d_s10}.py, docs/sear_chk/tooth_fe.py, tools/fe/{cases,twin}.py; also any study that writes its own transform

## Files
- Change: `tools/fe/ccx.py`, `tools/fe/test_fe.py`; a study's own script and result files where a re-solve is needed
- New: `docs/fe/CYL_PLANE.md` (one table)
- Must not change: the cache key and result of any case whose fixes share no node; limits, checks, pins, the CAD

## Steps
1. Reproduce with a small case (a quarter ring on a pin with a symmetry plane) against a hand sum. Then either convert the direction correctly or raise a clear error; the test fails on the old code.
2. Triage without solving: for each study rebuild the case or its node sets and count shared nodes between a cyl fix and a plane fix. Where the plane's normal happens to be the same direction in both axes at those nodes (say which), the result stands. Table: study, shared nodes, affected yes/no, does a current part or margin rest on it (superseded studies: only marked).
3. For each affected case that a CURRENT part or margin rests on: re-solve on the fixed tool, old against new. Two densities where u is 0.6 or more. Batch the solves on Winder.
   Option 6's own `tongue_down` and `lock_folded` (docs/handles/fold/option6/fe.json, DESIGN.md) had wrong supports, as HANDLE-GRIP's handoff says: mark them not valid in option 6's files, no re-solve.
4. A margin that gets worse and passes 0.85 (cam 1.3): say it at the top of the handoff, and who has to act. Fix no part here.

## Done when
The tool can't do it silently any more, the table covers every file above, and every current margin is confirmed or corrected with its number.

## Size and budget
- Size: 2 agent-hours. Test budget: 15 min. Memory class: medium. needs_sw: none. Audit tier hint: full

## Out of scope; stop and park if
A current trigger or cam margin falls below its real limit (u 1, cam 1.0): stop and park with the numbers.
