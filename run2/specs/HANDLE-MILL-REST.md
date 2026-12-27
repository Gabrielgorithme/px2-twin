# HANDLE-MILL-REST: the handle's other parts with the fewest set-ups

## Why
Gabriel, 12-27: "Making those parts in a clever way that requires less setups will save me hours and hours in front of the machine later, so give it all the effort needed. I'm okay if it takes days", and before it: "just approach it from a machinist who only has a 3 axis. I'm okay with making challenging parts but not before trying to find clever shortcuts first. Not ready to compromise on the final product quality".
The key and the bow piece are HANDLE-EASY-MILL's, the two grip halves with their woods HANDLE-MILL-BONES'. Yours: the bow body's three parts (HandleLeft, HandleRight, HandleMiddle, riser threads on edge), the links, the thumb lever, the middle wood, the cheeks, the spacers.

## The goal, in his words (12-27, wins over anything below)
"What matters to me is very clever part that do their jobs excellently and are as easy to machine as they could be, even though the mechanism is intricate. They can still be challenging as long as it's justified. Thinking about milling will help design the parts, don't worry about nesting or stuff like that which doesn't affect design"
So the result is the **design of the part**: first does it do its job excellently (strength, stiffness, play, wear, feel, fit, look), then is it as easy to machine as it could be. Think through the milling only to find what the shape should be. For every feature: what job it does, could one feature do two jobs, could it go, and if it is hard to cut, why it is worth it (one line). Leave out what doesn't change the design: nesting, order of work, blanks' purchase, feeds, detailed hours. A rough count of set-ups, tilts and awkward cuts, old against new, is enough.

## Inputs to use, not re-derive
- `docs/handles/fold/grip_a/DESIGN.md` (parts 2, 3 and 5), its `fe.py`, `check.json`, `swing.py`; `docs/handoffs/HANDLE-GRIP.md`; `docs/fe/CYL_PLANE.md`
- `docs/cad/HANDLE-CAD-PARTS/`, `docs/cad/HANDLE-CAD-BODY/` (scripts and change logs: every size of the parts as drawn), their handoffs
- `docs/handles/fold/easy_mill/` (key and bow piece: method, `check.py` for faces a cutter can't see)

## Lock lines
`run2/lock/6_solidworks.md`: "His mill's facts", "Shapes for his mill", "Fewer set-ups"; how deep a cutter may go comes from MILL-REACH (`docs/handles/fold/mill/reach/`; read its branch `run2/MILL-REACH` while it isn't merged), never from a guess; internal corners R1.1 or more; "no custom steel parts"; u target 0.85; the look he chose (grip A with the wood on top, its outside shape and knurl).

## Files
- New: `docs/handles/fold/mill/rest/`, `docs/handoffs/HANDLE-MILL-REST.md`
- Must not change: the CAD, limits, checks; the bow body's seats against the riser and side plates

## Steps
1. Every feature: what it is for, which direction reaches it, cutter and reach. What really costs time: set-ups, turning over, clamping, volume removed, ball-mill surfacing, long thin cutters.
2. Look for the clever way before the plan: the blank's size and direction; several parts from one plate or as mirrored pairs in one clamping; everything that must be true to each other cut in one set-up; stock left as a frame or tabs and cut off last; one fixture plate reused by several parts, located on the parts' own pin and screw holes; a hidden shape changed so that a set-up, a tilt or a long cutter goes away; wood and metal finished together only where it is seen.
3. The operation plan, set-up by set-up, as in HANDLE-EASY-MILL step 5 (how held, zero, order, cutter and reach, what is true to what, risky moments, how he measures before unclamping). Check each set-up on the solid by computation: every face reached by its cutter, no holder or spindle in the part or the vice.
4. Old against new per part: set-ups, tilts, awkward cuts, and what got better in the job itself (strength, stiffness, play, fewer pieces). No detailed hours.
5. Shape changes the plan asks for: hidden ones freely; solve again where they touch a loaded spot (u 0.85, two densities from 0.6), fold and gaps again. Never worse in strength, play, fit or look. Give each change as a CAD dimension or a short sketch.
6. Which parts share a fixture or a stock thickness, in a line or two (no plate nesting, Gabriel 12-27).
7. One picture: each set-up as a small sketch, no codes.

## Done when
A plan per part, reachable by computation, the redesigned shapes, every changed feature with its reason.

## Swarm
Yes, until 1 January (`run2/lock/2_build.md`, "Swarm until 1 January 2027"). Good uses here: several agents each finding a different way to hold and cut the same part without seeing each other's; one who only attacks the plan as the machinist standing there; one who checks each set-up on the solid. You compare, check the numbers and decide. At most one heavy calculation on this PC at a time, the rest on Winder.

## Second pair of eyes
Gabriel, 12-27: "For every agent on the handle mechanism, have a Fable 5.2 agent check their work and suggest improvements if possible". Before you finish, start one subagent on model `fable` (Fable 5.2) with this spec, your result and your files, read only. It checks the work and suggests improvements. Take what is right, answer the rest in one line each under "## Fable review" in your handoff. You still check every number yourself. The coordinator also has one looking at the work in progress: answer its points there too.

## Size and budget
- Size: 4 agent-hours. Test budget: 10 min. Memory class: medium (solves on Winder). needs_sw: none. Audit tier hint: full

## Out of scope; stop and park if
The outside look he chose would have to change: describe it with one picture in the handoff, plan without it.

## Bench walk, 12-27 19:15 (`C:/PX2work/scratch/ahead/ASSEMBLY-WALK/AHEAD.md`, `pins_old_new.png`; check each yourself)
- **The long links have almost no stop on their pins:** about 0.15 of the 0.5 mm notch wall is left beside the dowel's chamfer. Pins 8 x 30 instead of 8 x 28 with the same notches give 0.42. Stock dowels with an M5 pulling thread, held by screws and no compound on B, so the handle can be opened; a second M3 where the hole is 7 mm deep or more.
- **Pin A** may go into two blind bores of the grip halves (the BONES tasks judge it): then the short link needs no screw there.
- **Pin A0's screw:** keep it shut in, tightened from behind through the bow piece's rear slot before that goes on; agree with HANDLE-EASY-MILL.
- One stated fold angle per set screw at which a 1.5 mm key gets in, checked on the solids (`keys.py` there shows how).
- Short link's flat fitted dry with the set screws tight. "Warm the link" goes out: walnut and epoxy are 15 mm away; press instead.
- Order riser, M6, cross M4, and how the bow piece's place is found again after taking it off (ledge, scribe line or one dowel).
- The lever gets a slot instead of the crank pin's bore; its button bottoms on the pivot's end.
- The cutter table for his own cutters: `C:/PX2work/scratch/ahead/MY-CUTTERS/AHEAD.md`.
