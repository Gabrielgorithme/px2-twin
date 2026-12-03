# CAD-A handoff, session 1: the cam is drawn; limbs, pose and strings need two more sessions

Frame B (mm, N, MPa). Cam geometry in the LeftCam part frame (cam frame of STR-14 / AS-SIZE). Change log:
`docs/cad/CAD-A.md`; snapshot `data/cad_snapshots/2026-12-03_CAD-A_cam.json`; root checks
`docs/cad/CAD-A/root_r02_checks.py` → `root_r02_checks.json`. Backup zip:
`OneDrive\PX2\_backups\PX2_backup_2026-12-03_CAD-A_run2.zip`.

## 1. Done in this session

- **LeftCam (and MirrorLeftCam, its mirror) is STR-03's cam D with AS-SIZE's lug**, drawn by editing the originating
  sketches: R11 cable disc with the R4.0 solid post, its pillar and the lug (lower edge at −2.5°, lug and disc to
  z_part −4.2 … +0.3), the cable groove on R11, the H1 boss and its Ø6.97 hole unchanged, the H2 boss and the cable
  lobe gone, Ø10 bearing bore unchanged. Material **7075-T6** on both cams. Volume 7099.2 → 5986.1 mm³, 16.82 g
  each (from CAD). Zero rebuild errors in both parts; A. Cam mates clean; no interference involving the cam.
- **Post roots at R0.2** (Gabriel's end mills) on the R4.0 post and the H1 boss, after re-running AS-SIZE's
  checks (§2).
- **CableKnob and Tensioner: no change**, which is STR-03's pick (A1, A2: the post does not move, no bracket, no ear)
  and AS-SIZE §3.2 (knob, M6 10.9 screw and Tensioner pass the shots and dry fire to EA 720 kN). The anchors
  therefore already match the pick.

## 2. Post roots at R0.2 (acceptance line 6)

Same FE model, loads, boundary conditions and meshes as AS-SIZE; only the root radius changes. `simulated`
(assumed model), loads `simulated` (BAL-04, E 35; E 40 ×40/35 `assumed`), allowables `assumed` (503 MPa yield,
S-N 240 MPa at 10⁵, Su 572). Rule, AS-SIZE decision 5: no yield at the three shots, and the 10⁵-shot Goodman
check, both margin ≥ 1.0. The H1 run at h 0.2 used the repo's AMG-preconditioned CG instead of Pardiso (Pardiso ran
out of memory with other jobs on the PC); at h 0.3 both solvers give 298.82 MPa per kN.

| Root | radius | FE peak, MPa per kN (meshes) | 154 gr: MPa, margin (E 40) | 250 / 400 gr margin | 10⁵ shots margin | Tension at first yield | Largest dry-fire EA, E 35 / E 40 |
|---|---|---|---|---|---|---|---|
| R4.0 primary post | R0.25 (AS-SIZE) | 557.4 (557.1 / 555.9 / 557.4) | 378, 1.33 (1.16) | 2.02 / 3.34 | 2.37 | Tp 902 N | 320 / 250 kN (AS-SIZE wrote about 270 at E 40) |
| R4.0 primary post | **R0.2** | **603.1** (602.3 / 598.7 / 603.1, h 0.3 / 0.2 / 0.15) | **410, 1.23 (1.07)** ✔ | 1.87 / 3.09 ✔ | **2.12** ✔ | Tp 834 N | **280 / 210 kN** |
| H1 boss | R0.25 (AS-SIZE) | 268.4 (270.4 / 268.4) | 352, 1.43 (1.25) | 2.16 / 3.42 | 4.37 | Ts 1874 N | 350 / 290 kN |
| H1 boss | **R0.2** | **296.0** (298.8 / 296.0, h 0.3 / 0.2) | **388, 1.30 (1.13)** ✔ | 1.96 / 3.10 ✔ | **3.93** ✔ | Ts 1700 N | 310 / 230 kN |

**Both roots pass at R0.2, so R0.2 is drawn.** The new dry-fire limit is set by the primary post root: **no yield up to
a string EA of about 280 kN at E 35 (210 kN at E 40)**, against about 320 (250) at R0.25. The H1 boss root alone would allow 310 kN (230 at E 40). At BAL-04's nominal dry
fire (EA 300 kN, Tp 858 N) the post root reaches 518 MPa against 503 (margin 0.97): a local yield at the root, not
a fracture. The string-EA bench test of AS-SIZE §4 is now read against 280 kN instead of 320.

## 3. Why the rest is not done here: the CAD Load pose is not the pick

The remaining acceptance lines (string lengths of the pick, string sketches that hang on no free part, the −y cable
to CableKnob-2, the 30 mm limb stack) were stopped on purpose, for size and for one finding:

- **The CAD Load configuration is Run 1's pre-derating pose, not STR-03's full draw.** In Load the cam axle is at
  B(−69.259, 47.317) with the cam x axis at 79.921° (`docs/ballistics/masses.md` §cam frame; the Load limbs are a
  constant-curvature arc placed at Gabriel's old FEA pose, `docs/strings/cad_string_path.md`). The pick at full draw
  has the axle at **B(−65.081, 84.966), φ 174.61°**, at brace **B(−70.501, 125.435), φ 278.74°**
  (`docs/strings/build_pick_metrics.json`, `simulated`). That is 37.7 mm and 94.7° away.
- STR-03's string lengths (primary half 265.42 to the throat, Lp 230.573; cable 168.87 knob centre to throat) are
  lengths of the pick's solved state. Drawn in today's Load pose they cannot close: a sketch that is taut between the
  nut and the cam in that pose has a different length (the CAD Load half was 164.81 for that reason, and the twin
  adds delta_Lp on top). So the strings can only "match the pick" after the Load (and Preload) cam and limb poses are
  re-set to the pick's solved full draw (and brace), which means new limb bodies.
- The limb bodies are also what L1 of STR-03 changes (30 × 5 mm full width). Re-drawing them once, at the pick's
  width **and** in the pick's poses, is the least work.

Today's string parts (`LoadPrimaryString^PX2`, `LoadSecondaryString^PX2`) follow edges of the old cam in context: PX2
now rebuilds with a warning on each (plus the pre-existing MirrorA. Cam-3 warning). PX2 was not saved in this session.

## 4. Proposed split (for the coordinator)

1. **CAD-A2: limbs 30 × 5 and the poses.** STR-03 §10 L1–L6 (limb parts 30.0 × 5.0 full-width stadium, centres
   z 45.0 / 1.8 with the inner faces kept at 16.80 / 30.00; LimbClamp slot 25 → 30 and its mirror; LimbClampSpacer
   +5.0 outward; tip-clamp M4 × 12 → M4 × 16/18; retainers and RearLimbHolder +5.0 outward; cushions as drawn), with
   the Load limb body drawn at the pick's full-draw shape and the Preload body at brace (both from the twin's solved
   elastica of `str03_pick_camD_30x5`, as lines and arcs within a stated tolerance), so that the cam axle lands at
   B(−65.081, 84.966) / B(−70.501, 125.435) and the cam turns to φ 174.61° / 278.74°. CAD-B also edits LimbClamp
   (wall 3.0, 7075-T6, M4 × 16): whichever runs second takes the other's change as given.
2. **CAD-A3: strings.** Redraw the Load and Preload string sketches on those poses: primary from the nut side face
   (y 3.4) + cord radius when latched, or the hook plates' outer face (y 10.0) when the carriage holds it (STR-11),
   round the cam track to the R10 leaving point at −3.90°, tail 19.82 to the throat, eye legs tangent to R4.0
   (STR-03 S1); cable from CableKnob-1 and **CableKnob-2 itself** (B y +27.6769 / −27.7769, in the R7.5 / R1.5
   groove) to the R11 fixed point (−10.8933, 1.5283), lead 19.998 to H1, eye legs tangent to R8 (S2); lengths re-read
   and compared with STR-03 §8 within a stated tolerance.

## Decisions

1. **Post roots R0.2 on both roots** (acceptance line 6). Alternatives: keep R0.25 (needs a tool Gabriel does not have;
   dry fire to EA 320 kN). R0.2 passes AS-SIZE's normal-shot and 10⁵-shot rule on both roots (§2); the price is the
   dry-fire limit, 320 → 280 kN at E 35, which the acceptance line asks to state rather than to hold.
2. **Cable groove starts 6.0 mm (31.25°) before STR-03's fixed point**, at 140.76° instead of 172.01°, and ends at
   STR-03's groove end (344.86°). The lead to H1 leaves the R11 circle tangentially on that side; with a plain rim there
   the Ø3 cord would sit 1.5 mm deep in the rim for the first 5.9 mm (28.4°) of lead. 6.0 mm is the margin STR-14 used
   past the last leaving point at the other end. Alternatives: groove exactly as listed (interference with the cord),
   a separate relief cut (a patch). Nothing moves: the cord's path and lengths are unchanged.
3. **Lug and disc top at z_part +0.3** (Boss-Extrude2 extruded 0.3 up as well as 4.2 down), as AS-SIZE's table and FE
   have it; the post root sits there, 0.3 below the groove's lower edge. Alternative: lug top at z 0 (the old layer
   split), which puts the root 0.3 mm further from the cord load (about +17 % bending moment at the root) and outside
   the FE that sized it.
4. **The post groove gets R1.49 bottom corners** (Sketch6), like every other cord groove on the cam (Fillet4 or the
   profile). The old H2 groove had square corners; AS-SIZE's FE models a round-bottom groove (its 3.0 × 1.5 with
   R1.49 differs from the FE's R1.5 by a 0.02 flat).
5. **Fillet1 re-created** with its 10 surviving edges and R1.0 in its original place: SolidWorks deletes it with the H2
   hole cut (a face-ID dependency) even after its edges on the deleted features were removed. Same edges, same radius.
6. **Stopped after the cam, with a split** (DESIGN_LOCK §6, size of the job), because the strings need the pick's
   poses (§3) and those need the new limb bodies. Alternative: draw the strings in today's Load pose; their lengths
   would then not be the pick's, which the acceptance excludes.
7. **CableKnob / Tensioner unchanged.** STR-03 keeps today's post (A1) and AS-SIZE found them sufficient. Run 1's
   board line "the Tensioner carries the whole knob flange and leaves adjustment both ways" is superseded by STR-03 §8
   (screw at the forward end at nominal length, cable built 0 to +2 mm long, 3 mm left for creep). The 1.04 mm flange
   overhang on the ear (CAD-10) is unchanged and listed for CAD-A3.
