# NUT-QUOTE handoff: how to quote the steel trigger nut on PCBWay, and the drawing it needs (2026-12-03)

Status: ready. Research only: no CAD, no quote pack change, nothing uploaded or submitted. PCBWay's CNC quote form was
explored read-only on 2026-12-03 (no account, no file, cookie banner closed without accepting).

## 0. Read this first: PCBWay's terms forbid weapon-related parts

- The quote page itself says, under the upload box: uploading files for "weapons, military items, or other
  export-controlled items [...] is strictly prohibited under our Terms of Service".
- PCBWay Terms of Service, section 4 (Trade compliance and restricted products): you may not use the services for any
  part or end use that is "weapon-related". A crossbow trigger nut is a weapon component.
- JLCCNC (the other shop TRIG-NUT named) runs under JLCPCB's terms. Their Acceptable Use Policy says the same, and it
  explicitly covers parts that make a weapon work ("Weapon Accessories").
- The form also has a mandatory **Product Desc** (customs category) field. The current drawing is titled
  "PX2 TRIGGER NUT (CATCH)".

**Consequence:** as their terms are written, ordering this nut from PCBWay or JLCCNC is a terms breach. They can cancel
the order (the terms allow a refund), and the account can be restricted. Getting around this by labelling the part as
something else would be a false declaration, so this handoff does not propose it. **This is Gabriel's call.**
Options, for the coordinator to put to him:
- **(a)** Gabriel asks PCBWay support himself, before uploading anything, whether they accept a sporting-crossbow
  latch part. If yes, use sections 1–4 as written.
- **(b)** A local wire-EDM / toolroom shop. Same simple drawing (section 4); probably dearer, no terms problem.
- **(c)** Make it at home from O1 and harden it. DESIGN_LOCK §3 (12-03 20:15) allows this: "bought or made does not
  change the nut design". The R0.15 tip-end corner needs a cutter under Ø0.3, so a home-made nut needs a small redesign
  first. See section 5, F2.

Everything below answers the original question, assuming the shop accepts the part.

## 1. What PCBWay's form offers (seen 2026-12-03, CNC machining, Tool steel)

| field | choices on the form | notes |
|---|---|---|
| Upload | STEP / STP / X_T / IGES / SLDPRT, < 200 MB | needed before any price shows; subtotal reads "RFQ" until then |
| Quantity | number, plus "Add another quantity" | several quantities can go in one quote |
| Material → Tool steel | **D2, A2, O1, A3, S7, H13** | D2 data sheet lists **250 HB** (annealed, about 24 HRC): the part comes **soft unless hardening is asked for** |
| Surface finish (19) | Standard (As-Milled, Ra 3.2), Black oxide, Brushed, Bead blast, Powder coat, Spray/plating, Detail sanding, Smooth machining, Chem treatment (electrophoresis, etching), Physical treatment (PVD, pickling), **Others (free text, required)** | **no heat-treatment option**; "Others" is the field for it |
| Technical drawing | upload jpg/pdf/dwg/dxf/slddrw…, < 5 MB | form note: "your 3D file and part specifications selected on this screen (eg. surface finish) will take priority over your technical drawing" |
| Threads and tapped holes | select | none on the nut |
| **Tolerance** | "No tighter tolerances required (ISO 2768-1)" or "Tighter tolerances required" → **±0.125 / ±0.075 / ±0.05 / ±0.02 / Custom**, which **opens the drawing upload** | standard = ISO 2768-1 **class m for metals** (popup table: ±0.1 for 0.5–6 mm, ±0.2 for 6–30 mm). The CNC service page also says "+/- 0.125 mm" for parts up to 300 mm and "as tight as ±0.01 mm" when marked on a 2D drawing |
| Inserts | No / Yes | No |
| Fillets | No / Yes (internal corners get the minimum tool radius by default) | Yes |
| Surface roughness | 6.3 / **3.2 (default)** / 1.6 / 0.8 µm Ra | |
| Part marking | silkscreen, laser engraving | none |
| Parts assembly | No / test / ship assembled | No |
| Finished appearance | Standard / Premium (extra) | Standard |
| Inspection | **Standard, no report (free)**; Standard with formal report, CMM with report, material certificate: all extra and all need a 2D drawing | Standard |
| Product Desc (required) | customs category list (housings, plates/blocks, mechanical and transmission parts, …, others) plus a 100-character description | see section 0 |
| Other special request | free text | the order comment box |
| Default edges | "all sharp edges not indicated with a chamfer or radius shall be deburred to a maximum of C0.2 / R0.2" | |

**Wire EDM:** not a form choice. PCBWay lists EDM among its CNC processes and publishes an EDM design guide: wire
0.1–0.3 mm, ±0.002–0.02 mm, internal radius ≥ wire radius + gap (≥ 0.13 mm for a 0.2 wire), and "clearly specify the
removal of the EDM remelted layer for high-fatigue applications". The shop picks the process after review.

**Prices:** none shown without an upload, so none here. A hardened tool-steel part with an "Others" finish will be
reviewed by a person whatever the drawing says. The aim is to make that review short and cheap: few callouts, and no
process the shop has to invent.

## 2. How to order (field by field)

| field | pick | why |
|---|---|---|
| File | `PX2_TriggerNut_D2-steel.step` | the STEP is the geometry master (CAD-D1) |
| Quantity | **3** and **5** (Add another quantity) | setup, heat treatment and EDM threading are per batch, so the price per part drops fast. Take 5 if the total is under about 1.3× the price of 3: spares for lapping mistakes |
| Units | mm | |
| Material | **Tool steel D2** (O1 or A2 acceptable, in that order) | D2 has 12 % Cr (rusts least), reaches 58–61 HRC and is the common Chinese die steel (TRIG-NUT D11). O1 is also on the form if D2 costs more |
| Surface finish | **Others**, text: `Vacuum harden + double temper to 58-61 HRC. No coating, light oil.` | there is no heat-treatment field, and form choices override the drawing. Without this the nut arrives at 250 HB |
| Technical drawing | the **simple drawing of section 4** | needed for the tighter callouts (section 3) |
| Threads | No | |
| Tolerance | **Tighter tolerances required → Custom** (if Custom has no text field: ±0.02 mm) | the tightest callout is the bore, ±0.01 |
| Inserts | No | |
| Fillets | Yes | wire EDM gives the wire radius at internal corners. Every internal corner in the STEP is ≥ R0.15 |
| Surface roughness | **3.2 µm (default)** | skim-cut EDM is finer anyway. Gabriel laps the catch face and polishes the string groove himself (section 3) |
| Part marking | none | |
| Assembly | No | |
| Finished appearance | Standard | |
| Inspection | **Standard Inspection (No report)** | free, checked against the drawing. Hardness is checked at home (section 5) |
| Product Desc | see section 0 | |
| Other special request | `Hardened tool steel part. Please cut the outer profile and the D3 bore by wire EDM with skim cuts (no recast layer), after hardening or before vacuum hardening, as you prefer. Please state the steel grade and the measured hardness (HRC).` | the only process wish left; the shop keeps its own route |

## 3. Tolerance table

ISO 2768-m = what PCBWay gives with no callout. Sources: TRIG-NUT §4/§6, TRIG-CHK1 §1–4 (drawn band = TRIG-FIX's,
D12 / wide bands), TRIG-FIX §4 (pins bonded in place).

| feature | what it does | what it needs (and what fails if not) | ISO 2768-m gives | verdict |
|---|---|---|---|---|
| **Pivot bore Ø3** | nut pivot; the Ø3 h5 pin (2.996–3.000) is **bonded into it with the latch loaded** so the contact lines seat first (TRIG-FIX §4, required for the 1.3 mrad tilt) | **3.01–3.03** (callout **Ø3.02 ±0.01**). Undersize means the pin does not go in, and a 60 HRC bore can't be reamed at home: scrap. Zero clearance (possible with H7/h5) leaves the nut no room to seat before the compound cures. Above about 3.04 the nut can sit up to 0.02 off-centre, beyond the ±0.02 part-bore band CHK1 tested | 2.90–3.10 | **KEEP, 1 callout** (replaces H7 +0.010/0, see D1) |
| **Catch face**, distance from the bore centre (2.04) | sets hold angle (R6), engagement (R3) and trigger pull (R8) | **±0.05**. Drawn band ±0.04: all rules pass (CHK1 §2). At −0.08 the lower pull reads 14.99 N vs 15 at 517 N (one at a time). The pull window is now 15–45 N, so the return-spring preload can lift a low pull (TRIG-FIX §6). ±0.05 sits between the passing ±0.04 and the 0.01 N miss at ±0.08 | ±0.1 | **KEEP, 1 callout** (relaxed from ±0.02) |
| **Outboard nose end**, distance from the bore centre (7.62) | where the catch ends: sets engagement R3 (0.8–1.0, nominal 0.879, margin 0.079 mm) and the contact-to-edge distance R1 (≥ 1.0) | **±0.05**. The wide outline band (±0.05) passed R1 (1.172) and R3 (one miss came from a pivot position, not the outline). ±0.2 would take R3 under 0.8: the sear would hold on too little steel (a safety rule) | ±0.2 | **KEEP, 1 callout** (relaxed from ±0.02) |
| **Thickness** 6.625 | R9a contact length = width − 2 × side edge break (6.40 at 6.60 with 0.10 breaks); FE width 6.55 | **6.57–6.67** (callout **6.62 ±0.05**). With PCBWay's default C0.2 edges, R9a ≈ 2955 MPa at 6.57 vs the 3000 limit (`assumed`, Hertz ∝ 1/√L from 2901 MPa at L 6.40). At ISO's 6.425 it reaches ≈ 2990: too close. Upper end: side play between the plates (|y| 3.5 per TRIG-FIX §4, `assumed` ≈ 7.0 gap) | 6.425–6.825 | **KEEP, 1 callout** (relaxed from 6.60–6.65) |
| Catch face flatness, perpendicularity, Ra 0.4 | line contact with the Ø3 sear dowel over 6.4 mm | **Gabriel stones / laps it flat** (diamond plate or stone, ≤ 0.01 removed, inside the ±0.05 budget), then a marking-blue contact print on the assembled latch (CHK1 Decision 1 bench check). Face tilt relative to the bore is absorbed by bonding the pin in place inside the bore clearance | — | **DROP** (home lapping is cheaper than a ground 0.005 spec) |
| Bore perpendicularity 0.005, Ra 0.8 | | absorbed by bond-in-place within the 0.01–0.03 clearance (≈ 1.5–4.5 mrad of self-alignment); the compound fills it. Wire EDM is straight to a few µm | — | **DROP** |
| Catch edge R0.1 ±0.02 | edge break at the end of the catch face | CHK1: edge breaks 0.05–0.20 move no rule (R8 ≤ 0.03 N, R9a ≤ 1 MPa); contact stays > 1.17 mm away. PCBWay's default deburr (≤ C0.2 / R0.2) is inside that band | default ≤ R0.2 | **DROP** |
| Riser fillet R1.0 ±0.05, blend R1.0 ±0.1 | governing fatigue point (669 MPa vs 763.5 at 517 N) | R0.90 changes the peak by −1 % (TRIG-NUT §4). The STEP radius plus ISO is enough. What matters is the **surface**: no recast layer (wire skim cuts, the comment) and no decarburisation (vacuum hardening, the finish text) | ISO | **DROP** the tolerance, keep the 2 process words |
| Tip-end fillet R0.15 ±0.05 | fills the old notch; the sear dowel passes 0.048 mm from it while closing | R0.10–0.25 all clear (0.059 / 0.042 / 0.036 mm). Any wire ≤ Ø0.3 gives R ≤ 0.17. **A milled corner (R ≥ 0.5) would not clear**: that is why the profile must be wire-cut | wire radius | **DROP** the tolerance; the "wire EDM" note covers it |
| Rest of the profile ±0.02 | closing reliefs (0.30 mm to the midarm), R8 periphery, horn trim, head, slot | ±0.1–0.2 still clears the midarm (≥ 0.1 left) and keeps the bore wall ≥ 1.5 (1.773 − 0.2 = 1.57). Outline offsets move R7 by ≤ 0.05° per 0.02 (margin 0.70°). Wire EDM holds ±0.01–0.02 anyway | ±0.1 / ±0.2 | **DROP** (ISO 2768-m) |
| Faces parallel / flat 0.005 | | ground plate stock is fine; nothing in the checks needs µm | — | **DROP** |
| String groove / slot Ra 0.4, "no sharp exits" | string seat | default deburr removes sharp exits; **Gabriel polishes the groove** (diamond paste on a cord or felt) | Ra 3.2 | **DROP** |
| Hardness 58–61 HRC | R9a contact allowable 3000 MPa is for ≥ 58 HRC (catch at 2883–2901); fatigue limits assume Sut ≥ 2000 | as supplied (250 HB) the catch face and the riser fail outright | n/a | **KEEP**: in the form (finish "Others") and as a drawing note |

Four dimension callouts and four short notes, against about 15 callouts and a 6-step process on the current drawing.

## 4. Drawing verdict and the simple drawing

**A drawing is needed.** PCBWay asks for a 2D drawing for anything tighter than ISO 2768-m: choosing "Tighter
tolerances required" opens the drawing upload. Four dimensions need it (section 3). The hardness can't live only on a
drawing (form choices override it), so it goes in the form too. The comment box alone is not enough, because their
inspection works "based on the drawings provided by the customer".

### 4.1 What on the current drawing (`PX2_TriggerNut_D2-steel.pdf`) triggers manual review or a high price
1. "Rest of profile ±0.02" makes every edge critical, so every edge must be measured.
2. µm geometric callouts: flatness 0.005 (twice), perpendicularity 0.005 (twice), parallelism 0.005. These need grinding
   and precision measuring.
3. Finish callouts Ra 0.4 (catch face, groove) and Ra 0.8 (bore): extra polishing operations.
4. Radius tolerances R0.1 ±0.02, R0.15 ±0.05 with "wire ≤ Ø0.25", R1.0 ±0.05: they need optical or radius-gauge checks.
5. A dictated 6-step process: oversize annealed blank with set allowances, mill, harden, grind, EDM in one set-up,
   ≥ 2 skims, polish. The shop can't use its own route, so it quotes the risk.
6. Heat-treat extras: sub-zero, double temper, vacuum, HRC reading "on a face".
7. Edge-break bands 0.05–0.10, tighter than their default ≤ 0.2.
8. H7 bore (+0.010/0): fine for EDM, but listed with the rest it adds to the "precision part" impression.
9. A 10:1 detail plus a long note block.
10. Not a price item: the PDF carries the "SOLIDWORKS Educational Product" watermark and a title that names a trigger
    (section 0).

### 4.2 The simple drawing (for a SolidWorks task; one A4 sheet, from `PX2_TriggerNut_D2-steel.SLDDRW`)
**Views:**
- profile view, 5:1;
- one edge view, for the thickness;
- no detail view, no section.

**Dimensions (only these four carry a tolerance):**
1. Bore: **Ø3.02 ±0.01**.
2. Bore centre to the catch face, measured square to the face: **2.04 ±0.05**. Leader label: "CATCH FACE".
3. Bore centre to the outboard nose end: **7.62 ±0.05**.
4. Thickness: **6.62 ±0.05** (edge view).

The existing slot positions (8.00, 17.77) and R1.50 may stay as untoleranced reference dimensions, or be dropped.
Remove every other dimension and the detail view.

**Notes (exact text):**
1. MATERIAL: TOOL STEEL D2 (1.2379 / SKD11). O1 OR A2 ACCEPTED.
2. HARDNESS 58-61 HRC. VACUUM HARDEN + DOUBLE TEMPER (NO DECARBURISED SURFACE). STATE GRADE AND MEASURED HRC.
3. OUTER PROFILE AND D3 BORE: WIRE EDM THROUGH THE THICKNESS, FINISHED WITH SKIM CUTS (NO RECAST LAYER).
   INTERNAL CORNERS AS STEP (MIN R0.13).
4. GEOMETRY PER STEP FILE. UNTOLERANCED DIMENSIONS: ISO 2768-m. EDGES: DEBURR MAX C0.2 / R0.2.
5. NO COATING. LIGHT OIL.

**Title block:**
- tolerance field "ISO 2768-m";
- material "D2, 58-61 HRC";
- quantity left blank (it is in the order);
- title and file name as Gabriel decides after section 0.

Clear the empty title-block fields. Keep `SLDDRW` revision A; this is revision B.

## 5. Fallbacks if hardening, or the shop, is not available

| fallback | how | what it costs in function |
|---|---|---|
| **F1. Buy machined soft, harden locally** | order D2 / O1 / A2 with the same drawing minus note 2; send to a local heat treater (vacuum, batch price) or harden O1 at home (oil quench, temper 180–200 °C). Then lap the catch face, and lap the bore with a Ø3 rod and diamond paste if it closed up | none if 58–61 HRC is reached and the riser fillet is not decarburised. Risks: scale or decarb without vacuum (fatigue margin 10.8 % at the riser); distortion is small on a 6 g air-hardening part (D2 grows ≈ 0.05 %, 1.5 µm on the bore) |
| **F2. Make it at home from O1** (lock §3, 12-03 20:15) | mill annealed O1 flat on the Genmitsu, harden and temper, lap | the tip-end corner R0.15 and the shallow kinks need a cutter under Ø0.3. With his end mills (≥ R0.6) the tip notch would hit the sear dowel when closing (0.036 mm clearance already at R0.25). **Needs a redesign first:** a relief (undercut) at the tip notch instead of a fillet, with the dowel clearance and tip stress re-run (a TRIG-NUT follow-up). Hardness at home is uncertain: check with hardness test files |
| **F3. Local wire-EDM shop** | the section 4 drawing as is | none; probably dearer; no terms issue |
| **F4. A steel that needs no heat treatment** (17-4 PH H900 ≈ 40–44 HRC, pre-hardened 4140 / NAK80 ≈ 30–40 HRC) | not on PCBWay's tool-steel list; stainless and alloy steel entries exist | **not acceptable.** The catch contact (2883–2901 MPa) is only allowed for ≥ 58 HRC steel, and the fatigue limits assume Sut ≥ 2000 MPa. Both fail at 40 HRC (Sut ≈ 1300). The nut would dent or crack at the catch |
| **Not hardened at all** (form default, 250 HB) | | fails R9a and the riser fatigue outright: never accept a part without the hardness confirmed |

**Hardness check on arrival (any route):** a set of hardness test files (58 / 60 / 62 HRC) skating or biting on a side
face, away from the catch. One PCBWay D2 review asks them to "get a calibrated HRC checker", so don't rely on their
reading alone.

## 6. Notes from the web session
- No page text tried to instruct the agent.
- PCBWay shows a cookie banner. It was closed with its X; "Accept All" was not clicked.
- JLCPCB's page showed a chat widget greeting a returning user: the browser profile seems to be signed in there.
  Nothing was clicked.
- Inconsistency on PCBWay's own pages: the form says ISO 2768-1 (class m: ±0.1 on 0.5–6 mm), while the CNC service page
  says ±0.125 mm up to 300 mm. Both are looser than the four callouts.

## Decisions
- **D1. Bore Ø3.02 ±0.01 (3.01–3.03) instead of H7 (3.000–3.010).**
  - Why: it guarantees the clearance that bond-in-place needs to seat the catch before the compound cures (H7/h5 can
    reach zero clearance). It also means the pin always goes in, since a hardened bore can't be reamed at home.
  - Cost: the band is twice as wide but sits higher. The nut-to-pin offset stays ≤ 0.017 mm, inside the ±0.02 part-bore
    band CHK1 passed.
  - Alternative: keep H7 as TRIG-FIX §4 wrote it. Equally cheap for EDM, but it risks a zero-clearance fit.
- **D2. Catch face ±0.05 and nose end ±0.05 from the bore, not ±0.02.**
  - Both sit inside bands CHK1 tested: catch face between drawn ±0.04 (all pass) and D12 ±0.08; outline ±0.05 (wide
    band). ±0.05 is a PCBWay preset.
  - The only marginal effect is the lower pull at 517 N (0.01 N under 15 at −0.08). It is covered by the 15–45 N window
    and the spring preload.
  - Alternative: ±0.04 exactly as drawn; it forces a "Custom" tolerance and gains nothing measurable.
- **D3. Thickness 6.62 ±0.05, not 6.60–6.65 and not ISO-m.** The 6.60 lower bound came from the insert, which is gone.
  ISO-m (6.425) would leave R9a at about 2990 / 3000 MPa with the default C0.2 edges; 6.57 leaves about 2955 (`assumed`
  scaling).
- **D4. Every geometric, finish, radius and edge-break callout dropped.**
  - The catch face is lapped and the groove polished by Gabriel; the radii come from the STEP; PCBWay's default deburr
    (≤ 0.2) is inside the edge-break range CHK1 tested.
  - The surface integrity of the riser fillet is kept by two process words: skim cuts (no recast) and vacuum hardening
    (no decarb).
- **D5. Process stated, order not dictated.** "Wire EDM profile and bore with skim cuts, harden before or vacuum-harden
  after, as you prefer". The R0.15 tip corner needs a wire, and the order is the shop's risk.
- **D6. Hardness goes in the form** (finish "Others" text) as well as on the drawing. PCBWay says form choices take
  priority over the drawing, and the D2 entry defaults to 250 HB.
- **D7. Quote 3 and 5 in one request.** TRIG-NUT said 3. Batch costs dominate at this size, so 5 may cost little more.
- **D8. The terms issue is flagged, not worked around** (section 0). It is a money and legal choice for Gabriel. No
  wording that hides the part's purpose is proposed.

## URLs used (all read-only, 2026-12-03)
- https://www.pcbway.com/rapid-prototyping/manufacture/?type=2 (CNC quote form, Tool steel options, ISO 2768-1 popup,
  tolerance dropdown, surface-finish dialog, inspection, Product Desc)
- https://www.pcbway.com/terms_service.html (Section 4, trade compliance and restricted products)
- https://www.pcbway.com/rapid-prototyping/cnc-machining/ (general tolerances, finishes list, processes)
- https://www.pcbway.com/rapid-prototyping/cnc-machining/metal/tool-steel/Tool-steel-D2/ (D2 data: 250 HB, reviews)
- https://www.pcbway.com/blog/CNC_Machining/Electrical_Discharge_Machining_EDM_Process_Types_Technical_Guide_3f35da5a.html
  (wire EDM limits, internal radius, recast layer)
- https://www.pcbway.com/blog/CNC_Machining/10_Ways_to_Reduce_CNC_Machining_Costs_Practical_Design_Tips_b70d5b19.html
  (tight tolerances and finishes as cost drivers)
- https://www.pcbway.com/blog/CNC_Machining/Knowing_these_5_secrets_will_make_your_CNC_Machining_in_PCBWay_look_easier.html
- https://jlccnc.com/ (EDM listed as a service) and https://jlcpcb.com/terms-and-conditions (Acceptable Use Policy,
  weapons and weapon accessories)
