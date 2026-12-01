# STR-05 Limb fatigue: how far past 1.0 % is defensible
Branch task/STR-05, second rework (after audits STR-05.1 and STR-05.2), 2026-12-01. Earlier versions of this report: `ops/reports/_archive/STR-05_v1_2026-11-30.md`, `STR-05_v2_2026-12-01.md`.

## Result
- `docs/strings/fatigue.md`: the study, rewritten.
- `docs/strings/fatigue_calc.py`: reproduces every literature and twin number (`--twin` adds the simulated demand, moment profile, moment per limb).
- `docs/strings/fatigue_clamp_zone.py` and `.png` (new): what the CAD export has at the limb root.
- Earlier versions of the study: `docs/strings/_archive/`.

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
| Root support in the CAD | compression face on a 6061 flat, contact s 10.0–20.7 mm from the twin clamp point, corner radii about 0.4 mm; TPU 95A cushion on the tension face; steel M3 screw 0.52 mm from the tension face | nominal CAD geometry (export 2026-11-30_v1) |
| Root reactions | 343 to 446 N per limb on each support at E 35 GPa (×0.86 at 30, ×1.14 at 40); 15 to 22 N/mm on the retainer corner | assumed (hand statics on the simulated moment) |

Headline: nothing above 1.0 % is defensible for 1e5 cycles, and 1.0 % is not either. The central value moved from 0.80 to 0.77 % (it was a rounded-up 0.79; the missing material and the UD laminate L pull it down slightly). The axial lower end moved from 0.69 to 0.49 %. The labelled alternative is 1.2 %, free span, only for strips shown to be mat-free unidirectional rovings in epoxy or vinyl ester, and only after a coupon survives in the real root stack. Resin identification alone no longer opens it.

### Answers to audit STR-05.2

| # | Finding | Answer |
|---|---|---|
| 1 | Fifth pultruded material (EE, epoxy, V_f 54 %) left out and declared not to exist | Fixed. I read the 26 rows from the page image (they match the auditor's transcription) and added EE to the calculator, the material table, the raw-level table, the headline rows, the range, the lives and the fractions. ε(1e5) 0.59 %, ε(1e6) 0.49 %, N at 1.0 % 1.4e3 (auditor: same). The "only pultruded material" sentence now says five. "Neither dataset sits in PX2's modulus range" is replaced: EE (31.4 GPa) and L (35.8) do. The scatter sentence is replaced: longest/shortest life within a level is 1.1 to 3.4 except EE at 207 MPa, 12.7, and the text now says the factor 10 does **not** cover the scatter with room. The resin argument, condition (a) and step 1 of the test plan are rewritten around architecture; the doc states that resin alone decides nothing. The tabbed 13 mm coupon caveat is stated; the row is counted anyway. The median is reported as computed (0.770), with a table of what it becomes under other row selections (0.71 to 0.79). |
| 1, note | "The lane should look at L while it is in the appendix" | Done, and A and B with it (pdf pp.151–153, rows read from the page images). L: UD polyester, V_f 50 %, E 35.8 GPa, ε(1e6) 0.63 % (extrapolated 0.35 decade), N at 1.0 % 1.5e4, static compressive strain about 1.0 %. L is in the headline. A and B (V_f 30 %, 21–23 GPa; 0.86 and 0.90 %) are context and a sensitivity row. |
| 2 | Clamp called a bare aluminium edge without reading the CAD | Fixed, and it changes the picture. The CAD-01 export pack (merged since) has the meshes, so I measured the root zone directly (`fatigue_clamp_zone.py`, figure in the doc). The limb bends toward the retainer side: the **compression face bears on the 6061 CylLimbRetainer flat** (s 10.0–20.7 mm, corners about R 0.4), the RearLimbHolder flat takes the couple on the tension face at the root end, and the TPU cushion is on the **tension** face opposite the retainer. "Bare aluminium edge" is gone. The baseline jig variant is now the real stack including the cushion and its screw. The doc says what is nominal CAD geometry and what is my statics. A corrected request went to CAD (`CAD-1796083096`). |
| 3 | R = −1 coupon at 190 MPa dropped from the text | Fixed. All seven coupons are tabulated. The value is stated as 0.70 to 0.78 % with the upper end not supported (two of the four coupons at or below 0.76 % failed before 1e5). The calculator prints the same statement. |

Audit STR-05.1 findings 1 to 4 stay as answered in the previous version (auditor 2 rechecked each); finding 1's remainder is finding 2 above.

### Noticed and filed
- **Steel screw near the tension face.** M3x6 that holds the cushion sits in a hole open to the limb, 0.52 mm from the limb's tension face at the peak-strain section, while the cushion overlaps the limb by 0.48 mm nominal and is listed for creep (fix #17). Request to CAD.
- **Fix #16 addresses the wrong face.** Its "TPU overhanging 1–2 mm" is about the cushion; the metal contact under draw load is the retainer flat on the other face. Request to CAD.
- **The twin's root is not the CAD's root.** draw_force clamps rigidly at s = 0; the CAD has a two-support root with the outer support at s 10–21 mm. Hand estimate: free span 161 mm instead of 182, offset by a root rotation of 4.2 to 5.5° (equivalent to +20 to +26 mm). Net stiffness about unchanged on this estimate; peak-strain section 10–21 mm further out. Request to STR (`STR-1796083103`): two-support root as an alternative preset. Not done here.
- Nominal squeeze of the limb between retainer and cushion is about 1 mm (opening 4.14 mm). In the CAD request.
- Updated numbers to CORE for CORE-02 (`CORE-1796083100`). No limit was changed.
- Open request to this lane from CORE (`STR-1796081892`, draw_force stops 1.8 mm short of the rear stop) is not part of STR-05 and is untouched.

## Acceptance
- strain-life data for pultruded E-glass in bending, with sources: **PASS in normalised form, FAIL in absolute strain** (unchanged; auditor 2 agreed with this description). Two bending-fatigue sources on pultruded glass with numbers (Liao 1999, Barcikowski 2021), as fraction of static flexural strength against cycles; an absolute strain needs the strip's flexural failure strain, tabulated for 2.0 / 2.5 / 3.0 %. Axial strain-life data: SAND97-3002 raw rows for five pultruded and three unidirectional materials, AIAA 2012 Table 7(a). Command: `python docs/strings/fatigue_calc.py`
- a strain limit for 1e5 cycles with its uncertainty: **PASS for the free span, FAIL at the root.** 0.77 % (0.40–1.23 %). No knock-down for the root support exists in what could be reached; the alternatives are below and the test that closes it is in the doc. Same command; root geometry: `python docs/strings/fatigue_clamp_zone.py`
- provenance: assumed (literature), not simulated: **PASS.** Material numbers `assumed (literature)`; `--twin` block `simulated`; root geometry labelled nominal CAD geometry; reactions `assumed`. Nothing is called measured or validated.

## Assumptions
- PX2 strips are not matched by any literature row in architecture and modulus together. Resin, V_f and architecture of the strips are unknown (assumed range).
- Headline = median over nine materials (decision logged). Other selections give 0.71 to 0.79 %.
- Static flexural failure strain of the strips 2.0 to 2.5 % for the bending-basis range (assumed; measurable in an hour).
- Factor 10 on life, borrowed from SAND2002's Miner-sum-0.1 recommendation (assumed; Claude's judgement; not a statistical bound).
- EE series: straight-line interpolation in (log N, strain) between stress-level means. EE itself: strain = stress / 31.4 GPa mean modulus (initial strain recorded on one coupon per level). EEB at 1e6 extrapolated 0.4 decade; EE and EEAP at 1.2 % extrapolated.
- L, A, B: least-squares line of log N on measured initial strain, all coupons with a recorded strain, run-outs counted as failures. L at 1e6 extrapolated 0.35 decade.
- Liao 1999 lives read from a figure; my ±0.15 decade is not confirmed by the auditor.
- Compressive strain = stress / mean static modulus for the R = 10 and R = −1 rows.
- Root statics: reaction = simulated peak moment per limb / distance between the supports, 60 to 78 mm; the TPU carries nothing under draw load; E 35 GPa. Root rotation M·a/(3EI) for a strip 20 × 5 mm.
- Root geometry is the CAD's display tessellation in the saved Load pose, lower left limb, one slice at mid-width (z 4.3) plus whole-part extents. The CAD limb is 25 mm wide; the build is 20 mm.

## Alternatives considered
| Limit basis | ε for 1e5 | Pick |
|---|---|---|
| Mean curve, five pultruded blade skins, raw coupons | 0.59–0.96 % | no: no margin on life |
| Factor 10, nine axial rows, median | 0.77 % (0.49–1.23) | **yes, central value** |
| Factor 10, five pultruded rows, median | 0.71 % (0.49–0.80) | reported next to it; not the headline because none of the five is a unidirectional strip either, and one (EE) carries a coupon caveat |
| Factor 10, bending basis, Liao, ε_f 2.0–2.5 % | 0.78–0.98 % | supports the central value |
| Factor 10, bending basis, Barcikowski, ε_f 2.0–2.5 % | 0.40–0.50 % | sets the lower end of the range (round over-wrapped bar, 40 % stiffness-drop criterion, implausible modulus) |
| Factor 10, epoxy or vinyl-ester aligned strand | 1.20–1.23 % | labelled alternative, conditional on a mat-free UD architecture, the resin and a coupon in the real root stack |
| Any of the above with a root-support knock-down | not available | open: needs a change to the retainer face and the root-stack coupon test |

## What I did not do or check
- No knock-down for the root support: none found. The Schulte/Friedrich fretting papers were read only as quoted by Baschnagel 2018. US 4,519,590 was reported by a search pass and not read in full.
- Root geometry: one limb of four, one slice; the upper limbs and the right side were not sliced (the whole-part extents of the upper-left parts match). The retainer-to-limb overlap is measured against the straight limb face; the CAD draws the limb already curved there. The 20 mm limb's position across the 22.5 mm retainer is not in the CAD. Mates and screw torques were not read. No SolidWorks session was used.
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
- CAD: the limb's root radius of curvature at 1.0 % is 250 mm; a crowned retainer face needs a smaller radius than that.
- `python docs/strings/fatigue_clamp_zone.py --png <file>` redraws the root slice from any later export if `EXP` is pointed at it.

## Session note
- Shell heredocs containing Python f-strings failed twice in the Bash tool ("unexpected EOF"); worked around by writing scripts to files. No other tool trouble.
- No package installed.
- `python -m pytest -q` on the rework commit: exit code 0, progress reaches 100 % with one deprecation warning and no failure marks (the log prints no pass-count line, so only the exit code is reported). The run took more than ten minutes on WINDER, which is slow; logged as an event. The branch adds no test; none is needed for a literature study.
