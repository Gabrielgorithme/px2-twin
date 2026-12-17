# SEAR-7075D: can the all-7075-T6 sear pass every row? R3 + Carbon's 12-17 ideas (study, 2026-12-17)

Study only: no CAD, no SolidWorks, the nut untouched, no limit lowered, no check redefined. SEAR-7075C's files are
untouched; everything new is in `docs/sear_7075d/`. Labels on every number: simulated (twin / CalculiX / time
simulation), hand, estimate, assumed.

## Plain answer (for Gabriel)

**Not yet: no.** An all-7075-T6 sear that you machine yourself (three plates as today, stock hardened pins, dowels,
needles, bush and axle) passes every **sear** row with margin once two small changes are made, but two parts of the
R3 route are not finished, so I cannot say "passes every row" today:

1. **The pivot bore (S12), the row SEAR-7075C left at the line: now solved.** The first converged 3D CalculiX run of
   today's sear in 7075 gives **471 MPa** against 460 (u 1.02: it fails, slightly). The cause is the Ø3 pin, which is
   held only by the frame plates (from 0.25 mm outside each cheek): it tilts and loads the outer edge of the cheek
   bores (314 MPa at the inner cheek face rising to 493 MPa at the outer face). **A Ø6.0 × 0.15 mm boss on the outer
   face of each cheek, round the pivot bore**, lengthens the bore towards the frame plate: **S12 drops to 396 MPa
   (u 0.86, refined; 404 coarse)**. Carbon's one-piece hub (1A) gives the same (397 coarse), so it is
   not needed; a bigger pin or a pressed bush (1B, 1C) is impossible (the nut-slot floor is 3.05 mm from the pivot
   centre: a Ø4 or Ø4.5 bore leaves less than the 1.5 mm wall).
2. **The latch at your machining tolerance (Wide bands): passes** with the axle moved 1.00 mm along the force line
   (SEAR-BUSH design "v −1.00", lobe trim c 5.49°, spring offset s −31.2 N·mm) and the trigger rest moved to −1.55°
   (from −0.80°). Over 12 full Wide draws in the latch twin: creep worst 3.79° (limit 4.0), pull floor worst 17.4 N
   (limit 15), R3 engagement 0.841-0.938 mm (0.8-1.0). Today's v −0.52 / rest −0.80 fails at Wide (floor 14.9 N,
   creep 3.97°). All simulated; 12-draw samples, not bounds.
3. **The trigger hook is drawn and packaged but fails its FE.** The hook is a cantilever from the belly under
   the trigger arm; the channel for the 4.0 mm TPU liner ends in an R1.0 corner at the hook's lower end, and there the
   backing bends: 2D FE (one trigger half, lips left out) **1363 MPa at 600 N with a 3.0 mm backing, 692 MPa with
   6.0 mm (contact start), 490 / 634 MPa with 9.0 mm (start / deepest contact)**, against 460. A hand
   section check says the lips add little at that section (section modulus 69 vs 63 mm³). Past 6 mm the stress falls much more slowly than the backing grows: the R1.0 channel end
   governs. Next: a full-round channel end (Ø4 end mill, R2.0) on the 9 mm backing, or a hook rooted at both ends.
   The hook has room on the outside (no clearance changed from 3.0 to 9.0 mm of backing); the frame-plate envelope
   there needs a check against today's frame CAD (next steps).
4. **The sear's close stop (needed once R3 deletes the upper stop sleeve) has no working form yet.** SEAR-7075C's bare
   Ø3 dowel at B(−202.0, 14.0) closes at +2.26°, *below* the +2.8° latch: it would hold the sear off its latch. No
   full-width Ø3 dowel near the lobe meets it 1.9-2.6° past the latch without blocking the opening or sitting on a
   face the lobe slides along (tolerance swing 3.3° per 0.05 mm). It needs a small radial ear on the lobe for the stop
   to hit squarely (next steps).

Everything else in the R3 route passes with margin on the 4.0 mm liner (table below): TPU strain 0.34 / 0.41 against
0.40 / 0.60, needles, axle, 7075 lugs, lock pin, the trigger pivot pin and its plate holes, the 2.94 mm neck, the
clearances at Wide (0.26 mm worst against 0.2). The finger drag pulse is small: the stop lasts 0.2-0.3 ms (not
1-2 ms), the forward pulse on the finger is at most 69 N averaged over 0.1 ms in the worst spin case, and its mean
over the stop is about zero or rearward (into the pull); the trigger moves forward 0.08° at most. You will not feel it
next to the 15-45 N pull.

**Closest design today:** R3 with the 4.0 mm liner + pivot bosses + v −1.00 / rest −1.55. The rows that still stop it
are the hook root (needs a full-round channel end on the 9 mm backing or a two-ended hook, then FE) and the close stop (needs its form). Neither is a 7075
problem of the sear: both are new parts of the R3 route.

![outlines](../sear_7075d/outlines.png)

`docs/sear_7075d/outlines.png`: frame B, trigger at rest, sear latched. Grey: today's trigger half (CAD-D3 outer face)
and sear plates. Blue: the hook body (backing + belly + lips, 7075, here with 3.0 mm backing); orange: the TPU liner;
dashed purple: SEAR-7075C's floating hook sketch; circles: the bush latched, at first contact (−34°) and deepest
(−43.3°, 600 N softest reel); red: SEAR-7075C's close-stop dowel (closes below the latch).

## One-page table: nominal and stacked margins (design: R3, 4.0 mm liner, bosses, v −1.00, rest −1.55)

Wide = TRIG-CHK1's Wide bands (outline ±0.05, holes ±0.04, seats ±0.03, faces ±0.08, play 0.008) as your home-CNC
tolerance, ±0.1 mm on garage-cut hardened lengths and the printed liner; D12 = SEAR-BUSH / TRIG-HOLD's basis.

| Row | Limit | Nominal | Wide stacked | D12 stacked | Verdict | Label / source |
|---|---|---|---|---|---|---|
| Creep (break angle, 517 N μ0.30; 600 N lower) | ≤ 4.0° | 3.293° (600 N: 3.195°) | **3.788°** worst of 12 | D12_CREEP | pass, 0.21° | simulated, latch twin `latch_wide.py` |
| Pull floor (517 N μ0.05) | ≥ 15 N | 19.96 N | **17.36 N** worst of 12 | D12_FLOOR | pass, 2.4 N | simulated |
| Pull cap (600 N μ0.30 upper) | ≤ 45 N | 36.2 N | ≈ 38 N | — | pass | simulated (nominal), estimate |
| R3 engagement | 0.8-1.0 mm | 0.908 | **0.841-0.938** | D12_R3 | pass, 0.041 mm | simulated |
| S12 pivot bore, 600 N (with bosses) | 460 MPa | **396** (404 coarse) | ≈ 435 with hole/outline tolerance (+≈10 %, estimate) | ← | pass, u 0.86 (0.95 stacked) | simulated (CalculiX 3D, contact) |
| S12 today's sear (no boss) | 460 MPa | **471** (493 coarse) | — | — | fails, u 1.02 | simulated |
| S9 upper cheek / F3 nose hole, 600 N | 460 / 369.8 (25k) | 374 / 313 (SEAR-7075C 2D) | +≈5 % (estimate) | ← | pass, u 0.81 / 0.85 | SEAR-7075C, carried |
| TPU strain 408 N floor reel (stiff) | ≤ 0.40 | 0.339 (0.231) | 0.344 at t 3.9 | ← | pass, 14 % | simulated (time sim, Winkler law) |
| TPU strain 600 N floor reel (stiff) | ≤ 0.60 | 0.415 (0.281) | 0.421 | ← | pass, 30 % | simulated |
| Stop force, max (600 N stiff reel) | — | 912 N | — | — | — | simulated |
| Deepest sear angle vs leg reach −48.5° | ≥ 1° | −43.28° (5.2°) | 3.6° | ← | pass | simulated + stack (hand) |
| Needles s0, worst reel (408 / 600 stiff) | ≥ 2 (SEAR-7075C) | 3.78 / 2.83 | ← | ← | pass | hand on simulated force |
| Ø2 axle bending, 408 stiff / 600 stiff | 700 / 1200 MPa | 571 / 765 | ← | ← | pass, u 0.82 / 0.64 | hand |
| 7075 cheek lug (fretting incl.) 408 / 600 | 334 / 460 MPa | 138 / 184 | ← | ← | pass, u 0.41 / 0.40 | hand |
| Lock-pin hole edge, 25k | 369.8 MPa | 63 | ← | ← | pass, u 0.17 | hand |
| Trigger pivot pin bending, 600 stiff | 1300 MPa | 551 | ← | ← | pass, u 0.42 | hand |
| Trigger pivot plate hole bearing (t 2.0 assumed) | — | 76 MPa | ← | ← | pass | hand, assumed plate t |
| Hook root, 600 N (3.0 / 6.0 / 9.0 mm backing) | 460 MPa | **1363 / 692 / 634** (9.0: start 490, deep 634) | — | — | **fails** | simulated (CalculiX 2D, one mesh) |
| Hook: trigger pivot bore, arm behind belly, 2.94 neck (9 mm backing) | 460 | 43 / 111 / 94 | — | — | pass | simulated (2D, one mesh) |
| Hook clearances: sear plates S3, bush S2, open rest | ≥ 0.2 mm | 0.84 / 0.61 / 0.54 | 0.56 / 0.33 / 0.26 | ← | pass | simulated sweeps + linear stack 0.276 (hand) |
| Hook clearances: nut sweep, coil, leg, tensioner, pin C | ≥ 0.2 | 3.35 / 15.7 / 10.2 / 17.7 / 23.7 | − 0.28 | ← | pass | simulated |
| Finger drag pulse (worst spin), 0.1 ms average | feel 15-45 N | ≤ 69 N fwd for 0.2-0.3 ms, mean ≈ 0 | — | — | no felt effect | simulated |
| Close stop at latch + 1.9..2.6° | — | no form found | — | — | **open** | simulated (2D scans) |

## 1. Pivot bore S12 in 3D (`pivot3d.py` → `pivot3d.json`)

Model (simulated, CalculiX through `tools/fe`, C3D10): half model (y ≥ 0, symmetry), today's three plates from SEAR-CHK's
CAD read-back (centre |y| ≤ 3.5, cheek 3.51-5.25, Ø1.5 lock pin fused), the Ø3 pivot pin in frictionless contact with
the bores (k = 3 E_steel; penetration ≤ 0.0012 mm), held rigidly by the frame plate from y 5.5 to 7.5 (assumed), the
nose dowel and axle tied to the cheeks and loaded between them; SEAR-7075C's 600 N μ0.30 latch set (pivot reaction
1274 N). S12 = max von Mises in the bore wall ring 1.49-1.65 mm, |y| 3.70-5.05 (0.2 mm off the faces, as FE-TRIG's mask).
Equilibrium error 0.9 %.

| Run | nodes | mesh at peak | S12 cheek interior | face edge | note |
|---|---|---|---|---|---|
| today, coarse | 56 140 | 0.33 mm | 492.8 | 551.7 | |
| today, refined (0.12 ball) | 65 420 | 0.23 mm | **471.3** | 553.0 | −4.4 %: converged within 5 % |
| one-piece hub + 0.2 bore chamfers (Carbon 1A) | 42 192 | 0.29 | 505 (0.4 mm off the chamfer root) | 583 | the chamfer moves the edge inwards: no gain |
| one-piece hub + bosses | 34 177 | 0.26 | 396.8 | 451 | |
| **today's plates + bosses** | 54 786 | 0.27 | **403.8** | 467.9 | the design |
| **today's plates + bosses, refined** | 63 877 | 0.21 | **395.8** | 493 (boss face) | −2.0 %: converged |

Along the bore (today, coarse): 314 MPa at the inner cheek face, rising steadily to 493 at y 5.0 and 552 at the outer
face: the pin tilts between the cheeks' load and the frame plate's hold; the centre plate bore carries almost nothing
(43 MPa). The boss puts 0.15 mm more bore next to the hold (and cuts the free span from 0.25 to 0.10 mm). Outside S12
the model also reads 771 MPa at the lock pin where it crosses the 0.01 mm plate gap (a fused-pin artefact, sharp;
SEAR-7075C's lock-pin rows stand) and 392 MPa (coarse) in the cheek at B(−200.0, 7.96) (S9 region; SEAR-7075C's 2D S9 374).

## 2. Latch at Wide and D12 (`latch_wide.py`, latch twin of SEAR-BUSH with the 7075 compliance)

Nominal grid (simulated, 7075 CAD-D2 compliance of SEAR-7075, 600 N offsets scaled with load):

| Design (v, lobe trim c, spring s) | rest | creep 517 μ0.30 | floor 517 μ0.05 | 600 μ0.30 | R3 |
|---|---|---|---|---|---|
| v −0.52 c 2.8 (today's SEAR-BUSH) | −0.80 | 3.411 | 17.10 | 3.284 | 0.892 |
| v −0.70 c 3.81 s −20.5 | −0.80 | 3.086 | 16.09 | 2.969 | 0.850 |
| v −0.85 c 4.65 s −25.8 | −0.80 | 2.783 | 15.46 | 2.719 | 0.816 |
| v −1.00 c 5.49 s −31.2 | −0.80 | 2.544 | 14.69 | 2.445 | 0.784 (fails R3) |
| v −0.52 | −1.10 | 3.711 | 18.94 | 3.584 | 0.937 |
| **v −0.70** | **−1.10** | **3.386** | **17.99** | 3.270 | **0.899** |
| v −0.85 | −1.10 | 3.083 | 17.18 | 3.019 | 0.866 |
| v −1.00 | −1.10 | 2.844 | 16.77 | 2.745 | 0.833 |
| v −1.00 | −1.40 | 3.144 | 18.89 | 3.045 | 0.883 |
| **v −1.00** | **−1.55** | **3.293** | **19.96** | 3.195 | **0.908** |

Wide, 12 full draws each (sear, trigger and pivot sample of TRIG-CHK1's Wide bands, SEAR-BUSH's method):

| Design | rest | creep worst (≤ 4.0) | floor worst (≥ 15) | R3 range (0.8-1.0) | verdict |
|---|---|---|---|---|---|
| v −0.52 (today's SEAR-BUSH) | −0.80 | 3.973 | **14.89** | 0.825-0.933 | **fails** (floor) |
| v −0.70 | −1.10 | 3.886 | 15.63 | 0.833-0.937 | passes, thin |
| v −1.00 | −1.40 | 3.637 | 16.29 | **0.816**-0.933 | passes, R3 thin |
| **v −1.00** | **−1.55** | **3.788** | **17.36** | **0.841-0.938** | **passes: the design** |

The rest trades creep against floor and R3 along a fixed line (floor − 5.5 × creep is about constant as the rest
moves); moving v further back opens the window but costs R3, and the heavier rest buys R3 back (+0.015 mm per 0.1°).
Rows: `latch_rows.json` (`latch_wide.py table`).

7075 itself costs little: +0.036° of creep over 4140 at today's design. The Wide failure of today's design is the
latch's tolerance sensitivity, not the 7075.

## 3. Trigger hook (`hook.py`, `hook_fe.py`)

Drawing-level description (frame B, trigger at rest; both trigger halves alike, mirrored about the split face):
- **Channel** for the liner: an arc concentric with the trigger pivot B(−215.89, 6.00), inner (bush side) radius
  R24.963, floor R28.963, from ψ −28.60° to −3.06° (ψ measured at the trigger pivot from +x_B), 3.5 mm deep from the
  split face in each half (7.0 wide), ends R1.0 (Ø2 end mill). Milled from the split face: setup 2 of each half.
- **Lips**: in the outer 1.75 mm of each half, the channel narrows to R26.163..R28.963 (lips 1.2 mm over the liner's
  inner face) to hold the liner sideways.
- **Backing**: R28.963 to R_o (3.0 mm: R31.963; 9.0 mm: R37.963; both **fail** at the channel end) over the same ψ.
- **Belly**: from the hook's lower end under the bush's path (top edge z −6.0), joined to the arm's lower edge (the line
  B(−208.0, −10.8)..B(−194.0, −2.5)) at x −199.90; bottom edge straight from the backing's lower outer corner
  B(−187.83, −9.30) (3 mm backing) to B(−208.0, −10.8); re-entrant corners R1.5. Away from the 2.94 mm neck at
  B(−200.09, −3.10) that carries the latch (2.9 mm). Outline: setup 1 (flat, outer face down), through.
- **Liner**: TPU (SEAR-7075C's reels), 4.0 × 7.0 mm arc strip, ±0.1 mm thickness (printed, assumed), seated in the
  channel, retained by the lips.
- Mass added: 3.8 g both halves (3.0 mm backing), 5.6 g (6.0 mm), ≈ 7.3 g (9.0 mm) (estimate).

Packaging (2D sweeps over the coupled trigger/sear states S1 latched, S2 trigger in take-up with the sear free, S3 the
trigger beyond the break and the sear opening to −43.3°): table rows above; the bush meets the liner at −33.5..−34°
by design. With today's plates an uncoupled all-angle sweep shows the sear touching the hook top: the coupled states
are the real ones (the trigger is past 2.0° whenever the sear is below −31°).

FE (simulated, 2D plane stress of one trigger half, CAD-D3 outer-face outline ∪ hook body, lips left out, bearing
patch ±6° at the contact direction, trigger pivot held, 1000 N reference, one mesh h 0.15): channel-end R1.0 corner
1503 (3.0 mm backing) / 763 (6.0 mm) / 541 (9.0 mm, h 0.14; 699 at the deepest contact) MPa per 1000 N → ×0.907 at 600 N (912 N stop). Everything else small: pivot bore
46-47, arm behind the belly 106-184, 2.94 neck 44-103 per 1000 N (the neck reads more as the backing grows). The first runs read 3718 MPa at a sharp corner the end
mill cannot leave and a notch where the belly met the real arm edge; both are now modelled with their radii.

## 4. Finger drag pulse (`stop_dyn.py` → `stop_dyn.json`)

Time simulation (simulated): sear + spinning bush (stick/slip traction, rolling resistance) + trigger + finger mass
0/5 g; liner 3.2 (validation against SEAR-7075C's static strains: 0.387/0.262/0.471/0.319 vs 0.388/0.263/0.471/0.320),
4.0, 4.5 mm. The stop lasts 0.19-0.32 ms. Bush spin at contact matched to rolling: the traction pulls the trigger
rearward (mean −25 to −38 N over the stop); zero spin: forward peak 12-21 N (0.1 ms average); reverse spin (worst):
forward peak 37-69 N, mean −1..−4 N, trigger moved forward ≤ 0.083° (≈ 0.04 mm at the finger). Against the 15-45 N
pull window (quasi-static) this is a sub-millisecond tap: not felt as a change in pull.

## 5. Close stop (`close_stop.py` → `close_stop.json`)

The close stop must meet the sear at latch + 1.9..2.6° (SEAR-BUSH keeps 1.97°), clear the opening to −44.3° and the
spring coil, leg and Tensioner by 0.2 mm. Results (2D sweeps on today's plates, simulated):
- SEAR-7075C's bare Ø3 dowel at B(−202.0, 14.0): closes at +2.26°, below the +2.8° latch (v −0.52): rejected.
- Collars on design S's existing hole B(−202.50, 14.18) (Carbon 4A): OD 3.0 never meets, OD 4.0 meets at 1.5° (below
  latch), OD ≥ 4.4 overlaps today's plates.
- Bare Ø3 dowels, 0.25 mm grid and a construction along the lobe's normals: only two families meet at latch + 2.25°;
  one sits where the lobe slides almost tangentially (latched gap 0.025 mm), the other blocks the opening at −17°.
- A pad grown on the lobe against a bare Ø3 dowel in design S's hole: meets at 6.13° (v −0.70: target 5.71-6.41) /
  7.83° (v −1.00: target 7.39-8.09), opening clear (−48.6°), coil/leg/Tensioner 1.51 mm, but latched gap 0.01 mm and
  3.3° per 0.05 mm: not robust.
**Open:** a radial ear on the lobe (a face pointing in the closing direction, at 6-8 mm from the pivot) for a dowel to
meet squarely: at r 7 mm, 2.25° = 0.27 mm of gap, ±0.38° per 0.05 mm.

## 6. Carbon's 12-17 ideas and R3

| Idea | Verdict | Why |
|---|---|---|
| R3 as is (3.2 mm liner, SEAR-7075C) | modified | strain 0.388 at the line; 4.0 mm liner kept (4B) |
| 1A one-piece hub, 10.8 continuous bore, 0.2 chamfers | rejected | 3D: chamfer moves the edge inward (505 MPa); the hub adds nothing over the bosses (397 vs 404) and needs 3 setups and a slotted block |
| 1A's raised boss pads (+0.15) | **kept** (as Ø6 × 0.15 bosses on today's plates) | S12 471 → ≈ 390 (3D) |
| 1B SF-1 3×4.5 bush pressed in the pivot | rejected | Ø4.5 bore leaves 0.80 mm under the nut-slot floor (R11 1.5) |
| 1C Ø4 pivot dowel | rejected | wall 1.05 mm under the nut slot (R11), six plates re-bored |
| 2A dorsal spine / single-setup bores | rejected | creep window is set by tolerance; 7075 compliance adds 0.04° only |
| 2B Δv −0.18 / Δrest −0.20 | **kept, modified** | v −1.00 with rest −1.55 (Δv −0.48, Δrest −0.75) passes Wide; the heavier rest buys back the R3 that v costs |
| 2C R14 shimmed release block | rejected | adds an adjustment (excluded) and changes the hold |
| 3A tapered belly hook, cheek-band step | **kept, modified** | belly joined under the arm away from the neck; backing must grow (FE) |
| 3B 1.25 mm offset-centre arc | rejected | drag peaks unchanged (33-46 N), mean flips forward (+3..+5.5 N) |
| 3C captive 7075 striker shoe | rejected | spin-up impulse independent of μ; Hertz steel on 7075 ≈ 934 MPa (estimate); more parts |
| 4A OD 4.4 TPU collar on design S's dowel | rejected | overlaps today's plates; smaller collars meet below the latch |
| 4B 4.0 mm liner | **kept** | strain 0.339 / 0.415, margins 15 % / 31 % |
| 4B R2.55 axle lugs | not needed | lug u 0.41 |
| 4C uncut 8.0 mm DIN 179 bush | rejected | wider channel, no row needs it |

## Decisions

- Tolerance basis: Wide bands for every home-machined 7075 part (as the spec says), ±0.1 mm on garage-cut hardened
  lengths and the printed liner thickness; D12 beside it. Latch rows by the latch twin's full Monte Carlo (12 draws,
  SEAR-BUSH's method; a sample, not a bound); clearances by a linear worst stack (0.276 mm: outline 0.05 + 0.05, two
  pivots 0.04 + 0.04 each, play 2 × 0.008).
- S12 judged on the 3D contact model with the pin rigidly held from the frame plate face (assumed); FE-TRIG's mask.
- Latch compliance: SEAR-7075's 3D 7075 offsets (CAD-D2) used for all latch rows; the 3D runs here give the same order.
- Design point v −1.00 / rest −1.55: the largest smallest Wide margin of the four tried (creep 0.21°, floor 2.4 N,
  R3 0.041 mm; v −0.70 / −1.10 had 0.11° / 0.6 N / 0.033 mm). It moves the trigger rest stop 0.75° and the sear's
  lobe trim further (c 5.49°); the close stop target moves with the latch (latch 5.49°, stop 7.4-8.1°).
- The hook's FE uses a conservative 2D slab (lips out); a hand section check shows the lips add little at the root.
- Runs went to Winder when it came back (19:47) and locally before, each under 3 GB.

## Next steps

1. Hook: 9 mm backing with full-round channel ends (Ø4 end mill, R2.0) in `hook.py`/`hook_fe.py` (two densities, both
   contact positions; the coarse option is `--coarse`), or root the hook's upper end on the trigger too; then 3D.
   Check the frame plates: the 11-30 trigger-zone envelope shows SliderBody_MidPlateV2 material at |y| 3.5..5.5 above
   z 0 across the trigger box, and the hook's upper end reaches z +4.3..4.6: compare with today's frame CAD.
2. Close stop: draw a radial ear on the lobe for a Ø3 dowel (§5), scan it with `close_stop.py` (for v −1.00 the
   target is 7.39-8.09°, the latch 5.49°; opening clear to −44.3°).
3. S12: a run with the boss at 0.12 mm (the lower limit if drawn 0.15 −0.03) and with the pin's frame-plate hold made
   compliant (plate hole clearance), and a 3D run with the bore at its Wide limits instead of the +10 % estimate
   (the boss face tolerance: 0.15 −0.03 leaves ≥ 0.02 mm to the frame plate at Wide faces).
4. Then the full SEAR-7075C row table again on the final hook and close stop.

## Files

`docs/sear_7075d/`: `pivot3d.py/.json` (3D S12), `latch_wide.py` (latch twin wrapper: Wide/D12 Monte Carlo; rows in
`audit_out/sear_7075d/`), `stop_dyn.py/.json` (stop and drag time simulation), `hook.py/.json` (hook outline,
packaging), `hook_fe.py` (hook FE; checkpoint in `scratch/`), `hand_rows.py/.json` (hand rows and the clearance stack),
`close_stop.py/.json`, `outlines.py/.png`.
