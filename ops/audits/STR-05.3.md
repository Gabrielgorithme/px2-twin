# Audit STR-05 #3 — REWORK

Branch `task/STR-05`, commit `6b46e93`, base `7a66edc`, audited 2026-12-01 by AUD-W on WINDER.
Scratch: `C:\PX2work\run\AUD-W.scratch\str05b\` (`root2.py`, `prof.py`, `crown.py`, `corner.py`, `b17.py` and their `.txt` outputs, `calc.txt`, `zone.txt`, `pytest.log`). Source page images: the builder's downloads in `C:\PX2work\run\STR.scratch\dl2\`.

The literature part is now sound: the three findings of audit 2 are fixed, the new rows match the source pages, and the limit (0.77 %, range 0.40 to 1.23 %, upper bound at the root) stands. I would build on that number today.

It goes back for the new section that reads the limb root from the CAD export. The picture of which part bears on which face is right; I measured it independently. Several numbers in it are wrong, and one part is misdescribed in a way that matters: **the retainer face is a cylinder of about R 100 mm, not a flat**, and the study asks CAD to crown a face that is already crowned tighter than the radius it asks for. A false CAD-against-twin difference (14.90° against 15°) was also sent to the CAD lane. All of it is in `docs/strings/fatigue.md` lines 72 to 110 and 245 to 246, the report, and request `CAD-1796083096`. The fix is small.

This is the third rework, so the task parks. For whoever picks it up: nothing below touches the strain limit or the literature tables.

## What it has to do (A.1, my words)

Tell the string/limb optimisation what surface strain the real limb can take for 10⁵ shots and how sure that is. The real limb is a 5 mm pultruded E-glass strip of unknown resin and architecture, ripped to 20 mm, bent about its thin axis. At the root it sits in a pocket (RearLimbHolder) and, 58 mm further out, between a TPU cushion and a retainer; the tip is clamped to the cam carrier. Each shot takes the surface from brace strain to full-draw strain and back, tension on one face and compression on the other, with a hold while cocked and a transient after release. The number must hold at the worst-loaded section, on both faces, and the description of what touches the limb at that section must be what the CAD has, because it defines both the open unknown and the coupon test that closes it. Everything from reading is `assumed`.

## Assumptions: mine vs the builder's

| Item | Mine, from primary sources | Builder | Difference |
|---|---|---|---|
| Strain demand | 0.135 → 1.000 %, R 0.135, peak at s = 0 (simulated, rerun) | same | none |
| Bending direction | Load and Preload limb meshes both curve toward −n (toward the centreline); the −n face is the compression face | same | none |
| CAD limb, straight part | axis **15.000°** in B, thickness **5.000 mm**, mid-plane at s = 0 is B(−286.43, 72.74), exactly the twin clamp point (four straight face segments of the mesh slice) | axis 14.90°, "meshed 5.10 mm thick", faces n = −2.60 / +2.50 | **Finding 2** |
| Retainer face toward the limb | cylindrical crown, **R about 100 mm**, apex at s 15.34, sag 0.10 mm over ±4.6 mm, end blends about R 1.0 mm; same profile at z −5 to 14.5 | "a flat", "corner radii about 0.4 mm" | **Finding 1** |
| Retainer overlap with the straight limb | 0.35 mm at the apex | 0.4 to 0.5 mm | **Finding 2** |
| Cushion | on the +n (tension) face, contact s 6.2 to 17.6, overlap 0.50 mm | same, 0.48 mm | none that matters |
| M3x6 screw | 0.50 mm from the straight limb's tension face, hole open to the limb | 0.52 mm | none that matters |
| Opening retainer to cushion | 4.15 mm for a 5.00 mm limb: squeeze 0.85 mm | 4.14 mm for 5.10 mm: "about 1 mm" | **Finding 2** |
| RearLimbHolder | flat on the +n face from s −56.3 to −43.0, then a relief; wraps the limb end | flat s ≈ −57 to −40 | none that matters |
| Retainers at the lower left limb | two parts in the same place: `BottomCylLimbRetainer-1` and `TopCylLimbRetainer-2`, same bounding box, both counted in the mass | listed as "Top/BottomCylLimbRetainer", not flagged | out of scope, below |
| Retainer fixed or free to rock | fixed: M5x50 through it plus two M3x16 through its flange into the riser | not stated | none |
| Pultruded materials in SAND97-3002 | five (EE, EEAP, EEAV, EEB, EEC) | five | none (audit 2 finding 1 fixed) |
| UD laminate L, 12 fatigue rows, 17 moduli, 5 static strains, 7 compressive strengths | read from the page image | identical | none |
| UD laminate B | 17 coupons with a recorded strain | 14 used; text says "all coupons with a recorded strain" | **Finding 3** |

## Findings

| # | Finding | Numbers | Reproduce |
|---|---|---|---|
| 1 | **The retainer face is described as a flat with 0.4 mm corners. In the CAD it is a cylindrical crown of about R 100 mm with end blends of about R 1 mm.** The builder's script defines the "land" as everything within 0.15 mm of the deepest point, which swallows a 0.10 mm crown. The part is called CylLimbRetainer. This is not cosmetic, because the study's own rule (line 108) is that a crowned face keeps the limb off the corner if its radius is below the limb's root radius of curvature, 250 mm at 1.0 %. By that rule the as-drawn part already qualifies, and yet: (a) line 89 says the limb "rocks onto its front corner at s ≈ 20.7" as a fact, and line 90 puts the whole reaction on that corner as a line load of 15 to 22 N/mm; (b) request `CAD-1796083096` asks CAD to "crown below R 250 mm ... larger corner radius"; (c) test-plan step 4 defines the improved variant as "crowned below R 250 mm", which is the part as drawn, so the two variants of the test are not distinguished. What the geometry does say: the crown's tangent reaches only 2.6° at the start of the blend. With the builder's own root rotation (0.6 to 0.7° at brace, 4.2 to 5.5° at full draw, hand estimate) the contact starts on the crown and may run onto the R 1 blend before full draw. So the corner contact is possible, but it depends on that rotation estimate and is not established; and the criterion on line 108 is incomplete: the crown must also span the root rotation, which for a 10.9 mm long face needs roughly R ≤ 60 mm at 5°. Required: describe the face as it is (radius, apex, blend radius, with the tessellation caveat); restate lines 89 to 91 and 108 with the contact position as a function of root rotation, or as not determined; redefine the modified variant in step 4; send CAD a corrected request. | Slice z = 4.3, limb frame (s from the twin clamp point, n normal): face vertices (10.72, −2.255), (14.57, −2.154), (16.10, −2.154), (19.95, −2.255); circle through them R 103 mm, apex n −2.151 at s 15.34, residual 0.000; fits on other vertex sets give 85 to 105 mm. Half-angle to the blend 2.58°. Front blend, 13 points s 20.04 to 20.76: R 1.02 mm, residual 0.006 mm. Same profile at z −5.0, 4.3 and 14.5 (R 85 to 87 on the slice points). Display tessellation, three facets across the face, so the radius is good to perhaps ±20 mm; that it is convex by 0.10 mm is not in doubt. Nominal CAD geometry. | From the clone root: `python C:\PX2work\run\AUD-W.scratch\str05b\prof.py` then `python C:\PX2work\run\AUD-W.scratch\str05b\corner.py`. In the builder's own figure the purple top edge is visibly domed. |
| 2 | **Four numbers of the CAD read are wrong because the limb frame was fitted badly, and one of them was reported to CAD as a difference between the CAD and the twin.** `fatigue_clamp_zone.py` gets the limb axis from an SVD over all vertices of the straight part with n > 0, which includes the end cap and the R 2.5 edge rounds. The axis comes out 0.10° off; over the 58 mm straight length that tilts the frame by 0.10 mm, which is exactly the extra thickness reported. The mesh has the limb's flat faces as long straight segments; they give 15.000° and 5.000 mm, and put the mid-plane at s = 0 on the twin clamp point to 0.01 mm. So: there is no 0.1° difference between CAD and twin (doc line 83; request `CAD-1796083096` item 4); the limb is not "meshed 5.10 mm thick" (line 82; request item 3); the retainer overlap is 0.35 mm, not "0.4 to 0.5" (line 80); the squeeze is 0.85 mm, not "about 1 mm" (line 82, report line 42, jig step 3 "squeezed to the 4.14 mm opening"). Individually small. But these are the numbers labelled "nominal CAD geometry", the doc says they reproduce the CAD, and a false drift item now sits in another lane's queue. Required: take the frame from the limb's flat faces (or from 15° and the clamp point, and check the residual), regenerate the table and figure, correct the request. | Mine: axis 15.000° (four face segments, all 15.0000), thickness 5.000, faces ±2.500, s = 0 at B(−286.43, 72.74). Retainer apex overlap 0.35; cushion overlap 0.50; screw gap 0.50; opening 4.15; squeeze 0.85. Builder: 14.90°, 5.10, −2.60 / +2.50, 0.48, 0.48, 0.52, 4.14, "about 1". Nominal CAD geometry. | `python C:\PX2work\run\AUD-W.scratch\str05b\root2.py` (lines "axis deg", "thickness", and the per-part slices) against `python docs/strings/fatigue_clamp_zone.py` |
| 3 | **Material B: three coupons with a recorded strain are left out, against the stated method.** The doc says L, A and B are evaluated over "all coupons with a recorded strain; run-outs counted as failures". For L (12 of 12) and A (11 of 11) that is true. For B the calculator has 14 of 17: missing are 111B (387 MPa, 2 %, 7 cycles) and the two run-outs 129B (154 MPa, 0.76 %, 4.0·10⁷) and 133B (152 MPa, 0.70 %, 3.79·10⁷). B is a context row, not in the headline, and the omission is on the safe side, so nothing downstream moves. It is listed because the same kind of omission was the subject of audit 2, and the sentence in the doc is not true as written. Required: add the rows or state the exclusion and why. | B as committed: ε(10⁵) 1.21 %, ε(10⁶) 0.90 %, N at 1.0 % 4.7·10⁵, 14 coupons. With all 17: 1.24 %, 0.98 %, 8.5·10⁵, sd ×4.7. The 11-row sensitivity median stays 0.79 %. Assumed (literature); regression is the builder's function. | `C:\PX2work\run\STR.scratch\dl2\s97-151.png` (right, row 15) and `c152_L.png` (rows 39 and 57); `python C:\PX2work\run\AUD-W.scratch\str05b\b17.py` |
| 4 | **"Fix #16 addresses the wrong face" is stronger than the fix list supports.** Row 16 reads "Fretting at limb clamp edges: 2-3 mm edge radius or crowned face; TPU overhanging 1-2 mm; optional sacrificial layer". Only the middle clause is about the cushion. "Edge radius or crowned face" reads naturally as the metal support, and the retainer already has a crowned face (finding 1). The doc (line 91) and the report ("Noticed and filed") say the fix "describes the cushion" and tell CAD to redirect it. Required: reword to what can be said: the TPU clause concerns the tension face; the first clause is already partly in the CAD; whether the R 1 blend and the R 100 crown are enough is the open question. | Fix list row 16, quoted above. | `grep -n "^16," "C:\Users\gabri\OneDrive\PX2\Handoff_2026-11-29\docs\fix_list_2026-11-29.csv"` |

## Earlier findings (audit 2), each rechecked

- **1, fifth pultruded material EE.** Fixed. The 19 fatigue rows, 8 moduli and static rows in the calculator match what I transcribed in audit 2; EE is in the material table, the raw-level table, the headline (0.49 % at 10⁶), the range, the lives (1.4·10³ at 1.0 %) and the scatter statement, which now says the factor 10 does not cover the scatter with room. The resin argument and test-plan step 1 are rewritten around architecture. The tabbed-coupon caveat is stated and the row is counted. The median is reported unrounded (0.770) with its sensitivity to the row selection (0.71 to 0.79).
- **1, note on L.** Done. All L rows match the page image (pdf p.153): 12 fatigue rows, 17 moduli, 5 static strains, 7 compressive strengths. A matches (11 rows). B: finding 3.
- **2, bare aluminium edge.** Fixed in substance: the CAD was read and the load path is right (retainer on the compression face at s 10 to 21, cushion and screw on the tension face, RearLimbHolder flat closing the couple at the root end). Findings 1, 2 and 4 are what is wrong in the detail.
- **3, R = −1 coupon.** Fixed. All seven coupons are tabulated and the value is 0.70 to 0.78 % with the upper end stated as unsupported.

## Checked and fine

- `python docs/strings/fatigue_calc.py --twin` and `python docs/strings/fatigue_clamp_zone.py` both exit 0 and reproduce every number I compared in the doc and the report (`calc.txt`, `zone.txt`). The committed figure matches a fresh render.
- Headline arithmetic: nine rows 0.49, 0.63, 0.69, 0.71, 0.77, 0.79, 0.80, 1.20, 1.23, median 0.77; pultruded-only median 0.71; lower end 0.40 = 0.20 × 2.0 % (Barcikowski, assumed ε_f).
- Load path at the root, independently: retainer contact on the −n face from s 10.1 to 20.6 at every z from −5 to 14.5; cushion on the +n face, z −1.6 to 13.4; screw z 2.65 to 8.15, 0.50 mm clear, nothing between it and the limb; FrontLimbHolder does not touch the limb. The upper-left and both right-hand limbs have the same parts at mirrored positions.
- The retainer cannot rock: M5x50 through it and two M3x16 through its flange.
- Hand statics as arithmetic: 26 780 N·mm over 60 to 78 mm gives 343 to 446 N; M·a/(3EI) with 20 × 5 mm and 35 GPa gives 4.2 to 5.5°; cantilever jig deflections 15.4 / 19.2 / 23.0 mm at L = 120 mm. Labelled `assumed`, correctly.
- Provenance (H): literature `assumed`, twin demand `simulated`, root geometry "nominal CAD geometry", statics `assumed`. Nothing called measured or validated.
- Gaming (F): the diff holds only `docs/strings/` and `ops/reports/`. No test, threshold, check or tolerance is touched. The 1.0 % default is not edited; the conflict went to CORE (`CORE-1796083100`).
- The headline decision is in the decisions log (`ops/decisions/STR.md`, 2026-12-01T00:58:27).
- Requests exist on main: `CAD-1796083096`, `CORE-1796083100`, `STR-1796083103`.
- Nothing deleted: v1 and v2 of the doc and report are in `_archive/`.
- Commit identities: all thirteen commits `7a66edc..6b46e93` are `px2-winder@users.noreply.github.com`, author and committer.
- Tests: see the last line of this report.

## Out of scope, does not change the verdict

- **Duplicate part in the CAD.** `TopCylLimbRetainer-2` sits on top of `BottomCylLimbRetainer-1` at the lower left limb (identical bounding box, B x −282.15 to −257.45, y 57.60 to 82.30, z −5.60 to 22.15). The lower right limb has only `BottomCylLimbRetainer-2`. Both are `in_physical_total`, so the assembly mass is 8.53 g high (assumed, CAD density). For the CAD lane. `python C:\PX2work\run\AUD-W.scratch\str05b\root2.py`, last lines.
- **The Load limb as drawn passes through the retainer.** The CAD limb starts curving at s = 0, like the twin, so at s 20.6 its compression face is drawn 1.2 mm inside the retainer. The builder notes this. It supports the request for a two-support root in `draw_force` (`STR-1796083103`), which I agree with.
- The headline is unchanged since audit 1 and still needs Gabriel: the 1.0 % default has no life margin against any pultruded row, and the resin, architecture and flexural failure strain of his strips are worth more than further reading.

## Not checked, and why

- Tessellation against the true surface: the R 100 crown and R 1 blend come from a display mesh with three facets across the face. SolidWorks is on the MSI; I did not read the sketch dimension.
- Bending direction from the twin itself: taken from the two CAD limb shapes (Load and Preload) and from R > 0, not from a `draw_force` run of the tip path.
- The two-support root: not simulated by anyone. Whether the contact reaches the front blend at full draw rests on a hand estimate (finding 1).
- `TopCylLimbRetainer-1` and `-3` (upper limbs): extents only, no profile fit.
- Mates and screw torques at the root: not read.
- Liao 1999 Fig. 12, AIAA 2012 Table 7(a), SAND2002-0771, Barcikowski and Baschnagel quotes: checked in audits 1 and 2, unchanged by this rework, not re-read.
- EE-series rows of the other four materials: compared coupon by coupon in audit 2, unchanged since; only the diff of the calculator's data block was looked at.
- US 4,519,590: neither the builder nor I read it.
- Convergence of the twin's strain (standard D): the demand comes from `draw_force`, not this task.
- Ringing and dry-fire amplitude: no ballistics output yet.
- The actual strips: nothing physical available.

Tests: `python -m pytest -q` at `6b46e93` on WINDER. The first run stopped after 26 tests with shell exit 127, no failure mark and no summary line (`str05b\pytest.log`); cause not found. The second run, `python -m pytest -v -p no:cacheprovider`, finished: **46 passed, 1 warning in 1396 s (23 min)**, exit 0 (`str05b\pytest2.log`). An earlier full run on this PC took 563 s, so WINDER was about 2.5 times slower than usual tonight; logged as an event. The branch adds no test; none is needed for a literature study.
