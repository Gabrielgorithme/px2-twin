# PX2 cam bearing: is there a better needle bearing than the HK0608? (2026-12-14)

## Summary

- **Recommendation: keep the INA HK0608 for now, and buy Koyo (JTEKT) HK0608 as the spares.** Inside today's cam the best possible swap is the Koyo HK0608. It is the same 6 x 10 x 8, with C0 1.95 kN against INA's 1.65 (+18 %). That moves the 154 gr shot from 0.82-0.92 to about 1.0 (0.97-1.08), and the dry fire from about 0.45 to about 0.5. Same failure mode, and nowhere near 3, so it's not worth pressing out the fitted bearings for it.
- **Why nothing better fits:** the cam fixes the envelope. The bore can't grow past Ø10, because a string groove in the hub (r 6.0-7.5) leaves only 1.0 mm of wall behind it. The hub is 8.4 wide, between clamp faces 9.2 apart (0.4 per side), so wider cups (HK0609 and up) or two cups don't fit. No major maker sells a full-complement 6 x 10 x 8.
- **The bearing that would reach 3 is the INA HN0808** (full complement, 8 x 12 x 8, C0 6.7 kN): about 3.3-3.7 at the 154 gr shot, 2.9 at the older worst-case load, 1.7-1.9 in a dry fire. It needs a Ø12 bore and a Ø8 raceway, so it goes with a future cam revision: the hub groove moves, a stepped Ø8/Ø6 pin (or bigger clamp bores), and a new FE check. That is not a swap.
- **Why keeping it is acceptable (sourced):** Schaeffler ties the static limit to noise and smooth running, not to breakage. Fatigue life works out at more than about 1 million shots even on pessimistic loads (calculated). **What to expect (estimate):** a slowly growing dent band on the pin and the cup, so the cam may feel notchy one day, and a dry fire will mark it. Bearing and pin are a ~2-10 EUR consumable. 250 gr bolts take the static safety to 1.25-1.40 (1.48-1.65 with Koyo).
- **Load check:** INA C0r 1650 N is confirmed on Schaeffler's own page. BOW-PAPER's 2298 N worst shot is AS-SIZE-FE's older E40 case, scaled as E35 x 40/35. Today's build (FE-1212) gives 1799 N (E35) and 2012 N (E40), so the fitted bearing sits at 0.82-0.92 (0.72 with the old figure).

## Comparison table

Loads (axle per cam = load on its bearing, all `simulated`):
- 154 gr shot: 1799 / 2012 N (FE-1212, today's p2_sized build, E35 / E40). The [bracketed] value uses BOW-PAPER's older 2298 N.
- 250 gr: 1180 N (BOW-PAPER, E35 scaled) to about 1320 N (my E40 scaling).
- Dry fire, unstopped (Gabriel said no stoppers): 3589-4003 N (DRY-LOADS / DRY-FIX).

s0 = C0 / P0. Schaeffler asks s0 ≥ 3 for drawn cups. Prices were read on 12-14, incl. VAT, nothing bought.

| Option | C0 / Cr, kN (source) | s0 154 gr | s0 250 gr | s0 dry fire | Cam / axle change | Stock and price (read only) |
|---|---|---|---|---|---|---|
| **INA HK0608 (fitted)** 6x10x8 | 1.65 / 2.03 (Schaeffler) | 0.92-0.82 [0.72] | 1.40-1.25 | 0.46-0.41 | none | 123roulement.com 6.40 EUR, 12 in stock |
| SKF HK 0608 6x10x8 | 1.73 / 2.01 (SKF) | 0.96-0.86 [0.75] | 1.47-1.31 | 0.48-0.43 | drop-in | 123roulement 10.24 EUR (15); RS / Klium about 5-6 EUR |
| **Koyo (JTEKT) HK0608** 6x10x8 | **1.95 / 2.34** (JTEKT) | **1.08-0.97 [0.85]** | **1.65-1.48** | **0.54-0.49** | **drop-in** (press out the old cup, press in the new) | 123roulement: quote only (JTEKT ref); not found in stock in the EU |
| Full complement 6x10x8 ("HN0608") | does not exist at INA, SKF, Koyo or IKO | - | - | - | - | INA's smallest HN is HN0808; a "budget HN0610" is 6x12x10 |
| INA / SKF / Koyo HK0609 6x10x9 (IKO TLA69Z, NTN HK0609FM similar) | 2.60 / 2.85 INA; 2.70 / 2.81 SKF; 2.85 / 3.14 Koyo; NTN 2.59, IKO 1.9-2.45 (distributor figures) | 1.29-1.58 [1.13-1.24] | 1.97-2.42 | 0.65-0.79 | **does not fit**: needs hub ≥ 9.4 (+1.0) and clamp faces ≥ 10.2 apart; new cams (thicker stock or hub bosses), clamp change, pin span +1 mm (6x26 pin) | INA HK0609-B 9.73 EUR (50+), SKF 10.19 EUR (5), ZEN 2.75 EUR (21), Koyo quote, IKO TLA69Z 6.50 EUR (3) |
| HK0610 / HK0612 / two HK0608 | (wider still) | - | - | - | 10 / 12 / 16 mm against an 8.4 hub: no | - |
| **INA HN0808** full complement 8x12x8 on an Ø8 raceway | **6.70 / 5.00** (Schaeffler) | **3.72-3.33 [2.92]** | 5.68-5.08 | **1.87-1.67** | bore Ø10 → Ø12 cuts through the hub string groove (1.0 mm wall today): cam layout change and new cams. Ø8 raceway: stepped pin Ø8 x ~9.1 with Ø6 ends (Misumi-type, Cf53 58 HRC; clamps unchanged) or an Ø8 pin with Ø8.05 clamp bores (clamp wall 2.225 → 1.225, clamp FE). Cam FE needed (hub wall 4.5 → 3.5) | INA HN0808 14.09 EUR (50+) at 123roulement |
| INA HK0808 caged 8x12x8 | 2.60 / 2.75 (Schaeffler) | 1.45-1.29 [1.13] | 2.20-1.97 | 0.72-0.65 | same Ø12 / Ø8 problem as HN0808, for a third of the gain: no | - |
| Machined-ring NK 6/10, NK 6/12 | (not looked up) | - | - | - | D 12, width 10-12: neither bore nor width fits | - |
| Plain sleeve, CuSn8 6/10 x 8.4 (AS-SIZE's original) | no C0 (no rolling contact) | bronze margin 3.45 (AS-SIZE-FE) | - | 1.65 (AS-SIZE) | drop-in size, but not a stock part in solid CuSn8 (sintered 6x10x8 is stock, and fails the dry fire at 0.83 per AS-SIZE); friction about 1-2 J per shot for both cams (estimate) and wear | not priced |
| Bigger axle: Ø7 or Ø8 needle roller | ISO 3096 needle rollers stop at Ø6 (my recollection, not checked); Ø8 = dowel or shaft | - | - | - | Ø7 → Ø11 bore leaves 0.5 mm at the hub groove; Ø8: see HN0808 | - |
| Generic "HK0608 / HK0609" (AliExpress, unbranded on 123roulement) | unknown | - | - | - | - | AliExpress HK-series lots about 1.5 EUR; 123roulement generic HK0608 2.05 EUR / HK0609 1.30 EUR. No trustworthy rating |

Amazon.fr could not be read: the browser refused the site, so no Amazon prices.

## Details

### 1. Load figures and the C0 value

- **C0 of the fitted bearing.** Schaeffler medias, HK0608: Fw 6, D 10, C 8, Cr 2030 N, **C0r 1650 N**, Cur 187 N. That is the same figure the study took from RS, so it stands. SKF's own page for HK 0608 says C0 1.73 kN, Cr 2.01 kN. Koyo's says C0r 1.95 kN, Cr 2.34 kN.
- **Load sources** (BOW-PAPER, read in `C:\PX2work\wt2\w3\docs\handoffs\BOW-PAPER.md`, branch `run2/BOW-PAPER`):
  - 1772 N = DRY-LOADS, case b E35 (`p2_sized`).
  - 2298 N = AS-SIZE-FE's "154 gr shot E40", which that study built as **E35 x 40/35 (`assumed`)** on an older load set.
  - Today's p2_sized build, after TWIN-FIX4's re-sized cable, is quoted in FE-1212 (lines 1565, 1619-1620): **axle 1798.5 N at E35, 2011.5 N at E40** (`simulated`). So 2298 N is a conservative old upper bound. I quote both.
  - The dry fire, 3589 N (b E35) to 4003 N (C E40), is from DRY-LOADS and DRY-FIX. The tip-pad + string-stopper pair would cut that to about 2.1 kN, but Gabriel said no to stoppers on 12-13 (DESIGN_LOCK), and he accepts a small permanent mark after an unstopped dry fire.
- **Pin.** If the pin is softer than 670 HV, every s0 above drops by fH0 ≈ (HV/670)², as BOW-PAPER notes (0.67-0.94 for 550-650 HV). A DIN 6325 dowel at 60 HRC (about 700 HV) needs no derating.

### 2. Cam hub geometry (measured, nothing opened in SolidWorks)

Measured from `OneDrive\PX2\STEP\LeftCam_2026-12-12_b.step` with gmsh, and from the transforms in `data/cad_sync/reference.json`:
- **Bore:** Ø10.0, through the full cam thickness, z −4.2 … +4.2. **Hub width: 8.4.**
- **Room either side:** the two ExtLimbClamps sit at z 10.8-18.8 and 28.0-36.0 (frame B), and the cam at 19.2-27.6. So there is **0.4 mm per side** and 9.2 mm between the clamp faces. That matches AS-SIZE §3.4 and the 17.2 pin span (8.4 + 2 x 0.4 + 8).
- **Walls round the bore:**
  - 4.5 mm to the R9.5 cable groove (z about −2.1).
  - **1.0 mm behind a hub groove**: a torus-bottomed groove from r 7.5 down to **r 6.0**, z 0.6-3.6, over about −42° to +86°. AS-SIZE expected cam_proposal to remove it, but it is still in the 12-12 cam. AS-SIZE checked that 1.0 mm wall at margin 2.22 in a dry fire, as an upper bound.
  - That groove is what **locks the bore at Ø10**. Ø11 would leave 0.5 mm, and Ø12 breaks through.
  - Side remark: Schaeffler says a drawn cup only takes its exact shape in a tight, rigid housing. The 1.0 mm wall over 128° is not very rigid. This has a small effect and needs no action now.
- **Fit:** for aluminium housings Schaeffler asks bore tolerance R6 (N6 in steel). This applies to any re-made cam.

So without a new cam and clamps, only Fw 6 x D 10 drawn cups of width ≤ 8.4 fit. That means an HK0608 from some maker.

### 3. Candidates

- **Same envelope.** The three majors rate their HK0608 at 1.65 (INA), 1.73 (SKF) and 1.95 kN (Koyo). Koyo's is the best (maker's figure; I did not check the internal geometry behind it). A distributor quotes a "neutral brand" HK0608 at the same 2.34 / 1.95 kN, probably copied from Koyo, so I don't count it as a separate source. I found no NTN HK0608 rating (NTN lists HK0609FM).
- **No full complement fits.** Schaeffler confirms its HN series exists ("extremely high load carrying capacity", lower speeds, relubricate after fitting), but its smallest is HN0808. The one "HN0610" listing found is 6 x 12 x 10.
- **HK0609 (9 mm) has 58-73 % more C0 for 1 mm more width.** But the cup would stand 0.3 mm proud of each hub face, with only 0.1 mm left to the clamp, and the cup ends would sit outside the housing. Not acceptable. Fitting it properly means +1 mm on the hub and on the clamp opening: new cams, a clamp change, a longer pin. Even then it only reaches s0 1.3-1.6.
- **HN0808 is the one that reaches the target:**
  - 8 x 12 x 8, C0 6.7 kN, Cr 5.0 kN.
  - Grease speed limit 12,700 rpm, against roughly 4,000 rpm for the cam during a shot (my estimate: about 104° in about 4-5 ms).
  - It needs an Ø8 raceway. A stepped pin (Ø8 over about 9.1 mm, Ø6 ends in the existing Ø6.05 split clamp bores) keeps the clamps as they are. The split clamp also lets a stepped pin be assembled. Misumi lists configurable "linear shafts, stepped on both sides", Cf53, 58 HRC, h6. I did not check the Ø8/Ø6 step option or whether Misumi Europe sells to private buyers.
  - An inner ring IR 6x8 exists (NTN 1R6X8X10, IKO LRT 6810), but it is 10 wide and the clamp opening is 9.2.
  - The Ø12 bore needs the hub groove moved. That is a cam and string layout change (DESIGN_LOCK territory) and needs a new cam FE: the hub wall goes 4.5 → 3.5. Hand shear-out scales to about 3.6 in a dry fire, but the cam's governing spot, margin 1.43 at the floor's hub-side corner (FE-1212), is near the hub, so only FE can say.
- **Plain sleeve.** No brinelling, and the bronze passes. But:
  - Friction (μ about 0.1, greased bronze) costs about 1-2 J per shot for the two cams (estimate: μ x ~1.2 kN x 3 mm x 1.8 rad per cam).
  - It wears.
  - Solid CuSn8 6/10 is not a stock size.
  - Not recommended unless the needles give trouble.

### 4. Might the HK0608 be fine anyway?

**Sourced:**
- **What C0 means.** It is the load giving 4000 MPa Hertz pressure at the most loaded roller (ISO 76). That pressure leaves a total permanent dent of about 1/10,000 of the roller diameter (Schaeffler, SKF). Schaeffler: plastic deformation "limits the static load carrying capacity … with respect to the permissible noise level". In other words, a smoothness limit, not a breaking load.
- **Does a short or rotating load escape the check? No.**
  - Schaeffler has a guide row for "pronounced shock loading" (roller bearings S0 min 3; at least 1.5 if the shock is not known).
  - SKF lists three cases for a static check: "the bearing makes slow oscillating movements under load", "the bearing rotates and sustains temporary high peak loads", and a stationary bearing under intermittent peak loads.
  - Here the peak comes near brace, where the cam is almost stopped (BOW-PAPER). So all three cases fit.
- **Guide values.**
  - Schaeffler: "For drawn cup needle roller bearings, S0 ≧ 3 is necessary". For roller bearings in general: 3 (low noise), 1.5 (normal smooth running), 3 (pronounced shock).
  - SKF, roller bearings:
    - Continuous motion with permanent deformation accepted: 1 (load well known) or ≥ 2.5 (peak loading).
    - Infrequent motion: 0.8 (load well known) or ≥ 2 (peak loading).
    - The lowest values mean "noticeable friction peaks, vibrations and reduced fatigue resistance".
  - So the fitted bearing at 0.82-0.92 is below every SKF row except "load well known, infrequent motion" (0.8), and the shot load is a peak.
- **Oscillation.** The cam swings about 104° per stroke (STR-03 / TENS-OPT). That is large compared with the roller pitch, so it is not Schaeffler's "very small swivel angles (false brinelling)" case.
- **Fatigue life.** Schaeffler: L10 = (C/P)^(10/3) million revolutions. One draw plus one shot is about 2 x 104° = 0.58 rev.

**Estimates (mine, not from a catalogue):**
- **Fatigue in shots:**
  - If the full 2298 N acted over the whole cycle (very pessimistic): INA L10 ≈ 1.1 million shots, Koyo 1.8 million.
  - With a more realistic mean load of about 1300 N: about 7-12 million.
  - A pin at 550-650 HV and Ra 0.2-0.4 instead of 0.2 cuts this maybe 2-5x. That still leaves more than 200,000 shots.
  - **Fatigue is not the limit.**
- **Brinelling** is the limit, and no catalogue method gives it in shots:
  - The needles are about 1.5 mm (from the 2 mm radial section), so the dent at C0 is about 0.15 µm.
  - Palmgren's empirical relation has the permanent dent growing with about the square of the load (it is for point contact; these needles are line contacts, so it is only indicative). That gives about 0.2-0.3 µm at the 154 gr shot and about 0.7-1 µm after a dry fire, more on a softer pin.
  - Repeated equal peaks mostly deepen the dent in the first few cycles (shakedown). Each shot lands the needles at slightly different places, so the result is a shallow band on the pin and one on the cup rather than deep single notches.
  - Expected: no change you can feel for a long while at 154 gr; possibly a faint notchiness at one cam angle after many hundreds to thousands of shots; a dry fire is the event most likely to leave a felt notch.
- **Cheap remedies:**
  - Turn the pin 90° in its split clamp (the load always hits the same spot on the stationary pin).
  - Replace the cup (about 2-10 EUR).
  - Shoot 250 gr bolts.
- The ms duration doesn't help much: hardened bearing steel deforms plastically almost regardless of load time at this scale. That is also why both makers treat shock loads as static loads.

### 5. Recommendation

**Keep the HK0608.** The only easy swap, Koyo HK0608, gives +18 %: the shot goes to about 1.0 and the dry fire stays about 0.5. That doesn't change what happens, so it isn't worth pressing out fitted cups. When a cup needs replacing, fit Koyo HK0608 (ask 123roulement for a quote on the JTEKT ref). Otherwise SKF HK 0608 (+5 %) or INA again.

If Gabriel wants the margin the catalogue asks for, it takes the HN0808 package. Each item is a design change, not a swap:
- a new cam with a Ø12 R6 bore and the hub groove moved;
- a stepped Ø8/Ø6 hardened pin;
- a cam FE re-run.

I suggest noting that package for the next cam revision (GABRIEL_BACKLOG) rather than tasking it now.

## Sources

Maker data:
- Schaeffler medias HK0608: https://medias.schaeffler.us/en/product/rotary/rolling-and-plain-bearings/roller-bearings/needle-roller-bearings/drawn-cup-needle-roller-bearings-with-open-ends/hk0608-b/p/381596
- Schaeffler HK0609: https://medias.schaeffler.us/en/product/rotary/rolling-and-plain-bearings/roller-bearings/needle-roller-bearings/drawn-cup-needle-roller-bearings-with-open-ends/hk0609-b/p/381603
- Schaeffler HK0808: https://medias.schaeffler.us/en/product/rotary/rolling-and-plain-bearings/roller-bearings/needle-roller-bearings/drawn-cup-needle-roller-bearings-with-open-ends/hk0808-b/p/381617
- Schaeffler HN0808: https://medias.schaeffler.us/en/product/rotary/rolling-and-plain-bearings/roller-bearings/needle-roller-bearings/drawn-cup-needle-roller-bearings-with-open-ends/hn0808/p/382172
- Schaeffler, static load carrying capacity, S0 table, drawn cup S0 ≥ 3, operating life: https://medias.schaeffler.us/en/knowledge-center/rolling-bearings/load-carrying-capacity-and-life
- Schaeffler drawn cup chapter (S0 ≥ 3, housing N6 / R6 in aluminium, shaft 670-840 HV, h6, Ra 0.2, HN series): https://medias-at.schaeffler.com/en/drawn-cup-needle-roller-bearings
- SKF HK 0608: https://www.skf.com/group/products/rolling-bearings/roller-bearings/needle-roller-bearings/drawn-cup-needle-roller-bearings/productid-HK%200608
- SKF HK 0609: https://www.skf.com/group/products/rolling-bearings/roller-bearings/needle-roller-bearings/drawn-cup-needle-roller-bearings/productid-HK%200609
- SKF, size selection based on static load (C0, cases for a static check): https://www.skf.com/group/products/rolling-bearings/principles-of-rolling-bearing-selection/bearing-selection-process/bearing-size/size-selection-based-on-static-load. The s0 table on that page is an image; its values were read from a verbatim reproduction at https://coolenbearings.com/tech/rolling-bearings/bearing-size/bearing-size-selection-based-static-load
- Koyo HK0608: https://www.jtekt.co.jp/products/bearing/en/p/detail/?pno=HK0608
- Koyo HK0609: https://www.jtekt.co.jp/products/bearing/en/p/detail/?pno=HK0609

Distributor figures:
- IKO TLA69Z (2.45 kN RS, 1.9 kN Global Industrial): https://uk.rs-online.com/web/p/roller-bearings/1989358 and https://www.globalindustrial.com/p/shell-type-needle-roller-bearing-metric-6mm-bore-10mm-od-9mm-width
- NTN HK0609FM (2.59 kN, search snippet of RS): https://uk.rs-online.com/web/p/roller-bearings/0453676
- HN0610 6x12x10 "budget": https://www.simplybearings.co.uk/products/hn0610-eu
- NTN inner ring 1R6X8X10: https://bearingfinder.ntnamericas.com/en-us/printitem/needle-roller-bearings/inner-ring/1r6x8x10
- Misumi stepped shafts (family only): https://cz.misumi-ec.com/vona2/detail/110311066589

Prices (read only, 12-14):
- 123roulement.com: https://www.123roulement.com/roulement-palier/roulement-aiguilles/douille/ followed by hk0608, hk0608-ina, hk0608-skf, hk0608-zen, hk0608-jtekt, hk0609, hk0609-b-ina, hk0609-skf, hk0609-zen, hk0609-jtekt, tla69z-iko, hn0808-ina or hk0808-skf
- AliExpress search: https://fr.aliexpress.com/w/wholesale-HK0609-koyo.html
- RS / Klium SKF HK 0608 prices are from search snippets only.

Repo:
- `C:\PX2work\wt2\w3\docs\handoffs\BOW-PAPER.md` (branch run2/BOW-PAPER)
- `C:\PX2work\main\docs\handoffs\AS-SIZE.md` §3.1, §3.4
- `AS-SIZE-FE.md` (load table, lines 66-69)
- `DRY-LOADS.md`, `DRY-FIX.md` (dry-fire loads, stop pair)
- `FE-1212.md` (today's loads, cam margin 1.43)
- `STR-03.md` / `TENS-OPT.md` (cam rotation 104°)
- `run2/DESIGN_LOCK.md` (no stoppers, a dry-fire mark accepted)
- `docs/reviews/BUILD_READINESS_2026-12-14.md` (item 2)
- CAD: `OneDrive\PX2\STEP\LeftCam_2026-12-12_b.step` and `data/cad_sync/reference.json` (measured; SolidWorks not opened)
