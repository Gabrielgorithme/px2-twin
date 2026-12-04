# AS-SIZE-FE: AS-SIZE's hand sizing checked part by part against 3D FE

Status: in progress (written early, kept current). Last update: knob L0, clamp L0 (rejected pin model) done;
knob L1 and clamp L0b running.

Scope: every part AS-SIZE sized (`docs/handoffs/AS-SIZE.md`) except the Tensioner (TENS-ROOT2 has it).
Scripts and results: `docs/as_size_fe/` (`hand_xcheck.py` -> `hand_xcheck.json`: loads and hand rows;
`knob_fe.py` -> `knob_fe.jsonl`; `clamp_fe.py` -> `clamp_fe.jsonl`; `common.py`).

## Loads (`simulated`, BAL-03 lumped model via TENS-OPT `dryfire_r02.json`; E40 = E35 x 40/35 `assumed`)

Worst knob setting on the slot, (c) B(−196.95, 39.99):

| case | Tp, N | Ts, N | axle, N | clamp (both limbs), N |
|---|---|---|---|---|
| 154 gr shot E40 | 848.5 | 1829.8 | 2297.9 | 1985.0 |
| rear stop E40 | ≤ 600 (string-force hard limit) | 805 (TENS-ROOT) | 879.8 | 879.8 (2 × 367 N axial per limb, STR-08, full-draw direction) |
| one dry fire at the cam's limit, EA 266 kN (E35) | 787.0 | 1699.6 | 2129.6 | 1841.6 |

## Progress notes

- Cam roots: no new FE. The R0.2 FE (CAD-A) is converged (post 602.3 / 598.7 / 603.1 MPa per kN over three meshes,
  H1 298.8 / 296.0), linear, and its load direction is set by the cam's own groove (the lead to a fixed point in
  the cam frame, `cam_h1_fe.py`), not by the knob: moving the knob to (c) changes only the tension. TENS-OPT's
  scaling holds. Read at E40 / (c): **H1 boss root 541 MPa, margin 0.93; post root 512 MPa, 0.98** on a 154 gr shot.
- CableKnob L0 (full knob, 83 k tets, 1.8 GB): under the cable eye the peak is on the groove's upper flank at the back,
  97 MPa per kN (rope wrap, uniform in angle) / 122 (cos law); the screw's preload puts 59 MPa per kN at the
  countersink's lower edge. With preload the knob's margin depends on how hard the M6 is tightened.
- LimbClamp L0 with the pin as springs over the whole half-bore: rejected. Every high peak (237–365 MPa per kN of clamp
  load) sat at the half-bore's blind end or at the split face, where the bilateral springs pulled on the unloaded
  side and met sharp CAD corners. Re-run with the pin touching only its loaded arc and its own length (L0b).
