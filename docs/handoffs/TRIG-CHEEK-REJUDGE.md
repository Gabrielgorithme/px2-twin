# TRIG-CHEEK-REJUDGE: the cheek beside the release dowel is at u 0.41 with the block in its pocket; no CAD change

## Result (session 2, 2026-12-22)
Status: ready.
- **u 0.41 at the 600 N string** (188 MPa against 460, N_st 420.4 N on the block saved 12-21), 0.28 at 408 N, 0.23 at 331 N. Contact FE of
  TriggerLeft, dowel and release block from their saved STEPs. His CAD is unchanged.
- **What changed is the load path, not the strength case.** The old 0.967 sent the whole N_st through the Ø1 dowel, off the pocket. The
  roller presses the block *into* its pocket, so the FE puts 8 % of N_st on the dowel (34 N, up the back, not toward the thin edge).
- **If the whole N_st did reach the dowel, the cheek would yield:** linear peak 2170 MPa; plastic strain 3 % through the thin edge, 7 % at the
  hole. No collapse up to 600 N in the model, which has no strain limit. The old hand bound was too kind to that case: on today's shape and
  load it reads u 1.00. The dowel is a retainer, not a backstop.
- **Not covered by the 0.41:** (1) the sharp edge of the hole mouth, 232 MPa and +31 % on the finer mesh, not converged; (2) a seized roller
  (friction 0.30) with a slippery pocket: 483 MPa, u 1.05. It needs pocket friction of about 0.08 to be back at 0.85.
- `rows.json`: new active row `trigger_cheek_seated_fe`; the old row stays as a reference row. No test was edited.
- **Session 2 (merge failure):** the new row's `valid_for` matched no phase of the twin's `PHASE_MAP`, so the timeline answered 400. It now starts
  "trigger pull (latch_contact N_st)" like the row it replaces. Stress, limit and u unchanged.

Auditor first: `cheek_fe.py` `seated()` and `roller_force()` (the load path), then the mesh limits below.

## Numbers
All simulated, CalculiX, frictionless pocket, loosest fit (hole 1.010, dowel 1.002, engagement 1.00). Files in `docs/fe/trig_cheek/`.

| Quantity | Value | Limit / target | u | Label | Case in `cheek_fe.json` |
|---|---|---|---|---|---|
| Cheek, 0.1 mm off the hole wall, N_st 420.4 N | 178 MPa, 188 with the mesh factor | 460 (ledger #24) | **0.41** | simulated, roller friction 0.05 assumed | `s_420.4_100_5` |
| same, 408 N string (N_st 285.7) | 121, 128 with the factor | 460 | 0.28 | same | `s_285.7_100_5` |
| same, 331 N string (N_st 235.5) | 105 | 460 | 0.23 | scaled from the 600 N case | - |
| Thin edge toward the roller, 420.4 N | 142 MPa or less | 460 | 0.31 | simulated, one density | `s_420.4_100_5` |
| Seized roller, friction 0.30 | 483 MPa | 460 | 1.05 | simulated, one density | `s_420.4_100_30` |
| Whole N_st on the dowel, linear | 2170 MPa at the mouth | 460 | 4.7 | simulated, one density | `e_420.4_110` |
| same, yielding at 460 | plastic strain 3.3 % mid-edge, 7.4 % at the hole | - | - | simulated, one density | `p_420.4_110` |
| Old hand bound, N_st 385.4, ligament 0.375 | 256.6 MPa | 265.4 | 0.967 | assumed (hand) | `block_geom.py` |
| Same formula, today's 420.4 N and 0.395 mm | 266 MPa | 265.4 | 1.00 | assumed (hand) | - |

- **Shape (step 1):** the row describes the strip between the dowel hole and the cheek's edge on the roller side. It is 0.395 mm on the saved halves; the row's 0.375
  is TRIG-FIX's outline. Read from `TriggerLeft_saved.step` and `TriggerReleaseBlock_saved.step`; the SolidWorks files still have the hashes in
  those tasks' change logs (938ab52d, c3b38581, 267a52c5), so SolidWorks was not opened.
- **Mesh:** the seated model has one mesh (0.10 mm at the hole, 26 052 nodes); finer ones lost contact and did not solve. Convergence comes from a dowel-only model at 0.12 and
  0.07 mm (16 899 / 22 754 nodes): 0.1 mm off the wall +5.6 % per newton, just over the 5 % rule, so the 188 MPa includes that factor. The mouth edge rises 31 %.
- **Why the dowel gets so little:** at the latch the contact normal points into the pocket back, 1.8 deg up it (3 % of N_st). The force lands inside the backed length for
  every friction from -0.30 to +0.30, so the block does not tip and nothing lifts it toward the thin edge. Further into the pull the push turns toward the
  foot: with friction 0.05, 8 % of N_st up the back at the latch, 2 % toward the foot at half pull, 11 % at the end (`fe_block.contacts`). So the
  latch is the worst pose for the dowel, and the row is safe to use through the pull.
- **Friction is on the safe side:** 0.05 on a needle roller is 10 times TRIG-SELFHOLD's assumed 0.005, and the pocket is given none.
- A higher reading, 331 MPa (u 0.72), sits on the pocket's sharp floor corner under the block's end, 1.4 mm from the hole wall: a modelling corner, one density, not this check.

## Decisions
- 2026-12-22 Decided: judge the cheek with the block seated; alternative the row's bound (whole N_st on the dowel); why: the bound's load path cannot occur, and the string stays at 600 N.
- 2026-12-22 Decided: N_st 420.4 N, not the row's 385.4; why: it is the 600 N value for the block now in the CAD (TRIG-SELFHOLD).
- 2026-12-22 Decided: quote the stress 0.1 mm off the hole wall; why: the mouth is a sharp edge whose stress grows with the mesh.
- 2026-12-22 Decided: no CAD edit; why: step 3 applies only above 0.85.
- 2026-12-22 Decided: keep the old row as an inactive reference; alternative overwrite it; why: its test still checks TRIG-MFG's numbers.
- 2026-12-22 Decided: place the row in the trigger pull and release, by its text; alternative a new `PHASE_MAP` entry that also colours the latched phases; why: same phases as the
  row it replaces, and `test_effort_timeline.py` holds the trigger rows to the pull.

## Next steps
None for the cheek. The three sibling rows (`trigger_cheek_bearing`, `release_dowel_shear`, `release_dowel_bending`) still use the bound; at 420.4 N the bending row reads u 0.89.
