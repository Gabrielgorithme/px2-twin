# PX2 Prototype 2: hardware shopping list (HW-BUY, 2026-12-14)

Research only. Nothing was bought, put in a cart or signed into. Same rows as `shopping_list.csv`, which also has the
full spec, the requirement from the sims and the search term for every line.

**Prices are not filled in yet.** No browser tool was available in this session. Amazon.fr answered automated reads
with HTTP 503, AliExpress product pages came back empty, and RS France with 403. The links below come from public
search listings seen on 2026-12-14. A session with the browser pane or Claude in Chrome still has to read each page's
VAT-inclusive price, pack and shipping to France, and then total the orders (see `docs/handoffs/HW-BUY.md`, Next
steps). The one price that showed up in a search listing is marked as such.

Not on this list (machined by Gabriel or in the quote pack): the D2 nut (already ordered), sear plates, roller, safety
stop bolt, release block (7075, milled), eccentric bushes, every aluminium part, the iglidur W300 sliders, limbs,
strings, TPU cushions, PLA spacers.

## Substitutions (flagged: Gabriel sees them before anything changes; nothing is applied to the CAD, the twin or a test)

| # | Part | Change | Function check (numbers) | CAD change it needs |
|---|---|---|---|---|
| S1 | P01 trigger return spring | De 4.0 long spring cut to 22.4 active coils, instead of a De 3.8 spring that wasn't found anywhere | 20.8 N at L 24.66 (150 N·mm) as designed, accepted band 18.0-31 N; τ 955 MPa = 0.39 Rm; solid 17.1 < 21.87 working | Trigger halves: spring section of the channel 3.9 → 4.3 wide, 1.95 → 2.15 deep per half; walls 1.0 |
| S2 | P02 sear spring | Stock 1.2 mm, 3-coil, 180° spring, OD 6 (Di 3.6 instead of 3.0), legs cut and re-bent | rate −12.5 %; latch torque set to 34.6 N·mm by the bend; closing at −30° ≈ 92 N·mm, ratio to the cocking push ≈ 1.38 (needs > 1); safety tooth clearance 1.06 → 0.76 | SearSpring model only |
| S3 | P03 bolt-hold spring | 2 coils hand-wound from Ø1.0 music wire instead of 3 coils | 3 coils are 4.0 long, the gap is 3.5; 2 coils: 66 N·mm on the stop, 108.8 at full lift, σ 1328 MPa = 0.60 Rm, lift push 3.1 → 3.7 N | BoltHoldSpring model only |
| S4 | P13-P17, P22 dowels of non-standard length | next standard length, end ground to size | strength unchanged | none |
| S5 | P19 BoltHold pivot | soft Ø2 304 rod with a filed e-clip groove instead of a hardened dowel | carries under 4 N | none |

## Order A: AliExpress (one order)

| ID | Part | Purpose and mechanism | Spec to buy | Qty | Link | Pack | Price (TTC + shipping) |
|---|---|---|---|---|---|---|---|
| P01 | Trigger return spring | Compression spring down the trigger blade; it pushes the plunger onto the bolt so the trigger springs back forward after the shot. | spring-steel long spring d 0.7 x OD 4.0 x 300 mm, cut to 24.4 total coils, ends ground (S1) | need 1, buy 2 long springs (makes 4+) | [listing](https://www.aliexpress.com/i/3256809527112211.html) | 2 x 300 mm | to read |

## Order B: Amazon.fr (one basket, several sellers)

| ID | Part | Purpose and mechanism | Spec to buy | Qty need / buy | Link | Pack | Price |
|---|---|---|---|---|---|---|---|
| P02 | Sear spring | Torsion spring on pin D; it pushes the sear back under the nut when cocking and holds it at latch. | 1.2 mm wire, 3 coils, 180°, OD 6 (S2) | 1 / 10 | [listing](https://www.amazon.fr/dp/B0CM937H4G) | 10 | to read |
| P03 | Bolt-hold spring | Turns the bolt-hold arm down so its foot holds the bolt seated before the shot. | wound from P06, 2 coils on a Ø3 rod (S3) | 1 / from P06 | see P06 | - | - |
| P04 | Music wire Ø0.5 | Trigger detent wire pressing on the bolt (CAD-D5). | piano wire 0.5 | 1 / 1 coil | [search](https://www.amazon.fr/s?k=corde+%C3%A0+piano+0%2C5+mm) | coil | to read |
| P05 | Music wire Ø0.8 | Safety detent: the leg clicks into the safety bolt's grooves (Safe / Fire). | Chapuis FIP8, 0.8 mm, 19 m | 1 / 1 | [listing](https://www.amazon.fr/dp/B077X9Q8KH) | 19 m | to read |
| P06 | Music wire Ø1.0 | Wire for the bolt-hold spring. | piano wire 1 mm x 1 m, set of 20 | 1 / 1 | [listing](https://www.amazon.fr/dp/B0969K6FQH) | 20 x 1 m | to read |
| P07 | Music wire Ø1.2 (fallback) | Wind the sear spring to the exact design if P02 doesn't suit. | Chapuis FIP12, 1.2 mm | optional | [listing](https://www.amazon.fr/dp/B00AKA9ITO) | 8.5 m | to read |
| P10 | Dowel 3 x 24 ISO 8734 | Pivot pins of the nut, sear and trigger, bonded into the plates; the parts turn on them. | 3 m6 x 24 hardened | 3 / 6 | [DIZA family](https://www.amazon.fr/dp/B086DJN6Z4) | 5-10 | to read |
| P11 | Dowel 2 x 24 ISO 8734 | Stop pins of trigger, sear and nut, and spring pins C and D. | 2 m6 x 24 hardened | 4 / 10 | [DIZA family](https://www.amazon.fr/dp/B086DG6VV2) | 10 | to read |
| P12 | Dowel 3 x 10 ISO 8734 | Sear nose dowel (latch contact), limb-tip cross pins, other 3x10s. | 3 m6 x 10 hardened | 5 / 10 | [DIZA family](https://www.amazon.fr/dp/B086CWD58R) | 10 | to read |
| P13 | Dowel 3 x 28 → 27 | Crank pin of the cocking lever. | 3 m6 x 28, ground to 27 (S4) | 1 / 5 | [DIZA family](https://www.amazon.fr/dp/B086DJN6Z4) | 5-10 | to read |
| P14 | Dowel 3 x 35 → 33 | Ø3 x 33 lever/midarm dowels. | 3 m6 x 35, ground to 33 (S4) | 2 / 5 | same family | 5-10 | to read |
| P15 | Dowel 3 x 8 → 7.5 | Short Ø3 dowels. | 3 m6 x 8, ground to 7.5 (S4) | 2 / 10 | [listing](https://www.amazon.fr/dp/B086CWD58R) | 10 | to read |
| P16 | Dowel 5 x 35 → 33 | Rear carriage pin: carries the string load into the slider plates. | 5 m6 x 35, ground to 33 (S4) | 1 / 5 | [DIZA family](https://www.amazon.fr/dp/B086DD2YKJ) | 5-10 | to read |
| P17 | Dowel 6 x 26 → 25 | The 6x25 dowels of the cams. | 6 m6 x 26, ground to 25 (S4) | 2 / 5 | [DIZA family](https://www.amazon.fr/dp/B086DJMDCD) | 10 | to read |
| P18 | Dowel 2 x 10 ISO 8734 | BoltHold stop pin; the set screw rests on it to set the foot height. | 2 m6 x 10 hardened | 1 / 10 | [DIZA family](https://www.amazon.fr/dp/B086CXG74V) | 10 | to read |
| P19 | Ø2 rod, 304 | BoltHold pivot; the arm turns on it and an e-clip holds it on. | Ø2 x 500 mm, cut to 10, groove Ø1.48 x 0.44 (S5) | 1 / 1 rod | [listing](https://www.amazon.fr/dp/B0CKFFSC6R) | 500 mm | to read |
| P20 | Dowel 1 x 10 | Locates the release block in the trigger. | 1 x 10 hardened, cut to 9.30 (hole drilled 1.10) | 1 / 10 | [listing family](https://www.amazon.fr/dp/B082M3DCJT) | 10 | to read |
| P21 | Dowel 1.5 x 10 | Sear lock pin: ties the centre plate and both cheeks together. | 1.5 m6 x 10 hardened (check stack length) | 1 / 10 | same family | 10 | to read |
| P22 | Dowel 2 x 8 → 7 | Axle of the sear roller. | 2 m6 x 8, ground to 7 (S4) | 1 / 10 | [DIZA family](https://www.amazon.fr/dp/B086CXG74V) | 10 | to read |
| P24 | HSS drill Ø2.8 | Shank cut into the trigger plunger, which carries the spring force to the bolt. | HSS 2.8, shank cut to 5.0 | 1 / 1 drill | [search](https://www.amazon.fr/s?k=foret+HSS+2%2C8+mm) | 1-10 | to read |
| F01 | M2.5 x 16 ISO 4762 12.9 | Clamps the carriage head, spacer and plate (oiled, 0.57 N·m). | 12.9 black | 1 / 10 | [search](https://www.amazon.fr/s?k=vis+M2.5+12.9+noir) | 10+ | to read |
| F02 | M2 x 4 cone-point set screw | BoltHold stop: sets the foot height over the bolt. | ISO 4027 45H | 1 / 10 | [search](https://www.amazon.fr/s?k=vis+sans+t%C3%AAte+M2x4+bout+pointu) | 10+ | to read |
| F03 | E-clip DIN 6799 size 1.5 | Holds the BoltHold arm on its pivot. | RS 1.5 for Ø2 shaft | 1 / kit | [listing](https://www.amazon.fr/dp/B07R6RGSRJ) | 400 pcs kit | to read |
| F04 | M3 screws, nuts, washers, spacer | General M3 fixing (trigger halves, clamps, BoltHold bracket). | see csv: 9 sizes, 37 pieces, 12.9 black | 37 / packs | [listing](https://www.amazon.fr/dp/B0FPF99C8Q) | per size | to read |
| F05 | M4 screws, nuts, washers | Riser, handle and plate bolts; 2 x M4x12 countersunk 12.9 hold the tensioner on the riser lip. | see csv; the M4x12 countersunk must be 12.9 | 51 / packs | [listing](https://www.amazon.fr/dp/B0GYPYBN1K) | per size | to read |
| F06 | M5 x 50 12.9 + M5 POM spacer | Bottom limb retainer bolts. | ISO 4762 12.9 | 3 / packs | [search](https://www.amazon.fr/s?k=vis+BTR+M5x50+12.9) | 10+ | to read |
| F07 | M6 x 20 countersunk, M6 x 16, nuts, washers | Tensioner knob (DRY-FIX: M6x20 countersunk, 5 mm nut engagement) and other M6. | see csv | 9 / packs | [search](https://www.amazon.fr/s?k=vis+t%C3%AAte+frais%C3%A9e+M6x20+noir) | 10+ | to read |
| C01 | Loctite 638 10 ml | Retains the pins bonded into the plates. | 638 | 1 / 1 | [listing](https://www.amazon.fr/dp/B01N5WAZV5) | 10 ml | about 26-27 € (from search listing) |
| C02 | Loctite 243 | Locks the BoltHold set screw and the eccentric bushes. | 243 | 1 / 1 | [search](https://www.amazon.fr/s?k=Loctite+243) | 5-10 ml | to read |
| H01 | Wood-handle kit (optional) | Only if the handles are wood: steel sleeves round the cross bolts, lock nuts, M6 insert. | tube 6 x 4, DIN 985 M4, M6 brass insert | optional | [search](https://www.amazon.fr/s?k=tube+acier+6x4+mm) | packs | to read |

## Order C: French site (one order)

| ID | Part | Purpose and mechanism | Spec | Qty | Link | Price |
|---|---|---|---|---|---|---|
| P23 | Needle rollers Ø1 x 4.8 | Nine needles under the sear roller so it rolls on the nut instead of sliding. | INA NRA1X4.8-G2 (ISO 3096 G2) | need 9, buy 30 | Rubix ([UK listing seen](https://uk.rubix.com/en/needle-roller/p-G1156002969); order on Rubix France) | about £0.17 each excl. VAT (UK, from search listing); French price to read |

Not found on Amazon or AliExpress in 4.8 mm length. Whether Rubix France sells to private buyers has to be checked on
the site. If it doesn't, the next stop is a European bearing shop selling INA loose needles.

## Order D: still open

| ID | Part | Purpose and mechanism | Spec | Note |
|---|---|---|---|---|
| P25 | Silver steel Ø4 h8, 330 mm | Stock for the cross-bolt safety, if Gabriel turns and hardens it himself. | 1.2210, annealed | No listing found. Add it to order C if Rubix France stocks it, so one French order covers both. |

Grouping: everything except P23 and P25 is on Amazon.fr or AliExpress, so the French/European part comes down to one
order (C, plus P25 if the same shop stocks it). Totals per order and the grand total come once the prices are read.
