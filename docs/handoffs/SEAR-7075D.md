# SEAR-7075D: can the all-7075-T6 sear pass every row? R3 + Carbon's 12-17 ideas (study, 2026-12-17)

Study only: no CAD, no SolidWorks, the nut untouched, no limit lowered, no check redefined. SEAR-7075C's files are
untouched; everything new is in `docs/sear_7075d/`. Labels on every number: simulated (twin / CalculiX / time
simulation), hand, estimate, assumed.

## Plain answer (for Gabriel)

**Yes, with the four changes below (continuation 1, 12-17 evening).** An all-7075-T6 sear that you machine yourself
(three plates as today, stock hardened pins, dowels, needles, bush and axle) passes every row with margin at your
machining tolerance, once the R3 route gets these changes. The first session left two rows open, the trigger hook and
the close stop; both now pass:

1. **Pivot bore (S12): a Ø6.0 × 0.15 mm boss on the outer face of each cheek, round the pivot bore.** Converged 3D
   CalculiX: today's sear **471 MPa** (fails, u 1.02), with the bosses **396 MPa** (u 0.86); boss at its lower limit
   0.12 mm: **407 MPa** (u 0.88); frame-plate hold starting 0.5 mm further out (chamfered or crushed plate-hole edge):
   **405 MPa** (u 0.88).
2. **Latch at your tolerance (Wide bands): axle moved 1.00 mm along the force line (v −1.00) and the trigger rest moved to
   −1.55°.** 12 full Wide draws in the latch twin: creep worst 3.79° (limit 4.0), pull floor worst 17.4 N (limit 15),
   R3 engagement 0.841-0.938 mm (0.8-1.0). Today's v −0.52 / rest −0.80 fails at Wide (floor 14.9 N).
3. **Trigger hook: 9.0 mm backing, channel ends full-round (Ø4 end mill, R2.0) and the belly's bottom edge lowered
   2.0 mm at the hook's outer corner.** 2D CalculiX at 600 N (912 N stop, both contact positions, converged):
   channel end **271 MPa at contact start, 335 MPa at the deepest contact** (u 0.73; 408 N reel 250 MPa, u 0.68 against 369.8 at 25k). The full-round end alone took the deep case from 634 to 475 MPa (still u 1.03); the deeper belly
   under the channel end does the rest. The hook's outer band (the lips and the backing in |y| 3.5..5.25) stops below
   z_B −0.3, so only the 7.0 mm centre band (between the frame's mid plates) reaches up there.
4. **Close stop: the trigger.** No dowel near the lobe works: the spring leg bears exactly where a stop ear on the lobe
   would sit, and a collar on design S's dowel would trim the leg's seat. Instead the sear cheeks stop on the trigger
   halves: today they meet at +9.43°; **a 0.30 mm pad on each trigger half** brings the stop to **latch + 2.22°**
   (SEAR-BUSH keeps 1.97°), 0.28° per 0.05 mm, robust (contact 12 mm from the sear pivot, normal 0.83 tangential), and
   the pad clears the sear by ≥ 0.37 mm in every trigger/sear state. It costs no new part or hole.

Everything else in the R3 route passes with margin on the 4.0 mm liner (table below). The thinnest margins are the
latch's at Wide (creep 0.21°, floor 2.4 N, R3 0.041 mm: a 12-draw sample, not a bound) and S12 (u 0.88-0.95 with
tolerance, estimate). The finger drag pulse is a sub-millisecond tap (≤ 69 N for 0.2-0.3 ms, mean ≈ 0): not felt.

**Converged design:** R3 with the 4.0 mm TPU liner, pivot bosses, v −1.00 / rest −1.55, the 9 mm full-round-end hook with
the lowered belly, and the trigger-pad close stop. Still to confirm in CAD when it is drawn (not a row that fails, a
check this study could not make): the frame mid plates against the hook's centre band above z_B 0 (§3).

![outlines](../sear_7075d/outlines.png)

`docs/sear_7075d/outlines.png`: frame B, trigger drawn at 0°, sear latched at the design latch (5.49°, today's plates;
the 1.00 mm axle move is not drawn). Grey: today's trigger half (CAD-D3 outer face) and sear plates. Blue: the hook body
(9.0 mm backing, full-round channel ends, belly lowered 2.0 mm, lips; 7075); dotted blue line: the cheek band (lips and
outer backing) ends below it; orange: the TPU liner; dashed purple: SEAR-7075C's floating hook sketch; circles: the bush
latched, at first contact (−34°) and deepest (−43.3°, 600 N softest reel); red: the 0.30 mm close-stop pad on the
trigger, where the sear cheek meets it at latch + 2.22°; grey circle: SEAR-7075C's dowel (rejected).

## One-page table: nominal and stacked margins (design: R3, 4.0 mm liner, bosses, v −1.00, rest −1.55)

Wide = TRIG-CHK1's Wide bands (outline ±0.05, holes ±0.04, seats ±0.03, faces ±0.08, play 0.008) as your home-CNC
tolerance, ±0.1 mm on garage-cut hardened lengths and the printed liner; D12 = SEAR-BUSH / TRIG-HOLD's basis.

| Row | Limit | Nominal | Wide stacked | D12 stacked | Verdict | Label / source |
|---|---|---|---|---|---|---|
| Creep (break angle, 517 N μ0.30; 600 N lower) | ≤ 4.0° | 3.293° (600 N: 3.195°) | **3.788°** worst of 12 | 3.603° | pass, 0.21° | simulated, latch twin `latch_wide.py` |
| Pull floor (517 N μ0.05) | ≥ 15 N | 19.96 N | **17.36 N** worst of 12 | 18.34 N | pass, 2.4 N | simulated |
| Pull cap (600 N μ0.30 upper) | ≤ 45 N | 36.2 N | ≈ 38 N | — | pass | simulated (nominal), estimate |
| R3 engagement | 0.8-1.0 mm | 0.908 | **0.841-0.938** | 0.865-0.936 | pass, 0.041 mm | simulated |
| S12 pivot bore, 600 N (with bosses) | 460 MPa | **396** (404 coarse) | ≈ 435 with hole/outline tolerance (+≈10 %, estimate) | ← | pass, u 0.86 (0.95 stacked) | simulated (CalculiX 3D, contact) |
| S12 with the boss at its lower limit 0.12 | 460 MPa | **407** (refined) | — | — | pass, u 0.88 | simulated (CalculiX 3D) |
| S12, bosses 0.15, frame hold 0.5 mm further out | 460 MPa | **405.1** | — | — | pass, u 0.88 | simulated (CalculiX 3D) |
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
| Hook channel end, 600 N, start / deep (9.0 mm backing, full-round ends, belly −2.0) | 460 MPa | **271 / 335** | — | — | pass, u 0.73 | simulated (CalculiX 2D, converged +2.1/+2.5 %) |
| Hook channel end, 408 N stiff reel, 25k | 369.8 MPa | 202 / 250 | — | — | pass, u 0.68 | simulated |
| Hook, same with the belly not lowered (full round only) | 460 MPa | 376 / 475 | — | — | fails deep, u 1.03 | simulated (superseded) |
| Hook above the cheek-band cut (centre band only, 2D ×1.5) | 460 MPa | 20 / 21 | — | — | pass | simulated + hand factor |
| Hook: trigger pivot bore, 2.94 neck (latch) | 460 | 42-43 / 100-114 | — | — | pass | simulated (2D) |
| Hook clearances: sear plates S3, bush S2, open rest | ≥ 0.2 mm | 0.84 / 0.61 / 0.54 | 0.56 / 0.33 / 0.26 | ← | pass | simulated sweeps + linear stack 0.276 (hand) |
| Hook clearances: nut sweep, coil, leg, tensioner, pin C | ≥ 0.2 | 2.38 / 16.0 / 10.5 / 17.8 / 23.7 | − 0.28 | ← | pass | simulated |
| Hook cheek band vs frame mid plates (y 3.5..7.5, from z_B 0) | ≥ 0.2 | cheek band ends at z_B −0.3 (trigger at −1.55°, its highest) | — | — | pass by drawing rule; CAD check of the centre band | simulated (2D) |
| Finger drag pulse (worst spin), 0.1 ms average | feel 15-45 N | ≤ 69 N fwd for 0.2-0.3 ms, mean ≈ 0 | — | — | no felt effect | simulated |
| Close stop: trigger pad 0.30 mm, stop past latch | > 0 (SEAR-BUSH 1.97°) | **2.22°** (latched gap 0.385 mm) | 1.17-3.27° linear (0.51° RSS); with the latch spread ≈ 0.9° worst (gap 0.16 mm) | 1.73-2.71° | pass | simulated (2D) + stack (hand) |
| Close-stop pad vs sear, every trigger/sear state | ≥ 0.2 mm | 0.365 / 0.374 / 0.44 (S1 / S2 / S3) | − 0.18 (pad face + cheek) | ← | pass | simulated (2D sweeps) |
| Close-stop impact on the pad (snap ≤ 43 N·mm × 5°, 3.7 mJ) | 460 / 369.8 (25k) | 385-610 N peak, ≈ 110-175 MPa bearing on a conforming 1.0 × 3.5 mm face | — | — | pass, u ≤ 0.47 (25k) | estimate (k 20-50 N/µm assumed) |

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

Drawing-level description, **the design (continuation 1)** (frame B, trigger drawn at 0°; both trigger halves alike,
mirrored about the split face; `hook.json` holds the outline, `python docs/sear_7075d/hook.py 4.0 9.0 2.0 2.0`):
- **Channel** for the liner: an arc concentric with the trigger pivot B(−215.89, 6.00), inner (bush side) radius
  R24.963, floor R28.963, from ψ −30.60° to −1.06° (ψ measured at the trigger pivot from +x_B; the contact window
  −28.60..−3.06° plus 2.0° at each end), 3.5 mm deep from the split face in each half (7.0 wide), **ends full round
  R2.0 (one Ø4 end mill the channel's width)**, so the straight floor still covers the whole contact window. Milled from
  the split face: setup 2 of each half.
- **Lips**: in the outer 1.75 mm of each half (the cheek band, |y| 3.5..5.25), the channel narrows to R26.163..R28.963
  (lips 1.2 mm over the liner's inner face) to hold the liner sideways, **only below z_B −0.3** (at the trigger's highest
  pose, rest −1.55°): from about ψ −16.2° up, the liner's last 15° (≈ 7 mm) has no lips and is bonded in the channel
  (assumed: TPU in a 7075 channel, cyanoacrylate with primer or a press fit).
- **Backing**: R28.963 to **R37.963 (9.0 mm)** over the channel's ψ; in the cheek band it is cut at z_B −0.3 like the
  lips (the frame's mid plates sit at |y| 3.5..7.5 from z_B 0 upward in the 11-30 envelope; only the centre band, inside
  their 7.0 mm gap, goes higher).
- **Belly**: from the hook's lower end under the bush's path (top edge z −6.0), joined to the arm's lower edge (the line
  B(−208.0, −10.8)..B(−194.0, −2.5)) at x −199.90; bottom edge straight from **B(−183.22, −15.33)** (2.0 mm below the
  backing's lower outer corner B(−183.22, −13.33)) to B(−208.0, −10.8); every re-entrant corner R1.5, including where the
  belly's top edge meets the trigger's own outline at B(−197.9, −6.0). Away from the 2.94 mm neck at B(−200.09, −3.10)
  that carries the latch (≥ 1.9 mm). Outline: setup 1 (flat, outer face down), through.
- **Liner**: TPU (SEAR-7075C's reels), 4.0 × 7.0 mm arc strip with R2.0 rounded ends, ±0.1 mm thickness (printed,
  assumed), seated in the channel, retained by the lips (lower part) and bonded (upper part).
- Mass added: ≈ 9.1 g both halves before the cheek-band cut, ≈ 8.5 g after (estimate, 7075).

Packaging (2D sweeps over the coupled trigger/sear states S1 latched, S2 trigger in take-up with the sear free, S3 the
trigger beyond the break and the sear opening to −43.3°): table rows above; the bush meets the liner at −33.5..−34°
by design. With today's plates an uncoupled all-angle sweep shows the sear touching the hook top: the coupled states
are the real ones (the trigger is past 2.0° whenever the sear is below −31°).

FE (simulated, 2D plane stress of one trigger half, CAD-D3 outer-face outline ∪ hook body, lips left out, bearing
patch ±6° at the contact direction, trigger pivot held, 1000 N reference, one mesh h 0.15): channel-end R1.0 corner
1503 (3.0 mm backing) / 763 (6.0 mm) / 541 (9.0 mm, h 0.14; 699 at the deepest contact) MPa per 1000 N → ×0.907 at 600 N (912 N stop). Everything else small: pivot bore
46-47, arm behind the belly 106-184, 2.94 neck 44-103 per 1000 N (the neck reads more as the backing grows). The first runs read 3718 MPa at a sharp corner the end
mill cannot leave and a notch where the belly met the real arm edge; both are now modelled with their radii.

FE, continuation 1 (`hook_fe.py --coarse`, tools/fe's adaptive refinement at the peak, two densities inside each solve,
`hook_fe_c1.json`; per 1000 N reference → ×0.907 at 600 N):

| Run (9.0 mm backing, full-round ends) | belly drop | contact | channel end /1000 N | at 600 N | 2.94 neck at 600 N | conv. |
|---|---|---|---|---|---|---|
| v4 d0 | 0 | start ψ −18.2 | 415.0 | 376 (u 0.82) | 108 | +2.7 % |
| v4 d0 | 0 | deep ψ −13.5 | 523.3 | 475 (u 1.03) | 124 | +3.1 % |
| **v4 d20** | **2.0 mm** | start | 298.3 | **271 (u 0.59)** | 100 | +2.1 % |
| **v4 d20** | **2.0 mm** | deep | 369.7 | **335 (u 0.73)** | 114 | +2.5 % |

The R1.0 channel end was the governing notch; a full round (Ø4) takes the deep case from 699 to 523 MPa per 1000 N
(475 MPa at 600 N, still u 1.03). The rest is a section effect: the hook bends as a whole about the belly under the
channel's lower end, which is only ≈ 4.5 mm deep there; lowering the bottom edge 2.0 mm at the outer corner deepens
it to ≈ 5.8 mm. Growing the backing further outwards does not help (it adds no depth under the channel end). The first
v4 run also exposed a sharp re-entrant corner B(−197.9, −6.0) where the belly's top edge meets the trigger's real outline
just outside the old 2 mm fill circle (1097 MPa/1000 N, not converged: singular); the drawing's R1.5 there removes it.
Above the cheek-band cut (z_B > −0.3) only the centre band (3.5 of 5.25 mm per half) is present: the 2D stress there ×1.5
is the row "hook above the cut".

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
Continuation 1 (`close_ear.py -1.00` → `close_ear.json`; v −1.00: latch 5.49°, target 7.74° = latch + 2.25°):
- **Radial ear on the lobe** against the bare Ø3 dowel in design S's hole (its stop face a radial line from the sear pivot,
  tangent to the dowel at the target, r_c 8.29 mm; spans 6-12°, tab from r 4.0 inside the lobe): closes at 7.75°, latched
  gap 0.32 mm, opening clear (−48.6°), but **rejected**: the sear spring's leg bears on the lobe exactly there (coupled
  leg-to-ear distance 0 at every angle from −31° to the latch: the leg runs from the coil B(−208, 12) to its seat on the
  lobe across the ear), and the open sear swings the ear into the trigger (0 mm at −20..−31° with the trigger at rest).
- **Collar on design S's dowel with the lobe trimmed by its sweep** (OD 3.4-5.0, the trimmed end cap meets at the target
  with a tangential normal): **rejected**, the sweep crosses the spring leg's seat path on the lobe for OD ≥ 3.8 (0 mm),
  and OD ≤ 3.6 never closes.
- **The trigger halves as the close stop (chosen):** with the trigger at its rest (−1.55°), the sear cheeks first meet
  the trigger halves at **+9.43°**, at B(−205.10, 2.49), 11.99 mm from the sear pivot, contact normal 0.83 of tangential
  (robust); the trigger's rest angle does not move it (±0.1° → 0.01°). **A pad of 0.30 mm on each trigger half**
  (the trigger edge offset 0.30 mm over 1.5 mm round that point, both halves, the cheek band at least) brings the
  first contact to **7.71° = latch + 2.22°** (0.28° per 0.05 mm of pad; latched gap 0.385 mm). Tolerance: Wide linear
  ±1.05° (pad face, cheek outline, both pivots, play), RSS ±0.51°, D12 ±0.49°; with the latch's own spread (R3 0.841-
  0.938 → ≈ ±0.26°) the worst linear stack leaves ≈ 0.9° (0.16 mm static gap): the stop never holds the sear off its
  latch. The pad clears the sear by 0.365 / 0.374 / 0.44 mm over the coupled states S1 / S2 / S3 (up to the latch).
  Impact (estimate): the sear snaps onto the stop at each cocking with ≤ 43 N·mm × 5° = 3.7 mJ (SEAR-BUSH's closing
  torque, snap angle assumed), effective mass 1.7 g at 12 mm → 2.1 m/s, 385-610 N peak for 20-50 N/µm contact stiffness
  (assumed); on a pad face drawn conforming to the cheek's edge there (≥ 1.0 × 3.5 mm over the two cheeks) that is
  110-175 MPa, u ≤ 0.47 against 369.8 MPa at 25k (estimate). The face must conform: an edge contact (R0.5) would read
  ≈ 1.5 GPa Hertz. No new part, no new hole; the stop load goes into the trigger's rest stop only while the sear is
  unlatched (cocking).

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
- Continuation 1, hook: full-round channel ends (Ø4, the channel's width) plus 2.0 mm more belly under the channel's lower
  end, rather than a hook rooted at both ends. The two-ended hook needs material in the cheek band above z_B 0 (the
  frame's mid plates) and a closed ring round the bush's path; the deeper belly goes where nothing is (no frame part
  below z_B 0 near the hook in the 11-30 envelope; the nut sweep stays 2.38 mm away).
- Continuation 1, frame mid plates: the 11-30 envelope's MidPlateV2 section also overlaps today's trigger (141 mm²), so it
  cannot decide the question; the hook's cheek band ends below z_B −0.3 by drawing rule (costs 15° of lips, bonded liner
  there) instead of depending on it. The centre band above z_B 0 is a CAD check when the hook is drawn.
- Continuation 1, close stop: the trigger halves with a 0.30 mm pad. Alternatives: a radial ear on the lobe (blocked by
  the spring leg's seat and the trigger), a collar on design S's dowel with the lobe trimmed (cuts the leg's seat), design
  S's sleeve kept as a close stop only (it is also the old opening stop at −34°: the head would need relieving to −44.3°
  and the 0.12 mm lock-pin wall comes back). The pad needs no new part or hole, and the snap load goes into the
  trigger's rest stop (moment towards rest about the trigger pivot) only while the sear is unlatched.
- Continuation 1, hook FE convergence: tools/fe's adaptive two-density check at the peak inside each solve (h 0.038 →
  0.019 mm, +2.7 / +3.1 %) replaces the script's h 0.15 / 0.075 pair (coarser and four more solves).

## Next steps

The study is complete (continuation 1 closed the hook, the close stop and the S12 tolerance cases). For the CAD task
that draws it (not this task's work):
1. Draw the hook from §3 (`hook.json`, `python docs/sear_7075d/hook.py 4.0 9.0 2.0 2.0`) and check the frame mid plates
   against the hook's centre band above z_B 0 in today's assembly (the 11-30 envelope cannot decide it).
2. Draw the 0.30 mm close-stop pad on each trigger half (`close_ear.json` → `trigger_pad.pad_outline_trigger_rest_frame_B`,
   face conforming to the cheek's edge at B(−205.10, 2.49)), the Ø6.0 × 0.15 (−0.03) pivot bosses, the axle at v −1.00
   with the lobe trim c 5.49°, and the trigger rest at −1.55°; then re-run the latch twin on the CAD read-back.
3. FE caches to reuse: hook v4 runs in `scratch/sear7075d_hookfe_ckpt.json` (keys `s7075d_hookfe4_hb90_e20_d0_*`,
   `..._d20_*`), S12 runs in `scratch/sear7075d_pivot3d_ckpt.json` (tags `todayboss12_half_h240_p120_y55`,
   `todayboss_half_h240_p120_y60`).

## Files

`docs/sear_7075d/`: `pivot3d.py/.json` (3D S12), `latch_wide.py` (latch twin wrapper: Wide/D12 Monte Carlo; rows in
`audit_out/sear_7075d/`), `stop_dyn.py/.json` (stop and drag time simulation), `hook.py/.json` (hook outline,
packaging), `hook_fe.py` (hook FE; checkpoint in `scratch/`), `hand_rows.py/.json` (hand rows and the clearance stack),
`close_stop.py/.json`, `outlines.py/.png`; continuation 1: `close_ear.py/.json` (radial ear, collar trim, trigger
pad), `hook_fe_c1.json` (v4 hook FE rows, `hook_fe.py summary`).
