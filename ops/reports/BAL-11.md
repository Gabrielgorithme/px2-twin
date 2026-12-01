# BAL-11 The losses the shot models lack: limb modes, string mass and axle friction, against BAL-06's efficiency gap at 154 gr
Branch `task/BAL-11`, second submission after audit BAL-11.1 (REWORK), 2026-12-01, WINDER, lane BAL. First submission's report and doc: git history and `docs/ballistics/_archive/losses.audit1.md`.

## Result
`px2_twin/sims/shot_dynamics/losses.py` is an option module on BAL-03's model. It adds Craig-Bampton limb modes, a segmented string, axle friction on the Ø6 pin and hysteresis. Also: `losses_study.py`, `test_losses.py` (7 tests), `docs/ballistics/losses.md` and `losses_study_frozen_2026_11_29.txt`. All `simulated`, inputs `assumed`, an estimate, never validated. The efficiency results are unchanged from the first submission (study §1–4 regenerate identically):

| bolt | BAL-03 v / η | BAL-11 nominal v / η | high-loss η | BAL-06 low / mid / ceiling | unexplained to mid |
|---|---|---|---|---|---|
| 154 gr | 58.39 / 0.869 | **57.74 / 0.850** | 0.821 | 0.35 / 0.54 / 0.86 | **6.07 J (0.31 of E)** |
| 250 gr | 47.45 / 0.932 | 47.18 / 0.921 | 0.887 | 0.55 / 0.70 / 0.86 | 4.33 J |
| 400 gr | 38.08 / 0.961 | 37.74 / 0.943 | 0.907 | – | – |

At 154 gr: modes −0.03 J, string mass −0.14 J, axle friction −0.15 J, hysteresis −0.08 J. Together they explain 5.8 % of the gap (14.5 % at high loss).

### Answers to audit BAL-11.1
| # | answer | numbers |
|---|---|---|
| F1 strain per window | **Fixed.** The run goes on until the ringing has died out (no node reversed by more than ¼ of the running peak for 15 ms), capped at 150 ms. The residual is tracked to the run's end; the run stops and is flagged at 0.1 % of E, or when the state leaves the stretch table. The reported speed is the one at BAL-03's end (a long window used to slow it by μgt). Found on the way: **BAL-03's stretch table ends 25 mm forward of brace, and its polynomial extension beyond is meaningless** (δ −26 000 mm at β 1, s −300). Once free, the nock swings 58–316 mm forward, so the first submission's and the audit's long windows partly ran on that extension (the nock left the table about 13 ms after release at 250/400 gr and in dry fire). The ring-down runs use the same table built to 400 mm (`build_wrap_table(s_min=-400)`, default unchanged). | per shot: 154 gr **0.096 %, 69 reversals** (0.095–0.108 %, 51–83), rung down at 122 ms; 250 gr 0.071 %, 13; 400 gr **0.054 %**, 25; dry fire 0.31 % (0.30–0.33), **≥ 26** reversals (lower bound, see below). The audit's 400 gr 31 at 60 ms came from the meaningless extension; inside the table it is 25. |
| F2 EA left out of the chronograph | **Fixed.** EA 75–1200 kN run at 154 and 250 gr with every loss at nominal. The twin's band and BAL-06's mid overlap at 47.7–49.2 m/s. The doc now says the shot decides in every case only with stored energy (draw-force curve with a scale) and EA (static pull test of the string) measured. | 154 gr EA 75/150/300/600/1200 kN: η 0.701/0.786/0.850/0.885/0.906, v 52.4/55.5/57.7/58.9/59.6 m/s; at E 30 GPa and EA 75 kN 48.5 m/s; BAL-06 mid 42.6–49.2 |
| F3 segments push | **Statement withdrawn; force and bounded effect given.** New option `seg_no_push` clips segment tensions at zero and counts the clip's work in the energy balance (residual ≤ 5.5 mJ). Headline numbers keep the bilateral chain, for comparability. | min segment tension −58 N (154 gr), **−628 N (250 gr)**, −387 N (400 gr), −15 N dry. No-push: η −0.0015 / −0.0006 / +0.0009 at 154/250/400 gr; 154 gr count 69 → 51, peak +4 % |
| F4 "BAL-03's peaks stand" | **Withdrawn.** BAL-11 could not determine the snap or stop loads with a distributed string. BAL-03's peaks are neither confirmed nor bounded; the question is open for BAL-04 / #14. Answering it needs a free tip/cam DOF. | clamp 4096/7002/8863 N at 4/8/16 seg (no-push 4057/6978/8858) |
| obs 1 hysteresis | Documented as a departure from BAL-06, and run at BAL-06's 1.2 %. | 154 gr η 0.8446 (−0.11 J) |
| obs 2 static strain −6 % | Stated in doc §7; not corrected. The reversed strain comes from the modes. | 0.953 vs 1.015 % |
| obs 4 400 gr peaks | Refined over modes 2/4/8 and dt 0.5/0.25/0.125 µs: converged. | Tp 460.1, pin 810–813, Ts 540–541 N (+5.6 %) |

## Acceptance
| line | verdict | number | command |
|---|---|---|---|
| 1. Add what neither model has; say how much of the gap each term explains | PASS | Table above; doc §5 term by term | `python -m px2_twin.sims.shot_dynamics.losses_study out.txt --workers 4` |
| 2. Limb beam ≥ 2 modes, string segments, axle friction, hysteresis; off reproduces BAL-03 | PASS | Modes 652/1798/3525/5827 Hz (theory within 0.2 %); off: speed and peaks identical (Δ 0) at 154/250/400/dry | study §1; `test_off_reproduces_bal03` |
| 3. η and v at 154/250/~400/dry, losses itemised in J, gap term by term | PASS | doc §4–5; unexplained 6.07 J (154 gr), 4.33 J (250 gr) | study §2–3 |
| 4. Limb strain after departure, bolt and dry fire: peak reversed, reversals above half (BAL-04) | **PASS with bolts; dry fire an indication, count a lower bound** | per shot, see F1. The dry fire cannot ring down in this model: the free nock swings 220–400 mm forward and the residual passes 0.1 % of E at 20–21 ms, or the nock leaves the 400 mm table at 24 ms. Peak usable (0.30–0.33 %), count ≥ 24–40 in the first 13–17 ms | study §5; doc §7 |
| 5. Convergence: modes, elements, segments, dt each refined twice; energy closed; peaks' drift | PASS on speed, energy, closure, peak reversed strain, 400 gr modal peaks. **The distributed-string load peaks do not converge** (stated, not used). The count spreads 67–83 | residual ≤ 4.4 mJ to BAL-03's end; ≤ 19.6 mJ in ring-down runs (guarded) | study §4–5, §8; doc §8 |
| 6. One chronograph reading with predicted speeds | PASS | 154 gr: twin 57.7 (47.7–63.7 over EA, E and losses), mid 46.0 (42.6–49.2); decisive with stored energy and EA measured | study §6; doc §6 |
| 7. No threshold, check or test edited; BAL-03 default unchanged; suite green | see Tests | `model.py`: one keyword `s_min=-25.0` added to `build_wrap_table`, default identical; no existing test touched | `git diff origin/main --stat` |

## Assumptions
- **Masses** (`assumed`, BAL-01): limb free mass 66.17 g per side; string 5.0 g/m; tip, cam, cable as BAL-03.
- **Limb** (`assumed` E 35 GPa through draw_force): EI 13.38 N·m², L 182 mm (draw_force's free length; BAL-01 notes 212 mm free in the CAD, upstream), t 5 mm. Straight uniform beam, clamped both ends.
- **Axle**: r 3.0 mm (6X25 pin); μ 0.15, band 0.05–0.30 (`assumed`).
- **Hysteresis**: (π/4)η(30 Hz) = 0.50 % of E, band 0.38–3.24 %; BAL-06's 1.2 % also run. Modal η from Jamaludin, held above 320 Hz.
- **String**: EA 300 kN (band 75–1200 run), ζ 0.05. Bilateral segments in the headline (no-push variant run).
- **E band in §6**: v scaled at constant η (η assumed independent of E).
- Everything else is BAL-03's: instant release, plan view, cam and tip slaved to the static family, rail μ 0.2.

## Alternatives considered
- **Ring-down domain (F1).** (a) Stop at the 25 mm table edge: per-shot counts impossible (stops at about 13 ms). (b) Extend the table to 150 mm: the 154 gr and 250 gr nock still leaves it. (c) Extend it to 400 mm: the three nominal bolt runs ring down inside it (some refinement runs reach the residual guard first). **Chose (c)**, with the guard kept, so any exit is flagged, not extrapolated.
- **No-push string (F3).** (a) A unilateral string with its own series compliance DOF (energy-consistent by construction): a rewrite of the string model. (b) Clip at zero and count the clip's work. **Chose (b)**: it closes energy within the tolerance and bounds the effect, which is under 0.002 of η.
- Limb modes and string choices as in the first submission (Craig-Bampton on the static family; Cartesian particles).

## What I did not do or check
- **The snap and stop loads with a distributed string**: not determined. That needs a free tip/cam DOF (3 DOF per side). BAL-03's peaks are not confirmed.
- **Dry fire per shot**: not achieved. The model has nothing in front of the string, and its past-brace poses are extrapolated.
- Strain count: depends on modal damping and on a rigid tip clamp; not swept over ζ.
- The static strain under-read (−6 %) is not corrected.
- E band by scaling, not by rerunning draw_force at 30 / 40 GPa.
- Cam DOF, nut dynamics, out-of-plane motions, curved-beam modes: not modelled.
- Not wired into the engine plugin. The option is study-only.

## For the next lane
- **BAL-04 / STR-07** (request BAL-1796077288), per shot at the tip clamp node (182 mm from the root clamp), all nominal:
  - 154 gr: peak reversed 0.096 % (0.10 of full draw), 69 reversals above half (51–83), ringing amplitude 0.11 %.
  - 250 gr: 0.071 %, 13.
  - 400 gr: 0.054 %, 25.
  - Dry fire (indication): 0.31 % (0.32 of full draw), ≥ 26 reversals, ringing amplitude 0.34 %; the root reverses to −0.215 %.
  - Compare against STR-05's 0.78 % (R = −1, 1e5, `assumed`).
- **BAL-04 / #14**: BAL-03's snap and stop peaks are neither confirmed nor bounded (doc §8). A free tip/cam model is the open item.
- **BAL-08 / #14**: 400 gr run maxima with limb modes +5.6 % (Tp 460, pin 812, Ts 541 N), converged.
- **Anyone running BAL-03's model past the bolt's departure**: δ(s, β) beyond 25 mm forward of brace is a meaningless extension. Use `build_wrap_table(s_min=...)`.
- **Gabriel**: the 154 gr chronograph shot decides only with the draw-force curve (stored energy) and a string pull test (EA) taken on the same bow (doc §6).
- Interface: `simulate_losses(f, setup, LossOptions(..., ringdown, seg_no_push, stop_outside_tables, residual_tol_J), ...)` → `LossResult` (`strain`, `flags`, `seg_clip_J`, `seg_tension_min_N`, `residual_after_stop_max_J`).

## Tests
Package: `python -m pytest -q -p no:cacheprovider px2_twin/sims/shot_dynamics/`: all passed. test_losses.py has 7 tests: 4 from the first submission plus 3 new ones (no-push energy closure, table guard on long runs, ring-down on the extended table). test_long_run_stops_where_the_wrap_table_ends was first written with 2 modes and 4 segments, a run that never leaves the table. It was switched to the nominal options, where the nock leaves at 13.6 ms, before submission. Full suite: `python -m pytest -q -p no:cacheprovider` on WINDER, 2026-12-01, at commit cb436bca (code final): **528 tests, 528 passed**, exit 0, no F or E in the progress marks; warnings only. It took about 55 min under load (event logged). No existing test, threshold or check was changed.
