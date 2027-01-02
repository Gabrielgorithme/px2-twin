# TENS-BAR-CAD: the new tensioner bar in his SolidWorks

## Why
Gabriel, 1 January 2027, 22:49, after turning `bridge` in 3D beside the tip he liked and today's bar, to "If last check passes, put it in your CAD?": **"Yes, last check, then my CAD"**.

## Gate, before anything is opened
Gabriel, 2 January 2027, 08:10, to "under the knob an accidental shot with no bolt uses 91 % of the metal's strength, up to 96 % at worst. We aim for 85 %. It doesn't bend ... Put it in your CAD?": **"Yes, keep this shape"**. So:
- The file is `docs/tens_topo/result/Tensioner_final.step` (holes flared under the knob), and it looks like `docs/cards/TENS-TOPO_bridge.png` and `TENS-TOPO_final.png`.
- TENS-TOPO's handoff shows for that file: the hole's upper edge at u 0.91 or under, settled on its meshes (Gabriel's yes, this spot only); the corner at the mount at 0.861 or under (two densities, about the target); every other row at 0.85 or under.
- Any row above that, or another look: stop, needs_human (coordinator). Do not redo his decision or the solves.

## Inputs to use, not re-derive
- Shape: `docs/tens_topo/result/Tensioner_final.step` (his part's frame) and `final_frame_B.step`; numbers and cameras in the handoff of TENS-TOPO.
- How a fixed sculpted body was held beside editable features: `docs/cad/HANDLE-SKIN-CAD/CHANGE_LOG.md`. The two trial tips: `docs/cad/TENS-TIP-CONFIG/CHANGE_LOG.md`.

## Steps
1. Backup by hash. Read `Tensioner.SLDPRT`: configurations, features, who references it, mates on it.
2. Rehearse on copies. His mount, screw holes, knob holes and seats, cone and window stay or become named sketches with his dimensions; the sculpted arms and tips are one fixed body joined to them, left and right from one body mirrored at his middle plane. FeatureWorks: answer No. State plainly what he can edit by a size and what he can't, and how the sculpted body is replaced.
3. In the same save the two trial configurations `Tip B clean` and `Tip B Fusion` and their features go out ("The 3 tensioner versions thing was temporary to see how it looked"); `Default` is the new bar. Today's bar stays in the backup and as `docs/cad/TENS-BAR-CAD/Tensioner_before.step`.
4. Against the target solid: 0.05 mm, volume within 0.1 %. Stripes in SolidWorks on arm, tip, hollows and bridge from his views.
5. In `A. Handles` and `PX2`, Load and Preload: mates hold, knobs, screws, bolt holder and cables where they were, 0 errors, 0 new warnings; clearances over the cycle as in the handoff; `NutV2` untouched. Save in one go, read back, nothing else changed.
6. Milling notes, cut list and shopping list: 14.99 tall leaves nothing to skim in 15 mm stock, so name the stock thickness that does (his yes before anything is bought); cutters, two set-ups, how it is held; the old bar's "ready to cut" line goes.
7. One picture from SolidWorks: before and after, on the bow and from below.

## Lock lines
`run2/lock/6_solidworks.md`; the log for the tensioner and the cable knobs, 2026-12-30 to 2027-01-01.

## Files
- Change: `Tensioner.SLDPRT` (and only the assemblies that must be saved for it, named), `docs/cad/TENS-BAR-CAD/`, the lists above, `docs/cards/`, handoff
- Must not change: any other CAD part, the twin

## Numeric rules
Design target 0.85, static and fatigue, simulated; at the edge of the knob holes 0.91 in a dry fire, accepted by Gabriel on 2 January 2027. u < 1 stays the fail line.

## Done when
The acceptance lines hold.

## Size and budget
- Size: 3 agent-hours. Test budget: 10 min. Memory class: light. needs_sw: edit. Audit tier hint: full.

## Depends on
- TENS-TOPO: the final shape and its strength
- CAD-RESYNC-REAR: it is reading the bow with today's bar

## Out of scope; stop and park if
The gate fails; SolidWorks can't hold the body cleanly; a look other than the one he approved. He uses this PC: if he is working in SolidWorks, wait.
