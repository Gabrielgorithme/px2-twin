# TWIN-UI4-C: motion in the main 3D view (Gabriel 12-05)

The workstation's main 3D view (page A, `/web/3d/ws_v/a/index.html?build=p2_pick`, mesh set `px2_2026-12-04`) now moves
two parts it used to leave still:

1. **The trigger** turns through the cycle with the **same payload channel the trigger section draws**
   (`samples[i].poses.trigger.angle_deg`, held and blended exactly like every other part).
2. **HandleSwivel** swings rearward about its M4x30 pivot bolt to let the arm pass while cocking, by a **stated display
   rule** (no simulation models the swivel). The one arm/swivel clash the rule cannot avoid is reported with its pose.

Files: `animate.js` (display drivers: `driveBySimAngle`, `addRule`), `viewer.js` (wiring, tree marks, status line,
`PX2V.motion()`, `?selftest=motion`), `checks/swivel_clearance.py` (the rule and the clash check),
`twin/swivel_rule_px2_2026-12-04.json` (its output, read by the page), `checks/ui4c_shots.py` (screenshots),
`test_motion.py`. No sim, server, material, string-drawing or `ws/` file was edited. `a.js` needed no change: page A
loads `viewer.js`, so the motion reaches it unchanged.

## 1. Trigger (sim angle on the CAD body)

- The 2026-12-04 part map leaves the trigger static (`animated: false`, TWIN-13 section 4): the CAD halves and the
  sim's trigger profile differ by up to 1.57 mm outside the latch zone. That stays true. The page now turns the
  **CAD body** about the contract pivot (TriggerPivotPin#3, x −215.89, z 6.0) by the **simulated angle**, with the
  CAD body drawn as exported at **0°** (the latched rest angle, where TWIN-13 measured the latch zone x > −205 within
  0.48 mm of the sim outline).
- Marked everywhere: tree mark **"sim angle"** (tooltip: angle simulated, outline the CAD's, the 1.57 mm), status
  line "sim angle on the CAD body: trigger". The finger arrow now rides the turned blade.
- Values at the named samples (simulated, p2_pick, 250 gr, EA 300 kN), 3D = section = payload in every case:

  | Shot | Sample | Phase | Trigger angle (deg) |
  |---|---|---|---|
  | Safe (cocked, before the pull) | 187 | stow.tilt | 0.000 (held) |
  | Fire (the break) | 207 | release.release | −3.688 |
  | Release (follow-through) | 215 | release.release | −15.265 |

  Over the whole cycle the trigger is at −15.5° while the nut is open (cocking) and returns to 0° when the latch
  closes (latch phase), as the sim says.
- Screenshots (`docs/twin_ui/ui4_c/`, Trigger cut-away camera, section beside it): `after_trigger_safe.png`,
  `after_trigger_fire.png`, `after_trigger_release.png`; the `before_` set shows the static trigger.

## 2. HandleSwivel (display rule, not a sim)

- **Pivot:** M4x30#5 axis, x −304.70, z −36.90 (mesh, matches `core/targets.py`). The CAD mates it with
  Concentric29 + Coincident159: a free hinge, no limit mate (`data/cad_exports/tools/build_cad01.py`). So no sim and no
  CAD datum gives its angle: **its motion is a display rule**, marked "display rule" in the tree and "HandleSwivel by
  display rule (not a sim)" in the status line.
- **Travel (measured on the CAD export):** free from **+44.5°** (forward) to **−86.0°** (rearward), where it comes
  within 0.5 mm of TopHandle#1 (0.5 mm assumed stop margin). Rearward = negative about axis_B (0, −1, 0).
- **Rule:** ψ(α) = the smallest rearward turn that keeps the arm (lever nodes: PlateArm, PlateArm_ M, ArmSpacer,
  M3x25 ×2) **≥ 2.0 mm** (assumed display margin) clear of HandleSwivel at lever angle α; monotone in α (it swings back
  on the way out); never past −86°. Where no turn gives 2 mm (α below −137.0°) it takes the turn with the least
  interference. Driver: the drawn lever angle `poses.lever.angle_deg`, the channel that moves the arm itself. Table
  every 0.5° of lever angle in `twin/swivel_rule_px2_2026-12-04.json`, interpolated by the page.
- **What it does on p2_pick (lever geometry measured from CAD, lever angles simulated):** the swivel stays put until
  the lever passes −113.5°; at −125.9° it is at −25.1°, at −135.2° at −60.7°, at the rear stop (−139.69°) at −85.7°.
  The arm keeps 2.0 mm at every table point down to −137.0° (1.86 mm at sample −137.15°, between two table points).
  The midarm keeps ≥ 5.2 mm from the swivel at every sample.
- **Left static (as before this task), the arm would cut the swivel from about lever −115° on, 3000 mm³ at the rear stop.**

### Arm / swivel collision in the export (reported, CAD not edited)

- **The arm plates cut the HandleSwivel boss around its pivot bolt from lever −138.55° to the rear stop −139.69°
  (sim), about 60 mm³ at the rear stop (58 mm³ at 0.5 mm slabs, 62 at 0.1 mm), whatever the swivel angle.**
  Where: both plates, |y| 7.5–10.6 mm, centroid x −300.8, z −41.6, about 6.2 mm from the bolt axis (the bolt itself
  keeps 1.9 mm). Turning the swivel cannot clear it (the boss is round about the bolt); best case at the −86° stop.
  Samples: 118 (−138.68°, 1.6 mm³), 119 (−139.21°, 22.8), 120 (−139.69°, 57.7), 121 (−139.04°, 13.5), all latch
  phase. The status line shows "CAD clash … from lever −138.55°" at those samples.
- Context: this is the obstacle the 140° crank cap was set against ("from about 141.5° it hits the HandleSwivel pivot
  bolt", CAD_CHANGES 11-29). In today's export the swivel's boss, outside the bolt, is reached 1.1° before the rear stop.
- Same method, as a sanity check against the 11-29 SolidWorks record: the arm meets HandleLeft/Right from about
  −135° (record: 134.5°) and cuts 58 / 49 mm³ at −139.69° (record: 39 mm³ each, on the 11-29 geometry).
- Screenshots (Side camera): `after_swivel_lever_-95.png`, `_-125`, `_-135`, `after_swivel_rear_stop.png`; the
  `before_` set shows the swivel still inside the grip with the arm through it.

## Sensitivity
- Display margin 2.0 mm (assumed): moves ψ by a few degrees only; it does not move the clash onset (the boss is
  round about the bolt). Stop margin 0.5 mm: −86.0° vs −86.5°, rear-stop clash 57.7 vs 56.5 mm³. Slab size: 58 → 62
  mm³ from 0.5 to 0.1 mm. Negligible, checked. The margin that matters is lever angle: onset −138.55° vs rear stop
  −139.69°, 1.14° (simulated rear-stop angle; it moves with the build's rear-stop geometry).

## How to repeat
- Rule and report: `python px2_twin/web/3d/checks/swivel_clearance.py --url http://127.0.0.1:8795 --out audit_out/swivel_clearance.json`
  (about 1 min; trimesh + shapely; rewrites the rule JSON).
- Screenshots (PowerShell, server up): `python px2_twin/web/3d/checks/ui4c_shots.py --url http://127.0.0.1:8795 --prefix after`.
  Browser closed by `browser_life.Headless`; `leftovers("px2u4c_")` → none. No video.

## Tests (PowerShell)
- `px2_twin/web/3d/test_motion.py` (2 tests): the rule file is a stated display rule, monotone, inside the travel,
  margin kept where claimed, clash only past the onset; headless `?selftest=motion` on page A: trigger 3D angle =
  payload at all 241 samples (max diff 1.8e-15°) and = the trigger section at Safe, Fire, release; pivots fixed; swivel
  = rule of the drawn lever angle, monotone, within [−86, 0]; clash reported at the rear stop and not at Safe; marks
  "sim angle" / "display rule"; no console error.

## Decisions
- **Trigger: turn the CAD body by the sim angle, reference 0°, instead of leaving it static or re-fitting it.**
  - Alternatives: (a) keep it static (fails the acceptance); (b) flip `animated: true` in the part map with its
    best-fit reference 1.64° (the map is TWIN-13's audited output and its decision 4 stands: the outline differs);
    (c) draw the sim outline in 3D (a second trigger drawing, not the CAD part).
  - Why: the angle is exactly the section's channel, nothing in the map or the sims changes, and the 0° reference puts
    the CAD body where SolidWorks drew it at the latched rest pose, where the latch zone matches the sim to 0.48 mm.
    The 1.64° best fit would tilt the as-drawn trigger to split a finger/rear-body difference. Marked "sim angle".
- **Viewer `?selftest=anim`, check `na_marked`:** a part the map lists as not animated must carry the mark "not
  animated", **or "sim angle" when it is turned by its sim angle on purpose** (the trigger, by this task's
  acceptance). Nothing else in that self-test changed: the trigger is still not counted as a rigid part, so its
  feature and jump checks are not applied to it, and `rigid_parts ≥ 10` stays false on p2_pick as TWIN-13 reported.
- **HandleSwivel: the smallest turn that keeps 2 mm, from a CAD-measured table, driven by the drawn lever angle.**
  - Alternatives: fold it fully back as soon as cocking starts; a fixed linear map lever → swivel.
  - Why: no data says when Gabriel swings it, so the least motion that clears the arm disturbs the picture least and
    shows exactly when the swivel has to move (from lever −113.5°). A linear map would either cut the arm or swing it
    early. The 2 mm margin and the 0.5 mm stop margin are display choices, labelled assumed in the file.
- **Margin lost past −137.0°: take the least-interference turn rather than freeze.** Freezing at the last 2 mm angle would
  draw 128 mm³ of overlap at the rear stop instead of 58. Either way the clash is reported and is not hidden.
- **Section-based clash check (Y slabs) instead of 3D mesh booleans.** Every motion here is a rotation about a
  Y-parallel axis, so sections are exact up to the slab size. The STEP tessellation is not watertight, so booleans
  would be unreliable. Validated against the 11-29 SolidWorks handle-clash onset (135° vs 134.5°).
