# CAD-10 wip note (rework after audit CAD-10.2)
2026-12-01, MSI, written at the end of the third work session. Branch `task/CAD-10`.

## State
**The rework is finished and committed. It is not submitted for one reason: pytest has 1 failure that this lane may not fix.**

- Both findings of `ops/audits/CAD-10.2.md` are answered: see `ops/reports/CAD-10.md` (revision 3, complete), `docs/cad/anchor_envelope.md` (revision 3), `data/cad_snapshots/2026-12-01_anchor_envelope.json` (r3), `docs/cad/anchor_envelope_top.png`, tools in `data/cad_exports/tools/cad10/`.
- Correction to STR filed: STR-1796109602 (do not use B(−171.5, ±21.0); nearest clean pair B(−174.5, ±21.0); solve at B(−176.5, ±21.0)).
- Decision logged (CAD): post band starts at z 18.01.
- Reproduction done: `CAD.scratch/cad10_r9` and `cad10_r10` byte-identical (13 of 13 files); committed snapshot and figure are those of r9. Convergence run: `cad10_r9dz`.

## The blocker
- `python -m pytest -q`: 278 passed, 1 failed (`CAD.scratch/pytest_cad10_r3.txt`).
- Failing test: `tests/test_drift.py::test_cad02_snapshot_and_cad01_pack_are_classified_and_read`.
- Cause: `tools/drift.py` exits 3 because `data/cad_snapshots/2026-12-01_anchor_envelope.json` is not in `KNOWN_SNAPSHOTS` of `px2_twin/core/drift.py` (CORE's file; the gate arrived with CORE-09).
- Request **CORE-1796110814** asks CORE to add one entry classifying the file as "not a CAD reading". Blocker event recorded.
- Do not edit `drift.py` or the test from this lane, and do not move or rename the snapshot (other tasks cite its path).
- **Session 4 (08:41–10:20):** SUP answered at 08:57 (decisions/SUP.md, tick 08:57): new task **CORE-23** (priority 1) adds the entry; CAD-10 now depends on CORE-23 and resubmits after merging main, no content work. At 10:01 CORE-23 had not started (no state file) and the entry was not on origin/main (polled every 3 min, 08:42–10:01, log `CAD.scratch/poll_core23.txt`). origin/main merged into the branch at 10:02 (brought STR-06's change to `px2_twin/sims/draw_force/sim.py`); chain rerun in `CAD.scratch/cad10_r11` (11 min 41 s): all 12 json files byte-identical to `cad10_r9`, `snap.json` identical to the committed snapshot, figure identical to `docs/cad/anchor_envelope_top.png`. Nothing to recommit. pytest not rerun this session (the one failure cannot clear before CORE-23 merges).

## Next session
1. `git fetch origin && git merge origin/main`.
2. Check: `grep -n anchor_envelope px2_twin/core/drift.py` (and `ops/state/CORE-23.json` in the main clone). If the entry is there:
   - `python -m pytest -q` (one run, about 10–30 min on this PC). If green:
   - in `ops/reports/CAD-10.md`, section Acceptance, replace the "pytest green: FAIL" block with PASS and the new counts; say in one line that CORE-1796110814 was done;
   - move this note to `ops/reports/_archive/CAD-10.wip_2026-12-01.md` (do not delete);
   - commit and `<helper> submit CAD-10 --by CAD`.
3. If the entry is not there: check `ops/requests/` and `ops/requests/done/` for CORE-1796110814 and the decisions log for an answer from SUP. Nothing else in the task is open; do not redo the chain. If SUP says to submit with the failure stated, the report already states it.
4. If main changed `px2_twin/sims/draw_force` or `data/cad_exports/2026-11-30_v1` or `data/cad_snapshots/2026-12-01_asbuilt.json` in the meantime: rerun `bash data/cad_exports/tools/cad10/run_chain.sh <tools/cad10> <python>` in an empty folder and `cmp snap.json` with the committed snapshot. If identical, nothing to do.

## Numbers the next session may need
- Rear stop: rear pin x −183.5197, front pin −163.5197, crank 139.7°; full draw −180.7944 / −160.7944 / 133.6°.
- Nearest clean pair B(−174.5, ±21.0), 37.23 mm from B(−165, −15); pocket to x −177.5; suggested B(−176.5, ±21.0) (2.86 mm to the front-pin dowel at the rear stop, 1.96 mm to the nut-pivot screw head).
- Today's −Y M6 nut to the rear-pin dowel: 3.29 mm at full draw, 1.40 mm at the rear stop.
- A chain alone takes about 8–10 min; `fulldraw.py` is the slow step. Do not run three side by side on this PC (20 min each).

## Tried and dropped
- Asserting that the pair still fits 4 mm rearward of the search point: it does not (nut-pivot screw head, +Y). Now reported as a result (`full_draw.nearest_clean_pair_moved_rearward`).
- GNU `sed` with `\|` in the pattern on the doc: it is alternation and corrupted the file once (restored from git). Edit the doc with a python script or the editor.
