# REAR-HANDLE-3D: rear handle concepts as simple 3D visuals

Gabriel 12-13, after REAR-HANDLE's three 2D sketches (`docs/handles/HANDLE_SKETCHES.md`, `docs/handoffs/REAR-HANDLE.md`):
"I don't really understand all the rear handle sketches. I don't want it to hook on and off, and I not sure about it folding
sideways. I want some 3D visuals, still cheap but closer to a real concept"

So: concept B (hook-on) is out. Concept A (rear fold) is in. Concept C (side fold) is still possible, but he isn't sure.
Keep REAR-HANDLE's facts: the cocking arm sweeps through the grip zone, so the grip has to move out of the way; the common
grip body (maple, 18 deg, 115 mm clear, 32 x 42 mm oval, 76 mm reach); and the hand data.

A study: no CAD edit, nothing applied to the twin, a test or a limit, and never Gabriel's files. No SolidWorks needed.

## What to make
1. **Three concepts as simple 3D solids** (trimesh, CadQuery or similar; plain shapes, real dimensions):
   - A, the rear fold, made closer to a real part: pivot, latch, the beavertail ear and how it fixes to the cheeks;
   - C, the side fold, the same way;
   - one new concept of your own that needs neither hook-on nor a sideways fold. Look at what else gets the grip out of the
     arm's way, or lets the arm pass: for example the grip sliding down, a grip split so the arm passes between two halves,
     or a grip ahead of or behind the sweep with a different hand position. Check it against the arm sweep.
2. **Put them on the real bow**: the surrounding parts from the CAD export meshes (`data/cad_exports/2026-12-07_p2`,
   frame B), the cocking arm at full stroke, and a simple hand at scale (95th percentile male, ANSUR II).
3. **Renders Gabriel can understand at a glance**, for each concept: shooting position from a 3/4 view and from the side;
   the cocking position (grip moved, arm at its rear stop) from the same 3/4 view; and a close-up of the pivot and latch.
   Shaded, with readable colours (the grip in a wood colour, bow parts grey, the arm in another colour, the hand
   semi-transparent). One short animated GIF per concept: the grip moving out of the way and the arm sweeping through.
   About 1200 px wide and light enough for a phone.
4. **One sentence per concept** saying what you do with your hands to cock and to shoot, then the mass, the clearance to the
   arm, the latch and how it's made (which tool, from which side).

Put the renders, GIFs and `docs/handles/REAR_HANDLE_3D.md` in `docs/handles/3d/`. Hand in `docs/handoffs/REAR-HANDLE-3D.md`
with a plain summary first and `## Decisions`. No card: the pick is his.
