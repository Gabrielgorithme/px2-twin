# TENS-TOPO: the Tensioner shaped by Fusion, then made machinable, shown to Gabriel

## Why
Gabriel, 1 January 2027: "As an experiment : agents should to a topological optimization for the tensioner in Fusion, then adapt it into a version that's machinable, and show it to me".

## Inputs to use, not re-derive
- `docs/tens_topo/` from TENS-TOPO-SETUP: keep bodies, no-go bodies, loads, fixings, recipe, today's figures.
- Fusion on this PC through `mcp__fusion-bridge__*` (education licence). What works and what does not: the coordinator's notes below.
- His machine and cutters: `run2/lock/6_solidworks.md` (4 mm or smaller, no 6 mm tool, ball end mills, floor fillets without an upper limit, garage 3-axis). His edges: same file, lines of 12-28.

## Steps
1. **Optimise in Fusion** on the setup's bodies and loads, in a new document in his Fusion project `AGENT-PRACTICE`, never in another project or document of his. At least two outcomes: free shape, and 3-axis milling. Save the outcomes' files and their settings.
   Nothing that costs money or tokens, no purchase, trial, extension or terms to accept: if Fusion asks for one, stop and park with its exact words.
2. **The machinable version:** a clean solid redrawn after the optimised shape, not its raw mesh: 15 mm stock, his cutters, at most the two set-ups he has today, each pocket reachable, thinnest web 2 mm, no pocket that only saves grams and costs an hour.
   His look: soft chamfers and rounds on what one sees, in the proportions of his own parts. Knob seats and mount as today.
3. **Check it with our own solver** as the bar today was checked: dry fire, ringing, shot fatigue, two densities where u is 0.6 or more; room round it over the cycle. Lengthen a web where it misses 0.85 and solve again.
4. **Compare honestly:** mass, worst u, stiffness at the knob, milling time and set-ups, today / optimised / machinable. Say plainly if the gain is small or if today's bar is as good.
5. **One picture for him:** the three shapes side by side from the same two angles, in the bow's colours, with mass and worst "% of its limit" under each. No codes. And the machinable one in place on the bow.

## Gabriel's choice (1 January 2027, 10:04; it replaces the free hand of step 2)
He looked at Fusion's five shapes, the worker's first bar and today's bar in 3D. Kept: A (`outcome_01`) and B (`outcome_02`, 3-axis). Tossed: the other three, the worker's 65 g bar, today's.
- On A: "I like the thin bridge, helps the futuristic look and wouldn't be that hard to mill, also doesn't really require more stock material".
- On B: "Pretty good except the sharp recess at the arms root".

So the machinable version is `outcome_02` redrawn clean: slim curved arms, the thin bridge kept (2 mm at least each way; its strength, buckling and milling checked), and the recess where the arm's rear edge meets the mount block, near (-222, +-11), blended in one smooth curve, as large as the side handle's room allows.
**"Weight is not an issue, aesthetics are"** (Gabriel, 10:10): between shapes that hold, the better looking one wins; metal goes where it looks good, and nothing is cut just to save grams. Target u 0.85 as before; arms grow in height before width. Stiffness at the knob against today's bar in the same hold, with what it does to cable tension and draw. The 65 g bar stays as the fallback, one line.
The picture shows today / `outcome_02` / the machinable one.

## Gabriel on the two redrawn versions (1 January 2027, about 11:00; it replaces "two versions")
"Both tensioner option look pretty much the same to me, but I don't like the perfect roundness of the know attach point. Since the required strength isn't radially symmetrical have it done not round".
- **One base from now on: the fuller arms (`tie`),** the stronger of two that look alike to him (coordinator's choice). No more work on `open`.
- **The arm's end under each knob is no longer a round disc.** Read from the saved solves how the load really goes round the knob (the cables' pull directions over the cycle and in the dry fire, the seat's pressure, the screw's bore), then let the outline follow it: metal where the force runs into the arm and the thin bridge, drawn in on the idle side, arm and end one continuous line with no circle added at its tip. The knob itself, its seat height, bore and countersink stay; the knob's seat stays fully supported, or say what overhangs and what that costs (simulated).
- It must read as clearly not round from above and from below at a glance, also with the knob on. Same slick, continuous family as the thin bridge and the smooth arm root.
- **Two or three outlines that differ in character** (for example a drop drawn out along the pull, a faceted or swept end, an end that grows out of the bridge), as quick solids first: STEP to COORDINATOR with one picture from above and below, before long solves. They go on his 3D page. Then the one he picks is solved as in step 3, u 0.85 or less, two set-ups, 15 mm stock, cables and strings clear over the cycle.

## Gabriel's pick of the ends (1 January 2027, 11:28)
"B looks the least bad but there's still some work to do". B is **cut corners** (`Tensioner_facet.step`). So: that direction, not that drawing. Drop and swept are out.
What the coordinator sees still wrong on it (his eye decides in the end):
- The end reads as a six-sided nut set on a stick: it widens with a kink after the arm. The arm's two edges should run straight on into the end, no waist, so that arm and end are one blade that is cut off at an angle.
- Six sides of almost the same length. Fewer, with a clear long one and short ones, and each parallel to a line that is already there: the other arm edge, the bridge, the mount's side, the cable's pull.
- The metal around the knob has no even rim: the knob should sit in it with the same margin on the two long sides.
- The bevels are thin and the same everywhere. His own parts have broad bevels that run into each other and corners that taper (`run2/lock/6_solidworks.md`, 12-28); the end and the arm's ramp take one continuous bevel.
- The window behind the bridge is a blob with a tooth. A clean trapezoid, sides parallel to the arms and the bridge, with even corner rounds; if the bolt holder's screw needs the tooth, hide that in a straight edge.
- From the side: the step under the arm and the end's underside in one line, not two blocks.

**Next to the coordinator: two refined versions of it at most,** big enough to judge: one picture each from above, in the bow with knob and cable, and from a low side angle, next to today's. Look at the picture yourself first and redraw what looks clumsy. Strength as before, u 0.85 or less; weight is no issue, so add metal where a line needs it. Long solves only after his yes.

## A second optimisation, tips only (Gabriel, 1 January 2027, about 11:40; before refining the cut corners by hand)
"For the tensioner arm tips maybe do another topological optimization but only for the tips and not taking the front cylinder for granted but seeing what shape the material takes naturally at the front".
- One hand; the arm's stub is held, the rest of the bar is out. Fixed metal at the knob: a thin sleeve round the real, open hole and the screw's seat, nothing else. The first study kept a D22 disc with its hole filled, so a round end was given, not found.
- The pull presses on the front half of the hole's wall, with the tipping from the cable's height. Free space forward and outboard as far as real neighbours allow.
- Bodies and recipe: the worker, `docs/tens_topo/tip/`. Fusion: the coordinator. Free, 3-axis from above and below, and a stiffer one.
- He sees the natural shapes first (one picture, side by side), then the drawn end follows what he likes in them, with the look points above. The chosen end still passes our own solves, u 0.85 or less.

## Gabriel's pick of the tip (1 January 2027, 12:40; it replaces the cut corners above)
He chose **"B, cleaned up"**: Fusion's 3-axis shape (`docs/tens_topo/tip/fusion/tip_02_3axis_7075_it18.stl`, numbers in its README) from the picture on the whole bow (`docs/cards/TENS-TOPO_tips_on_bow.png`). What he was told: same flow into the arm, slim nose, smooth faces, a simpler underside. The plain kite sketch in that picture was not picked: it reads as a nut on the arm's end.
- Keep what makes it B: the arm narrows, swells once round the knob, widest 5 to 10 behind the axis, and runs out in a slim nose about 10 ahead; the top sweeps up into the arm in one curve behind the cable's room.
- Clean: a few large surfaces, each edge one even line. **No bumps (Gabriel, 12:45: "The curved surface look bumpy on this preview").** Draw real curves and lofts, never a copy of the mesh; check with curvature or reflection lines, and use fine triangles in the pictures so that they show the true surface.
- Underside: one plain face or one shallow hollow with a ball end mill's radius, whatever looks calmer and mills in the two set-ups of today. Weight is no issue: add metal where a line or the strength needs it.
- The rest of the bar follows: arm edges, bridge and window in the same language (the window's blob with the tooth is still to be cleaned), one continuous bevel.
- Order: quick solid, look at it on the bow yourself, redraw, then **one** version to the coordinator with pictures as in `tip/bow_picture.py` (on the bow, close, from below) beside B as it came. Long solves (u 0.85 or less, ringing included) only after his yes.

## Gabriel after comparing both tips in SolidWorks (1 January 2027, about 14:00; it replaces "B, cleaned up" and `swell`)
**"Keeping B Fusion but 1. Smoothen the sharp red bits 2. Blend it with the existing body : either blend it somehow or re do the study in Fusion for everything at once so it's already blended"**. His two marked pictures: `C:/PX2work/scratch/tip_marks/`.
- `1_top_ledge.png`: the sharp curved ledge behind the knob, where the top drops to the flat under the cable, over its whole length and out to both sides.
- `2_underside.png`: the sharp edges on the underside, all round the flat face with the screw seat and down both sides of the tongue that runs back to the arm.
- His other complaint is the seam: the tip sits on the old arm like a cap, with steps at the sides, top and underside.
**Two routes, both live.** The coordinator first chose the blend alone; Gabriel, minutes later: **"Yeah but it might be hard to blend don't write off re doing it"**.
- **Route 1, blend:** the steps below. At most about 1.5 agent-hours for the first honest attempt. Look at it yourself: if the join still reads as a cap on an arm, or needs patches, stop there and say so; no third repair.
- **Route 2, a new study of the whole bar at once:** get it ready first (about half an hour, before the blend), so that it can start the same day: bodies and loads of the first study (TENS-TOPO-SETUP, mount and side screws fixed) with the tip study's open sleeve, seat and real hole at both knobs instead of the round disc, real neighbours as no-go, both hands or one with a mirror plane, 3-axis from above and below, 4 mm cutter, ball radius where Fusion offers it, and a minimum thickness that his mill likes. Put it in `docs/tens_topo/whole/` with the exact settings. Fusion itself: the coordinator, who reads the cost line first.
- Start from the raw B as it is in his CAD (`docs/cad/TENS-TIP-CONFIG/fusion_full.step`, on main), not from `swell`: its outline, its sweep and its hollows underneath are what he keeps.
- One body from the tip to the mount: outline, top, sides and underside run on into the arm with no seam, step or change of bevel; reshape the arm towards the mount as far as that needs. The mount, holes, screw and knob seats and the neighbours' room stay. Window behind the bridge as in `swell` (plain, no tooth).
- The red edges become soft, broad transitions (a fillet that grows and fades, not a 0.5 mm break). At the ledge mind the cable's room and the knob's seat: round the upper edge, hollow the foot, nothing into the cable. Below: the flat round the screw seat flows into the hollows.
- No bumps and no dents left over from the mesh: few large surfaces, checked with reflection lines. His mill: 3-axis from above and below, hollows for his 3 mm ball (R1.5 or more, larger where there is room).
- Before he sees it: the quick checks on one density (plain pull, ringing, the cable's tipping) so that the shape shown can hold; weight is no issue, add metal where a line or the strength needs it. Gap to screw M3x8-1 and to the moving trigger parts over the cycle (the clean one came to 0.50 there, today 1.52).
- Then one picture to the coordinator: his own two views (close from above behind the knob, straight from below) and one on the bow, raw B beside the blended one. Full solves after his yes; the CAD configuration is a short task of its own.

## Gabriel to the picture of the blend (1 January, about 15:25; the newest)
**"I don't like the blending it takes away too much from the topological optimization, do a whole optimisation again".** (He wrote "New riser:" before it; the picture he answered was the arm tip's.) So route 2, the whole bar at once in Fusion; the blend is not chosen. What the optimiser finds is the look: its ribs, hollows and sweeps stay visible in the final part. Making it smooth means taking out facets and dents, not the shape. The ring round the knob's hole gets the wall it needs inside the study, so that nothing has to be fattened afterwards.

## Done when
The acceptance lines hold.

## Size and budget
- Size: 4 agent-hours. Test budget: 5 min. Memory class: heavy. needs_sw: none. Audit tier hint: full.

## Depends on
- TENS-TOPO-SETUP: the problem's bodies and loads.

## Out of scope; stop and park if
His SolidWorks CAD and the twin (he decides after the picture); a new mount; money, tokens or terms in Fusion.

## Coordinator's notes on Fusion (1 January)
- Version 2707.1.38. `adsk.sim` has `GenerativeStudy`, milling limits and load cases, but `Simulations.get(doc)` answered None, also in a saved document and with the Simulation workspace open. Let Fusion load fully before the first call (a workspace opened too early breaks the session).
- `generate()` sends the bodies to Autodesk's cloud; the document must be saved first.

## Newest, 1 January 2027, 19:04: the tip's look is given, Fusion's tip B
Gabriel, to the whole bar from our own optimiser (broad round arms): **"No it doesn't look like the previous tip I liked. What I'm looking for is the same look at the tip as the version that was ruined by blending"**. Earlier on the same tip: "Keeping B Fusion but 1. Smoothen the sharp red bits 2. Blend it with the existing body".

**What makes that tip** (top row of `docs/cards/TENS-TOPO_blend.png`, `docs/cards/TENS-TIP-CONFIG_three.png` right, his marks in `C:/PX2work/scratch/tip_marks/`). All of it has to be recognisable at a glance, beside the original, same camera:
- outline like a kite: narrow neck, straight flanks fanning out to the widest point just behind the knob's axis, then a slim nose that stays under the cable;
- on top the arc-shaped crest behind the knob and the saddle that sweeps from it into the arm;
- underneath the sculpted part: the raised land round the screw that runs back as one off-centre rib, with a hollow on each side. The blend filled these and lost the look.
What he wants different from Fusion's file: the sharp edges he marked red become soft rounds (the crest's ledge on top; the land's edge, rib and small facets underneath), and the join to the arm disappears.

**How**
1. Hold the tip: redraw it as clean surfaces close to the mesh (0.3 mm nearly everywhere outside the rounds he asked for; show the map). No averaging over hollows, rib or crest: a smoother that flattens them is the wrong tool there.
2. Let our optimiser shape only the arm and root behind it, with the tip's cells fixed, so that the metal runs on from the tip's own flanks, saddle and rib into the mount. Same room, loads and milling rule; the large round where the arm leaves the mount stays.
3. Strength: the plain wall beside the hole read 488 MPa at this tip's width (yield 460) and 367 at 1.4 mm wider each side (contact solve, one density). Find the metal where it isn't seen first: height, the land, the hollow's floor, the nose's depth. Widen only if nothing else works, as little as needed, keeping the outline's character, and say how much.
4. **Show before polishing.** First a picture of the redrawn tip on the whole bow beside Fusion's own tip, same cameras as `TENS-TOPO_blend.png` (behind the knob, from below, on the bow), plus the STEP in frame B for the 3D page; then needs_human. Root corner under 0.85 by the plain solve if it can be had in the same session; contact, ringing and shots after his yes.
Done for this step: he would say "that's the tip I liked", now without sharp edges and growing out of the arm.

## Newest, 1 January 2027, 20:09: almost, the thin bridge comes back
Gabriel turned `tipb` in 3D and answered **"Almost, I left comments in 3D"**. His one comment, on the spot x -203.7, y -9.5, z 22.8: **"There used to be a thin bridge here that looked cool"**. The rest of the shape he left uncommented: tip and arms stay as they are in `tipb`.
1. **Bring the thin bridge back:** the slim tie that linked the two arms in front of the mount's nose and left a window behind it, as on `tie` and `swell` (earlier sizes: about 3.0 to 3.2 wide, 4.5 to 4.95 tall, window 5.1 for the 4 mm cutter). It grows out of both arms in one line with their front edges and saddles, thin from above, no stub, no step. Look at how it read on those two pictures first and keep that character; free of trigger, sear, bolt holder and cable over the cycle.
2. **Clean the surfaces** on top and underneath: hollows, rib and crest stay, the lumps between them go. Stripes in place on the bow, each face and where the tip runs into the arm; he named no ripple because he was told it is not clean yet. Redo until an industrial designer would sign it. Small hollows under R1.5 opened for his 3 mm ball.
3. **Strength:** root corner to 0.85 or under, then the contact solve for the wall beside the hole (488 MPa at this width before), then ringing and shots, two densities where 0.6 or more. Metal first where it isn't seen (height, land, hollow floor, nose's depth); widen the tip last, as little as needed, and say how much. The bridge may help: say what it carries. Outer plates' gap to 0.3.
4. Then needs_human with the picture (Fusion's tip / new, same cameras, plus one from above that shows the bridge), the numbers, and `result/<name>_frame_B.step` for the 3D page.
The STEP's own volume reads 20 076 and 18 376 mm3 in OpenCASCADE for the same solid whose mesh holds 17 853: some faces are oddly parametrised. Fix that before SolidWorks sees it.
