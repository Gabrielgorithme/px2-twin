# HW-BUY: hardware shopping list (sessions 1-3, 2026-12-14)

## Plain summary

- **What's on the list.** Every spring and bought hardware part of Prototype 2: 33 lines in
  `docs/procurement/SHOPPING_LIST.md` and `shopping_list.csv`. Each line has its purpose, spec, quantity, link, pack,
  price and the spring forces the sims need. The tools are a separate list (`TOOLS_LIST.md`, `tools_list.csv`).
- **Prices (session 3).** Read on 2026-12-14 on amazon.fr and amazon.de in a headless Chrome. No account, cart or
  personal data was used.
  - Amazon.fr basket: **279.42 €** incl. shipping (only one line pays shipping, 13.30 €), plus 16.64 € optional.
  - Amazon.de: **15.78 €** (one dowel, 5 x 36, incl. shipping to France).
  - Tools: **158.19 €** for all eight; 79.73 € for the three that can't be skipped.
  - AliExpress: nothing. The trigger spring is on Amazon.fr too.
- **Still open: six lines, one European order.** These are the hardened dowels 3x24, 3x28, 3x35 and 6x26, the
  1 x 4.8 needle rollers and the Ø4 silver steel. Their Amazon listings (fr and de) have no offer today. The European
  shops that may stock them (Galaxus, Rubix, 123roulement) refuse automated reads. Gabriel or a session with a real
  browser has to read those prices. Ordering isn't urgent: Prototype 2 is months of machining away.
- **Springs: none of the three can be bought exactly as designed.**
  - Trigger spring: no 0.7 x 3.8 spring is sold (Amazon and AliExpress searched again). A 0.7 x 4.0 long spring cut to
    length gives the same force, but the trigger halves' spring channel must widen 3.9 → 4.3.
  - Sear spring: a stock 1.2 mm 3-coil spring fits once its legs are bent. It is 12.5 % less stiff and still passes.
  - Bolt-hold spring: as specified (3 coils) it is 0.5 mm too long for its gap. Two coils hand-wound from 1 mm piano
    wire fit and give the same holding force.
- **Other swaps.** Small dowels in hardened stainless ISO 8734 (stronger than the lock assumes). A few screws are cut
  to length or bought in a lower grade where no load case asks for 12.9. Nothing was applied to the CAD, the twin or a
  test.

Labels: spring forces and torques are from the sims (TRIG-HW, BOLT-G: `simulated`). Substitute spring rates and
stresses are hand calculations (`assumed` material: G 81.5 GPa, E 206 GPa, Rm from EN 10270-1 DH). The bolt-hold coil
size and gap were measured on the CAD mesh `data/meshes/px2_2026-12-12/px2.glb`. Prices were read on the pages
(`measured`, 2026-12-14). Three of them are the listing's default variant (P02, F05 x2), marked "variant".

## Required spring forces (from the sims)

| Spring | Requirement | Source |
|---|---|---|
| Trigger return (compression) | 20.8 N at L 24.66 = 150.3 N·mm at rest (arm 7.23); 29.3 N at L 21.87 = 211.6 N·mm at 22.1° | TRIG-HW §4.3; twin preset 150 |
| Accepted band | 18.0-31 N at L 24.66 (130-225 N·mm). Low end: TRIG-HW's 32 N·mm rerun drops the R8 floor 15.58 → 12.2 N, which is 0.0286 N per N·mm, so 15.0 N needs ≥ 130 N·mm. High end: +2.6 N of pull keeps the maximum 29.0 + 2.6 = 31.6 N, under the 45 N window | derived here |
| Sear (torsion) | spring 34.6 N·mm at latch = sear closing 28.1; 101.7 at −30°; must beat the trigger's cocking push (design ratio 1.52) | TRIG-HW §4.2-4.3 |
| Bolt-hold (torsion) | 66 N·mm on the stop (foot 1.50 N); 92 N·mm at 6.85° lift | BOLT-G §3.3 |
| Detent wires | Ø0.8 safety leg 12.0 free, about 9 N; Ø0.5 trigger detent 6.6 leg | SAFE-NEW, CAD-D5 |
| Nut spring | none (the string drives the nut both ways) | TRIG-HW §4.3 |

## Decisions

1. **Trigger spring De 4.0 cut to 22.4 active coils, with the channel widened to 4.3 (S1).**
   - No 0.7 x 3.8 stock spring was found on Amazon, AliExpress, RS or Gutekunst. A 0.7 x 3.5 spring would need 36.6
     active coils for 3.04 N/mm and would go solid (27.0) above the 21.87 working length.
   - De 4.0 gives the same L0 31.5 and rate 3.04 N/mm, τ 955 MPa = 0.39 Rm, solid 17.1.
   - Alternatives: a custom spring from a French spring maker (quote only, minimum batch, against Gabriel's order of
     sources); keeping the 3.9 channel (a 4.0 spring would bind).
   - If a 0.7 x 3.8 turns up while prices are read, it wins and the CAD change goes away.
2. **Sear spring: a stock 1.2 mm 3-coil 180° spring, OD 6 (S2), with hand-winding to the exact design (Di 3.0) as the
   fallback.**
   - Rate −12.5 %. With the latch torque set by the leg bend, the estimated closing torque at −30° is 92 N·mm, a ratio
     of 1.38 to the cocking push (it must be > 1). This assumes the torque scales linearly with rate.
   - Bench test 7 (TRIG-HW, latch on cocking) checks it.
3. **Bolt-hold spring: 2 coils hand-wound from Ø1.0 piano wire (S3).**
   - Measured on the CAD mesh: the coil is Di 3.5, D 4.5, 2.89 long in a 3.5 gap between the ear and the arm. Three real
     close-wound coils of 1.0 wire are 4.0 long and do not fit.
   - Two coils: 6.24 N·mm/°, 66 N·mm on the stop, 108.8 at full lift, σ 1328 MPa = 0.60 Rm, lift push 3.7 N (was 3.1).
   - Stock springs come only in 3/6/9 coils.
   - Alternative: widen the gap by thinning the ear or the arm (more CAD, no benefit).
4. **Non-standard dowel lengths (27, 33, 7.5, 33 for Ø5, 25, roller axle 7) are bought at the next standard length and
   ground (S4).**
   - No CAD change. Hardened ISO 8734 is kept everywhere (lock §4).
5. **BoltHold pivot cut from soft Ø2 304 rod (S5).**
   - A hardened dowel can't be grooved for the e-clip with hobby tools, and the pivot carries under 4 N.
6. **Bought screws are 12.9 black alloy steel, with three exceptions where the lock asks nothing (session 3).**
   - 12.9 matches the CAD's "Alloy Steel" and HANDLES' 12.9 requirement for the M4x12 countersunk screws (margin 2.16
     against 1.26 in 8.8). Those stay 12.9.
   - Exceptions: the M3x8 countersunk in 10.9 (S7); the M6x20 countersunk knob screws in A2 (the F07 spec already allows
     A2-70); the M2x4 stop set screw in stainless (S6). The M5x50 listing doesn't state its grade: check the head
     marking.
   - Head types follow the BOM names. Socket head is assumed where the name doesn't say.
7. **The knob screws are M6x20 countersunk (DRY-FIX), not the CAD's M6x16.**
8. **Plunger cut from a Ø2.8 HSS drill shank.** This is the TRIG-HW "drill blank" made from something sold on Amazon.
9. **Trigger spring bought on Amazon.fr, not AliExpress (session 3).**
   - The Amazon.fr listing B0DGQBSWB2 is the same S1 spring (spring steel, d 0.7 x OD 4 x 300 mm, 2 pieces, 9.08 €), so
     Gabriel's order (Amazon first) puts it there. Order A (AliExpress) is now empty.
   - AliExpress was searched again for 0.7 x 3.8: only 300 mm long springs in OD 3-6 and SUS304 short springs. S1 stands.
10. **Small dowels in 1.4034 hardened and ground ISO 8734 (S8), not steel type A.**
    - The DIZA steel family the session 1 links pointed to has no offer on Amazon.fr (12-14). The 1.4034 family
      (B082M3DCJT, 7.40 € per 10, every size) is ISO 8734 type C, 460-560 HV, about Rm 1500-1800 MPa, which is above the
      1300 MPa the lock (§4, dowel line) and TWIN-12 use. So it meets the lock's "hardened ISO 8734" rule.
    - It covers P11, P12, P15, P18, P20, P21, P22. One 3x10 pack serves P12 and P15. One 2x11 pack serves P18 and P22.
    - Alternatives: AliExpress GB119 "45#" hardened pins (hardness unstated, not ISO 8734); 304 pins (soft, ruled out by
      the lock).
    - The family has no 3x24, 3x28, 3x35, 5x35 or 6x26. Those go to the open European order (C+D).
11. **The F04 and F05 screws come from one 12.9 M3-M6 kit plus single-size packs; odd lengths are cut down (S7).**
    - The two per-size kits session 1 linked have no offer. The 720-piece 12.9 kit (14.99 €, 8/12/16/20 mm, with nuts
      and washers) covers M3x8, M3x16, M4x8, M6x16 and every nut and washer. Single packs: M3x30 (cut to 25), M4x14,
      M4x30, M4x12 countersunk 12.9. The one M3x4 and one M3x6 are cut from kit M3x8, and M4x18 from kit M4x20.
    - Alternative: one pack per size (about 10 € each, 15 sizes, about 150 €) for parts worth cents.
12. **Prices read with headless Chrome (session 3).**
    - Sessions 1 and 2 had no browser tool, and plain fetches got 503 or 403. The PC's own Chrome in headless mode
      (`--headless=new --dump-dom`, a throwaway profile in the session scratchpad, no sign-in, 30 s timeout per page)
      renders amazon.fr, amazon.de and AliExpress search pages.
    - Galaxus, Rubix France, 123roulement search and eBay.fr still refuse it or return no products.

## Findings for other tasks

- BOLT-G §3.3 says D 5.0 for the bolt-hold spring; the CAD coil is D 4.5 (Di 3.5). Either way, 3 coils don't fit the
  3.5 gap.
- Gutekunst (federnshop.com): "Kein Verkauf an Privatpersonen" (no sales to private individuals). Their prices are net.

## Next steps

Done: every line has a spec, purpose, sim requirement and link; 27 lines and all 8 tools have a price read on the page
(2026-12-14); orders grouped (Amazon.fr basket B, one Amazon.de item B2, one open European order C+D).

Left, all in the open order C+D of `SHOPPING_LIST.md`:

1. Read a price for the hardened ISO 8734 dowels 3x24 (P10), 3x28 (P13), 3x35 (P14) and 6x26 (P17), the INA NRA1X4.8
   needles (P23) and 1.2210 Ø4 silver steel (P25), ideally all from one shop. Try Galaxus first (DIN 6325 3x24 seen in
   a snippet at about 0.44 € each, 100 pcs), then Rubix France or 123roulement. These sites refused headless Chrome and
   plain fetches, so this needs a real browser (the browser pane or Claude in Chrome) or Gabriel.
2. Recheck the DIZA listings on amazon.fr (B086DJN6Z4 and family). If they come back, P10-P17 return to basket B.
3. In the basket, confirm the three "variant" prices (P02 1.2x6 180°; F05 M4x30 and M4x12 countersunk).

To repeat a price read: the scratchpad scripts are not kept. The method is
`chrome.exe --headless=new --disable-gpu --user-data-dir=<scratch profile> --lang=fr-FR --virtual-time-budget=6000
--dump-dom <url>`, run with a 30 s timeout and killed by PID. Prices are in `"priceAmount":` (product pages) or
`a-offscreen` (search cards). Delivery is in `data-csa-c-delivery-price`. "No offer" shows as no `priceAmount`
together with "Actuellement indisponible". Never record the delivery location the page shows.
