# FRONT-SAFE: no screw left near a limb, a dot that shows a swapped cam, M4 screws sized for the axle caps (M3 bends in a dry fire)

## Result (session 3, 2026-12-28)
Status: ready, closed as a study with its scripts ready. **No CAD file changed; no script has ever run in SolidWorks** (they pass only the static check of `tools/cad_rehearse.py`).
- **Goes to SMALL-EDITS-CAD now:** `cushion_edit.py`, `asm_edit.py`, `cam_dot_edit.py`.
- **`cap_edit.py` and `cap_clamp_edit.py` wait for CAP-SCREWS** (the question on the screw heads, asked to Gabriel separately), **then BOW-EDITS-CAD, together with LIMBCLAMP-ONE's clamp.**
- **Cap screws, solved in contact:** **today's M3x8 is over yield in a dry fire even in 12.9: u 1.14** (10.9: 1.34; one density). It breaks rules row 28 ("no yield, no fracture"); this stays open until CAP-SCREWS. Its real 2.05 mm of thread is at its limit too (u 1.00).
  Sized fix: M4x10 socket head 12.9 on a plain cap 0.5 thicker, u 0.72 to 0.79. Heads stand 4 mm out.
- **Still open: the M4 has no clean two-mesh check.** The finer mesh gives u 0.78, but tightened to 4590 N, not 5210. The matching solve was queued on Winder on 12-28 and had not run when this closed (Next steps, 7).
- **Cushion:** today's M3x8 stops 1.4 to 1.6 mm from the limb; an M3x10 from the kit overlaps it in every pose. So the screw goes: hole closed, a printed stud snaps into the holder's present hole. Stiffness 8 % under today's (simulated).
- **Cams:** each fits the other side turned over, and the string then runs about 4.1 mm low. No free shape guard found (reasoned). Gabriel's dot, margin 1.64 in a dry fire and 4.7 in a shot, makes the swap obvious, not impossible.
- **Post nuts:** handed to RETAINER-FLAT. **Relaxing without a press:** in the string sheet with conditions; judged on paper, not tried.
- **Sheets:** bench sheet section 8, string sheet section 8, cap screw grade in the order lists. Main merged; order rows F04 from here, all others from main.

Auditor first: `docs/dryfire/cap_screws/model.py` (axle held endwise at one spot; metal elastic; one mesh density unless the table says two).

## Numbers
Files are in `docs/cad/FRONT-SAFE/` unless named.

| Quantity | Value | Limit / target | Margin or u | Label | Source file |
|---|---|---|---|---|---|
| M3x8 tip to limb: rest / full draw / shot / dry fire | 1.63 / 1.44 / 1.42 / 1.38 mm | no contact | - | simulated, cushion 26 to 50 MPa assumed | `cushion_gap.json` |
| Same, instants the root model did not solve (some shot, 5 to 13 % of dry fire) | at least 0.69 mm | no contact | - | statics bound | same |
| M3x10 tip to limb | -0.37 to -0.62 mm; bound -1.31 | no contact | overlaps | simulated | same |
| Cushion stiffness: today / hole closed / with stud | 38.7 / 33.1 / 35.7 N per 0.1 mm | today's | -8 % | simulated, linear, one density | `cushion_fe.json` |
| Stud to nearest part checked | 9.6 mm | - | - | simulated, cocked pose only | `stud.json` |
| Swapped cam: overlap / outline difference / string height | 0 mm3 / 0.0 / about -4.1 mm | - | - | simulated on solids | `cam_dot.json` |
| Dot, dry fire: 93.5 MPa x 3 | 281 MPa | 460 | margin 1.64 (≥ 1.3) | simulated, two densities; factor 3 assumed | same |
| Dot, shot, 25 000 cycles: 24.1 MPa x 3 | 72 MPa | 338 | margin 4.7 (≥ 1.3) | same | same |
| Dot hidden from above | cam 240 to 250 deg from cocked | seen at rest and cocked | - | simulated on solids | same |
| Pull per cap, dry fire: today / one-piece clamp | 3300 / 2910 N | - | - | simulated | `cap_load.json` |
| Pull per cap, shot | 1020 / 886 N | - | - | simulated | same |
| **Cap screw M3x8, dry fire, friction 0.10**, bending in full | 1256 MPa (3380 N, bending 566 MPa) | 1100 yield (12.9) | **12.9: 1.14; 10.9: 1.34; 8.8: 1.96** | simulated in contact, one density | `cap_joint.json`, from `docs/dryfire/cap_screws/joint.json` |
| M3x8 in the shot, friction 0.10 | 634 MPa | 1100 | 12.9: 0.58 | simulated, one density | same |
| Cap leans, dry fire: M3 / M4 | 4.32 / 0.85 mrad | - | - | simulated | `joint.json` |
| M3 thread, 2.05 mm in 7075, dry fire | 3380 N | 3390 N | 1.00 | hand on simulated pull | same |
| **Cap screw M4x10, dry fire**, friction 0.10 / 0.20 | 872 / 792 MPa (5710 / 4030 N) | 1100 | **12.9: 0.79 / 0.72**; 10.9: 0.93 / 0.84 | simulated. A finer mesh at 0.10 gives 0.78, but tightened to 4590 N, not 5210: agreement, **not a clean two-mesh check** | same |
| Same, one-piece clamp, friction 0.10 | 827 MPa | 1100 | 12.9: 0.75 | simulated, one density | same |
| M4 in the shot, friction 0.10; fatigue, 25 000 cycles | 646 MPa | 1100 | 0.59; fatigue 0.16 | simulated; fatigue hand (VDI 2230) | same |
| M4 thread, 3.5 mm; clamp metal behind the M4 holes, dry fire | 5710 N; 326 MPa | 8170 N; 460 MPa | 0.70; 0.71 | hand; simulated | same |
| Bore mouth edge, cap and clamp, dry fire | peaks 1260 to 2190 MPa, elastic | - | not judged: line contact, same kind with M3 and M4 | simulated | `joint.json` |
| Sideways load on a cap in the shot, against friction | 634 to 656 against 326 to 755 N | friction holds | not at the low end | simulated / assumed 0.2 | same |
| Strap run at 250 / 240 axle to axle | 85 to 107 / 112 to 140 N | cord 100 kg | - | hand | `relax.json` |
| Limb strain under the strap at 240 | 0.45 % | 0.77 % | - | hand | same |

**Geometry:** SHA-256 of nine part files compared with the records, all match: seven in `data/cad_sync/`, CableKnob in the MOUNT-TAKEUP snapshot, RearLimbHolder in HOLDER-PINHOLE's.

**Corrected against BENCH-FRONT's notes:** the clamp's cap holes are blind, 4.0 deep, so an M3x10 bottoms and leaves the cap loose (they said it ends 0.1 from the limb). With today's 6 mm rear holder an M4x12 reaches exactly the hole's floor, not 1 mm past it. Strap force is 85 to 107 N per run, not 45 to 60.

## Decisions
- 2026-12-27 Decided: no screw in the cushion, a printed stud instead; alternatives closed hole with M3x8 (an M3x10 still reaches the limb), a larger holder hole (more CAD); why: the only one where no screw can reach. It goes further than the spec's "close the hole", at no cost and with nothing to machine.
- 2026-12-27 Decided: Gabriel's dot, at (-16.5, 17.5) on the string side; alternative a shape guard: cam and gaps are symmetric, none found for free; why: 4.2 mm of metal there, low stress, his own 4 mm R0.5 cutter.
- 2026-12-28 Decided: propose M4x10 socket head on a plain 6.5 mm cap. Alternatives: M3 head sunk deeper for more thread (solved: 1.15, no help); M4 countersunk (head too wide for the 8 mm cap), screws moved or more M3 torque (reasoned: not enough). Why: the M4 clamps twice as hard, so the cap leans 0.85 mrad, not 4.3. Session 1's acceptance of a yielding M3 is withdrawn.
- 2026-12-27 Decided: don't retighten a glued cap screw, look at its paint line; why: turning it breaks the threadlocker.
- 2026-12-27 Decided: the strap method goes in the sheet; why: 107 N a side at rest, 3.3 J at most at 240. Conditions are in the sheet; a cord and stick is written beside the ratchet strap.

## Next steps
**SMALL-EDITS-CAD** (1 to 4):
1. Order: `cushion_edit.py`, `asm_edit.py` (takes out the four M3x8 at the cushions; M3x8-1 may be the seed of a pattern or mirror, look first), then `cam_dot_edit.py` after any other LeftCam change.
2. Expected: cushion 1486.86 -> 1580.0 mm3 (`LimbCushion_new.step`), LeftCam 6899.473 -> 6892.570 mm3.
3. `sketch_quality`, `edit_test` and `patch_audit` rows come from that session: nothing here ran in SolidWorks.
4. Then lower the M3x8 count by 4 in the order lists and read the stud's clearance at rest. Before printing four studs, print one, on its side, and try the snap: its fit and strength are only estimated.

**CAP-SCREWS, then BOW-EDITS-CAD together with LIMBCLAMP-ONE's clamp** (5 and 6; not before Gabriel's answer, picture `docs/cards/FRONT-SAFE_cap_screws.png`):
5. On his yes: `cap_edit.py` (701.455 -> 719.036 mm3) and `cap_clamp_edit.py` (Default 4577.968 -> 4548.814 on today's clamp; other volumes on LIMBCLAMP-ONE's, which keeps the same cap and needs the same two holes), never one without the other. Then rebuild `MirrorExtLimbClamp`, `MirrorLimbClamp`, `MirrorLimbClamp1` (as in DRYFIRE-GAINS' CHANGE_LOG), and swap the M3x8 for `Fasteners/M4/M4x10` in `A. Cam` and `MirrorA. Cam`: that swap has no script. Clearances to check there: cam 0.4, string 1.3 mm (from solids, cocked pose only). Today's CAD screw is drawn 0.9 mm too deep: it overlaps cap and clamp.
6. On a no: the M3 stays over yield in a dry fire, his call.

**Open solve** (7; CAP-SCREWS or BOW-EDITS-CAD, before the M4 is cut):
7. Finer mesh, same clamp force as the first: preload asked 5295 N, meant to give 5210 N. Folder `C:/PX2work/fe_cache/CS_477ef26671a3ae3d`, Winder request `1798421452709_19064_98ad02f5`: the queue's priority script set it aside behind other jobs and puts it back by itself, so look for a `.frd` there before asking for it again. About 35 min of solving. Not run here on the PC: solves stay on Winder while it is up.
   Read it with `python -m docs.dryfire.cap_screws.model read=m4:0.10:5295:4750:h1.7@CS_477ef26671a3ae3d` (prints, writes nothing). Compare with the first mesh, dry fire: 5209 N tightened, 5710 N pull, 872 MPa, u 0.79. Within 5 %: converged.
