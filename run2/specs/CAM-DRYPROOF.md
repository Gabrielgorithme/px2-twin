# CAM-DRYPROOF: what a cam that survives a dry fire without bending would cost in bolt energy

## Why
Gabriel 2026-12-23: "Wondering if it's possible to study cams that would survivre a dry fire, at the price of energy efficiency maybe due to added mass". The stronger cam (CAM-STRONGER-CAD) still reaches u 1.42 on yield at the real cord's dry fire: a small permanent mark, accepted 12-13. This is a study: his CAD, the 11 J floor and the accepted mark do not change; he picks from the result.
Second point, same message: his T-cutter's head is **6 mm**, shank 3 mm (his words). Every cam groove is 1.5 mm deep, so the shank has no room to the outer rim beside it (gap -0.01 to 0.00 mm over all free cutter positions, both sides; 0.19 with the 6.4 mm head DRY-LOADS assumed). Script: `C:/PX2work/run2_state/coord_watch/cam_cutter/depth6.py` (copy it into `docs/cam_dryproof/`).

## Inputs to use, not re-derive
- Shape today: the export of the saved cam (`docs/cad/CAM-STRONGER-CAD/`, `docs/handoffs/CAM-STRONGER-CAD.md`), its FE route `docs/cam_stronger/run_fe_bal.py` and copy-shape route `docs/cam_stronger/shapes.py`, energy route `docs/cam_stronger/energy.py`, clearances `clear.py`, `envelope.py`.
- Loads: `docs/handoffs/DRYFIRE-REJUDGE.md`, `docs/dryfire/ea_load/` (cable 3481 N at EA 313 kN; 3005 N at 222.5).
- What was tried: `docs/handoffs/DRY-FIX.md` (7075 shape levers on the 12-13 cam: best margin 0.76; Ti-6Al-4V same shape about 1.0; oval post not easy; steel core screen; no string or limb stoppers, his 12-13 answer), `docs/handoffs/DRY-LOADS.md` part B and `docs/dryfire/cutter_envelope.py` (cutter model), `docs/handoffs/CAM-H1-OVAL.md`.
- Bolt energy: 12.64 J upper, best estimate about 11.2 J before string stretch (`TWIN-HONEST`, `STRETCH-ON`); 0.7 % more cam inertia cost 0.01 J.

## Lock lines
Ledger #23, #24, #26, #28, #33, #33b; `run2/lock/2_build.md` "Dry fire" (12-12, 12-13, 12-22 lines); DESIGN_LOCK "Design target and limits" (> 11 J is a real limit, his).

## Files
- Read: above
- Change: `docs/cam_dryproof/`, `docs/cards/CAM-DRYPROOF.png`, `docs/handoffs/CAM-DRYPROOF.md`
- Must not change: his CAD, the twin, any limit or check

## Numeric rules
- Survives: no yield at 460 MPa (7075-T6; Ti and steel on their own sourced yield) at cable 3481 N, on two mesh densities. Report the 0.85 target beside it.
- Every face reachable with his tools: T-cutter head 6 mm, shank 3 mm, full-radius edge (3 mm thick is assumed, say so); corner-radius end mills r 0.2, 0.5, 0.75; ball end mills; 3-axis.
- 0.2 mm between moving outlines (guideline); string and cable tracks (shape and radius) unchanged.
- Room for the cable and string in a groove: state the rim depth left if a rim is trimmed.

## Steps
1. **The 6 mm cutter.** Two fixes on a copy: the shank-side rim 0.2 mm smaller (the outline of the outer flange only), or grooves 0.2 mm shallower with the track radius kept. For each: gap for the shank, cord support left (cord radii 1.34 served, 1.12 cable), effect on the look from outside, on stress at the grooves and posts. Pick one and write its edit steps for LeftCam and MirrorLeftCam. Output: one line and a table.
2. **Where the metal is short.** Every spot over u 0.8 at 3481 N on today's cam, and which kind of lever each follows (plate thickness, local pad, post foot, window size). Output: ranked table.
3. **7075 with more mass.** A family of about four shapes from light to heavy: thicker middle plate and pads, smaller or fewer windows, thicker outer faces, post foot up to what the cutter allows, metal taken back where stress is low. Room first: overall thickness against the limb clamps (0.4 mm today), strings, plates; name what else would have to move. Screen coarse, linear. Output: u, mass, inertia per shape.
4. **Other routes, one line to one screen each:** steel pin in the string post (his own 12-13 idea), Ti-6Al-4V with the new shape, 7075 cam with a steel insert at the worst spot. What it costs to make, whether his mill does it.
5. **The price.** For each candidate: bolt energy at 190 gr (upper value and best estimate), and the dry-fire cable peak solved again with its own mass and inertia (a heavier cam changes the load it must survive). Output: curve of dry-fire u against bolt energy, today's cam on it, the 11 J line drawn.
6. **Best one, checked.** The best candidate at two densities at its own dry-fire load, plus the 190 gr shot in fatigue. If none reaches u 1.00: elastic-plastic solve of today's cam and the best one, permanent strain and how far the track moves (mm), and whether a second dry fire adds to it.
7. One picture, quick style: energy kept against dry-fire survival, three choices at most in plain words (keep today's cam, middle, dry-fire proof).

## Done when
Gabriel can read what a dry-fire-proof cam costs in joules, grams and machining, or why none exists within his tools and the room; and the 6 mm cutter has a chosen fix with edit steps.

## Size and budget
- Size: 4 agent-hours.
- Test budget: 5 min.
- Memory class: heavy (Winder is off limits until Gabriel has looked at it: solve here behind `tools/fe/memgate.py`, peak under 3 GB, as CAM-STRONGER-CAD did)
- needs_sw: none
- Audit tier hint: full

## Depends on
- CAM-STRONGER-CAD: today's cam and the solve route that fits this PC.

## Out of scope; stop and park if
Editing his CAD. A candidate under 11 J is shown as such, never recommended silently: the floor is his.
