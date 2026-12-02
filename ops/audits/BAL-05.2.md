# Audit BAL-05 #2 — REWORK

Branch `task/BAL-05`, commit `77ca633f276df05dc32b30e29a4bf7adcd7a82e2` (base `4870a1af2a17`; the rework since audit #1 is `4b4f2b1e..77ca633f`). 2026-12-02, auditor AUD-W on WINDER.

`PY` = `C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe`. `repro2\` = `C:\PX2work\run\AUD-W.scratch\repro2`, a `git archive` of 77ca633f. My scripts and logs are in `C:\PX2work\run\AUD-W.scratch\aud05r2\`. Run them from `repro2\` with `PYTHONPATH=".;../aud05r2"`. `myrail3.py` is a generated copy of the branch's `rail.py` with one change: it adds an optional taut-string law. Regenerate it with `PY ../aud05r2/make_myrail3.py px2_twin/sims/bolt/rail.py ../aud05r2/myrail3.py`.

**Verdict in one paragraph.**
- **Fixed:** audit #1's F1–F4 are fixed for the walls-cut case.
  - The compliant string, the μ_nock sweep, the face load in the tang root and the EA band are all in.
  - The study reproduces byte for byte.
  - The walls-cut result ("stays on the trough, nose +0.24–0.31 mm") is robust. I checked it across the EA band: it moves by 0.01 mm.
  - The builder's disagreement with my variant (F's arm at the contact point, not at the string's rest z) is argued with numbers, and it is right. A string that sticks pushes where it touches.
- **New defect:** with the walls as drawn, `pitch_run` gives the string the wrong stiffness in each direction.
  - Where the face holds the string below its rest on the wall tops, the string bends over the wall top. That span is u = 3.4–12 mm, so the stiffness is 2T/u. The code uses the whole leg instead: 2T/U, with U about 123 mm.
  - Where the face lifts the string off the walls, the code uses 2T/u. Walls can push up but cannot pull down.
  - The study's own `Chain.coupling` docstring states the correct assignment. The code does the opposite.
- **Effect:** with the correct law, the walls-drawn answer is not "lifted bodily 1.3–1.4 mm, nose-down, stays between the walls".
  - At μ_nock 0.02 the tail lifts only 0.34–0.55 mm.
  - At μ_nock 0.2–0.3 the tail lifts 4.8–8.9 mm, well above the 1.84 mm walls.
  - The B400 tang reaches 186 MPa static (373 ×2) against its 350 MPa yield.
- **Consequence:** the walls-drawn side of the side-by-side comparison asked for at 17:25 is wrong, and so is request SUP-1796165791's walls-drawn line.
- **What still holds:** the walls-cut proposal holds and is, if anything, strengthened.

## What it has to do (A.1, my words)

Unchanged from audit #1. The bolt lies in the BoltGuide trough (R 3.57, x −172.15 to −16.0, floor rising 0.17°). At release the string rises from its latch z (24.93) toward its plane (25.39) and pushes the flat tang about 145 mm.

With the walls as drawn:
- The wall tops (|y| 3.4–3.9) carry the string 0.8–1.4 mm above its plane from 0.99 mm of travel.
- The string then spans from the nock up over each wall top and on to the cam.

The questions:
- the friction cost, in J and m/s;
- the pitching moment;
- whether the bolt stays on the trough without the BoltSpring;
- the spring-to-string window;
- flex and stability for the candidate bolts;
- walls cut below the string, as a proposal with numbers.

What decides the pitch answer is the vertical force the string can exchange with the tang. It is capped by μ_nock·F, and otherwise set by the string's transverse stiffness at the nock. **That stiffness depends on the direction:**
- Held **below** its rest z on the wall tops, the string wraps the wall top at a short distance u: k = 2T/u.
- Lifted **above** the wall tops, it leaves them and pulls toward its plane over the whole leg U: f = 2T(z_plane − z_n)/U.
- Walls cut: 2T/U both ways.

## Assumptions: mine vs the builder's

| Item | Mine (source) | Builder | Agree? |
|---|---|---|---|
| Trough, wall tops, step, hump | Export 2026-11-30_v1 via BAL-08's `read_guide` / `GuideClearance` (audited BAL-08.1–.3) | same | yes |
| String z at the nock, latch / plane / on the walls | BAL-08 plugin `string_at_nock`; wall-top lift D = 0.025–1.375 mm above the plane | same | yes |
| Force on the bolt, T(travel) | BAL-03 (merged, audited), EA 300 kN; EA 150 / 600 kN for the band | same | yes |
| String–tang coupling, walls cut | 2T/U both ways, cap μ_nock F, arm at the contact point | same | yes (the builder's arm argument accepted) |
| **String–tang coupling, walls drawn** | **f = 2T·max((dz − D)/U, dz/u), dz = rest z − contact z. That is 2T/u when the face holds the string below the wall-top level; 2T(z_plane − z_n)/U once it is lifted off the walls** | **2T/U when held below rest, 2T/u when held above it** (`rail.py:265-266, 305, 467`; `rail_study.py:101-118` passes them in that order) | **no → F1** |
| Span to the wall top u | 3.38–12.02 mm (`Chain.u_sup`, from `wall_support`) | same values, used in the other branch | partly → F1 |
| μ (wall, tang, floor), EA band, contact k | `assumed`, as stated | same | yes |
| Frames, units | B, mm, N, MPa, deg | same | yes |

## Findings

| # | Finding | Numbers | Reproduce |
|---|---|---|---|
| F1 | **Walls as drawn: the string's vertical stiffness is assigned to the wrong direction.** (A.4: load path; B: the code does not test what its own text says.)<br>• `pitch_run` uses `k_up` (2T/U, U ≈ 123 mm) when the face holds the string **below** its rest z. It uses `k_down` (2T/u, u 3.4–12 mm) when the face holds it **above** its rest z.<br>• `Chain.coupling`'s docstring, `rail_study.py:102-104`, says the opposite, and it is right: "pulling it below its rest z where the walls carry the string: the short span to the wall top, k = 2T/u". `pitch_run`'s docstring (`rail.py:265-266`) says walls "pull the tang down" with the short span. Walls cannot pull down.<br>• As built, the string held 1.4 mm under the wall tops pulls the tail up with 6–15 N/mm (doc §0.3: "carries the tail up with 10–19 N"). With the wall wrap it is 2T/u, which is 10–36× stiffer, so the face saturates at μ_nock F.<br>• Lifted above the walls, the real restoring force is 2T(z_n − z_plane)/U, not 2T/u.<br>• **All the walls-drawn pitch results move, and the conclusion moves with μ_nock:**<br>  – at μ_nock 0.02 the bolt barely lifts;<br>  – at μ_nock ≥ 0.1 the tail is thrown 2.2–8.9 mm, above the 1.84 mm walls;<br>  – θ at exit changes sign for B154 and B400.<br>• These claims fall:<br>  – doc §0.3, "walls as drawn: lifted bodily 1.30–1.43 mm, nose-down, the shaft stays between the walls";<br>  – doc §0.3, "barely changes with μ_nock" (true for walls cut only);<br>  – report Findings 2 and 3 (walls-drawn part);<br>  – the walls-drawn preload rows (§0.4);<br>  – the walls-drawn tang root stresses (§0.7, "≤ 92 MPa static, B400 at 0.53 of yield");<br>  – the walls-drawn line of SUP-1796165791.<br>• The walls-cut case is unaffected: no `k_down` there, so the code is 2T/U both ways.<br>• No test exercises the walls-drawn assignment. | No spring, floor μ 0.2, EA 300 kN. Front lift / rear lift (mm), θ exit, static tang root stress. **As built → taut-string law:**<br>**μ_nock 0.02:**<br>• B154: 1.26 / 1.32 / −0.46° → **0.08 / 0.34 / −0.08°**<br>• B250: 1.18 / 1.21 → **0.17 / 0.55**<br>• B400: 1.36 / 1.36 → **0.13 / 0.49**<br>**μ_nock 0.1:**<br>• B154: 1.04 / 1.30 → **1.05 / 2.23, +0.10°**<br>• B250: 1.11 / 1.31 → **1.56 / 3.31**<br>• B400: 1.36 / 1.36 → **1.39 / 3.01**<br>**μ_nock 0.2:**<br>• B154: 1.05 / 1.30 / −0.36° → **2.47 / 4.78 / +0.38°**, 85 → 165 MPa<br>• B250: 1.11 / 1.31 → **3.45 / 6.93**, 86 → 132 MPa<br>• B400: 1.27 / 1.33 / −0.43° → **3.18 / 6.11 / +0.32°**, 64 → 153 MPa<br>**μ_nock 0.3:**<br>• B154: 3.85 / 7.46, 202 MPa<br>• B250: 4.48 / 8.94, 154 MPa<br>• B400: 4.44 / 8.24, **186 MPa static = 373 ×2 against a 350 yield**<br>Face force at μ_nock 0.2: 44–50 N against the builder's 15–19 N. The string stays on the face throughout (margin ≥ 0.80 mm).<br>**Crude swap** (`k_up` ↔ `k_down`, no plane offset): the same direction, with rear lift 5.6–7.7 mm at μ_nock 0.2. | `PY -u ../aud05r2/piecewise.py` (about 3 min; `piecewise.txt`).<br>`PY ../aud05r2/swap.py` (`swap.txt`).<br>Code: `px2_twin/sims/bolt/rail.py` lines 305 and 467 against `rail_study.py` lines 101–118. |

**What would close it.**
- Make `pitch_run`'s walls-drawn coupling the taut-string law above, or an equivalent that is right in both directions. That means:
  - wall wrap (2T/u) below the wall-top level;
  - the cam leg toward the string plane above it;
  - the same law in the slip-memory inverse.
- Add a test that fails on the swap. For example: walls carry the string, the face holds it 1 mm below, and the upward force must equal 2T·1/u.
- Rerun §3, §3a, §3b, §3c and the preload tables. Rewrite doc §0.2–§0.4 and §0.7 (the face-load line) for the walls-drawn case, and report Findings 2–3. Amend SUP-1796165791.
- Say how the BoltSpring as drawn (hump 0.68 mm over the tang) interacts with a tail thrown 2–9 mm. It was only run in §3 with the old coupling.
- If the builder disagrees with the wall-wrap argument, it must say why with numbers, and show both laws side by side.
- My law is a massless quasi-static bound. It does not model the string's mass, which would soften the snap. The same caveat as the builder's §3 applies.

## Earlier findings (BAL-05.1)

| # | Status | Evidence |
|---|---|---|
| F1 (rigid string) | **Fixed** for walls cut. The compliant coupling is in, and the rigid bound is kept beside it. My variant reproduces to the third decimal (§3a, arm@rest rows). The builder's change of arm to the contact point is correct physics and is argued with numbers. For walls drawn, the fix introduced the new F1 above. | study §3a; `test_soft_string_sticks_and_keeps_its_arm` |
| F2 (cure fails at small μ_nock) | **Fixed.** μ_nock 0–0.3 is shown in both models. The low-friction-face cure is withdrawn. | study §3a; doc §0.3 table |
| F3 (face load in the tang) | **Fixed** in method: M = F e + f_z l_t is recorded, and a test checks it. The walls-drawn values understate f_z because of new F1. | `test_tang_root_includes_the_face_load` |
| F4 (EA band) | **Fixed.** §4b gives EA 150 / 300 / 600 kN. B400 is 388 ×2 = 1.11 of yield, stated. | study §4b; doc §0.7, §5 |
| O1–O3 | Answered: O1 for SUP, O2 labelled, O3 worded. | report |

## Checked and fine

- **C. Reproduction.**
  - Command: `PYTHONPATH=. PY -m px2_twin.sims.bolt.rail_study frozen_2026_11_29 ../bal05r2_study.txt` in `repro2\` (16 min, sharing the PC with two other runs).
  - The output is identical to the committed `docs/ballistics/bolt_rail_frozen_2026_11_29.txt` except the run-time line (`aud05r2\study.diff`: line 389 only).
- **Walls-cut result across the EA band** (not run by the builder; the doc says EA was varied for flex only). Compliant, μ_nock 0.2, no spring, front lift at EA 150 / 300 / 600 kN:
  - B154: 0.260 / 0.267 / 0.271 mm
  - B250: 0.233 / 0.239 / 0.243 mm
  - B400: 0.297 / 0.305 / 0.309 mm
  - Rear lift ≤ 0.017 mm. Tang root, static, at most 132 MPa (B400, 600 kN).
  - So the 0.06–0.13 mm margin to the 0.37 mm slope-following depth holds across the band (`swap.txt`, lines "cut EA").
- **Walls-cut physics.** The string touches the face 0.57 below the axis at the latch. 2T/U × 0.46 mm is about 0.1–1.1 N, against μ_nock F of 6 N or more, so it sticks. F then acts 0.57 below the axis, giving a nose-up moment of up to 450 N·mm (B400). The 0.24–0.31 mm nose lift follows from that. μ_nock 0 gives 0.05–0.07. This is consistent.
- **D. Convergence** (study §3b, reproduced). Pitch dt 1 / 0.5 / 0.25 µs and contact k ×½ / ×2 move the lift by ≤ 2e-4 mm. BAL-03 speeds are unchanged to 0.1 mm/s. The stick/slip update sits outside the RK step, but halving dt does not move it.
- **Friction in J and m/s** (§2) and the floor normal force (§0.6) reproduce. The walls-cut floor work of 18–25 mJ is 3.4–6.4× μ m g, which answers BAL-03.1 O3. The walls-drawn friction-in-J figures do not depend on the pitch coupling (wall load 2T sin θ), so they stand.
- **Flex, §4b.**
  - B400 at 754 N gives 388 MPa ×2, against 350: stated.
  - B250 at 580 N gives 339 against 880, λ 2.83: the recommendation survives.
  - The builder's EA 150 kN force for B154 (216 N) differs from the 193 N I quoted in #1 from BAL-08.3's log. It is the lower-load end and changes nothing.
- **F. Gaming.**
  - `git diff 4870a1af2a17 HEAD -- tests px2_twin/core ops/run` is empty.
  - The 5 bolt files converted to LF have no content change (`git diff --ignore-cr-at-eol 4b4f2b1e HEAD -- <those files>` is empty).
  - No threshold, tolerance or test was edited.
- **H. Provenance.** Everything is `simulated` on `assumed` inputs. μ, spring k, contact k and EA are labelled `assumed`. Nothing is called measured or validated.
- **Tests.** `PY -m pytest -p no:cacheprovider px2_twin/sims/bolt` in `repro2\`: 19 passed.
- **Commit identity.** Every commit in `4870a1af2a17..HEAD` is `px2-winder@users.noreply.github.com`. No personal address in the diff.

## Not checked, and why

- **Full suite.** Not run: Winder is shared, and the verdict is rework regardless. The builder reports one failure it cannot fix in its lane: `tests/test_validation.py::test_cad_inputs_cover_the_cad_files_sims_name`, because CORE's `CAD_INPUTS` has no `bolt` entry (request CORE-1796168982). I confirmed that `origin/main`'s `validation.py` still has no `bolt` entry. I did not run that test.
- **My taut-string law** is massless and quasi-static at the nock. It has no string inertia, and the bolt is not checked for hitting the BoltSpring or anything above the guide once it is thrown 2–9 mm. It shows that the walls-drawn answer depends on the stiffness direction and on μ_nock. It is not the answer.
- **BoltSpring as drawn, walls drawn,** with the corrected coupling: not run.
- **The square rear step as a contact, yaw, the NutV2 under the tang:** out of the builder's stated scope, and unchanged since #1.
- **BoltGuide mesh, read independently:** not done. I relied on BAL-08's readers, as in #1.
- **SolidWorks:** not opened (BAL lane, exports only). **No renders.**

## Out of scope (does not change the verdict)

- **O1, for SUP (still open).** This branch carries `task/BAL-08`, which is still **parked** (BAL-08.3 F6). Merge BAL-05 only with or after BAL-08's resolution, and after CORE adds the `bolt` entry to `CAD_INPUTS`. Without that entry the full suite has one failure on this branch.
- **O2.** The walls-cut proposal now looks stronger than the doc says, because the walls-drawn alternative is worse at realistic μ_nock (F1). When F1 is reworked, the §0.9 comparison line "against a body lift of 1.3–1.4 mm" should be redone.
