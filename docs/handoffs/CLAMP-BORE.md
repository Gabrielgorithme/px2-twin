# CLAMP-BORE: a dry fire leaves a 0.02 mm dent at the axle's inner end in each limb clamp; crushing, not a crack risk; judged again after AXLE-BEND

## Result (session 2, 2026-12-23)
Status: ready, as a finding. CAD unchanged. The dent is **not accepted yet**: Gabriel is asked once, with the axle.
**Superseded at the bore's inner end:** the DRYFIRE-GAINS clamp rows (bore end 300-341 MPa, u 0.65-0.74; mark 1.8 %, 0.6 mm) and the `pin_end_hi`
hold in `docs/fe/crosscheck/fe_bow.py`: it held the axle's inner end to ground and took 4674 N where the clamp gets 2267 N. That end is free.
Dry fire at the real cord: cable 3481 N, axle 4534.5 N, yield 460 MPa. All `simulated`.
- **The mark:** over 1 % permanent strain down to 0.7 / 0.8 mm (two meshes), 1.9 / 2.0 mm3; over 3.5 % only within about 0.2 mm of the wall.
  Volume agrees to 5 %; depth (14 %) and wall strain (7 / 13 %, follows the mesh) are not converged.
- **Compression.** Tension with permanent strain in the bore's metal: 0.02 % or less. Unloaded, up to 175 MPa of tension stays. A dent, not a crack risk.
- **On the bow** (one density): dent about 0.02 mm, clamp left leaning about 4 mrad, inside the bore's 0.05 mm clearance.
  A second dry fire adds 0.2 points of strain and no depth.
- **Shapes:** bore 6.02 instead of 6.05: a third less crushed volume, same depth, finer than his 0.05 mm. A taper was not solved. Nothing applied.
- **The axle is worse (task AXLE-BEND):** it bends between the two limbs' centres, about **2200 MPa** at mid-length (elastic; limb twist left out,
  perhaps 10 % less, `assumed`). The table's 695 MPa, u 0.53, used a 17.2 mm span.
- **Slot face over the bore:** 484-504 MPa, at most 0.20 % at a node (0.12 % element mean), about 0.3 mm deep; DRYFIRE-GAINS had u 0.98.
Auditor first: `docs/dryfire/clamp_bore/bore.py`, `bore.json`, `cycle.json`.

## Numbers
Mesh at the bore's end: t 0.40 mm, b 0.14 mm. Strains are element means. "part" = the cap may touch the axle only up to z -11.4 (see Decisions).

| Quantity | t, part | b, part | t, full cap contact | bore 6.02, t, part | Label |
|---|---|---|---|---|---|
| Key | 303c6ca52e1ae94f | f183dd1fab08f4c1 | 4e233496216e13fd (`_cycle`) | e04746931d093a64 | |
| Volume over 1 %, mm3 | 1.89 | 1.98 | 1.65 | 1.24 | simulated |
| Deepest over 1 %, mm | 0.71 | 0.81 | 0.61 | 0.71 | simulated |
| Deepest over 3.5 %, mm | 0.16 | 0.23 | 0.16 | 0.16 | simulated |
| Strain at 0.1-0.2 / 0.3-0.5 / 0.5-0.8 / 0.8-1.2 mm, % | 6.8 / 2.7 / 1.5 / 0.8 | 9.3 / 3.1 / 1.9 / 1.0 | 5.7 / 2.3 / 1.3 / 0.7 | 6.2 / 2.4 / 1.4 / 0.6 | simulated |
| Worst strain in tension, bore's metal (slot face apart), % | 0.02 | 0.01 | 0.01 | 0.02 | simulated |
| Cap, bore mouth: volume over 1 %, mm3 (worst in tension 0.2-0.3 %) | 2.08 | 2.21 | 2.12 | 1.45 | simulated |
| Slot face over the bore, MPa | 504 | 484 | 503 | 484 | simulated |
| Axle, bending tension near mid-length, MPa | 2227 | 2162 | 2230 | 2241 | simulated, elastic |

The two densities agree on the volume (5 %) but not on the depth (0.71 / 0.81 mm, 14 %) or the strain near the wall: read the depth as "up to 0.8 mm".
Balance: applied 2267 N, equilibrium error under 0.001 %. The clamp's axial stop carries 220-264 N (the axle's lean pushes the clamp along it; friction
would hold it) and the one-node hold against turning about the axle 131 N, 6 %: `tools/fe` warns on both. At z 12 that hold adds about 8 % moment, sideways.

Axle end: ISO 3096:1996 table 3 (flat end, 3 < Dw <= 6): chamfer 0.1 min, 0.9 radial / 1.0 axial max. Solved with R0.5, his CAD's `6X25` and mid-range.
The sharpest allowed end (0.1) is not solved; it would mark the skin more.

After the first fire, with 15 % of the load left on (below that the solve diverges), dent 21.7 um and lean 10.5 mrad; at full load 54.1 and 46.7.
Taking the elastic part as linear leaves about 16 um and 4 mrad: hence "about 0.02 mm".

## Decisions
- 2026-12-23 Decided: axle's inner end free, 0.025 mm radial clearance, held at the cam's mid-plane by symmetry; the old hold there is not physical.
- 2026-12-23 Decided: clamp and cap joined under the two screws only, 0.5 mm apart elsewhere. As two bodies the cap rocked and the solve diverged.
- 2026-12-23 Decided: the four numbers in the table's "part" columns stand. The cap also bears on the axle near its inner end; that was found after they were
  solved. With it (third column) the crushed volume is 13 % lower, so they read slightly high.
- 2026-12-23 Decided: bore 6.02 not applied: 0.03 mm is below the lock's 0.05 mm for machined parts, and the mark's depth stays.
- 2026-12-23 Decided: solves on this PC, one at a time, on the coordinator's order (Winder kept for Gabriel from 15:55); hence no finer mesh with full cap contact.
- 2026-12-23 Decided (coordinator): closed as a finding, no new solve; the dent goes to Gabriel once, with the axle, because a changed axle or seat changes it.

## Next steps
1. AXLE-BEND (`run2/specs/AXLE-BEND.md`): the axle's bending at 4534.5 N with the limbs' twist, against a sourced strength for a 670 HV needle roller.
   At the 190 gr shot (1814 N) the same ratio gives about 890 MPa. A stronger axle or a longer seat would change this mark too.
2. Not solved: the tapered bore end (`bore.py roll:t`), the 0.1 mm axle end (`s31:t:r0.1`), the axle slid 0.6 mm to one side, `s31:b` with full cap contact.
   Run: `python -m docs.dryfire.clamp_bore.bore s31:b`, then `...post s31:b` (about 30 min here, 2 GB).

## Open
Judged again after AXLE-BEND, nothing to answer now: whether the clamps can keep this dent after a dry fire (0.02 mm where the axle's end presses, the
four clamps looked at afterwards). Picture ready if the numbers still hold then: `docs/cards/CLAMP-BORE.png`.
