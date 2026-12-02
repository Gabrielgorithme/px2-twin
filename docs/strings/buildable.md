# STR-13: the best build the CAD accepts (cams frozen)

2026-12-02, WINDER, lane STR, rework of audit STR-13.1. The audited version is archived in [_archive/buildable_STR-13_audit1.md](_archive/buildable_STR-13_audit1.md).

Every number here is `simulated` (draw_force on the mesh primary track, carriage_statics, STR-09 positions) unless marked otherwise. E is `assumed` at 35 GPa (range 30 to 40; forces and energies scale exactly with E). Bolt efficiency 0.65 is `assumed`. It stands in for all three bolt masses Gabriel asked for (154, 250 and about 400 gr), because BAL-08 is parked (three failed audits) and gives no merged bolt-mass figures. The 11 J floor is therefore checked at 0.65 only. The post regions are CAD-10 r4's (`data/cad_snapshots/2026-12-01_anchor_envelope.json`, cited as merged). In that file the post size and pose margin are `assumed` and the poses are `simulated`. Full tables: [buildable_tables.md](buildable_tables.md). Data: [buildable_summary.json](buildable_summary.json).

**Pick rule (new in this rework).** A pick must hold 5 N of primary tension at brace at E 35 and at its own width (`buildable.FLOOR_N`). The twin's own rule is only "> 0". The first map's 0.77 % optima were tuned to that limit: 0.25 mm more cable made them slack, 0.25 mm less put them over 0.77 % (audit STR-13.1 F2). Each pick is then solved again at cable −0.5 / −0.25 / +0.25 / +0.5 / +1.0 mm and primary ±0.25 mm. Every pick stays tensioned over that whole range (3.1 N or more at +1.0 mm of cable). Strain moves 0.014-0.016 % per mm of cable, so the strain side is the one to watch: cut the cable on the long side (+0.25 mm costs about 0.19 J), never on the short side.

## 1. Answer

| family | rule | best reachable build | stored J (E 30-40) | over today | at the bolt, 0.65 |
|---|---|---|---|---|---|
| today | 517 N, 1.00 %, 20 mm | knob B(-188.19, 27.68) | 19.76 (16.94-22.59) | - | 12.84 |
| **P2, Gabriel: ≤ 0.77 %, full-width strip, ≤ 600 N** | 30 mm | **between-limbs bracket B(-120.0, ±78.1)** | **15.89** (13.62-18.16) | **-3.87** | **10.33** |
| P2 | 30 mm | body-plate bracket B(-143.8, ±45.0) | 15.41 (13.21-17.61) | -4.35 | 10.02 |
| P2 | 25 mm | between-limbs bracket B(-118.8, ±78.1) | 13.18 (11.30-15.06) | -6.58 | 8.57 |
| P2 | 25 mm | body-plate bracket B(-142.5, ±43.8) | 12.80 (10.97-14.63) | -6.96 | 8.32 |
| P1, acceptance line 3: 517 N, ≤ 1.0 %, ≤ 30 mm | | body-plate bracket B(-126.6, ±29.7), 30.0 mm | 24.82 (21.28-28.37) | +5.06 | 16.13 |
| P1 | ≤ 25 mm | body-plate bracket B(-149.7, ±31.9), 25.0 mm | 22.22 (19.05-25.40) | +2.46 | 14.44 |

All rows hold at least 5 N at brace. Each one is the best of a coarse global pass and two seeded local searches (§8).

- **At Gabriel's 0.77 % no build reaches 11 J at the bolt.** 11 J at 0.65 needs 16.92 J stored. The best is 15.89 J (10.33 J at the bolt), 1.03 J short. Dropping the brace floor to "> 0" would add 0.22 J (16.11 J at B(-118.8, 82.5), 3.6 N at brace). Even then it is short, and that build would be on the slack edge. Per Gabriel's instruction the strain is not relaxed; these are the numbers for him.
- **The 30 mm P2 pick between the limbs is 532 N at the nut at E 35 but 607 N at E 40**, 1.2 % over the 600 N overload if E is at the top of its range. At E 40 it would hold 600 N at 29.63 mm (a rip from the 30 mm strip, 15.69 J). The body-plate P2 pick has margin: 515 N at E 40. Its rear-stop hook force is 667 N against 521 N for the body-plate pick (STR-09's method). For hook sizing, see §2.
- **The knob slot and a new Tensioner ear give no valid build at 0.77 %.** Every solve there is slack, over the cap, or valid only with the primary on the flat at brace. The lowest full-draw strain without slack at today's knob, in the R6 groove, is 0.842 % (19.36 J at 30 mm).
- **41 J stored is out of reach** with the cams frozen: 24.82 J at 1.0 % (16.18 J short) and 15.89 J at 0.77 % (25.11 J short). The cam proposal stays in STR-03 (and STR-14).
- Gabriel's interview estimate for 0.77 % (`assumed`, not simulated) was 15-18 J at 25 mm and 18-21 J at 30 mm. The twin gives 13.18 J at 25 mm and 15.89 J at 30 mm on today's cams, both below his range.

## 2. What limits it

- **P2 (0.77 %) is held by strain and brace preload together.** At the 30 mm pick the 5 N floor costs 0.22 J against floor 0. A 10 N floor costs 0.42 J, and 15 N costs 1.11 J (Table 4). Between the limbs, the energy sits on a flat ridge from B(-120, 75) to B(-118.8, 82.5) at 15.66-16.11 J. Rearward of it the curve thins, and above it brace tension is lost. The lowest full-draw strain without slack is 0.630 % between the limbs (9.79 J at 30 mm, B(-105, 75)), 0.705 % on the body plates and 0.842 % on the slot (Table 5). Below those strains the frozen cam's secondary profile gives no preload at brace.
- **P1 (1.0 %, 517 N) is held by strain, the 30 mm stock and the end of the R6 groove together.** The 30 mm pick braces 0.6° inside the CAD's R6 end at 132.079° and lies 0.2 mm from the CAD-10 region edge. Its post centre is 7.7 mm in plan from the primary string, 0.2 mm more than the flange radius. STR-15's CAD curve decides whether the 1.0 % picks are reachable as drawn.
- **Hand force on the as-built lever.** The task target is 100 N; Gabriel's cap is 120 N (2026-12-01). P2 rows need 68-99 N. The P1 bracket rows at 30 mm need 134-136 N and the body-plate 25 mm row 124 N, all over 120 N. The other P1 rows need 115.6-118.1 N (slot, ear, between-limbs 25 mm, CAD-10's roomy pair), under 120 N and over 100 N. Table 2 of the tables gives the best builds at or under today's hand force on the frozen lever.
- **Rear stop.** The force at the rear stop (STR-09's method, x -185.44, hook outer face) exceeds 600 N on three rows: P2 30 mm between the limbs (667 N), P1 25 mm between the limbs (611 N) and today's build (601 N). Flagged for whoever sizes the hooks. Gabriel allows the carriage to be re-sized.

## 3. The feasible set (read from CAD-10 r4, nothing typed in)

| carrier | region used | parts new or changed |
|---|---|---|
| Tensioner knob slot as drawn | the slot axis as CAD-10 gives it, a line 5.0 mm long (`length_mm` 5.0; the task text says 5.1) | strings only |
| new Tensioner ear | CAD-10's new-ear region (15 mm², around today's knob) | Tensioner |
| bracket on the body plates | OutPlateV2 region with the 3.0 mm pose margin, +Y ∩ mirrored −Y; latch-zone pocket (x −180…−164, \|y\| < 29.5) removed | 2 brackets on OutPlateV2, seat z 20.0-23.0 or 9.0-14.0 |
| bracket between the limbs | Between_limbs region with pose margin, +Y ∩ mirrored −Y | 2 brackets (root: riser front edge x −235.64, or the OutPlateV2 face as CAD-10 proposes for B(−115, 45)) |

- Post flange R 7.5, post keep-out R 8.0, pose margin 3.0 and groove z 20.00 (slot) / 21.18 (new post) are read from the file (`buildable.post_numbers`, tested). STR-02's own keep-out (post centre to cam axle ≥ 42.565 mm at every solved state) is applied on top, per solve. Where it binds, the table says so. It excludes CAD-10's points for B(−95, 67.5) and B(−95, 75), and the point for B(−95, 60) on the 1.0 % line. The CAD-10 region edge binds the slot, the ear, the B(−95, 60) point (0.3 mm) and the 30 mm P1 body pick (0.2 mm).
- Margin from the post flange to the nearest part: CAD-10's regions are post centres whose R 8.0 keep-out clears every part at post height, with the 3.0 mm pose margin grown onto the moving footprints. The flange-to-part margin of a pick is therefore at least its "region edge" distance + 0.5 mm to a static part, and + 3.5 mm to a moving one. "Flange to cam pitch" in Table 1 is the margin to the moving cam.
- The auditor's 25.07 J at B(−180, −40) is a crossed anchor whose cable crosses the body plates. It lies 60.7 mm outside CAD-10's body region for that cam.
- **Between-limbs bracket route, not checked.** A bracket rooted on the riser front edge runs about 110-140 mm through z 16.8-30, under the primary string (bottom z 23.89) and beside the cable band (19.68-22.68). No route has been drawn. STR-03 or CAD must show one exists before a between-limbs pick is taken. CAD-10's alternative root, the OutPlateV2 face, is given in Table 3 (65.6 mm reach for B(-120, 78.1)).

## 4. CAD-10's named points, each solved exactly (cable length searched, anchor fixed)

| point (replaces) | 0.77 %, 30 mm | 1.0 %, 517 N | note |
|---|---|---|---|
| B(−170.5, ±31.0) (B(−165, −15)) | no valid build: slack edge at 0.781 %, primary on the flat there | 20.59 J, 21.9 mm, wrap 151.8° | latch zone, clearance to TRIG-10 not checked; bracket 18.5 mm out from OutPlateV2 (CAD-10, not drawn). Not buildable until TRIG-10 clears it |
| B(−102.47, 60.18) (B(−95, 60)) | 14.49 J, brace 20 N | excluded by STR-02's keep-out | 0.3 mm inside CAD-10's region |
| B(−101.44, 68.49) and B(−101.30, 67.78) (B(−95, 67.5), both readings) | excluded by STR-02's keep-out (40.6-40.9 mm < 42.57) | excluded | STR-02 never solved B(−95, 67.5) |
| B(−100.53, 75.43) (B(−95, 75)) | excluded by keep-out (37.0-37.2 mm) | excluded | |
| B(−115, 45), "no carrier drawn" | 14.68 J, brace 17 N | 24.65 J, 29.9 mm | inside the between-limbs region; CAD-10's bracket is from the OutPlateV2 face, 32.5 mm reach |

## 5. Top views

One per carrier: the region (+Y cam; the −Y anchor is the mirror), every solved root (green reachable, amber on the flat at brace, grey invalid or under the brace floor), the pick with its flange circle, the cable at brace and full draw, the cam axle path and the limb at brace (dotted) and full draw.

![slot](buildable_slot.png)
![ear](buildable_ear.png)
![body](buildable_body.png)
![between](buildable_between.png)

## 6. Width and stock (CORE-15 line)

- P2 builds are full-width strips, no rip: 25 mm (scaled_25mm I 239 mm⁴) or 30 mm (I 287 mm⁴). The rectangular I (260 / 312 mm⁴) is the upper bound. The widest limb that holds 0.77 % and 600 N at E 35 is the 30 mm strip (§1 for E 40).
- The 30 mm P1 body pick sizes to 30.0 mm and the between-limbs one to 29.9 mm, both from the 30 mm strip (at most a 0.1 mm trim). `ripped_one_edge` raises above 22.5 mm until CORE-15 adds the stock width. These rows use `scaled_25mm` and keep the rectangular section as the bound the pick is held to.
- Every build wider than 25 mm grows the limb stack outward (inner faces z 16.80 / 30.00 kept, centres 4.3 − (w−25)/2 and 42.5 + (w−25)/2; `buildable_report.stack_z`): LimbClamp ×4, LimbClampSpacer ×4, M4×12 ×8. The draw solve is planar and does not depend on z. The moved z centres enter only the stack geometry, given beside each row.

## 7. Cable on the post and the carrier root (new bracket or ear rows)

The peak post force is 208-393 N over the rows, at or near full draw (draw 140.8-145.5 mm), along the cable. At brace it is 6-59 N. Table 3 gives, per row, the full in-plane moment rx·Fy − ry·Fx at the root CAD-10 names, the worst root point and pose over the whole draw. It also gives the bound |F|max·|r|max with r to the farthest root point (audit STR-13.1 F3: the arm is the distance to the root, not its x component).

| pick | root | arm mm | M in-plane max N·m | bound N·m |
|---|---|---|---|---|
| P2 30 mm, between B(-120, 78.1) | riser front edge (−235.64, 0.20-6.07) | 139.4 | 8.07 | 54.78 |
| same | OutPlateV2 face below the post | 65.6 | 21.64 | 25.78 |
| P2 30 mm, body B(-143.8, 45.0) | OutPlateV2 face below the post | 32.5 | 7.53 | 10.38 |
| P1 30 mm, body B(-126.6, 29.7) | OutPlateV2 face below the post | 17.2 | 3.86 | 6.32 |

On the riser root the cable points nearly at the root at full draw, so the in-plane moment is small. A bracket is still to be sized to the bound, since its own shape decides the real arm. Groove z 21.18 throughout. No bracket is sized here (STR-03 picks first).

## 8. Search and convergence

1. **Coarse global pass** (`buildable_global coarse`, audit STR-13.1 F1). A 15 mm grid over the body-plate and between-limbs regions (76 anchors). Each anchor is solved at five absolute cable lengths, from the Load-pose reference −4 to +20 mm, on both strain lines (1.00 % and 0.77 %): 760 root searches.
2. **Seeded local searches** (`buildable_global search`). The best two roots at least 20 mm apart per carrier and family seed a compass search in (x, y, cable length), steps 5 → 0.625 mm. Each search is refined at 0.3125, 0.156 and 0.078 mm until the last level moves the best by less than 0.1 J (acceptance line 3). The between-limbs P2 search moved from its seed B(-120, 75) (15.66 J) to B(-120, 78.1) (15.89 J at 5 N). The best 5 N solve anywhere in the cache is 0.004 J above the pick, at B(-118.8, 80.0). The body P1 30 mm search found B(-126.6, 29.7) (24.82 J) from its second seed. The first map's pick B(-119.4, 39.4) gives 24.71 J.
3. **Slot and new ear** are a 5 mm line and a 15 mm² region. They keep the local search of `buildable.py` (steps 1 → 0.125 mm) under the same floor.

Cable lengths are absolute (the solved Ls in mm), not relative to the CAD Load pose. Roots and solves are cached in `audit_out/str13/` (not committed). The convergence table per search is in the tables.

## 9. What each carrier buys (over today's 19.76 J; bolt at 0.65, assumed)

| carrier | parts new or changed | P1: 517 N, ≤ 1.0 % | P2: ≤ 0.77 %, full-width strip |
|---|---|---|---|
| strings only (knob slot as drawn) | none (strings re-cut) | 19.81 J, +0.05 J stored, +0.03 J at the bolt | no valid build (slack below 0.842 %) |
| Tensioner only (new ear) | 1 (Tensioner) | 19.91 J, +0.15 / +0.10 J | no valid build |
| new bracket, today's stack (≤ 25 mm) | 2 brackets + knob moved | 22.22 J, +2.46 / +1.60 J (body plates) | 13.18 J, −6.58 / −4.28 J (between limbs) |
| new bracket and wider limb stack (30 mm) | 2 brackets, LimbClamp ×4, LimbClampSpacer ×4, M4×12 ×8 | 24.82 J, +5.06 / +3.29 J (body plates) | 15.89 J, −3.87 / −2.52 J (between limbs); 15.41 J on the body plates |

The anchor alone buys about 0.1 J. A bracket buys 2.5 J at 1.0 % on today's stack, and the wider stack another 2.6 J. At 0.77 % every carrier stays below today's build, which runs at 1.0 %.

## 10. Solver steps (audit D)

`python -m px2_twin.sims.string_opt.buildable_convergence --workers 4` → [buildable_convergence.json](buildable_convergence.json), run on the first audit's five picks. The draw step was halved twice, the elastica RK4 steps doubled twice and the cam polyline step halved twice. Stored energy moved by at most 0.0007 J, and peak, fill and brace tension did not move in the digits shown. The new picks use the same solver and settings; the check was not rerun on them.
