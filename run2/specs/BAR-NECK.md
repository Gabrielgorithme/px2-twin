# BAR-NECK: one clean shape where the cable bar's mount meets its arms

Gabriel, 2 January, on the lengthwise cut of the bar in his CAD: "Is the picture accurate to what's in cad for the cable bar? It looks chopped up exactly like I said not to". It is accurate. The optimised arms (`Skin_Arms`) were joined to the kept mount and the seam stayed: a ledge of about 0.25 mm right across the underside at x -222.6 (x 24.9 in the part's own frame), a hollow 0.27 mm deep just in front of it, and the same seam in the edge break at the sides and on top (cut 9.5 mm off the middle). The middle plates' new edge (PLATE-BAR-FIT) has a 0.56 mm gap only because of it.

His rules: visible shapes are designed, not patched (DESIGN_LOCK, rule 2): the few lines that make the shape first, then one clean surface, edges last. And this morning: "the original shape must be changed to fit nicely instead of just cutting a chunk out of the final product".

## Steps
1. Redraw the neck at the source (`docs/tens_topo/whole/`, the blend's functions and the join), not on the finished solid: along the bar the underside is mount flat, round, ramp, round, arm flat, all tangent, and flows into the arms' sweep to both sides. No hollow, no ledge. Outline and edge breaks run through the neck in one line, above and below. No extra body, no filler, no cut to hide a seam.
2. Kept as he approved them: mount, screw holes, cross screw, arm outline, tips, bridge, window, top face. Nothing else moves by more than 0.05 mm outside the neck; list what does.
3. Look for other seams of the same kind on the whole part (cuts every 1 to 2 mm lengthwise and across, jump in height and in angle between neighbouring faces) and treat them the same way.
   Keep that check as a small tool, `tools/seam_check.py <step>`: where a ledge (over 0.05 mm) or a kink sits that is no edge break, hole or named edge. Self-test: it finds today's ledge in `Tensioner_final.step` at x 24.9 and is quiet on the new one. About a minute per part.
4. Room: 0.3 mm even to the middle plates with their edge redrawn to the new ramp; give the lines and sizes for `Sketch13` of `SliderBody_MidPlateV2` (its construction lines are the bar's underside). Riser, cross screw and its tool stay clear. Machinable on his 3-axis mill as the rest: rounds a little over a stock cutter's.
5. Strength: corner at the mount with ringing (now 0.852 / 0.843; 0.87 or under), the 5050 N dry fire and the shots, two meshes where u is 0.6 or more. The plate's edge again with its new line (now 0.59).
6. The knob holes take the flare that KNOB-ON-FLARE names; if it is not done yet, keep them in the script as sizes, so that the last run only changes two numbers.
7. Output: STEP in his part's frame and in frame B, and how to build the neck in SolidWorks as his own sketch and features, so that it stays editable (arms may stay one body, the neck may not hide a seam in it).
8. Then stop as `needs_human` with one picture: close-up of the underside now against new, shaded, plus the same lengthwise cut with the plate. Gabriel sees it before anything goes into his CAD.

## Order
Draw first and look at it (steps 1 to 4), which needs little memory. Solves only through `python -m tools.fe.pyjob`, which waits for room: KNOB-ON-FLARE is solving at the same time.

## Don't
His CAD, `NutV2`, any limit. No new optimisation of the arms.
