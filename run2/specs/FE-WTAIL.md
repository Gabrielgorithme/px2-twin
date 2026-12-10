# Spec for FE-WTAIL: use Winder's last hours (until 12-10 10:00)

Added 2026-12-10 07:50 by the coordinator. Winder is idle since 07:04 and lent until 10:00. At 10:00 solves switch to
this PC; a Winder solve still running at 10:20 is stopped. **Submit the riser solve first, at once.**

1. **RiserRight dry fire, its own solve.** This is the first Next step in `docs/handoffs/FE-RISER2.md`, key
   `b79bbefd629a3999`: 3 passes of about 265 s each.
   - Check `fe_cache/_winder_queue` has no `req_*` for that key.
   - Run `PX2_FE_TIMEOUT=10800 python -u docs/fe/riser/run_fe_riser.py --stage s3:right:dry_fire_EA300_E40` in the
     background, then `compare_right.py` and `register_fields.py`.
   - Quote RiserRight's dry-fire spots at Sy 503 beside RiserLeft's.
   - Drop the *approximate* tag on the right dry-fire field, or keep it with the mirror-difference numbers.
2. **FE-MOVE2's pending rows** (`docs/handoffs/FE-MOVE2.md`, Next steps):
   - Frame 83 (`dd773fbd7626445a`, solved 07:04) and the convergence pair (`f69554c6311862dc`, `be26a6588f043041`)
     are in the cache or finishing.
   - Use `move2.py finish <slot>` and `move2.py check` / `convf`, never re-queue a solved or started request.
   - Fill the frame-83 and convergence rows and update the FE-MOVE.json accuracy note. The label stays *approximate*
     (coordinator 04:05, option a); limits unchanged.
3. `python -m tools.fe export-all` twice (the second writes nothing), then the targeted tests.

Anything not solved by 09:45 is written as pending in the two handoffs; never leave a request queued for nobody.
Limits, checks and CAD are unchanged.

## Acceptance
- RiserRight's dry fire is solved, with its spots at Sy 503 and the mirror comparison by number, or reported pending.
- FE-MOVE2's frame-83 and convergence rows are filled, or reported pending.
- `tests/test_fe_riser.py` and `tests/test_fe_move.py` pass.
- `docs/handoffs/FE-WTAIL.md` with `## Decisions`.
