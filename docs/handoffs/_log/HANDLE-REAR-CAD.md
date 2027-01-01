# HANDLE-REAR-CAD: session log

- Crash, 14:38, 1 January 2027: `IBody2.GetTessellation` on a copy. Use STEP and mesh outside SolidWorks.
- Session 2, replaced by session 3's result:

- **Hang:** 15:45, `ActivateDoc3` (giving the part its window) on a scratch copy of the saved `HandleBowPiece`, same bytes as his file (571469fa). Still inside that call after 13 min, one core busy, no dialog. Read from the call stack (measured).
- **Risk, seen once, cause not known:** his own file may hang the same way when he opens it. Since the 15:41 restart the part had only been opened without a window, and that worked each time.
- Session 1's "equation loop" may have been this hang too; not proven. That script's stack was not read.
- SolidWorks answers "responding", so the watchdog will not restart it. I did not start it and did not kill it. Winder is retired (`winder_away.json`).
- **Open: the bow piece is less editable than before this task**, wider than session 1 said: six sizes fail, not one (edit_test table). The shape itself is right at today's sizes.
- Fix written, **never run**: `docs/cad/HANDLE-REAR-CAD/bow_tie.py`, on a copy, without a window.
- Rest as session 1 left it: bow piece, both grip halves, both side woods, strip `HandleSeal`, `A. Handles`, `PX2` and one clamp's colour saved with 0 errors. His upper woods stay (redraw not accepted). Strip unproven: print and try one before drilling or cutting.
