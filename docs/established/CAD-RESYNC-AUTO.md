# CAD-RESYNC-AUTO: established (audit round 1 passed, 2026-12-19)

- A run2 needs_sw task's saved CAD files = .SLDPRT/.SLDASM whose CRC-32 differs between its pre-session backup zip and the next run2 backup (or the CAD folder); SEAR-CAD 9, SEAR-BUSH 10, STOPS-CAD 15, TRIG-STOCK 13, LIMB-PATH 22, CAD-STALE 0 files; measured 2026-12-19 from the zips; tools/cad_resync.py, docs/handoffs/CAD-RESYNC-AUTO.md
- The resync template is docs/cad/CAD-RESYNC.md; a resync ends on `python -m px2_twin.cad_stale --parts <parts> --json` showing "stale": [] (open refusals only with their accept commands for the coordinator) or needs_human; assumed (design); docs/cad/CAD-RESYNC.md
