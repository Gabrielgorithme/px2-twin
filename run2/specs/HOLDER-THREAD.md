# HOLDER-THREAD: does the riser's first thread at the rear limb holder survive a dry fire and 25 000 shots?

## Why
HOLDER-CAD's audit (12-26): at the rear M4 of the rear limb holder, the riser's first thread edge reads 484 MPa (u 1.05 on 460) in a dry fire and 444 MPa (u 0.97) in a normal shot, one density, threads bonded in the model. Three tasks left it unjudged as "an edge the model makes". The riser is the costly part and this spot is loaded at every shot. Also, neither the order list nor the part's note gives a tightening torque, while every result assumes 3500 N of preload per screw.

## Inputs to use, not re-derive
- `docs/handoffs/HOLDER-CAD.md`, `docs/dryfire/holder_cad/` (model, results on the saved shape), `docs/dryfire/holder_share/`, `docs/dryfire/holder/`

## Lock lines
Design target u 0.85, static and fatigue (25 000 cycles); "geometry first"; rule 28; Precision.

## Files
- New: `docs/dryfire/holder_thread/`, `docs/handoffs/HOLDER-THREAD.md`
- Edit: `docs/procurement/SHOPPING_LIST.md` and its CSV source (torque line of the holder's screws)
- Must not change: his CAD, the earlier tasks' folders

## Steps
1. By hand: preload plus the working load per screw, load share of the first engaged thread, pull and side load at the hole's mouth.
2. Replace the bonded edge by something real at that hole only: a countersink of about the thread's depth and a first thread that carries no side load. Solve the dry fire and the normal shot; two densities where u >= 0.6.
3. Judge static (460 MPa) and fatigue: mean from preload, amplitude from the shot, 25 000 cycles, with the lock's sourced 7075 values. Say how sure.
4. If u > 0.85: the smallest fix that is easy on his 3-axis mill (countersink, thread starting lower, longer screw if the riser has the depth), solved, with exact dimensions for a CAD follow-up. Do not edit the CAD.
5. Tightening torque for these M4 x 8 12.9 screws with threadlocker into 7075 for the assumed 3500 N: value, friction range, resulting preload range, and whether the holder and the thread still pass at both ends. Put the torque in the order list; propose the text for the part's `AssemblyNote`.

## Done when
A judged number for the first thread, static and fatigue, or a fix with its dimensions; one torque in the order list.

## Size and budget
- Size: 2 agent-hours. Test budget: 5 min. Memory class: light (solves on Winder). needs_sw: none. Audit tier hint: standard

## Out of scope; stop and park if
A limit or the riser's outside shape would have to change.
