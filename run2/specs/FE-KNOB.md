# Spec for FE-KNOB: CalculiX FE of the cable anchors (CableKnob, EccentricBush, ExtLimbClamp), mapped to the twin

Added 2026-12-08 by the coordinator for Run 3 (Gabriel: a full FE picture on every structural part of the twin).
Tier 3. Verification and twin FE fields only — **no CAD change**.

### Why
The cable ends pull on `CableKnob` x2 at the string tension `Ts_N`. Today the twin checks them with hand rows only
(`px2_twin/effort/rows.json`: `cableknob_groove`, `cableknob_countersink`, `m6_screw_shear`, `m6_screw_no_preload`,
all on the 6061-T6 276 MPa allowable). The parts around them carry the same load into the bow:
`EccentricBush` x2 and `ExtLimbClamp` / `MirrorExtLimbClamp` x2 (FE-BOW modelled `ExtLimbClamp` only as a tie body
inside the LimbClamp model: it has no field of its own).

### Work
1. **Solve on Winder** with `tools/fe` (`where="winder"`; `docs/fe/CALCULIX.md`): batch the cases with
   `checkpoint_solve`, never relaunch a cached solve, each script under 3 GB.
2. **Geometry:** twin GLB closed solids, or `C:\Users\gabri\OneDrive\PX2\STEP\PX2_2026-12-05_b.STEP` (gmsh OCC),
   volume and alignment checked against the twin node. The M6 countersunk screw as a body in contact with the
   countersink, or as a bearing patch with the reason written down.
3. **Loads from the existing sims:** `Ts_N` along the real cable direction at full draw latched (E35, E40), the
   154 gr shot peak and dry fire (`docs/handoffs/DRY-PAST.md`), from the effort timeline / shot sim; equilibrium
   within 1 %, two-density convergence, sharp corners and threads in `not_converged`.
4. **Compare spot by spot** with the four hand rows above (FE, hand, ratio, margin); every gap over 15 % explained.
   A failing spot: report it plainly (spot, case, stress against the allowable, load at first yield); no CAD change and
   no resize study (Gabriel 12-08: nothing is resized until the twin is complete; he decides then).
5. **Fields:** v1.1 for every listed node (both sides, `mirror_y` checked where used), linear `scaling` on `Ts_N`.
   Register in `data/fe_fields/manifest.d/FE-KNOB.json`; `export-all` idempotent from the cache.

### Checks (no solving in tests)
- `docs/handoffs/FE-KNOB.md`: plain summary for Gabriel, the spot table, `## Decisions`.
- `tests/test_fe_knob.py`: committed results and fields checked without CalculiX.
- UTF-8, LF. Do not edit any SolidWorks or CAD file.
