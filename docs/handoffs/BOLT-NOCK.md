# BOLT-NOCK handoff (2026-12-11, one session)

**Verdict: done.** The nock tab of all three bolts now has the R1.5 × 0.35 cross groove (NOCK-CHK option b) in CAD
and in the twin. The twin's fletch is the CAD's (0.749 g against 0.750 g). Rods are re-netted to 183.0 / 193.3 / 179.0 mm
in both, so the complete bolts are 154.0 / 250.0 / 400.1 gr. The drawn bolt sits on the CAD Load pose (0.0000 mm off;
vane trailing edge 2.133 mm ahead of the BoltHoldArm, as in the CAD). Speeds move by 0.01 m/s or less. The NutV2 was
not touched. Its gap to the bolt at the latch is 0.1434 mm, unchanged.

## 1. CAD (SolidWorks, `OneDrive\PX2\Components\Bolt_B250.SLDPRT`, saved; backup by the orchestrator)

- `NockGrooveSketch` on the Front Plane (part YZ): circle R1.5, centre 1.15 behind and 0.45 below the origin (tang
  rear face apex on the axis). Fully defined by three design dimensions: Ø3, 1.15, 0.45. `Cut-NockGroove`: through
  all, both directions (along frame B y). It is one feature, so it is in all configurations.
- Groove volume −0.494 mm³ (twin's integral 0.493). Zero rebuild errors; all four sketches fully defined.
- `D3@RodProfileSketch` per configuration (body box checked): B154 180.7 → **183.0**, B250 191.9 → **193.3**,
  B400 178.1 → **179.0**.

| config | material (SW) | volume mm³ | rod g (SW) | twin rod g | complete with CAD fletch 0.750 g |
|---|---|---|---|---|---|
| B154 | 7075-T6 | 3285.691 | 9.2328 | 9.2328 | 9.983 g = 154.06 gr |
| B250 | Ti-6Al-4V STA (4.4288) | 3487.930 | 15.4473 | 15.4515 (4.43) | 16.197 g = 249.96 gr |
| B400 | AISI 1045 | 3207.151 | 25.1761 | 25.1761 | 25.926 g = 400.10 gr |

Gaps in PX2 Load (Bolt_B250-1, configuration B250, IMeasure minimum distance; "before" = BOLT-VANES session 2):

| against | before | after | reading |
|---|---|---|---|
| NutV2 (claws and slot) | 0.143 | **0.1434** | unchanged: the groove only removes material |
| LoadPrimaryString_ext | 0.539 | 0.6468 | the groove opens the rear face |
| MidPlateV2 ×2 | 1.866 | 1.8656 | unchanged |
| FrontLock | 2.094 | 1.7544 | the tip is 1.4 mm further forward (D3 +1.4) |
| Tensioner | 20.9 | 20.9157 | |
| BoltHoldArm (volume) | 1.278 mm³ | 1.2781 mm³ | BOLT-G's designed hold-down (BOLT-VANES D11) |
| BoltGuide (volume) | 0 | 0 | rests on it |

- STEP: `OneDrive\PX2\STEP\Bolt_B250.step` (B250), `Bolt_B250_B154.step`, `Bolt_B250_B400.step`.
- Snapshot: `data/cad_snapshots/2026-12-11_BOLT-NOCK_bolt_groove.json`. It is classified in `classification.json` as
  "not read yet" (the design file carries the numbers by hand), the same way BOLT-VANES did it.
- PX2.SLDASM was only rebuilt in memory. Nothing in it changed, so it was not saved.
- Print-and-machining sheet: `docs/cad/BOLT-VANES/print_and_glue.svg` (`print_sheet.py`) now has a rod machining
  block: the three lengths, the groove made with a Ø3 end mill across the flats, the edge breaks R0.2, and the check
  0.45 ± 0.1 below the axis. Also corrected on the sheet: the BoltGuide gap 1.66 → 1.72, the final BOLT-VANES value.

## 2. Twin

- `bolts_v1.json`: `tang.rear_groove` {r 1.5, depth 0.35, axis 0.45 below, edge break 0.2}, `vanes.saddle_flat_z_mm` 1.0,
  and the rod lengths 183.0 / 193.3 / 179.0. Everything is labelled assumed, with its source.
- `design.py`: `Bolt.groove_cut()` gives the groove's exact volume and centroid. It is the segment integral across
  the R1.25 round end, and the rod volume and CG take it out. `Vanes.saddle_volume()` gives the tube wall above the
  flat. The vane mass is now each vane's solid outside the saddle, so the overlap is counted once, as the CAD solid
  does (decision D2). The Barrowman fin area is still the full trapezoid from r 2.5.
  `Vanes.mesh_local()` draws the saddle ending on the flat (min z 1.000). New `Bolt.tang_end_mesh_local()`: the round
  rear end with the groove. New constant `BOLT_REST_DZ = 0.053`.
- Fletch: twin 555.4 mm³ PLA = 0.6887 g + 0.06 CA = **0.7487 g**. CAD 556.1 mm³ = 0.690 + 0.06 = 0.750 g, Δ 0.0013 g.
- `sim.py` (1.2.0): `BoltOutput.tang_end` (the groove mesh) and `display_pose`. `service.py` passes both through
  run_info. `shot.js buildBolt` draws `tang_end` in place of the plain cylinder. `updateBolt` puts the drawn origin
  STRING_R (1.5) ahead of the payload's bolt origin (the string centre) on the rest line
  z = 23.5543 + 0.003043 x + 2.5 + 0.053, pitched 0.1743° with it.
- Pose check by numbers: `docs/cad/BOLT-VANES/vane_tips.py` applies the pose exactly as `updateBolt` does
  (→ `vane_tips.txt`). At the latch, for all three bolts: drawn rear face (−181.635, 0, 25.5546), which is the CAD Load
  pose to 0.0000 mm. Top-vane trailing tip at x −152.667 (CAD −152.667, Δ −0.0001), **2.133** ahead of the BoltHoldArm
  front (CAD 2.133; BOLT-WING's 2.17 is the unpitched value).
- Static margin (assumed, Barrowman): B154 5.15 → 5.43 cal, B250 6.31 → 6.49, B400 5.47 → 5.58 (14.8 / 16.8 / 15.6 % L).
  With body lift: 4.29 / 5.11 / 4.53 cal. The lighter fletch and the longer rod move the CG forward. The WARN check is
  unchanged: it passes at 5.43 cal, margin 3.43 cal to its 2 cal line.

### Speeds before / after

These are the bolt sim's own launch rows: frozen preset, STR-11 build energy 19.567 J, simulated on assumed masses.
The twin's timeline runs on the slider's 154 / 250 / 400 gr, so it does not change at all.

| bolt | before: L mm / g / gr / v m/s | after: L mm / g / gr / v m/s | Δv m/s |
|---|---|---|---|
| B154 | 180.7 / 9.9785 / 153.99 / 57.570 | 183.0 / 9.9815 / 154.04 / 57.563 | −0.006 |
| B250 | 191.9 / 16.2032 / 250.05 / 47.345 | 193.3 / 16.2002 / 250.01 / 47.348 | +0.004 |
| B400 | 178.1 / 25.9125 / 399.89 / 38.168 | 179.0 / 25.9249 / 400.08 / 38.159 | −0.009 |

"Before" is the old rod plus the old 0.8712 g fletch. Script: `scratch/speeds.py` (not committed; it is reproduced
by the table's inputs).

### BOLT-G line

`docs/cad/BOLT-G_design.md` now has the correction. The fitted floor line z 23.5543 + 0.003043 x is 0.053 low at the
front of zone A, so the rest line is z 23.6073 + 0.003043 x + 2.5. The twin draws the bolt on that rest line.

## Tests

`python -m pytest tests/test_line_endings.py px2_twin/sims/bolt/test_sim.py tests/test_drift_classification.py`: 42
passed. `px2_twin/web/3d/test_shot.py` was started too and stopped at the 10 min limit while warming the cold
`p2_pick` build (the bolt sim's version bump invalidates its cache), before any assertion ran: left to the merge suite. New: `test_nock_groove_and_cad_saddle`, which checks the groove volume against SolidWorks' 0.494, the rod masses
against the SW reads, the fletch solid against 556.1 mm³, the drawn saddle flat at z 1.0, and the drawn groove 0.35 deep
at z −0.45. Edited, as the acceptance requires, in `test_vanes_match_bolt_wing` and `test_static_margin_warns`:

- the pinned 0.871 g fletch became the CAD's 0.750 ± 0.02 g;
- the pinned BOLT-WING rod lengths and margins became the re-netted ones (±0.05 cal as before);
- `vane_mass_g > 0.8` became `> 0.7`.

Added: complete mass within 0.5 % of 154 / 250 / 400 gr, and a margin never below BOLT-WING's table. No check
threshold changed.

Merge rework (12-12): the first merge failed because the browser tests in shard 3 hit `TimeoutError: p2_sized did not warm`
(`headless_dump.wait_build`, 600 s). A cold build of `p2_sized` (fresh `PX2_TWIN_CACHE_DIR`, `TwinService.warm`, then
`run_info`), with this branch and with main run side by side on the loaded PC (CPU 100 %): branch 1098.1 s, main
1099.3 s (measured). Neither raised an error, and the branch's `run_info` answers with `display_pose`. So the code does not
fail: any code change resets the build cache (`cache_key` holds the code fingerprint and the sim versions), and a cold
build on the loaded PC takes longer than the 600 s warm limit. No test or timeout changed; the warm-up at merge is for the
harness to handle (coordinator told).

## Decisions

- **D1: rod lengths 183.0 / 193.3 / 179.0, rounded to 0.1 mm** (`length_for_mass` gives 182.955 / 193.294 / 178.966).
  Alternative: 0.01 mm lengths. Why: the sheet machines to ±0.2; the complete masses are within 0.03 % of target in the
  twin and 0.04 % in CAD.
- **D2: the twin's vane mass counts each vane outside the saddle only** (root chord at r 3.15 on the same leading-edge
  line), not the full trapezoid from r 2.5. Alternatives: keep BOLT-WING's count and only flatten the saddle, which
  gives 0.816 g, 0.066 g over the CAD and outside the 0.02 g acceptance. Why: the CAD solid fuses vane and saddle, so
  the overlap exists once. With this count the twin is 0.0013 g from the CAD. Barrowman's aerodynamic fin area is not
  a mass and stays from r 2.5.
- **D3: the display pose is a drawing transform carried by the bolt sim** (`display_pose`), not a change of the
  payload's bolt origin. Alternatives: move `origin_B` in `cycle_adapters` (the shot pose and the TWIN-SMOOTH rail).
  Why: the payload's bolt origin is the string centre by contract (`test_motion` holds `origin_B[0] == bolt_x_B`, and
  the smooth layer blends it with the string point). Changing it would redefine a tested quantity. The drawing offset
  puts the drawn bolt on the CAD pose and leaves the cycle contract alone.
- **D4: the +0.053 correction is applied to the drawn bolt and to the BOLT-G line record, not to BAL-08's nock
  checks.** On the corrected line these would read: groove-floor clearance 0.279 → 0.332, string on tang
  0.972 → 1.025, spring-gap WARN 0.676 → 0.623, latch string offset below the axis 0.574 → 0.627 mm. Alternatives:
  move the sim's axis line too. That flips the "2 mm tang fails" case of `test_checks_can_fail`, breaks the
  `< 0.6` bound of `test_plugin_frozen`, and needs BAL-08's pitching-moment CSV and table (bolt.md section 3)
  regenerated, which are three test or record edits the acceptance does not name. Why: the two PASS margins are
  conservative on the fitted line. The spring-gap WARN is a finding about the removed BoltSpring, not a limit. The
  latch offset is 9 % larger on the CAD line, but the largest moment is over the guide, where raising the bolt
  *reduces* the offset. Gabriel or a BAL task can move the checks onto the rest line with one line in `sim.py`
  (`+ BOLT_REST_DZ`).
- **D5: the R0.2 groove edge breaks are a sheet instruction, not CAD fillets.** Alternatives: model them. Why: the
  existing tang's 0.2 edge break is not modelled in the CAD either. A 0.2 fillet where a cylinder cuts the R1.25 round
  end is fragile in SolidWorks, and it changes the mass by micrograms.
- **D6: three STEP files**, one per configuration (`Bolt_B250.step` stays B250, as before). Why: the shop needs all
  three lengths.

## Next steps

None for this task. The bench check of the groove (NOCK-CHK section 5: wiped band on the groove, 400 → 250 → 154 gr)
is Gabriel's.
