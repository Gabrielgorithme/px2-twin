# RUN-SMOOTH: the run's own known snags are fixed

## Why
Coordinator's list from 12-22/23: each cost minutes to an hour, or a stop by hand.

## Inputs to use, not re-derive
- `C:/PX2work/run2_state/PILOT_NOTES.md` (search the words below), `run2/run2.py`, `run2/coord/`, the selftest.

## Lock lines
`run2/coord/README.md` "Scheduling".

## Files
- Change: `run2/run2.py`, `run2/coord/*.py`, `tools/cad_rehearse.py`, `tools/fe/`, their tests and the README. Not `QUEUE.json`, not the lock.

## Steps
One commit each, with a selftest or test that failed before; a step that turns out large is left with a note.
1. SolidWorks answers just after the 240 s limit: try again before parking the task.
2. `pick_train`: a short wait to gather tasks that become ready within a couple of minutes, never when one is urgent.
3. After a failed merge test run, run the failed files again first, not the whole set.
4. After a crash and restart, old worker slots let go of their branches.
5. `tools/cad_rehearse.py`: rehearse on a local copy when `winder_away.json` exists.
6. A needs_sw change of a RUNNING task to "none" frees the SolidWorks lane at the next hot reload (12-23: CAM-FLOW kept it 20 minutes); `run2.py hold <ID>` for a task not yet in the queue is kept until it arrives instead of "Unknown task".
7. The Winder runner starts no test when its free memory is low; its "cannot check out" error is retried once with a clean copy.
8. The selftest leaves no process and no 22-byte zip in `OneDrive/PX2/_backups`.
9. `queue_lint.py`: duplicate keys, and a folder given where a test file is expected.
10. The FE stress-texture test without a browser, where the check is about data, not drawing.

## Done when
Each step is done with its test or named as left; the full selftest passes. The changes count from the run's next restart (say so in the handoff).

## Size and budget
- Size: 4 agent-hours. Test budget: 20 min. Memory class: light. needs_sw: none. Audit tier hint: full

## Out of scope; stop and park if
A change of who may edit his CAD, of a limit, or of what a merge must pass. Never restart or stop the live run.
