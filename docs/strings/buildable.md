# STR-13: the best build the CAD accepts (cams frozen)

2026-12-01, WINDER, lane STR. Every number here is `simulated` (draw_force on the mesh primary track, carriage_statics, STR-09 positions) unless marked otherwise. E is `assumed` at 35 GPa (range 30 to 40; forces and energies scale exactly with E). Bolt efficiency 0.65 is `assumed` (Gabriel 2026-12-01: placeholder until BAL has numbers). The post regions are CAD-10 r4's (`data/cad_snapshots/2026-12-01_anchor_envelope.json`, cited as merged). Full tables: [buildable_tables.md](buildable_tables.md). Data: [buildable_summary.json](buildable_summary.json).

## 1. Answer

| family | rule | best reachable build | stored J (E 30-40) | over today | at the bolt, 0.65 |
|---|---|---|---|---|---|
| today | 517 N, 1.00 %, 20 mm | knob B(-188.19, 27.68) | 19.76 (16.94-22.59) | - | 12.85 |
| **P2, Gabriel: ≤ 0.77 %, full-width strip, ≤ 600 N** | | **between-limbs bracket B(-140.0, ±60.0), 30 mm** | **15.66** (13.42-17.90) | **-4.10** | **10.18** |
| P2 | same | body-plate bracket B(-148.1, ±48.1), 30 mm | 15.55 (13.33-17.77) | -4.21 | 10.11 |
| P2 | same, 25 mm full width | between-limbs B(-140.0, ±60.0) | 13.05 | -6.71 | 8.48 |
| P1, acceptance line 3: 517 N, ≤ 1.0 %, ≤ 30 mm | | body-plate bracket B(-119.4, ±39.4), 29.9 mm | 24.71 (21.18-28.24) | +4.95 | 16.06 |
| P1 | same, ≤ 25 mm | body-plate bracket B(-150.0, ±31.9), 24.9 mm | 22.19 (19.02-25.37) | +2.43 | 14.43 |

- **At Gabriel's 0.77 % no build reaches 11 J at the bolt.** 11 J at 0.65 needs 16.9 J stored. The best is 15.66 J (10.18 J at the bolt), 1.27 J short. That best is also slack to within 0.5 N at brace: it is the edge of the slack region, not a build to make. With 17 N of brace tension the best is 14.68 J (9.54 J at the bolt), at B(-115, ±45) (Table 4 of the tables). Per Gabriel's instruction the strain is not relaxed; this goes to him with these numbers.
- **The knob slot and a new Tensioner ear give no valid build at 0.77 %.** Every solve there is slack or above the cap. The lowest full-draw strain without slack at today's knob is 0.842 % (19.36 J at 30 mm). The anchor cannot fatten the curve far enough at that strain.
- **41 J stored is out of reach** with the cams frozen: the best is 24.71 J at 1.0 % (16.3 J short) and 15.66 J at 0.77 % (25.3 J short). The cam proposal stays in STR-03 (and STR-14).
- Gabriel's interview estimate for 0.77 % (`assumed`, not simulated) was 15-18 J at 25 mm and 18-21 J at 30 mm. The twin gives 13.05 J at 25 mm and 15.66 J at 30 mm, both below his range, on today's cams.

## 2. What limits it

- **P2 (0.77 %) is held by slack at brace, not by the anchor region.** On every anchor the 0.77 % strain line runs into the slack edge: a longer primary lowers the strain but takes the brace tension to zero first. The P2 optima sit 0.5 to 1.4 N above slack. The lowest strain without slack is 0.725 % on the body-plate carrier, 0.743 % between the limbs, 0.781 % at CAD-10's roomy pair and 0.842 % on the slot (Table 5). Energy near that edge is 13-16 J at 30 mm. This is a property of the frozen cam's secondary profile.
- **P1 (1.0 %, 517 N) is held by three limits at once: strain, the 30 mm stock, and the end of the R6 groove.** The P1 picks brace with the primary leaving the cam 0.2° (body), 1.2° (between) and 1.9° (B(-115, 45)) inside the CAD's R6 end at 132.079°. A fatter curve needs more wrap at brace, which would put the string on the flat. STR-15's CAD curve decides whether these are reachable as drawn; until then they are reported with that note.
- **Hand force.** P1 builds need 134-135 N at the grip on the as-built lever, against the 100 N target and today's 114 N. The P2 builds at 30 mm stay under 100 N (97-99 N). Table 2 of the tables gives the best builds at or under today's hand force on the frozen lever.

## 3. The feasible set (read from CAD-10 r4, nothing typed in)

| carrier | region used | what bound the pick | parts new or changed |
|---|---|---|---|
| Tensioner knob slot as drawn | the slot axis as CAD-10 gives it, a line 5.0 mm long (`length_mm` 5.0; the task text says 5.1) | catch margin, slot end, strain | strings only |
| new Tensioner ear | CAD-10's new-ear region (15 mm², around today's knob) | region edge, catch, strain | Tensioner |
| bracket on the body plates | OutPlateV2 region with the 3.0 mm pose margin, +Y ∩ mirrored −Y; latch-zone pocket (x −180…−164, \|y\| < 29.5) removed | P1: strain, 30 mm stock, R6 end; P2: slack, strain | 2 brackets on OutPlateV2, seat z 20.0-23.0 or 9.0-14.0 |
| bracket between the limbs | Between_limbs region with pose margin, +Y ∩ mirrored −Y | P1: strain, stock, R6 end; P2: slack, strain | 2 brackets (root: riser front edge x −235.64, or the OutPlateV2 face as CAD-10 proposes for B(−115, 45)) |

- Post flange R 7.5, post keep-out R 8.0, pose margin 3.0 and groove z 20.00 (slot) / 21.18 (new post) are read from the file (`buildable.post_numbers`, tested). STR-02's own keep-out (post centre to cam axle ≥ 42.565 mm at every solved state) is applied on top, per solve. Where it binds, the table says so: it excludes CAD-10's points for B(−95, 67.5) (40.6-40.9 mm on the 0.77 % line) and B(−95, 75) (37.0-37.2 mm), and the point for B(−95, 60) on the 1.0 % line. The CAD regions bound only the slot, the ear and the B(−95, 60) point (0.3 mm from the edge at 0.77 %).
- Margin from the post flange to the nearest part (Table 1): CAD-10's regions are post centres whose R 8.0 keep-out clears every part at post height. The 3.0 mm pose margin is grown onto the moving footprints only (cam, tip clamp stack, limbs). The flange-to-part margin of a pick is therefore at least its "region edge" distance + 0.5 mm (R 8.0 − R 7.5) to a static part, and + 3.5 mm to a moving one in the body and between regions. The column "flange to cam pitch" is the margin to the moving cam (STR-02's keep-out). For the slot the flange sits where today's knob sits (CAD-10: 0.05 mm overhang of the ear outline).
- The parts of the regions STR-02 never mapped were probed: forward of the cams (x −53…12) gives no solve; outboard of the limb tips (y 94-132) and between the limbs above y 75 are slack at every probed length, still slack at 1.5 % strain (`audit_out/str13/probe_results.json`, 36 roots).
- The auditor's 25.07 J at B(−180, −40) is a crossed anchor (post on the far side for the +Y cam). It lies 60.7 mm outside CAD-10's body region for that cam, so it is out of the envelope.

## 4. CAD-10's named points, each solved exactly (cable length searched, anchor fixed)

| point (replaces) | 0.77 %, 30 mm | 1.0 %, 517 N | note |
|---|---|---|---|
| B(−170.5, ±31.0) (B(−165, −15)) | no valid build: slack edge at 0.781 %, primary on the flat there | 20.59 J, 21.9 mm, wrap 151.8° | latch zone, clearance to TRIG-10 not checked; bracket 18.5 mm out from OutPlateV2 (CAD-10, not drawn). Not buildable until TRIG-10 clears it |
| B(−102.47, 60.18) (B(−95, 60)) | 14.49 J, brace 20 N | excluded by STR-02's keep-out | 0.3 mm inside CAD-10's region |
| B(−101.44, 68.49) and B(−101.30, 67.78) (B(−95, 67.5), both readings) | excluded by STR-02's keep-out (40.6-40.9 mm < 42.57) | excluded by keep-out | STR-02 never solved B(−95, 67.5) |
| B(−100.53, 75.43) (B(−95, 75)) | excluded by keep-out (37.0-37.2 mm) | excluded by keep-out | |
| B(−115, 45), "no carrier drawn" | 14.68 J, brace 17 N | 24.65 J, 29.9 mm | inside the between-limbs region; CAD-10's bracket is from the OutPlateV2 face, 32.5 mm reach |

The points for B(−95, 67.5) and B(−95, 75) were each solved at nine cable lengths from 53 to 65 mm (the Load-pose reference is 69.6-70.4 mm). On the strain line the post-to-axle distance moves by less than 0.3 mm over that range.

## 5. Top views

One per carrier: the region (+Y cam; the −Y anchor is the mirror), every solved root (green reachable, amber on the flat at brace, grey invalid), the pick with its flange circle, the cable at brace and full draw, the cam axle path and the limb at brace (dotted) and full draw.

![slot](buildable_slot.png)
![ear](buildable_ear.png)
![body](buildable_body.png)
![between](buildable_between.png)

## 6. Width and stock (CORE-15 line)

- P2 builds are full-width strips, no rip: 25 mm (scaled_25mm I 239 mm⁴) or 30 mm (I 287 mm⁴). The rectangular I (260 / 312 mm⁴) is the upper bound. The widest limb that holds 0.77 % and 600 N is the 30 mm strip: peak 497 N at E 35, 568 N at E 40.
- P1 builds at 29.9 mm would be ripped from the 30 mm strip. `ripped_one_edge` raises above 22.5 mm until CORE-15 adds the stock width. These rows use `scaled_25mm` and keep the rectangular section as the bound the pick is held to. A 29.9 mm limb from a 30 mm strip is a 0.1 mm trim, in practice a full-width strip.
- Every build wider than 25 mm grows the limb stack outward (inner faces z 16.80 / 30.00 kept, centres 4.3 − (w−25)/2 and 42.5 + (w−25)/2; `buildable_report.stack_z`): LimbClamp ×4, LimbClampSpacer ×4, M4×12 ×8. The draw solve is planar and does not depend on z. The moved z centres enter only the stack geometry, given beside each row.

## 7. Cable on the post and the carrier root (new bracket or ear rows)

The peak post force is 250-369 N over the rows, at full draw (draw 141-146 mm), along the cable. At brace it is 1-59 N. Moments at the root, upper bound (full force normal to the arm), at groove z 21.18: 6.8-12.3 N·m on the OutPlateV2 face, 27.7-44.5 N·m at the riser front edge. Per row in Table 3 of the tables. No bracket is sized here (STR-03 picks first).

## 8. Search and convergence

Compass search in (x, y, cable length) on each family's strain line, inside each region, steps 5 → 0.625 mm (anchor) and 4 → 0.5 mm (cable); slot and ear 1.0 → 0.125 mm. Two searches still gained more than 0.1 J at 0.625 mm (body P1 at 30 mm +0.16 J, between P1 at 25 mm +0.19 J). They were continued at 0.3125 mm and gained 0.000 J. Every pick's last step level moved the best by under 0.1 J. A pick that sits on an edge sits on a physical one (region, keep-out, slack, R6 end or stock), named in "bound by". Cable lengths are absolute (the solved Ls in mm), not relative to the CAD Load pose. Roots and solves are cached in `audit_out/str13/` (not committed). The searches are local, seeded from STR-02's best reachable map row in each region. The unmapped parts were probed separately (§3).

## 9. What each carrier buys (over today's 19.76 J; bolt at 0.65, assumed)

| carrier | parts new or changed | P1: 517 N, ≤ 1.0 % | P2: ≤ 0.77 %, full-width strip |
|---|---|---|---|
| strings only (knob slot as drawn) | none (strings re-cut) | 19.82 J, +0.06 J stored, +0.04 J at the bolt | no valid build (slack below 0.842 %) |
| Tensioner only (new ear) | 1 (Tensioner) | 19.90 J, +0.14 / +0.09 J | no valid build |
| new bracket, today's stack (≤ 25 mm) | 2 brackets + knob moved | 22.19 J, +2.43 / +1.58 J (body plates) | 13.05 J, −6.71 / −4.36 J (between limbs) |
| new bracket and wider limb stack (30 mm) | 2 brackets, LimbClamp ×4, LimbClampSpacer ×4, M4×12 ×8 | 24.71 J, +4.95 / +3.22 J (body plates) | 15.66 J, −4.10 / −2.67 J (between limbs) |

The anchor alone buys about 0.1 J. The bracket buys 2.4 J at 1.0 % on today's stack, and the wider stack another 2.5 J. At 0.77 % every carrier stays below today's build, which runs at 1.0 %.

## 10. Solver steps (audit D)

`python -m px2_twin.sims.string_opt.buildable_convergence --workers 4` → [buildable_convergence.json](buildable_convergence.json). Five picks, each at its own width. The draw step was halved twice (0.5 → 0.125 mm), the elastica RK4 steps doubled twice (60 → 240) and the cam polyline step halved twice (0.025 → 0.00625 mm). Stored energy moves by at most −0.0007 J (RK4 ×4, body P1: 24.7083 → 24.7076 J). Peak, fill (5th decimal) and brace tension do not move in the digits shown. The draw step and the polyline step change nothing in these metrics. Whether this path of draw_force uses `draw_step_mm` for them was not checked.
