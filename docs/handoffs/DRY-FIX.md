# DRY-FIX: does the bow bend or break in a dry fire, and the smallest change that makes it survive

Frame B, mm, N, MPa, J. Loads are DRY-LOADS' true dry-fire peaks (`simulated`, `docs/dryfire/dry_loads.json`, first
stop on the solved past-brace poses, `p2_sized`, EA 222.5 kN unless stated): b E35 Tp 1390 / Ts 2749 / axle 3589 N;
b E40 1479 / 2971 / 3888; C E40 1481 / 3099 / 4003. Stop pair (DRY-LOADS `stop_study2`, simulated): b E35 Tp 1119 /
Ts 1574 N. 7075-T6: E 71.7 GPa, Sy 503, bilinear to Su 572 MPa at 5 % plastic strain, then flat (FE-BOW's audited
curve, `assumed`). FE is CalculiX via `tools/fe` on Winder. Nothing on the CAD, the twin, a test or a limit was
changed. Scripts and data: `docs/dryfire/dry_fix_*` (`dry_fix_fe.py` cam/Tensioner, `dry_fix_screens.py` +
`dry_fix_variants_geom.py` option screens, `dry_fix_options.py` table data).

Session 1 (12-13 00:37-01:45) did the Tensioner; session 2 (01:45-03:10) the cam at the peak (elastic and
elastic-plastic, two meshes), the fold probe's reading, and the FE screens of the options. Session 3 (03:03-) the
steel-core screen, the stop pair on the p1 mesh, the stop settings by superposition on p1 (`dry_fix_superpose.py`),
the LimbClamp elastic-plastic solve, the stop arm by hand, and the decision card. Still open: the blended SolidWorks
cam trial for the no-mark package (b), only needed if Gabriel picks (b) (Next steps).

## Plain summary (for Gabriel, after your 12-13 11:50 answer: keep the 7075 cam, wing +2.5 mm, oval post if easy)

- **Tensioner wing +2.5 mm: built on a copy of your part, one number.** In `Tensioner.SLDPRT`, `Boss-Extrude5`
  (the wing and the lower root block) depth **5.0 → 7.5 mm**: the wing's bottom face moves 2.5 mm down (frame B z
  12.9 → 10.4). On a scratch copy it rebuilds with no error or warning, all 180 faces kept (every round and chamfer
  follows), the slot still cuts through, mass **43.8 → 53.5 g (+9.7 g)**. Your file was copied, never edited or
  saved.
- **Knob screw: M6x16 → M6x20 countersunk (10.9).** The washer and nut move down 2.5 mm with the face. An M6x20 keeps
  the full 5 mm of nut thread, with its tip 1.4 mm below the nut (an M6x18 would hold 4.4 mm). Nothing else comes
  within 3 mm of the washer, nut or screw tip anywhere along the slot (F, C, 2 mm down the leg, leg end). The knob's
  slot and travel are unchanged.
- **Strength (two meshes).** The thicker wing alone brings it from 805 MPa today to **530 MPa** at the worst corner
  (knob at C, limbs E40, the stiffest string): **margin 0.95**, a very small mark at the end of the slot by the leg
  end. At the nominal string it is **491 MPa, margin 1.03 (no mark)**, and with the knob at (b) 1.35. **A slightly larger round at the leg end (R9.45 → R10.45, the largest your sketch accepts, about +1.2 g) closes the gap (two meshes): 494 MPa, margin 1.02 at the worst corner, 1.10 at the nominal string, 1.38 with the knob at (b).** In the CAD it is a second number, `Sketch10` D3 9.45 → 10.45. After that change `Chamfer1` loses its edge set and has to be re-picked on the new outline; that step was not finished on the copy because SolidWorks crashed. **Recommended: the wing +2.5 mm plus the R10.45 round (about 54.6 g, +10.8 g on today), with M6x20 knob screws.** Without the round, the worst corner leaves a very small mark at the slot end, the same kind you accepted on the cam.
- **Oval post: dropped, not easy.** On the cam the post's string groove is turned around the round post's own axis,
  and the post stands right at the edge of the cam. An oval means re-making that groove as a different kind of cut and
  growing the cam's outline by 3.2 mm under the post, which moves the cord anchor. That is more than the post's own
  sketch and rounds. A converged cam solve also needs 8.5 GB of free memory, and this PC had 0.9-5 GB all session.
- **Cam:** 7075 as you chose. After a dry fire it can keep a small permanent mark at the five spots in section 3.1.
  Nothing breaks: the largest permanent strain is under 1 %. Inspect the cam after any dry fire.

## Earlier summary (after Gabriel's 12-13 10:15 answer: no stops, rework the cam and the Tensioner only)

- **The cam cannot be made to stay elastic in an unstopped dry fire, in 7075, with your tools.** Today it goes about
  40 % past yield at five spots at once at the nominal string (EA 222.5) and about 70 % past at the top of the string
  band (EA 270, knob at C, limbs E40). The levers that fit the T-cutter and your r 0.2 / 0.5 / 0.75 cutters buy at most
  about 5 % at the hub corner (its round is capped by the cable track) and about 30 % at the floor corner (the floor can
  only rise to the T-cutter's window, and R0.3 is the largest round SolidWorks builds there). **Best cam margin found:
  about 0.76 at the nominal string, 0.64 at the band top (1.0 is needed).** Nothing breaks: the cam's peak permanent
  strain stays under 1 % (sessions 1-3, two meshes).
- **The only cam change found that would stay elastic is a titanium cam** (Ti-6Al-4V, same shape): margin 1.15 at
  the nominal string with knob (b), 1.03 at C E40, 0.95 at the band top. It is 58 % heavier (about 27.7 g) and turns
  harder, so the shot speed and the dry-fire loads themselves would have to be recomputed, and it is not something your
  mill and cutters make easily. That is your call (money and making), hence the card.
- **The Tensioner can be fixed at the wing, not yet at the root.** Today at C E40 EA 270 the wing reaches 805 MPa
  (margin 0.63) and the root 705 MPa (0.71). Making the wing 2.5 mm thicker downward (the knob screw gets 2.5 mm
  longer, nothing else is in the way) with a larger round at the end of the take-up leg brings the wing to 486 MPa
  (1.04) at the worst case. The root (where the plate meets the block that bolts to the handle) does not move with the
  wing: it needs about 40 % more strength with the knob at C. A 1.5 mm taller plate buys only 14 % there (the peak is
  a corner by the handle, whose round the handle caps), and the plate cannot grow downward (slider plates 0.3 mm under
  it) nor upward except locally (riser and handle). **Best root margin at C: 0.78 at EA 270, 0.84 at EA 222.5.** With
  the knob at the (b) end the reworked Tensioner does stay elastic (root 1.17, wing 1.44 at EA 270), but the slot
  could then no longer take up to C.
- **So today's bow cannot be made to survive an unstopped dry fire without yielding by reworking only the cam and
  the Tensioner in 7075.** It still survives without breaking. Your pick is in the card: keep the small permanent
  mark (recommended), or a titanium cam, or reopen the stops.

## 3. Continuation 2 (12-13 10:15): no stops, cam and Tensioner rework only

Judging corners: knob (b) and C, limb E35 and E40, string EA 222.5 and 270.2 kN; loads DRY-LOADS `dry solved/stop`
(simulated): worst C E40 EA 270.2: Tp 1587.3 / Ts 3342.8 N (the cable load on the Tensioner is Ts).

### 3.1 Cam at the unstopped corners (`dry_fix_unstopped.py` → `dry_fix_unstopped.json`; p1 superposed, simulated)

| corner | floor/lobe | R4.5 corner | H1 root | hub step (corner 2) | post root | worst margin |
|---|---|---|---|---|---|---|
| b E35 EA 222.5 | 719.6 | 702.8 | 658.4 | 691.4 | 691.4 | 0.70 |
| b E35 EA 270.2 | 805.1 | 786.1 | 737.1 | 769.2 | 770.1 | 0.62 |
| b E40 EA 270.2 | 851.7 | 831.8 | 779.5 | 817.0 | 817.3 | 0.59 |
| C E40 EA 222.5 | 804.8 | 784.0 | 741.4 | 771.2 | 738.5 | 0.63 |
| C E40 EA 270.2 | **867.5** | 844.8 | 799.7 | 831.5 | 791.7 | **0.58** |

At C E40 EA 270 three more spots pass yield too (groove lip 541, post lug 520, groove wall 519 MPa). The superposition
is exact for the linear model at fixed cord directions; the two solved load pairs bracket Tp/Ts here only loosely
(extrapolated to Ts 3343 from 2749: the pin contact patch is assumed unchanged).

**Reach (`dry_fix_cam_reach.py` → `.json`, hand factors from measured FE levers, `assumed`):** floor/lobe and R4.5
corner x1.30 (floor z 0.5 → 0.8, the T-cutter window floor; FE-1212 measured x1.13 per 0.1 mm; R0.3 is the largest
round that builds), H1 root x1.15 (R0.5 → R0.75), hub step x1.05 (fillet capped about R0.6 by the cable track at
z -0.6, R2.2 corner that SolidWorks will not grow), post root x1.47 (R4.09 cutter limit, R0.75, 3.2 mm oval; generous,
the oval's FE screen was inconclusive). Best margin, min over spots: **0.76 (b E35 EA 222.5) to 0.64 (C E40 EA 270),
set by the hub step**; even if the hub step were solved, the floor/lobe corner stops at 0.91 / 0.75. No CAD trial was
built: no candidate reaches 1.0 even with generous factors, and the SolidWorks connection was down this session.
Ti-6Al-4V (Sy ≥ 828 MPa, FE-CAM's handbook value, `assumed`), today's shape: 1.15 / 1.07 / 1.03 / 0.97 / 0.95 from
the mildest to the worst corner; mass and Izz +58 % (FE-CAM: 27.3 g, 10 340 g·mm²), shot and dry-fire loads to redo.

### 3.2 Tensioner rework (`dry_fix_tens.py` → `dry_fix_tens.jsonl`; TENS-ROOT2's OCC part and linear TET10 model)

Per-kN peaks (MPa/kN) on TENS-ROOT2's L0 mesh rules (today's WL is converged: L0 → L2 within 1.3 % at both spots).
Variants: T1 wing + lower root block 1.5 mm thicker downward (bottom z 12.9 → 11.4); T2 2.5 mm (z 10.4) and nose
R11.45 round the leg end; T4 = T2 + central plate and top root block 1.5 mm taller (z 23 → 24.5). The cable stays at
z 20, so the couple's arm grows with the wing (conservative). Simulated, one mesh (L0) for the variants.

| variant (half mass g) | C wing | C root | C leg2 root | b wing | b root | C E40 EA 270 wing / root (margin) | b E40 EA 270 wing / root |
|---|---|---|---|---|---|---|---|
| today WL (22.6, TENS-ROOT2 L2) | 240.7 | 210.8 | 226.5 | 188.5 | 136.4 | 805 (0.63) / 705 (0.71) | 614 (0.82) / 444 (1.13) |
| T1 (25.4) | 181.9 | 213.6 | 233.3 | 135.7 | 140.3 | 608 (0.83) / 714 (0.70) | 442 (1.14) / 457 (1.10) |
| T2 (28.7) | 145.3 | 225.3 | 240.9 | 104.7 | 152.6 | **486 (1.04)** / 753 (0.67) | 341 (1.48) / 497 (1.01) |
| T4 (31.5) | 140.2 | 192.7 | 199.0 | 107.0 | 131.6 | 469 (1.07) / 644 (0.78) | 348 (1.44) / 428 (1.17) |

- The wing responds to thickness (241 → 182 → 145 MPa/kN); the root does not (211 → 214 → 225: the thicker lower
  block stiffens the wing side and sends more moment into the root). The root peak sits at (-218.3, 11.2, 18.5), the
  plate's underside where it meets the rear block's front face: plate bending of the whole arm.
- Clearance (`dry_fix_tens_clear.py` → `.json`, Load and Preload poses): downward, only the knob's own M6x16
  countersunk screw and M6 nut are in the way (they move down: an M6x18 / M6x20 screw); the slider out-plate stays
  1.65 mm clear in plan. Upward, the whole upper layer at z 24.5 hits the risers (x -250) and the handle (x -226);
  a raise limited to the root (x -220.9..-201, y 10.5..19.5) meets only the Tensioner's own M3x8 plate screws (to be
  lengthened).
- **T4: the root responds weakly to a taller plate**: +1.5 mm on a 5.1 mm plate (x1.67 on t²) lowers the root only
  14 % (225 → 193 MPa/kN): the peak is the concave plan corner by the handle cheek (r_rear R2.0, capped by the handle),
  not plain plate bending. Reaching x1.40 at C would take several mm more over the whole root, and the plate can rise
  only locally (risers, handle), which helps less than T4. **The Tensioner root does not reach no-yield with the knob
  at C** (best 0.78 at C E40 EA 270, 0.84 at EA 222.5, T4, one mesh). **With the knob at (b) it does**: T2 1.01, T4
  1.17 at b E40 EA 270 (wing 1.48 / 1.44). So a Tensioner elastic in a dry fire at the band top needs the knob kept
  at the (b) end, which gives up the take-up to C (a function Gabriel asked to keep): his call, in the card.

## 4. Continuation 3 (12-13 11:50): card (a), the Tensioner wing in the CAD, the oval post

### 4.1 Wing +2.5 mm in Gabriel's CAD (scratch copy `scratch/sw/Tensioner_DRYFIX_T2.SLDPRT`, closed unsaved)

CAD steps for Gabriel (frame B; his part's own frame has the 10.1 mm thickness along -y, top face y 0):
1. `Boss-Extrude5` (wing + lower root block, Direction 1 from the plate's underside z 17.9 down, Direction 2 0.1 mm
   up): **Direction 1 depth D1 5.00 → 7.50 mm**. Nothing else in the part.
2. Rebuild. Expected: 0 errors and 0 warnings, 180 faces, **53.49 g** at the part's material (43.82 g today), 19036.1 mm³
   (15594.1), body box y -12.6 … 0 (was -10.1 … 0). `Cut-Extrude1` (the slot) runs to y -12.6. `Fillet22` and
   `Chamfer1` follow the new bottom edges. This is what the scratch copy gave (SolidWorks 2025, 12-13 11:59).
3. Assembly: both knob screws **M6x16 → M6x20 countersunk 10.9**. The M6 washers and nuts move 2.5 mm down with the
   face (their mates are to that face).
4. Machining: the stock needs 2.5 mm more, ≥ 15 mm 7075-T651 plate instead of ≥ 12 (finished 12.6 mm instead of 10.1). Set-up 2 faces the
   bottom at the new depth. No new feature, cutter or set-up.

STEP of the scratch copy: `scratch/sw/Tensioner_DRYFIX_T5.step` (not committed, ignored by git).

**Fit** (`dry_fix_tens_knobfit.py` → `.json`, CAD export pack Load and Preload, simulated geometry): today the washer
sits at z 11.4-12.9, the nut at 6.4-11.4, and the screw tip at 6.5 (flush with the nut). With the wing at z 10.4 they
sit at washer 8.9-10.4, nut 3.9-8.9, and tip 2.5 (M6x20, 5.0 mm engaged) or 4.5 (M6x18, 4.4 mm). No part comes within the 3 mm
search window at F/(b), C, C+2 mm or L, mirrored. The wing's added slab meets only the knob's own screw and nut
(session of 10:11, `dry_fix_tens_clear.json`), and the slider out-plate stays 1.65 mm clear in plan.

**Model match:** the added volume is 3442.0 mm³ in the CAD copy and 3440.6 mm³ in TENS-ROOT2's OCC model
(`geom_occ`, 2 × 1720.3), so the wing plan the FE uses is the CAD's. Gabriel's part carries the 12-04 chamfers
that CAD-SYNC2 left open (a sharp edge at B(-217.67, 10.5, 17.99)). This change neither touches nor resolves it.

### 4.2 Strength, FE on two meshes (`dry_fix_tens.py T5|T6 0|1`, linear TET10, per kN; simulated)

| | C wing | C root | C+2 wing | b wing | b root | wing at C E40 EA 270.2 (Ts 3342.8 N) | C E40 EA 222.5 (Ts 3099) | b E40 EA 270.2 (Ts 3257) |
|---|---|---|---|---|---|---|---|---|
| T5 L0 (81 456 tets) | 155.3 | 214.5 | 169.2 | 112.6 | 140.9 | 519 (0.97) | 481 (1.05) | 367 (1.37) |
| T5 L1 (146 256 tets) | **158.4** | 212.8 | 162.2 | 114.2 | 144.0 | **530 (0.95)** | **491 (1.03)** | 372 (1.35) |
| L0 → L1 | +2.0 % | -0.8 % | -4.1 % | +1.4 % | +2.2 % | | | |
| T6 L0 (T5 + leg-end round R10.45; 81 831 tets) | 150.2 | 221.3 | 161.4 | 114.1 | 141.8 | 502 (**1.00**) | 465 (1.08) | 372 (1.35) |
| T6 L1 (147 143 tets) | **147.7** | 224.8 | 161.0 | 112.1 | 143.5 | **494 (1.02)** | **458 (1.10)** | 365 (1.38) |
| T6 L0 → L1 | -1.7 % | +1.6 % | -0.2 % | -1.8 % | +1.2 % | | | |

- T5's wing peak sits in two places within 2 % of each other: the slot's end round at L, top edge (-203.7, 39.7, 17.7),
  and the r_out foot by the root block (-215.4, 21.0, 18.0). L1 puts 0.3 mm balls on both, and they converge within
  2.2 %.
- The knob 2 mm down the leg (C+2, the (c) cable cut long) gives 162.2 → 542 MPa (0.93) at EA 270. That knob position
  exists only with the (c) cable.
- The root at C stays as before (212.8 → 711 MPa, 0.71 at EA 270): the root takes a mark with the knob at C, as the
  card said. With the knob at (b) the root holds 1.07 (144.0 → 469 MPa, EA 270).
- Mass (whole part): +9.67 g in both the CAD and the FE model. Knob screws +0.9 g each (assumed, steel M6 +4 mm).
- **T6** (`Sketch10` D3 9.45 → 10.45, his sketch's limit; R10.95 and above self-intersect): the round lowers the slot-end spot 158.4 → 141.4 and the r_out foot 153.9 → 147.7 (L1). Wing at C E40 EA 270: **494 MPa, margin 1.02**, converged L0 → L1 within 1.8 % on every wing peak. C+2 (the (c) cable only) stays at 0.93. Root at C 224.8 → 751 MPa (0.67; it takes a mark at C in any case, as the card said), at (b) 143.5 → 467 MPa (1.08). Mass +1.15 g on T5 (FE model, whole part), so about 54.6 g against today's 43.8. CAD: the boss rebuilds with R10.45 on the scratch copy, but `Chamfer1` then fails on the changed outline (99 faces against 180: the chamfer set has to be re-picked on the wing outline, top and bottom, as today). The copy was not finished: SolidWorks crashed at 12:13 while it was being closed, and the coordinator asked for short sessions.

### 4.3 Oval post on trial 9: dropped (Gabriel's "easy" test not met)

Trial 9 (FE-1212, `docs/fe/inputs/LeftCam_2026-12-12_trial9.step`) changed only `Sketch_FloorCorner` from trial 8,
which changed only radii from trial 7. Its post is still trial 7's: one extrude, with the string groove
`Cut-Revolve1` turned about the post's axis (decision 9). The post also stands on the cam's outline (decision 6:
no aluminium beyond r 3.5-4.0 toward 86°). An oval post therefore needs (i) the groove re-made as a swept cut
along the stadium with run-outs, not a change to the post's own sketch, and (ii) the cam outline grown 3.2 mm under
the stretch, which moves the cord anchor's eye (+6.4 mm). Both break the "post's own sketch and rounds only; string
path and cord anchor unchanged" rule. The ≥ 5 % proof also needs a converged cam solve at ≥ 8.5 GB free commit. This
PC showed 0.9-5.1 GB all session, FE-1212 is queued on the lock for trial 9, and SolidWorks crashed at 11:21 and 12:13.
Not built, not solved.

## Earlier summary (sessions 1-3, before Gabriel's 10:15 answer; stops were still an option)

- **Does it break? No.** In one unstopped dry fire today's cam, Tensioner and clamp all hold. The cam's worst
  permanent stretch is about 0.5-0.7 % (two meshes) against the 7 % that 7075-T6 stretches before it cracks; the
  Tensioner's is 1.7-1.9 % with the knob at C, and it carries at least 1.1 times the dry-fire load at C (1.5 times at
  knob (b)) without folding.
- **Does it bend (yield)? Yes, a little.** The cam goes about 40 % past yield at five places at once (the lobe floor
  corner, the hub blend, the R4.5 corner, the H1 boss root and the string post root, all within 10 % of each other);
  it would take a small permanent set there. The Tensioner yields just at knob (b) (3 % over) and more at C. The limb
  clamp wall stays elastic (FE, two meshes, margin 1.65); only a small zone (about 2.4 mm) at the sharp step of its
  blind pin bore yields, as it already does in a normal shot. How much that sharp step stretches depends on its real
  corner radius, which the model does not have: put R0.3 or more on that step on the drawing (not applied).
- **Your oval post and your steel pin:** neither fixes the cam on its own, because the post root is only one of the
  five places that yield. FE screens: a whole steel post leaves the other four places unchanged and moves the post's
  peak onto the joint between steel and aluminium at its foot; a steel plug in the cable boss hole changes nothing.
  The oval post could not be judged by this screen (the quick FE shape has sharp unrounded joins); it needs a proper
  rounded CAD trial. The steel core is still to be solved.
- **A steel core in the post** (Ø4): the post root drops only 4 %; nothing else changes. Not enough either.
- **What works best: the stop pair** (pads that catch the limb tips just past rest, plus a pad that catches the string
  in front of the bolt guide; they touch only after the bolt has left, so no speed is lost). It cuts the cable load by
  43 % and the string load by 20 %. Tensioner and clamp then stay elastic with margin 1.3 or more, and three of the
  cam's five spots stop yielding. Two spots still go past yield, now settled on two meshes: the corner where the cam
  plate meets the hub on the cable side ("hub corner 2", 585 MPa, margin 0.86; 0.85 at knob C) and the string post
  root (550 MPa, 0.92; 0.90 at C). Both follow the string load, which only the limb-tip pads reduce: even pads twice
  as stiff leave hub corner 2 at 0.94. So no-mark needs the stop pair **and** two cam changes (post about 11 % and
  hub corner about 18 % stronger), and those cam changes are not designed yet: the hub corner sits between the cable
  track and a window corner that SolidWorks already could not round above R2.2.
- **The string stiffness matters a lot here.** With a string 20 % stiffer than the nominal (the top of its known
  range), the stopped cam reaches 666 MPa (0.76). A no-mark design has to cover that too, which is +32 % at hub
  corner 2.
- **Two answers for you (decision card):** (a) accept that a dry fire leaves a small permanent mark on the cam (and
  the Tensioner at knob C), nothing breaks, and add the bolt-blocked latch so it is rare: small parts, about 3 g.
  (b) no marks: two stop arms on the riser (about 30-40 g with pads), a string stopper on the bolt guide, and a
  reworked cam (oval post and a stronger hub corner, still to be designed and proven). **Recommended: (a).**

- **Your oval post has no valid FE answer yet.** The quick FE shape had sharp unrounded joins and moved the cord
  loads, so it cannot judge it; a properly rounded CAD trial is needed. What is known: it can only help the string
  post root (0.92 with the stops; it needs about 9 % less stress there, the hand estimate of a 3.2 mm oval is 25 %
  less), and it does nothing for hub corner 2 (0.86), which needs its own change.
- **What one dry fire was studied for:** one unstopped dry fire, not repeated ones (no numbers for more: each one adds
  permanent strain at the same spots). Covered: string stiffness EA 222.5 kN (nominal) and limb E 35-40 GPa, knob at
  (b) or at C. At the stiff end of the string band (EA 270 kN) the loads are about 12 % higher: the cam's break
  margin stays large (Neuber hand estimate from the p1 peak 720 MPa x 1.12: plastic strain about 1.0 %, against 3.5 %; not solved), but
  the Tensioner at knob C would reach about 3470 N, just over the 3431 N it is proven to hold (not proven beyond).
  Only scaled from earlier audited solves, not solved here: the cable knob (1.05, DRY-LOADS), the riser (FE-RISER2's
  dry fire, 3789 N tip push, above today's 3036 N: margin 1.45). Not checked by this task: the strings, the limbs, the
  axle pin and the screws.
- **(a) After a dry fire, before shooting again, look at:** the cam's five spots (the floor corner by the lobe, the
  R4.5 window corner, the cable post root, the hub corner on the cable side, the string post root: cracks or a
  shiny or rippled patch), the Tensioner wing and the knob seat (a dent, the knob sitting lower), the string and
  cable (cut or flattened strands, the serving, the eye on the post), the limbs (cracks or delamination at the tips
  and the clamp) and that the cam still turns freely on its axle. Replace anything cracked; a dull permanent mark
  without a crack is what (a) accepts.
- **(b) cost:** new parts: two 7075 stop arms (hand calculation: 12-14 mm deep, M5 x2 each), two PU tip pads, a
  string stopper with two PU pads on the BoltGuide; about 30-40 g plus pads and four M5 screws; a cam redesign (oval
  post with a swept groove, a hub-corner change), about 2-4 h of CAD trials; to re-solve: the cam on two meshes at
  the stop loads, the riser with the arm load, the BoltGuide plates under the 3.1 kN stopper, the cutter clearance
  and the cam's swept clearance at every pose, the twin's dry-fire fields; and it still has to cover the string-
  stiffness range (+14 %).

## 1. Today's parts at the true dry-fire peak

### 1.1 Tensioner (CAD-A3 = TENS-ROOT2 design, `docs/fe/inputs/Tensioner.step`): solved, two meshes

`docs/dryfire/dry_fix_fe.py` (FE-BOW's half model, clamp and couple, EP, NLGEOM), PEEQ by region from
`dry_fix_post.py` → `dry_fix_peeq.json`. Mesh A = FE-BOW's lean EP mesh + h 0.45 balls (55-57 k nodes); B = FE-BOW's
linear mesh + h 0.25 balls (101-105 k nodes). Simulated.

| case | load N | mesh | wing vm / PEEQ | root vm / PEEQ | knob seat PEEQ (r < 4.5) | max disp mm | verdict |
|---|---|---|---|---|---|---|---|
| (b) E35 | 2749 | A `2ecdde92c9c58050` | 516.8 / 0.05 % | 423.3 / 0 | 0.43 % (1.4 mm zone) | 0.568 | yields slightly, holds |
| (b) E35 | 2749 | B `3f34d4f910d33fc7` | 514.4 (-0.5 %) / 0.08 % | 409.1 / 0 | 0.45 % (1.5 mm) | 0.601 | same |
| (b) x1.5 | 4124 | A `2af8711a4da31597` | 553.6 / 0.69 % | 546.9 / 0.25 % | 1.43 % | 0.823 | **no fold at 1.5 x** |
| C E40 | 3099 | A `d7192b51722a5ef0` | 581.3 / 1.86 % | 557.8 / 0.33 % | 1.77 % | 0.873 | yields, holds |
| C E40 | 3099 | B `1c48dec915fb6770` | 574.5 / 1.66 % (-11 %) | 554.8 / 0.31 % | 1.62 % | 0.866 | same |
| C x1.5 | 4648 ramp | A `eddc569a8280d1e0` | solver stalled at load fraction 0.7381 = **3431 N** (stopped by the coordinator 01:45; exit -1, not converged) | | | 0.9555 at 3431 N | **no fold up to 3431 N (1.11 x C E40)**; no limit point seen |

- The C x1.5 probe ramps the load linearly over one static step (no `*AMPLITUDE` in the deck). Its `.frd` (read with
  `scratch/frd_disp.py`, max |u| per increment) shows no softening before the stall: the tangent compliance just
  before it (1.16 mm per unit load fraction, 0.70-0.73) is below the initial one (1.44), and the last 0.005 of load
  adds 0.005 mm. The stall (increments cut to 9e-6) is a solver stall (contact or local element), not a fold. So the
  fold load at C is above 3431 N (mesh A only, `simulated`); it replaces the earlier "between 3099 and 4648 N".
- **No yield:** fails at (b) by a hair: elastic 535 MPa scaled from FE-BOW's converged b_shot_E40 (442.1 MPa at
  1708 N, +0.04 %), margin 0.94; first yield at about 2585 N (EA about 200 kN). At C E40 the elastic stress is about
  690-730 MPa (margin about 0.7, DRY-LOADS scaled).
- **No break:** passes. Peak plastic strain 1.7-1.9 % at C E40 against 7 % minimum elongation (7075-T6 plate,
  MMPDS-type minimum, `assumed`; halved for notch triaxiality, 3.5 %, still 1.9x). The loaded displacement grows by
  only 1.5 % from mesh A to B and stays under 0.9 mm: no hinge. At (b) the part carries 1.5 x the peak.
- FE-BOW's "collapse 2575-3209 N" was the knob 2 mm down the take-up leg past C and a load-controlled cutback, not
  knob (b); it does not apply to (b) (superseded line below).
- Permanent set at the knob seat: the plastic zone is local (r < 1.5 mm at (b), up to 8 mm at C); an unloading step
  is not in `tools/fe` yet, so the permanent offset is not given as a number.

### 1.2 Cam: FE-1212 trial 7 (`docs/dryfire/LeftCam_2026-12-12_trial7.step`): solved, two meshes

`dry_fix_fe.py cam`: FE-1212's trial-7 model (frictionless pin, wrapped cord loads) at b E35 with the cord directions
at the peak pose (DRY-PAST b: primary turned 6.4 deg, cable 5.3 deg from brace). p0 = FE-1212's pass-0 mesh fields
(159 k nodes); p1 = p0 + h 0.06 balls (r 0.18) on every p0 spot (194 k nodes). Equilibrium error 0.03 %. Simulated.

| spot (trial 7) | elastic p0 `0fb99e9b` | elastic p1 `6d73cfe2` | p0→p1 | FE-1212 converged x load ratio (scaled bounds) | margin (p1) |
|---|---|---|---|---|---|
| floor/lobe R0.2 (-2.4, 13.5, 0.62) | 664.0 | 719.6 | +8.4 % | 699-761 | **0.70** (0.66-0.72) |
| hub blend / R2.2 corner 2 (5.8, -9.9, 0.0) | 595.1 | 691.4 | +16 % | 689-750 | 0.73 (0.67-0.73) |
| R4.5 corner (-1.15, 14.9, 0.6) | 692.4 | 702.8 | +1.5 % | 675-735 | 0.72 |
| post root R0.5 (11.4, 4.4, 0.13) | 690.3 | 691.4 | +0.2 % | 639-695 | 0.73 |
| H1 root R0.5 (-5.6, 13.4, 0.0) | 653.3 | 658.4 | +0.8 % | 655-714 | 0.76 |

| elastic-plastic (same meshes, NLGEOM) | p0 `3ed5c87d` | p1 `b9a462f2` |
|---|---|---|
| max PEEQ | 0.54 % | 0.67 % (+24 %) |

- **No yield: fails** at b E35 by about 40 % (worst margin 0.70 on p1; 0.66-0.73 by the converged bounds), five
  spots within 10 % of each other. Three spots agree within 1.5 % between the two meshes; the floor/lobe and the hub
  blend move 8-16 %, and their p1 values sit inside the bounds from FE-1212's three-mesh converged shot (which this
  replaces as the verdict; the bounds hold for a linear part). At C E40 the loads are 2-13 % higher: margins about
  0.62-0.70 (scaled).
- **No break: passes.** Max plastic strain 0.54 % (p0) / 0.67 % (p1). The peak PEEQ is a local value that still
  moves with the mesh (+24 %), but both are under 1 %, against 7 % (3.5 % with the notch halving): margin at least 5
  on the criterion. The hand Neuber estimate of session 1 (0.86-1.07 %) is of the same order and conservative. Nodal
  von Mises in the EP solve reaches 570 MPa: that is extrapolation from the integration points to the nodes (570 MPa
  on the bilinear curve would be 4.9 % plastic, which no integration point has).

### 1.3 LimbClamp (FE-BOW 3-body contact assembly): elastic-plastic, two meshes at the blind corner

`dry_fix_clamp.py` (session 3): FE-BOW's clamp assembly at the dry-fire axle load, 7075-T6 bilinear (as the cam),
steel pin elastic, NLGEOM, two blind-corner mesh sizes; PEEQ read by `scratch/clamp_peeq.py`-style post in
`dry_fix_clamp.json`. Equilibrium error 0.00002 %. Simulated.

| case | axle N | blind-corner h | key | wall vm / PEEQ | bore-step edge peak PEEQ | plastic zone (PEEQ > 0.2 %) at the corner | max disp |
|---|---|---|---|---|---|---|---|
| b E35 | 3589 | 0.25 (82 k nodes) | `e0aea67540b6d464` | 298.3 / 0 | 2.38 % | 255 nodes, radius 2.15 mm | 0.562 mm |
| b E35 | 3589 | 0.18 (85 k nodes) | `da49ed60b5c0b234` | 305.1 (+2.3 %) / 0 | 5.48 % (+130 %) | 553 nodes, radius 2.37 mm (+10 %) | 0.564 mm |
| C E40 | 4003 | 0.25 (82 k nodes) | `e0a0056226469f62` | 327.8 / 0 | 3.51 % | 333 nodes, radius 1.93 mm (in the 1.5 mm ball) | 0.631 mm |

- **No yield in the wall:** 298-305 MPa at b E35 (margin **1.65**, two meshes within 2.3 %), lower than the scaled
  334 MPa (the corner's yielding sheds load); C E40 327.8 MPa (**1.53**, one mesh; the wall moved 2.3 % between meshes at b).
- **The Ø5/Ø6.05 blind-bore step edge** yields, as it already does in a normal shot (628-818 MPa elastic at 1985 N,
  FE-BOW). Its peak plastic strain does not converge (2.4 % → 5.5 % from h 0.25 to 0.18): the model's step is a
  sharp edge, so the number depends on the mesh, not on the part. The plastic zone does converge (2.15 → 2.37 mm,
  +10 %), stays local, and the wall around it stays elastic, and the clamp's displacement changes 0.4 %: **no
  collapse**. **No break cannot be answered for a sharp edge**: it depends on the real corner radius at the bore step
  (a drill-point cone or a turned radius). Cheap fix, for the drawing (not applied): R0.3 or larger on the bore-step
  corner, then one EP solve of that corner answers it. Until then the clamp's no-break rests on the contained zone
  and on the strain at h 0.25-0.18 (b E35: 2.4-5.5 %; C E40: 3.5 % at h 0.25, so more at h 0.18), inside 7 % but
  above the halved 3.5 % at the finer mesh or at C.
- With the stop pair (axle 2061-2118 N): wall 192-197 MPa (2.55-2.62, scaled).

## 2. Options, one table

Functions every option must keep: cam: string post and its groove that the 3 mm shank goes round, cable boss with its
Ø6.97 fixture hole, Ø10 bore, the R10/R11 tracks unchanged (draw curve), the eye length; Tensioner: the take-up
slot from (b) to C and its reserve; LimbClamp: the axle bore and limb seat; whole bow: 11 J at the bolt, limb strain
0.77 % at full draw, 600 N at the nut.

### 2.1 Cam FE screens (`dry_fix_screens.py`, elastic, p0 mesh, cord directions at the peak pose; simulated)

Each option against the unchanged cam on the same mesh rules, unstopped (b E35) and with the stop pair (b E35). MPa.
The steel options are bonded (an upper bound of a pressed fit); nodes on the steel interface are left out of the
aluminium post values.

| option (key) | load | floor/lobe | R4.5 corner | H1 root | hub blend (corner 2) | post root (orig. spot) | post root, any | worst margin | reading |
|---|---|---|---|---|---|---|---|---|---|
| unchanged (`a0b358fd`) | dry b E35 | 664.0 | 692.4 | 653.3 | 595.1 | 690.3 | 690.3 | 0.73 | p1: 0.70 (table 1.2) |
| unchanged (`7419ca6c`) | **stop pair** | 404.0 | 426.9 | 376.3 | 502.9 (x1.16 p1 → about 584) | **548.8** | 548.8 | **0.92 post root; about 0.86 hub blend** | three of five spots elastic |
| 2c. H1 steel plug (`1c822a6d`, `7009dc27`) | dry / stop | 663.9 / 404.2 | 692.3 / 427.0 | 653.9 / 377.0 | 596.1 / 504.5 | 691.3 / 550.0 | | same as unchanged (±0.3 %) | **no effect**: the H1 root sits outside the plug's reach |
| 1b. oval post 3.2 mm (`46c5fc13`, 446 k nodes) | dry b E35 | 666.2 | 711.3 | 652.3 | 387.5 (?) | 735.7 (+6.6 %) | 766.8 at a junction | - | **inconclusive** (below) |
| 1b. oval post 3.2 mm (`2c3fbfb7`) | stop pair | 411.6 | 442.7 | 377.9 | 327.4 (?) | 582.9 (+6.2 %) | 624.6 at a junction | - | same pattern: no relief at the root |
| 2b. whole steel post r 4.52, bonded (`4867bda3`) | dry b E35 | 662.6 | 691.7 | 652.2 | 591.9 | aluminium at r ≥ 4.54: 561.0 (-19 %); on the joint line 888 (mixed with steel) | | 0.73 (unchanged spots) | **no**: the four other spots move ±0.5 %; the post peak moves onto the steel-aluminium joint at the floor (bi-material corner, 561-888 MPa, mesh-dependent) and the groove lip on the joint rises 469 → 671 |
| 2b. whole steel post (`970556fa`) | stop pair | 402.9 | 426.3 | 375.7 | 500.2 | aluminium at r ≥ 4.54: 445.9 (1.13); on the joint 705.9 (mixed) | | joint decides | with the stops the aluminium beside the joint clears (1.13), but the joint line itself (bi-material corner, groove lip 534) is unresolved |
| 2a. steel core Ø4, bonded (`0de81d90`, `3b5a3e69`) | dry / stop | 661.7 / 402.5 | 691.1 / 426.0 | 654.3 / 376.8 | 591.0 / 499.5 | aluminium at r ≥ 2.02: 663.1 / 527.2 (-3.9 %) | | 0.73 dry; stop: post 0.95, hub corner 2 about 0.86 | **no**: post root -3.9 % (hand said -10 %), other four spots ±0.7 % |
| **unchanged, p1 mesh** (`247358bf`) | **stop pair** | 435.7 | 432.9 | 379.8 | **585.0** (p0→p1 +16.3 %) | **549.6** (+0.15 %) | | **0.86 hub corner 2; 0.92 post root** | settles the scaled 584: two meshes on both deciding spots |

- Stop pair, unchanged cam: the post root stays the worst converged spot (p0→p1 +0.2 % in the dry solve), margin 0.92.
  The hub blend reads 502.9 on p0 but moved +16 % from p0 to p1 in the dry solve; with that ratio it is about 584
  (margin about 0.86, `scaled`); `p1:base` (stop pair on p1, session 3) gives 585.0: settled at 0.86 (two meshes,
  +16.3 % p0→p1 as in the dry solve; FE-1212's three-mesh shot moved this spot 0.8 % from p1 to p2).
- The oval screen is not usable as a verdict: the screen geometry sweeps the cam column under the post with the cam
  outline, which leaves unblended re-entrant corners where the swept outline meets today's (peaks of 767 MPa at
  (8.2, 12.1) and 3809 MPa in the groove at (10.1, 8.7, 2.1), both junction artefacts), and the wrapped-cord load
  faces change with the post (the hub blend dropping from 595 to 388 MPa, far from the post, says the load moved). It
  shows no relief at the original post root (736 against 690 MPa). An oval post has to be built in the CAD with its
  junctions blended before an FE verdict; DRY-LOADS' section ratio (x1.25 at 3.2 mm) stays a hand estimate.

### 2.1b Stop settings on the p1 mesh, by superposition (`dry_fix_superpose.py` → `dry_fix_superpose_p1.json`)

The cam model is linear elastic with the cord directions held at the peak pose, so every node's stress tensor is
Tp·a + Ts·b. The p1 dry solve (`6d73cfe274a7bebe`) and the p1 stop solve (`247358bfc05c288b`) share the mesh (nodes
identical, checked) and give a and b (it reproduces both input solves, which only checks the arithmetic). The
frictionless pin contact is the one non-linearity; the new rows are interpolations between or near the two solved
load pairs and were not checked by a third solve (`simulated`, superposed). Loads from
`stop_study2.json` (simulated). MPa, margin at 503.

| stop setting (string stopper k/gap, tip pad k/gap) | Tp / Ts N | hub corner 2 | post root | floor/lobe | R4.5 corner | H1 root |
|---|---|---|---|---|---|---|
| none, b E35 | 1390 / 2749 | 691.4 (0.73) | 691.4 (0.73) | 719.6 (0.70) | 702.8 | 658.4 |
| 2000/4 + 2000/3, b E35 | 1119 / 1574 | 585.0 (0.86) | 549.6 (0.92) | 435.7 | 432.9 | 379.8 |
| 2000/4 + 2000/3, **C E40** | 1135 / 1626 | **591.8 (0.85)** | **557.6 (0.90)** | 448.6 | 445.2 | 392.3 |
| 2000/4 + **4000**/3, b E35 | 1016 / 1342 | 534.9 (0.94) | 497.9 (1.01) | 375.9 | 374.8 | 324.3 |
| 2000/4 + 2000/3, b E35, **EA 270.2 kN** | 1284 / 1922 | 666.3 (0.76) | 632.0 (0.80) | 526.0 | 520.8 | 463.1 |

- Both deciding spots follow Tp (tip 2000 → 4000: Tp -9 %, Ts -15 %, hub corner 2 -8.6 %, post root -9.4 %). The
  string stopper does not lower Tp (alone it raises it 0-3 %, DRY-LOADS); only the tip pads do, so a stiffer stop
  set cannot close the gap: the best setting studied leaves hub corner 2 at 0.94, and pads at 4.8 kN per side.
- **Sensitivity (rule 2):** EA (string stiffness, 158.9-270.2 kN bracket in DRY-LOADS) moves the stopped cam +14 %
  at the top of its range; knob C against (b) +1-1.5 %; tip pad stiffness ±9 %; the pin contact non-linearity
  assumed small (the pin patch stays on the same side for both solved load pairs; not separately checked).
- What the no-mark cam needs on top of the stop pair: hub corner 2 x1.18 and post root x1.11 at C E40 nominal EA;
  x1.32 and x1.26 at EA 270.

### 2.2 The table

| option | cam worst margin | Tensioner | LimbClamp wall | mass / inertia | bolt energy (154 gr) | machinability | functions | status |
|---|---|---|---|---|---|---|---|---|
| 0. today, unstopped | **0.70** (FE p1, b E35; 0.66-0.73 bounds), about 0.62-0.70 at C E40 | 0.94 el.; EP holds, 1.9 % PEEQ at C, no fold to ≥ 3431 N | 1.65 (EP FE b E35, two meshes); bore-step edge yields locally (zone 2.2-2.4 mm, peak strain mesh-dependent) | - | 12.08 J (49.21 m/s, simulated) | - | all | **no yield: fail; no break: pass** (cam PEEQ 0.54-0.67 %, FE two meshes) |
| 1a. round post R4.09 (cutter limit) | post root only x1.07 (scaled); other four spots unchanged | - | - | +0.1 g | 0 | as today | all | does not reach no-yield |
| 1b. oval post stretched 3.2 mm away from the pull | FE screen inconclusive (junction artefacts, no relief seen at the root); hand x1.25 at the root section | - | - | +0.55 g (FE geometry +194 mm³), I +2 % | < 0.05 J (assumed) | same cutter, longer eye; cam outline grows 3.2 mm at the post | all, eye +2 x stretch; swept clearance unchecked | alone: no (four other spots); with stops: needs a blended CAD trial |
| 2a. steel core Ø4 in the post (bonded) | **0.73 unchanged** (FE p0: post root -3.9 %, other four ±0.7 %); with stops post 0.95, hub corner 2 0.86 | - | - | +0.3 g | 0 | drill + press, bond | main post no longer solid | **no** (FE screen) |
| 2b. whole post a steel pin (r 4.52 incl. root round) | **0.73 unchanged** (FE p0: other four spots ±0.5 %; post peak moves onto the steel-aluminium joint, 561-888 MPa) | - | - | +1.5 g | 0 | socket at the cam edge (aluminium on one side only) | fixture post lost | **no** (FE screen) |
| 2c. H1 boss steel plug in the Ø6.97 hole | **no change** (FE, ±0.3 % at every spot, dry and stopped) | - | - | +0.8 g | 0 | press-in | fixture hole lost | **no** |
| 3. Tensioner wing +1 mm / knob kept at (b) | - | (b) 0.94 → about 1.1 (t² law, assumed) | - | +3 g | 0 | Gabriel's mill, one set-up | (b) only drops the slot's reach to C | partial; not needed with the stop pair |
| **4. stop pair** (tip pads 2000 N/mm at 1.39 mm + string stopper 2000 N/mm at 4 mm) | **0.86** hub corner 2, **0.92** post root (FE p0 and p1); 0.85 / 0.90 at C E40; 0.76 / 0.80 at EA 270 (superposed); other three 1.15-1.34 | elastic, ≥ 1.31 (scaled) | 2.55-2.62 (scaled) | two 7075 arms about 27 g + pads | 0 (pads touch after release, 49.209 m/s, simulated) | arms milled flat; PU pads bought | all; new parts | **recommended core** for no-yield; riser mount FE open |
| 4' stiffer tip pads (4000 N/mm) | 0.94 hub corner 2, 1.01 post root (superposed p1) | as 4 | as 4 | arms for 4.8 kN per side (h 14-16.5 mm, about 40-50 g) | 0 (49.208 m/s) | stiffer pad (harder or thinner PU) | all | does not close hub corner 2 |
| 4 + post/hub change = **package (b)** | needs hub corner 2 x1.18 and post root x1.11 (C E40), x1.32 / x1.26 at EA 270 | as 4 | as 4 | as 4 + about 0.5 g cam | 0 | hub corner 2: between the cable track (z ≤ -0.6) and the R2.2 window corner that SolidWorks would not round above R2.2; post: oval with a swept groove | all (eye +6.4 mm, swept clearance to check) | **not designed** (Next steps) |
| 5. latch blocked without a bolt (pawl on the sear) | makes a dry fire unlikely; survives none | - | - | about 3 g | 0; trigger pull +1-2 N (assumed) | two small parts | latch checks rerun | add-on, not a survival measure |

Stop mounts (hand, `assumed`): a 7075 arm from the riser, 30 mm reach, 10 mm wide, needs 12 mm depth for margin 1.2 at
the 3.38 kN per side of C E40 (27 g for the pair); the string stopper puts 3.1 kN into the BoltGuide front or mid plates
(1.56 kN per pad, 19.5 MPa on a 10 x 8 mm PU pad, near the PU 90A limit). The riser's own stress under the arm load is
not checked yet.

**Stop arm on the riser (hand calculation, session 3, `assumed` geometry; not FE).** A 7075-T6 cantilever, 10 mm
wide, foot bolted to the riser with two bolts at spacing s along the arm (the far bolt takes the root moment in
tension, M/s; the heel bears on the riser face). Margin target 1.2 on Sy 503 for the arm, bolt proof load for the
bolts (M4 12.9: 8.5 kN, M5 12.9: 13.8 kN).

| pad force per side | reach L | arm depth needed | bolt tension (s 20 / 16 mm) | M4 margin | M5 margin |
|---|---|---|---|---|---|
| 2.93 kN (b E35) | 30 / 40 mm | 11.2 / 12.9 mm | 4.4-5.5 / 5.9-7.3 kN | 1.55-1.94 / 1.16-1.45 | 2.5-3.1 / 1.9-2.4 |
| **3.38 kN (C E40)** | 30 / 40 mm | **12.0 / 13.9 mm** | 5.1-6.3 / 6.8-8.5 kN | 1.34-1.68 / **1.01-1.26** | 2.2-2.7 / **1.6-2.0** |
| 4.77 kN (tip pad 4000 N/mm) | 30 / 40 mm | 14.3 / 16.5 mm | 7.2-8.9 / 9.5-11.9 kN | 0.95-1.19 / 0.71-0.89 | 1.5-1.9 / 1.2-1.5 |

- Use M5 and s ≥ 20 mm: margin ≥ 1.6 at C E40 even at 40 mm reach (DRY-LOADS: no riser part within 40 mm of the
  tip today). M5 in 7075 with 8 mm engagement strips at about 24 kN (0.6·π·5·8 mm² x 315 MPa shear, `assumed`):
  margin about 3.5. Heel bearing (bolt pull plus pad force, about 10.2 kN at 40 mm reach) on 3 x 10 mm, 340 MPa: margin
  about 2.2 on a 1.5·Sy bearing allowable.
- Mass: about 27 g (30 mm reach) to 40 g (40 mm) for the pair, plus pads and four M5 screws.
- Not checked: the riser wall's own bending under the bolt pull (needs the riser FE with the arm load; the riser's
  dry-fire peak today is 346.7 MPa, margin 1.45, FE-RISER2, and the stops lower the limb loads it carries).

**Recommended package: (a), converged.** Gabriel picks between (a) and (b) (decision card in the result block).
- **(a) Accept a small permanent mark, nothing breaks, and block the latch without a bolt (5).** No-break is
  converged on two meshes: cam PEEQ 0.54-0.67 %, Tensioner 1.7-1.9 % at C and no fold to at least 3431 N, LimbClamp
  (section 1.3). Cost: the latch pawl, about 3 g, two small parts, the latch checks rerun; nothing else changes.
- **(b) No mark: stop pair (4) + cam rework.** The stop pair is the only option that moves all five cam spots and
  makes the Tensioner and clamp elastic; it leaves hub corner 2 at 0.86 (0.85 at C) and the post root at 0.92 (0.90),
  two meshes. No stop setting closes that (stiffest studied: 0.94), and no steel option acts there (FE: H1 plug no
  change, steel core -4 %, whole steel pin moves the peak onto the joint). The cam therefore needs hub corner 2 x1.18
  and the post root x1.11 (x1.32 / x1.26 to cover the string-stiffness range), which no design reaches yet: an oval
  post with a swept groove and a reshaped hub corner, both still to be built and solved (Next steps). Cost: two
  riser arms with M5 screws and PU pads (about 30-40 g), a string stopper on the BoltGuide (3.1 kN into its plates,
  PU near its limit), the riser checked under the arm load, a cam redesign. No change reaches no-yield unstopped
  (best unstopped cam margin 0.70-0.73).
- Why (a): it is the option that works and disturbs least (DESIGN_LOCK section 0): the break margin is large (cam
  PEEQ at most 0.67 % against 3.5 %, Tensioner holds 1.1x at C and 1.5x at (b)), a dry fire is an accident the latch
  blocker makes rare, and (b) adds parts and mass and still depends on a string stiffness that is not measured.
  Whether a permanent mark is acceptable is Gabriel's goal, hence the card.

## Decisions

1. **Cam verdict from this task's own solves at the peak pose, two meshes**; where p0 and p1 differ by more than 5 %
   (floor/lobe, hub blend) the verdict uses the p1 value and states FE-1212's converged bounds beside it. A third mesh
   was not run: every bound and every mesh gives a margin under 0.8, so it would refine, not reverse, the verdict.
2. **Tensioner judged at knob (b) and C, E35 and E40, with FE-BOW's model**; its 1.5 x fold probe replaces FE-BOW's
   collapse range for knob (b); at C the stalled probe is read as "holds at least 3431 N" from its displacement
   history, not as a fold load.
3. **Break criterion: PEEQ < 7 % minimum elongation, halved to 3.5 % for notch triaxiality** (`assumed`), plus no
   loss of equilibrium at 1.5 x for the fold. Alternative: a damage model (no data for this material lot).
4. **LimbClamp scaled with the axle load (sessions 1-2; replaced by its own EP solve in session 3, section 1.3)** (DRY-LOADS' convention, conservative against the tip-on-limb load,
   x1.81 against x1.53); its EP corner solve waits (coordinator order).
5. **Option screens on one mesh (p0) as ratios to the unchanged cam on the same mesh**, two load sets; the package's
   deciding numbers get a p1 solve. Steel modelled bonded (upper bound): if a bonded steel part does not help, a
   pressed one helps less.
6. **Oval post modelled as the post and the cam column under it stretched together**: the post stands on the cam's
   outline (no aluminium beyond r 3.5-4.0 mm toward 86 deg at any height, gmsh probe 12-13), so an oval post needs the
   cam outline grown by the stretch there (swept-space clearance to limbs and cable not checked).
7. **`tools/fe` fix (session 1):** CalculiX writes the plastic strain block as `PE`, `tools/fe` looked only for
   `PEEQ`; `api.py` accepts both. No check or threshold changed.

8. **Stop settings read by superposition on the p1 mesh** (session 3) instead of a solve per setting: the model is
   linear elastic with fixed cord directions, and the two solved p1 cases share the mesh. Alternative: one solve per
   setting (four more Winder solves for numbers that only rank settings). The superposed rows are labelled as such.
9. **The blended SolidWorks cam trial was not built in session 3.** Trial 7's post is one extrude (Sketch2/Sketch5)
   with the groove revolved about the post axis (Cut-Revolve1); an oval needs the groove re-made as a near-side sweep
   with run-outs, the cam outline grown, and the joins re-filleted. Hub corner 2 (part (5.84, -9.88, 0), where the
   R0.5 hub-step fillet under the plate meets the R2.2 corner of Fillet10) sits 0.1 mm above the cable track
   (z <= -0.6) and beside a corner SolidWorks refuses above R2.2 (FE-1212 session 6). With two FE meshes behind the
   clamp solves on Winder this could not finish in the session, and it is needed only for package (b). Decided: hand
   (a)/(b) to Gabriel with (a) recommended, and specify (b)'s cam work in Next steps. Alternative: continue the CAD now
   (about 2 h of SolidWorks plus FE, possibly wasted if he picks (a)).
10. **Coordinator 12-13 03:05 order followed:** core4, p1:base, LimbClamp EP, then the cam trial if time, stop mount
   by hand, the two answers (a)/(b) and a decision card.
11. **Continuation 2: Gabriel's 12-13 10:15 answer replaces the (a)/(b) card** (no stops; cam and Tensioner rework
   only). Package (b) and every stop row of section 2 are kept as record only.
12. **No cam CAD trial built.** Even with generous hand factors from FE-1212's measured levers no spot set reaches
   margin 1.0 (best 0.76 nominal, 0.64 band top, hub step deciding; floor/lobe alone 0.91 / 0.75). A CAD trial would
   refine a "no" into a slightly better "no"; the SolidWorks connection was also down. Alternative: build the oval post
   and floor raise anyway (2-4 h) to put an FE number on the best 7075 cam: worth it only if Gabriel keeps 7075 and
   wants the best mark-limiting shape.
13. **Titanium cam reported, not chosen**: the only cam change found that reaches about 1.0, but it changes mass,
   inertia, the shot and the dry-fire loads, and the making (money, tooling): Gabriel's (DESIGN_LOCK section 0).
14. **Tensioner judged with TENS-ROOT2's linear model (per kN)** rather than FE-BOW's EP model: no-yield is a linear
   question, the model's mesh rules are converged on today's part (L0 → L2 within 1.3 %), and it runs on this PC
   (Winder away). Variant numbers are one mesh (L0); the second mesh (L1) waits for the variant worth drawing.
15. **Wing thickened downward, not outward**: downward meets only the knob's own screw and nut (longer screw), keeps
   the slot, knob travel and the cable height; outward growth of the nose was already used by TENS-ROOT2.
16. **Continuation 3: Gabriel's 12-13 11:50 answer replaces the 10:15 card.** He picked (a): 7075 cam with a mark,
   wing +2.5 mm with a longer knob screw, knob keeps its full slot, and the oval post only if easy.
17. **The wing change is one dimension in his part (Boss-Extrude5 D1 5.0 → 7.5), built as T5 (thickness only), not
   T2.** T2's leg-end round R11.45 does not build in his `Sketch10`: at R10.95 and above the C arc between the slot
   rounds flips and the contour self-intersects. His card also named only the thickness. Alternative: T2 with a
   reworked Sketch10 (more than one edit; T2 L1 was stopped unfinished for this reason).
18. **Knob screw M6x20, not M6x18.** M6x20 keeps the nut's full thread (5.0 mm against 4.4); its tip 1.4 mm below the
   nut meets nothing within 3 mm. "2.5 mm longer" is not a stock length.
19. **Oval post dropped** (section 4.3): the groove is a revolve about the round post, and the post sits on the cam
   outline, so an oval changes more than the post's own sketch and rounds and moves the cord anchor. Gabriel's rule
   for "easy" fails before any solve.
20. **Tensioner FE stays on TENS-ROOT2's OCC model, not a mesh of the CAD STEP**: its mesh rules are converged (balls
   on the peaks), and the added volume matches the CAD to 0.04 % (3440.6 against 3442.0 mm³). Alternative: mesh the
   STEP (new mesh rules, a new convergence study, the 12-04 chamfer edge CAD-SYNC2 left open).
21. **SolidWorks:** scratch copies only (`scratch/sw/Tensioner_DRYFIX_T2.SLDPRT`, `_N.SLDPRT`), never saved. SolidWorks
   crashed at 12:13 while the second copy was being closed unsaved; nothing was lost, and the coordinator restarted it.
   Gabriel's `Tensioner.SLDPRT` keeps its 12-12 11:13 save.
22. **Recommended Tensioner: T6 = the wing +2.5 mm (his pick) plus the leg-end round R10.45.** T5 alone holds 0.95 at the band-top corner (C E40 EA 270, two meshes) and 1.03 at the nominal string. T6 reaches 1.02 / 1.10 for +1.15 g and one more sketch number (plus a chamfer re-pick), so the wing stays elastic as card (a) promised. Alternatives: T5 only (accept a small mark at the slot end at the band top; the cam already takes one there), or a thicker wing (weak lever: the r_out foot moved only 160 → 155 MPa/kN from 1.5 to 2.5 mm). Every solve on this PC after 12:40 ran under `heavy_solve.lock` (coordinator 12:40).

## Next steps

Continuation 3 (12-13 11:53-): done: T5 (wing +2.5 mm) in the CAD on a scratch copy, knob fit, FE L0 + L1; T6 L0 + L1; oval post dropped. Left:
1. T6 L1: **done** (147.7 MPa/kN, margin 1.02 at C E40 EA 270). The lock runner `docs/dryfire/dry_fix_locked.py` stays for later solves.
2. If a CAD session is wanted before Gabriel edits his part: check T6 on a fresh scratch copy (`Boss-Extrude5` D1 7.5, `Sketch10` D3 10.45, re-pick `Chamfer1`'s lost edge, rebuild: 0 errors, mass), then close it unsaved. SolidWorks crashed twice on 12-13, so keep the session short.

Continuation 2 (12-13 10:11-11:41): left for after Gabriel's card answer.
1. If he keeps 7075 and the mark (recommended): the Tensioner can still be made elastic at the wing (T2, margin 1.04
   at C E40 EA 270, L0). Solve T2 at L1 for the second mesh: `python docs/dryfire/dry_fix_tens.py T2 1` (about 2.3 GB,
   20-30 min; needs free commit > 4 GB, coordinator 10:38). The root at C does not reach 1.0 (T4: 0.78, only -14 %
   for +1.5 mm on the whole plate); if Gabriel accepts the knob kept at the (b) end, T2 alone (root 1.01, wing 1.48 at
   b E40 EA 270) is the smallest rework: converge it at L1 with knob cases at (b) and the limit of travel he keeps.
2. If he picks titanium: recompute DRY-LOADS with the Ti cam's mass and Izz (27.3 g, 10 340 g·mm²), the shot (BAL),
   then the cam's p1 FE at the new peak.

Earlier sessions:

Done (sessions 1-3): Tensioner and cam at the true dry-fire peak (EP, two meshes, fold reading), option screens
(baseline, stop pair, H1 plug, steel post, steel core, oval quick screen), stop pair on p1, stop settings by
superposition, LimbClamp EP (section 1.3), stop arm by hand, decision card (a)/(b).

Only if Gabriel picks (b):
1. SolidWorks, on a scratch copy only (`scratch/sw/LeftCam_TRIAL8.SLDPRT` = copy of wt2/w2 `LeftCam_TRIAL7.SLDPRT`,
   opened once and closed unsaved in session 3; never Gabriel's own files): (i) the oval post: Sketch2's R4 post arc
   (sketch frame: model = (-sy, sx); centre sketch (8.559, -12.581)) becomes a stadium stretched 3.2 mm toward
   part 86 deg, Sketch5 the same, Cut-Revolve1's groove replaced by a sweep cut of its R1.5 profile (Sketch6) along
   the stadium's near side plus the cutter_envelope run-outs, the cam outline (Boss-Extrude1) grown under the
   stretch, joins filleted R0.5/R0.3; (ii) hub corner 2: open the 0.1 mm step's R2.2 corner away from the hub-step
   fillet (fill like trial 7's corner 1 boss) or thicken the ligament there; the hub-step fillet cannot grow past
   about R0.6 (cable track at z -0.6). Target: every spot <= 503 MPa at the C E40 stop loads (Tp 1134.5 / Ts 1626.3 N;
   today 591.8 hub corner 2 and 557.6 post root on p1), <= 503 at EA 270 to cover the string-stiffness range.
2. FE: `dry_fix_screens.py`-style p0 solve of the new STEP at the stop loads; p1 only if every spot reaches 1.0 (coordinator).
3. Riser FE with the arm load (hand margin above), string stopper's PU pad (19.5 MPa near its limit) and the latch
   blocker's checks.
