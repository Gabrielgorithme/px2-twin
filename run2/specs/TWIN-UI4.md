# Spec for TWIN-UI4-A, -B, -C: variation A becomes the workstation, plus Gabriel's fixes and ideas

Added 2026-12-05 08:40 by the coordinator, from Gabriel's review. **Gabriel picked variation A ("one canvas", `px2_twin/web/3d/ws_v/a/`).** Three tasks run in parallel. Each owns the files listed below, so merges don't collide. Read `docs/handoffs/TWIN-UI3-A.md` first: its function map and design rules stay in force (13 px minimum, no neon or glow, quiet panels).

## Shared rules
- Keep every function (rule 8a). If something moves, say where it went.
- Same data and API. No change to sims or the server, except what a task lists below.
- Viewer self-tests and screenshots run from **PowerShell**, not Git Bash. Close every headless browser in a `finally` (`checks/browser_life.py`). No videos, and keep memory moderate (SolidWorks is running).
- Each task writes before/after screenshots in `docs/twin_ui/ui4_<a|b|c>/` and `docs/handoffs/TWIN-UI4-<A|B|C>.md` with `## Decisions`.
- **String drawing belongs to STR-SEAT,** which runs in parallel. Don't edit the string-drawing function.
- If you need to change a file another task owns, keep the change small and say so in the handoff.

## TWIN-UI4-A: A as the main page, and the section content
Owns: `ws/mech.js`, `ws/section.js`, `ws/sec2d.js`, `ws/panels.js`, `px2_twin/api/server.py` (the "/" redirect only) and its tests.
1. **Make A the workstation.** "/" opens `/web/3d/ws_v/a/index.html?build=p2_pick`. The old `ws.html` stays reachable at its own URL (don't delete it); the 2D panels stay at `/panels`. Update the tests that check "/".
2. **Trigger section:** show the actual iglidur part that pushes the nut closed (the trimmed bushing on the split closer rod, see CAD-GAB2's handoff, item 3), not only the closer rod.
3. **Cam view during the latch:** today it goes blank with "not simulated here: no cam pose at this sample" (`ws/mech.js`). The cams are held at full draw then, so show that pose, or the nearest simulated one, marked as held. Never leave the view blank inside the cycle.
4. **The cam view draws the real cam outline** from the build's cam geometry: the groove profile and the posts, not a symbol.
5. **The full 2D view from before** (the old "2D mode": cams and string seen from above), as a panel. It replaces the pins view. The pins view's numbers (pin loads) stay reachable: on the 2D view as labels, or behind a click. Say which.

## TWIN-UI4-B: the look
Owns: `ws_v/a/a.css`, the material and colour code in `viewer.js`, and the toggles in `ws_v/a/a.js`.
1. **Dark mode** as an option (a toggle, remembered in localStorage). Engineering-software look, no neon.
2. **Parts with no sim value** (today colourless or grey) take the effort scale's 0.0 colour (the purple), with a small cue that sets them apart from a real 0.0, such as a fine hatch, lower saturation or a thin outline. Pick one and say why. The legend explains it in one short line.
3. **Effort colours off** as an option, which switches to realistic materials for a good render:
   - **limbs black**;
   - the rest from the CAD materials in the export (`parts.json`; 6061-T6 and 7075-T6 aluminium, alloy steel fasteners and dowels, iglidur, black PLA LimbClampSpacer);
   - the strings in their real colour if the data has it, otherwise neutral.
   Use simple physically-based materials and lighting, nothing heavy for a phone.

## TWIN-UI4-C: motion in the main 3D view
Owns: the pose and animation code in `viewer.js` and `ws_v/a/a.js` (not the materials).
1. **The trigger moves in the main 3D view** through the cycle (Safe, Fire, release), like it does in the trigger section. Use the same sim channel so the two always agree.
2. **HandleSwivel swivels to make room for the arm** while cocking. Take its pivot (the M4x30 pivot bolt, about x −304.7, z −36.9; `px2_twin/core/targets.py` and `schema.py` mention it) and its travel from the CAD export and data.
   - If the sims don't model the swivel, drive it with a stated kinematic rule from the arm angle (clear the arm by a stated margin) and mark it as a display rule, not a sim.
   - If the CAD export shows the arm and the swivel colliding at some pose, report it with the pose, but don't edit CAD.
