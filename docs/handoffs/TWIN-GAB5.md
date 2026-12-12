# TWIN-GAB5: limb colours follow the load, tip at the CAD clamp, weak-point colours, one mesh control

Branch `run2/TWIN-GAB5`. Spec `run2/specs/TWIN-GAB5.md` (Gabriel's twin list of 12-12). Labels: limb strains and loads
are `simulated` (draw_force / shot_dynamics on p2_sized, FE-LIMB, LIMB-ROOT), material `assumed` (nominal), geometry
from the CAD GLB `px2_2026-12-12`; distances, counts and frame costs read in the page are `measured`.

## Plain summary
- **Limb colours now ramp with the real load.** At every sample the twin already carries its own limb strain
  (`limb_strain_pct`: draw_force's elastica while cocking, shot_dynamics' while shooting). The limb shows the solved state
  (brace, full draw, rear stop, shot) whose strain is nearest, scaled by the sample's strain over the state's. At brace
  the limbs sit at 0.156 % (u 0.20), half-way through the draw 0.448 % (u 0.58), latched 0.744 % (u 0.96), at the rear
  stop 0.771 % (u 0.99), and they fall back through the launch. Before, they showed full draw (u 0.98) from the first
  sample to the release.
- **The rear-stop samples** (15 of 352) had no limb strain in the twin; they now carry draw_force's solved over-travel
  strain (the limbs are still drawn at full draw there, as before).
- **Tip at the clamp:** see section 2 below.
- **Weak point** (new choice "FE scale: Margin | Weak point" under Colour in More): each part against its own maximum
  over the shown cycle, same 12-band rainbow, no dark red; the legend says it is not a margin; the selected part's panel
  gives its maximum (MPa, limbs % strain) and its margin. Margin stays the default.
- **Mesh:** one row Off / Auto / Black / White in place of "Mesh" (Off/On) plus "Mesh edges" (Auto/White/Black).

## 1. Limb colours follow the load

### Rule (`px2_twin/web/3d/limb_load.js`)
- Quantity: the bending fibre strain at the clamp (s = 0). The twin's scalar `limb_strain_pct` is exactly that
  (draw_force `strain_pct` and shot_dynamics `limb_strain_pct` are bending only); each solved state's key is the same
  quantity from its own solver: FE-LIMB `peak_bending_pct` (fe_limb_results.json, peak at s 0), LIMB-ROOT
  (|clamp.top| + |clamp.bot|) / 2 (loads.json). `test_limb_load.py` pins the keys to those files.
- Choice: nearest key among brace / full draw while loading (plus LIMB-ROOT's rear stop beside full draw for the root
  and tip), plus the shot state in the launch and after the shot. Scale = sample strain / key: a uniform (`uFeScale`) on
  the limb's own material and on each limb's own patch material (same shader program): no upload, no draw, no program.
- Root, tip and free length always show the same solved state (the patch state is the FE-LIMB case's `case_map` state,
  or LIMB-ROOT's rear stop when it is nearer than full draw).
- A chosen case (case selector) or the baked view keeps the old behaviour (that case at 1.0x).

### Check: colour value against the twin's own limb strain (p2_sized, 250 gr, the twin's default request, 352 samples)
`scratch/gab5_ramp.py` (the rule mirrored in Python on `SERVICE.timeline`), `scratch/gab5_table.py`. The painted clamp
value is key x scale, equal to the twin's strain by construction; the columns show what each part of the limb paints.

TABLE_RAMP

All 352 samples carry a limb strain now (337 before; the 15 rear-stop samples 112-126 had none). Phases: return / catch
0.1555 % (brace), draw 0.1555 -> 0.4895 %, latch 0.5095 -> 0.7714 % (rear stop), stow / trigger / release 0.7436 %,
launch 0.7460 -> 0.1670 %, after the shot 0.1555..0.2688 % (ring-down).

### Error of the rule against the solved states (`scratch/gab5_err.py`)
At a solved state the scale is 1 and the field is that state's solved field exactly (brace, full draw, rear stop, shot).
Between states the shape error is bounded by a neighbouring solved field scaled to the other's clamp strain:

TABLE_ERR

With the switch at the mid strain (0.47 %) the error at the switch is about half of the end-to-end figures: beam free
length about 0.03 points (3.8 %), root tension face about 1 %, root compression face under the crown up to about 0.06
points (the crown's contact preload does not scale with the load: brace -0.236 % vs full-draw-shaped -0.18 %), tip
about 2 %. One colour band is 0.065 points (0.78 % / 12): every error is under one band. Between full draw and rear
stop, and between brace and the shot: under 1 %.

### Finding: the solved brace states are not today's brace
FE-LIMB's and LIMB-ROOT's brace states have 0.196 % at the clamp (bending); the twin's p2_sized brace today is
0.1555 % (draw_force `strain_pct`; `strain_total_pct` 0.1562 %), and its rear stop 0.7714 % in the cycle (draw_force's
largest over-travel point 0.7847 % total). The rule paints the twin's own value (brace field x 0.794); re-solving
LIMB-ROOT's brace on today's p2_sized would remove that scaling (idea below).

### Parts whose field stays at one load (status `not_scalable`)
| Part | Case | Why | Done |
|---|---|---|---|
| 4 limbs (FE-LIMB) | latched / brace / shot / dry fire | large-deflection elastica | **follow the load now** (this task) |
| NutV2 | L2_latched_600N_mu030_D2 | nonlinear nut-dowel contact, solved at 600 N mu 0.30 | panel: one fixed load |
| RearLimbHolder #1/#2, RiserLeft, RiserRight | shot_154gr_E40, dry_fire_EA300_E40 | bending pair and butt push do not scale together | panel: one fixed load (event peaks, shown in the launch only) |
| LeftCam | dry_fire_EA300_b_plastic | elastic-plastic dry fire | panel: one fixed load (dry fire only) |
| EccentricBush | trigger_overtravel_45N_bush | no twin channel for the pull force | panel: one fixed load |
| Tensioner | dry_fire_2300N_ep_c_leg2 | elastic-plastic | panel: one fixed load |
| LimbClamp | shot_peak_154gr_E40_c_assembly | 3-body contact | panel: one fixed load |
None of the others has solved states at other loads to choose from, so they cannot follow the cycle the same way; their
panel status now ends with "the colour is for this one fixed load: it does not follow the cycle".

## 2. Tip field and mesh at the CAD clamp

SECTION2

## 3. Weak point
- `FEStressView.setColourMode("weak")` (PX2V `setFeColourMode`, More > "FE scale", URL `?fescale=weak`).
- Colour = the part's governing converged u at this sample / the part's highest over the whole shown cycle (every
  sample, the field and scale the view picks there; not-converged spots are not in `governing_peak`, and their mask
  stays). Computed once per payload from the payload and the scale samples already sent; a uniform per part (mode 1
  `uFeScale`, modes 2 / 3 `uFeInvAllow`): no request, upload or program per frame.
- The limbs' maximum includes their root and tip patches (`LimbRootView.cycleMaxU`), so the limb's red is its real
  weakest spot. A part with no load in the cycle is drawn neutral (its non-FE colour).
- Over-limit dark red is replaced by the top red in this mode (`uFeOver`). Legend and contour: "Weak point: each part's
  stress / its own maximum over this cycle. NOT a margin". The selected part's FE panel: "Weak point: ... maximum
  X MPa (limbs: X % strain), u, margin, at sample N".

WEAK_NUMBERS

## 4. Menu: before / after
| Before | After |
|---|---|
| Mesh: Off / On | Mesh: Off / Auto / Black / White (Auto = `data-mesh="on"`, the switch tests and the overlay checkbox use) |
| Mesh edges: Auto / White / Black (remembered) | merged into Mesh (Black / White remembered as before; Auto resets to the theme colour) |
| (none) | FE scale: Margin / Weak point (not remembered; Margin on every load) |
Other rows checked for the same pattern (a switch plus a dependent setting, or two controls for one thing): Theme,
Colour (already one choice of Effort / FE stress / Materials), Fade support artefacts, Smooth band edges, Legend-true
colours, Outlines: each is one independent on/off, none depends on another; left as they are. Nothing reachable before
is lost: mesh on in the theme colour (Auto), white, black, off; the URL `?meshedge=` and `?femesh=` still work;
`PX2V.setFeMesh` / `setFeMeshEdge` unchanged.

## Decisions
DECISIONS

## Tests
TESTS

## Ideas (not done)
- Re-solve FE-LIMB's and LIMB-ROOT's brace on today's p2_sized (0.1555 % at the clamp, not 0.196 %), so the brace
  colour needs no scaling.
- A true blend between brace and full draw (two states per vertex and a mix uniform) would remove the up-to-one-band
  root-crown error at mid draw; it needs a shader change (a new FE program, gated by the FE self-check's limit of 4).
