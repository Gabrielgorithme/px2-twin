# TWIN-CLEAN-UI: a cleaner twin interface

Gabriel 12-13, his words:
- "Also remove the "engineering" display mode from the twin, I never use it"
- "And orthographic views menu should be a little cube instead like in fusion. "Fade support interface I'm not sure I'm
  interested in that either, the interface should be clean. Same for the Model/mesh picking option I'm not sure if I need
  it since I don't even understand what strbal and pick mean"

His rule 2 is "looks like I want it to": these are his requests, so they apply by default. Nothing else in the look
changes. The realistic look, the FE colours and everything not named here stay identical: check with numbers (colours
read from the scene, the panel's values) before and after.

## 1. Remove the Engineering look
Remove the Engineering button (`index.html`), the `ENGINEERING` look (`looks.js`) and every engineering branch
(`animate.js`, `effort.js`, `fe_stress.js`, the check pages and probes). Realistic becomes the only look; the look toggle
goes.

## 2. A view cube instead of the orthographic view buttons
A small 3D cube in a corner of the 3D view, like Fusion's ViewCube:
- labelled faces (Front, Back, Top, Bottom, Left, Right, in the bow's own sense: front = the shooting direction);
- a click on a face gives that orthographic view, and a click on an edge or corner gives the view between;
- the cube turns with the camera, and there is a small home button for the default (hero) view;
- touch-friendly on the phone, light, and drawn in the same style as the rest of the interface.
It replaces the camera buttons. Keep exactly one other: **Trigger** (Gabriel 12-13: "Trigger close up button I really want
to keep, but that's the only one I use"). Hero, Side, Top, Cam and Fit sel. go; the cube's home button gives the hero view.

## 3. Remove "Fade support artefacts"
Remove the option from the interface. Its default today is off, so the picture doesn't change. Remove the code path if
nothing else uses it.

## 4. The model / build picker (p2_pick, p2_pick_strbal, p2_sized)
He doesn't know what they are. p2_sized is the current, sized design (the default); the others are earlier design
variants kept for comparison. Remove the picker from the interface and show p2_sized. Keep the other builds available
through the API (tests and studies use them). Write one plain line per build in the handoff, so he knows what they were.

## 5. Settings applied at startup
Gabriel 12-13: "at startup the settings aren't respected, like it starts in dark mode but the background is white, starts
with black mesh but it displays white, gets only updated when I click the option again".
Every saved or default setting (dark/light theme and background, mesh colour Off/Auto/Black/White, and every other
option the interface keeps) must be applied to the scene at load, not only when its control is clicked. Find why
(controls restored after the scene's first draw, a handler never run on load, a race with the GLB loading). Fix it once
for all settings: one apply-all on load that runs the same code as a click. Prove it with numbers for each setting: set
it, reload, read the background colour and the mesh line colour from the scene, and check they match the control,
including on a slow load and on the phone size.

## Rules
- Tests that check removed controls change with his request: drop or adapt only those parts, quote his words in the
  commit, and list each test change in the handoff. No limit changes.
- Keep within test_perf's limits; the interface must stay fast on the phone.
- Prove each item with numbers or the page text (controls present or absent, the camera's direction after a cube click).
  At most one screenshot, of the cube, for yourself.

Hand in `docs/handoffs/TWIN-CLEAN-UI.md`: a plain summary first, then `## Decisions`.
