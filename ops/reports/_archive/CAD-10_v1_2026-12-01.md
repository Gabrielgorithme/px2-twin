# CAD-10 Cable-anchor envelope and limb width room (read-only)
Branch `task/CAD-10`, 1 work commit, 2026-12-01, MSI. `python -m pytest -q`: exit 0, no failure line (log `CAD.scratch/pytest_cad10.txt`). SolidWorks was not opened and the lock was not taken. Everything came from the export pack, because AUD-M may have been using SolidWorks for CAD-02.

## Result
- **Outputs.**
  - `data/cad_snapshots/2026-12-01_anchor_envelope.json` (90 kB).
  - `docs/cad/anchor_envelope.md`, with one top view `docs/cad/anchor_envelope_top.png`.
  - Tools: `data/cad_exports/tools/cad10/` (13 scripts and a README).
  - The chain was rerun from the committed copies in an empty folder: all 7 result json files and the figure are byte-identical to the first run.
- **Provenance.** Geometry is read from the CAD (pack `2026-11-30_v1`). Poses through the stroke are `simulated` (`draw_force` with STR-02's picks, not audited). Post size and edge rules are `assumed`. Nothing is `measured`.

| STR-02 anchor | Verdict | Key number | Nearest feasible |
|---|---|---|---|
| B(−165, −15), max energy | **Not feasible** | Its cable crosses both body-plate stacks and the BoltGuide at z 19.25–21.75, the bolt strip, and the other cable at the same z, in 288 of 288 states. It passes 2.03 mm under the primary string | B(−165, +22.5) with a clean cable: 37.5 mm away, a different anchor, needs a new STR solve |
| B(−115, 45), max fill | **Inside** (7.4 mm margin) | Clean cable. 1.69 mm above the lower limb, 7.32 mm below the upper one | Itself. Needs a new bracket from the OutPlateV2 face (32.5 mm reach) |
| B(−95, 60 / 67.5 / 75) | **Outside** by 4.5 / 3.3 / 2.5 mm | Their own LeftCam sweeps the post over the last 20–28 mm of draw (pin x −153.6 … −182.1) | B(−99.5, 60.1), (−98.3, 67.6), (−97.5, 75.2), all between the limbs. Clean cable |

- **Carriers as drawn.** Only the Tensioner ears carry a post.
  - Region for the post centre: x −199.9 … −187.4, y 24.6 … 28.4 (17.0 mm², +Y) and 16.7 mm² (−Y).
  - Ear material: z 12.90–18.00, 5.10 thick.
  - No ear point carries the whole Ø15 flange.
- **Handles: none.** The riser, RiserClamp, M4 heads and TopHandle cover the top face.
- **Body plates and between the limbs: no material.** A post there needs a new bracket.
  - Body plates: about 17 700 mm² per side; the plate offers only a 3.9 mm rail (z 19.1–23.0) at the cable's height.
  - Between the limbs: about 5 100 mm² per side.
- **Free z band for the cable: 16.80 to 23.89.**
  - Secondary track: z 21.18 (Load) and 21.30 (Preload).
  - CableKnob groove: z 19.99.
  - Limb inner faces: z 16.80 and 30.00 (centres 4.30 and 42.50).
  - Primary string: z 23.89–26.89.
- **Limb width.** The tip clamps accept 25.0 mm as drawn, with 0.1 mm room. A 30 mm strip fits only by growing outward.
  - Parts to change: LimbClamp ×4, LimbClampSpacer ×4, M4x12 ×8 (with their nuts and washers), the limb parts.
  - CylLimbRetainers ×4 and RearLimbHolders ×2 fit, but bear on only 22.4 / 22.3 of 30 mm.
  - Inward growth is blocked: riser at 0.1 mm, cam at 2.3–2.6 mm.

**Noticed, in my lane, not edited (read-only):**
1. `TopCylLimbRetainer-2` duplicates `BottomCylLimbRetainer-1`: identical transform, 100 % overlap. It is a stray 8.53 g in the pack's assembly mass.
2. The OutPlateV2 face holes at the nut and sear pivots are Ø3.0 on +Y and Ø2.5 on −Y. Latch zone, reported only.
3. Today's knob screw sits at the forward end of its Tensioner slot, 3.05 mm from the end wall.
4. `draw_force` with the CAD strings puts the full-draw axle 2.1 mm and 0.63° away from the CAD Load pose.

The CAD cable mesh is symmetric (±27.67 at the knob) while knob-2 is at −27.777.

## Acceptance
- **Read-only; pack first; CAD-02 cited if merged: PASS.**
  - SolidWorks was not opened.
  - No `*.SLDPRT/SLDASM/SLDDRW` under OneDrive PX2 is newer than 2026-11-30 07:05: `find /c/Users/gabri/OneDrive/PX2 \( -name "*.SLDPRT" -o -name "*.SLDASM" -o -name "*.SLDDRW" \) -newer <file touched to 2026-11-30 07:05>` prints nothing. PX2.SLDASM mtime is 2026-11-30 07:04.
  - All geometry is from `data/cad_exports/2026-11-30_v1`.
  - CAD-02 is not merged (`needs_audit` at 03:00). The snapshot says so (`cad02_snapshot`).
- **Request CAD-1796089052, regions per carrier: PASS.** For each of Tensioner, handles, body plates and between the limbs, both sides:
  - x/y ranges and polygons;
  - the bounding part;
  - the material thickness and z;
  - the holes within 5 mm.
  - The 0.100 mm knob asymmetry is kept: separate ±Y regions, knobs at +27.677 / −27.777.
  - Where: json `carriers`; doc §3. Command: `python data/cad_exports/tools/cad10/carriers.py`.
- **Free z band: PASS for the Load and Preload poses and the simulated stroke. Not checked at the CAD full-draw mechanism placement** (CAD-02 not merged), as the acceptance allows.
  - The band and everything named in the acceptance are in json `z_band` and doc §2: secondary track, limb faces 16.80/30.00 (STR's 4.3/42.5 are their centres), knob groove, primary string, bolt and rail.
  - What today's cable passes in Load and Preload: `passes.py`.
- **Three moved anchors: PASS.** For each anchor the doc §1 table and json `anchors` give:
  - inside or outside the envelope;
  - what is in the way;
  - the nearest feasible point;
  - what the cable crosses, over all 246 to 293 simulated states.
  - B(−165, −15) crosses the bolt path and the body at the same z, so it is reported not feasible.
  - Commands: `anchors.py`, `anchors2.py`, `search165.py`.
- **Limb width room: PASS.** Doc §4 and json `limb_width` give:
  - the width each holder accepts as drawn, and the part that limits it;
  - the list of parts that change for a 30 mm strip.
  - Commands: `limbw.py`, `contact.py`.
- **Provenance; every value with its source; pytest green: PASS.**
  - Each value carries its source mesh or section, or the pack file.
  - Sim poses are labelled `simulated`; post size and edge rule `assumed`.
  - pytest exit 0.

## Assumptions
- **Post.** Today's CableKnob: flange R 7.5, CAD. Keep-out R 8.0 = 7.5 + 0.5 clearance, `assumed`. Groove at z 19.99 as today's, `assumed` for moved posts.
- **New hole on the Tensioner ear.** M6 clearance R 3.2 + 3.0 mm wall to the edge, `assumed`.
- **Post height band.** z 18.25–23.0, above the ear top face at 18.00. Static parts sectioned every 0.25 mm.
- **Moving parts.**
  - The CAD Load meshes of the cam and the tip clamp stack are re-posed on the `draw_force` path, `simulated`.
  - Every third state is used for the sweeps; every state for the cable checks.
  - The CAD-strings sim is 2.1 mm off the CAD Load pose. Margins under that are flagged in the doc.
- **Limb sweep.** The sim limb centreline plus a 45 mm rigid extension along the tip tangent, ±2.5 mm.
- **Bolt path.** No bolt part exists in the CAD. Taken as the strip |y| ≤ 3.40 (BoltGuide width) from the string at the nut (x −185.14) forward.
- **STR-02 picks.** Post, Lp half and Ls copied from `docs/strings/map.md` §5 on branch task/STR-02 (c76c4d3). The brace x reproduces STR's (−58.88 against −58.9 for max fill).

## Alternatives considered
- **Moving parts: CAD poses only, interpolation, or sim poses.** CAD poses only see two states. Linear interpolation of the cam path would be invented. I re-posed the meshes on the twin's own `draw_force` path for each pick, so each anchor is checked against its own cam path.
- **Nearest feasible point for B(−165, −15): geometric nearest, or nearest with a clean cable.** The geometric nearest is B(−165, −20.5) on the −Y side, and its cable still crosses the body. I report both and recommend B(−165, +22.5).

## What I did not do or check
- **Carriage and lever at the CAD full-draw placement** (CAD-02 not merged). A body-plate bracket must also clear the lever plates: at y 4.5–16.9 they sit outboard of the OutPlate (stowed z ≤ 11.0), and their sweep was not checked.
- **Bracket design, strength and stiffness.** Not done. Cable force at full draw is 355–429 N across the picks, 412 N today (E 40, STR-02, `simulated`).
- **The cam path at a nearest feasible point.** The cable was checked on the pick's cam path with a recomputed tangent. A real re-solve with that post (STR) would move the path slightly.
- **Today's 0.1 mm knob asymmetry in the sim.** Not reflected: the sim models the +Y side and mirrors it.
- **The STR-02 anchors at 0.77 % (B(−165, 37.5)).** Not asked and not checked.
- **Primary-string sweep against a bracket above the post.** Given as a sweep polygon only (json via the figure tools), not as a numbered clearance.
- **The Tensioner slot shape** was read from mesh sections (about 11.1 × 6.3 mm, oblique), not from the feature.

## For the next lane
- **STR-03.**
  - Use only B(−115, 45) as drawn-envelope-feasible. It needs a new bracket from the OutPlateV2 face.
  - B(−165, −15) is not feasible. Re-solve at B(−165, +22.5) or further outboard if the max-energy direction is wanted.
  - The B(−95, …) anchors must move about 2.5–4.5 mm rearward to x ≈ −97.5 … −99.5. A post there sits between the limbs and needs a bracket in z 16.80–30.00.
  - Limb width above 25 mm needs the parts in doc §4.
- **CAD (later edit task).**
  - Remove the stray `TopCylLimbRetainer-2`.
  - Decide the Ø3.0 / Ø2.5 pivot holes (latch zone: after TRIG-10).
  - A 30 mm limb means a LimbClamp slot of 30, LimbClampSpacer, M4x16/18, and retainers +5 outward.
- **Everyone.** Snapshot keys are `z_band`, `carriers`, `anchors`, `limb_width`. Polygons are GeoJSON-like (`type`, `coordinates`) in B (x, y).
