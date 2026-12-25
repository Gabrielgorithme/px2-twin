# DRYFIRE-PARTS: Tensioner, knob lip, knob screw, limb clamp cap and cable made to hold the settled dry-fire load

## Why
DRYFIRE-SETTLE finds about 5050 N in the cable in a dry fire (band 4620 to 5350), not 3585. At that load the Tensioner, the cable knob's lip and the knob screw go over yield and the cable is over its assumed eye strength. "One dry fire with no yield" is Gabriel's real limit and only he lowers it. His standing rule: a shape change that buys strength and is not much harder to machine is done without asking (backup first, old against new shown after). The cam is CAM-FEET's.

## Inputs to use, not re-derive
- `docs/handoffs/DRYFIRE-SETTLE.md` as merged (after its rework), `docs/dryfire/settle/` (`parts.md`, `parts_fe.json`, `runs.json`): the load, its band, each part's weak spot and the hand estimate of the cure.
- `run2/lock/2_build.md` (dry fire), `run2/lock/3_trigger.md` (Tensioner MOUNT stays as is: its two M4 screws and seat), `run2/lock/7_order_and_later.md` (Tensioner kept, take-up at today's setting). Knob screws are replaced after a dry fire (his rule); a screw that bends right through is more than that.

## Steps
1. Tensioner: more thickness at the knob slot and a larger rear round, added in the flow of the part (one coherent shape, no lumps). Contact solve at 5050 N on two meshes, the winner at 5350 N.
2. Knob lip: thicker lip, with the cable's wrap as the real rope case. Knob screw: is there room for M8, or a sleeve or a shorter free length? Compare at most three ways, the simplest to buy and machine wins.
   Limb clamp cap, bore mouth: 0.289 / 0.278 % permanent strain at axle 4750 N on two meshes, over 0.1 % down to 2.4 mm deep; not among the marks Gabriel accepted (those are at the slot face, about 0.1 to 0.2 %). His words of 12-23 on the clamp: "if there's an easy for apply it, otherwise it's fine". Try the easy ways first (round at the bore mouth, a wider seat, 0.10 mm more at the slot); if none is easy, give the numbers for telling him.
3. Cable: strands against eye strength (16 now, 18 as the first try): does it fit the grooves, knob and serving, what does it cost in speed and in the settled stiffness? Report it as an option; do not change the cable. Write the break test he could do on one finished cable: what to hang it on, what reading means "holds", in five lines.
4. Look for one cheap way that lowers the load itself and that SETTLE did not try (for example a soft stop for the limb or the cam near rest): one page, energy and speed cost, no design.
5. Check clearances over the whole cycle, take-up range, mass, bolt energy (about 11 J is a target, not a limit: Gabriel 12-24), tool access with his cutters.
6. One picture: old beside new, changed places coloured. If the look changes at arm's length, say so plainly: Gabriel sees it before it goes in his CAD.

## Done when
Tensioner, lip and screw at u 0.85 or less, and the clamp cap at 0.1 % or its easy ways shown not to work, at 5050 N and under 1.0 at 5350 N on two meshes, or the reason why not; shapes as STEP with named dimensions for DRYFIRE-PARTS-CAD; the cable option and the break test written.

## Size and budget
- Size: 3 agent-hours. Test budget: 10 min. Memory class: heavy (solves on Winder, at most 250,000 nodes, one at a time). needs_sw: none. Audit tier hint: full

## Out of scope; stop and park if
His CAD; the cam; the Tensioner's mount; buying anything; lowering any limit.
