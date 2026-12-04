# TENS-ROOT2 handoff: the Tensioner redesigned to pass (7075-T6, N4 solid root made real, wing grown round the leg end)

Status: **draft, in progress** (written after the first FE result; updated after every run).

Files (`docs/tens_root/`): `root2.py` (the series and load cases of this task, drives `root_fe.py`), `fe_runs2.jsonl`
(every run), `report2.py` → `report2.json` (convergence and margins), `geom_occ.py` (exact OCC solid; new parameters
`leg_len`, `r_low`, a per-centre `nose_r`), `clearance2.py` → `clearance2.json`. `docs/tens_opt/wing_geom.py`
`new_outline` takes the per-centre nose and the leg length (defaults unchanged).

Model as TENS-ROOT (`simulated` TET10 FE, nodal-averaged von Mises, E 68.9 GPa ν 0.33 `assumed`, linear: per-kN
stresses hold in 7075; rear block clamped by the handle cheek + mirror plane `assumed`; knob load = M6 shank bearing +
the cable-height couple through the flange and washer). Loads (TENS-ROOT, `simulated`, E40): (b) shot 1708 N, rear
stop 753 N, dry fire at the cam's limit EA 271 kN 1701 N; (c) 1830 / 805 / 1700 N (EA 266). Allowables `assumed`:
yield 7075-T6 503 MPa, 6061-T6 276 MPa.

## 1. Root front corner (TENS-ROOT §7 item 1)

TENS-ROOT's N4 had its lower block's front face at x −201.5 with the r_in fillet (R1.6) running round its sharp convex
plan corner (−201.5, 13.9): the fillet's toe there (1.6 mm about the corner) reached B(−201.03, 12.37), **0.15 mm past
the plate's front edge** (x −201.18 at y 12.37), so the fillet surface was cut by the plate's front face at a grazing
angle: a knife edge, the singular peak TENS-ROOT read (+16 %, +38 % per halving). Fix (`root2.ROOT_FIX`): the lower
block's front face moved back to **x −203.5**, so the fillet toe stays ≥ 0.7 mm behind the plate's front edge
everywhere; r_in 1.5 (one Ø6 R1.5 corner-radius cutter), the lower block's concave plan corner R3.0. Results: section 2.

## 2. Wing at the end of the take-up leg (item 2): options at (c), L0 (ranking; L0 reads 3 % high on the wing, TENS-ROOT §2)

(filled in below as the runs finish)

## Decisions

(filled in as made)
