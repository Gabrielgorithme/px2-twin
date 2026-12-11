# Launch efficiency: why the twin is at 0.85 and the published mid at 0.54, and which fits PX2

2026-12-10. Read-only investigation. No repo file was changed and no sim or test was run. The new numbers come from small
scratch scripts on the repo's own data. Those scripts are in
a coordinator scratch folder (not kept) (`est.py`, `est2.py`). Labels:
`simulated` (a twin run already in the repo), `estimated` (my scratch arithmetic on repo inputs), `assumed` (a judgment
or a literature or advertised figure), `published` (a third party's measurement). Nothing here is measured on PX2.

## Summary (numbers first)

1. **The two figures belong to an older bow than the one you would build.** Both 0.850 (BAL-11) and the 0.35 / 0.54 / 0.86
   evidence band were worked out for the frozen preset: 517 N, 19.57 J, EA 300 kN, and a 154 gr bolt at 1.32 gr per lbf.
   The current build is `p2_sized`: 30 × 5 limbs, cam D, 315 N at the latch, 14.39 J, EA 222.5 kN. It is a different
   bow.
2. **The twin on `p2_sized`, 154 gr:**
   - **0.814** in the model the 11 J floor check reads: BAL-03, string mass lumped at the nock, no BAL-11 losses.
     That is 11.72 J (`simulated`).
   - **About 0.78 (11.3 J)** once BAL-11's four losses are added. I scaled them from BAL-04's runs on the pick; nobody
     has run them on `p2_sized` (`estimated`).
   - At the soft end of the cord's EA band (158.9 kN) this becomes about 0.74 (10.7 J), which is **under the floor**.
3. **The published mid on `p2_sized`.** The 154 gr bolt is now 2.16 gr/lbf, not 1.32. By BAL-06's own rule, that ratio
   gets the band **0.55 / 0.70 / 0.86**, not 0.35 / 0.54 / 0.86. The 0.54 mid was also never a measurement:
   - It comes from Kooi's straight-limbed bow model, extrapolated 3.2 times past his tip-mass table.
   - The pistol rows behind it are recurve crossbows with advertised draw weights. One reviewer found a "90 lb" pistol
     drawing 35–40 lb.
   - Not one published row has a cam.
4. **Why the twin runs high.** The tips and cams can only move along the static draw-force path (one degree of freedom).
   - With a stiff string, about 70 % of the stored energy (13–14 J of 19.6 J on the frozen preset) sits in the moving
     bow at 75–80 mm of draw (`estimated`).
   - It has to be handed back to the bolt in roughly the last 1.5 ms. The twin makes that handover almost lossless.
   - The losses it leaves out each tax the handover: tip and cam motion off the static path, the full hysteresis loop
     against a measured draw curve, the string rubbing on the rail and the nut, and motion out of the plan view.
   - My estimate of their sum is **−0.065 (band −0.02 to −0.17)**.
5. **Best estimate for `p2_sized` at 154 gr: η ≈ 0.72, band 0.55–0.80, i.e. 10.4 J (7.9–11.5 J)** at the simulated
   14.39 J.
   - Three separate routes land near 0.70: term by term (0.72), BAL-06's rule at this build's ratio (0.70), and a
     compound-bow virtual-mass analogy (0.66–0.76).
   - The 11 J floor needs η ≥ 0.764 on 14.39 J, so the 154 gr floor is **more likely missed than met**. The 65 %
     placeholder (about 9.3 J) is on the cautious side of this band. 0.85 is the frozen preset's upper estimate.
     0.54 is out of date for this build.
6. **The cheapest test that settles it: weigh one 154 gr bolt and chronograph it.**
   - **47.0 m/s (154 fps) is the 11 J floor whatever the efficiency.**
   - For η itself, add a draw curve: luggage scale every 10 mm from brace to the latched position.
   - With the chronograph to ±1 % and the stored energy to ±2 %, η comes out to about ±0.02. That is enough to tell
     0.78 (the twin) from 0.70 (this estimate) from 0.54 (the old mid). Section 4 below has the details.

---

## 1. What the twin's η contains

Sources:
- `docs/ballistics/shot_dynamics.md` (BAL-03)
- `docs/ballistics/losses.md` (BAL-11; there is no `docs/handoffs/BAL-11.md`; `docs/established/` holds BAL-04 only)
- `px2_twin/sims/shot_dynamics/losses.py` module docstring
- `docs/ballistics/masses.md` (BAL-01)

**Definition.** η = bolt KE at separation divided by the **limb elastic energy above brace at the latched string x,
nut-held**. That energy is computed from draw_force's static curve at E 35 GPa (`assumed`): 19.567 J on the frozen
preset, 14.394 J on `p2_sized`. It is the elastic mid-line, with no hysteresis loop, and it is taken at the latch, not
at full draw (14.554 J). A measured loading curve would sit about (π/4)·η_loss above this mid-line.

| item | how the twin does it | numbers |
|---|---|---|
| Bow degrees of freedom | **One**: β, the string paid out by the cam. Limbs, tips, cams and cables move through draw_force's static family at β (`model.py`). In BAL-11 the tips and cams stay slaved to β | – |
| Bow kinetic energy / virtual mass | Not a lumped fraction. ½ μ(β) β̇², with μ = Σ m \|dx/dβ\|² over every BAL-01 body: free limbs at 31 stations, rigid 50 mm limb tips, tip rest (m\|v_CoM\|² + I ω²), cam (with I about the axle), cables, the string wrap | μ = 62.09 g at brace, 160.0 g at full draw. Referred to the nock (BAL-01): 0.49 g near brace, 14.41 g at 50 mm, 74.13 g at 100 mm, 160.57 g at full draw = 16.1 × the bolt. At full draw: tip rest 48 %, cam 26 %, rigid limb tip 16 %, free limbs 8 %, strings 1.8 % (frozen preset, `simulated` on `assumed` CAD masses). Physical moving mass 298 g (frozen); about 379 g on the pick (`estimated`: limbs × 1.5 for 30 mm, cam D 17.34 g), 38 × the bolt |
| Limb and cam KE at release / separation | Release from rest. At departure, 154 gr, all nominal: bow KE 0.051 J (limb 0.005, limb tip 0.008, tip rest 0.024, cam 0.014), bow PE −0.056 J | `losses.md` §4 |
| Limb modes | Craig-Bampton fixed-interface modes, clamped at the root and at the free-length end (the tip stays slaved). EI 13.38 N·m², L 182 mm, 66.17 g per side. Coupling c = Φᵀ M ψ(β); geometric stiffness from the clamp axial load 28–611 N | 652 / 1798 / 3525 / 5827 Hz. Vibration at departure 0.055 J; −0.033 J at the bolt |
| String mass | BAL-03: primary-string term lumped at the nock (0.42 g, Hickman's μL/3 at brace). BAL-11: 8 segments, 7 free particles per half; the cam-end share and the wrap go into μ. p2_pick 5.0 g/m. p2_sized 4.42 g/m primary (KE-equivalent of served 5.82 g/m and bare 2.22 g/m) and 3.11 g/m cable (`data/string_spec.json`, BCY per-strand mass `measured` by the maker's datasheet rule) | Distributed string at 5 g/m: −0.136 J (−0.007 η). String KE at departure 0.781 J. 4.42 against 5.0 g/m is worth about +0.001 η (`estimated`) |
| String and cable elasticity | T = Tp(β) + k δ + c δ̇ ≥ 0, k = EA / (Lp + (Ts/Tp)² Ls): primary and cable in series at the static cam ratio. Damper c = ζ √(2kμ), ζ 0.05 | EA 300 kN on frozen and pick; 222.5 kN (158.9–270.2) on p2_sized. Stretch left at departure 1.470 J (frozen, 154 gr) |
| Hysteresis | BAL-03 plugin: limb_loss 0 (what the twin and the floor check use). BAL-11: limb_loss = (π/4)·η(f), η(f) = 4.86e-3 + 4.92e-5·f (Jamaludin 1992, extrapolated × 24 in strain), f 30 Hz gives 0.0050. Modal damping 2ζᵢ = η(fᵢ), held at the 320 Hz value 0.0206 | −0.078 J. High case (π/2)·η(320 Hz) = 0.0324 |
| Friction | Rail μ 0.2 on the bolt's weight only (about 0.02 N). The string's normal force on the rail is not modelled. Axle: torque μ·r·\|F_pin\| against the cam's rotation relative to the tip, r 3.0 mm, μ 0.15 (band 0.05–0.30). No friction of the string on the nock, the nut claws or the cam track | Axle −0.146 J; rail −0.004 m/s |
| Nut release | Instant at t = 0. The nock (half-width 1.25) is narrower than the nut kink (3.5236), so the string runs slack for 0.909 ms and then snaps taut. 0.1075 J of string strain leaves the model at t = 0 | – |
| Separation | The bolt leaves when the string would pull it back; a re-contact is inelastic | Exit 8.19 ms, 3.76 mm past brace (BAL-03) |
| Not modelled at all | The tip leaving the static family (2 of its 3 plan-view DOF are constrained), the cam turning off its static angle, nut and sear dynamics, out-of-plane motion (limb twist, string vertical wave, bolt bounce; the stacked limbs and the two string tracks are at different z), air | – |

The resulting budget (frozen preset, 154 gr, all nominal, J of 19.567): bolt 16.634; string KE 0.781; stretch 1.470;
losses 0.526; vibration 0.055; bow KE+PE −0.005; released 0.107. **η 0.850; high-loss case 0.821** (`simulated`).
BAL-11's terms, one at a time: modes −0.002, string −0.007, axle −0.007, hysteresis −0.004.

**On `p2_sized`** (STR-MODEL, `simulated`, BAL-03 lumped, the model `bolt_energy_floor_target` reads):

| bolt | v m/s | KE J | η on 14.394 J |
|---|---|---|---|
| 154 gr | 48.47 | 11.72 | 0.814 |
| 250 gr | 39.94 | 12.92 | 0.898 |
| 400 gr | 32.36 | 13.57 | 0.943 |

BAL-04 ran BAL-11 on the pick: 49.25 m/s against BAL-03's 50.2 m/s at 154 gr, an energy ratio of 0.9625. Applied to
`p2_sized`, that gives about **0.784 (11.28 J)**, and about 10.67 J at EA 158.9 kN (`estimated`, not run).

## 2. What the published numbers measure, and whether they compare

| set (BAL-06 table) | what is actually measured | bolt ratio | comparable to PX2? |
|---|---|---|---|
| Pistol recurve crossbows: FF78000 0.34–0.41, Cobra R9 0.63, Cobra RX 0.75 | **Nothing measured.** Advertised draw weight, power stroke and speed; bolt mass sometimes a range. Stored energy assumes a linear curve (f 0.50) | 1.25–2.00 gr/lbf | Weakly. Recurve prods with no cam, so Kooi-type bows. Advertised draw weights are self-declared: a reviewer measured an NcStar pistol sold as 90 lb at **35–40 lb** (bestcrossbowsource, different model). If the FF78000's "80 lb" were really 50 lb, its η would be 0.37 × 80/50 ≈ 0.59 instead of 0.37. A pre-loaded prod (f > 0.5) pushes the other way. The low bound 0.35 rests on this row |
| SCA crossbows (Faust 2003 via Prescott) | Peak force with a bow scale, stroke with a ruler, chronograph (12 shots per bolt). Curve assumed linear | 10.5–28 gr/lbf | Measured, but the bolt is 5–13 times heavier per lbf than PX2's. Useful for the method: effective mass M 3–35 g, so η = (W/E)·m/(m+M) |
| Adam recurve sheets | Measured force-draw curves (area to 31 in) and arrow speed | 6–11 gr/lbf | Measured. Recurve, heavy arrows |
| Compound bows, 78–86 % | Stated in magazines, no method | about 5 gr/lbf | The only cam data. Winke (Outdoor Life 2007, his own calculation) puts the drop from 9 to 5.5 gpp at about 5 points of efficiency |
| Kooi 1983 model, H bow | `simulated` by the source: straight-limbed bow, no cam, Tables 3.10 and 3.11 with an inextensible string | m_a 0.019–0.31 | BAL-06's mid (0.54–0.58) extrapolates Table 3.11 to a tip mass 3.2 × its largest entry. Baugh (2011): Kooi-class elastic models beat expert-made wood bows by 11–18 % in speed at 10 gpp (183.6 against 150–164 fps), which he puts down to hysteresis. Glass limbs lose much less |
| Compound crossbows | Speed and KE are published and checked by reviewers; draw-force curves and stored energy are not | 2–2.7 gr/lbf | No usable η. I searched and found no stored-energy measurement |

**Definitions differ.**
- ASTM F1832 / Kooi: KE over the area under the measured loading curve from brace to full draw. Hysteresis falls
  inside η.
- Advertised rows: KE over nominal peak force × stroke × an assumed fill.
- The twin: KE over the mid-line elastic energy at the latch.

So on a measured PX2 curve, the twin's η reads about (π/4)·η_loss (≈ 0.005–0.016) high before anything else.

**Crossbows against hand bows.** Crossbows run lighter projectiles per lbf (pistols 1.3–2.0, compound crossbows 2–2.7,
compound bows ≥ 5 gr/lbf). They also carry string-on-rail friction, which a bow's arrow rest mostly avoids.

## 3. Reconciling the two

### 3a. The ratio mismatch (the largest single item)

| | frozen preset (BAL-06 / BAL-11) | `p2_sized` |
|---|---|---|
| peak force at the latch / full draw | 517 N | 314.9 / 317.6 N on the nut |
| stored energy for the shot | 19.57 J | 14.394 J (`simulated`, E 35 assumed) |
| power stroke, fill | 145.6 mm, 0.263 | 140.5 mm, 0.325 |
| 154 gr: gr/lbf, g/J | 1.32, 0.505 | **2.16**, 0.693 |
| BAL-06 band at that ratio | 0.35 / **0.54** / 0.86 | 0.55 / **0.70** / 0.86 |
| twin η, 154 gr | 0.850 (BAL-11), 0.869 (BAL-03) | 0.814 (BAL-03), about 0.78 (with BAL-11, `estimated`) |

Kooi's placement redone with the pick's masses gives about 0.52 (`estimated`): limbs 126.6 g per side, m_a 0.039,
m_t 0.48, elastic string. The heavier limbs cancel the gain from the lower force, so Kooi's route stays low. It is still
a cam-less model extrapolated past its table.

### 3b. Why the twin is high: the handover

I ran a stiff-string, one-DOF launch on BAL-01's m_eq(s) with a power-law curve fitted to fill 0.263 (`estimated`; the
curve shape is `assumed`). The bow's KE peaks at **14.3 J (73 % of E) at 81 mm of draw**: m_eq 44.5 g there, bolt
3.2 J. It falls to 11.4 J at 50 mm, 5.0 J at 25 mm and 0.9 J at brace. At fill 0.35: 13.1 J at 75 mm.

So about two-thirds of the stored energy goes **into the moving bow and back out to the bolt** in the last
roughly 75 mm (about 1.5 ms). The twin's 0.85 says that handover loses under 10 %. Each further 10 % lost in it costs
about 0.07 of η. The twin cannot lose much there, because the tip and cam follow the static path exactly and only
string damping, the axle and the limbs' own modes can take energy out. Kooi's tip-mass penalty, which drives the
evidence mid, is exactly the off-path motion of a concentrated tip on a flexible limb. That motion is constrained out
of the twin.

### 3c. Terms the twin lacks, sized from the repo's geometry and masses (`p2_sized`, 154 gr)

| term | Δη central (band) | label | basis |
|---|---|---|---|
| **Start: twin, BAL-03 lumped, EA 222.5** | **0.814** | simulated | STR-MODEL §1 |
| BAL-11's four terms (modes, distributed string, axle μ 0.15, hysteresis (π/4)η) | −0.031 (−0.02 to −0.06) | simulated on the pick, transferred by ratio | BAL-04: 50.2 → 49.25 m/s. Frozen high-loss case is another −0.029 |
| Hysteresis: full loop against a measured loading curve, instead of (π/4)η at 30 Hz | −0.010 (−0.004 to −0.030) | assumed | BAL-06 §4, 0.75–3.3 % full loop; Jamaludin extrapolated × 24 in strain |
| Tip leaving the static family (rocking of tip + cam on the limb pair) | −0.020 (0 to −0.05) | estimated | Scratch 2-DOF, below |
| Cam turning off its static angle | −0.005 (0 to −0.02) | estimated | Below |
| String on the rail and flight groove (normal force not modelled) | −0.010 (0 to −0.02) | assumed | 2–10 N × μ 0.1–0.2 × 140 mm = 0.03–0.28 J |
| Nut release (finite time, string sliding off the R0.5 claws) | −0.010 (0 to −0.02) | assumed | μ 0.15 × 315 N × about 3 mm ≈ 0.14 J |
| Out-of-plane motion (string vertical wave, limb twist, z offsets, bolt bounce) | −0.010 (0 to −0.03) | assumed | Modelled nowhere |
| **Missing terms, sum** | **−0.065 (−0.02 to −0.17)** | | |
| EA band 158.9 / 270.2 kN | −0.044 / +0.021 | simulated | STR-MODEL: 11.09 / 12.02 J |
| **Best estimate** | **0.72 (0.55–0.80)** | | 0.814 − 0.031 − 0.065. The low end, 0.54, needs every term at its worst at once |

Basis for the two `estimated` rows:
- **Tip.** Two-DOF model of the tip body on the two-limb cantilever: EI 13.38 N·m², L 182 mm; rigid tip 18.18 g +
  tip rest 43.89 g + cam D 17.34 g; CoM 40 mm out; J ≈ 1.7e-5 kg·m². It gives a rocking mode at **574 Hz**, the same
  time scale as the handover. A force at the axle puts only about **3 %** of its impulse into that mode, because the
  axle sits near the centre of percussion. 3 % of about 0.7·E gives −0.02.
- **Cam.** The cam-on-strings rotation mode is 950–1640 Hz (cable EA 238.3 kN, R10.62; primary 170.2 kN at a 10–27 mm
  lever arm; I 6557 g·mm²). That is faster than the handover, so the cam mostly follows its static angle.

These two rough numbers say the off-path motion that Kooi's tip-mass extrapolation charges at −0.25 does not happen at
that size in PX2's geometry. That is why I do not take the 0.52–0.58 Kooi route as the mid.

### 3d. Two cross-checks that do not use the twin

- **BAL-06's own rule at this build's ratio** (2.16 gr/lbf, the RX's 2.00): mid **0.70** (band 0.55–0.86), `assumed`.
- **Compound-bow virtual mass** (`assumed` analogy).
  - Take η 0.85 at 9 gpp and 0.80 at 5.5 gpp (Winke's 5 points), using the form η = (W/E)·m/(m+M). That gives
    M ≈ 4.4 g and W/E ≈ 0.94.
  - If M scales with physical moving mass (compound bow 400–700 g, `assumed`; PX2 pick about 379 g), PX2's M is
    2.4–4.2 g.
  - Then η = 0.94 × 9.98 / (9.98 + M) = **0.66–0.76**.
- Inverted the same way, the twin's 0.85 means M ≈ 1.8 g, the evidence mid 0.54 means 8.5 g, and 0.35 means 18.5 g
  (`estimated`).

**Conclusion.** Put both sides on the build being made and most of the gap disappears:
- The twin with BAL-11 (≈ 0.78) sits about 0.08 above the re-based mid (0.70), about 1.2 J.
- The missing terms account for about 0.065 of that.
- BAL-11's "6.1 J unexplained" compared a frozen-preset model with a mid set for a bolt ratio PX2 no longer has.

**At 250 gr** (rough): twin 0.898 lumped, about 0.86 with BAL-11. The missing terms are smaller because less energy
passes through the bow (central about −0.05). Estimate **about 0.80 (0.70–0.86), 11.5 J (10.1–12.4 J)** at 14.394 J.

## 4. The cheapest home measurement

**Step 1, which settles the floor by itself.**
- Weigh one 154 gr bolt on a 0.01 g jewellery scale (0.1 %).
- Chronograph 5–10 shots, 1–2 m from the muzzle, and take the mean. Typical consumer chronographs claim about ±1 %
  (`assumed`).
- The floor is ½ m v² ≥ 11 J, so **v ≥ 46.95 m/s (154.0 fps) at 9.979 g**, scaled by √(9.979 / m) for the weighed
  mass. That holds whatever the efficiency and the stored energy.
- Expected at the simulated 14.394 J: the twin 48.5 m/s (159 fps); with BAL-11 47.6 (156); this estimate 45.5 (149);
  the 65 % placeholder 43.3 (142); the old 0.54 mid 39.5 (130).

**Step 2: η, with stored energy measured.**
- Pull the string with a luggage scale through a fixture **as wide as the nut** (about 6.6 mm round). A thin hook
  changes the kink: on the twin, the nut and the sliders differ by 10 % in force and the kink choice moves the energy
  0.8 %.
- Pull along the rail. Read every 10 mm from brace to **the latched string position**, not the rear stop: about 15
  points.
- Integrate with the trapezoid rule. On this curve shape the 10 mm step reads high by only 0.27 % (`estimated`).
- Accuracy that matters:
  - **Force ±1–2 %.** Check the scale against a known mass, e.g. 10 L of water.
  - **Position ±0.5 mm, above all at the latch.** At 315 N, 0.5 mm is 1.1 % of E. Brace position hardly matters
    (about 30 N there).
- Then η = ½ m v² / E_meas, ±3 % relative (about ±0.02).
- Read the result against these bands:
  - **≥ 0.76:** the twin with BAL-11 holds.
  - **0.66–0.76:** the missing terms are about the size estimated here.
  - **< 0.62:** a large dynamic loss is missing, of the off-path tip and limb kind. The shot model then needs the 3-DOF
    tip that BAL-11 §8 asked for.
- The measured E also replaces the `assumed` limb E 35 GPa.

**Worth adding in the same session (each is cheap):**
- **Let-down curve.** The same points read on the way back. The loop area is PX2's own hysteresis plus static friction,
  replacing the extrapolated Jamaludin figure.
- **A second bolt** (250 or 400 gr). Prescott's two-bolt method splits mass-dependent losses (effective mass M) from
  mass-independent ones (W/E).
- **String EA pull test.** About 1 m of cord, 50–500 N, length change by caliper (±0.05 mm in about 3 mm, ±2 %). It
  only matters for attributing a gap to the string rather than the losses.

## Sources

Repo:
- `docs/ballistics/losses.md`, `losses_study_frozen_2026_11_29.txt`
- `shot_dynamics.md`, `masses.md`, `virtual_mass_frozen_2026_11_29.csv`, `efficiency_evidence.md`
- `docs/handoffs/BAL-04.md`, `docs/handoffs/STR-MODEL.md`
- `data/twin/builds/p2_sized.json`, `p2_pick.json`, `data/string_spec.json`
- `px2_twin/sims/shot_dynamics/losses.py`, `sim.py`
- `px2_twin/sims/shot_energy/sim.py:52-54`, `px2_twin/core/targets.py:8-10, 206-218`
- `run2_state/APPROXIMATIONS_2026-12-10.md` row "Launch efficiency"

Web (read 2026-12-10):
- R. A. Baugh, "Bow and Arrow Efficiency", 2011-02-16: https://www.primitiveways.com/Bow%20and%20Arrow%20Efficiency-2-16-11.pdf
- B. Winke, "The Perfect Arrow", Outdoor Life, 2007-09-18: https://www.outdoorlife.com/articles/gear/2007/09/perfect-arrow/
- NcStar pistol crossbow review (advertised 90 lb, measured 35–40 lb, about 150 fps): https://www.bestcrossbowsource.com/?p=1210
- Bowhunter, "Crossbows vs compounds" (speed and KE only, no stored energy): https://www.bowhunter.com/editorial/crossbows-vs-compounds-comparing-apples-to-apples/309360
- US 7,891,348 B2 (compact crossbow; no efficiency figures): https://patents.google.com/patent/US7891348B2/en
- Already in BAL-06 and not refetched: Kooi 1983 thesis, Prescott 2003/2005 (Faust data), the Ek and Firefield spec
  sheets, Jamaludin 1992.

Searched without a usable result:
- J. L. Park: his IMechE Part P papers are on compound bows and arrows; no crossbow efficiency paper found.
- Bergman, McEwen & Miller 1988 (Antiquity 62): abstract only; bow speeds 30–60 m/s, no crossbow efficiency numbers
  read.
- Measured stored energy for any compound crossbow: none found.
