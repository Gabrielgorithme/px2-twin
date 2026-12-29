# CAM-FACTOR-TEST: the cam's fatigue test reads today's cam, and why it was red unseen

## Why
BOW-FIELDS's auditor (12-29): `px2_twin/twin/test_build.py::test_bolt190_cad_cam_fatigue_factor` is red on main since CAD-RESYNC-BOW. It ties the cam's fatigue check to the CAD by hash: the current LeftCam is `abcaf9cf` (with Gabriel's dot), the test expects `89c32f10` of the 12-24 snapshot and reads the cf1 solves. The file is on the slow list, so quick merge suites skip it. The cams are the part he can least redo.

## Inputs to use, not re-derive
- `docs/fe/bow_fields/fe.json`, `results.json`, `docs/handoffs/BOW-FIELDS.md`; the 12-29 export record; `docs/dryfire/swing/shot/load.json` (post at 940 N)

## Steps
1. The test wants the shot at two densities; only `dot_shot_mid` exists. Solve the second one on Winder with BOW-FIELDS's own set-up.
2. Point the test at `docs/fe/bow_fields/fe.json` and the 12-29 export record. The factor asked for stays 1.3, both densities still required.
3. Run the whole slow list once on today's main in parallel parts (idle PC, watch the memory); every red gets its cause and its fix, or its own line in the handoff.
4. A changed cam, or any part whose hash a slow test pins, must bring that test into the merge's affected tests. Smallest change that does it, with a self-test.

## Files
- the test, `docs/fe/bow_fields/`, the suite selection in `run2/`; handoff

## Done when
The cam's factor is read from solves of today's cam at two densities and is at least 1.3; the slow list is green or each red is named; step 4's self-test passes.

## Size and budget
- Size: 2 agent-hours. Test budget: 40 min. Memory class: medium. needs_sw: none. Audit tier hint: quick

## Out of scope; stop and park if
The factor comes out under 1.3: finish the number, don't touch the test's limit, park.
