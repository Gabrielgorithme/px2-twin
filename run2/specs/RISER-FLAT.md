# RISER-FLAT: risers cut from their two flat sides only, no holes in the edge

## Why
Gabriel, 12-27: "What matters to me is very clever part that do their jobs excellently and are as easy to machine as they could be, even though the mechanism is intricate." Proposal from the milling review: `C:/PX2work/scratch/mill_all/frame/DESIGN.md`, `holders_old_new.png`, `riser_old_new.png`, `clamp_old_new.png`, `changes.json` (read only). Today four threads and a reamed 10 mm pin hole per riser go into an edge 93 mm tall; the seller's sheet gives about 78 mm of height travel, so his mill can't drill them (his drill press can). The proposal: rear holder on two through screws with nuts in the window, a shoulder that takes the limbs' backward push instead of the pin; front holder on thin square nuts in pockets from below; flat top without the ridge, so the riser clamp loses its groove (1.3 mm thick there today).
**Gabriel, 12-27, on how he would drill the edge: "Drill press".** So today's design can be made: the proposal has to be clearly better on its merits (strength, play, screws that last, fewer precise operations), not just possible. It reopens HOLDER-PIN (he said yes to the pin on 12-26) on a new fact, so the bar is high: at least as strong and stiff as today.

## Inputs to use, not re-derive
- That folder; `docs/handoffs/HOLDER-*.md`, the riser studies (`git grep -n -i "riser" -- docs/established`), their models and cache; loads rule 28 and `px2_twin/effort/rows.json`
- RETAINER-FLAT (branch or main): a 6 mm instead of a 10 mm hole in the same riser. The last solve has both.

## Files
- New: `docs/riser_flat/`, `docs/handoffs/RISER-FLAT.md`
- Must not change: the CAD (he sees it first), limits, checks, the riser's outside look beyond what the pictures show

## Steps
1. Claims checked on today's CAD read-back (holders and pin moved on 26 December): hole depths, room for nuts and a spanner, new folding handle in the way or not (the shop review found the nuts clear of it, and the mount's cross hole still in the handle's side plate).
2. Improve the proposal before solving: shoulder and notch (38 mm2 left against 91 today) with generous rounds, screw spacing, nut pockets. Other ideas that avoid the edge are welcome, also one that keeps a pin.
3. Strength old against new: riser notch, slots, front pockets (1.5 mm under the nuts), rear holder in 7075, screws, slip of the joint in every shot; shot, 25 000 cycles, dry fire; two densities from u 0.6. Stiffness: how far the limb root moves, old against new.
4. **The ridge has a job the proposal missed** (`C:/PX2work/scratch/mill_all/shop/DESIGN.md` idea 4, `3_centre_joint.png`; the 22 December review found it first): it stops the two riser halves from twisting against each other. In a dry fire friction holds about a fifth of that twist, ridges and screws the rest; a flat top puts it all on the lower ridge and loads the cable mount's two countersunk screws more. So solve the joint with contact, old against new, before saying yes; never flat on both sides. A thicker clamp that keeps a ridge is also a good answer.
   The riser clamp and the middle joint without ridge and groove, dry fire included. Judge this part on its own: it can go in even if the rest fails.
5. Today's edge holes on his drill press: which ones need care (the reamed 10 mm, squareness, depth), and whether a small drill guide is worth making. A few lines.
6. One picture old against new, no codes.

## Done when
A yes or no for the holders and for the clamp, separately, with numbers old against new, and the solids ready to draw if yes.

## Size and budget
- Size: 5 agent-hours. Test budget: 10 min. Memory class: medium. needs_sw: none. Audit tier hint: full

## Swarm
Yes, until 1 January (`run2/lock/2_build.md`). One heavy calculation on this PC at a time, the rest on Winder.

## Out of scope; stop and park if
Nothing goes into the CAD here.

## With the other changes (12-27, `C:/PX2work/scratch/ahead/TOGETHER/AHEAD.md`)
- **Front:** the front-most nut pocket leaves only 0.7 to 0.8 mm of wall to the retainer's 25 mm pocket, on both faces (computed on the proposal's own solid). One decision for the whole front seat: deeper hole, M4 nuts or M3 nuts (about 1.2 mm of wall), with the retainer's pocket in the same solve.
- **Middle joint:** without the top ridge the lower ridge and the eight M4 carry the dry fire's twist (about 6 kN at the ridge's front, hand calculation), and both sit in the folding handle's body, which is being redesigned (HANDLE-MILL-REST: 1 mm walls round those threads). Solve the joint with that body, not with the old one.
- **Rear:** compare with today's holder, not with the numbers in the proposal: thread 0.74, pin holes 0.58 and 0.48 with 7075 holders and the 10 mm pin. A yes makes HOLDER-CAD, HOLDER-THREAD and HOLDER-PINHOLE void: count that.
- The riser has two 10 mm holes: the retainer's bore (RETAINER-FLAT) and the holder's pin. Name which.

## Bench walk of the bow half (12-27, `C:/PX2work/scratch/ahead/BENCH-FRONT/AHEAD.md`; check it)
- The front holder is pushed about 1 mm against both cushions while its two M4x8 start, one of them in 2.5 mm of hole. It comes off for every limb or cushion change: steel nuts there are favoured, if they stay in their pockets with the holder off. If you keep the edge holes: both 6 deep.
- Spanner room for your rear nuts was not checked: check it.
