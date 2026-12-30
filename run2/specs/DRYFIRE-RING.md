# DRYFIRE-RING: do the other parts ring in a dry fire too

## Why
Every dry-fire u so far takes the part as following its load at once. POST-SWING put the limbs' root on the riser's own spring and the riser's corner went from u 0.92 to about 1.09: the first pull is short enough to make it swing. Nobody has looked at the other parts loaded by that pull. The parts are cut after this.

## Inputs to use, not re-derive
- `docs/dryfire/swing/posts/gives.py`, `README.md` (method, damping and stiffness tried, energy check); SHOT-SWING's 30 sets; the Effort rows with their governing solves

## Steps
1. For each part in the first pull's path (limb clamp, cam axle, cams at cable groove and string post, tensioner and its screw, cable knob and its screw, rear and front limb holders, posts, carriage and trigger where the dry fire reaches them): its own stiffness and the mass that moves with it, first natural time against the load's rise time. Hand formula or one unit solve; a part at least ten times quicker than the load doesn't ring: say so and stop there.
2. For those left, the factor on the peak over the 30 sets with 2 to 10 % damping. New u = row's u times the factor.
3. A table: u now, factor, u with ringing, all simulated on assumed weight and damping. Anything over 0.85 with ringing gets its cheapest shape cure as a proposal; anything over 1.0 that is not already accepted (cams, clamp dent, post mark, strings and cables) is named first.

## Done when
Every dry-fire row in Effort has a line: follows at once, or its factor.

## Size and budget
- Size: 3 agent-hours. Test budget: 5 min. Memory class: medium. needs_sw: none. Audit tier hint: full

## Out of scope; stop and park if
No CAD, no limit moved, no row changed: a study and proposals.
