# AXLE-BEND: strengths used, with links (read 2026-12-23)

| Steel | Figure | Value | Source | How read |
|---|---|---|---|---|
| 52100 / 100Cr6, martensitic | 0.2 % proof, tension | 1400-2200 MPa ("the higher values correspond to martensite") | [Bhadeshia, Steels for Bearings](https://www.phase-trans.msm.cam.ac.uk/2011/Bearings), Strength section | page text |
| same, quenched, refrigerated, tempered 150 C | yield, 20 C | 1394 MPa | same, Table 5 | page text, by the subagent |
| same | tensile strength | 2150-2450 MPa | same, Strength section | page text |
| same, 61.5 HRC, no bainite, bar 10 x 60 mm | bending strength (elastic figure at fracture) | about 4350 MPa | same, Fig. 19 | read off the plot. The author calls these stresses hard to interpret |
| SUJ2 (= 52100), rotating bending, R = -1 | stress amplitude at 1e4-1e5 cycles | about 1300-1700 MPa | same, Fig. 57b | read off the plot; 1300 at the low end near 25 000-60 000 cycles |
| 52100, hardened, 60 HRC | yield | 295 000 psi = 2030 MPa, test not stated | [McMaster-Carr](https://www.mcmaster.com/grade-52100-steel) | catalogue page, read by the search and by the subagent; my own fetch returned no table |
| bearing steel | fracture, maker's working value | 180 kgf/mm2 = 1765 MPa; NTN itself uses 120 (1177 MPa) for outer rings with shock | [NTN Needle Roller Bearing Handbook 9013/E](https://ntnamericas.com/wp-content/uploads/2020/04/9013E.pdf), 8.2 | PDF text |
| cam-follower studs | permitted bending, static / pulsating / alternating | 140 / 100 / 40 kgf/mm2 = 1373 / 981 / 392 MPa | same, 8.3 | PDF text; studs, not needle rollers: a cautious design value |
| Vanadis 23 (ASP 23 type powder high-speed steel) | bend yield, 4-point, 5 mm round bar | about 2950 / 3150 / 3350 MPa at 60 / 62 / 64 HRC | [Uddeholm data sheet](https://www.uddeholm.com/app/uploads/sites/247/2024/09/Tech-Uddeholm-Vanadis-23-EN.pdf), p. 4 | read off the plot, +-100 |
| same | bend fracture; E | about 5300 MPa at 60-64 HRC; 230 GPa | same | plot; table |
| needle bearings | shaft slope | less than 1/2000 | NTN 9013/E, "Misalignment" | PDF text |
| drawn cups | misalignment | not suited; no guide value given | [Schaeffler](https://medias.schaeffler.us/en/knowledge-center/rolling-bearings/drawn-cup-needle-roller-bearings) | search extract only |

No source gives a bending yield for a 6 mm needle roller itself. ISO 3096 fixes hardness, not strength. So today's axle has a band, not a number.

## The steel chosen (Gabriel 12-23: "Ok if it can reasonably be bought")
One cutting punch DIN 9861 form D, SM 1009, d 6.00 h6 x 100, ASP23 (= Vanadis 23), No. 63814, **22.55 EUR** with VAT, 5 days, shipping not shown ([Scholz Mechanik](https://shop.scholz-mechanik.de/en/Cutting-punch-DIN-9861-D-SM-1009/10285), Germany, sells to
consumers). The 6.00 x 71 is No. 19901, 16.14 EUR. Prices, numbers and delivery read by the coordinator on 12-23; a plain fetch of the page shows only "from 9.47 EUR" and 1-3 days.
- [Scholz catalogue sheet SM 1009](https://shop.scholz-mechanik.de/docs/104642.pdf), p. 87 (PDF read 12-23): shank 64 +-2 HRC, head 50 +-5 HRC, ground h6 (0/-0.008 at 6 mm) up to the head; d 6.00 has a head
  8 wide and 2.23 (+0.2) long with r 1.0-1.5, overall length 100 (+0.5). How far the softer zone runs below the head is **not stated**.
- Length: 26.1 +-0.1 (geometry.json: 26.2 between the bores' floors). 3 x (26.7 + 1.0 cut) = 83 mm from the tip end, so 17 mm by the head is thrown away, against the 10 mm asked.
- Strength at 62 HRC, the low end of the shank's band (Uddeholm plot, four-point bending, 5 mm round, re-read 12-23): bend yield about 3200, **3150 used**; bend fracture about 5350 MPa.
- Fatigue, 25 000 cycles from 0 to maximum: **951.6 MPa**, `docs/hss_fatigue/allowable.json` (audited; M2 high-speed steel at about 63 HRC, ground surface, effective size 2.3 mm; a 6 mm round that
  doesn't turn has 2.2). ASP23 is the powder grade of the same family. No figure for ASP23 itself was found; that it does as well is `assumed`. The shot's 526 MPa gives u 0.55, its highest variation (575) 0.60.
  The [2024 review](https://www.mdpi.com/2075-4701/14/10/1159) gives 1538 MPa for another powder tool steel, with no load ratio or cycle count: not used.
