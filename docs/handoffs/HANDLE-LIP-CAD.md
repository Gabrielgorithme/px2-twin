# HANDLE-LIP-CAD: the hook's lip is slightly round in his CAD, u 0.75 in the hard knock; both cams have one place in Preload

## Result (session 1, 2026-12-29)
Status: ready. Saved on his files with 0 errors. Changed: `HandleMiddle` and `PX2`, nothing else.
- **Lip:** R20 along, R200 across, within 0.004 mm of the solved form. Also in: the hook's 0.3 bevels.
- **Strength, on the saved parts, handle down, 0.05 mm slot error, 400 N knock (assumed): lip u 0.75, key 0.75, grip halves 0.71** (target 0.85; simulated, one density, 0.2 mm elements at the root of the key's hook). The flat lip read 1.35 at the same error.
- **The shape itself is settled on two meshes:** HANDLE-KEY-SEAT's late second mesh reads 344 against 352 MPa, 2.3 % apart.
- **Key's travel:** the new hook lies wholly inside the old one, so no gap got smaller anywhere. The gap to unlock is 0.044 mm, was 0.039.
- **PX2, Preload:** single-solution mates for both cams. **The right cam moved 0.03 mm / 0.14 degrees** and is now the left one's mirror image (coordinator's yes, 12-29). Load is unchanged.
- **For CAD-RESYNC-BOW:** in Preload read the right cam assembly (`MirrorA. Cam-3`) again; its centre is now (-71.1671, -128.1875, 23.3506), it was (-71.1713, -128.2095, 23.3699).
- Auditor first: `docs/cad/HANDLE-LIP-CAD/CHANGE_LOG.md` (tree, sketch quality, edit test, patch audit, cam proof), then `seat.json` row `downK_left_5_spot`.
- Picture, old against new: `docs/cards/HANDLE-LIP-CAD_lip.png`.

## Numbers
| Quantity | Value | Limit / target | Margin or u | Label | Source file |
|---|---|---|---|---|---|
| Lip against the solved form, 0 to 2.3 mm behind the front, 3.9 each side | 0.0041 mm at most | 0.01 | - | simulated (geometry) | `docs/cad/HANDLE-LIP-CAD/compare.json` |
| Lip's highest line against the old flat | 0.005 mm lower | not higher | - | simulated (geometry) | same |
| Lip, saved parts, 0.05 mm | 346 MPa | 460 | 0.75 | simulated, one density | `docs/fe/handle_key_seat/seat.json`, `downK_left_5_spot` |
| Key, root of its hook, tight / loose side | 343 / 299 MPa | 460 | 0.75 / 0.65 | same | same |
| Grip half, tight / loose | 326 / 301 MPa | 460 | 0.71 / 0.66 | same | same |
| Hook's inner corner | 328 MPa | 460 | 0.71 | same | same |
| Second mesh, plan's hook, lip / key | 344 / 349 MPa (first mesh 352 / 349) | 460 | 0.75 / 0.76 | simulated, two densities at the lip | same, `downBr20c200b12_left_5_spot` |
| Key to hook, handle down | 0.044 mm (was 0.039) | not smaller | - | simulated (geometry) | read in A. Handles |
| Metal added to `HandleMiddle` | none; 5.26 mm3 less | none | - | simulated (geometry) | new STEP minus old |
| Overlaps of `HandleMiddle` in A. Handles, both poses | same pairs, same mm3 as before | no new one | - | simulated (geometry) | read before and after |
| Cams, Preload and Load, after reopening and 10 changes | within 0.0001 mm / deg | 0.001 | - | simulated (geometry) | `docs/cad/HANDLE-LIP-CAD/px2_cams.json` |

**What the solve leaves out:** the hook in his CAD stands 0.045 mm lower than the plan's; it was raised by that so the solve starts from touch (the handle stops about 0.1 degree later). The key is kept from swinging sideways by two soft points, 79 N each, where the halves' walls would guide it (HANDLE-KEY-SEAT has the same). The 1.35 of the flat lip comes from one mesh, not converged.

**Seen, there before this task:** with the handle down, `HandleMiddle` and each grip half overlap by 0.91 mm3 in A. Handles. Not touched.

## Decisions
- 12-29 Decided: the round along is the lip's line in `Sketch_Outline`, the round across one revolved cut of the hook's own outline; alternative one revolved cut for both, as on the key; why: that leaves a small step in the hook's loaded inner corner.
- 12-29 Decided: `Lip_Z` 9.925 replaces `In_Z`; why: the height the key lies on stays when `Lip_R` is changed.
- 12-29 Decided: `Lip_B` 1.55, a round value, puts the highest line 1.18 instead of 1.2 behind the front end; why: 0.5 mm was solved as harmless.
- 12-29 Decided: `Hook_C` goes in, not on the lip; why: it stays clear of the pressed band and can be cut with the same cutter in small steps, or filed.
- 12-29 Decided: cut with the 4 mm flat in 0.25 deep steps from the two sides the part already has, or with the 3 mm ball; why: no new set-up. One line in `docs/handles/fold/mill/PLAN.md`.
- 12-29 Decided (coordinator's yes): roll mate on the right clamp and a flexible right cam assembly in Preload; alternative leave Preload as it was; why: a plane mate cannot hold a cam that is free to roll.
- 12-29 Decided: three saves on the copy, one on his file; why: each save of his file is a risk and the copy had shown the same.
- 12-29 Decided (coordinator's yes): the save helper is in this repository, not in `sw2025`; why: CLAUDE.md allows no edits outside `C:\PX2work` and the PX2 folder. The coordinator copies it over.
- 12-29 Decided: the late second mesh is read from its own input and result files (`finished_solve.py`); why: the mesher does not repeat exactly, so the normal script would have solved again. Checked on this task's solve: same numbers.

## Next steps
None.
