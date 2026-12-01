# Audit STR-11 #1 — PASS
Branch `task/STR-11`, commit df1d1bb (base d08a84c), 2026-12-01, auditor AUD-W on WINDER. All commits on the branch carry px2-winder@users.noreply.github.com, as author and as committer.

## What it has to do (A.1, my words)
The primary string is one fixed physical length. The CAD of today draws it 164.810 mm per half, bent round the 6.8 mm NutV2: corner at y 4.900 = face 3.4 + string radius 1.5, kink arc centre y 3.5236. Gabriel has named this as the build's string. Every draw-force number until now used the 2026-11-29 read: 166.495 per half, kink 5.352. The task is to take the string length from the CAD path and add the handoff's +20 per half (§3.1 decision) on top. Then, with the whole mechanism solved:
- bend the string on whatever holds it in each phase: the carriage hook plates (|y| 8.1–10.0) at cocking, full draw and the rear stop; the nut at the latched state;
- report force, energy, strain, Tp/Ts, cam rotation, stroke and fill at E 30/35/40;
- separate the length effect from the kink effect;
- list every value that is over a limit, and fix nothing.

The default `draw_force` must stay bit-identical. The task also asks for an answer on loaded vs unstretched string lengths and the implied EA, the cable-post asymmetry, the z fault, the CAD-10 2.1 mm / 0.63° gap, and requests to CORE (drift fields), BAL and SUP.

## Assumptions: mine vs the builder's
| Item | Primary source (mine) | Builder | Match |
|---|---|---|---|
| CAD path today | snapshot `strings.Load.primary.vs_handoff_2026-11-29.today`: 3.5236 + 2.2273 + 115.8625 + 43.1967 = 164.810; arc centre (−182.1434, 3.5236) R 1.5 | same; the twin's closed form at the frozen Load pose gives 164.8100 (−3.3e−5) | yes |
| 2026-11-29 path | `.handoff_read`: 166.495, centre y 5.352 | 166.4959 | yes |
| Build string length | HANDOFF §3.1 "Primary string +20 mm per half" (on the Load set); SUP 06:55 line uses delta 20 − 1.685; Gabriel 2026-12-01: today's CAD string is the build's | Lp 184.810 = 164.810 + 20 (decision logged in `ops/decisions/STR.md`, 10:47) | yes. My indep run with delta 20 − 1.685 gives Lp 184.81088, 0.0009 mm from the builder's |
| Nut bend | NutV2 y levels ±3.4 (`y_extents`); sketch D3 = 1.5 from the face | 3.5236, R 1.5 | yes (see O2) |
| Hook bend | `y_extents.PlateSliderV3-4` 8.1–10.0 | 8.1 / 10.0, judged on 10.0, `assumed` | yes |
| Latched / rear-stop x | live latch_contact | −183.135 (moved 0.009 mm from −183.126 with TRIG-16), −185.440, −186.320 | consistent; regenerated in my rerun |
| Kink move vs change log | `CAD_CHANGES_2026-11-29.md` §4 "NutV2 boss: MidPlane, 6.8 mm"; §10 groove 6.3 → 3.0; no LoadPrimaryString entry | same | yes |
| CAD-10 gap | HANDOFF §3.1 "with the Load strings it lands within 2 mm / 0.6° of the CAD Load pose" | the same known gap: 2.123 / 2.110 mm | yes |
| Frames / units | B, mm, N | B | yes |

## Findings
None that blocks or requires rework.

| # | Finding | Numbers | Reproduce |
|---|---|---|---|
| — | none | | |

## Observations (do not change the verdict)
- **O1. The stretch length in §9 is the convention length, not the CAD's tensioned length.** The stretch uses L = 184.81 per half and 165.0 per cable (labelled `assumed`). The CAD has more tensioned string past the cam's fixed point per half: second cam spline 12.247 + tail 7.176 + end-loop legs (`strings.Load.primary.length_mm.to_the_fork_per_half` 184.234 against 164.810). The real cable also goes round its post. So the string compliance is underestimated by roughly 10–20 %, and with it the drop in latched energy at a given EA: about 0.43 → 0.47–0.5 J at 75 kN. That is small next to the EA bracket itself (0.06–0.43 J). BAL should know this when it uses the table. Reproduce: snapshot keys above; `cad_path.stretch` (`lp_u = out.Lp_mm - dlp`).
- **O2. The nut kink centre 3.5236 is a sketch construction.** It is a fillet inside a corner placed 1.5 mm off the face. A string wrapped round a sharp nut edge has its centreline arc centred on the edge, at y 3.4; with an edge break ρ the arc sits at about 3.4 − ρ with radius 1.5 + ρ. CAD-11 (unaudited) reads R 2.0 at y 2.900. At about 11.6 N/mm of kink y, the move from 3.5236 to 2.9 is about −7 N on the nut (estimate, `assumed`). The builder lists this under "Not done" with its reason (it needs a kink-radius argument). For the next STR task once CAD-11 is audited.
- **O3. The energy residual grows slowly as the draw step is refined:** W − ΔU = −0.69 → −0.85 → −0.99 mJ. This is the same mechanism as STR-01 §4: the first solved point moves, and the unsolved first ~2 mm is not integrated. The residual stays a factor of 10 inside the 0.01 J tolerance. Every probe value (force, U, strain) is identical to 6–7 figures.
- **O4. Several states sit right on a limit, from geometry rather than tuning.** The hook force passing full-draw x is 598.5 N at E 35, outer face (1.5 N under 600). The nut latched bending strain is 0.9999 %. Nothing was designed to these values: they come from the CAD string. They are listed, and the 0.77 % limit is listed beside 1.0 %. With the membrane term every hook value and the nut's 1.0089 % are over 1.0 %. All of them are over 0.77 %.
- **O5. Carried from STR-09.2:** for the limb alone, three clamp moments satisfy the tip condition at the hook rear-stop states ("roots 3" in my `indep35_today.out` for hook_inner/outer at −185.440 / −186.320). The twin follows the continuation branch from brace. Nobody has searched the coupled system for other equilibria.

## Checked and fine
- **Bit identity, independently.** I exported base d08a84c and head df1d1bb to scratch. I ran `SIM.run` on frozen_2026_11_29, cad_baseline, asbuilt_2026_11_30, asbuilt_2026_12_01 and frozen_cad_nut_z16, plus `solve_at_string_x` with kink None / 3.5236 / 10.0 at the STR-09 probes. Whole outputs and checks were dumped as JSON. Both dumps have SHA-256 0757d3a1…67375 (byte-identical). Script: `C:\PX2work\run\AUD-W.scratch\str11\dump.py`; result in `bit.log`. Frozen presets and snapshots are untouched (`git diff --stat d08a84c HEAD` lists only 7 files: docs, report, sim.py, cad_path.py, test).
- **Code.** `length_kink_y` changes only the kink at which lp0 is measured at the Load pose, and the default sweep kink. The study passes kink 5.352 explicitly for the "CAD string on 5.352 (length alone)" case (`kink_arg` is None only for the handoff baseline), so the separation is what it claims to be. The checks block is untouched; no threshold or test was edited.
- **Whole mechanism, independently.** My DOP853 elastica (`str09/indep.py`, own clamp-moment root, closed-form track geometry, kink tangency, cam and string statics) on Lp 184.81088 agrees with the twin to the digit in force, and to about 0.1–0.3 mJ in U, on every holder and position. Examples:
  - nut, latched −183.126: 506.4689 N;
  - hook outer, rear stop: 619.8 N;
  - hook inner, rear stop: 591.3425 N;
  - CAD string on 5.352 at full draw: 533.9932 N.
- **Reproduction.** I reran `python -m px2_twin.sims.string_opt.cad_path --out <scratch>` on an export of HEAD and compared the result with the committed JSON: **byte-identical** (13 838 leaves, 0 differences; `cmp` equal). That covers latch positions regenerated from live latch_contact, the E sweep, the separation, the stretch table and convergence. The run took about 35 min on a loaded Winder, against the 11 min stated: the PC was shared with other lanes' studies, and the run did not hang. Scripts: `C:\PX2work\run\AUD-W.scratch\str11\cmpjson.py`, `rerun.log`. Doc §0, §3, §4, §5 and §9 numbers checked against the JSON:
  - build latched 434.2 / 506.6 / 578.9 N and 19.567 J;
  - hooks at the rear stop 591.4–619.8 N; at −186.320, 601.4–630.3 N;
  - E at 600 N 33.88 (outer face, rear stop); nut reaches 517 N at E 35.72;
  - length alone +16.99 N, kink alone −21.29 N, both −5.18 N, interaction −0.89 N;
  - EA table 19.512 / 19.458 / 19.351 / 19.140 J.
- **Tests.** `pytest -q test_cad_path.py px2_twin/sims/draw_force`: 23 passed. Mutation: making `ky_len` ignore `length_kink_y` fails 3 of 5 new tests (Lp0, force rise, committed metrics).
- **Convergence (D).** In the committed JSON (and my rerun), draw step, RK4 count and cam polyline were each halved twice, then all halved and all quartered together: probe values hold to 6–7 significant figures in both directions. Forces scale exactly with E (1e−9), and strains are E-free.
- **Limits (B).** 517 and 600 N are both tested at every row (case B5). Strain is given bending-only and with membrane, against 1.0 % and 0.77 %. Cam rotation is at most 94.81° against 120°. Nothing is relaxed.
- **Provenance (H).** Forces, energies and strains are `simulated`; E, hook bend, EA and the 120° cam limit are `assumed`; the path is "geometry read from the CAD". Nothing is called validated.
- **Requests.** All three are filed and in `done`:
  - CORE-1796118437: field + dated preset; drift fields kink centre/r, span, cam spline, half length, secondary, with keys and twin values.
  - BAL-1796119274: rigid; energy both ways.
  - SUP-1796119278: numbers for the pick.
- **§6 and §7** were checked against the change log and HANDOFF §3.1 (above). The secondary (165.0165 against 165.0199) and the cable-post asymmetry (−0.076 N ΔTs latched) are plausible for a 0.1 mm post offset on a 116 mm line.

## Not checked, and why
- **The full test suite.** I ran only the STR-11 and draw_force test files, to respect the Winder load rule. The builder reports 370 passed on the submitted tree.
- **The 2.110 / 2.123 mm CAD-10 axle numbers in §7.** Not rerun. The explanation matches the handoff's own statement.
- **The cable-post asymmetry numbers in §8.** Rerun only as part of the study rerun, not independently.
- **A search for other equilibrium branches of the coupled system** (O5).
- **The nut bend on CAD-11's read** (O2): CAD-11 is unaudited, and the model has no kink-radius argument.
- **No CAD read of my own.** All CAD values come from the merged CAD-02 snapshot and the change log; this is not a CAD task.
