# STR-08 Limb root at the clamp edge: what bears on the limb, and take the peak-strain section off a hard edge (fix list #16)
Branch `task/STR-08`, WINDER, 2026-12-02. Commit count is in the submit line. One session.

## Result
`docs/strings/clamp_edge.md`. Its tables are the verbatim output of `clamp_edge_tables` on `docs/strings/clamp_edge_results.json`. The study ran 16 full draw_force runs with STR-10's root, the CAD-13 screw and the CAD tip grip. Each solved root is post-processed by a 2D line-contact solver, `string_opt/contact_line.py`, which reproduces Hertz to 0.2 %.

Frozen build, E 35, all `simulated`:

| | Retainer as drawn (R 100 crown, R 1 blends) | **Pick: R 40 crown, R 1 blends, 0.08 polyimide tape** |
|---|---|---|
| Where the limb bears, full draw / rear stop | **on the R 1.0 front blend**, s 19.90–20.05 / 19.91–20.05 | on the crown, s 17.90–18.71 / 18.14–18.96 (tape: 17.6–19.0) |
| p max on the limb, full draw / rear stop | **317 / 329 MPa** (E2 8–16 GPa: 258–364) | 48.7 / 49.0 bare; 42.1 / 42.5 on tape |
| Crown front tangent against root rotation at the rear stop | 2.65° against 4.73° | 6.73° against 4.60°: 2.1° margin, 1.07 mm |
| Strain at the last contact / limb peak | 0.998 (full draw) | 1.000 |
| Peak at the nut / stored / fill / peak strain | 510.5 N / 19.98 J / 0.2687 / 0.9715 % | 506.3 N (−4.3) / 19.74 J (−0.24) / 0.2678 / 0.9645 % |
| E 30 / 40 | 437.6 / 583.5 N | 433.9 / 578.6 N |
| Rear stop | 599.6 N, 1.039 % | 595.8 N, 1.031 % |
| Limb tension face → M3x8 tip, brace / full / rear stop | 1.63 / 1.19 / 1.15 mm | 1.63 / 1.29 / 1.25 mm |

- **At s = 0 nothing touches the limb.** The peak strain sits over the retainer contact (s 20.2) in every variant: the retainer is the fulcrum. Geometry cannot move the peak off the contact. It can only choose what the peak bears on: an R 1 edge at about 320 MPa, or an R 40 crown at about 49 MPa.
- **Tip, hand statics on the simulated exit loads (`assumed`).** The exit edge carries 185 / 211 N per limb at full draw / rear stop, mostly shear.
  - Sharp edge (R 0.05 assumed): 941 / 1004 MPa upper bound.
  - R 1.0: 210 / 224 MPa.
  - R 1.0 with tape: 114 / 124 MPa.
  - Elastic-grip estimate (Hetényi): 6.6 / 7.9 MPa nominal.
  - Walls: 25–58 MPa.
- **Noticed and fixed within the task.**
  - A larger end blend shortens the crown: R 2 leaves 0.79° of margin instead of 2.1°. So the requirement keeps R 1.0, against fix list #16's "2–3 mm edge radius".
  - UHMW-PE and TPU liners would cold-flow at 33 and 10 MPa, so the liner picked is polyimide tape.
  - BLAS thread oversubscription made a 480 × 480 solve take seconds on Winder. The study pins one thread per worker.

## Acceptance
`PY` = `C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe`, from the clone root. Tables T1–T10 are those of `docs/strings/clamp_edge.md` section 3, reproduced by `PY -m px2_twin.sims.string_opt.clamp_edge tables docs/strings/clamp_edge_results.json`.

| # | Line (short) | Result | Numbers | Where / command |
|---|---|---|---|---|
| 1 | Contact pressure and both-face strain along the root, brace and full draw, as in the CAD, geometry named | **PASS** | T2, T5, T6: retainer 13.8 MPa (brace, crown) / 317 (full, blend) / 329 (rear stop). Rear holder 18 / 42 / 43 MPa. Tension face 0.9625 % at s 20.18, compression −0.9806 %. Geometry: CAD-09 `asbuilt_2` `limb_root`, CAD-13 snapshot. The task's "peak at the rear edge of FrontLimbHolder" is superseded: FrontLimbHolder does not touch the limb (CAD-09) | `clamp_edge.md` §1, T2, T5, T6 |
| 2 | ≥ 3 alternatives with numbers (contact exit point, p max, strain at last contact / peak, Δ force, energy, strain) | **PASS** | 6 variants + 3 liners × 3 moduli. T1 (Δ N, Δ J, strain), T2 (contact s, p, fraction), T3 (liners). The crown alternatives follow line 8 (crown already in the part), not "radii either side of 250" | T1–T3 |
| 3 | Pick follows NORTH_STAR 5.6, machinable on the Genmitsu with Ø2 smallest, crown machining described | **PASS** | R 40 crown, 2.5D contour with a Ø6 end mill, post vertical in a collet block, R 40 template check; tip R 1.0 by long-reach Ø4 2D contour or file | `clamp_edge.md` §2 "Machining" |
| 4 | No fatigue allowable invented; fraction at last metal contact stated; unknowns and coupon test | **PASS** | Fraction 0.998–1.000 in every variant. No allowable used. Unknowns listed. Four-point-bend coupon on his strip with the real retainer as the loading roller | `clamp_edge.md` §5 |
| 5 | 5 mm and frozen build; repeated on STR-03's pick if merged; contact convergence; nothing changed; provenance | **PASS** (STR-03 not merged) | p max moves ≤ 0.1 % from n 120 to 240 to 480. Root refine 2 and junction 22 → 24 identical to the printed digit. W − ΔU −1.2 to −1.6 mJ. No limit, check, threshold or test was changed | T9, T2 conv columns; `PY -m pytest -q px2_twin/sims/string_opt/test_clamp_edge.py` |
| 6 | CAD requirement, dimensions in frame B | **PASS** | R1–R5, T1–T3, S1 in the CAD-09 root frame, whose B transform is in the snapshot. Request CAD-1796178218 | `clamp_edge.md` §4 |
| 7 | As-is is the real stack (TPU cushion, retainers); what touches at s = 0; TPU-supported root: peak section, 1.000 % and 517 N against rigid; TPU modulus range; creep stated; CORE request if needed | **PASS** | At s = 0: nothing. TPU 25 / 50 / 100 MPa: 515.9 / 520.9 / 530.1 N and 0.982 / 0.992 / 1.010 % against 517.0 N / 1.000 %. Peak section at s 20.13–20.17. Creep not modelled, bounded by the no-cushion case (510.5 N). CORE-1796178224 filed | T8 |
| 8 | Retainer crown is what bears; alternatives on the retainer; STR-10's two-support root extended, not a second model | **PASS** | Same RootModel. `record_profile` only exports its state. Variants: crown R 40 / R 60 (apex −2), blend R 3 / R 2, liners, combinations | `draw_force/root.py`, `clamp_edge.py::geometries` |
| 9 | Two-part criterion: crown below the limb's radius AND spanning the rotation to the rear stop | **PASS** for R 40 and R 60 | R 40: 40 < 258 mm (limb at 0.97 %), front tangent 6.73° against 4.60°. As drawn fails part two (2.65° against 4.73°). R 40 with R 2 blends: 5.39°, 0.79° margin | T2 |
| 10 | Screw in the comparison; what stops it reaching the limb; distance at full draw and rear stop; as-drawn and tangent cases | **PASS** | CAD-13: head on 6061, back-out moves away. Gap full / rear stop: 1.19 / 1.15 (as drawn), 1.29 / 1.25 (R 40), 1.49 / 1.45 (tangent), 1.18–1.30 (cushion). No variant brings it nearer | T7, `clamp_edge.md` §2.9 |
| 11 | Tip: contact stress at both exit edges at full draw and rear stop, wall stress, same alternatives | **PASS, `assumed`** (hand statics on simulated loads) | Edge 941 / 1004 MPa sharp to 114 / 124 MPa (R 1 + tape). Walls 25–58 MPa. Liner, edge radius and a 30 mm grip compared | T10 |
| 12 | Squeeze as preload; tip fit clearance and exit radius | **PASS** | 0.35 crown squeeze in every run; the pick lowers the crown by the tape thickness to keep it. Slot = strip + 2 × tape + 0.05…0.10 (5.21 + 0.05/0). Exit edges R 1.0 | §4 T1, T2 |
| 13 | As-is uses the CAD-13 root | **PASS** | Screw tip n 4.5 over s 10.43–13.43, no head on the limb side, no screw stop in any run | `clamp_edge.py` `SCREW_TIP_*`, T7 |

Tests run, under the CPU rule (no full suite): `PY -m pytest -q -p no:cacheprovider px2_twin/sims/string_opt/test_clamp_edge.py px2_twin/sims/draw_force/test_root.py tests/test_drift.py tests/test_line_endings.py`: **146 passed, 0 failed**, exit 0 (log `C:/PX2work/run/STR.scratch/s08/pytest.log`). STR-10's `test_default_is_unchanged` (byte-identical default run) is among them. `tests/test_line_endings.py` passes on the final tree.

## Assumptions
- E 35 GPa (30–40), `assumed`. Forces without the cushion scale with E. Checked: R 40 at E 40 equals E 35 × 40/35 to 0.01 N.
- Limb transverse modulus E2 12 GPa (8–16), ν 0.30; 6061 E 68.9 GPa, ν 0.33; 6061-T6 yield 276 MPa. All `assumed`, handbook values.
- Half-space plane-strain contact on a 5 mm orthotropic limb, `assumed`. Contact widths are 0.15–1.4 mm against 5 mm (3–4 mm for the TPU liner).
- Bearing width is the 15 mm flat of the 20 mm stadium limb. This is the worst case; on 20 mm, pressures are about ×0.87.
- Liners are thin confined layers with oedometric modulus, all `assumed`:
  - polyimide tape 0.08 mm, E 2.5 GPa (1–3);
  - UHMW-PE 0.25 mm, 0.7 GPa (0.5–1.0), compressive yield about 20 MPa;
  - TPU 95A 1.0 mm, 50 MPa (25–100).
- TPU cushion as a Winkler foundation, E 25/50/100 MPa, width 5 mm (STR-10), `assumed`. Creep not modelled.
- Tip, `assumed`:
  - rigid-slot statics, exit force V + M/L;
  - an as-machined sharp edge of R 0.05;
  - Hetényi foundation k = E2 × 15 / 2.5;
  - wall as a 22 mm beam, clamped-clamped for the load and a cantilever for the fit closure.
- Contacts frictionless, as in STR-10. The slip amplitude is not computed.

## Alternatives considered
Retainer, E 35, full draw / rear stop (T1–T3):

| Variant | p max, MPa | On | Front tangent / margin at rear stop | Δ N | Δ J | Peak strain % |
|---|---|---|---|---|---|---|
| as drawn R 100, R 1 | 317 / 329 | blend | 2.65° / −2.1° | 0 | 0 | 0.9715 |
| as drawn, tangent (G-05) | 321 / 330 | blend | 2.65° / −2.4° | −4.3 | −0.53 | 0.9570 |
| R 100, blends R 3 | 193 / 196 | blend | 1.52° / −3.0° | −3.9 | −0.13 | 0.9666 |
| **R 40, R 1** | **48.7 / 49.0** | crown | 6.73° / **+2.1°** | −4.3 | −0.24 | 0.9645 |
| R 40, R 2 | 48.7 / 49.0 | crown | 5.39° / +0.8° | −4.3 | −0.24 | 0.9645 |
| R 60, apex s 13.34 | 38.0 / 38.0 | crown | 6.39° / +1.8° | −6.3 | −0.41 | 0.9600 |
| R 40 tangent | 48.3 / 48.6 | crown | 6.73° / +1.8° | −8.4 | −0.77 | 0.9499 |
| R 40 + polyimide 0.08 | 42.1 / 42.5 | tape | as R 40 | −4.3 | −0.24 | 0.9645 |
| R 40 + UHMW 0.25 / TPU 1.0 | 32.6 / 10.3 | liner | as R 40 | | | cold flow / creep |

Why R 40 over R 60:
- R 60 has 22 % lower pressure, but needs an asymmetric sketch (apex off the post axis).
- It costs 2 N and 0.17 J more than R 40.
- Its margin is 0.3° smaller.

The tape is kept for fretting (glass off aluminium), not for pressure. All variants are in the JSON; no `alt/` branches were made, because one model covers them all.

## What I did not do or check
- **Results on STR-03's pick.** It is not merged. When it is, rerun with its preset; `clamp_edge.py` has `PRESET` at the top.
- **Strain distribution along the free span.** Not recorded; the profile covers the root segment, s −58 to 22. So the "45 mm above 0.90 of peak" of the rigid model is not restated for the root model. At s 22 the free limb carries 0.9675 % against 0.9715 % at the contact.
- **Friction and slip amplitude.** Not modelled. Fretting depends on both.
- **The cushion's own contact pressure** (Winkler). Not reported.
- **Width direction.** Not modelled: the crown's sharp far edge, 0.1 mm inside the limb flat, and the off-centre limb on the crown. Both are named in §5.
- **Tip edge pressure.** Bracketed (7–210 MPa at R 1), not resolved. A real tip model (beam on elastic foundation with the wall compliance and the edge radius) was not built.
- **Right-hand clamp parts** (Mirror*). Not read by CAD-09 and not checked here.
- **CAD check needed.** The R 40 arc ends 0.41 mm lower than R 100 at ±5.75. Nothing else changes on the part, so no clearance is expected to change, but CAD-08 checks it.
- **Full test suite.** Not run, under the CPU rule.

## For the next lane
- **CAD-08** (request CAD-1796178218): `docs/strings/clamp_edge.md` §4, rows R1–R5, T1–T3, S1. After the change, rerun `python -m px2_twin.sims.string_opt.clamp_edge run --force --only R40` with the read crown.
- **CORE** (request CORE-1796178224): the rigid clamp is where nothing touches the limb. With the cushion, the root gives −6.5 to +13.1 N against the rigid clamp at E 35.
- **STR-03**: judge the pick with root + tip. With the R 40 retainer the force is 4 N lower than as drawn. With the cushion stiff it is up to +13 N (as drawn) or +7 N (R 40) above the cushion-off case.
- **Interface**:
  - `RootOption(record_profile=True)` adds `extras[...]["profile"]`: s, w, w', M by statics, contacts, EI, EA, nl.
  - `contact_line.solve_adaptive(gap_fn, s_c, q, E*, liner_c)` is reusable for any 2D contact.
  - With 4 workers on Winder, set `OPENBLAS_NUM_THREADS=1` (`main_run` does).
