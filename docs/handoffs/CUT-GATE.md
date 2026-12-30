# CUT-GATE: 37 of 65 pieces can be cut now, 28 wait for a measurement or a parcel, none for a study

## Result (session 1, 2026-12-30)
Status: ready. Paper only: no CAD opened, nothing solved, no margin accepted.
- **`docs/mfg/CUT_GATE.md`**: a phone page, then one row per machined part (65 pieces, both hands): file and hash, metal, clampings, highest u, missing cutter, note, state, what unblocks it.
- **Ready 37** (22 bow, 15 handle). **Wait for a measurement 26. For a bought part 2** (carriage spacer: tape P60; handle's middle wood: springs P52). **For a task 0.**
- **`cad_stale` clean, no open refusal, `merge_problems` empty** for the 26 live and pinned files. The 212 hashed CAD files equal today's read-back.
- **One hole, named:** `SDSliderTest/MirrorLimbClamp1.SLDPRT` (lower right limb clamp) is outside the folders the read-back hashes. By hand: 7e96abde, equal to its last edit on 12-28.
- **Cams:** ready, cut last. Margin 1.35 counted, 1.18 to 1.25 if the string's spikes are real (not settled), against his 1.3. He decides, the page gives two ways out.
- Leftovers are listed, none stops a part. Two cost money if missed: the bow piece needs a block (41 x 41 x 36) where P46 has 20 mm plate; the 0.6 mm ball mill is on no list.

Auditor first: the piece count against `reference.json`; the states of the body plates (coupon) and grip halves (cutter's nut); the three hand-scaled u below.

## Numbers
All u `simulated` on assumed loads unless said; the page's own source table covers every row.

| Quantity | Value | Limit / target | Margin or u | Label | Source file |
|---|---|---|---|---|---|
| Cam string post, 190 gr, every swing counted | - | 1.3 | 1.35 | simulated | spec step 7, `docs/handoffs/SHOT-RING.md` |
| Same with the string's short spikes, 5 % / 2 % damping | - | 1.3 | 1.25 / 1.18 | simulated, not settled | `docs/handoffs/SHOT-RING.md` |
| Same, 250 gr, counted | - | 1.3 | 1.57 | simulated | `docs/handoffs/SHOT-SWING.md` |
| Same, 250 gr with spikes | - | 1.3 | about 1.37 | hand: 1.57 x 1.18 / 1.35, assumes the same share | this task |
| Front limb holder, 765 N a cushion | 388 MPa | 460 | 0.84 | simulated, two densities | `docs/established/FEWER-SCREWS.md` |
| Middle body plate's web, nine in ten | - | 460 | 0.84 | simulated, two densities | `docs/handoffs/PLATE-CAD.md` |
| Rear spacer plates, latched 517 N | 131 MPa | 338 | 0.39 | hand, solved stress against fatigue | `docs/established/FE-HANDLE.md` |
| Handle's body halves, 6061 | 69 MPa | 276 | 0.25 | hand, solved with 460 as limit | `docs/handoffs/HANDLE-GRIP.md` |
| Carriage spacer, 417 N | 199 MPa | 460 | 0.43 | hand (Effort row) | `px2_twin/effort/rows.json` |

## Decisions
- 2026-12-30 Decided: the six body plates and the trigger halves wait for the coupon; alternative "ready, coupon first in the order"; why: the bench sheet puts the coupon before the real plates, and its result changes the cut.
- 2026-12-30 Decided: a missing cutter is a column, not a state; why: Gabriel 12-27, no cutter to buy before he machines.
- 2026-12-30 Decided: the bolt guide is ready, "after the middle plates"; why: it is fitted to his own part, which is order, not a wait.
- 2026-12-30 Decided: grip halves and bow piece wait for the cutter's nut width; why: the plan's reach assumes 19 mm. Their pin gauge and the long mill are in the notes.
- 2026-12-30 Decided: cams are cut last; alternative first, as the hardest; why: nothing is fitted to them, they can't be repaired, and his word on the post comes first.
- 2026-12-30 Decided: clamping counts with no source are marked as my reading of the shape, assumed.

## Next steps
None. Fixing the leftovers is a paper task of its own, if wanted.
