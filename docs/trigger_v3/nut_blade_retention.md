# Nut catch blade: retention in both sliding directions (TRIG-03, review B3)

> **Superseded (2026-12-01):** audit TRIG-03.1 showed that the tip step fails R9b at the tip and has no real bearing flat. See `trig03_rework.md`. Kept as history.

2026-12-01, TRIG lane, Winder. Loads are `simulated` (2D latch twin, converged solver of TRIG-01, rigid parts,
Coulomb friction). Bond and bearing stresses are `assumed` hand calcs: their constants (adhesive moduli, bond line,
stiffness model) are not measured. Nothing here is validated.

![nut catch zone](trig03_nut_step.png)

## The problem

The hardened catch blade on the nut is 3.045 mm long (1.600 inboard of the latched contact, 1.445 outboard) and
6.6 mm wide, bonded in a 0.50 mm pocket. The pocket had a 7075 wall at its inboard end only; the generator ended the
blade 0.05 inside the R8 periphery with nothing beyond it. Friction drags the blade along its face whenever the nose
dowel slides on it under load.

Where the dowel slides (true runs, `r9c_runs.py`, contact point taken back into the nut frame; s = position along the
face from the design contact, + = outboard):

| μ | string | N_ns latched / peak held | creep: inward, then outward (mm) | s at break | release slide, outward |
|---|---|---|---|---|---|
| 0.05 | 517 N | 727.6 / 753.9 N | 0.0147 / 0.0028 | −0.0447 | 1.490 mm |
| 0.15 | 517 N | 753.1 / 780.4 N | 0.0146 / 0.0066 | −0.0407 | 1.486 mm |
| 0.30 | 517 N | 794.9 / 823.8 N | 0.0147 / 0.0179 | −0.0295 | 1.475 mm |
| 0.05 | 600 N | 844.5 / 874.9 N | 0.0148 / 0.0019 | −0.0456 | 1.491 mm |
| 0.15 | 600 N | 874.1 / 905.6 N | 0.0146 / 0.0057 | −0.0416 | 1.487 mm |
| 0.30 | 600 N | 922.6 / 956.0 N | 0.0146 / 0.0180 | −0.0293 | 1.475 mm |

During the creep the dowel slides inward first and then back outward, under the full load, at every μ. At release it
slides outward over the catch edge. The twin's frames stop at the break, so the release slide comes from kinematics:
the distance from the contact at the break to the catch edge. The load during that slide is bounded by the latched
load, because the nut cannot turn until the dowel clears the edge. Peak held N_ns is the first latched pull_away
frame. 600 N runs are true runs: the draw_force hook force is scaled at the `auto_test` call, as in the reviewer's
`not_modelled.py`. N_ns scales by 1.1607 at every μ, and the 600 N μ 0.30 latched load, 922.6 N, matches the review's
922.7 N.

So the blade is dragged both ways, with up to μ × N_ns = **286.8 N at 600 N, μ 0.30** (247.1 N at 517 N). Bond alone:
286.8 / 20.1 mm² = **14.27 MPa > 10** (review B3: 13.8 MPa with the latched 922.7 N).

## Why the wall cannot stand beyond the catch edge

After the break, the dowel rolls round the blade's outboard corner and onto the R8 periphery, where it rides while the
nut is open (`ns_periphery_span_deg`). Any 7075 outboard of the blade end therefore stands in the dowel's path.

- **End wall inside R8** (blade shortened by the wall thickness w): the catch edge moves inboard by w. The
  contact-to-edge distance drops from 1.445 to 1.445 − w, so R1 (≥ 1.0 after edge breaks) fails for any useful w:
  0.445 mm with w = 1.0. After the edge, the dowel also has to climb w onto the periphery, over a 7075 corner, while
  the nut can still be held through it.
- **Periphery R8 → R8 + w** with the notch w deeper (dowel centre radius and the whole sear and trigger layout
  unchanged): the periphery sector spans the sear pivot's direction. |S − N| = 11.415, boss R3.05, so R9 overlaps the
  sear boss by 0.635 mm at latch. Today's clearance is 0.365.
- **Moving the contact inboard** (deeper notch at R8) re-derives the sear pivot, which comes 1 mm closer to the nut.
  The boss then overlaps the periphery by about 0.5 mm, and the whole layout and every TRIG-01 number change. That is
  a redesign, not this task.

## The fix: a 7075 step under the blade tip

`ns_blade_end_step = {"len_mm": 1.0, "h_mm": 0.25}` (generator `trigger_v3.py`; off by default, so every released and
shipped geometry regenerates bit-identically, which is tested):

- The pocket floor steps up 0.25 over the last 1.0 mm of the blade. The blade has the matching rebate,
  0.25 deep × 1.0 long, ground across its back at the outboard end. The tip is 0.40 thick.
- The step's inboard face sits 0.445 mm outboard of the latched contact. It bears on the rebate shoulder, so 7075
  backs the blade in the outboard drag direction. The inboard drag still bears on the inboard pocket wall, which is
  full depth (0.50).
- All the new 7075 lies inside the old blade footprint, at least 0.40 below the blade face. Nothing stands in the
  dowel's path, and the catch edge, the face, R1 and the contact features are unchanged. The nut outline differs from
  the released one only by a 0.094 mm V where the tip's broken back corner meets the step, at the end face 0.40 below
  the face and outside any contact. Sear and trigger outlines and pivots are identical.
- Sim check, nominal, μ 0.05 / 0.15 / 0.30 × 517 / 600 N: break angle, every latch check and every N_ns identical.
  The nut angle differs by 0.001° (the last printed digit) at 2 of 126 frames.

### R9c and R9b with the step (hand calc, `assumed`; loads `simulated`)

Drag shared between the bond (shear) and the wall (bearing) by stiffness (`r9c_bond.py`):

- k_bond = G_a A / t_b, with A = 20.1 mm².
- k_wall: the step as a 7075 block sheared on its 1.0 × 6.6 base, in series with any adhesive-filled gap g at the
  wall (confined modulus).
- Ranges: E_adhesive 2.0–3.0 GPa, ν 0.38, bond line 0.02–0.08 (D12: 0.05 ± 0.03). Bond shear in MPa, worst corner of
  those ranges:

| direction (wall) | 517 N μ 0.30 | 600 N μ 0.30, g = 0 | g = 0.01 | g = 0.02 | g = 0.05 | wall bearing if it takes all the drag (600 N) |
|---|---|---|---|---|---|---|
| inward (pocket end wall, 0.50 high) | 6.23 (g 0) / 7.59 (g 0.01) | 7.22 | 8.81 | 9.82 | 11.40 | 86.9 MPa |
| outward, open pocket (as released) | 12.30, bond alone | 14.27, bond alone | — | — | — | no wall |
| outward, step 0.25 high | 7.45 (g 0) / 8.99 (g 0.01) | **8.65** | 10.43 | 11.35 | 12.58 | 173.8 MPa |

μ 0.05 and 0.15 are at most 6.0 MPa in every case (table in `r9c_bond.py` output).

So the bond shear limit holds at both loads and every μ only under a stated build condition, in both directions:
**the blade is pushed outboard against the step while the bond cures (g = 0 at the step), and the blade length is
fitted to the pocket so the inboard end gap is ≤ 0.01 mm.** The fit comes from stoning the blade's inboard end; the
pocket ends are already engrave + file. Worst bond shear is then 8.65 MPa outward and 8.81 MPa inward, at 600 N,
μ 0.30.

The inboard direction had the same dependence before this task: 11.4 MPa with a 0.05 gap. The review called it
"fine" because a wall exists. If the bond does yield, the blade moves until it bears on 7075 and stays in its pocket
in both directions, pressed in by N_ns. Before this task it could walk out of the open end.

R9b, 7075 under the blade (45° spread through the steel, Hertz width 0.098 mm at 956 N on 6.6 mm):

| where | 600 N, peak N 956 N | limit |
|---|---|---|
| under the full-thickness blade at the latched contact (0.65) | 103.6 MPa (unchanged) | 250 |
| under the 0.40 tip, during the release slide | 161.3 MPa (new) | 250 |
| step face, if it takes all the drag (μ 0.30) | 173.8 MPa | 250 |
| step base in shear, all the drag | 43.5 MPa | — |

Step height h = 0.25 is the best of 0.25 / 0.30 / 0.35 in this model. Seated (g = 0) worst bond shear is 8.65 /
9.26 / 9.74 MPa: a taller step is softer as a sheared block. The tip under-blade bearing is 161 / 182 / 207 MPa. The
step length of 1.0 keeps the deep part of the pocket 2.045 long, so a Ø2 flat end mill cuts it square in the edge
setup below. The length is also the 7075 backing in the drag direction (1.0, as R5 asks behind an insert).

## Making it

- **Pocket, two depths.** Side-view milling (Ø2 along y) leaves R1.05 in the two inside corners: the inboard wall and
  the step face. Both must be square, so they are engrave + file, as the pocket ends already were. Alternative: the
  nut on edge in the vise, catch face up (face normal at 92.5° in B, so 2.5° off vertical), with a Ø2 flat end mill.
  The deep slot is 2.045 wide (one pass plus 0.045) and the step is an open-ended slot 0.25 shallower. Both give
  square corners from the cutter. The pocket floor sets the face position, so it is milled, not filed.
- **Blade.** Grind a rebate 0.25 ± 0.03 deep × 1.0 long across the 6.6 width at the back of the outboard end, with a
  diamond disc or wheel. Stone the shoulder's outside corner 0.1 and break the step's top edge 0.1, so the two clear
  each other. This is hard work on hardened steel: about 1.7 mm³ of SK5 to remove.
- **Assembly.** Bond with DP460 / EA 9492. Push the blade outboard against the step face until the bond cures. Fit
  the blade length so the inboard end gap is ≤ 0.01.

## Reproduce

    python docs/trigger_v3/r9c_runs.py audit_out/trig03/step_runs.json 4 docs/trigger_v3/trig03_step_params.json
    python docs/trigger_v3/r9c_runs.py audit_out/trig03/base_runs.json 4
    python docs/trigger_v3/r9c_bond.py audit_out/trig03/step_runs.json audit_out/trig03/r9c_step.json docs/trigger_v3/trig03_step_params.json
    python docs/trigger_v3/r9c_bond.py audit_out/trig03/base_runs.json audit_out/trig03/r9c_base.json
    python docs/trigger_v3/trig03_spec_and_render.py
    python -m pytest -q px2_twin/sims/latch_contact/test_trig03.py

Each `r9c_runs.py` call is 6 runs, about 1 min on Winder with 4 processes, one process per job.
`trigger_v31_nut_step_spec.json` is the candidate spec with the step, usable as `latch.profile_spec_file`. It is not
released; TRIG-10 releases.
