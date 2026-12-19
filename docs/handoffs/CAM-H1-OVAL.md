# CAM-H1-OVAL: an oval (slot-shaped) H1 cable-hook boss on the cam

Study only. Nothing on Gabriel's CAD, the twin, a test or a limit was changed. Frame: LeftCam part frame (mm, axle at
(0, 0), part +z = string side), loads in frame B as FE-CAM. Files: `docs/cam_h1_oval/`.

## Recommendation (plain)

**Not worth doing. Keep the round boss and the 190 gr bolt.**

- The oval only helps if it can grow on the string side too, and it can't: on that side the boss is the end of the
  string's track, and the string leaves it at 86° at the shot, exactly where the oval would grow. Growing it there
  changes the cam's shape and the whole draw (energy, peak force), a cam redesign, not a boss change.
- So the only oval that keeps everything is one on the cable side only (the bottom 4.2 mm, where the cable loop
  hooks). I built that on a copy of your cam (stretched 4.0 mm away from the cable pull) and ran it against today's
  round boss with the same model and mesh: the hot spot at the boss foot does not move: 330.6 → 332.2 MPa at the shot, 651.5 →
  653.4 MPa at dry fire (+0.5 % and +0.3 %, inside the ±1 % mesh scatter). No gain. The extension sticks out past the plate, so it stiffens the boss
  but not the joint where the stress is.
- The hot spot is also **in compression** (the cable bends the boss toward the hub; the hot corner is the hub side).
  The fatigue check counts it like a tension spot, which is safe-side. The 190 gr bolt already brings it to 1.08 (1.07 with LIMB-PATH +1.5 %). At dry fire both shapes are at 0.77 on yield (linear), unchanged by the oval: the accepted "small mark" stays.
- It would cost: a new cable end loop 8 mm longer, a new sweep path for the T-cutter, +0.68 g on the cam.

Picture: `docs/cam_h1_oval/outline_round_vs_oval.png` (blue today, orange the oval; the purple line is where the string
leaves the boss at the shot).

![outline](../cam_h1_oval/outline_round_vs_oval.png)

## Factors table (simulated FE, linear; assumed S-N)

FE at FE-1212's basis (p2_sized E35 old tip, Ts 1404.0 N; dry fire DRY-LOADS b E35, Ts 2749.2 N), scaled on Ts as
E37-SWITCH F1 / BOLT-190: 154 gr Ts 1590.8 N, 190 gr Ts 1404.3 N (E37 + as-built tip, twin shot_dynamics). Fatigue
allowed 358.9 MPa at 25 000 cycles (0 → max, von Mises as smax, as F1). Factor = 358.9 / scaled peak. Dry fire against
Sy 503 MPa (a linear peak above yield says "yields", not by how much). Two meshes each: pass 0 (h 0.12 skins) and pass 1
(+ h 0.06 balls at each spot), `tools/fe` check_convergence.

| spot | shape | shot FE MPa (p0 -> p1, change) | 154 gr smax / factor | 190 gr smax / factor | dry fire MPa (p1) / margin on 503 |
|---|---|---|---|---|---|
| H1 root R0.5 (near side, the F1 spot) | round | 329.0 -> 330.6 (0.479 %) | 374.6 / **0.958** | 330.7 / **1.085** | 651.5 / 0.772 |
| H1 root R0.5 (near side, the F1 spot) | oval | 324.7 -> 332.2 (2.75 %) | 376.4 / **0.954** | 332.3 / **1.08** | 653.4 / 0.77 |
| far side top corner (oval: new R0.5) | round | 57.0 -> 59.6 (4.357 %) | 67.5 / **5.316** | 59.6 / **6.023** | 131.1 / 3.838 |
| far side top corner (oval: new R0.5) | oval | 53.7 -> 54.4 (2.518 %) | 61.6 / **5.825** | 54.4 / **6.598** | 108.4 / 4.642 |
| cable loop seat floor R1.49 | round | 146.7 -> 147.0 (0.926 %) | 166.6 / **2.155** | 147.0 / **2.441** | 288.8 / 1.742 |
| cable loop seat floor R1.49 | oval | 150.0 -> 150.5 (0.691 %) | 170.5 / **2.105** | 150.5 / **2.385** | 294.3 / 1.709 |
| anywhere in the boss + 1 mm | round | 329.0 -> 330.6 (0.479 %) | 374.6 / **0.958** | 330.7 / **1.085** | 651.5 / 0.772 |
| anywhere in the boss + 1 mm | oval | 324.7 -> 332.2 (2.75 %) | 376.4 / **0.954** | 332.3 / **1.08** | 653.4 / 0.77 |
| R11 hub step R0.5 (neighbour) | round | 273.5 -> 277.0 (2.638 %) | 313.9 / **1.143** | 277.1 / **1.295** | 552.8 / 0.91 |
| R11 hub step R0.5 (neighbour) | oval | 274.1 -> 278.0 (1.711 %) | 314.9 / **1.14** | 278.0 / **1.291** | 552.4 / 0.911 |

All H1 spots pass the 5 % two-mesh check (oval root 2.75 % shot / 2.71 % dry, round 0.48 / 0.44 %); the only one that does not is the round far-side flange at dry fire (5.7 %, 131 MPa, far from any limit). Equilibrium error ≤ 0.03 % in every case.

- **The F1 spot (H1 root R0.5, near side)**: round **0.958 at 154 gr, 1.085 at 190 gr**; oval **0.954 / 1.080**.
- Its stress state: σ1 -3 MPa, σ3 -372 MPa at the shot (round, pass 1): a compressive corner. Max principal tension
  anywhere at the boss foot is small (far-side flange 11 MPa round, none on the oval's new corner: σ1 -0.8 MPa, it sits on the compression side too).
- The cam's part max is elsewhere: FE-1212's converged trial 18 floor-drop corner 349.4 MPa at the same basis, so
  0.907 at 154 gr and 1.027 at 190 gr. E37-SWITCH's F1 (0.898 → 1.017) is that part max on trial 13 (352.9 MPa), not
  the H1 root itself; the H1 root alone is 0.958 / 1.085. No boss change can lift the cam above the floor-drop
  corner's factor.
- Mesh scatter: the same round shot case on two other meshes (first run, without the far h 0.25 ball) read 329.4 →
  335.9 MPa; with the ball 329.0 → 330.6. So ±1 % between equally fine meshes; the oval's change (+0.5 %) is inside it.
- Sensitivity (rule 2, the factor is within 10 % of 1.0): the round/oval comparison shares every load and S-N input,
  so none of them changes the verdict; the shared inputs are BOLT-190's (LIMB-PATH +1.5 % cable force: 190 gr 1.07,
  `docs/bolt/bolt_190/rows.json` method).

## What changes for the cable loop and the cutters (cable-side oval, L 4.0 mm)

- **Cable loop**: the legs leave from the unchanged near side (tangent points 329.6° and 194.4°), so the cable's run to
  the hub and the Tensioner are unchanged. The loop itself goes round 4.0 mm more on each straight: the end loop must be
  **8.0 mm longer** in circumference (a new cable or a re-made loop). The loop's pull lands on the far arc of the seat.
- **Cutters** (each face: tool, setup, direction; `docs/cam_h1_oval/cad_trial.json`):
  - loop seat 3.0 × 1.5 with R1.49 floor rounds: the same full-radius T-cutter (Ø6.4 head, 3 mm shank), cable side up,
    following the stadium at constant offset (two arcs and two straights) instead of a circle. Far side: open air, the
    shank clears the lower flange by 0.2 mm as today. Near side: unchanged (DRY-LOADS' tight spot, 0.40 mm at 292° to
    the R11 disc, is on the unchanged arc).
  - stadium wall and flanges: the existing profile pass, cable side up.
  - the extension's top face (z 0, outside the plate) and its new R0.5 inside corner at the plate's R8 wall: r0.5
    corner-radius end mill, string side up, the same outline pass that profiles the plate's R8 arc, now stopping on
    the extension's face. No round ends in a step or wedge; no edge under 0.3 mm.
  - hole Ø7 (fixture pin, Gabriel's machining rule), root R0.5, near side: unchanged.
- **Clearance through the full rotation** (`envelope.json`, `string_clear.json`):
  - other parts: in the cam's cable-layer band (part z -4.4..0.2) no part of the CAD-Z export has material between
    r 12 and 45 mm from the axle, in Load or Preload; the LimbClamp face is at z -4.6, so the oval's bottom face keeps
    today's 0.40 mm axial gap (≥ 0.2 rule) at every angle. The cable layer's reach grows 30.85 → 33.83 mm.
  - string: closest served string to the new surfaces over every sample of the shot, draw, latch and dry fire
    timelines: 0.246 mm (oval) against 0.276 mm (the same zone, round), both on the unchanged flange edge at z 0.55
    under the string groove (≥ 0.2 rule; the new R0.5 corner tops out at z 0.5). Cable free span: ≥ 18 mm from the new
    faces (the loop and its legs are on the unchanged seat).
- **DRY-FIX's main-post problem, for H1**:
  - groove turned round the post: yes, the loop seat is a revolve round the H1 axis. On the cable-side oval it becomes
    a sweep round the stadium; it built cleanly (0 errors) and is the same T-cutter, so this part is not a blocker.
  - outline grows: on the cable side only, into free space (above). A full-height oval (like the main post) would grow
    the string-side outline where the string leaves at the shot (86°, 80° dry fire, 117° latched): the cam profile
    changes. Same blocker as the main post, worse.
  - longer eye: yes, the cable loop +8.0 mm.

## CAD trial (scratch copy, Gabriel's file never opened)

- Read-back: Gabriel's `Components/LeftCam.SLDPRT` (sha256 d5ce3f0b..., unchanged after) copied byte for byte; the copy
  reads 6240.4473 mm³, 238 faces = FE-1212 trial 18 and the cad_sync records of 12-14 to 12-17. The round reference
  FE uses `docs/fe/inputs/LeftCam_2026-12-12_trial18.step`.
- Edits on `scratch/sw/LeftCam_H1OVAL2.SLDPRT`: Sketch10 circle → stadium (R8, 4.0 mm along 82°, fully defined); a
  refill of the old round seat inside the stadium and a sweep cut of the same seat profile round the stadium; R1.49
  seat floor rounds; R0.5 on the new inside corner. 0 rebuild errors. 6482.17 mm³ (+241.7 mm³, +0.68 g), checks by
  hand to 0.1 mm³. STEP `docs/fe/inputs/LeftCam_H1oval_L4.step`.
- A first copy suppressed Cut-Revolve2; Fillet4 then rebuilt "without error" but had dropped the R1.49 rounds of the
  string groove all round the cam (found when its STEP gave a zero-area face). Discarded; the second copy leaves
  Cut-Revolve2 and Fillet4 untouched and adds the new features at the end.

## Decisions

1. **Oval on the cable side only, stretched 4.0 mm toward part 82° (away from the cable pull).** Alternatives: a
   full-height oval (changes the string track where the string leaves at the shot: a cam re-profile, outside a boss
   study and against "keep what's solved"); stretching toward the hub (blocked by the T-cutter's 0.40 mm at the R11
   disc); sideways (no gain in the pull direction). 4.0 mm: between DRY-LOADS' 3.2 and 6.2 mm, keeps the cable layer
   inside r 34 mm. A longer stretch adds no section at the joint (the extension is outside the plate), so the result
   does not depend on it.
2. **Same model and mesh recipe for both shapes, the round re-solved** (not FE-1212's numbers reused): FE-1212's
   model and loads, my own lighter skin set (H1 root, the far top corner, the hub step, the seat) applied to both.
   The oval's loop load is the same bearing force on the stadium's far arc (FE-CAM's selector is a circle round H1).
3. **Report the factor as F1 defines it** (von Mises as smax), and only note that the spot is compressive. Changing the
   fatigue check is not this task's call.
4. **No field registered in `data/fe_fields/manifest.d/`**: a study, nothing for the twin to show.

## Files

- `docs/cam_h1_oval/run_fe.py` (FE batch, `python docs/cam_h1_oval/run_fe.py all [round,oval]`), `fe_results.json`
  (round), `fe_results_oval.json` (oval), `fe_ckpt*.json`; `factors.py` → `factors.json` / `factors.md`.
- `cad_trial.json` (read-back, edits, faces and tools), `envelope.py` / `envelope.json`, `string_clear.py` /
  `string_clear.json`, `outline_plot.py` / `outline_round_vs_oval.png`.
- Cache keys (Winder): round shot f6b2a567e0d70c76 / 1651c4631e6f3b31, round dry 432eecc0c5b22df8 / 39cedc1ad6534186,
  oval shot 681cb3ad5d309e0b / 8ddcbb6baabbbab0, oval dry f27353efff1b517f / 1653ae87b9b61107.
