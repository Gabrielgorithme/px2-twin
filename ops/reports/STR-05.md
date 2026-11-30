# STR-05 Limb fatigue: how far past 1.0 % is defensible
Branch task/STR-05, 6 commits on top of origin/main (incl. one merge of origin/main), 2026-11-30.

## Result
`docs/strings/fatigue.md` (study with sources) and `docs/strings/fatigue_calc.py` (reproduces every number; `--twin` adds the simulated demand).

| Quantity | Value | Label |
|---|---|---|
| Mean ε at 1e5, R=0.1, pultruded VE/UP E-glass (SAND97 EE series, 8 estimates) | 0.88–1.10 %, median 0.97 % | assumed (literature) |
| Mean ε at 1e5, aligned-strand UD, EP / VE / UP (AIAA 2012) | 1.42 / 1.51 / 1.05 % | assumed (literature) |
| **Limit for 1e5 cycles, factor 10 on life (Miner 0.1, SAND2002)** | **0.80 %, range 0.70–1.23 %** | assumed (literature) |
| Life at 1.0 %, VE/UP pultruded | 1.9e4–2.9e5 | assumed (literature) |
| Life at 1.2 %, VE/UP pultruded / AS epoxy | 1.4e3–3.5e4 / 1.0e6 | assumed (literature) |
| Demand, frozen_2026_11_29: brace → full draw | 0.135 → 1.000 %, R = 0.135 | simulated |

Headline: nothing above 1.0 % is defensible for 1e5 cycles on present evidence. 1.0 % is itself on the mean 1e5 curve for polyester or vinyl-ester pultrusions. The labelled alternative is **1.2 %, valid only if the strips are epoxy-matrix** (supplier datasheet) or after a coupon test (jig given in the doc). The uncertainty band is set by the unknown resin and architecture of the strips.

Noticed and filed:
- The 1.0 % default is not conservative for VE/UP strips. Filed as a request to CORE for CORE-02; no limit was changed.
- Reversed-strain fatigue from post-shot ringing and dry fire needs an amplitude from BAL (request filed).
- Strip compressive static strain ≤ 1.6 % would make the compression face govern at the same level as tension. Strips should be screened.
- The twin's strain is bending only. Axial strain from the beam-column load is 0.0096 %, negligible.

## Acceptance
- strain-life data for pultruded E-glass in bending, with sources: **PASS, with caveat.** Pultruded E-glass strain-life data (SAND97-3002 p.116; AIAA 2012 Tab.7(a); SAND2002 §7) are tabulated in the doc and the calculator. The data are axial tension/compression coupons applied to the bending surface strain. No flexural strain-life source was obtained (two attempted fetches failed). This is stated in the doc, and no bending credit is taken (conservative). Command: `python docs/strings/fatigue_calc.py`
- a strain limit for 1e5 cycles with its uncertainty: **PASS.** 0.80 % (0.70–1.23 %) with a factor 10 on life; mean-curve 0.88–1.51 %. Same command.
- provenance: assumed (literature), not simulated: **PASS.** Every material number is labelled assumed. Only the twin demand (`--twin`) is labelled simulated.

## Assumptions
- PX2 strips behave like the SAND97 EE pultruded blade material or the AIAA 2012 aligned-strand laminates. Resin, V_f and architecture of Gabriel's strips are unknown (assumed).
- Axial coupon data apply to the bending surface strain, with no gradient or size credit (assumed, conservative).
- Factor 10 on life, from SAND2002's Miner-sum-0.1 recommendation (assumed; Claude's choice).
- Linear (S/S0 = 1 − b log N) and power-law fits are used as published. The linear fit is evaluated with two anchors, the 10⁶ strain and the static strain, and both are kept.
- E 35 GPa is used only to back out the limb width (18.4 mm) for the 0.0096 % axial strain. That strain is independent of E.

## Alternatives considered
| Limit basis | ε for 1e5 | Pick |
|---|---|---|
| Mean curve, VE/UP pultruded | 0.88–1.10 % | no: no margin on life |
| Factor 10 on life, all 11 rows | 0.80 % (0.70–1.23) | **yes, default** |
| Factor 10 on life, epoxy strips only | 1.20 % | alternative, conditional on the datasheet |

## What I did not do or check
- No flexural fatigue data. The Alajarmeh et al. 2023 paper (UD pultruded, V_f 65 %) was not obtained (HTTP 405); it should be read next.
- No 95/95 scatter statistics: the sources give mean curves.
- Interaction of time held cocked (−4 %/decade of strength) with cycling is not quantified.
- Reversed-strain amplitude from ringing and dry fire was not computed (BAL).
- The resin of Gabriel's strips was not identified.

## For the next lane
- STR-01..04 and the string_opt map: use 1.0 % as the default. A >1.0 % alternative may use 1.2 % only if labelled "epoxy strips assumed (STR-05)".
- `px2_twin/sims/string_opt/__init__.py` (a one-line package docstring, left by an earlier session for the string_opt map) is committed on this branch so the clone is clean for submit. It holds no code and is not part of STR-05.
- The old wip note was moved to `ops/reports/_archive/`.

## Session note (final session)
- `origin/main` merged cleanly into the branch. `python -m pytest -q` passes (exit 0). The full suite took more than 10 min on WINDER: latch_contact tests take 108 s and 91 s each. Recorded with `event info`.
