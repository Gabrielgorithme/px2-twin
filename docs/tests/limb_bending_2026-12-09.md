# Limb bending tests (Gabriel, 2026-12-09): measured

Gabriel ran these himself and analysed them with a separate agent from the coordinator's brief
(`OneDrive\PX2\Tests\BRIEF_limb_bending_analysis.md`). The result block below is as he returned it. Values are
`measured`, or `derived` from measured data, as marked.

```
LIMB BENDING RESULTS (Gabriel's tests, 2026-12-09)
specimens: 2 uncut limb blanks (>410 mm long), 25 x 5 and 30 x 5 mm full-radius stadium (measured), I used 239.0 / 291.1 mm^4 (derived from measured section)
tests: cantilever lab clamp L=400 read 395, 0-300 g (25 mm, 4 pts) and 0-400 g (30 mm, 5 pts), 1 run each; hand 3-pt span 400, 100-700 g, 7 pts, 1 run (25 mm); Instron 4484 3-pt span 410 (confirmed), 10 mm/min, 0-403 N, 12 316 pts, 1 run (25 mm), stopped at 102.6 mm without full fracture
E_flex: mean 34.0 GPa (Instron 35.5, hand 32.4), range 32.4..35.5 GPa, method linear slope fit on Instron 3-pt (5-50 N, R^2 0.9995) and hand 3-pt (100-600 g); Instron preferred; corrections applied: none >2 % (shear <0.2 %, large deflection <1 % in fit window, dial offset 0.09 %); cantilevers rejected (lab clamp rotation = 38-44 % of deflection; 30 mm limb lower bound 27.7 GPa only)
E vs twin: closer to 35; recommended twin value 35 GPa (+/- 2 GPa)
hysteresis / permanent set: not measured (no unloading data in any test)
failure (if any): first damage load 260 N (measured), stress 279 MPa (derived, sigma = M c/I, stadium I), strain 0.78 % (derived, 0.75-0.79 % by three methods), mode tension-face layer detached at/near mid-span, curve linear before, curved after; specimen then carried 403 N / ~1.6 % strain without fracture; ratio first damage to 0.77 % design limit = 1.0
concerns: first damage strain (0.78 %) equals the 0.77 % full-draw limit and is below the 0.81 % cocking peak -> margin ~1.0 vs normal 2-3x; if the detached layer is structural (not a thin resin/gelcoat skin), the fatigue-based limit derived the same way would be ~0.35-0.4 %; single specimen only; permanent set after the test unknown; 30 mm (twin) section has no valid E (only 25 mm limb tested in 3-pt)
data quality: linear fits R^2 0.9995-0.99998; hand 3-pt 700 g point outlier (step 0.10 vs 0.16-0.18 mm, excluded); hand vs Instron E differ 9 %, attributed to hand dial resolution (~6 % per step); Instron curve rides up to 20 % above frictionless large-deflection model after damage (support friction); one run per test, no repeats
```

## What the coordinator took from it (12-09)
- **Modulus:** E 35 GPa (±2) is confirmed on the 25 mm blank. It is the twin's nominal value already: performance and
  energy are quoted at E 35 (STR-MODEL). E 40 stays as the heavier, conservative load case for the parts' FE.
  The 30 mm section (the twin's) has no valid E measurement yet.
- **First damage at 0.78 % is open and goes to Gabriel** (DESIGN_LOCK section 0: the 0.77 % limit is his). It equals
  the 0.77 % full-draw limit and is below the 0.81 % cocking peak. What it means depends on the detached layer:
  - **a thin surface skin** (resin-rich layer, surface veil or mat): the structural fibres carried the load past it to
    1.6 % strain without fracture. The limit stands, with the skin noted.
  - **structural:** a limit derived the same way would be about 0.35–0.4 %. That changes the whole limb, string and cam
    design, and the twin will report the margin.
- **Decided by Gabriel, 12-09:** "Damage is fine let's keep 0.77". The 0.77 % full-draw limit stays, and the first
  damage at 0.78 % is accepted.
- **Not yet known:** repeats, the 30 mm section, unloading and permanent set, and fatigue.
