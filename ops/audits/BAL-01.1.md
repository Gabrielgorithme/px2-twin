# Audit BAL-01 #1 — REWORK

Branch `task/BAL-01`, commit `d5babb4`, base `b14b578`, audited 2026-12-01 on the MSI by AUD-M. All commands below run from the repository root with the task's interpreter (`python` = `C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe`).

The masses and the virtual mass are right: I recomputed them from the CAD export with my own code and got the same numbers. The rework is for two things that are wrong around them: one input's source and sensitivity case contradict the CAD, and the override path can label a number `measured` that nobody measured. Both are small fixes.

## What it has to do (A.1, my words)

When the sear lets go, the string drives the bolt forward and everything attached to the string speeds up with it: the two cams (which turn on their axles and travel with the limb tips), the clamp blocks, pins and screws on each limb tip, the four limbs (each point at its own speed), the string and the two cables. The launch models need, for each of those, a mass or an inertia, where it sits, and how fast it moves per unit of bolt speed at every draw position. The kinetic energy the bow keeps for itself is ½ m_eq(draw) v²; the bolt gets what is left. Every mass must say where it comes from and whether it is `assumed`, `simulated` or `measured`. Nothing has been weighed, so nothing may be `measured`.

## Assumptions: mine vs the builder's

Derived from `HANDOFF.md` §2 and §3.1 and from the export pack `data/cad_exports/2026-11-30_v1` (masses, poses, meshes), before reading the builder's report.

| Item | Mine, from the primary sources | Builder | Difference |
|---|---|---|---|
| Plane and axes | Cams turn about +Z, limbs bend in XY, stacked in z (42.5 and 4.3). Cam and clamp z axes are ±Z in the Load transforms | same | none |
| Frames, units | B, mm, g, g·mm². Cam frame = LeftCam part frame (origin on the axle, x axis at 79.921°) | same | none |
| What moves | per side: cam, 23 tip parts (clamps, spacers, 6X25 pin, M4 and M3 hardware), 2 limbs, string, cable; plus the bolt. No other part within 70 mm of the axle belongs to the tip (checked on the export) | same | none |
| Cam | 19.1679 g, Izz about its CoM 7 596.7 g·mm², CoM (−2.394, 0.426) in the cam frame, 7 710.0 g·mm² about the axle | same | none |
| Tip rest | 43.8929 g, Izz about its CoM 2 710.8 g·mm² (k 7.859 mm), CoM (40.000, 2.576) in the tip frame at the CAD tip angle −25.00° | same | none |
| Limb section and density | 20 × 5 strip: 95.7 mm² (scaled), 94.6 to 100 depending on how it is ripped; 1.90 g/cm³ is a database value | same; the 94.6–100 band is listed but not run | see "Out of scope" 3 |
| **Limb at the tip** | The CAD limb runs 50.00 mm straight past the free-length end, but the clamp parts (LimbClamp ×2, ExtLimbClamp, LimbClampSpacer, both M4 screws) cover only **30.00 to 50.00 mm** of it. Nothing holds the first 30 mm. Grip length 20 mm | "limb length inside the tip clamp 50 mm", band 40–60, "the band covers where the clamp grip really starts" | **Finding 1** |
| Strings | Ø3, density unknown; CAD bodies are solid UHMWPE | 5 g/m, band 4.0–6.9 | none |
| Bolt | not in the CAD; 154 gr from the fix list, heavier one decided | same, with a sweep grid | none |
| Loads from upstream | kinematics taken live from `draw_force` on the frozen preset, not from a copied number | same | none |
| Provenance | every mass `assumed` (CAD volume × database density, as the export says); virtual masses `simulated` | same in the documents; the override path differs | **Finding 2** |

## Findings

| # | Finding | Numbers | Reproduce |
|---|---|---|---|
| 1 | **The "limb in the tip clamp" input contradicts the CAD, and its sensitivity case varies something else.** `moving_masses_v1.json` gives `limb_in_clamp_length` 50 mm with the source "50 straight inside the LimbClamp"; `masses.md` §2 says the CAD-01 mesh confirms it and that the 40–60 band "covers where the clamp grip really starts". In the CAD the clamp grips 20 mm. The cases "limb in clamp 40 / 60 mm" do not move the grip: they shorten or lengthen the limb itself by 10 mm past its end (`m_lc = n·λ·lclamp`), and the CAD limb ends at 50.00 mm. So the −4.2 / +4.8 % row, and the sentence in §4 that "how much limb rides rigidly with the tip" is one of the two inputs that still matter, are wrong. Modelled as the CAD has it (212 mm free, 20 mm rigid, axle offset (10, 7.76)), with the builder's own functions, the bow virtual mass moves by −0.1 %. The 50 mm straight length is a correct number; what it means and what it is sensitive to are mis-stated. | Clamp parts along the limb from the free-length end: 30.00 to 50.00 mm (all four clamp parts; M4 screws at 30.5–37.5 and 42.5–49.5); limb mesh ends at 50.00. m_eq at full draw 160.57 g as modelled, **160.40 g** with the CAD grip (limb_free 12.79 → 25.68, limb_clamped 25.87 → 12.76, tip_rest 77.38 → 77.40, cam 41.62 → 41.66); at 100 mm 74.13 → 74.19. Reported for the 40 / 60 mm cases: 153.75 / 168.34 g. | Script A below prints the extents. Script B prints the two m_eq values. |
| 2 | **An override with no provenance is labelled `measured`; an override of a derived item is dropped without a word.** `load_mass_model(..., overrides=...)` uses `d.get("provenance", "measured")` and `d.get("source", "override")` (`masses.py` lines 336–343). A what-if value passed without a label comes out as a measurement. And `cam_I_axle`, `tip_rest_mass`, `limb_free_mass_per_side`, `limb_clamped_mass_per_side`, `limb_area` are recomputed after the overrides, so a measured cam inertia (the obvious bench measurement for a cam) cannot be entered: the value is silently replaced. No test covers either case. No number in the committed documents is affected; this is the path "one measurement updates everything" will go through. | `cam_mass` overridden with `{"value": 22.0}` only → provenance `measured`, source `override`. `cam_I_axle` overridden with 9 999 g·mm², `measured` → model returns 8 849.2 g·mm², `assumed`. | `python -c "from px2_twin.core.cad_import import load_snapshot as S; from px2_twin.core.engine import load_preset as P; from px2_twin.sims.shot_energy.masses import load_mass_model as L; m=L(P('frozen_2026_11_29'),S(),overrides={'cam_mass':{'value':22.0},'cam_I_axle':{'value':9999.0,'provenance':'measured','source':'x'}}); print(m.items['cam_mass'].provenance, m.items['cam_mass'].source, m.items['cam_I_axle'].value, m.items['cam_I_axle'].provenance)"` → `measured override 8849.207462624563 assumed` |

What I would expect from the rework, without prescribing how:

1. Name and source the 50 mm for what it is (the straight limb past the free-length end in `draw_force`'s convention, of which the CAD clamps 30 to 50). Replace the 40 / 60 mm row by a case that moves the grip, or drop it with the −0.1 % stated. Correct the §4 conclusion: with the CAD in, the band is set by the tip assembly mass (±4.8 % for ±10 %), then the 7075 case and the limb density.
2. An override must state its provenance or be refused, and an override of a recomputed item must either take effect or raise. A test for each.

Script A (finding 1, clamp extents from the export pack):

```python
import json, math, struct, numpy as np
E = "data/cad_exports/2026-11-30_v1/"
tr = json.load(open(E + "transforms.json", encoding="utf-8"))["components"]
a = math.radians(-25.0); t = np.array([math.cos(a), math.sin(a)]); n = np.array([-t[1], t[0]])
tip = np.array([-69.259, 47.317]) - 40.0 * t - 7.76 * n          # free-length end of the limb, CAD Load pose
for name in ("A. Riser-1/25mm Limb-1", "A. Cam-1/LimbClamp-1", "A. Cam-1/LimbClamp-2", "A. Cam-1/ExtLimbClamp-1",
             "A. Cam-1/LimbClampSpacer-1", "A. Cam-1/M4x12-1", "A. Cam-1/M4x12-2"):
    c = tr[name]; b = open(E + c["mesh"], "rb").read(); k = struct.unpack("<I", b[80:84])[0]
    v = np.frombuffer(b[84:84 + k * 50], dtype=np.dtype([("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")]))["v"].reshape(-1, 3).astype(float)
    p = v @ np.array(c["Load"]["R_rowvec"]).reshape(3, 3) + np.array(c["Load"]["T_mm"])
    s = (p[:, :2] - tip) @ t
    print(f"{name:30s} along the limb from the free-length end: {s.min():8.2f} .. {s.max():6.2f} mm")
```

Script B (finding 1, effect on m_eq, builder's functions; save as a file and run with the repository root on `PYTHONPATH`):

```python
import numpy as np
from px2_twin.core.cad_import import load_snapshot
from px2_twin.core.engine import load_preset
from px2_twin.sims.draw_force.sim import SIM
from px2_twin.sims.shot_energy.masses import load_mass_model, virtual_mass
d = load_preset("frozen_2026_11_29"); cad0 = load_snapshot()
for free, grip in ((182.0, 50.0), (212.0, 20.0)):        # as modelled / as the CAD clamps
    cad = cad0.model_copy(update={"limb": cad0.limb.model_copy(update={"free_length_mm": free, "axle_offset_local": (222.0 - free, 7.76)})})
    out, _ = SIM.run(d, cad, {})
    mm = load_mass_model(d, cad, overrides={"limb_in_clamp_length": {"value": grip, "provenance": "assumed", "source": "audit"}})
    vm = virtual_mass(out, mm, d.limbs_strings.secondary_post_B, free, cad.hook_pin_y_B)
    print(free, grip, round(out.peak_hook_N, 1), round(out.peak_strain_pct, 3), round(vm.bow_total_g[-1], 2), round(float(np.interp(100, vm.draw_mm, vm.bow_total_g)), 2))
```

Output here: `182.0 50.0 517.0 1.0 160.57 74.13` and `212.0 20.0 514.8 0.996 160.4 74.19`.

## Checked and fine

- **Reproduction (C).** `python -m px2_twin.sims.shot_energy.masses frozen_2026_11_29 <csv> <json>` into scratch: the CSV and the resolved JSON are identical to the committed files, and every table in `masses.md` §2 to §4 matches the printed output.
- **Independent recomputation.** My own script (CAD groups summed with the parallel-axis rule, cubic-spline derivatives where the builder uses a least-squares quadratic, Simpson where the builder uses trapezoid). At full draw: limb_clamped 25.869 (builder 25.87), tip_rest 77.377 (77.38), cam 41.621 (41.62), limb_free 12.84 (12.79, 0.4 % apart on an 8 % term). Same agreement at 25, 50 and 100 mm.
- **Convergence (D).** The builder halved only the derivative stencil. I halved the `draw_force` step twice (0.5, 0.25, 0.125 mm) and doubled the elastica steps twice (60, 120, 240): rigid terms unchanged to 0.001 g, limb_free 12.838 / 12.808 / 12.808 g, total change 0.02 %, no drift in one direction.
- **Limiting cases.** Rayleigh cantilever 33/140 and the two string-span limits are in the tests and pass. Near brace the bow term falls to 0.49 g, as it must when the string length changes to second order.
- **CAD masses and arithmetic.** Cam 19.168 g, tip rest 43.893 g (24.147 g aluminium, 19.746 g steel: pin 5.428, M4 set 12.433, M3 1.885), mirror side 63.0607 g, physical moving mass 298 g, axle travel 64.3 mm, axle speed 0.941 per unit draw, cam rate 0.0213 rad/mm: all reproduced.
- **Frames (G).** Cam part frame against the snapshot Load pose: 0.0004 mm, 0.00002°. Tip angle −25.00° from LimbClamp-1 and from the limb mesh; axle offset (40.00, 7.75) recovered from the mesh. Inertia tensors are on B axes, so `[2][2]` is the plan-view term for the screws lying in the plane as well.
- **§5 launch remark.** My own 1-DOF integration on the committed m_eq gives 95.4 / 97.1 / 98.2 % and 61.46 m/s at 154 gr, as written. I get 8.2 ms, not 7.9 ms; the difference is how the last 2 mm to brace are extrapolated. The paragraph is labelled preliminary and has no generator in the repository; BAL-02 replaces it.
- **Gaming (F).** The diff adds 8 files and changes none. No test, threshold or check outside the new package is touched. The pinned values in the new tests are regression values with a 0.5 g tolerance, not limits.
- **Provenance (H) in the documents.** Every item of the resolved JSON is `assumed`; the virtual masses are called `simulated` on `assumed` masses; "validated" does not appear.
- **Lane and identity.** All files are in BAL's paths plus the task report. The three commits carry `px2-winder@users.noreply.github.com` as author and committer.
- **Tests.** `python -m pytest -q px2_twin/sims/shot_energy`: 12 passed. `python -m pytest -q`: 58 passed, exit 0.

## Not checked, and why

- **The right-hand side's own pose.** Masses compared (0.0001 g apart); kinematics taken as the mirror image, as the export pack itself advises.
- **Out-of-plane motion.** Plan view only, like `draw_force`. The cable track sits 4.2 mm below the string track, so the cam sees a small tilting moment; not modelled by anyone yet.
- **Dynamic limb shape.** The limb effective mass uses the static elastica at each draw. Whether the limbs keep that shape during an 8 ms launch is BAL-03's question; BAL-01 cannot answer it.
- **String model detail.** The wrapped part is carried at the tangent-point radius and the cable is fixed at the post centre. Strings are 1.8 % of m_eq, so I bounded the primary term (2.41 g against 2.20 g) and did not go further.
- **Real densities, materials, bearing.** Nothing is weighed. The cam and clamps are 6061 in the CAD; whether they are built in 7075 is not recorded. The builder says so and runs the case.
- **`draw_force` itself.** Audited as STR-01. I used it as given, apart from the step halving above.
- **SolidWorks.** Not opened. Everything came from the CAD-01 export pack, which passed its own audit.

## Out of scope (does not change the verdict)

1. **`draw_force` treats 50 mm of limb at the tip as rigid; the CAD clamps 20 mm.** With 212 mm free and the axle 10 mm past the grip, the frozen build gives 514.8 N, 0.996 % strain and 19.69 J against 517.0 N, 1.000 % and 19.76 J (`simulated`, E `assumed`, my scratch run, not audited). Small, because the limb carries little moment near the tip. Request filed to STR so that STR-10, which already reworks the limb root, takes the tip with it.
2. **Where the hand-set inputs live.** `moving_masses_v1.json` sits in the sim folder, not in the `CalibrationData` layer, and `overrides` is a function argument. Linking it to "one measurement updates everything" is CORE's work; finding 2 should be fixed before that link is made.
3. **Limb section.** A strip ripped on both edges is 100 mm², 4.5 % more than the 95.7 mm² used; by my arithmetic that is about +1.1 % on m_eq at full draw (limb terms 38.66 of 160.57 g). It is inside the density band, and it waits on Gabriel's answer to G-03.
4. **The mass lever the builder points at is real.** 19.7 g of steel per side on the limb tip, moving at 0.94 of bolt speed: the tip rest is 48 % of the bow's virtual mass. Worth a task once BAL-02 gives efficiency against tip mass.
