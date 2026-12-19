# CAD-RESYNC-AUTO: after a CAD edit merges, run2 queues a resync by itself; CUT-READY needs an empty stale list

Added 2026-12-18 by the coordinator. Fix (c) of the stale-geometry incident, size S, after CAD-STALE. Gabriel 12-18:
"Do what Fable said" on `docs/incident_stale_geom/REPORT.md` (section 4, layer c).

**Why.** Four CAD tasks in a row left the `cad_sync` accept and the refresh of derived files to "the next task"
(report section 2, rows 5-6). Handoff follow-ups are not queue tasks, so nobody ran them.

Tier 2. No SolidWorks: this task changes run2 and the queue, not the CAD.

## What to build
- When a task that writes Gabriel's CAD merges, run2 queues a short resync task by itself, named e.g.
  `CAD-RESYNC-<task id>`. "Writes the CAD": `needs_sw` and its merge carries a CAD change (CAD-STALE's pending list
  is not empty, or its handoff/record names saved CAD files). A needs_sw task that only read the CAD does not
  trigger one.
- The resync task: needs_sw, tier 2, deps on the merged task; scope = the parts that task touched. It runs the
  `cad_sync` export, lists accept commands for the coordinator (the reference stays a reviewer's file), re-extracts the
  derived files CAD-STALE's command lists as stale for those parts, re-runs the registry recipes they name, and ends with
  an empty stale list for those parts or a `needs_human` with what is left. Template in `run2/specs/CAD-RESYNC.md`
  (write it), the same template every time.
- The queue's rule is that agents do not add tasks: this is run2 itself adding one, from a fixed template, at merge.
  Write it to QUEUE.json with the same validation as a hot reload (`validate_queue`); never two resyncs for the same
  merged task; one line in run2's log.
- No dashboard change and no card: Gabriel wants only his own business on the dashboard. The coordinator sees the new
  task in the queue and the stale list from CAD-STALE's command.
- run2 changes take effect at the next run2 restart; do not stop or restart the running run2. Tests for the trigger
  (a CAD-writing merge queues one; a read-only needs_sw merge does not; no duplicate) in the run2 tests.

## CUT-READY
- CUT-READY already depends on CAD-STALE and CAD-RESYNC-AUTO (coordinator 12-18). Its acceptance has the line:
  CAD-STALE's stale list is empty, or each entry is explained. Check that CUT-READY's spec can run the command
  (path and `--json` output) and say so in the handoff.

## Rules
- Gabriel's CAD untouched; no guard threshold, tolerance or test changed; no test edited to pass.
- `docs/handoffs/CAD-RESYNC-AUTO.md` with a plain summary first and `## Decisions`.

## Coordinator note (12-19): no duplicate of an explicit resync
- Rule: before queuing `CAD-RESYNC-<task id>`, check QUEUE.json for an explicit resync task (id starting `CAD-RESYNC-`)
  that is not done and depends on the merged task, directly or through its deps. If one exists, queue nothing and log one
  line naming it. Today: SEAR-CAD and SEAR-ASM are covered by CAD-RESYNC-1219. Test it (an explicit resync present: no
  new task).
