# PX2 Trigger & Latch v3 — Gate 3: tolerance analysis

2026-11-30. Design: `trigger_v3_candidate`, released as `data/cad_snapshots/trigger_v3_spec_B.json` (Gate 4). Every number on this page comes from the twin's full latch cycle (approach → rear stop → pull-away → hold → trigger pull → fire) running on **as-built instances**. The generator rebuilds the parts with the deviations, then the unchanged checks run on them.

Scripts (from `DigitalTwin/`):
- `docs/trigger_v2/gate3_tolerance.py corners | mc`
- `gate3_summary.py`
- `gate3_handcalc.py`
- `envelope_delta.py` and `envelope_check.py`

## 1. What changed from Gate 2 to get here
Decisions D10–D16 are in `00_constraints.md`. Each one came out of a failure found here.

| Change | Found by |
|---|---|
| R4/R6 judged at latch and up to 50 % of the break (D10/D11). Window-edge value interpolated. | R4 failing every design in the last held frames; R14 mismatch of 0.04 mm |
| Trigger insert face 0.15 proud of the 7075 (D16) | insert face −0.08 or outline +0.02: dowel landed on aluminium, pull 46–64 N, R4 = 0 |
| Nut periphery 52°, closer face set back 0.06 (D14) | nut squeezed between closer and rear bushing at the rear stop (0.04–0.09 mm with the nut pivot 0.01–0.05 off). Closer push fell to 15° at μ 0.30. |
| Ø2 tail dowel, engagement 0.88 (D13) | R3 ≤ 1.0 against R4 at μ 0.30 |
| Midarm keep-out: arc on the sear, line on the trigger pad (D15) | R13: sear centre plate 1.75 mm² and nut 3.7 mm² into the posed midarm |
| Sear plates locked by a Ø1.5 pin in a lobe behind the boss | three plates with no rotational lock. The torque between cheeks and centre plate is 2.9 N·m at 600 N. |
| Bridge into the trigger body lands 1.6 inside today's outline | generator robustness: the blade was dropped for r_t ≥ 18.5 or a smaller dowel |

## 2. Tolerance bands (D12)
| Item | Band | Basis |
|---|---|---|
| Insert faces (nut catch, trigger blade) | ±0.08 along the normal | engraved + filed pocket ±0.05, bond line / seating ±0.03 |
| Dowel centres (nose, tail) | ±0.02 per axis | reamed hole / milled seat |
| Milled 7075 outline | ±0.02 offset per part | Ø2 end mill, finishing pass |
| Edge break | 0.05–0.20 | stoned by hand |
| Pivots (nut, sear, trigger) | ±0.02/axis in the part + ±0.02/axis in the plate + 0–0.008 radial (Ø3 H7/h6) | worst-case stack ±0.048 per axis |
| Friction | μ 0.05 and 0.30, each instance at both | band ends (oiled steel … dry steel) |

## 3. Results (trigger step 0.125°, D17)
How it was run (`gate3_tolerance.py`):
- One worker per CPU core.
- Monte Carlo at the converged step only. The 20 worst runs were then re-run with the twin's own half-step R14 check.
- Runs from the parallel driver also save their full trajectory, one gzip JSON per run, in `audit_out/gate3_runs/` (gitignored): corners and R14. The Monte Carlo runs finished before saving existed and were not re-run, so they have summaries only.

**One at a time** (each deviation at both band ends × μ 0.05 / 0.30, 66 runs):
- Every rule passes: R4 ≥ 0.305, R3 0.895–0.986, R7 2.375–4.0, push ≥ 25.9°.
- Exception: the string squeeze described under R12 below appears in 6 runs (0.032–0.038 mm).

**Monte Carlo**: 300 as-built instances, uniform in every band, each run at μ 0.05, 0.15 and 0.30 (900 runs):

| Rule | Limit | μ 0.05 | μ 0.15 (oiled) | μ 0.30 (dry) |
|---|---|---|---|---|
| Capture / release | | 300/300 | 300/300 | 300/300 |
| R1 nut–sear to corner | ≥ 1.0 | 300/300 (min 1.14) | 300/300 | 300/300 |
| R3 engagement | 0.8–1.0 | 293/300 | 293/300 | 293/300 |
| R4 sear–trigger to corner (D10) | ≥ 0.3 | 300/300 (min 0.374) | **300/300** (min 0.348) | **290/300** (min 0.282) |
| R6 hold | −5…−2, never > 0 | 300/300 | 300/300 | 300/300 |
| R7 creep | 2–4, ≥ 1.5 | 300/300 (2.13–3.63) | 300/300 (2.38–3.75) | 289/300 (max 4.125) |
| R8 pull at 38 mm | ≤ 45 | 17.2–19.4 | 25.3–29.0 | 33.1–39.9 |
| R12 closer push | ≥ 12 and > atan μ | ≥ 21.9° | ≥ 21.9° | ≥ 21.9° |
| R12 interference | 0 | 221/300 | 221/300 | 220/300 |

- **R3**: the same 7 instances fail at every μ, at 0.747–0.775 and 1.002–1.039. The drivers are the pivot z positions of the sear and trigger, then the tail dowel z and the trigger insert face (≈ 0.011–0.014 mm each per σ). Halving the pivot position tolerances only lifts the estimated yield from 97.7 % to 98.3 %.
- **R12 interference is two separate things:**
  - *String squeezed between nut and slider, 0.031–0.038 mm*, in about 26 % of instances. It happens in the latched state and follows the nut pivot z (−) and a recessed catch face. It comes from the CAD NutV2 string seat against the slider, which the redesign doesn't touch. A 0.06 mm proud catch face, tried as a fix, did not remove it. It is below the twin's 0.05 limit (`latch_interference` PASS) but not R12's "= 0".
  - *One run at 2.45 mm* (mc11_93, μ 0.30): a start-up artifact of the sim. `reset()` opens the nut by stepping it with the trigger held at its pull stop. In this instance the sear tail wedges on the trigger hook at μ 0.30, so the cycle starts with a closed nut. The same instance fires normally (the nut swings free to 36°) and runs clean at μ 0.05 and 0.15.

**R14 on the 20 worst runs** (smallest normalised margin, twin `latch_convergence`, half travel + half trigger step):
- 13 PASS.
- **7 FAIL.** None of them changes a rule verdict toward failing:
  - 4 runs: the half step releases the sear **earlier**. mc22_55 goes 3.50 → 3.06°, mc22_23 3.63 → 2.69°. In those runs R4 rises (0.42 → 0.49, 0.40 → 0.55) and the break stays inside 2–4°. The Ø2 dowel leaves the R0.1 spine within a fraction of the trigger step. The sim reports the release one step late, so these R4/R7 figures are conservative.
  - 3 runs: the minimum closer push angle moves 0.33° (26.47 → 26.14°) against a 0.2° tolerance. The limit is 12° / 16.7°.
- To make R14 pass outright, the next step is a 0.0625° trigger step for this design (about twice the trigger-pull frames).

**Trigger web (added after the runs above, at Gabriel's request).** The trigger now has a filled web under the hook (54 mm² added; `trigger_web` in the spec). The fill stops at the midarm keep-out and at the tail dowel's motion envelope + 0.3. The 66 one-at-a-time runs were repeated with it and give identical numbers (`scratch/gate3_corners_web.jsonl`, trajectories in `audit_out/gate3_runs_web/`). Nominal runs at the three μ values are unchanged. The envelope checks show no new overlap. The Monte Carlo was not re-run: the web is far from every contact.

## 4. Other rules on the final geometry
Hand calcs: `gate3_handcalc.py`. Loads are from the twin at 517 N, × 600/517.

| Rule | Result | |
|---|---|---|
| R2 | n/a (cylinder on flat) | |
| R5 tooth / backing | nut 3.44, sear Ø3 / Ø2 dowels 2.99 / 1.90, trigger 3.29. Backing behind the inserts: nut ≈ 2.8, trigger 1.2 | ✓ |
| R9a Hertz, 600 N worst μ | nose Ø3 on nut blade 1879 MPa (SF 1.6). Tail Ø2 on trigger blade 1363 MPa (SF 2.2). Allowable 3000 | ✓ |
| R9b 7075 under inserts | 103 / 38 MPa; tail seat 23; cheek holes 88 | ✓ |
| R9c bond | trigger 4.5 MPa ✓. Nut 13.8 MPa bond-only, so the square end wall of the pocket carries it (84 MPa bearing) | ✓ with end wall |
| R9d roots, SF on 503 at 600 N | cheek arm 149 MPa (3.4); tail arm 92 MPa (5.5) after the keep-out trim; cross dowel 287 MPa (hardened). Lock pin: 333 N per shear plane, 188 MPa in Ø1.5; bearing 127 (cheek) / 63 (centre) MPa | ✓ |
| R10 inside corners | no fill within 0.3 of a contact. The sear's 0.12 mm² is the dowel/plate junction, two separate parts | ✓ |
| R11 bore walls ≥ 1.5 | nut 1.73, sear 1.55, trigger 2.48, nose hole 1.80, lock pin 1.55 | ✓ |
| R13 envelope | vs posed midarm: **no new overlap** from the sear or the redesign's added trigger material. Remaining contacts are today's geometry (IF-1 nut vs midarm eye, IF-2 trigger finger blade vs midarm pocket). Static neighbours: MidPlateV2 inner layers (P2, today's parts too). TriggerSpringSupport gap 0.39 < 0.5 (IF-3, today's outline) | open, CAD items |
| R14 | nominal converged at μ 0.05, 0.15 and 0.30 (0.125° vs 0.0625°). Worst-20 rerun: 13/20 PASS, 7 FAIL, all in the conservative direction (§3) | ✓ nominal / ✗ 7 of 20 worst |

## 5. Bottom line
- **Oil the sear–trigger contact (μ ≤ 0.15).** At μ 0.15 every rule passes on all 300 as-built instances, except R3 on the same 7 tolerance-stack outliers and the CAD string-seat squeeze. Dry steel (μ 0.30) costs R4 on 10/300 instances (by ≤ 0.018 mm) and R7 on 11/300 (4.125°).
- **R3**: 7/300 instances fall outside 0.8–1.0. Tightening the pivot positions barely helps; this is the spread of the dowel-on-blade layout.
- Everything outside the geometry I own is a CAD interface item: IF-1/2/3 and P1–P3 in `04_handoff.md`.
