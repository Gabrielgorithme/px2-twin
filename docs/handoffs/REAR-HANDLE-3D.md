# REAR-HANDLE-3D: the rear handle concepts in 3D (2026-12-13)

**In short, for Gabriel.**
- Three rear handles, each as simple 3D parts on the real bow, with the cocking arm and a big (95th %) right hand:
  **A** folds back on a pin, **C** folds to the right on a hinge, and a new one, **D**, splits down the middle: you pull
  the two wooden halves apart, the arm passes between them, and you squeeze them shut again. No hook-on anywhere.
- All three clear the arm by at least 2 mm in 3D (A's folded grip by 21.7 mm) and hit nothing on the bow along their
  motion. Masses A 153 g, C 137 g, D 186 g (simulated volumes, assumed densities), against 245 g for today's swivel and lower cheeks.
- For each: shooting 3/4 and side views, cocking 3/4, a pivot and latch close-up and a GIF, in `docs/handles/3d/`;
  one sentence per concept on how you use it, numbers and how it is made in `docs/handles/3d/REAR_HANDLE_3D.md`.
- Nothing was changed in the CAD, the twin, a test or a limit. The pick (or a mix) is yours.

## Decisions
- **The new concept is D, the split grip that slides open.** I looked at the spec's other ideas first, with the arm's
  real geometry: sliding the grip down its axis needs about 190 mm of travel to get out of the arm's 226 mm reach;
  sliding it back needs about 150 mm to get behind the arm's rear-stop line; a grip ahead of or behind the sweep puts
  the backstrap 125 mm from the trigger. A fixed grip with a slot for the arm (two fixed halves) would be 50 mm wide,
  as fat as today's. A thin fixed blade between the two arm plates (they are 9 mm apart) fails too: the 3x27 dowel
  that carries the midarm crosses that gap 86 mm from the arm pivot, right through the grip. Sliding halves keep the
  32 mm grip when shooting and only open to 70 mm for cocking, symmetric, with nothing folding or coming off.
- **D's pins sit in a fixed block behind the arm's path, and are 38 mm long in a 40 mm wide beavertail.** With 18.9 mm
  of travel, pins in a 32 mm wide ear would leave the block when open; 40 mm ears let 38 mm pins keep 7.1 mm in the
  block when open and end hidden in blind holes when closed (no pin sticks out). The alternative, pins fixed in the
  block, would stick out 17 mm on each side when closed.
- **D's block is kept 2 mm from the sweep 0.5° past the rear stop**, because it is the one part whose clearance moves
  with the arm's overtravel (2.5 mm at the stop, 1.1 mm at 1° past). The linkage caps the crank at 140°, 0.3° past.
- **The latch lugs of A and C hang outside the arm (inner face at y 18.9)**, and the plunger pulls out 11 mm so its tip
  clears the arm by 2.1 mm. REAR-HANDLE's sketch put the plunger in a "tab on HandleLeft" at (−262, −36), which is
  inside the arm's path unless it sits outboard like this.
- **C's hinge leaf sits over the knuckles (z −24.3…−20) and the grip's flange only inboard of the axis**: the first
  version had the moving flange swing up into the fixed leaf at the end of the fold.
- **Renders in headless Edge with the twin's three.js**, through the repo's browser plumbing (one browser at a time,
  closed in a `finally`). pyvista was installed (`python -m pip install pyvista imageio`) but its VTK DLLs are blocked
  by this PC's application control, so it is not used; it can be uninstalled.
- **The midarm is not drawn** when the arm moves (its pose depends on the carriage). It stays inside the arm plates'
  swept side area, so the clearance check covers it.
- **No established or superseded lines**: an unaudited Tier 1 task (see REAR-HANDLE's note); the numbers stay in
  `docs/handles/3d/rear_handle_3d_numbers.json`.
