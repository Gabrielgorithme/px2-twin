# PX2 Prototype 2: hardware shopping list (HW-BUY, 2026-12-14)

Research only. Nothing was bought, put in a cart or signed into. Same rows as `shopping_list.csv`, which also has the
full spec, the requirement from the sims and the search term for every line.

Prices are VAT-inclusive (TTC) and were read on 2026-12-14 from the product or search pages of amazon.fr, amazon.de,
schraubenluchs.de and 123roulement.com, rendered in a headless Chrome. No account was used. Amazon shows "Livraison GRATUITE" on every line below unless a shipping cost is
given. Three prices come from the listing's default variant, not the one to pick (marked "variant"): check them in
the basket.

Not on this list (machined by Gabriel or in the quote pack): the D2 nut (already ordered), sear plates, roller, safety
stop bolt, release block (7075, milled), eccentric bushes, every aluminium part, the iglidur W300 sliders, limbs,
strings, TPU cushions, PLA spacers.

## Totals

| Order | Shop | What | Total TTC incl. shipping |
|---|---|---|---|
| B | Amazon.fr, one basket (several sellers) | everything except the lines below | **279.42 €** (266.12 € items + 13.30 € shipping on F03); + 16.64 € optional (P07, H01) |
| B2 | Amazon.de | P16 dowel 5 x 36 (not on Amazon.fr) | **15.78 €** (10.92 + 4.86 shipping to France) |
| C | Schraubenluchs.de (Germany) | hardened DIN 6325 / ISO 8734 dowels 3x24, 3x28, 3x40, 6x26 (P10, P13, P14, P17) | **79.93 €** (59.93 € items + 20.00 € shipping, assumed: France rate not published) |
| D | 123roulement.com (France) | 12 needle rollers 1 x 5.8, ground to 4.8 (P23, S9) | **18.57 €** (13.08 € items + 5.49 € shipping, assumed: rate not published) |
| open | none found | P25 silver steel Ø4 (optional) | not priced |
| A | AliExpress | nothing: P01 moved to Amazon.fr (same spring) | 0 |

All orders: 279.42 + 15.78 + 79.93 + 18.57 = **393.70 €** (shipping on C and D assumed, see the rows).

Tools (separate list, `TOOLS_LIST.md`): 158.19 € for all eight, 79.73 € for the three that can't be skipped.

## Substitutions (flagged: Gabriel sees them before anything changes; nothing is applied to the CAD, the twin or a test)

| # | Part | Change | Function check (numbers) | CAD change it needs |
|---|---|---|---|---|
| S1 | P01 trigger return spring | De 4.0 long spring (spring steel) cut to free length 31.5 (ends closed and ground), instead of a De 3.8 spring that isn't sold (Amazon.fr and AliExpress searched again 2026-12-14). The listing doesn't give the pitch, so the active coil count n is **counted after cutting** and the piece is accepted only if n is 17.5-25.9 (procedure below the substitution table) | rate 68.1/n N/mm; F at L 24.66 = 465.6/n N, band 18.0-31 N (130-225 N·mm); F at L 21.87 = 655.5/n ≤ 37.5 N so τ ≤ 0.5 Rm (1224 MPa, n ≥ 17.5); solid (n+2)·0.7 ≤ 19.5 < 21.87. At n 22.4 (pitch 1.34, assumed): 20.8 N, τ 955 MPa = 0.39 Rm | Trigger halves: spring section of the channel 3.9 → 4.3 wide, 1.95 → 2.15 deep per half; walls 1.0 |
| S2 | P02 sear spring | Stock 1.2 mm, 3-coil, 180° spring, OD 6 (Di 3.6 instead of 3.0), legs cut and re-bent | rate −12.5 %; latch torque set to 34.6 N·mm by the bend; closing at −30° ≈ 92 N·mm, ratio to the cocking push ≈ 1.38 (needs > 1); safety tooth clearance 1.06 → 0.76 | SearSpring model only |
| S3 | P03 bolt-hold spring | 2 coils hand-wound from Ø1.0 music wire instead of 3 coils | 3 coils are 4.0 long, the gap is 3.5; 2 coils: 66 N·mm on the stop, 108.8 at full lift, σ 1328 MPa = 0.60 Rm, lift push 3.1 → 3.7 N | BoltHoldSpring model only |
| S4 | dowels of non-standard length (P11, P13-P18, P20-P22) | next standard length, end ground to size (P14: 3 x 40 ground to 33, 7 mm off, since no 3x35 or 3x36 is offered) | strength unchanged | none |
| S5 | P19 BoltHold pivot | soft Ø2 rod with a filed e-clip groove instead of a hardened dowel | carries under 4 N | none |
| S6 | F02 BoltHold stop screw | stainless cone-point M2x4 instead of 45H steel | it only sets the foot height against a dowel, under 4 N, locked with 243 | none |
| S7 | F04 M3 screws | M3x4 and M3x6 (one each) cut from kit M3x8; M3x25 cut from M3x30; M3x8 countersunk in grade 10.9 | the lock asks 12.9 only for the M4x12 countersunk (tensioner); M3 countersunk joints carry no quoted load case | none |
| S9 | P23 sear needles | Ø1 x 5.8 needles (123roulement NRA-1X5.80) ground to 4.80 −0.05 each, in a fixture: Ø1.05 blind hole 4.80 deep in a steel block, lap the protruding end flat on a diamond plate, break the edge. No Ø1 x 4.8 is sold to private buyers (Rubix lists INA NRA1X4,8-G2 for trade accounts only) | 1 x 5.8 as bought does not fit: the roller is 5.00 wide in a 5.2 slot (CAD-D2), so the needle must be ≤ 5.0. Ground to 4.8 the contact is the same Ø1 x 4.8 as designed (heaviest needle 194 N, TRIG-FIX); the end is flat instead of crowned, harmless at trigger speed | none |
| S8 | P11, P12, P15, P18, P20-P22 dowels | 1.4034 stainless, hardened and ground, ISO 8734 (type C, 460-560 HV) instead of steel type A | ISO 8734 type C is about Rm 1500-1800 MPa, above the 1300 MPa the lock and TWIN-12 use (3x27 crank pin 581 MPa = 0.45 of 1300) | none |

**S1 acceptance (P01, do this before fitting the spring).** Same stock, so the rate depends only on the active coil count:
k = G d⁴ / (8 D³ n) = 68.1 / n N/mm (G 81.5 GPa, d 0.70, D 3.30; `assumed` material). The pitch of the bought spring is not
known, so:

1. Cut a piece a little long, close and grind both ends, and grind to free length L0 31.5.
2. Count the active coils n: total turns minus the two closed end turns (one each end).
3. Compute F_rest = 68.1/n × (L0 − 24.66) and F_work = 68.1/n × (L0 − 21.87). Accept only if F_rest is 18-31 N,
   F_work ≤ 37.5 N (τ = 32.6 × F_work ≤ 1224 MPa = 0.5 Rm, Rm 2449 from EN 10270-1 DH, `assumed`) and the solid length
   (n + 2) × 0.7 is below 21.87. At L0 31.5 this is **n from 17.5 to 25.9** (pitch about 1.16-1.72 mm).

| n at L0 31.5 | 15 | 17.5 | 20 | 22.4 | 25.9 | 27 |
|---|---|---|---|---|---|---|
| F_rest at 24.66 (N) | 31.0 | 26.6 | 23.3 | 20.8 | 18.0 | 17.2 |
| F_work at 21.87 (N) | 43.7 | 37.5 | 32.8 | 29.3 | 25.3 | 24.3 |
| τ at 21.87 / Rm | 0.58 ✗ | 0.50 | 0.44 | 0.39 | 0.34 | 0.32 |
| solid (mm) | 11.9 | 13.7 | 15.4 | 17.1 | 19.5 | 20.3 |
| verdict | reject | accept | accept | accept | accept | reject (weak) |

If n is out of band, the same three checks still decide with the measured L0:
- n < 17.5 (coarse pitch, too stiff): grind or cut the free length shorter and re-count. Example: pitch 2.0 cut to L0 29
  gives n 13.8, F_rest 21.4 N, F_work 35.2 N, solid 11.1: accepted.
- n > 25.9 (fine pitch, too weak): stretch the piece evenly to a longer free length and re-measure L0.
- Never squeeze the spring solid: for n below 24.1 the stress at solid passes 0.5 Rm (0.58 Rm at n 22.4).

## Order B: Amazon.fr (one basket, several sellers)

| ID | Part | Purpose and mechanism | Spec to buy | Qty need / buy | Link | Pack | Price TTC |
|---|---|---|---|---|---|---|---|
| P01 | Trigger return spring | Compression spring down the trigger blade; it pushes the plunger onto the bolt so the trigger springs back forward after the shot. | d 0.7 x OD 4.0 x 300 mm spring steel, cut to L0 31.5, ends closed and ground, accepted only if the counted active coils n are 17.5-25.9 (S1) | 1 / 2 long springs | [B0DGQBSWB2](https://www.amazon.fr/dp/B0DGQBSWB2) | 2 x 300 mm | 9.08 |
| P02 | Sear spring | Torsion spring on pin D; it pushes the sear back under the nut when cocking and holds it at latch. | 1.2 mm wire, 3 coils, 180°, OD 6 (S2) | 1 / 10 | [B0CM937H4G](https://www.amazon.fr/dp/B0CM937H4G) | 10 | 17.66 (variant) |
| P03 | Bolt-hold spring | Turns the bolt-hold arm down so its foot holds the bolt seated before the shot. | wound from P06, 2 coils on a Ø3 rod (S3) | 1 / from P06 | see P06 | - | - |
| P04 | Music wire Ø0.5 | Trigger detent wire pressing on the bolt (CAD-D5). | piano wire 0.5 | 1 / 1 coil | [B00KSMAC1M](https://www.amazon.fr/dp/B00KSMAC1M) | 250 g | 21.99 |
| P05 | Music wire Ø0.8 | Safety detent: the leg clicks into the safety bolt's grooves (Safe / Fire). | Chapuis FIP8, 0.8 mm | 1 / 1 | [B077X9Q8KH](https://www.amazon.fr/dp/B077X9Q8KH) | 19 m | 7.55 |
| P06 | Music wire Ø1.0 | Wire for the bolt-hold spring. | Chapuis FIP10, 1.0 mm | 1 / 1 | [B00AKA9I44](https://www.amazon.fr/dp/B00AKA9I44) | 12.3 m | 8.00 |
| P07 | Music wire Ø1.2 (optional) | Wind the sear spring to the exact design if P02 doesn't suit. | Chapuis FIP12, 1.2 mm | optional | [B00AKA9ITO](https://www.amazon.fr/dp/B00AKA9ITO) | 8.5 m | 7.65 |
| P11 | Dowel 2 x 24 | Stop pins of trigger, sear and nut, and spring pins C and D. | 2 x 25 ISO 8734 1.4034, ground to 24 (S4, S8) | 4 / 10 | [B08194YYGF](https://www.amazon.fr/dp/B08194YYGF) | 10 | 7.40 |
| P12 | Dowel 3 x 10 | Sear nose dowel (latch contact), limb-tip cross pins, other 3x10s. | 3 x 10 ISO 8734 1.4034 (S8) | 5 / 10 | [family, variant Ø 3x10](https://www.amazon.fr/dp/B082M3DCJT) | 10 | 7.40 |
| P15 | Dowel 3 x 7.5 | Short Ø3 dowels. | from the P12 pack, ground to 7.5 (S4) | 2 / in P12 | with P12 | - | 0 |
| P18 | Dowel 2 x 10 | BoltHold stop pin; the set screw rests on it to set the foot height. | 2 x 11 ISO 8734 1.4034, ground to 10 (S4, S8) | 1 / 10 | [family, variant Ø 2x11](https://www.amazon.fr/dp/B082M3DCJT) | 10 | 7.40 |
| P22 | Dowel 2 x 7 | Axle of the sear roller. | from the P18 pack, ground to 7 (S4) | 1 / in P18 | with P18 | - | 0 |
| P19 | Ø2 rod | BoltHold pivot; the arm turns on it and an e-clip holds it on. | Ø2 stainless, cut to 10, groove Ø1.48 x 0.44 (S5) | 1 / 10 rods | [B0D17N6XCW](https://www.amazon.fr/dp/B0D17N6XCW) | 10 x 300 mm | 7.99 |
| P20 | Dowel 1 x 9.3 | Locates the release block in the trigger. | 1 x 16 ISO 8734 1.4034, cut to 9.30 (hole drilled 1.10) | 1 / 10 | [B082M3DCJT](https://www.amazon.fr/dp/B082M3DCJT) (4 left on 12-14) | 10 | 7.40 |
| P21 | Dowel 1.5 x 10 | Sear lock pin: ties the centre plate and both cheeks together. | 1.5 x 16 ISO 8734 1.4034, ground to the stack length (10-10.5) | 1 / 10 | [B08194C5DD](https://www.amazon.fr/dp/B08194C5DD) | 10 | 7.40 |
| P24 | HSS drill Ø2.8 | Its shank is cut into the trigger plunger, which carries the spring force to the bolt. | HSS 2.8, shank cut to 5.0 | 1 / 10 | [B0CSK1SR69](https://www.amazon.fr/dp/B0CSK1SR69) | 10 | 6.29 |
| F01 | M2.5 x 16 12.9 | Clamps the carriage head, spacer and plate (oiled, 0.57 N·m). | DIN 912 12.9 black kit, has 20 x M2.5x16 | 1 / kit | [B0GSXC241N](https://www.amazon.fr/dp/B0GSXC241N) | 300 pcs | 9.09 |
| F02 | M2 x 4 cone-point set screw | BoltHold stop: sets the foot height over the bolt. | M2x4 cone point, stainless (S6) | 1 / 20 | [B08KH8PZ7B](https://www.amazon.fr/dp/B08KH8PZ7B) | 20 | 8.92 |
| F03 | E-clip DIN 6799 size 1.5 | Holds the BoltHold arm on its pivot. | DIN 6799 assortment; check RS 1.5 is in it | 1 / kit | [B0CNQ2X45N](https://www.amazon.fr/dp/B0CNQ2X45N) | 300 pcs | 11.50 + 13.30 shipping |
| F04 | M3 screws, nuts, washers (and the shared kit) | General M3 fixing (trigger halves, clamps, BoltHold bracket); the kit also gives M4x8, M6x16 and the nuts and washers of F05 and F07. | 12.9 black kit M3-M6, 8/12/16/20 mm; M3x30 12.9 x70 cut to 25; M3x8 countersunk 10.9 (S7) | 37 / 3 packs | [kit B09DPF562R](https://www.amazon.fr/dp/B09DPF562R), [M3x30 B0DY786PDJ](https://www.amazon.fr/dp/B0DY786PDJ), [M3x8 csk B0DKSH5G4R](https://www.amazon.fr/dp/B0DKSH5G4R) | 720 + 70 + 100 | 14.99 + 10.98 + 8.49 |
| F05 | M4 screws | Riser, handle and plate bolts; 2 x M4x12 countersunk 12.9 hold the tensioner on the riser lip. | M4x14 12.9 x50; M4x30 12.9; M4x12 countersunk 12.9; M4x18 cut from kit M4x20 | 51 / 3 packs + kit | [M4x14 B0F1XK383Z](https://www.amazon.fr/dp/B0F1XK383Z), [M4x30 B0GDTBCLJ3](https://www.amazon.fr/dp/B0GDTBCLJ3), [M4x12 csk B0GYPYBN1K](https://www.amazon.fr/dp/B0GYPYBN1K) | 50 + 20 + 50 | 10.06 + 10.45 (variant) + 15.79 (variant) |
| F06 | M5 x 50 | Bottom limb retainer bolts. | DIN 912 black carbon steel; grade not stated: check the 12.9 head marking | 2 / 50 | [B0G58MJRLF](https://www.amazon.fr/dp/B0G58MJRLF) | 50 | 11.98 |
| F07 | M6 x 20 countersunk | Tensioner knob (DRY-FIX: M6x20 countersunk, 5 mm nut engagement); M6x16, nuts and washers come from the F04 kit. | M6x20 countersunk A2 (A2-70 allowed for the knob) | 2 / 5 | [B0DFYNH9BL](https://www.amazon.fr/dp/B0DFYNH9BL) | 5 | 6.42 |
| C01 | Loctite 638 10 ml | Retains the pins bonded into the plates. | 638 | 1 / 1 | [B01N5WAZV5](https://www.amazon.fr/dp/B01N5WAZV5) | 10 ml | 21.90 |
| C02 | Loctite 243 | Locks the BoltHold set screw and the eccentric bushes. | 243 | 1 / 1 | [B00D1KV23U](https://www.amazon.fr/dp/B00D1KV23U) | 5 ml | 9.99 |
| H01 | Wood-handle sleeves (optional) | Only if the handles are wood: steel sleeves round the cross bolts. M4 nyloc nuts and the M6 insert are not priced. | tube 6 x 4, 304 | optional | [B09ZV6ZJSF](https://www.amazon.fr/dp/B09ZV6ZJSF) | 2 x 250 mm | 8.99 |

Not sourced: the M3 x 4 and M5 x 4 POM spacers (cut from scrap POM).

## Order B2: Amazon.de (one item)

| ID | Part | Purpose and mechanism | Spec to buy | Qty need / buy | Link | Pack | Price TTC |
|---|---|---|---|---|---|---|---|
| P16 | Dowel 5 x 33 | Rear carriage pin: carries the string load into the slider plates. | Ganter DIN 6325 5 m6 x 36 steel, ground to 33 (S4) | 1 / 10 | [B0D3F9TJ2D](https://www.amazon.de/dp/B0D3F9TJ2D) | 10 | 10.92 + 4.86 shipping to France |

## Order C: Schraubenluchs.de (Germany, ships to France in 4-6 working days)

All four are Reyher DIN 6325 m6 hardened steel (DIN 6325 is replaced by ISO 8734, same pin). Prices read on each
variant page on 2026-12-14, "inkl. 20 % USt", the same VAT rate as France. The shop does not publish a shipping rate
for France (its table lists only Austria, 20.00 €): 20.00 € is assumed, to be confirmed at checkout.

| ID | Part | Purpose and mechanism | Spec to buy | Qty need / buy | Link | Pack | Price TTC |
|---|---|---|---|---|---|---|---|
| P10 | Dowel 3 x 24 | Pivot pins of the nut, sear and trigger, bonded into the plates; the parts turn on them. | DIN 6325 / ISO 8734 3 m6 x 24 hardened | 3 / 100 | [art. 60800340050-100](https://www.schraubenluchs.de/index.php?a=442899) | 100 | 5.99 |
| P13 | Dowel 3 x 27 | Crank pin of the cocking lever. | 3 m6 x 28, ground to 27 (S4) | 1 / 100 | [art. 60800340052-100](https://www.schraubenluchs.de/index.php?a=442901) | 100 | 8.02 |
| P14 | Dowel 3 x 33 | Lever pivot and front carriage pin (2 in the 12-07 BOM). | 3 m6 x 40, ground to 33 (S4) | 2 / 500 | [art. 60800340055-500](https://www.schraubenluchs.de/index.php?a=442904) | 500 | 35.52 |
| P17 | Dowel 6 x 25 | The 6x25 dowels of the cams. | 6 m6 x 26, ground to 25 (S4) | 2 / 100 | [art. 60800340106-100](https://www.schraubenluchs.de/index.php?a=442955) | 100 | 10.40 |

The same range has 5 m6 x 36 at 10.85 € / 100 ([art. 60800340090-100](https://www.schraubenluchs.de/index.php?a=442939)):
P16 can move here from Amazon.de, which drops one order and saves 4.93 € (see Decisions in `docs/handoffs/HW-BUY.md`).
The DIZA listings on amazon.fr were "Currently unavailable" again on 2026-12-14; if they come back, P10-P17 can return
to order B.

## Order D: 123roulement.com (France)

| ID | Part | Purpose and mechanism | Spec to buy | Qty need / buy | Link | Pack | Price TTC |
|---|---|---|---|---|---|---|---|
| P23 | Needle rollers Ø1 x 4.8 | Nine needles under the sear roller, so it rolls on the nut instead of sliding. | NRA-1X5.80 (Ø1 x 5.8), ground to 4.80 (S9) | 9 / 12 | [NRA-1X5.80](https://www.123roulement.com/accessoires/billes-aiguilles/aiguilles/nra-1x5.80) | per piece, 1.09 (1-19); generic brand, grade not stated | 13.08 |

Shipping: not published on the shop's delivery page (Colissimo, 2-3 days); the La Poste 2026 rate for a 250 g parcel
to a home, 5.49 €, is assumed.

## Open: silver steel Ø4 (optional)

| ID | Part | Purpose and mechanism | Spec | Qty | Status on 2026-12-14 |
|---|---|---|---|---|---|
| P25 | Silver steel Ø4 h8, 330 mm | Stock for the cross-bolt safety, if Gabriel turns and hardens it himself. | 1.2210, annealed | 1 | No shop selling to private buyers shows a price (amazon.fr/.de, French searches). Lead: [Ameco 115CrV3 Ø4 h9 x 500](https://eshop.ameco.cz/products/en/1630/559/g1433/64700400/), prices after login. A hardened m6 dowel is no substitute: m6 in an H7 hole is a transition fit and the bolt must slide. |
