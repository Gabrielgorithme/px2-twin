# Rear handle: today's grip and three sketches (REAR-HANDLE, 2026-12-13)

This is a study only: nothing here is applied to the CAD, the twin, a test or a limit. Geometry was measured on the CAD
export `data/cad_exports/2026-12-07_p2` (frame B, mm). All the numbers are in `rear_handle_numbers.json` and come from
`rear_handle_sketches.py`, which also draws the PNGs. Labels: geometry is **CAD**, hand data is **sourced**, and loads,
densities and the trigger-reach target are **assumed**.

## What the rear handle is, and the one rule it has to obey
The rear handle is the pistol grip under the body. It is **HandleSwivel** (30 mm wide, 6061, never made) hinged on the
M4x30-6 bolt at (x −304.7, z −36.9), between the lower cheeks of **HandleLeft/HandleRight** (8.3 mm each). The grip
your hand holds is all three together. HandleStock is only the hidden master body.

**The cocking arm has to pass through the grip.** Going from −7° to its −139.7° rear stop around (x −229.9, z 6.0),
the arm (PlateArm pair, |y| ≤ 16.9 mm) sweeps **100 % of the grip's side area** in that band. Its rear-stop line runs
diagonally from the top front of the grip to the lower back. So no fixed grip about 30–40 mm thick can sit under the body
at a pistol angle (CAD + sweep). The grip has to get out of the way for cocking: today it folds. All three sketches keep
that idea and do it more simply. Behind the sweep only a rake of 46° or more would clear, and that is no pistol grip.

## Today's rear handle against hand data

| Item | Today (CAD) | Target | Source of the target | Verdict |
|---|---|---|---|---|
| Clear grip length (web z −30 to bottom z −126.1, along the axis) | 97.7 mm | ≥ 100, 110–120 better | spec; ≥ hand breadth 96 mm (ANSUR II 95th % male) plus margin | short by 2–22 mm |
| Length under the trigger finger (z −43 to −120) | 77 mm | 3 fingers: 72 (95th %), 66 (50th %) | ANSUR II breadth × ¾ | just enough, no spare room, no pommel |
| Side-to-side width | 47.1 mm | 30–40 | NIOSH: 32–51 mm power grip, optima mostly 25–40 | 7–17 mm too wide |
| Fore-aft depth (normal to the axis, z −80) | 36.3 mm | about 40 | – | fine, but the oval runs the wrong way (wider than deep) |
| Girth (convex hull, z −70 / −80 / −100) | 148 / 151 / 168 mm | 100–125 | spec (= Ø 32–40) | 20–35 % too thick |
| Pistol angle (grip axis / rear edge) | 10.3° / 9.6° | 15–20° | spec; assumed common pistols (≈ 18°) | 5–10° too upright |
| Reach (backstrap at trigger height z −35 to trigger face) | 95.9 mm | 72–80 (assumed) | assumed typical pistol reach | about 20 mm too long: with the web in the backstrap the finger tip barely reaches the trigger, so the hand slides down and forward |
| Room for the trigger finger (grip front to trigger back, z −35) | 37.7 mm | ≥ 20 | – | fine |
| Lock when shooting | none: a free hinge from +44.5° to −86° | positive lock | TWIN-UI4-C | grip flops in the hand |
| Clearance to the arm when folded | the arm cuts the boss for the last 1.1° (58 mm³); bolt axis 5.4 mm from the sweep | ≥ 2 mm | TWIN-UI4-C, this sweep | clash |
| Mass (6061) | swivel 95.7 g + lower cheeks below z −28: 75.2 + 74.5 g = **245 g** | – | CAD × density | – |

Hand data (sourced): ANSUR II 2012 male, hand length 193 mm (50th %) / 210 (95th %) and breadth across the knuckles
88 / 96 (Gordon et al. 2014, NATICK/TR-15/007, read through a table built from the public working database). Handle
diameter: power-grip optima found in the studies fall mostly within 25–40 mm (CDC/NIOSH stacks review 204116), and NIOSH
gives 1¼–2 in for power tools (DHHS-NIOSH 2004-164). I did not find a source for the trigger reach (72–80 mm) or the
100–120 mm length: the length comes from the spec and matches the hand breadth plus a margin, and the reach is marked
assumed.

In short, today's grip is **too short, too fat (47 mm wide), too upright, too long a reach to the trigger, it has no
lock, and the folded swivel still touches the arm.** "Too small to fit my hand in" is mostly the short length and the
long reach: the hand has to sit low and forward to reach the trigger, and then the little finger falls off the bottom.

## The common grip body (the same block in all three concepts, so they can be combined)
Maple (or walnut), grain along the axis. **Rake 18°, clear length 115 mm, oval 32 wide × 42 deep (girth 117 mm),
reach 76 mm to the trigger face.** The backstrap is at x −290 at the trigger height, 20 mm forward of today's. The top is
flat at z −28, where the HandleLeft/Right cheeks are cut back. The bottom is at z −145 with a 6 mm pommel flare, 19 mm
lower than today. A 95th % hand (4 × 24 mm fingers) leaves 16 mm spare. Body **99 g in hard maple** (0.706 g/cm³,
Wood Handbook; section fill 0.82 assumed), or 379 g if it were solid 6061. All three concepts take away the swivel and
the cheeks below z −28 (245 g of 6061).

## The three concepts
Design load: 100 N at mid-grip in any direction (about 5 × the 19.9 N bow weight, assumed). Wood bearing is compared
with maple across the grain, 10.1 MPa (Wood Handbook Table 5-3a). Fit steel bushes in the pin holes so they last.

| | A. Rear-folding grip (`rear_handle_concept_A.png`) | B. Hook-on removable grip (`_B.png`) | C. Side-folding grip (`_C.png`) |
|---|---|---|---|
| How it clears the arm | swings 130° rearward on a Ø6 pin at (−332, −34), in a beavertail ear | comes off: unhook from a fixed rear pin | swings 90° sideways to the right on a hinge along x (y −23, z −28) |
| Mounting points | new ears on HandleLeft/Right rear-bottom (pivot); one front tab with a twist-lock index plunger Ø6 at (−262, −36) | fixed Ø6 hook pin at (−300, −30) through two small tabs left on the cheeks (the grip hangs on it by an upward-open notch); Ø5 tethered ball-lock pin through two front tabs at (−262, −36) | 2 hinge knuckles on HandleRight (Ø8, Ø5 steel pin, x −300…−255); twist-lock plunger Ø8 in a HandleLeft tab at (−262, −36) |
| Clearance to the arm (CAD + sweep) | pivot 29.6 mm; folded 21.0 mm; fold window 118–144°, a stop at 130° | hook pin 3.6 mm (nothing else stays) | knuckles 2.1 mm from the arm band; folded grip at y −23…−140, z −35…−67 |
| Clear of the other parts when folded (3D vertex check) | yes, 9.2 mm to fixed parts, fold path clear | – | yes |
| Pin / latch load at 100 N | latch 85 N; bearing 1.8 MPa, margin 5.7 | front pin 165 N; bearing 0.9 MPa, margin 11 | latch 155 N (sideways push); bearing 2.4 MPa, margin 4.2 |
| Mass (grip + hardware; tabs/ears ≈ 5–10 g extra) | 118 + 30 g | 103 + 20 g | 103 + 35 g |
| Saved against today (245 g) | ≈ 97 g | ≈ 123 g | ≈ 107 g |
| Making it | grip from one maple blank (band saw + router/rasp); 2 holes + bushes; ear profile on the mill; new ears on the cheeks | simplest: grip blank, one hook slot, one cross hole; no hinge, no stop | grip blank; a 3-knuckle hinge (or a small piano hinge); one plunger hole |
| Pros | one motion to fold, nothing to lose; the beavertail gives the web a seat | cheapest and lightest; no fold arc or stop to get right; the grip can be swapped (sizes, wood) | **when folded it is a side handle to hold the bow while you cock**; the hinge takes the main loads and the latch only takes the roll; no ear behind; the most compact |
| Cons | 54 mm beavertail behind the backstrap; folded, it sticks out 69 mm behind the TopHandle (to x −447) and up to z +35; the latch takes the rearward pull; the stop angle must be set (118–144°) | the grip leaves the bow at every cocking: put it down, refit with two hands; the tethered pin is fiddly | asymmetric; 2.1 mm hinge-to-arm margin (tight but over 2 mm); the folded grip sticks out 140 mm to the right; highest latch load |

**Combinations** (same grip body): A or C with a quick-release pin as the hinge pin also becomes removable (B's
advantage). C's side handle with B's hook rear pin is not useful (the hinge already locates it). B's grip can be
made first to try the size, then given a hinge (A or C) once the size is right.

## How to read the drawings
Side view in frame B (x forward, z up): the grip in tan, the hand in outline (ANSUR II 95th % male, to scale,
schematic), today's grip dotted grey, the arm at its rear stop dashed orange and the swept zone in thin orange. The
grey context is HandleMiddle, TopHandle, the riser, the trigger and the upper cheeks. The section S-S is normal to the
grip axis, with the arm band (|y| ≤ 16.9 mm) shaded. For C, the front view shows the grip down and folded.
