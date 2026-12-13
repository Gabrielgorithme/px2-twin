# DRY-FIX: does the bow bend or break in a dry fire, and the smallest change that makes it survive

Frame B, mm, N, MPa, J. Loads are DRY-LOADS' true dry-fire peaks (`simulated`, `docs/dryfire/dry_loads.json`, first
stop on the solved past-brace poses, `p2_sized`, EA 222.5 kN unless stated): b E35 Tp 1390 / Ts 2749 / axle 3589 N;
b E40 1479 / 2971 / 3888; C E40 1481 / 3099 / 4003. 7075-T6: E 71.7 GPa, Sy 503, bilinear to Su 572 MPa at 5 %
plastic strain, then flat (FE-BOW's audited curve, `assumed`). FE is CalculiX via `tools/fe` on Winder. Nothing on
the CAD, the twin, a test or a limit was changed. Scripts and data: `docs/dryfire/dry_fix_*`.

**Session 1 (12-13 00:37-02:00) is a partial handover**: the Tensioner is done (elastic-plastic, two meshes, fold
probe at knob (b)); the cam and LimbClamp verdicts below are `scaled` from converged FE (FE-1212 trial 7, FE-BOW),
and their own solves at the dry-fire peak are queued (Next steps). The options table is a screen: the stop rows are
scaled, the steel rows are hand checks; the FE screens of the oval post and the two steel forms come next.

## Plain summary (for Gabriel)

- **No yield: today's bow does not pass one unstopped dry fire.** The final cam (trial 7) goes about 30-35 % past
  yield at five places at once (best margin 0.66-0.79 at today's string, 0.62-0.70 at the stiff-limb end): the
  corners of the lobe floor, the hub blend, the cable boss root and the string post root all carry roughly the same
  share. The Tensioner yields a little at knob (b) (wing about 3 % past yield) and more with the knob at C. The limb
  clamp wall stays elastic (margin 1.35-1.51).
- **No break: very probably yes.** The Tensioner at knob (b) holds 1.5 times the dry-fire load without folding
  (FE, it does not fold up to 4124 N; the earlier "fold at 2575-3209 N" was with the knob 2 mm down the slot past C).
  With the knob at C it yields to 1.7-1.9 % plastic strain in the wing but holds (two meshes). The cam's local plastic
  strain is about 1 % by a hand estimate, far below the 7 % a 7075-T6 part stretches before it cracks; the cam's own
  elastic-plastic solve is queued to confirm it and to give its permanent mark.
- **Your oval post:** on its own it cannot make the cam survive, because the post root is only one of five places
  that yield, and not the worst; the oval only strengthens the post. With the stops (below) it may be the last piece
  for the post; the FE that decides it is next.
- **Your steel pin:** neither form helps where the cam yields. A steel core inside the post takes 3-10 % off the
  post's own stress, but the yielding is in the aluminium round the foot of the post and boss, where the core does
  not reach. A whole steel post has no aluminium round its outer side to hold it (the post stands at the cam's edge,
  joined to the cam on one side only), so it would need the cam grown outward and a new fixture post. Not
  recommended; an FE check of both forms follows to confirm.
- **What works: the stop pair** (pads that catch the limb tips just past rest, plus a pad that catches the string in
  front of the bolt guide; both touch only after the bolt has left, so no speed is lost). It halves the cable load
  and cuts the string load by 20 %. The Tensioner and clamp then stay elastic with margin 1.3-2.5, and the cam's
  margins rise to between 0.82 and 1.38 depending on how each spot shares the two loads, which the next solve settles.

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
| C x1.5 | 4648 | A `eddc569a8280d1e0` | not finished: on Winder from 01:17, still cutting back at 01:45 (> 25 min against 3-4 min for the converged cases) | | | | fold at C lies between 3099 N (held, two meshes) and 4648 N; probably not far above 3099 |

- **No yield:** fails at (b) by a hair: elastic 535 MPa scaled from FE-BOW's converged b_shot_E40 (442.1 MPa at
  1708 N, +0.04 %), margin 0.94; first yield at about 2585 N (EA about 200 kN). At C E40 the elastic stress is about
  690-730 MPa (margin about 0.7, DRY-LOADS scaled).
- **No break:** passes. Peak plastic strain 1.7-1.9 % at C E40 against 7 % minimum elongation (7075-T6 plate,
  MMPDS-type minimum, `assumed`; halved for notch triaxiality, 3.5 %, still 1.9x). The loaded displacement grows by
  only 1.5 % from mesh A to B and stays under 0.9 mm: no hinge. At (b) the part carries 1.5 x the peak.
- FE-BOW's "collapse 2575-3209 N" was the knob 2 mm down the take-up leg past C and a load-controlled cutback, not
  knob (b); it does not apply to (b) (superseded line below).
- Permanent set at the knob seat: the plastic zone is local (r < 1.5 mm at (b), up to 8 mm at C); an unloading step
  is not in `tools/fe` yet, so the permanent offset is not given as a number (Next steps).

### 1.2 Cam: FE-1212 trial 7 (`docs/dryfire/LeftCam_2026-12-12_trial7.step`, copied from run2/FE-1212)

Scaled from FE-1212's converged trial 7 (154 gr shot, Tp 652.0 / Ts 1404.0 N, three meshes, every spot within 1.54 %
between the two finest). Each spot's stress lies between the Ts ratio and the Tp ratio times its shot value (linear,
both loads raise every spot): exact bounds for a linear part with the same cord directions.

| spot (trial 7, converged shot MPa) | b E35 222.5 (x1.96-2.13) | b E35 270.2 (x2.19-2.37) | C E40 222.5 (x2.21-2.27) | stop pair b E35 (x1.12-1.72) | stop pair C E40 (x1.16-1.74) |
|---|---|---|---|---|---|
| floor/lobe R0.3 (357.2) | 699-761 (**0.66-0.72**) | 783-848 (0.59-0.64) | 788-811 (0.62-0.64) | 400-613 (0.82-1.26) | 414-622 (0.81-1.22) |
| hub blend (351.8) | 689-750 (0.67-0.73) | 771-835 (0.60-0.65) | 776-799 (0.63-0.65) | 394-604 (0.83-1.28) | 407-612 (0.82-1.23) |
| R4.5 corner (344.6) | 675-735 (0.68-0.75) | 756-818 (0.61-0.67) | 761-783 (0.64-0.66) | 386-591 (0.85-1.30) | 399-600 (0.84-1.26) |
| H1 root R0.5 (334.7) | 655-714 (0.70-0.77) | 734-795 (0.63-0.69) | 739-760 (0.66-0.68) | 375-575 (0.88-1.34) | 388-583 (0.86-1.30) |
| post root R0.5 (326.2) | 639-695 (0.72-0.79) | 715-774 (0.65-0.70) | 720-741 (0.68-0.70) | 366-560 (0.90-1.38) | 378-568 (0.89-1.33) |

- **No yield: fails** by 21-34 % at today's string, at five spots with nearly equal margins: no single local change
  (post, boss, one fillet) clears it. EA 1200 kN (scaled line, DRY-PAST EA 1200's peak 7284 N cable is 2.6 x today's
  2749): margin about 0.27. Whether that rule changes is Gabriel's (spec).
- **No break: probably passes** (hand, indicative): Neuber on the bilinear curve gives a local plastic strain of
  0.86 % (b E35, 761 MPa elastic) to 1.07 % (C E40, 811 MPa) against 7 % (3.5 % with the triaxiality halving).
  The cam's elastic-plastic solve at the peak (two meshes) and the dry-fire elastic solve (cord directions at the peak
  pose) are queued: `dry_fix_fe.py cam` (Next steps).
- Changed cord directions at the peak pose (DRY-PAST b): the primary cord turns 6.4 deg, the cable 5.3 deg; the cam
  solve uses them.

### 1.3 LimbClamp (FE-BOW 3-body contact assembly): scaled, EP solve queued

FE-BOW's converged tension wall 184.61 MPa at its 1985 N axle-load case (+2.27 %), scaled with the axle load (the
DRY-LOADS convention): b E35 333.8 MPa (**1.51**), C E40 372.3 (**1.35**): no yield in the wall (`scaled`; the contact
assembly is close to linear: 0.298 mm). The blind-end bore corner is singular (628-818 MPa at 1985 N, growing with
refinement): it already yields locally in a normal shot and is a model corner, not a margin. With the stop pair
(axle 2061-2118 N): wall 192-197 MPa (2.55-2.62). The elastic-plastic solve of the corner (plastic zone size at two
mesh sizes) is set up in `dry_fix_clamp.py` (on Winder after the cam). The hand row that DRY-LOADS scaled (AS-SIZE-FE
347 MPa → 0.80) is replaced by the FE wall.

## 2. Options, one table

Functions every option must keep: cam: string post and its groove that the 3 mm shank goes round, cable boss with its
Ø6.97 fixture hole, Ø10 bore, the R10/R11 tracks unchanged (draw curve), the eye length; Tensioner: the take-up
slot from (b) to C and its reserve; LimbClamp: the axle bore and limb seat; whole bow: 11 J at the bolt, limb strain
0.77 % at full draw, 600 N at the nut.

| option | cam worst margin | Tensioner | LimbClamp wall | mass / inertia | bolt energy (154 gr) | machinability | functions | status |
|---|---|---|---|---|---|---|---|---|
| 0. today, unstopped | 0.66-0.72 (b E35), 0.62 (C E40) | 0.94 el.; EP holds, 1.9 % PEEQ at C | 1.35-1.51 | - | 12.08 J (49.21 m/s, simulated) | - | all | no yield: fail; no break: pass (cam by hand) |
| 1a. round post R4.09 (cutter limit) | post root only x1.07; the other four spots unchanged: 0.66 | - | - | +0.1 g | 0 | as today | all | does not reach no-yield |
| 1b. oval post stretched 3.2-5.7 mm away from the pull | post root x1.25-2.1 by section (DRY-LOADS, scaled; FE next); other four spots unchanged: 0.66 | - | - | +0.5 g, I +2 % | < 0.05 J (assumed) | same cutter, longer eye | all, eye +2 x stretch | alone: no; with stops: the post's last piece if the post spot stays Tp-led |
| 2a. steel core Ø3-4 in the post (bonded) | post section -3.4 % (Ø3) / -10 % (Ø4); groove section -19 % (hand); not at the five spots | - | - | +0.3 g | 0 | drill + press, bond | main post no longer solid (fixture rule; H1 hole stays the fixture) | no |
| 2b. whole post a hardened steel pin | no gain at the spots; no socket wall on the outer side (CAD: aluminium only at 150-240 deg below z 0.25) | - | - | +1.5 g | 0 | needs the cam grown outward, socket reamed | fixture post lost | no |
| 2c. H1 boss steel insert in the Ø6.97 hole | boss -6 % (hand) | - | - | +0.9 g | 0 | press-in | fixture hole lost | no |
| 3. Tensioner wing +1 mm / knob kept at (b) | - | (b) 0.94 → about 1.1 (t² law, assumed); at (b) only: no-yield to EA about 200 kN | - | +3 g | 0 | Gabriel's mill, one set-up | (b) only drops the slot's reach to C | partial |
| **4. stop pair** (tip pads 2000 N/mm at 1.39 mm + string stopper 2000 N/mm at 4 mm) | 0.82-1.38 by spot (b E35), 0.81-1.33 (C E40): the attribution solve decides | elastic, ≥ 1.31 (scaled) | 2.55-2.62 | two 7075 arms about 27 g + pads | 0 (pads touch after release, 49.209 m/s, simulated) | arms milled flat; PU pads bought | all; new parts | **recommended core**; riser and mount FE next |
| 5. latch blocked without a bolt (pawl on the sear) | makes a dry fire unlikely; survives none | - | - | about 3 g | 0; trigger pull +1-2 N (assumed) | two small parts | latch checks rerun | add-on, not a survival measure |

Stop mounts (hand, `assumed`): a 7075 arm from the riser, 30 mm reach, 10 mm wide, needs 12 mm depth for margin 1.2 at
the 3.38 kN per side of C E40 (27 g for the pair); the string stopper puts 3.1 kN into the BoltGuide front or mid plates
(1.56 kN per pad, 19.5 MPa on a 10 x 8 mm PU pad, near the PU 90A limit). The riser's own stress under the arm load is
not checked yet.

**Recommended package (provisional, converges in the next session):**
- no break: today's bow already passes on the Tensioner (FE) and the clamp; the cam by hand, FE queued. Cheapest
  package: nothing, plus the blocker (5) to make it rare.
- no yield: the stop pair (4) is the only option that moves all five cam spots; then the oval post (1b) if the post
  spot is still under 1.0, and a lobe/hub fillet if those are. No sensible change reaches no-yield unstopped: the best
  unstopped cam margin found is 0.79 (post root at R4.09/oval does not lift the other spots above 0.66).

## Decisions

1. **Cam verdicts scaled by bounds from FE-1212's converged trial 7** instead of waiting for this task's solves:
   both loads raise every spot, so stress lies between the Ts-ratio and Tp-ratio times the shot value; the "no yield"
   verdict holds at either bound (0.66-0.79). Alternative: wait for the solves (queued, they refine, not reverse, it).
2. **Tensioner judged at knob (b) and C, E35 and E40, with FE-BOW's model** (half model, cheek clamp, flange couple);
   its 1.5 x fold probe replaces FE-BOW's collapse range for knob (b). Alternative: TENS-ROOT2's in-house mesh
   (linear only).
3. **Break criterion: PEEQ < 7 % minimum elongation, halved to 3.5 % for notch triaxiality** (`assumed`), plus no
   loss of equilibrium at 1.5 x for the fold. Alternative: a damage model (no data for this material lot).
4. **LimbClamp scaled with the axle load** (DRY-LOADS' convention, conservative against the tip-on-limb load,
   x1.81 against x1.53).
5. **Steel options screened by hand and by the CAD section**, not by FE in this session: both forms address the post's
   own section, which is not where the cam yields. FE confirmation queued second, after the cam (coordinator order).
6. **`tools/fe` fix:** CalculiX writes the plastic strain block as `PE`, `tools/fe` looked only for `PEEQ`, so no
   plastic strain was ever returned (FE-BOW's EP runs included). `api.py` now accepts both; existing results are read
   from their `.frd` by `dry_fix_post.py`. No check or threshold changed.
7. **Local clamp solve stopped at the coordinator's request (12-13 01:05)**; every solve over 1 GB goes to Winder.

## Next steps

Winder batch, resumes from its checkpoint (`docs/dryfire/dry_fix_fe_ckpt.json`; cached keys are not re-solved):

1. `C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe docs/dryfire/dry_fix_fe.py cam` → cam elastic p0 / EP p0 /
   elastic p1 / EP p1 at b E35 (cord directions at the peak pose). Then `dry_fix_post.py` (PEEQ) and
   `dry_fix_options.py`, which splits each cam spot into Tp and Ts shares from the p0 pair (shot vs dry, same mesh)
   and evaluates the stop pair: this settles row 4 and whether the oval is needed.
2. `tens_C_x1p5_ep_A` (key `eddc569a8280d1e0`) was still on Winder when this session ended; its client was stopped and the
   runner's own timeout is 5400 s (about 02:47). This session cannot reach Winder by ssh (only through the runner queue), so
   it could not read the solve's `.sta` or stop it. If it is not cached when the next session starts, do not resubmit it
   as is: give the fold probes `timeout_s` 900 and a load ramp (1.1 x, 1.2 x, 1.3 x of C E40) to bracket the fold, after
   the cam (coordinator order).
3. `docs/dryfire/dry_fix_clamp.py` (Winder): LimbClamp EP at b E35 (h_blind 0.25, 0.18) and C E40.
4. FE screens at the stop pair's loads (coordinator's order): oval post 3.2 mm (geometry from
   `stadium_post.py`), steel core Ø3/Ø4 (two-body tie), whole steel post, H1 insert; then the stop arm on the riser.
5. Converge the recommended set on two meshes; write the final table and summary.
