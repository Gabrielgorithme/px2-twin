# STR-MODEL: the sized strings in the twin (done); the CAD half moved to STR-MODEL-CAD

**For Gabriel, in plain words.** The twin never drew the string on the contact surface: it always used the string's
centre line, but for the 3 mm placeholder cord. Your real cords are thinner (primary 2.67 mm where served, cable 2.24 mm
bare), so they sit deeper in the cam grooves. The biggest effect is on the cable's R11 disc: the cable now winds on
an effective R10.62, 3.5 % less cable per turn. With the strings built to STR-SIZE's lengths, the bow stores 3.7 % less
energy (14.55 J against 15.11 J at full draw), the 154 gr bolt leaves at 48.5 m/s instead of 50.3 m/s, and the limbs bend a
little less (0.749 % against 0.761 %). The softer real cord (EA 222.5 kN instead of 300) takes a further 2 % off the
154 gr speed and 17 % off the dry-fire loads. Every safety margin still passes. The energy floor is the closest one: the
154 gr bolt gets 11.72 J against the 11 J floor, and 11.09 J if the cords turn out at the soft end of their range. The
new twin build is `p2_sized`. Choose it in the Build selector, or open `?build=p2_sized`. The CAD part is half done:
the Load primary string is redrawn at its real diameters. SolidWorks then stopped responding on the second part, so the
other five string parts and the interference check are still to do.

Build `p2_sized`, E 35 GPa, `simulated` on assumed inputs (STR-SIZE's derived cord sizes, masses and EA; limb E).
Nothing measured. Frame B, mm, N, J. Study script: `scratch/strmodel/study.py` (not committed); every number below is
reproduced by `python -m px2_twin.twin.build p2_sized`.

## 1. Functions the strings feed, before and after

"Before" is `p2_pick` (Ø3 cord centreline, EA 300 kN placeholder, 5.0 g/m). "After" is `p2_sized`. Both use E 35 and
STR-SEAT's seats.

| # | function | quantity | before | after | Δ |
|---|---|---|---|---|---|
| F1 | draw-force curve | full draw on the nut, N | 331.1 | 317.6 | −4.1 % |
| | | nut-held at the latched x −183.135, N | 328.3 | 314.9 | −4.1 % |
| | | on the sliders, full draw / rear stop, N | 370.2 / 387.4 | 354.8 / 370.5 | −4.2 / −4.4 % |
| | | brace Tp / Ts, N | 32.0 / 81.1 | 31.6 / 82.3 | −1.4 / +1.5 % |
| F2 | cam lever arms | primary track pitch (R8 hub, R6, R33, R10) | Ø3 outline | 0.164 deeper | |
| | | cable disc radius (brace lever arm ds), mm | 11.000 | 10.621 | −3.45 % |
| | | primary lever arm at brace dp, mm | 27.851 | 27.070 | −2.8 % |
| F3 | stored energy | full draw, nut seat, J | 15.108 | 14.554 | −3.7 % |
| | | energy at the shot (nut-held, latched), J | 15.068 | 14.394 | −4.5 % |
| | bolt speed | 154 / 250 / 400 gr, m/s | 50.32 / 41.22 / 33.28 | 48.47 / 39.94 / 32.36 | −3.7 / −3.1 / −2.7 % |
| | bolt energy | least of the three, J (floor 11) | 12.63 | 11.72 | −7.2 % |
| | shot peaks | 154 gr Tp / Ts / axle, N | 668 / 1322 / 1741 | 617 / 1245 / 1633 | −7.7 / −5.8 / −6.2 % |
| | | 400 gr Tp / Ts / axle, N | 265 / 543 / 711 | 273 / 563 / 732 | +3.2 / +3.8 / +3.0 % |
| F4 | dry fire | nock speed, m/s | 123.6 | 119.1 | −3.7 % |
| | | Tp / Ts / axle peaks, N | 862 / 1705 / 2231 | 685 / 1382 / 1796 | −20.5 / −18.9 / −19.5 % |
| F5 | latch and nut seat | nut-sear Hertz, MPa (limit 3000) | 1402.6 | 1373.7 | −2.1 % |
| | | trigger pull peak, N (cap 45) | 11.46 | 11.15 | −2.7 % |
| | | nut at E 40 (×40/35), N (limit 517 / 600) | 375.2 | 359.9 | −4.1 % |
| F6 | limb strain | full draw on the nut, % (limit 0.77) | 0.761 | 0.749 | −1.6 % |
| | | rear stop on the sliders, % (accepted peak ≤ 0.81) | 0.812 | 0.798 | −1.7 % |
| F7 | hand force | brace to rear stop, string on the hooks, N (120) | 92.2 | 88.2 | −4.3 % |
| F8 | drift checks | `tests/test_drift.py`, `test_drift_classification.py` | pass | pass | |
| F9 | viewer | build, EA selector | p2_pick, 75 / 300 / 1200 | p2_sized: 222.5 default, 158.9 / 270.2 added | |

The seat function (STR-SEAT, `px2_twin/core/string_seat.py`) is used as it is. The sliders carry the string while
cocking and the nut once it is latched. It is not modelled again.

## 2. Centreline or contact line: the finding

**The sims never used the contact surface. They always placed the string's centreline, but at 1.5 mm from every surface,
which is the centre of a Ø3 cord.** The cam pitch curves are the groove outlines, where a seated Ø3 cord has its centre
(CAD-11 `groove_section.cord_centre`: 1.5 above the R1.49 groove bottom, to 0.007). The nock kink (y 1.25, r 1.5) and
the carriage seat x (`carriage.hx` −2.8) were Ø3 values too. STR-SEAT had already moved the sliders and nut seats to
the served cord. STR-MODEL moves the rest (`px2_twin/core/string_model.py`), each seat by its own offset from
`data/string_spec.json`:

| seat | Ø3 offset | sized offset | twin change |
|---|---|---|---|
| cam primary track (served end, Ø2.673) | 1.5 | 1.336 | pitch curves 0.164 into the groove (concentric arcs, lines shifted, tangency kept) |
| cam R11 cable disc (bare, Ø2.243) | 1.5 | 1.121 | R11 → **R10.621** |
| nock tang rear round R1.25 (served centre) | (1.25, r 1.5) | 1.336 | kink (0, 2.586): the cord round the full round, `nock_kink_r` |
| carriage hook notch (served centre) | hx −2.8 | 1.336 | hx + 0.161 (the cord 0.164 closer to the notch's forward straight, which leans back 10.18°); the 0.029 in z is not applied |
| NutV2 (shot's nut-held energy) | kink 3.5236, r 1.5 | 1.336 | STR-SEAT's nut seat (2.8125, r 1.836) in the shot too (`shot_nut: "seat"`) |
| sliders, nut (cocking, latched) | done by STR-SEAT | | |
| R4.0 post, H1 boss, CableKnob eyes | | 1.059 / 1.182 / 1.479 | none in the twin. Each eye is a fixed length round its post, and the line of action passes through the post centre. The offsets change only the build lengths and the CAD |

**Effect of each change alone** (Δ % against `p2_pick`; "cam" includes the brace-matched lengths of section 3):

| quantity | cam | nock | carriage | mass | nut seat in shot | EA 222.5 | all (`p2_sized`) | all, EA 158.9 | all, EA 270.2 |
|---|---|---|---|---|---|---|---|---|---|
| stored energy, full draw | −3.67 | 0 | 0 | 0 | 0 | 0 | −3.67 | −3.67 | −3.67 |
| full draw force (nut) | −4.08 | 0 | 0 | 0 | 0 | 0 | −4.08 | −4.08 | −4.08 |
| sliders rear stop | −4.12 | 0 | −0.28 | 0 | 0 | 0 | −4.38 | −4.38 | −4.38 |
| energy at the shot | −3.67 | 0 | 0 | 0 | −0.84 | 0 | −4.47 | −4.47 | −4.47 |
| v 154 gr | −1.74 | +0.02 | 0 | +0.22 | −0.31 | −1.98 | −3.67 | −6.31 | −2.44 |
| v 250 gr | −1.77 | +0.08 | 0 | +0.15 | −0.33 | −1.14 | −3.11 | −4.70 | −2.25 |
| v 400 gr | −1.82 | −0.10 | 0 | +0.10 | −0.35 | −0.62 | −2.74 | −3.45 | −2.29 |
| Tp peak 154 gr | −4.83 | +1.38 | 0 | −0.01 | −0.69 | −2.74 | −7.72 | −12.66 | −5.28 |
| Tp peak 400 gr | −5.55 | +3.03 | 0 | −0.04 | +1.38 | +6.35 | +3.16 | +2.73 | −3.84 |
| dry fire Tp | −4.03 | +2.29 | 0 | −2.00 | −0.33 | −17.02 | −20.54 | −36.15 | −10.16 |
| dry fire nock v | −1.49 | +0.10 | 0 | +2.78 | −0.29 | −4.61 | −3.65 | −8.82 | −0.62 |

On draw force, energy and bolt speed: **the cam correction alone takes 4.1 % off the draw force, 3.7 % off the stored
energy and 1.7–1.8 % off the bolt speed.** It comes almost all from the cable disc: the cable sits 0.38 mm deeper, so
each degree of cam turn takes up 3.5 % less cable and bends the limbs less. The nock, carriage and mass corrections are
each under 0.3 % on speed ("negligible, checked"). The EA and the nut seat in the shot account for the rest of the speed
change.

## 3. String lengths: why the build lengths needed a correction

draw_force measures each string length at the snapshot's CAD Load pose and then adds `delta_Lp` / `delta_Ls`. For
cam D that pose is the frozen cam's (φ 79.9°, axle (−69.26, 47.32)), far from cam D's real poses. On the deeper tracks
that convention would have shortened the cable by 1.12 mm by accident. Brace Ts would then rise 9 % and full-draw strain
would reach 0.7702 %, over the limit. A first `p2_sized` run did exactly that. The real strings are built to STR-SIZE's
lengths, measured at brace tension. Those keep the reference build's brace: each cord is the Ø3 string shortened by its
own track correction at brace. `string_model.length_corrections` solves the reference build's brace (axle (−70.501,
125.435), φ 278.741°), measures both track sets there and at the Load pose, and adds the difference: **delta_Lp −0.326
mm per half, delta_Ls +1.122 mm**. The primary's correction at brace from the fixed point is −0.540. STR-SIZE gives
−0.79 from the throat; the 0.25 mm difference is the R10 wrap and tail beyond the fixed point, a constant length that
does not enter the twin.

## 4. Presets: sized mass and EA

| input | before (`p2_pick`) | after (`p2_sized`) | source |
|---|---|---|---|
| EA, kN (twin, primary and cable in series at brace) | 300 (band 75 / 1200) | **222.5** (band 158.9 / 270.2) | string_spec `twin` |
| primary mass per length, g/m | 5.0 | **4.42** | served 5.821 / bare 2.221 by zone. Uniform density of equal kinetic energy over one half (speed linear from the nock to the throat); length-weighted 4.79 |
| cable mass per length, g/m | 5.0 | **3.11** | bare body. The knob eye stays still; the H1 eye turns with the cam close to the axle |

Each value is labelled `assumed` in the build definition and in the shot's mass overrides. The EA band stays
selectable for the sensitivity runs: the service accepts BAL-04's 75 / 300 / 1200 and the build's own 158.9 / 222.5 / 270.2.

## 5. Every number that moved more than 1 %, and the margins

Moved > 1 % (`p2_pick` → `p2_sized`): every row of section 1 except the bolt-guide checks, plus these checks: carriage
iglidur flank pressure and dowel bending −4.1 to −4.6 %; slider_beam Winkler pressure and dowel bending −4.2 to −4.6 %;
rear pin bending −4.4 %; lever crank margin +5.6 %; plate-to-string clearance on return 3.62 → 3.49 mm (−3.6 %); bolt
string-to-shaft clearance +2.3 %; latch corner distance −1.1 %; bolt energy at the North Star's 65 % efficiency 9.65 → 9.30 J
(a WARN before and after). None changed status except R14 (below).

| governing limit | value after | limit | margin |
|---|---|---|---|
| limb strain at full draw (lock §2) | 0.749 % | 0.77 % | 2.7 % |
| peak string force at the nut, E 40 | 359.9 N | 517 / 600 N | 30 / 40 % |
| hand force, hook-held | 88.2 N | 120 N | 27 % |
| bolt energy floor (least bolt, 154 gr) | 11.72 J | 11 J | **6.6 %**; at EA 158.9: **11.09 J, 0.8 %**; at 270.2: 12.02 J |
| nut-sear Hertz | 1373.7 MPa | 3000 MPa | 54 % |
| cam dry-fire EA limit (TENS-OPT) | band top 270.2 kN | 266 kN | −1.6 % (unchanged from STR-SIZE §5; the dry-fire loads themselves fall 10–20 %) |
| strings (STR-SIZE factors) | 154 gr Tp 617 N, dry fire at EA 270.2 Tp 774 N (E 35) | STR-SIZE sized on 797 / 965 N (E 40, ×1.201) | the loads fall, so the factors (≥ 2.95 shot, ≥ 3.2 dry) hold or improve |

**No margin fails.** One check turns FAIL: `latch_contact` R14 ("Latch results at solver step vs half step"). Its only
mismatch is the sear-break angle: 3.779541° at the step and 3.779785° at the half step. That is one unit of the
sear-break bisection lattice (2⁻¹² ° = 0.00024°). The nesting test allows 1e-9, and the half-step break lands one lattice
unit later because the bisection starts from a slightly different relaxed pose. Every other R14 quantity agrees, and the
break agrees to 0.0065 %. This is solver bookkeeping, not a margin. The check is left as it is (rule: never redefine a
check); see the ideas.

The energy floor is the only limit within 10 %. With the cords at the soft end of their EA range the 154 gr bolt keeps
0.8 %. The string length (twists) moves full-draw strain by only 0.007 % per mm of primary (draw_force probe,
`scratch/strmodel/retune.py`: −0.7 mm per half gives 0.754 %, +0.2 J), so reaching 0.77 % again would take about 3 mm
per half. That is a tuning idea, not done here.

## 6. CAD (`docs/cad/STR-MODEL.md`)

- Tool updated:
  - `string_paths.SIZED`: every path radius is the groove bottom plus that seat's offset; the Load nut bend is the served
    cord round the NutV2 R0.5 roll-out;
  - `string_geometry.py`: `PRELOAD_DX = 0` (CAD-GND), the primary's build zones, a diameter per sketch;
  - `sw_build_strings.resize_string_part`.
- Lengths read back match STR-SIZE: eyes 36.24 / 53.25 / 55.60, Preload primary with eyes 601.74 (STR-SIZE 601.76).
- **LoadPrimaryString_ext redrawn and saved:**
  - 7 zone bodies, Ø2.673 / 1.895 / 2.673 / 1.895 / 2.673, eyes Ø2.117;
  - every sketch fully defined, lengths exact, part_check clean.
- **PreloadPrimaryString_ext:** SolidWorks stopped answering during the resize: CPU busy, "not responding", more than
  45 min. It was left running, not killed (DESIGN_LOCK §6), and the part was not saved.
- **Not done:**
  - the four cable parts;
  - the Preload parts' placement in A. Strings (still fixed at x +231.724; identity once their geometry is in B);
  - the PX2 rebuild;
  - **the interference table at brace and full draw.**

## 7. Round 2: still blocked by SolidWorks

SolidWorks was still frozen in round 2 (PID 17156, not responding, sw_ping fails). Nothing was changed in the CAD.
The twin part (sections 1–5) is complete and its targeted tests pass. The new CAD snapshot is now classified in
`data/cad_snapshots/classification.json`, so `test_drift` passes (before, the unclassified snapshot made the CLI exit with 3).
What is left is the CAD work only (`docs/cad/STR-MODEL.md` "To finish"): five part redraws, the Preload placement,
the PX2 rebuild and the interference table. That is about one session once SolidWorks has been restarted.

## 8. Split (coordinator 12-06 07:50, option a)

STR-MODEL is submitted as the twin half only (`p2_sized`, sections 1–5). The CAD half (the other five string and
cable parts at the sized diameters, the Preload placement, the PX2 rebuild and the interference table) is task
STR-MODEL-CAD; its steps are in `docs/cad/STR-MODEL.md` "To finish". The CAD was not touched in this round.

## Decisions

1. **The sized strings go in a new build `p2_sized`; `p2_pick` and `p2_pick_strbal` stay as they are.** Alternative:
   edit `p2_pick`. Rejected: `test_build.py` (p2_pick differs from strbal only in the shot), `test_service.py` (default
   EA 300) and the viewer self-tests pin p2_pick's numbers, and no test may be edited for this task. A new build disturbs
   nothing and keeps the before/after comparison live.
2. **The front page stays on `p2_pick`.** `tests/test_api.py` pins the redirect. `p2_sized` is in the Build selector.
   Switching the front page is a one-line change plus that test line, for Gabriel or the coordinator.
3. **Strings at STR-SIZE's build lengths (matched at brace), not at the CAD Load pose.** The Load-pose convention, on
   the deeper tracks, shortens the cable by 1.12 mm that nobody would build. It pushed strain to 0.7702 % and brace Ts up
   9 %. The brace match is how the strings are made (STR-SIZE §4).
4. **The cam and track correction uses concentric offsets of cam D's segments** (arcs r − δ, lines shifted with their
   arc), not a polyline normal offset. It is exact for a tangent chain, and the R11 result (10.621) matches STR-SIZE.
5. **Primary mass: the uniform density of equal kinetic energy (4.42 g/m), not the length average (4.79).** The shot
   model takes one density per run, and the served centre moves with the nock. The difference is under 0.1 % on speed
   (mass alone moves speed +0.1 to +0.2 %).
6. **The shot's nut-held energy goes on STR-SEAT's nut seat** (`shot_nut: "seat"`). STR-SEAT kept BAL-04's Ø3 nut kink
   only to keep p2_pick comparable with strbal. That reason does not apply to the new build.
7. **The R14 FAIL is reported, not fixed.** Changing the check's 1e-9 nesting tolerance would redefine a check.
8. **CAD: `PRELOAD_DX = 0` and the Preload parts are to be placed at identity in A. Strings, fixed rather than mated**
   (CAD-STR decision 6: a fix has no mate to break). Not applied yet (section 6).
9. **SolidWorks not killed.** DESIGN_LOCK §6 says a frozen SolidWorks is the coordinator's, and the stop rule says stop
   when it stops answering.
10. **Round 2: the task is split rather than started again.** The twin half is finished and tested. The CAD half
   (STR-MODEL-CAD) waits for a restarted SolidWorks. Alternative: keep the whole task open. Rejected: the twin
   results (`p2_sized`) don't depend on the CAD, and the CAD doesn't change them.
11. **The new snapshot is classified as "not read yet"**, the same way as CAD-STR's. A snapshot under
   `data/cad_snapshots/` must have a classification entry, and this one feeds nothing in the twin.
12. **CAD-GND note on `P_TO_B_X_OFFSET = 5.24` moved from `px2_twin/core/frames.py` to `AGENT_GUIDE.md`.** `frames.py` is SHA-256-pinned in `data/validation.json` via `cad_import.py` for every sim; even a comment dropped `shot_energy` and `stow_kinematics` from `audited` to `changed` and failed `tests/test_validation.py::test_real_shot_energy_mesh_edit_drops_the_flag`. Alternatives: edit the test or hand-edit `data/validation.json` (both forbidden by DESIGN_LOCK §1 and `test_real_registry_hashes_are_the_audited_bytes`). Reverted `frames.py` to its audited bytes and placed the note in `AGENT_GUIDE.md` §1 (DESIGN_LOCK §0).
