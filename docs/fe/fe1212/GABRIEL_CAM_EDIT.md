# LeftCam edit: 5 features (final shape, trial 7)

Add these after `Fillet_PostRoots`, in this order. Sketches go on **Top Plane** (part z 0, +z = string side).
Coordinates are part (x, y, z) in mm. This list was replayed on a fresh copy of your LeftCam and rebuilt to the
check values below.

**Check at the end:** one body, **6240.29 mm³, 17.535 g** (7075, 2810 kg/m³), Izz 6568.5 g·mm².
Today's part: 6227.28 mm³. MirrorLeftCam follows on rebuild: one body, 6240.28 mm³.

**A step went wrong if:** a feature shows a red or yellow mark, a fillet asks for more or fewer edges than
listed, or the volume after the step is not the one given.

---

### 1. Sketch `Sketch_FloorCorner` (Top Plane), one closed outline
- Line from (−3.332, 6.831) to (−5.962, 12.224): radial at 116°, length 6.
- Line to (−0.964, 17.667), the point where the R4.5 arc touches the lobe wall.
- Arc **R4.5**, centre (3.214034, 15.996704), to (3.750, 11.529). Tangent to the next line.
- Line to (0.969, 11.195), along the straight edge of Boss-Extrude2.
- Arc **R1.1**, centre (1.100, 10.103), to (0, 10.103). Tangent to both lines.
- Line down the y axis to (0, 7.6).
- Arc **R7.6** about the origin, back to the start.
- Dimensions: R7.6, R4.5, R1.1, the R4.5 centre at 15.996704 / 3.214034 from the origin, line 1 length 6.
  It is then fully defined.

### 2. Boss-Extrude `Boss_FloorCorner_z06`
- Sketch 1, blind **0.6 mm** toward +z, merge.
- Volume after: 6237.97 mm³.

### 3. Fillet `Fillet_Floor_R03`, **R0.3**, 5 edges
- Top of the new floor (z 0.6), against the lobe wall: (−2.850, 12.953) → (−0.964, 17.667).
- Top of the new floor (z 0.6), against the R4 boss wall (an arc): (−0.151, 7.599) → (−2.850, 12.953).
- Step bottom (z 0.1), along Boss-Extrude2's edge: (3.750, 11.529) → (0.969, 11.195).
- Step bottom (z 0.1), along the R1.1 arc: (0.969, 11.195) → (0, 10.103).
- Step bottom (z 0.1), the radial step: (0, 10.103) → (0, 8.076).
- Volume after: 6238.41 mm³.

### 4. Fillet `Fillet_FillUnder_R03`, **R0.3**, 2 edges, cable side (z 0, underside)
- Where the new boss's underside meets Boss-Extrude2's straight face: line (−0.099, 11.067) → (3.750, 11.529).
- Its neighbour on the old R2.2 corner: arc (−0.099, 11.067) → (−1.543, 11.396).
- Volume after: 6238.49 mm³.

### 5. Hub blend under the floor (cable side)
- **Axis** `Axis_Hub` on the R11 hub cylinder.
- **Plane** `Plane_Blend` through that axis, at **74°** to the Right Plane. It contains the 106° radial line.
- **Sketch** `Sketch_HubBlend` on it, in r (from the axis) and z:
  - centreline on the axis;
  - line at z 0 from r 10.95 to r **12.952**;
  - arc **R5** tangent to that line at r 12.952 (centre r 12.952, z −5.0), down to (r 11.195, z −0.319);
  - arc **R0.3**, tangent to the R5 arc, centre (r 11.3, z −0.6), down to (r 11.0, z −0.6). It meets the hub
    wall vertically, so the lip under it stays square;
  - line to r 10.95 at z −0.6, then up to the start.
  - Dimensions: R5, R0.3, R0.3 centre at r 11.3 and z 0.6 below the plane. It is then fully defined.
- **Revolve** `Revolve_HubBlend_R5R03`: about the centreline, mid-plane **44°** (polar 84–128°), merge.
  Volume after: 6240.30 mm³.
- **Cut** `Cut_BlendTrim`: circle **Ø9** at (3.214034, 15.996704) on Top Plane, cut blind **0.7 mm**. It trims
  0.013 mm³ of blend out of the window. Volume after: **6240.29 mm³**.

**How it is cut.** Everything in steps 3–5 uses the **r0.3 corner-radius end mill** you already use for the
other R0.3 rounds:
- the floor and step rounds from +z (string side);
- the under-fillet and the blend from −z (cable side).
The blend's **R0.3** end is the tool's own corner, run around the hub over 84–128°. The **R5** arc is a 3D
finishing pass with the same tool, in small z steps. A ball of Ø1 or less also works, but slower.

The blend stays inside the old ellipse's space (r 11–13, z 0 to −0.6), so the cable and the groove's T-cutter
are no closer than before.

**Stress (simulated, 154 gr shot, 1404 N cable load, 7075-T6 Sy 503 MPa, 3 meshes):** highest 357 MPa (safety
factor 1.41), on the R0.3 floor round. The blend's R0.3 end reads 352 (1.43). Target 1.3: met everywhere.
