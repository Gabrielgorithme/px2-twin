# LeftCam edit: the raised floor, the floor drop and the hub blend (final shape, trial 13)

Add these after `Fillet_PostRoots`, in this order. Sketches go on **Top Plane** (part z 0, +z = string side)
unless stated. Coordinates are part (x, y, z) in mm. Trial 13 was built this way on a copy of your LeftCam
(`scratch/sw/LeftCam_TRIAL13_s14.SLDPRT` in the FE-1212 worktree; your files were not opened) and rebuilt to the
check values below. Every sketch ends fully defined.

**Check at the end:** one body, **6240.38 mm³, 17.535 g** (7075, 2810 kg/m³), Izz about the axle 6568.7 g·mm².
Today's part: 6227.28 mm³.

**A step went wrong if:** a feature shows a red or yellow mark, a fillet asks for more or fewer edges than
listed, or the volume after the step is not the one given (± 0.01 mm³).

---

### 1. Sketch `Sketch_FloorCorner` (Top Plane), one closed outline
- Arc **R7.6** about the origin from (0, 7.6) to (−3.332, 6.831).
- Line from (−3.332, 6.831) to (−5.962, 12.224): radial, length 6.
- Line to (−1.092, 17.349), on the lobe wall.
- Line along the lobe wall to (−1.210, 17.053).
- Arc **R0.75**, centre (−0.513, 16.775), to (−1.263, 16.799): the pocket corner on the window side.
- Line to (−1.284, 16.138), where the R4.5 arc starts. It meets the lobe wall at 20°.
- Arc **R4.5**, centre (3.214034, 15.996704), to (0.434, 12.458). Tangent to the line before it.
- Line, tangent to the arc, to (1.899, 11.307) on Boss-Extrude2's straight edge (45° to it).
- Line along that edge to (0.969, 11.195).
- Arc **R1.1**, centre (1.100, 10.103), to (0, 10.103). Tangent to both lines.
- Line down the y axis to (0, 7.6).

### 2. Boss-Extrude `Boss_FloorCorner_z06`
- Sketch 1, blind **0.6 mm** toward +z, merge. Volume after: **6237.69 mm³**.

### 3. Plane `Plane_z04` (Top Plane + 0.4) and sketch `Sketch_FloorDrop` on it
- Rectangle (−1.039, 17.482), (−1.603, 16.070), (−0.674, 15.699), (−0.110, 17.110): 1.52 mm along the lobe wall
  (from 0.2 to 1.72 mm before the track start P0 (−0.964, 17.667)), 1.0 mm wide, on the window side.
- Cut-Extrude **`Cut_FloorDrop_z04`**: from the plane, **0.8 mm toward +z**. The floor there is now at z 0.4.
  Volume after: **6237.66 mm³**. Do this cut **before** the R0.5 round (step 4): after it, it leaves a
  zero-width strip of the round on the wall.

### 4. Fillet `Fillet_Floor_R05`, **R0.5**, 2 edges (floor top z 0.6 against the walls)
- Against the R4 boss wall (an arc): (−0.151, 7.599) → (−2.850, 12.953).
- Against the lobe wall: (−2.850, 12.953) → (−1.603, 16.070), up to the drop step.
- Volume after: **6238.19 mm³**.

### 5. Fillet `Fillet_WinCorner_R075`, **R0.75**, 1 edge
- The 0.1 mm tall vertical edge at (1.899, 11.307), z 0 → 0.1. Volume after: 6238.20 mm³.

### 6. Fillet `Fillet_FillUnder_R04`, **R0.4**, 3 edges (cable side, z 0)
- Line (0.969, 11.195) → (−0.099, 11.067); arc (−0.099, 11.067) → (−1.543, 11.396) (old R2.2 corner);
  line (0.969, 11.195) → (2.208, 11.344). Volume after: **6238.29 mm³**.

### 7. Hub blend under the floor (cable side)
- **Axis** `Axis_Hub` on the R11 hub cylinder.
- **Plane** `Plane_Blend` through that axis, at **74°** to the Right Plane. It contains the 106° radial line.
- **Sketch** `Sketch_HubBlend` on it, in r (from the axis) and depth below Top Plane:
  - centreline on the axis;
  - line at z 0 from r 10.95 to r **12.897**;
  - arc **R4** tangent to that line at r 12.897 (centre 4 mm below it), down to (r 11.111, z −0.421);
  - arc **R0.2**, tangent to the R4 arc, centre (r 11.2, z −0.6), down to (r 11.0, z −0.6);
  - line to r 10.95 at z −0.6, then up to the start.
- **Revolve** `Revolve_HubBlend_R4R02`: about the centreline, two directions, **22°** toward polar 128° and
  **17.5°** toward polar 88.5°, merge. Volume after: **6240.21 mm³**. Its start at 88.5° is a flat radial face:
  the ball's pass simply ends there, in a zone at about 107 MPa (a taper there was tried as trial 14 and raised
  the stress; see the FE-1212 handoff, session 15).
- **Sketch** `Sketch_BlendTrim` (Top Plane): the window outline, line (0.434, 12.458) → (1.399, 11.700), line
  to (5.464, 12.100) on the R4.5 circle, and the R4.5 arc (centre (3.214034, 15.996704)) back to (0.434, 12.458).
  **Cut** `Cut_BlendTrim` from it, through the blend (it trims less than 0.001 mm³ of blend out of the window).
  Volume after: 6240.21 mm³.

### 8. Fillets on the string side, all **R0.2**
- `Fillet_Steps_R02`, 4 edges at z 0.1: (1.899, 11.307) → (1.655, 11.499) (the foot of the plate tip);
  (1.899, 11.307) → (0.969, 11.195); the R1.1 arc (0.969, 11.195) → (0, 10.103); (0, 10.103) → (0, 8.076).
  Volume after: 6240.26 mm³.
- `Fillet_FloorDrop_R02`, 1 edge: drop floor (z 0.4) against the lobe wall, (−1.211, 17.050) → (−1.603, 16.070).
  Volume after: 6240.26 mm³.
- `Fillet_StepCorner_R02`, 3 edges: the step foot (−1.417, 15.996) → (−1.286, 15.943) at z 0.4, its arc up to
  (−1.603, 16.070, 0.6), and the vertical step/wall edge at (−1.603, 16.070), z 0.6 → 1.1.
  Volume after: 6240.27 mm³.

### 9. Blend run-out at the 128° end
- Planes `Plane_P128` and `Plane_P138` through `Axis_Hub`, at 22° and 32° from `Plane_Blend` (toward the higher
  polar angles). `Sketch_RunoutA_128` on `Plane_P128`: the R4 + R0.2 profile. `Sketch_RunoutA_138pt` on
  `Plane_P138`: one point at r 11.0, z 0.
- **Loft** `Loft_RunoutA_128_138` from the profile to the point, merge. Volume after: **6240.38 mm³**.

**How it is cut** (top setup from +z, bottom setup from −z):

| feature | tool, setup |
|---|---|
| floor top z 0.6 | flat end of any end mill, +z |
| window faces (R4.5 arc, the two tangent lines) | side of the r0.75 tool, +z; the R0.75 pocket corner is its plan radius |
| floor drop, z 0.4, and its R0.2 corners | r0.2 tool pocketing from +z |
| R0.5 floor round | r0.5 tool's corner along the walls, +z, stopping at the drop step |
| R0.75 window corner at (1.899, 11.307) | r0.75 tool's plan radius, −z |
| R0.4 under-fillet | 3D contour of the r0.2 ball, −z |
| R0.2 step rounds | r0.2 tool's corner, +z |
| hub blend R4 + R0.2, 88.5–138° | R4: 3D pass of the r0.5 or r0.75 ball, −z; it ends at 88.5° and lifts out of the material over 128–138° (the loft). R0.2: r0.2 tool's corner around the hub |

The blend stays inside the old ellipse's space (r 11–13, z 0 to −0.6), so the cable and the groove's T-cutter
are no closer than before. String clearance on the track floor: 1.032 mm (simulated geometry check, trial 13).

**Stress (simulated, 154 gr shot, 1404 N cable load, 7075-T6 Sy 503 MPa, converged on two meshes):** highest
**353 MPa (safety factor 1.43)**, in the R0.2 corner at the foot of the floor-drop step, where it meets the window
wall. The R4.5 corner reads 337 (1.49), the floor round 333 (1.51), the hub blend 325 (1.55). Target 1.3: met
everywhere.

**Edge check (geometry of the STEP, not a simulation):** no knife edge in the new window, floor-drop or blend
features. One thin tip is left from the earlier floor (it was there in trial 7 too): where the R0.5 floor round
ends at the floor's hub-side corner, (−0.02, 7.60), z 0.92–1.00, a 20–24° sliver about 0.08 mm long. It carries
about 115 MPa. The r0.5 tool's own end shape takes its place when it is cut; if your CAM shows a burr there,
deburr it by hand.
