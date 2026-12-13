# DRY-FIX: does the bow bend or break in a dry fire, and the smallest change that makes it survive

Frame B, mm, N, MPa, J. Loads are DRY-LOADS' true dry-fire peaks (`simulated`, `docs/dryfire/dry_loads.json`, first
stop on the solved past-brace poses, `p2_sized`, EA 222.5 kN unless stated): b E35 Tp 1390 / Ts 2749 / axle 3589 N;
b E40 1479 / 2971 / 3888; C E40 1481 / 3099 / 4003. Stop pair (DRY-LOADS `stop_study2`, simulated): b E35 Tp 1119 /
Ts 1574 N. 7075-T6: E 71.7 GPa, Sy 503, bilinear to Su 572 MPa at 5 % plastic strain, then flat (FE-BOW's audited
curve, `assumed`). FE is CalculiX via `tools/fe` on Winder. Nothing on the CAD, the twin, a test or a limit was
changed. Scripts and data: `docs/dryfire/dry_fix_*` (`dry_fix_fe.py` cam/Tensioner, `dry_fix_screens.py` +
`dry_fix_variants_geom.py` option screens, `dry_fix_options.py` table data).

Session 1 (12-13 00:37-01:45) did the Tensioner; session 2 (01:45-03:10) the cam at the peak (elastic and
elastic-plastic, two meshes), the fold probe's reading, and the FE screens of the options. Still open (Next steps):
the LimbClamp's own elastic-plastic solve (scaled verdict below) and the second mesh of the options that were screened
on one mesh.

## Plain summary (for Gabriel)

- **Does it break? No.** In one unstopped dry fire today's cam, Tensioner and clamp all hold. The cam's worst
  permanent stretch is about 0.5-0.7 % (two meshes) against the 7 % that 7075-T6 stretches before it cracks; the
  Tensioner's is 1.7-1.9 % with the knob at C, and it carries at least 1.1 times the dry-fire load at C (1.5 times at
  knob (b)) without folding.
- **Does it bend (yield)? Yes, a little.** The cam goes about 40 % past yield at five places at once (the lobe floor
  corner, the hub blend, the R4.5 corner, the H1 boss root and the string post root, all within 10 % of each other);
  it would take a small permanent set there. The Tensioner yields just at knob (b) (3 % over) and more at C. The limb
  clamp wall stays elastic.
- **Your oval post and your steel pin:** neither fixes the cam on its own, because the post root is only one of the
  five places that yield. FE screens: a whole steel post leaves the other four places unchanged and moves the post's
  peak onto the joint between steel and aluminium at its foot; a steel plug in the cable boss hole changes nothing.
  The oval post could not be judged by this screen (the quick FE shape has sharp unrounded joins); it needs a proper
  rounded CAD trial. The steel core is still to be solved.
- **What works best: the stop pair** (pads that catch the limb tips just past rest, plus a pad that catches the string
  in front of the bolt guide; they touch only after the bolt has left, so no speed is lost). It cuts the cable load by
  43 % and the string load by 20 %. Tensioner and clamp then stay elastic with margin 1.3 or more, and three of the
  cam's five spots stop yielding; the string post root (margin 0.92) and the hub blend (about 0.86) still go a little
  past yield. Those two need the post made stronger and the hub blend round opened within the cutter's reach.
- **Recommended:** accept that an unstopped dry fire marks the cam but does not break anything (cheap: nothing, plus a
  latch blocker to make a dry fire rare); if you want no permanent mark either, add the stop pair and strengthen the
  post (see table); that package is not yet converged on two meshes.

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

### 1.3 LimbClamp (FE-BOW 3-body contact assembly): scaled; its EP solve is not run yet

FE-BOW's converged tension wall 184.61 MPa at its 1985 N axle-load case (+2.27 %), scaled with the axle load (the
DRY-LOADS convention): b E35 333.8 MPa (**1.51**), C E40 372.3 (**1.35**): no yield in the wall (`scaled`; the contact
assembly is close to linear: 0.298 mm). The blind-end bore corner is singular (628-818 MPa at 1985 N, growing with
refinement): it already yields locally in a normal shot and is a model corner, not a margin. With the stop pair
(axle 2061-2118 N): wall 192-197 MPa (2.55-2.62). The EP solve of the corner (plastic zone size at two mesh sizes) is
ready in `dry_fix_clamp.py` (timeout now 1800 s) and was left for the next session (coordinator 12-13: Gabriel's two
named options first).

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
| 2a. steel core Ø4 | dry / stop | not solved this session | | | | | | | geometry fixed at 02:35, solve queued (Next steps) |

- Stop pair, unchanged cam: the post root stays the worst converged spot (p0→p1 +0.2 % in the dry solve), margin 0.92.
  The hub blend reads 502.9 on p0 but moved +16 % from p0 to p1 in the dry solve; with that ratio it is about 584
  (margin about 0.86, `scaled`); `p1:base` (stop pair on p1) is queued to settle it.
- The oval screen is not usable as a verdict: the screen geometry sweeps the cam column under the post with the cam
  outline, which leaves unblended re-entrant corners where the swept outline meets today's (peaks of 767 MPa at
  (8.2, 12.1) and 3809 MPa in the groove at (10.1, 8.7, 2.1), both junction artefacts), and the wrapped-cord load
  faces change with the post (the hub blend dropping from 595 to 388 MPa, far from the post, says the load moved). It
  shows no relief at the original post root (736 against 690 MPa). An oval post has to be built in the CAD with its
  junctions blended before an FE verdict; DRY-LOADS' section ratio (x1.25 at 3.2 mm) stays a hand estimate.

### 2.2 The table

| option | cam worst margin | Tensioner | LimbClamp wall | mass / inertia | bolt energy (154 gr) | machinability | functions | status |
|---|---|---|---|---|---|---|---|---|
| 0. today, unstopped | **0.70** (FE p1, b E35; 0.66-0.73 bounds), about 0.62-0.70 at C E40 | 0.94 el.; EP holds, 1.9 % PEEQ at C, no fold to ≥ 3431 N | 1.35-1.51 (scaled) | - | 12.08 J (49.21 m/s, simulated) | - | all | **no yield: fail; no break: pass** (cam PEEQ 0.54-0.67 %, FE two meshes) |
| 1a. round post R4.09 (cutter limit) | post root only x1.07 (scaled); other four spots unchanged | - | - | +0.1 g | 0 | as today | all | does not reach no-yield |
| 1b. oval post stretched 3.2 mm away from the pull | FE screen inconclusive (junction artefacts, no relief seen at the root); hand x1.25 at the root section | - | - | +0.55 g (FE geometry +194 mm³), I +2 % | < 0.05 J (assumed) | same cutter, longer eye; cam outline grows 3.2 mm at the post | all, eye +2 x stretch; swept clearance unchecked | alone: no (four other spots); with stops: needs a blended CAD trial |
| 2a. steel core Ø3-4 in the post (bonded) | hand: post section -3.4 % (Ø3) / -10 % (Ø4), not at the other four spots; FE queued | - | - | +0.3 g | 0 | drill + press, bond | main post no longer solid | no (hand); FE to confirm |
| 2b. whole post a steel pin (r 4.52 incl. root round) | **0.73 unchanged** (FE p0: other four spots ±0.5 %; post peak moves onto the steel-aluminium joint, 561-888 MPa) | - | - | +1.5 g | 0 | socket at the cam edge (aluminium on one side only) | fixture post lost | **no** (FE screen) |
| 2c. H1 boss steel plug in the Ø6.97 hole | **no change** (FE, ±0.3 % at every spot, dry and stopped) | - | - | +0.8 g | 0 | press-in | fixture hole lost | **no** |
| 3. Tensioner wing +1 mm / knob kept at (b) | - | (b) 0.94 → about 1.1 (t² law, assumed) | - | +3 g | 0 | Gabriel's mill, one set-up | (b) only drops the slot's reach to C | partial; not needed with the stop pair |
| **4. stop pair** (tip pads 2000 N/mm at 1.39 mm + string stopper 2000 N/mm at 4 mm) | **0.92** post root (FE p0, converged spot); hub blend about 0.86 (p0 x p1 ratio); other three 1.15-1.34 | elastic, ≥ 1.31 (scaled) | 2.55-2.62 (scaled) | two 7075 arms about 27 g + pads | 0 (pads touch after release, 49.209 m/s, simulated) | arms milled flat; PU pads bought | all; new parts | **recommended core** for no-yield; riser mount FE open |
| 4 + post/hub change | needs post root x1.09 and hub blend x1.16 more | as 4 | as 4 | as 4 + post change | 0 | hub blend round opened within the cutter's reach (cam option), post: CAD trial | all | not converged (Next steps) |
| 5. latch blocked without a bolt (pawl on the sear) | makes a dry fire unlikely; survives none | - | - | about 3 g | 0; trigger pull +1-2 N (assumed) | two small parts | latch checks rerun | add-on, not a survival measure |

Stop mounts (hand, `assumed`): a 7075 arm from the riser, 30 mm reach, 10 mm wide, needs 12 mm depth for margin 1.2 at
the 3.38 kN per side of C E40 (27 g for the pair); the string stopper puts 3.1 kN into the BoltGuide front or mid plates
(1.56 kN per pad, 19.5 MPa on a 10 x 8 mm PU pad, near the PU 90A limit). The riser's own stress under the arm load is
not checked yet.

**Recommended package (converged for no-break, not yet for no-yield):**
- **No break: today's bow passes** (FE, two meshes: cam PEEQ 0.54-0.67 %, Tensioner 1.7-1.9 % at C and no fold to at
  least 3431 N; clamp wall elastic, scaled). Package for no-break: nothing to change; add the latch blocker (5) so a
  dry fire is rare.
- **No yield: the stop pair (4) is the base** (only option that moves all five cam spots; Tensioner and clamp become
  elastic). It leaves the post root at 0.92 and the hub blend at about 0.86: those two need a local change on top
  (hub blend round opened within the cutter's envelope; post strengthened by a blended oval CAD trial). Neither steel
  form nor the H1 plug acts on those spots (FE: H1 plug no change; whole steel pin leaves the other spots within
  0.5 % and moves the post peak onto the steel-aluminium joint; the core is hand only, FE queued). No change
  found reaches no-yield unstopped (best unstopped cam margin 0.70-0.73).

## Decisions

1. **Cam verdict from this task's own solves at the peak pose, two meshes**; where p0 and p1 differ by more than 5 %
   (floor/lobe, hub blend) the verdict uses the p1 value and states FE-1212's converged bounds beside it. A third mesh
   was not run: every bound and every mesh gives a margin under 0.8, so it would refine, not reverse, the verdict.
2. **Tensioner judged at knob (b) and C, E35 and E40, with FE-BOW's model**; its 1.5 x fold probe replaces FE-BOW's
   collapse range for knob (b); at C the stalled probe is read as "holds at least 3431 N" from its displacement
   history, not as a fold load.
3. **Break criterion: PEEQ < 7 % minimum elongation, halved to 3.5 % for notch triaxiality** (`assumed`), plus no
   loss of equilibrium at 1.5 x for the fold. Alternative: a damage model (no data for this material lot).
4. **LimbClamp scaled with the axle load** (DRY-LOADS' convention, conservative against the tip-on-limb load,
   x1.81 against x1.53); its EP corner solve waits (coordinator order).
5. **Option screens on one mesh (p0) as ratios to the unchanged cam on the same mesh**, two load sets; the package's
   deciding numbers get a p1 solve. Steel modelled bonded (upper bound): if a bonded steel part does not help, a
   pressed one helps less.
6. **Oval post modelled as the post and the cam column under it stretched together**: the post stands on the cam's
   outline (no aluminium beyond r 3.5-4.0 mm toward 86 deg at any height, gmsh probe 12-13), so an oval post needs the
   cam outline grown by the stretch there (swept-space clearance to limbs and cable not checked).
7. **`tools/fe` fix (session 1):** CalculiX writes the plastic strain block as `PE`, `tools/fe` looked only for
   `PEEQ`; `api.py` accepts both. No check or threshold changed.

## Next steps

Done this session: cam at the peak (elastic and EP, p0/p1), fold reading at C, option screens: baseline dry and
stopped, H1 plug, oval (inconclusive). Left, in order (Winder, one solve at a time):

1. `C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe docs/dryfire/dry_fix_screens.py oval32 steelpost core4 p1:base p1:oval32`
   resumes from `docs/dryfire/dry_fix_screens_ckpt.json` (cached: base_dry `a0b358fd27830f44`, base_stop
   `7419ca6c063e4eff`, h1insert `1c822a6d37860a09` / `7009dc27fe8b56f6`, oval32_dry `46c5fc1399b275e5`). The geometry
   module was fixed at 02:35 (no retag: `setTag` duplicated the volumes at tools/fe's final synchronize; steel post
   r 4.52 to avoid the flange's coincident cylinder); steelpost solved with the fix (`4867bda34fd9f3f9`, `970556fa5c1875e5`); core4 is not solved (stopped at 03:03). oval32_stop is cached too
   (`2c3fbfb7910cef2d`). Drop `p1:oval32` (the oval
   needs a blended CAD trial first). Then `python docs/dryfire/dry_fix_options.py` (fe_screens block) and fill the
   2a/2b rows.
2. `p1:base` settles the hub blend under the stop pair (p0 502.9 MPa; scaled about 584).
3. `docs/dryfire/dry_fix_clamp.py` (Winder, timeout 1800 s): LimbClamp EP at b E35 (h_blind 0.25, 0.18) and C E40.
4. The package: stop pair + hub blend round opened within the cutter's envelope (`cutter_envelope.py`) + post change;
   needs a SolidWorks trial of the cam (blended oval or larger hub round), then p0/p1 at the stop loads. Stop arm on
   the riser: FE of the mount (hand: 12 mm deep arm, margin 1.2).
