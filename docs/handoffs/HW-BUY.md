# HW-BUY: hardware shopping list (session 1, 2026-12-14)

## Plain summary

What's done:

- **Parts list.** Every spring and bought hardware part of Prototype 2 is listed, taken from the 2026-12-07 CAD BOM,
  the design lock and the handoffs: 33 lines in `docs/procurement/SHOPPING_LIST.md` and `shopping_list.csv`. Each line
  has its purpose, spec, quantity, a link and the spring forces the sims need.
- **Tools list.** Kept apart: 10 lines in `TOOLS_LIST.md` and `tools_list.csv`.
- **Where to buy.** Almost everything comes from Amazon.fr, the first source on Gabriel's list. Only the trigger spring
  comes from AliExpress. The 1 x 4.8 needle rollers come from a French site: they aren't on Amazon or AliExpress in that
  length. The silver-steel stock for the safety bolt has no source yet.
- **Springs: none of the three can be bought exactly as designed.**
  - Trigger spring: no 0.7 x 3.8 mm spring was found anywhere. A 0.7 x 4.0 long spring cut to length gives the same
    force, but the spring channel in the trigger halves must widen 3.9 → 4.3.
  - Sear spring: a stock 1.2 mm 3-coil spring fits after its legs are bent, at 12.5 % less stiffness, which still
    passes.
  - Bolt-hold spring: as specified (3 coils) it is 0.5 mm too long for its gap. Two coils hand-wound from 1 mm piano
    wire fit and give the same holding force.
- Nothing was applied to the CAD, the twin or a test.

What's not done: the prices. No browser tool was available in this session. Amazon.fr answered automated reads with
HTTP 503, AliExpress pages came back empty, RS France returned 403, and Gutekunst's shop doesn't sell to private
buyers. The links come from public search listings. The VAT-inclusive prices, shipping to France and order totals need
a session with the browser pane or Claude in Chrome (Next steps).

Labels: spring forces and torques are from the sims (TRIG-HW, BOLT-G: `simulated`). Substitute spring rates and
stresses are hand calculations (`assumed` material: G 81.5 GPa, E 206 GPa, Rm from EN 10270-1 DH). The bolt-hold coil
size and gap were measured on the CAD mesh `data/meshes/px2_2026-12-12/px2.glb`.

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
6. **All bought screws 12.9 black alloy steel.**
   - This matches the CAD's "Alloy Steel" and HANDLES' 12.9 requirement for the M4x12 countersunk screws (margin 2.16
     against 1.26 in 8.8).
   - Head types follow the BOM names. Socket head is assumed where the name doesn't say.
7. **The knob screws are M6x20 countersunk (DRY-FIX), not the CAD's M6x16.**
8. **Plunger cut from a Ø2.8 HSS drill shank.** This is the TRIG-HW "drill blank" made from something sold on Amazon.

## Findings for other tasks

- BOLT-G §3.3 says D 5.0 for the bolt-hold spring; the CAD coil is D 4.5 (Di 3.5). Either way, 3 coils don't fit the
  3.5 gap.
- Gutekunst (federnshop.com): "Kein Verkauf an Privatpersonen" (no sales to private individuals). Their prices are net.

## Next steps (status continue)

What's done: parts and specs, requirements, substitutions and their checks, tools, links, grouping plan. Files:
`docs/procurement/*`. The CSVs were generated by a script kept in the session scratchpad; edit the CSVs directly.

What's left (needs the browser pane `mcp__Claude_Browser__*` or Claude in Chrome):

1. Open each `link` in `shopping_list.csv` and `tools_list.csv`. Read the VAT-inclusive price, pack and shipping to
   France, and pick the variant named in `pack` / `spec`. Fill `price_eur_ttc` and `shipping_fr`, and set `date_seen`.
2. Where a link is a search page, pick the first listing that matches the spec, and replace the link with its `/dp/`
   URL.
3. Check whether a 0.7 x 3.8 compression spring exists on AliExpress (decision 1). Check whether a 1.2 mm 3-coil
   torsion spring with OD ≤ 5.4 exists (it would make S2 unnecessary).
4. Check that Rubix France sells to private buyers (P23), and whether it stocks 1.2210 Ø4 silver steel (P25). If not,
   find one European shop for both.
5. Total orders A, B, C (and D) in both markdown files and give the grand total.

### Session 2 (2026-12-14, 00:53-01:10): still no browser

- This session had no browser tool either: no browser pane and no Claude in Chrome.
- Fetching pages by script failed again:
  - amazon.fr /dp/ pages: HTTP 503, twice each.
  - 123roulement.com: HTTP 403.
  - galaxus.at: timed out.
- Only web-search snippets came back. They are leads, not prices read on the page, so none went into the CSVs:
  - **Trigger spring (decision 1).** Searches turned up no 0.7 x 3.8 spring. Long 0.7 x 4.0 springs (120-305 mm) are a
    common stock item (an eBay listing in 304 stainless; the AliExpress variant tables offer OD 4-11). S1 stands.
  - **Hardened 3 x 24 dowels.** Galaxus (AT) lists DIN 6325 3 m6 x 24 hardened at about 0.44 EUR each incl. VAT, in
    packs of 100. Galaxus is a European fallback if Amazon.fr has no DIZA 3 x 24 listing.
  - **Not usable.** The RS PRO 3 x 24 pin (fr.rs-online.com, 5.20 EUR a bag) is mild steel, not ISO 8734 hardened, so
    lock §4 rules it out.
  - **Needles.** 123roulement.com (FR) sells INA NRA needle rollers. No snippet showed the 1 x 4.8 size. It is the
    French fallback to check next to Rubix France (P23).
  - **Rubix France.** No page says whether it sells to private buyers. Still open.
- **What the next session needs.** Steps 1-5 above can only be done with a browser tool enabled. Without one, a
  third session will hit the same wall. The orchestrator should start this task only in a session that has
  `mcp__Claude_Browser__*` or `mcp__claude-in-chrome__*` available.
