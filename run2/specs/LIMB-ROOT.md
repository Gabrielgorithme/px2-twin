# Spec for LIMB-ROOT: what happens to the limb at the root and at the tip clamp (Gabriel 12-11)

Added 2026-12-11 by the coordinator. Gabriel 12-11: "I want to know what happens at the root. This means grabbing the
new retainer geometry from Solidworks, doing the same for the limb clamp, and studying what happens to the limb
surface. That's either with a 3D mesh or a homemade 2D simulation, whichever is better." He approved this plan:
"Queue as above".

## Why
Several parts of the twin leave the ends of the limb unmodelled:
- The twin's limb field (FE-LIMB) is a beam with a rigid clamp. The root inside the holder (the edge contact and the
  retainer crown) and the tip inside the LimbClamp are masked in magenta.
- STR-08's homemade two-support root model (`px2_twin/sims/draw_force/root.py`, `docs/strings/clamp_edge.md`) picked
  the R40 crown. It is not wired into the twin.
- Gabriel has since changed the CylLimbRetainer radius in SolidWorks.
- The 12-09 bench test failed by a tension-face layer coming off at 0.78 % (`docs/tests/limb_bending_2026-12-09.md`).
  A beam model cannot see the interlaminar stress behind that.

## 1. Geometry, read only
- Read from CAD-GAB3's export (its STEP or mesh set and snapshot), not by editing SolidWorks:
  - `TopCylLimbRetainer` and `BottomCylLimbRetainer` (Gabriel's new crown radius: report the value);
  - `RearLimbHolder` and `FrontLimbHolder`;
  - `LimbCushion`;
  - `LimbClamp` / `LimbClamp_Lower` and their mirrors at the tip;
  - the limb section (30 × 5 stadium, R2.5 edges).
- If a value is only in the sketches, SolidWorks may be read once CAD-GAB3 is done (read-only, no save).
- Profiles go in the limb's bending plane, in frame B.
- **First, list everything that varies across the width:**
  - the limb's R2.5 edges;
  - the crown's R0.5 end breaks and its width against the limb's 30;
  - holes and screws;
  - any taper.
  For each, decide whether 2D is enough, and say why.

## 2. 2D contact model (CalculiX, `tools/fe`, `where="local"`: small, no Winder)
- Model:
  - plane stress, or generalised plane strain if justified;
  - the limb as an orthotropic laminate;
  - retainer, holder and clamp in 7075 (or rigid, as a stated bound);
  - frictional contact, μ swept, e.g. 0.1 / 0.2 / 0.3.
- Mesh converged near the contact edges, with the convergence shown.
- Root and tip.
- Loads from the twin's own solved states on the current default build (`p2_sized`) at:
  - brace;
  - full draw;
  - the rear-stop cocking peak;
  - the shot (the peak unloading case the twin has).
  Use E 35 nominal, and E 40 where the parts' FE uses it.
- **Cushion (Gabriel 12-11):** the TPU cushion is still fitted, but on a face that only gets loaded after the shot,
  when the limbs spread. It damps the wobble and does not carry the draw load. Model it as a contact that stays open.
  Show the gap at every load state, and flag it if the gap closes during the draw.
- Outputs at each state:
  - limb surface strain along the length on both faces near the root and tip, against 0.77 % (design rule) and
    0.78 % (measured first damage);
  - contact pressure, and where the contact sits on the crown (whether it rolls onto the blend);
  - interlaminar shear and through-thickness stress, against the material's assumed range (section 3);
  - the edge-of-contact peak.
- Cross-check:
  - against STR-08's R40 tables (`docs/strings/clamp_edge.md` P1–P3) and root.py on the same inputs;
  - against FE-LIMB's beam strain away from the ends.
  Explain any difference over 5 %.

## 3. Limb material (Gabriel 12-11)
- "it's aliexpress, unidirectional pultruded. When the aliexpress listing says 'glass fiber 100% high quality' I think
  we need to use our mechanical test data to infer anything useful and guess resin type and such."
- From the measured data:
  - E 34–35.5 GPa;
  - first damage 0.78 % / 279 MPa, a tension-face layer;
  - linear to damage;
  - section sizes.
- Infer the fibre volume fraction (rule of mixtures, E-glass about 72–73 GPa, `assumed`).
- Infer the likely resin (pultruded rod: polyester, vinylester or epoxy). Then give ranges for:
  - E2 and G13;
  - ν;
  - interlaminar shear strength;
  - transverse tensile strength.
  Use published pultruded-GFRP sources, cited and labelled `assumed`.
- Say what the 0.78 % surface damage most likely was (a resin-rich skin, or a structural layer), and what that implies.
- Run the 2D model at the low and high ends of each range that matters.
- If a single cheap bench test would narrow the most important unknown, propose it in one paragraph (no new test
  programme, DESIGN_LOCK section 3).

## 4. 3D, only if section 1 says the width matters
- A CalculiX 3D spot check of the one case that decides it, on Winder (queued as usual, `tools/fe`), when it is free.
- If it is not needed, say why in one line.
- Ansys stays out of this task.

## 5. Verdict
- **Plain lines first, for Gabriel:**
  - what the limb surface sees at the root and tip with his new radius;
  - whether that is worse or better than R40;
  - whether any limit is exceeded.
  - If the new radius loses crown contact (STR-08: R60 had only 1° to spare; R80 and R100 rolled onto the blend), say so
    first, with the radius that would hold.
- No CAD change.
- Fields for the twin are saved under `data/fe_fields/` in the format FE-LIMB used, so the follow-up task
  (LIMB-ROOT-TWIN) can draw them without re-solving.

## Rules
- Labels honest: geometry `CAD`, loads `simulated`, material ranges `assumed`, test data `measured`.
- No threshold changed; frozen files stay frozen.
- The design limit stays 0.77 % (DESIGN_LOCK section 2).

## Acceptance
- Geometry table: the new crown radius and every part read.
- The 2D-vs-3D reasoning.
- The 2D model converged and cross-checked.
- Material ranges inferred from the test data.
- The verdict table at every state, root and tip, with the cushion gap.
- Twin-ready fields.
- `docs/handoffs/LIMB-ROOT.md` with `## Decisions`.
