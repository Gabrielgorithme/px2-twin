# OTHER-EDGES: on hold after reading; no edge judged yet

## Result (session 1, 2026-12-28)
Status: continue. Stopped by the coordinator (slot needed). Only files were read: no shape built, no operation counted, nothing solved, no CAD touched.
No verdict on any of the seven rows yet. What the reading found is under Next steps.

## Numbers
None of this task's own.

## Decisions
None yet.

## Next steps
Why each edge went, from the files (check on the shapes before using):
1. **Trigger halves:** the "notch" is the finger groove Gabriel decided on 12-03 (R4.0, 1.016 deep, lips R0.5 with tolerance +0/-0.1, band +-3.0 mm):
   `docs/handoffs/TRIG-CHK1.md` section 6. It sets the pull, and its margin there is only 0.2-0.3 %, so softer lips move the finger's band. The step above it (R1.05 fillet
   into the web line) is a separate place: `docs/cad/CAD-D3.md`, Sketch1. The bevelled shoulder was not traced.
2. **Mid arms:** the hollow was `Chamfer2` 2 x 45 with `Fillet7` R1.5; Fillet7 was a round not along the tool and was deleted with the stow relief: `docs/cad/CAD-GAB3.md`
   lines 144-161. TRIGGER-TOUCH may change the same parts: check its state first.
3. **RearLimbHolder:** outer rear round R6 -> R5 (DRYFIRE-GAINS) -> R2 (HOLDER-CAD) -> R1 (HOLDER-PINHOLE), the last because the rim behind the rear screw
   reached u 0.85 at 25 000 shots in 6061. It is 7075 now, that rim u 0.61: a larger round needs a solve.
4. **PlateSliderV3 and mirror:** head, tooth, window and front extension are `docs/cad/CAR-W_design.md` sections 1-3. The pointed chin was not traced. The old
   countersink's screw is replaced by the M2.5 in its counterbore.
5. **BoltGuide:** the top was cut down for the string (`docs/cad/BOLT-G_design.md`); trough R3.0 by a D6 ball end mill, one set-up from the top.
6. **FrontSpacer:** the V is the stow notch, R1.1 end and R29.94 upper arc, 0.515 mm to the slider plate: `docs/cad/CAD-STOW.md`.

Starting shapes (compare volumes with `docs/cad/SMALL-EDITS-CAD/CHANGE_LOG.md` first; not checked):
- mid arms `docs/cad/LEVER-RING/solids/`; holder and guide `docs/cad/CAD-RESYNC-MOUNT/steps/`; right slider plate `docs/cad/PLATE-ROUNDS-CAD/PlateSliderV3_M_saved.step`.
- trigger halves, left slider plate and FrontSpacer from `data/cad_exports/2026-12-27_CAD-RESYNC-MOUNT_raw/PX2_2026-12-27.STEP`; the triggers' pin holes went 1.0 -> 1.1 after it.
- his old shapes: `data/cad_exports/2026-11-30_v1/meshes`.
- Tools: gmsh's OCC and shapely are installed, cadquery is not. `tools/sim`, named in the spec, does not exist; `docs/dryfire/parts/clear.py` is a clearance example.

Then: count operations per edge, build the ones that pass, clearances, solve where loaded, table, STEPs, picture.
