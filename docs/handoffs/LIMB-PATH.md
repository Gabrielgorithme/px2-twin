# LIMB-PATH: redraw both limbs' sweep path from the beam simulation (session 1, 12-17: stopped, SolidWorks hung)

## Plain summary

- **Nothing in the CAD was changed or saved.** At 02:16 a read-only script (listing the limb mates in A. Riser)
  printed its whole output, and then SolidWorks stopped answering. Its window has been "not responding" for more than
  30 min. It keeps using a little CPU, its working set was trimmed to 49 MB, and it has 4 GB private. DESIGN_LOCK
  section 6 says to stop at once in that case, so this session stops with `needs_human`. The SLDWORKS process
  (PID 38800, started 12-16 21:41) was not killed: the coordinator owns it.
  - Open in that session: PX2.SLDASM (read, nothing modified on purpose) and both limb parts (read-only).
  - Backup checked before any work: `C:\Users\gabri\OneDrive\PX2\_backups\PX2_backup_2026-12-17_LIMB-PATH_run2.zip`
    (orchestrator, 02:06). testzip OK, 227 files, both limb parts inside.
- **Done without SolidWorks: the drawable path.** STR-REPOSE's simulated centrelines (crown f_R300e + TPU, E37) are
  fitted with lines and tangent arcs (lines and arcs only, per DESIGN_LOCK section 6). The result is in the limb part's
  own Sketch1 coordinates, `data/limb_path/sketch1_fit.json` (script `docs/limb_path/fit_path.py`).
  - Load: 15 segments (line, 13 arcs, 20 mm line in the LimbClamp). Max distance to the simulated samples 0.010 mm.
    Tightest arc R 342.9 mm, which equals the simulation's tightest radius (c / strain = 2.5 / 0.729 %).
  - Preload: 15 segments, 0.010 mm. Tightest arc R 1540.8 mm (the simulation's tightest is 1512.4).
- **Finding that changes the CAD job: the simulated root does not lie on the holder flat.** The limb rocks on the front
  end of the RearLimbHolder flat (contact at s −41.6 Load, −42.5 Preload). Behind that point the butt lifts off the
  flat by **0.48 mm at full draw** and **0.18 mm at brace** (simulated). The first 16 mm of the path is therefore a
  straight line tilted 1.75° (Load) / 0.68° (Preload) from today's root line.
  - Today the limb is placed by two face mates to the holder, Coincident27/28 (Load) and Coincident15/16 (Preload):
    the butt end face and the flat root face.
  - With the simulated path, the root face is no longer one plane on the flat, and the butt face tilts. Kept as they
    are, those mates would turn the whole limb by about 1.7°, which moves the tip about 6.5 mm.
  - The limb's placement in B is already the simulation's frame: Sketch1 x = n, Sketch1 y = s + 58, the same as
    draw_force `root.py`'s (s, n). So the fix is to keep each limb exactly where it is: point both mates at the limb's
    reference planes instead of its faces (decision 2).
  - Only Limb-1 and Limb Preload-1 carry these mates in A. Riser; limbs 2–4 follow them.
- **Not done yet (next session):** the SolidWorks edit, the checks, the twin and the old/new table (Next steps below).

## Decisions

1. **Path fit: fixed knots and a global least-squares chain, not a greedy chain.**
   - What: a 16 mm line from the butt to the rear-holder contact, arcs of about 19.5 mm, and a 20 mm line in the
     LimbClamp. The start point, start angle and curvatures are solved together, with the curvature bounded by the
     simulation's tightest radius.
   - Alternatives:
     - a greedy tangent chain (tried first): it drifted to 0.07–0.25 mm and needed about 80 segments;
     - 12 mm arcs: 23 segments, the same 0.010 mm;
     - 30 mm arcs: 0.021 mm, R 346.8.
   - Why 20 mm: the fewest segments that stay at a fifth of the 0.05 mm tolerance, so the sketch stays readable.
2. **Keep each limb's placement and re-point its two holder mates to reference planes (planned, not applied).**
   - What: in A. Riser, Coincident27 / Coincident15 (the butt face) go to the limb's Right Plane (the plane y = 0 of
     Sketch1, where the butt sits within 0.005 mm). Coincident28 / Coincident16 (the root face on the holder flat)
     become a 2.5 mm distance from the holder flat to the limb's mid-plane (the plane through Sketch1's Line1, normal
     to the sketch).
   - Alternatives:
     - keep the face mates and anchor the drawn root on the flat: the tip and cam move about 6.5 mm, against the
       simulated pose;
     - draw the root straight on the flat: 0.48 mm off the simulation, against the 0.05 mm acceptance.
   - Cost: A. Riser.SLDASM gets saved as well as the two parts. The spec allows an assembly save that the rebuild
     needs, and Gabriel's 12-16 "Yes to both" already lets the assemblies change for the cam and string re-pose.
3. **The sweep profile (Sketch3) must start at the new path start.**
   - Today its centre is fixed at the origin, which is the old path start. The new start is at Sketch1
     (−0.480, 0.005) (Load) and (−0.183, 0.004) (Preload), with a tilted tangent.
   - Plan: a reference plane normal to the first line at its start point (Plane1), and Sketch3 moved onto it with its
     centre on the path start.
   - Alternative: leave the profile on the Right Plane. That skews the section by 1.75°, so the butt face is not
     square by about 0.15 mm across the thickness.

## Next steps (for the next session)

0. Confirm that SolidWorks answers (`sw_ping`) and that `dialogs()` is empty. If the hung session was restarted, the
   backup above still holds the live files (nothing was saved after it).
1. For each limb part (`25mm Limb.SLDPRT` ← fit `Load`, `25mm Limb Preload.SLDPRT` ← fit `Preload`):
   - run `inventory` and `fillet_record` first (Fillet1 sits on the sweep);
   - in Sketch1, keep construction Line1 (0,0)–(0,300); delete the drawn segments; draw the chain from
     `sketch1_fit.json` `segments` (`start`, `angle_start_deg`, `R_mm`, `len_mm`, `turn`);
   - give it tangent relations and these design-intent dimensions: the start point from the origin (x, y); the first
     line's angle to Line1 (90 − `angle_start_deg`); the line lengths; each arc's radius and arc length (CAD-TOUCH's
     style);
   - add Plane1 and Sketch3 (decision 3), then `sketch_audit`, `fillet_reapply`, `part_check` and `inventory_diff`;
   - check the path in B against `str_repose_poses.json` (≤ 0.05 mm), then `save_verified`.
2. A. Riser: re-point the four mates (decision 2), then rebuild Load and Preload. Each limb's Transform2 must stay
   (−0.965926, −0.258819, …, −342.458, 57.729, 45.0) for Limb-1. Run `nothing_moved` for everything except the cams
   and strings.
3. Re-pose the cams to STR-REPOSE: `AnglePreloadCam` 124.788°, `Angle1` 42.751°. Re-pose the string and cable parts in
   both configurations: Load moves 0.90 mm, which is over the 0.1 mm threshold. Paths are in `str_repose_poses.json`
   (`string_primary`, `cable`).
4. Interference: limb vs TPU pad must equal the simulated press (brace 0.85–0.87 mm, full draw 0.89–1.11 mm). Limb vs
   retainer crown must be 0. If it is not, stop and ask (spec step 3).
5. Twin: re-export the limbs (cad_sync), refresh the limb mesh, and remove the TEMPORARY re-centring in
   `tests/test_fe_limb.py::test_fields_on_all_four_limbs` (lines 144–153; go back to `place_on_centreline` on
   `twin_pose_centreline`).
   - Warning, simulated: STR-REPOSE's Load line sits up to **1.07 mm** off FE-LIMB's `twin_pose_centreline` (p2_pick
     rigid), at s 85–125. Mesh |eta| ≈ 1.07 + 2.5 = 3.57 mm, against the test's 3.5 mm bound. The raw check may fail
     by about 0.07 mm. Measure it on the new mesh before concluding anything. If it fails, the twin line (rigid
     p2_pick) and the CAD line (crown + TPU p2_sized) are different simulations, and that is a coordinator question:
     do not loosen the bound.
   - Also undo `LIMB_CROWN_OFFSET` in `px2_twin/web/3d/animate.js:170` if the new mesh clears the crown without it.
6. Old vs new table (STR-REPOSE `docs/str_repose/summary.json` already has the crown + TPU numbers against the rigid
   twin), and top-view pictures old / CAD-TOUCH / new.

## Files

- `docs/limb_path/fit_path.py`: the fit (about 2 min).
- `data/limb_path/sketch1_fit.json`: the segments per pose, deviations, radii and the frame.

## Tests

`tests/test_line_endings.py`: see the result block. No package code changed.
