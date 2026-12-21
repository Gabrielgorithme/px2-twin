# TRIG-SELFHOLD: the CAD-matched model leaves the self-hold short; a new release-block face fixes it, not yet drawn

## Result (session 1, 2026-12-21)
Status: needs_human (no design question: SolidWorks' MCP link did not connect in this session, "connection timed out
after 30000ms", tools absent on four later looks up to 21:45; lock 6 says stop and say so). SolidWorks was not opened or touched.
- **Which model is right: SEAR-CAD's geometry, not the twin's.** The twin's sear is turned 3.08 deg off the CAD: the part
  map's fit it uses is flagged in its own file (0.73 mm residual). Turned to the CAD's nose dowel, the sim latches at nut
  1.73 / sear 2.79 deg against 1.76 / 2.79 deg measured on the export (dowel-nut and roller-block touch within 0.001 mm).
- **Today's part, right model, 331 N mu 0.30:** hold at half travel -0.49 deg at rest -0.80, -0.39 at -0.70 (published:
  -0.03 / +0.07). Ledger #3 passes on perfect parts. Derived target -0.8: **short by 0.31**. Worst of 16 tolerance draws
  0.00, and +0.10 (estimate) with the rest 0.1 light: not pushed back.
- **Pick `t1.5_r4`: only the block's roller face changes** (R6 to R4, leaned; release arc, trigger halves, nut untouched).
  Hold -1.21 (-1.09 at rest -0.70, worst draw -0.72), travel 4.04 deg (3.99 today), pull 13.6 N (11.1), over-travel
  need unchanged, block contact u 0.84 at 600 N. All simulated (u by hand), on computed outlines, **not on a CAD copy**.
- Gabriel's yes for the CAD edit is on file (`TRIG-SELFHOLD-CAD.answer.json`, 21:10, option 0: "Yes, apply it and show me
  after", if the right model shows the margin is really short).

Auditor first: `selfhold.json` `sear_ref` and `gap_331N_mu030`; the tolerance bands (assumed) that make the target.

## Numbers
| Quantity | Today | New face | Limit / target | Label |
|---|---|---|---|---|
| Hold at half travel, 331 N mu 0.30, rest -0.70 / -0.80 / -0.90 | -0.39 / -0.49 / -0.59 | -1.09 / -1.21 / -1.33 deg | ≤ 0 (ledger #3); target -0.8 at -0.80 | simulated |
| same, 408 N | -0.71 / -0.81 / -0.91 | -1.41 / -1.53 / -1.65 | same | simulated |
| Least hold at mu 0.05 and 0.15 (331 N, rest -0.70) | -0.69 / -0.59 | -1.40 / -1.30 | same | simulated |
| Worst of 16 tolerance draws, rest -0.80 | 0.00 | -0.72 | ≤ 0 | simulated, assumed bands |
| Hold at latch, 331 N, rest -0.70 to -0.90 | -4.42 to -4.84 | -5.88 to -6.38 | ≤ -2 (ledger #3) | simulated |
| Pull, 331 N mu 0.05, r 38, rest -0.70 / -0.80 | 10.7 / 11.1 N | 13.2 / 13.6 N | ≥ 10 real, 15 target (ledger #1) | simulated |
| Shortest travel (408 N mu 0.05, rest -0.70) | 3.16 deg | 3.31 deg | ≥ 1.5 (ledger #4) | simulated |
| Longest travel (331 N mu 0.30, rest -0.90) | 4.09 deg | 4.14 deg | ≤ 4 guideline (ledger #4) | simulated |
| Trigger angle the roller needs / margin to the stop, 2D | 19.85 / 0.71 deg | 19.85 / 0.71 deg | not below today's (0.74 on the meshes) | simulated |
| Roller on 7075 block, 600 N | 812 MPa, u 0.76 | 890 MPa, u 0.84 | 1063 MPa (2.31 x 460), u ≤ 0.85 | hand (Hertz) on simulated load |
| Pull at 600 N mu 0.30, r 38 | 20.3 N | 25.5 N | ≤ 45 guideline | simulated |
| Dowel hole to roller face | 0.48 mm | 0.41 mm | - | computed |

Twin to SEAR-CAD's quoted -0.77, split: sear angle -0.49, rest -0.95 instead of -0.80 -0.15, reading the last sample
instead of exactly half travel -0.11, sear spring -0.02, block outline 0.00, sear deflection +0.03, stops 0.00 deg.
Half step moves the hold by ≤ 0.001 deg. Data: `docs/trig_selfhold/selfhold.json`; study and target: `study.md` there.

Shapes compared (hold / travel / pull floor, rest -0.80): lean 0.7 R5 -0.82 / 4.03 / 12.2; lean 1.0 R6 -0.96 / 4.46 / 12.7;
lean 1.0 R4.5 -0.97 / 4.00 / 12.8; lean 1.5 R4 -1.21 / 4.04 / 13.6. No new shape: weaker spring (115 N mm) -0.83 / 3.66 /
10.6 N, a new spring with the pull near its minimum.

## CAD edit to draw (TriggerReleaseBlock only, frame B x, z at the CAD pose)
| Dimension | Old | New |
|---|---|---|
| Roller face radius | R6.0 | **R4.0** |
| Face centre to release-arc centre | 4.50 | **2.50** mm |
| Direction, release-arc centre to face centre | -23.08 deg | **-24.47 deg** (0.5 deg moves the latch hold 0.15 deg) |
| Face centre | (-193.081, -1.433) | (-194.946, -0.704) |
| Release arc R1.5, centre (-197.221, 0.331); spine, back, foot, dowel hole | unchanged | unchanged |
| Face at the block's foot (z -1.42) | x -199.08 | x -198.88 (0.2 mm comes off) |

## Build-spec values that differ from his CAD (not applied, CAD-RESYNC-NEXT)
| `p2_pick_latch_spec.json` / part map | Old | New |
|---|---|---|
| `cad_contact.sear_ref_deg`, `partmap` sear `cad_pose.angle_deg` | 0.2902 | -2.7905 |
| `cad_contact.sear_trigger.dowel.c_rel_sear_B` | (-6.884, -8.587) | (-6.412, -8.944) |
| `profiles_rel_B.sear` | committed | turned 3.081 deg CCW about the sear pivot |
| Sim sear close stop / nut open stop | 2.0 / 46.0 deg | 5.31 / 51.6 deg (SEAR-CAD's stops) |

## Decisions
- 2026-12-21 Decided: judge on the CAD outlines with the sear set by its nose dowel and SEAR-CAD's deflection; alternatives the
  committed twin, SEAR-CAD's generated outline; why: it alone reproduces the CAD's three contacts.
- 2026-12-21 Decided: target -0.8 deg = roller friction 0.29 + root sum of squares of reading, tolerances, seating, model.
- 2026-12-21 Decided: change the block's face only; alternatives a heavier rest (costs over-travel margin), a weaker spring
  (pull), the trigger halves; why: smallest edit, one small part, same finger travel.
- 2026-12-21 Decided: lean 1.5 / R4 over lean 1.0 / R4.5; both meet the target; why: Gabriel 12-14, more safety within the pull.
- 2026-12-21 Decided: not to start the MCP server by another route; the lock's rule for a silent link is to stop.

## Next steps
1. With the MCP answering: `copy_to_scratch`, edit the block's sketch with the table above, fully defined, read the pocket and
   sketch first; interference over the whole swing, `flat_mill_check`, the 0.41 mm wall at the dowel hole.
2. Outlines from that copy's export with `px2_twin/cad_outline.py`; re-run `python docs/trig_selfhold/selfhold.py run
   grid:<shape>+pull:<shape>+cap:<shape>+tol:<shape> 4` and `overtravel.py` on them (about 15 min). Raw rows of this session:
   `audit_out/trig_selfhold/rows.jsonl` (ignored by git).
3. His yes covers the apply: backup zip `C:\Users\gabri\OneDrive\PX2\_backups\PX2_backup_2026-12-21_TRIG-SELFHOLD_run2.zip`,
   edit, save, reopen, read back, hashes. Before (unchanged today): TriggerReleaseBlock c80353586f05261b, TriggerLeft
   5c3d7d5da92efa46, TriggerRight db2387165e2078f6, Sear adea466f7b8d51fc, NutV2 9614f194cbad90b3.
4. Redraw `docs/cards/TRIG-SELFHOLD_block.png` (`card.py`) from the saved CAD.

## Open for Gabriel
Nothing on the shape. Old against new: `docs/cards/TRIG-SELFHOLD_block.png`.
