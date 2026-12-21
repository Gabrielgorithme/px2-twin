# TRIG-SELFHOLD: a half-pulled trigger is pushed back on every build tried; new release-block face saved in the CAD

## Result (session 3, 2026-12-21: snapshot classified for the drift check, nothing else changed)
Status: ready.
- **Saved in his CAD** (his yes 21:10, "Yes, apply it and show me after"): `TriggerReleaseBlock` only, roller face R6 to R4 and
  leaned 1.5 deg. Halves, sear, frozen nut, `PX2.SLDASM`: hashes unchanged. Read back; PX2 opens with 0 errors, 0 interference.
- **Right model:** SEAR-CAD's geometry, not the twin's; the twin's sear is turned 3.08 deg off the CAD (split below).
- **Least hold, 331 N mu 0.30, rest -0.80: -1.21 deg** (was -0.49), target -0.8 (-0.9 with the new block's own scatter).
  Worst of 16 tolerance draws -0.62 (was 0.00); -0.50 with the rest 0.1 light (estimate; was +0.10).
- Lightest pull 13.2 N (real limit 10; the 15 N target is still missed, was 10.7). Travel 3.32-4.15 deg (guideline 4,
  was 3.16-4.09). Over-travel need unchanged. Block contact u 0.84 at 600 N, the governing margin (hand, Hertz).
- Coordinator's checks: no inside corner on the block; roller clears the halves by 0.39 mm over the swing (0.28 before); wall
  at the dowel hole u 0.46 static at 600 N, lower than the old block's 0.48.
- The runs use outlines cut from the SolidWorks copy; the saved part's STEP equals it. All simulated unless said.

Auditor first: `docs/cad/TRIG-SELFHOLD/CHANGE_LOG.md`; `cheek_strip()` in `cad_shape.py` (why the cheeks are taken off
the contact outline); `selfhold.json` `grid.copy`, `tolerances_331N_mu030`.

## Numbers
| Quantity | Old block | New block | Limit / target | Label |
|---|---|---|---|---|
| Hold at half travel, 331 N mu 0.30, rest -0.70 / -0.80 / -0.90 | -0.39 / -0.49 / -0.59 | -1.10 / -1.21 / -1.33 deg | ≤ 0 (ledger #3, real); target -0.8 at -0.80 | simulated |
| same, 408 N | -0.71 / -0.81 / -0.91 | -1.42 / -1.54 / -1.66 | same | simulated |
| Hold at half travel, mu 0.05 / 0.15 (331 N, rest -0.70) | -0.69 / -0.59 | -1.41 / -1.30 | same | simulated |
| Worst of 16 tolerance draws, rest -0.80 | 0.00 | -0.62 | ≤ 0 | simulated, assumed bands |
| Hold at latch, 331 N, rest -0.70 to -0.90 | -4.42 to -4.84 | -5.89 to -6.39 | ≤ -2 (ledger #3, real) | simulated |
| Pull, 331 N mu 0.05, r 38, rest -0.70 / -0.80 | 10.7 / 11.1 N | 13.2 / 13.6 N | ≥ 10 real, 15 target (ledger #1) | simulated |
| Shortest travel (408 N mu 0.05, rest -0.70) | 3.16 deg | 3.32 deg | ≥ 1.5 (ledger #4, real) | simulated |
| Longest travel (331 N mu 0.30, rest -0.90) | 4.09 deg | 4.15 deg | ≤ 4 guideline (ledger #4) | simulated |
| Trigger angle the roller needs / margin to the stop, 2D | 19.85 / 0.71 deg | 19.85 / 0.71 deg | not below today's (0.74 on the meshes) | simulated |
| Roller on 7075 block, 600 N | 812 MPa, u 0.76 | 890 MPa, u 0.84 | 1063 MPa (2.31 x 460), u ≤ 0.85 | hand (Hertz) on simulated load |
| Wall at the dowel hole, 600 N, latched | 219 MPa, u 0.48 | 210 MPa, u 0.46 | 460 MPa | simulated, two densities within 0.3 % |
| same against 338 MPa (cautious: fatigue at 600 N) | u 0.65 | u 0.62 | u ≤ 0.85 | simulated |
| Dowel hole to roller face | 0.48 mm | 0.41 mm | - | computed |
| Roller to trigger halves / sear arm to cheek, least over the swing | 0.28 / 0.74 mm | 0.39 / 0.82 mm | > 0 | simulated, rigid |
| Pull at 600 N mu 0.30, r 38 | 20.3 N | 25.6 N | ≤ 45 guideline | simulated |

- **The wall is thinner but not worse:** the latched roller presses 0.8 mm above the thinnest spot and moves away from it as the
  trigger is pulled; its load goes into the pocket's back. Model: 0.5 mm slice, plane strain (`fe_block.json`).
- **The foot step:** below z -0.75 the cheeks now stand up to 0.2 mm ahead of the block, but only at |y| > 3.5. The roller ends
  at |y| 3.0, between sear arms that start at 3.5, so it can't reach them.
- On both blocks the roller can touch the halves only with the sear 0.5 deg or more past its CAD pose (closed side) and the trigger pulled over 19 deg.
- Tolerance draw 13 reports the string squeezed between nut and slider at cocking on both blocks: not the block's doing.
- At the latch the load now lifts the block off its foot by 3 % of the contact force (13 N at 600 N): a friction of 0.03 on
  the back holds it, and the dowel is behind it. Hand.

Twin to SEAR-CAD's quoted -0.77, split: sear angle -0.49, rest -0.95 instead of -0.80 -0.15, reading the last sample
instead of exactly half travel -0.11, sear spring -0.02, block outline 0.00, sear deflection +0.03, stops 0.00 deg.
Half step moves the hold by ≤ 0.001 deg. Study and target: `docs/trig_selfhold/study.md`; shapes compared: `selfhold.json`.

## Build-spec values that differ from his CAD (not applied, CAD-RESYNC-NEXT)
| `p2_pick_latch_spec.json` / part map | Old | New |
|---|---|---|
| `cad_contact` block face: radius; centre in frame B | 6.0; (-193.081, -1.433) | 4.0; (-194.946, -0.704) |
| `cad_contact.py` `FACE_R_MM`; `extract` must also drop `cheek_strip()` | 6.0 | 4.0 |
| `cad_contact.sear_ref_deg`, `partmap` sear `cad_pose.angle_deg` | 0.2902 | -2.7905 |
| `cad_contact.sear_trigger.dowel.c_rel_sear_B` | (-6.884, -8.587) | (-6.412, -8.944) |
| `profiles_rel_B.sear` | committed | turned 3.081 deg CCW about the sear pivot |
| Sim sear close stop / nut open stop | 2.0 / 46.0 deg | 5.31 / 51.6 deg (SEAR-CAD's stops) |

Without the `cheek_strip()` step the sim silently drops its exact roller contact on the new block (0 exact poses) and
reads the pull 1.3 N too high. The CAD guard will refuse the block (mass -3.0 %, over its 1 %) until that resync.

## Decisions
- 2026-12-21 Decided: judge on the CAD outlines with the sear set by its nose dowel and SEAR-CAD's deflection; alternatives the
  committed twin, SEAR-CAD's generated outline; why: it alone reproduces the CAD's three contacts.
- 2026-12-21 Decided: target -0.8 deg = roller friction 0.29 + root sum of squares of reading, tolerances, seating, model.
- 2026-12-21 Decided: change the block's face only, lean 1.5 / R4; alternatives a heavier rest, a weaker spring, the trigger
  halves, lean 1.0 / R4.5; why: smallest edit, one small part, same finger travel, more safety within the pull (Gabriel 12-14).
- 2026-12-21 Decided: contact outline without the cheeks outside the pocket; alternative the plain projection; why: the 6 mm
  roller never meets them, and the projection would put them on its path.
- 2026-12-21 Decided: applied to the CAD; the copy gave -1.21 deg and 13.6 N, inside the coordinator's stop lines (-0.8, 10 N).

## Open for Gabriel
Nothing to decide. Old against new: `docs/cards/TRIG-SELFHOLD_block.png`.
