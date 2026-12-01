# STR-05 Limb fatigue: how far past 1.0 % is defensible
Branch task/STR-05, third rework (after audits STR-05.1, STR-05.2 and STR-05.3), 2026-12-01. Earlier versions of this report: `ops/reports/_archive/STR-05_v1_2026-11-30.md`, `STR-05_v2_2026-12-01.md`, `STR-05_v3_2026-12-01.md`.

This rework does the four "Required" clauses of audit STR-05.3 and nothing else. The limit, the method and the literature tables are unchanged except material B (finding 3), a context row.

## Result
- `docs/strings/fatigue.md`: the study.
- `docs/strings/fatigue_calc.py`: reproduces every literature and twin number (`--twin` adds the simulated demand, moment profile, moment per limb).
- `docs/strings/fatigue_clamp_zone.py` and `.png`: what the CAD export has at the limb root. Frame now taken from the limb's flat faces; the retainer face is described by circle fits.
- Earlier versions of the study, and the previous script and figure: `docs/strings/_archive/`.

| Quantity | Value | Label |
|---|---|---|
| **Limit for 1e5 cycles, free span, factor 10 on life** | **0.77 %, range 0.40 to 1.23 %** (median of nine materials, not rounded) | assumed (literature) |
| Same, the five pultruded materials only | 0.71 % (0.49 to 0.80 %) | assumed (literature) |
| Same at the limb root, where the peak strain is | not quantified; lower by an unknown amount. The free-span value is an upper bound | open unknown, governs |
| Mean life at 1.0 %, five pultruded [M/±45/0] blade skins (EP, UP, 3 × VE), raw coupons | 1.4e3 to 7.0e4 cycles: all five fail before 1e5 | assumed (literature) |
| Mean life at 1.0 %, UD hand-layup polyester L (V_f 50 %, 35.8 GPa) | 1.5e4 cycles | assumed (literature) |
| Mean life at 1.0 %, aligned-strand UD, EP / VE / UP | 1.3e7 / 1.1e7 / 1.5e5 cycles | assumed (literature) |
| Bending fatigue strength at 1e5 / 1e6, fraction of static flexural strength | 0.34 / 0.20 (Barcikowski 2021), 0.47 / 0.39 (Liao 1999) | assumed (literature) |
| Axial tension coupons, fraction of static strain at 1e5 / 1e6 | 0.31–0.51 / 0.26–0.42 | assumed (literature) |
| Fully reversed (R = −1), strain for 1e5 | 0.70 to 0.78 %, upper end not supported | assumed (literature) |
| Demand, frozen_2026_11_29 | 0.135 → 1.000 %, R 0.135; peak at the root; 45 mm (25 %) of the free length above 0.90 of the peak; 26 780 N·mm per limb | simulated |
| Root support in the CAD | compression face on the 6061 CylLimbRetainer, nominal contact s 10.1–20.6 mm from the twin clamp point; its face is a cylindrical crown of about R 100 mm (fits 85–105; three mesh facets, so ±20), apex at s 15.3, end blends about R 1.0 mm; TPU 95A cushion on the tension face (overlap 0.50 mm); steel M3 screw 0.50 mm from the tension face; opening 4.15 mm for the 5.000 mm limb, squeeze 0.85 mm | nominal CAD geometry (export 2026-11-30_v1, display mesh) |
| CAD limb, straight part | axis 15.000°, thickness 5.000 mm, mid-plane on the twin clamp point to 0.002 mm: CAD and twin agree | nominal CAD geometry |
| Where the limb bears on the retainer face under draw | not determined here; STR-10 computes it against root rotation | open |
| Root reactions | 343 to 446 N per limb on each support at E 35 GPa (×0.86 at 30, ×1.14 at 40); 15 to 22 N per mm of width on the retainer, crown or blend not determined | assumed (hand statics on the simulated moment) |

Headline: nothing above 1.0 % is defensible for 1e5 cycles, and 1.0 % is not either. The central value moved from 0.80 to 0.77 % (it was a rounded-up 0.79; the missing material and the UD laminate L pull it down slightly). The axial lower end moved from 0.69 to 0.49 %. The labelled alternative is 1.2 %, free span, only for strips shown to be mat-free unidirectional rovings in epoxy or vinyl ester, and only after a coupon survives in the real root stack. Resin identification alone no longer opens it.

### Answers to audit STR-05.3

| # | Finding | Answer |
|---|---|---|
| 1 | Retainer face described as a flat with 0.4 mm corners; it is a crown of about R 100 with R 1 blends | Fixed. The script no longer uses a "land within 0.15 mm"; it fits the face: crown s 10.72 to 19.95, apex at s 15.34, sag 0.10 over ±4.6, R 103 (every other point) and R 102 (all seven slice points), tangent 2.6° at the blend start, rear blend R 1.00, front blend R 1.02 (auditor: R 103, 85 to 105, 2.58°, R 1.02). The doc gives it as "about R 100 mm (85 to 105)" with the tessellation caveat. Old lines 89 to 91 and 108 are restated: the contact position is "not determined here; STR-10 computes it against root rotation"; the line load is per mm of width wherever the contact sits; the crown criterion has two parts (radius below 250 mm, and long enough to span the root rotation; the auditor's R ≤ 60 mm for 5° is quoted as his). Test-plan step 4: the modified variant is now a retainer on which the limb cannot reach an end blend (crown spanning the root rotation, geometry from STR-08 and STR-10, or a liner); "crowned below R 250" is stated not to be a modification. Corrected request to CAD: `CAD-1796089936`. |
| 2 | Limb frame fitted badly: 14.90°, 5.10 mm, 0.48, 0.52, 4.14, "about 1 mm" | Fixed. Frame from the four flat-face segments of the limb slice: axis 15.000° (all four 15.000), thickness 5.000 mm, twin clamp point 0.002 mm from the mid-plane. Regenerated: retainer apex overlap 0.34 (highest slice point) to 0.35 (fitted apex); cushion overlap 0.50; screw 0.50 mm from the tension face; opening 4.15 to 4.16; squeeze 0.84 to 0.85 (auditor: 0.35, 0.50, 0.50, 4.15, 0.85). RearLimbHolder flat s −56.3 to about −43. The old numbers are gone from the doc except in the sentence that withdraws them. Figure regenerated. Items 3 and 4 of `CAD-1796083096` are withdrawn in `CAD-1796089936`. |
| 3 | Material B: 14 of 17 coupons | Fixed by adding the rows, read from the page images (pdf pp.151–152): 111B (387 MPa, 2 %, 7 cycles), 129B (154 MPa, 0.76 %, 4.0e7, run-out), 133B (152 MPa, 0.70 %, 37 906 456, run-out). B becomes ε(1e5) 1.24 %, ε(1e6) 0.98 %, N at 1.0 % 8.5e5, N at 1.2 % 1.4e5, scatter ×4.7 (was 1.21 / 0.90 / 4.7e5 / 1.1e5 / ×3.5; auditor: same new values). Headline unchanged; the 11-row sensitivity median stays 0.79 %. Two dependent sentences follow: "A, B 0.86 to 0.98 %" and the unidirectional scatter "×3.3 to 4.7 (3.4 for L)", so the factor 10 is "one and a half to two standard deviations". |
| 4 | "Fix #16 addresses the wrong face" too strong | Reworded as the audit says: the TPU clause concerns the cushion on the tension face; the first clause (edge radius or crowned face) is partly in the CAD already (crown, R 1 blends against the 2 to 3 mm asked); whether R 1 and R 100 are enough is the open question. Same wording in the CAD request. |

Audits STR-05.1 and STR-05.2: answered in the previous versions; audit 3 rechecked each as fixed.

### Noticed and filed
- **Steel screw near the tension face.** M3x6 that holds the cushion sits in a hole open to the limb, 0.50 mm from the limb's tension face at the peak-strain section, while the cushion overlaps the limb by 0.50 mm nominal and is listed for creep (fix #17). Request to CAD.
- **Fix #16 and the retainer.** Its TPU clause is about the cushion, which is on the tension face; the metal contact under draw load is the retainer's crowned face on the compression face, where the fix's first clause is partly met already. Whether R 1 blends and the R 100 crown are enough is open. Request to CAD.
- **The twin's root is not the CAD's root.** draw_force clamps rigidly at s = 0; the CAD has a two-support root with the outer support at s 10–21 mm. Hand estimate: free span down to 161 mm instead of 182 (if the limb leaves the retainer at its front blend), offset by a root rotation of 4.2 to 5.5° (equivalent to +20 to +26 mm). Net stiffness about unchanged on this estimate; peak-strain section 10–21 mm further out. Request to STR (`STR-1796083103`): two-support root as an alternative preset. Not done here.
- Nominal squeeze of the limb between retainer and cushion is 0.85 mm (opening 4.15 mm). In the CAD request.
- Out of scope, from audit 3: `TopCylLimbRetainer-2` duplicates `BottomCylLimbRetainer-1` at the lower left limb (8.53 g, assumed). The supervisor has put it on CAD-09; not repeated in my request.
- Updated numbers to CORE for CORE-02 (`CORE-1796083100`). No limit was changed.
- Open request to this lane from CORE (`STR-1796081892`, draw_force stops 1.8 mm short of the rear stop) is not part of STR-05 and is untouched.

## Acceptance
- strain-life data for pultruded E-glass in bending, with sources: **PASS in normalised form, FAIL in absolute strain** (unchanged; auditor 2 agreed with this description). Two bending-fatigue sources on pultruded glass with numbers (Liao 1999, Barcikowski 2021), as fraction of static flexural strength against cycles; an absolute strain needs the strip's flexural failure strain, tabulated for 2.0 / 2.5 / 3.0 %. Axial strain-life data: SAND97-3002 raw rows for five pultruded and three unidirectional materials, AIAA 2012 Table 7(a). Command: `python docs/strings/fatigue_calc.py`
- a strain limit for 1e5 cycles with its uncertainty: **PASS for the free span, FAIL at the root.** 0.77 % (0.40–1.23 %). No knock-down for the root support exists in what could be reached; the alternatives are below and the test that closes it is in the doc. Same command; root geometry: `python docs/strings/fatigue_clamp_zone.py`. Where the limb bears on the retainer face is not determined (STR-10).
- provenance: assumed (literature), not simulated: **PASS.** Material numbers `assumed (literature)`; `--twin` block `simulated`; root geometry labelled nominal CAD geometry; reactions `assumed`. Nothing is called measured or validated.

## Assumptions
- PX2 strips are not matched by any literature row in architecture and modulus together. Resin, V_f and architecture of the strips are unknown (assumed range).
- Headline = median over nine materials (decision logged). Other selections give 0.71 to 0.79 %.
- Static flexural failure strain of the strips 2.0 to 2.5 % for the bending-basis range (assumed; measurable in an hour).
- Factor 10 on life, borrowed from SAND2002's Miner-sum-0.1 recommendation (assumed; Claude's judgement; not a statistical bound).
- EE series: straight-line interpolation in (log N, strain) between stress-level means. EE itself: strain = stress / 31.4 GPa mean modulus (initial strain recorded on one coupon per level). EEB at 1e6 extrapolated 0.4 decade; EE and EEAP at 1.2 % extrapolated.
- L, A, B: least-squares line of log N on measured initial strain, all coupons with a recorded strain (12, 11, 17), run-outs counted as failures. L at 1e6 extrapolated 0.35 decade.
- Liao 1999 lives read from a figure; my ±0.15 decade is not confirmed by the auditor.
- Compressive strain = stress / mean static modulus for the R = 10 and R = −1 rows.
- Root statics: reaction = simulated peak moment per limb / distance between the supports, 60 to 78 mm; the TPU carries nothing under draw load; E 35 GPa. Root rotation M·a/(3EI) for a strip 20 × 5 mm.
- Root geometry is the CAD's display tessellation in the saved Load pose, lower left limb, one slice at mid-width (z 4.3) plus whole-part extents. Three facets across the retainer face: crown radius ±20 mm. The CAD limb is 25 mm wide; the build is 20 mm.

## Alternatives considered
| Limit basis | ε for 1e5 | Pick |
|---|---|---|
| Mean curve, five pultruded blade skins, raw coupons | 0.59–0.96 % | no: no margin on life |
| Factor 10, nine axial rows, median | 0.77 % (0.49–1.23) | **yes, central value** |
| Factor 10, five pultruded rows, median | 0.71 % (0.49–0.80) | reported next to it; not the headline because none of the five is a unidirectional strip either, and one (EE) carries a coupon caveat |
| Factor 10, bending basis, Liao, ε_f 2.0–2.5 % | 0.78–0.98 % | supports the central value |
| Factor 10, bending basis, Barcikowski, ε_f 2.0–2.5 % | 0.40–0.50 % | sets the lower end of the range (round over-wrapped bar, 40 % stiffness-drop criterion, implausible modulus) |
| Factor 10, epoxy or vinyl-ester aligned strand | 1.20–1.23 % | labelled alternative, conditional on a mat-free UD architecture, the resin and a coupon in the real root stack |
| Any of the above with a root-support knock-down | not available | open: needs the contact position (STR-10), the retainer geometry (STR-08) and the root-stack coupon test |

## What I did not do or check
- No knock-down for the root support: none found. The Schulte/Friedrich fretting papers were read only as quoted by Baschnagel 2018. US 4,519,590 was reported by a search pass and not read in full.
- Root geometry: one limb of four, one slice; the upper limbs and the right side were not sliced (the whole-part extents of the upper-left parts match). The retainer-to-limb overlap is measured against the straight limb face; the CAD draws the limb already curved there. The true crown and blend dimensions were not read from the sketch (CAD-09 does). Where the limb bears on the crown under load was not computed. The 20 mm limb's position across the 22.5 mm retainer is not in the CAD. Mates and screw torques were not read. No SolidWorks session was used.
- The two-support root was not simulated; the 161 mm / 4.2–5.5° / 20–26 mm figures are hand estimates.
- Failure locations of the EE coupons (tab or gauge) are not in the source; the row may be pessimistic.
- Other [S97] materials (triax and ±45° laminates) were not evaluated: not unidirectional, not pultruded.
- Alajarmeh 2023, Abd Allah et al. 1996/1997, Salvia 1997, Newaz 1985 full text, Shih & Ebert 1987: not obtained. Nothing from them is used.
- Liao 1999: no flexural modulus, so no absolute strain; wet results mentioned, not used.
- No 95/95 statistics. Interaction of time held cocked with cycling: not quantified.
- Reversed-strain amplitude from ringing and dry fire: needs BAL (request from the first pass).
- Convergence of the twin's strain with the elastica step: not rerun here.
- The architecture, resin, flexural failure strain and compressive strain of Gabriel's strips: not identified. This is worth more than further reading.

## For the next lane
- STR-01..04 and the string_opt map: design to 1.0 % as the North Star default, and report every candidate's margin against **0.77 %** (and 0.71 %) as well. A candidate above 1.0 % may be shown only as "1.2 %, mat-free UD epoxy/vinyl-ester strips assumed, root untested (STR-05)".
- Report the strain at the root and the length of limb above 0.9 of the peak for each candidate, and the moment per limb: the root reaction is that moment over 60–78 mm.
- draw_force: see request `STR-1796083103` (two-support root).
- CAD / STR-08: the limb's root radius of curvature at 1.0 % is 250 mm. The retainer as drawn (about R 100) is already below it; the second condition is that the crown spans the root rotation (hand estimate 4.2 to 5.5° at full draw, assumed; the as-drawn crown turns 2.6° each side of its apex before the R 1 blend).
- STR-10: the contact position on the retainer face against root rotation is yours; STR-05 does not determine it.
- `python docs/strings/fatigue_clamp_zone.py --png <file>` redraws the root slice from any later export if `EXP` is pointed at it.

## Session note
- `python -m pytest -q -p no:cacheprovider`, full suite once, on the rework-3 commit: exit code 0, 130 pass marks to 100 %, no failure mark, one deprecation warning. The log prints no pass-count line, so the count is the dots (log: `C:\PX2workun\STR.scratch\pytest_r3.log`). The branch adds no test; none is needed for a literature study.
- A shell heredoc holding the doc patch failed once more in the Bash tool (unexpected EOF); the patch was written to a file instead.
- My first patch wrote `docs/strings/fatigue.md` with LF line endings; restored to CRLF as in the previous commit before committing, so the diff holds only the edits.
- No package installed. No sweep or study run; one pytest at a time.
