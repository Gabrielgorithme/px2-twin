# HANDLE-WORRIES: everything that will really go wrong with the folding handle

## Why
Gabriel, 12-26, after turning the handle in 3D: "Also they should try to think of everything that's going to go wrong with this mechanism, keep the worries that aren't paranoid, and fix them". This task finds and sorts them; HANDLE-DESIGN-6 fixes them in the shape. Think fresh: don't defend the design.

## Inputs to use, not re-derive
- `docs/handles/fold/option5/` and `docs/handoffs/HANDLE-DESIGN-5.md` (branch run2/HANDLE-DESIGN-5 until it is merged; read with `git show`), `C:/PX2work/scratch/handle_3d/page/` (the 3D view he saw), `C:/PX2work/run2_state/HANDLE_PICK_NOTES.md`
- The catalogue's half-lock report: `C:/PX2work/scratch/handle_catalogue/check/halflock/REPORT.md`

## Lock lines
DESIGN_LOCK rules 1 and 2, "this is a hobby project not a nasa spacecraft"; his shop; no custom steel parts.

## Files
- New: `docs/handles/fold/worries/README.md`, `docs/handoffs/HANDLE-WORRIES.md`; a copy of the sorted list at `C:/PX2work/run2_state/HANDLE_WORRIES.md` as soon as it exists, HANDLE-DESIGN-6 waits for it
- Must not change: his CAD, option5

## Steps
1. Up to 3 subagents, each from one angle and without seeing the others' list: a user (carrying, cocking about 25 kg with it folded, shooting, cold hands, gloves, left hand, dropped on the handle, looks locked but isn't, opens under load, pinched skin, thumb lever caught on clothes or a bag); a maker (tolerances of his 3-axis, four pins in line, reaming, bonding pins, springs, assembly order, what can't be taken apart); wear and time (7075 on 7075, grease and sand, wood swelling and splitting at screws and thin edges, screws working loose, rattle in the hand while aiming, knocks, dry-fire shock).
2. Merge; for each: what happens, how likely in 5000 shots, how bad, how it would be noticed. A number or a source where one can be had cheaply.
3. Sort: **fix** (likely, or rare and dangerous), **check on the wooden or printed mock-up**, **paranoid** (one line why). Keep "fix" honest and short.
4. For each "fix": one or two concrete changes in the shape, a stock part or an assembly step, with what they cost in size, parts and look.

## Done when
The sorted list with fixes, one page, plain words.

## Size and budget
- Size: 2 agent-hours. Test budget: 5 min. Memory class: light. needs_sw: none. Audit tier hint: standard

## Out of scope; stop and park if
Redrawing the handle.
