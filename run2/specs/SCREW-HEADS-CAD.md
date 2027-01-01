# SCREW-HEADS-CAD: the sunk screw heads in his SolidWorks

## Why
Gabriel, 1 January 2027, 16:19, to "Screw heads sunk into the metal on the limb holders and the bow's front. Plates get 1 mm thicker, new small screws cost a few euros. Which ones?": **"All three places"**.

## Inputs to use, not re-derive
- `docs/screws/SIZES.md` (every size), `docs/screws/PROPOSAL.md` (why, strength, screws), handoff and audit of SCREW-HEADS.

## Steps
1. Backup by hash; read the parts again and say if one differs from what the sizes were made on.
2. Rehearse on copies, then once on his files: `FrontLimbHolder`, the riser halves' four front holes (M3 instead of M4), the soft pad's stud ends, `RearLimbHolder` with its pin, the front screw of the bow body (countersink left, thread right, nut out). His existing sketches and holes corrected, no patch on top; screws swapped for the real stock sizes, mates kept.
3. On the bow: 0 errors, 0 new warnings; no clash; heads at or under their surface, measured; key reaches each screw; string and cables clear.
4. Saved in one go, read back, nothing else changed; `NutV2` untouched.
5. Screw list, shopping list, cut list, milling notes and the press test line in `docs/mfg/CUT_GATE.md` agree with the new parts. Nothing is ordered.
6. One picture from SolidWorks, before and after, same views.

## From SCREW-HEADS's audit (1 January)
- RiserStock, both limb holders, both outer body plates and the screw lists must change together. Until then the real parts are protected only by lines in docs/mfg/CUT_GATE.md. docs/mfg/MACHINING_NOTES.md line 156 still tells him to screw the rear holder on with M4 x 8 before reaming; change it to the M4 x 10 low head in the same task.
- the bow body's M3 x 25 countersunk screw leaves only 0.58 mm of plate at the edge. Its u 0.61 is a hand sum with an assumed factor of 3 and a Ø6.2 countersink. Measure the edge distance (3.68 mm) on his CAD before adding the countersink, and keep Ø6.2 as a maximum on the bench sheet: a deeper cut quickly thins that edge.

## Lock lines
`run2/lock/6_solidworks.md`; search the log for the limb holders and the soft pads.

## Files
- Change: the CAD parts named above, `docs/cad/SCREW-HEADS-CAD/`, the lists named above, `docs/cards/`, handoff
- Must not change: any other CAD part, the twin

## Numeric rules
Design target 0.85, static and fatigue (SCREW-HEADS: 0.73 front, 0.70 rear, 0.61 body, simulated or by hand).

## Done when
The acceptance lines hold.

## Size and budget
- Size: 2 agent-hours. Test budget: 10 min. Memory class: light. needs_sw: edit. Audit tier hint: full.

## Depends on
- SCREW-HEADS: the sizes
- HANDLE-SKIN-CAD: it has the bow open and saves it

## Out of scope; stop and park if
A size that puts a row over 0.85; another place than the three. He uses this PC: if he is working in SolidWorks, wait.
