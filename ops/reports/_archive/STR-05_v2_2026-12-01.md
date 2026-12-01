# STR-05 Limb fatigue: how far past 1.0 % is defensible
Branch task/STR-05, rework after audit STR-05.1, 2026-12-01. First version of this report: `ops/reports/_archive/STR-05_v1_2026-11-30.md`.

## Result
`docs/strings/fatigue.md` (study, rewritten) and `docs/strings/fatigue_calc.py` (reproduces every number; `--twin` adds the simulated demand and the moment profile). First version of the study: `docs/strings/_archive/fatigue_v1_2026-11-30.md`.

| Quantity | Value | Label |
|---|---|---|
| **Limit for 1e5 cycles, free span, factor 10 on life** | **0.80 %, range 0.40 to 1.23 %** | assumed (literature) |
| Same at the clamp edge, where the peak strain is | not quantified; lower by an unknown amount. The free-span value is an upper bound | open unknown, governs |
| Mean life at 1.0 %, pultruded [M/±45/0] UP/VE blade skins, raw coupons | 8.0e3 to 7.0e4 cycles | assumed (literature) |
| Mean life at 1.0 %, aligned-strand UD, EP / VE / UP | 1.3e7 / 1.1e7 / 1.5e5 cycles | assumed (literature) |
| Bending fatigue strength at 1e5, fraction of static flexural strength | 0.34 (Barcikowski 2021) and 0.47 (Liao 1999) | assumed (literature) |
| Same at 1e6 | 0.20 and 0.39 | assumed (literature) |
| Axial tension coupons, fraction of static strain at 1e5 / 1e6 | 0.44–0.51 / 0.37–0.42 | assumed (literature) |
| Demand, frozen_2026_11_29 | 0.135 → 1.000 %, R 0.135; peak at s = 0 (clamp edge); 45 mm (25 %) of the free length above 0.90 of the peak | simulated |

Headline: nothing above 1.0 % is defensible for 1e5 cycles, and 1.0 % is not either. The central value did not move (0.80 %); the lower end of the range fell from 0.70 to 0.40 % because of the bending data, and the whole limit is now stated as a free-span upper bound because the peak is at the clamp. The labelled alternative is 1.2 %, free span, only for epoxy or vinyl-ester UD strips, and only after a clamped coupon survives.

### Answers to audit STR-05.1

| # | Finding | Answer |
|---|---|---|
| 1 | Peak is at the clamp edge; clamp never mentioned; jig had no clamp | Fixed. New section "Where the peak strain is" with the moment profile (reproduces the auditor's 1.00 / 0.97 / 0.93 / 0.87 / 0.80 / 0.71). The "one station" argument is withdrawn. A search for a clamp knock-down found none for glass in bending; the only number is second-hand, for carbon/epoxy fretting ("up to three orders of magnitude" in life), and is not converted. The limit is stated as free span only and as an upper bound at the clamp. The jig is now a clamped cantilever with a replica of the holder edge, bare against fix #16. |
| 2 | No bending data; "conservative" unproven | Fixed in part. Liao 1999 (S-N points read from Fig. 12) and Barcikowski 2021 are in, as fractions of static flexural strength, next to the axial fractions. "Conservative" is withdrawn: bending is no better than axial tension and one dataset is clearly worse. The compression face is treated with the raw R = 10 rows: it governs at the same level as tension when the static compressive strain is about 1.5 %. Newaz 1985: abstract only, no numbers. Alajarmeh 2023, the two pultruded-rod papers and Salvia 1997 could not be reached (403 / 405 / login walls). |
| 3 | EE series misdescribed; rows double-counted | Fixed. Layups, shares and V_f from the source are in the table; "closest match" is gone; the aligned-strand rows carry V_f 64–68 % and implied moduli 47–50 GPa; the trend argument that contradicted the dataset is withdrawn. Headline uses one row per material: seven rows, median 0.79 %. |
| 4 | Lives at 1.0 and 1.2 % longer than the coupons | Fixed. All four EE materials are evaluated from the raw coupon rows (read from the page images, pdf pp.157–158), with the fit shown next to them. EEAP: ε(1e5) 0.89 % (auditor: about 0.89). Scatter is given per level (max/min life 1.3 to 3.4). |

Noticed and filed:
- Fix #16 (clamp-edge fretting) is listed as Medium. With the peak strain at that edge it governs limb life. Request to CAD.
- Updated numbers sent to CORE for CORE-02 (the earlier request quoted 0.88–1.10 % and 0.70–1.23 %). No limit was changed.
- The p.116 summary table of SAND97-3002 swaps the V_f of EEAP and EEAV relative to its own appendix. Appendix values used.

## Acceptance
- strain-life data for pultruded E-glass in bending, with sources: **PASS in normalised form, FAIL in absolute strain.** Two bending-fatigue sources on pultruded glass are tabulated with numbers (Liao 1999, vinyl ester; Barcikowski 2021, epoxy), as fraction of static flexural strength against cycles. Neither gives a usable modulus, so an absolute strain needs the strip's static flexural failure strain, which is unknown; the table gives the limit for 2.0 / 2.5 / 3.0 %. Three further bending sources are named and were not reachable. Axial strain-life data: SAND97-3002 raw rows, AIAA 2012 Table 7(a). Command: `python docs/strings/fatigue_calc.py`
- a strain limit for 1e5 cycles with its uncertainty: **PASS for the free span, FAIL at the clamp edge.** 0.80 % (0.40–1.23 %). No knock-down for the clamp edge exists in what could be reached; alternatives are below. Same command.
- provenance: assumed (literature), not simulated: **PASS.** Every material number is labelled assumed; only the `--twin` block is simulated.

## Assumptions
- PX2 strips lie between the SAND97 EE blade skins (27–29 GPa, mat and ±45°) and the AIAA 2012 aligned-strand laminates (47–50 GPa, V_f 64–68 %). Resin, V_f and architecture of the strips are unknown (assumed).
- Static flexural failure strain of the strips 2.0 to 2.5 % for the bending-basis range (assumed; measurable in an hour).
- Factor 10 on life, borrowed from SAND2002's Miner-sum-0.1 recommendation for spectrum loading (assumed; Claude's judgement, not a derivation).
- Straight-line interpolation in (log N, strain) between stress-level means of two or three coupons (assumed). EEB at 1e6 is extrapolated 0.4 decade; EEAP at 1.2 % is extrapolated by 0.003 % strain.
- Liao 1999 lives read from a figure, about ±0.15 decade (assumed).
- Compressive strain = stress / mean static modulus for the R = 10 and R = −1 rows (the source records no strain there).
- E 35 GPa is used only to back out the limb width for the 0.0096 % axial strain.

## Alternatives considered
| Limit basis | ε for 1e5 | Pick |
|---|---|---|
| Mean curve, EE blade skins, raw coupons | 0.81–0.96 % | no: no margin on life |
| Factor 10, seven axial rows, median | 0.79 % (0.69–1.23) | **yes, central value**, rounded to 0.80 |
| Factor 10, bending basis, Liao, ε_f 2.0–2.5 % | 0.78–0.98 % | supports the central value |
| Factor 10, bending basis, Barcikowski, ε_f 2.0–2.5 % | 0.40–0.50 % | sets the lower end of the range; not the central value (round over-wrapped bar, 40 % stiffness-drop criterion, implausible modulus) |
| Factor 10, epoxy or vinyl-ester aligned strand | 1.20–1.23 % | labelled alternative, conditional on resin identification and a clamped coupon |
| Any of the above with a clamp knock-down | not available | open: needs fix #16 and the clamped-cantilever test |

## What I did not do or check
- No clamp-edge knock-down: none found for glass in bending. The Schulte/Friedrich fretting papers were read only as quoted by Baschnagel 2018. US 4,519,590 was reported by a search pass and not read in full by me.
- Alajarmeh 2023, Abd Allah et al. 1996/1997, Salvia 1997, Newaz 1985 full text, Shih & Ebert 1987: not obtained. Nothing from them is used.
- Liao 1999: no flexural modulus in the text, so no absolute strain; the wet-environment results are mentioned, not used.
- No 95/95 statistics: two or three coupons per level.
- Interaction of time held cocked with cycling: not quantified.
- Reversed-strain amplitude from ringing and dry fire: needs BAL (request filed in the first pass).
- Convergence of the twin's strain with the elastica step: not rerun here (draw_force is not this task's work).
- The resin, flexural failure strain and compressive strain of Gabriel's strips: not identified. This is worth more than further reading.

## For the next lane
- STR-01..04 and the string_opt map: design to 1.0 % as the North Star default, and report every candidate's margin against **0.80 %** as well. A candidate above 1.0 % may be shown only as "1.2 %, epoxy/vinyl-ester UD strips assumed, clamp untested (STR-05)".
- Report the strain at the clamp edge and the length of limb above 0.9 of the peak for each candidate: moving the cable anchors (fix #36) changes the limb from column toward bending and will change this profile.
- CAD: the root radius of curvature at 1.0 % is 250 mm; a crowned clamp face needs a smaller radius than that to keep the limb off the edge.
- `python docs/strings/fatigue_calc.py --twin` prints the moment profile for the target build.

## Session note
- `python -m pytest -q` on the rework commit: exit code 0, progress reaches 100 % with no failure marks (the log prints no pass-count line, so only the exit code is reported). The branch adds no test; none is needed for a literature study.
- Three fetch routes were refused (Wiley 403, USQ repository human-verification wall, ScienceDirect 403). Not worked around.
