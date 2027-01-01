# SCREW-HEADS-CAD: the sunk screw heads are in his SolidWorks, all three places

## Result (session 1, 2027-01-01)
Status: ready.
- In his files: front limb holders 7 thick with M3 x 10 countersunk, rear ones 11.35 thick with M4 x 10 low heads and a flush 12.5 pin, bow body's front screw countersunk from the left into the right plate, no nut.
- Every head is level with its surface or under it, measured on his saved files. Bow rebuilt: 0 errors, 0 warnings, before and after, in both configurations.
- Only the front holders (1.0 out) and the two pins (0.25) moved. The only new overlaps are the new screws in their own threads.
- 12 files changed, 3 new, of 264 compared with the backup. `NutV2` identical.
- PX2 itself was saved, without an edit: unsaved, it opened with the body screw 3.0 out of its plate until a rebuild.
- Lists, cut list, milling notes and bench sheet follow; his Excel list is rebuilt. Nothing ordered. Cut list: 37 of 65 pieces ready (35 before). Press test line unchanged: 765 N at 1.10 mm.
- Check first: the Ø6.2 countersink on the body (0.60 of metal left), and PX2 as opened.

Picture: `docs/cards/SCREW-HEADS-CAD_before_after.png`. Sizes, hashes, traps: `docs/cad/SCREW-HEADS-CAD/CHANGE_LOG.md`.

## Numbers
| Quantity | Value | Limit / target | Margin or u | Label | Source file |
|---|---|---|---|---|---|
| Head over surface: front, rear, body | 0.00, 0.00, 0.00 mm | 0 or under | - | simulated (CAD) | `riser_asm.py`, `slider_asm.py` on his files |
| Pins; cushion studs; body screw's tip | 0.00; -0.05; -0.10 mm | 0 or under | - | simulated (CAD) | same |
| Front holder, hardest cushion, 765 N | 334 MPa | 0.85 | u 0.73 | simulated, two meshes, not solved again | `docs/screws/PROPOSAL.md` |
| Rear holder, ringing dry fire; shots | - | 0.85 | u 0.72; 0.67 | simulated, two meshes, not solved again | same |
| Body plate beside the countersink, hole to edge 3.70 | 0.60 mm of metal | 0.85 | u about 0.61 | by hand, factor 3 assumed | same, distance from the CAD |
| Front holder's volume | 3580.161 mm3 | 3580.2 expected | - | simulated (CAD) | `docs/screws/SIZES.md` |
| Hex key's path, all nine screws | 12 mm round, 60 mm out: free | key reaches | - | simulated, twin's meshes of 1 January, handle folded | `keys.py` |
| Holders to limbs, holders to posts | 5.62, 6.00 mm | as before | same | simulated (CAD), on the rehearsal copy | CHANGE_LOG |
| Strings and cables to the old, taller heads | 20 mm or more; new heads lower | clear | - | simulated | `docs/screws/LIST.md` |

Sketches: the new ones and the ones redrawn read "editable yes, agent standard yes"; `Sketch2` (front holder), `Sketch9` (riser) and his M3 screw sketches "editable yes, standard no" (his old default names).
`edit_test` (on copies) passed and came back on `Csk_D`, `Screw_D`, `Plate_T`; `Height`, `Head_Deep`, `Head_D`; the plate's `Csk_D`, `FrontScrew_D`; the screws' length. Riser `FrontTap_D` came back; the tool says "not ok" because his `Sketch2` there is under-defined, as before.
`patch_audit`: one "yes" row of mine, `Cut-FrontScrew`: a real drilled hole that needs its own size on each side of the bow.
`flat_mill_check`, old against new: no new finding on the five aluminium parts.

## Decisions
- PX2 saved although not in the spec's list: an assembly, nothing edited, and he would have opened it to a screw standing out. Tried on a copy first.
- Ø6.2 kept as the maximum on the body; a head that stands out is filed. A wider cone would thin the edge.
- Heads drawn level instead of 0.2 under: a catalogue head fills the Ø6.4 cone. Meets "at or under".
- The pin's file keeps the name `10x12 Dowel`: files are not renamed without his word.
- Head on the left through a second configuration of the left plate, which the mirror takes. The fallback (head on the right) was not needed.
- Press test limit left at 765 N: the limb posts wait for the same test.
- M3 x 25 socket screws: buy 3 for 2 needed (was 5 for 3).

## Not certain
- Head sizes are catalogue values (`assumed`). By the largest ISO 10642 height found (1.86), a bought head could stand up to 0.16 out at the front and 0.26 at the body: file it. Key for the M4 low head: 2.5 in most tables, 3 in one.
- The shop's stock line contradicts itself: stock not confirmed.

## Next steps
- Next CAD resync: the twin still shows the old heads; three new screw files have to be registered, and the holders', riser's and plates' meshes and rows read again.
- Him: measure the first bought screws against the two countersinks before cutting.
