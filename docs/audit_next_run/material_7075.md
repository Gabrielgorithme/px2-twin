# 7075-T6: the one design value (2026-12-21)

**Gabriel, 12-21:** his 7075-T6 comes from a marketplace seller: "pick a realistic value and stick to it for the whole
build"; a part that needs more can be cut from stock bought from a more reputable supplier. And: "let's assume all our
7075-T6 is okay and go from there". He judges each plate himself when he deburrs it; no incoming-check procedure is
asked of him.

## The value (lead auditor's pick, his to change)
- **Yield (0.2 % proof): 460 MPa** for every 7075-T6 part. It is the standard's guaranteed minimum for 6 to 50 mm
  plate (table below), which is what "the stock is okay" guarantees. 503 MPa is a typical handbook figure, not a
  minimum; 455 was marked "assumed" in the repo; 276 is 6061-T6 and was left on plate fields by mistake.
- **Fatigue at 25 000 cycles: 338 MPa** (369.8 x 460 / 503). 369.8 came from textbook Basquin constants for typical
  material; fatigue strength of 7075-T6 follows its yield (Benedetti et al. 2021), so it is scaled with it. The
  linear scaling is an approximation, on the safe side of leaving it unscaled.
- Release-block contact shakedown limit: 2.309 x 460 = 1062 MPa.
- The design target stays u <= 0.85 and the tests' fail line u < 1.
- Not found: a readable minimum for sheet under 6 mm, and the L / LT difference. A part cut from sheet under 6 mm
  uses 460 until a source says otherwise.
- French stock sold to the same standard has the same 460 minimum. It earns a higher value only when a part is
  judged at the measured strength on its mill certificate.
- The research pass recommended 430 MPa with a density and hardness check on every plate, because nothing published
  measures marketplace 7075. The lead chose the standard minimum instead, on Gabriel's two sentences above.

## Standard minimums found (MPa)
| Thickness | Rm min | Rp0.2 min | Source |
|---|---|---|---|
| 6.0-12.5 mm T6/T651 | 540 | **460** | Yieh TDS 7075 plate (cites GB/T 3880, EN 485, ASTM B209 together) |
| 12.5-25 mm | 540 | **470** | same; alu-stock.es row 12.5-25.0: 540 / 470 (EN AW 7075 T651) |
| 25-50 / 50-60 / 60-80 mm | 530 / 525 / 495 | 460 / 440 / 420 | Yieh TDS (thick-plate drop starts above 50 mm) |
| 0.25-0.5 in / 0.5-1.0 in T651 | 78 / 78 ksi (538) | 67 / 68 ksi (462 / 469) | aircraftmaterials.com (labelled "typical" but these are the B209/AMS-style figures; weak) |
| ASTM B209 6.35-12.7 mm | - | ~455 | repo only (`plate_notch_fe.py:53`, marked "assumed"); B209 table itself not obtained |
| EN AW-7075 "min" (no thickness) | 503 | 435 | Shapeways sheet "based on EN 485-2", called indicative: conflicts with the above, discounted |

## What it changes, part by part
Static u = stress / value; fatigue u = smax / 369.8 (fixed) or smax / (369.8 x value / 503) (scaled). Read the 460
column. Stresses are the ones recorded in the repo on 12-21; "STALE" rows wait for their own task.

| part | material (files) | allowable today | static MPa | fatigue smax MPa | u static 503/460/430/400 | u fat. 369.8 fixed | u fat. scaled 369.8xV/503 (503/460/430/400) | verdict, fatigue 369.8 fixed | verdict, fatigue scaled | note |
|---|---|---|---|---|---|---|---|---|---|---|
| LeftCam + MirrorLeftCam | 7075 (fields 503) | 503 / 358.9 | 685.6 | 322.7 | 1.36 / 1.49 / 1.59 / 1.71 | 0.87 | 0.87 / 0.95 / 1.02 / 1.10 | over 0.85 at 503; over 1.0 at 503 | over 0.85 at 503; over 1.0 at 503 | static = dry fire EA 300 (CAM-FLOOR ramp, R4.5 edge), EA case pending G3; latched 131.2; fatigue 190 gr twin smax |
| Tensioner | 7075 (503) | 503 / 358.9 | 470.1 | 390.3 | 0.93 / 1.02 / 1.09 / 1.18 | 1.06 | 1.06 / 1.15 / 1.23 / 1.33 | over 0.85 at 503; over 1.0 at 503 | over 0.85 at 503; over 1.0 at 503 | STALE: old 15 747 mm3 geometry. static = dry fire 2300 N field FE; fatigue F3 wing (c) 190 gr; F4 N4 root 361.0 |
| RiserLeft / RiserRight | 7075 (503; CAD says 6061) | 503 | 346.7 | 31.1 | 0.69 / 0.75 / 0.81 / 0.87 | 0.08 | 0.08 / 0.09 / 0.10 / 0.11 | over 0.85 at 400 | over 0.85 at 400 | static = dry fire EA 300 slot end; shot 31.1 as cyclic |
| LimbClamp (+Lower, mirrors) | 7075 (503) | 503 / 358.9 | 184.6 | 169.2 | 0.37 / 0.40 / 0.43 / 0.46 | 0.46 | 0.46 / 0.50 / 0.54 / 0.58 | fine at every candidate | fine at every candidate | static field 154 gr E40; fatigue F6 190 gr |
| CableKnob (x2) | 7075 since CAD-TOUCH; fields say 6061 276 | 276 (fields) / 503 (H4) | 348.1 | not recorded | 0.69 / 0.76 / 0.81 / 0.87 | - | - | over 0.85 at 400 | over 0.85 at 400 | lip at 8 kN M6 preload (264 fixed + cable); fatigue not recorded |
| Sear | 7075 (460) | 460 / 369.8 | 275.0 | 275.5 | 0.55 / 0.60 / 0.64 / 0.69 | 0.74 | 0.74 / 0.81 / 0.87 / 0.94 | fine at every candidate | over 0.85 at 430 | static 600 N mu 0.30 SEAR-EDGE; fatigue = nose-dowel bore u_f 0.745 x 369.8 incl. fretting 1.5 at 408 N |
| TriggerLeft / TriggerRight | 7075 (503) | 503 | 200.0 | not recorded | 0.40 / 0.43 / 0.47 / 0.50 | - | - | fine at every candidate | fine at every candidate | 600 N latched; fatigue not recorded |
| TriggerReleaseBlock (vm) | 7075 (503) | 503 | 179.4 | not recorded | 0.36 / 0.39 / 0.42 / 0.45 | - | - | fine at every candidate | fine at every candidate | 600 N latched; fatigue not recorded |
| TriggerReleaseBlock contact shakedown | 7075 | 1162 = 2.309 x 503 | 392.4 | not recorded | 0.78 / 0.85 / 0.91 / 0.98 | - | - | over 0.85 at 460 | over 0.85 at 460 | peak contact 906 MPa at 600 N; static column shows 906/2.309 so u = 906/(2.309 V); limit 1162/1062/993/924 |
| PlateSliderV3_M | 7075 (503) | 503 / 358.9 | 281.8 | 321.6 | 0.56 / 0.61 / 0.66 / 0.70 | 0.87 | 0.87 / 0.95 / 1.02 / 1.09 | over 0.85 at 503 | over 0.85 at 503; over 1.0 at 430 | static field E40 rear stop vm; fatigue window corner r0.75 E37 max principal (PLATE-FIX) |
| PlateSliderV3 | 7075 (503) | 503 / 369.8 | 239.9 | 221.1 | 0.48 / 0.52 / 0.56 / 0.60 | 0.60 | 0.60 / 0.65 / 0.70 / 0.75 | fine at every candidate | fine at every candidate | static field E40; STR-16 overload 238.3; fatigue F9 |
| SliderBody_OutPlateV2 (+mirror) | 7075 by lock; fields say 6061 276 | 276 / 369.8 | 151.5 | 262.3 | 0.30 / 0.33 / 0.35 / 0.38 | 0.71 | 0.71 / 0.78 / 0.83 / 0.89 | fine at every candidate | over 0.85 at 400 | static = moving cocking field E40; fatigue cycle peak FE-PLATES-1219 |
| SliderBody_MidPlateV2 (+mirror) | 7075 (fields 455) | 455 / 369.8 | 134.8 | 145.2 | 0.27 / 0.29 / 0.31 / 0.34 | 0.39 | 0.39 / 0.43 / 0.46 / 0.49 | fine at every candidate | fine at every candidate | static L1 cocking; fatigue F7; slot bearing 85.7 at 408 N |
| SliderBody_MidPlate2 (x2) | 7075 by lock; fields say 6061 276 | 276 | 151.9 | 130.9 | 0.30 / 0.33 / 0.35 / 0.38 | 0.35 | 0.35 / 0.39 / 0.41 / 0.45 | fine at every candidate | fine at every candidate | PLATE-FIX nut-pin bore |
| PlateArm / PlateArm_M | 7075 by lock; fields say 6061 276 | 276 | 125.2 | 125.2 | 0.25 / 0.27 / 0.29 / 0.31 | 0.34 | 0.34 / 0.37 / 0.40 / 0.43 | fine at every candidate | fine at every candidate | hand peak; PLATE-FIX cyclic 125.2 |
| PlateMidarmV2 (+M) | 7075 (503) | 503 | 126.5 | not recorded | 0.25 / 0.28 / 0.29 / 0.32 | - | - | fine at every candidate | fine at every candidate | rear stop E40 field |
| EccentricBush (x2) | 7075 (503) | 503 | 5.5 | not recorded | 0.01 / 0.01 / 0.01 / 0.01 | - | - | fine at every candidate | fine at every candidate | trivial |

At 460 / 338, over the 0.85 target: the cam (fatigue 0.95, and its dry-fire case, which waits for the dry-fire load
decision), PlateSliderV3_M's r0.75 window corner (fatigue 0.95; task PLATE-R075-CHECK), the release-block contact
(0.853, at the line) and the Tensioner (stale geometry; task TENSIONER-RESOLVE). All four were already over or at
the target with today's values, so the new value moves no part from pass to fail. Every other 7075 part is under
0.85; plate fields judged as 6061 at 276 get easier.

## Applying it
One queue task, ALLOWABLE-7075 (it replaces PLATE-7075-FIELDS and ALLOWABLE-460): `verdicts.py` 503 -> 460, plate
fields 276 and 455 -> 460, fatigue 369.8 -> 338 for 7075, references re-recorded and shown old -> new.

## Sources
# Sources (7075-T6 audit, 2026-12-21)

Quality: S = standard or peer-reviewed; D = mill or stockist datasheet; W = weak (marketing, forum, aggregator).

## Minimums and properties
- D: YIEH, "Technical Data Sheet 7075 Aluminum Alloy Plate". Gives 6-12.5 mm 540/460, 12.5-25 mm 540/470, 25-50 mm 530/460, 50-60 mm 525/440 and 60-80 mm 495/420 MPa. It cites GB/T 3880, EN 485 and ASTM B209, and also gives 2810 kg/m3 and 33 %IACS. http://aluminum.yieh.com/Upfiles/EDUp/files/7000%20Series/TDS/AA7075/TDS-YIEH-7075-Plate.pdf
- D: alu-stock.es, "Aluminium plate 35 mm EN AW 7075 T651". Row T651 12.5-25.0: 540 / 470 (search snippet only; the page returned 403). https://www.alu-stock.es/en/product/plate-7075-t651-thick35-3020x1520-2/
- D: GLEICH, "EN AW-7075 rolled plate" data sheet. Typical Rp0.2 460, Rm 540, density 2.80, and a strength drop for plate > 80 mm. https://gleich.de/wp-content/uploads/2021/03/en_en_aw_7075-02-19.pdf
- D: GLEICH, "Data Sheet ALPLAN 7075". Rp0.2 460-500. https://gleich.de/wp-content/uploads/2023/11/Data-Sheet-ALPLAN®-7075.pdf
- W: Aircraft Materials, "Aluminium Alloy 7075". T651 0.25-0.5 in 78/67 ksi and 0.5-1.0 in 78/68 ksi, labelled typical; density 2.80. https://www.aircraftmaterials.com/data/aluminium/7075.html
- W: Shapeways, "SW MPS AL 7075". Rp0.2 435 min and Rm 503 "based on EN 485-2", indicative (conflicts with the other sources). https://www.shapeways.com/wp-content/uploads/2026/03/SW_MPS_AL_7075.pdf
- S (front matter only): EN 485-2 catalogue entry. https://standards.iteh.ai/catalog/standards/cen/9ef6fd3e-e4ea-42b9-baa9-32bca95281c4/en-485-2-2004
- S (record only): GB/T 3880.2. https://www.chinesestandard.net/AMP/English.amp.aspx/GBT3880.2-2006
- S (paywalled): AMS 4045M. https://saemobilus.sae.org/content/ams4045m ; ASTM B209M. https://store.astm.org/b0209m-14.html ; AMS 2658E. https://webstore.ansi.org/standards/sae/saeams2658e2026
- S (scanned, not readable): NASA Materials Data Handbook, Aluminum Alloy 7075, 2nd ed. https://ntrs.nasa.gov/api/citations/19720022809/downloads/19720022809.pdf
- D: Bikar 7075 sheet (404) and color-metal.ro (drawn bar, EN 754-2): 540/485 for T651 up to 80 mm, a bar product, not plate. https://color-metal.ro/en/mechanical-properties-drawn-round-square-hexagonal-and-flat-bars

## Hardness, density, conductivity
- W: Wikipedia, "7075 aluminium alloy". 87 HRB. https://en.wikipedia.org/wiki/7075_aluminium_alloy
- D: McMaster-Carr 7075. Brinell 150. https://www.mcmaster.com/aluminum-sheets/material~aluminum/material~7075-aluminum
- D: Online Metals 7075 guide. 33 %IACS. https://www.onlinemetals.com/en/product-guide/alloy/7075
- W: MakeItFrom 6061-T6. 43 %IACS. https://www.makeitfrom.com/material-properties/6061-T6-Aluminum
- D: Protolabs 6061-T651/T6 sheet. 95 HB, 2.70. https://www.protolabs.com/media/h54d0gnp/2026-026-cnc-material-data-sheet_aluminum-6061-t651_t6.pdf
- W: finishing.com thread. Webster B for 6061-T6 ~14-15 (garbled table). https://www.finishing.com/282/58.shtml
- S (sample): ASTM B647 (Webster gauge; Model B covers 3003-O to 7075-T6). https://cdn.standards.iteh.ai/samples/115162/707c37e202d84431a7522f33bcd42402/ASTM-B647-23.pdf
- D: Rigaku application note. Mg/Si not detectable by XRF in aluminium; 7075 Zn 5.1-6.1, Cu 1.2-2.0. https://rigaku.com/hubfs/2024%20Rigaku%20Global%20Site/Resource%20Hub/Applications%20Library/PDF/145535647033.pdf?hsLang=en

## Marketplace / genuineness (all weak)
- W: Alibaba seller blog (fake certificates mentioned; marketing). https://seller.alibaba.com/blogs/2026/southeast-asia/metals-materials/aluminum-alloy-6061-7075-selection-guide-alibaba-b2b
- W: Practical Machinist, "Quick test to determine 6061 or 7075" (403, snippet only). https://www.practicalmachinist.com/forum/threads/quick-test-to-determine-6061-or-7075.404826/
- W: Practical Machinist, "Material certs, how do you know". https://www.practicalmachinist.com/forum/threads/material-certs-how-do-you-know-if-its-for-what-you-received.314414/
- W: Elsmar forum, verifying 7075 T0 -> T6. https://elsmar.com/elsmarqualityforum/threads/a-way-to-verify-7075-t0-aluminum-has-been-successfully-heat-treated-to-t6.48073/
- W: AR15.com, Colt 6061 vs 7075 (79-94 HRB claim). https://www.ar15.com/forums/Industry/Colt-6061-vs-7075-rifle-extensions/29-287990/

## Fatigue vs strength
- S: Benedetti, Menapace, Fontanari, Santus, "On the variability in static and cyclic mechanical properties of extruded 7075-T6 aluminum alloy", Fatigue Fract Eng Mater Struct 44(11) 2021, 2975-2989. Two supplies had near-identical hardness but different tensile and fatigue strength; HCF correlates with yield. https://iris.unitn.it/handle/11572/313995 ; https://arpi.unipi.it/handle/11568/1113020

## Repo files read
docs/audit_next_run/rules_ledger.md (#9, #24), docs/audit_next_run/next_queue_proposal.md, run2/lock/2_build.md, run2/lock/3_trigger.md, docs/e37_switch/verdicts.{py,md}, docs/bolt/bolt_190/rows.md, docs/fe/platefix/verdicts.{py,json}, docs/cam_floor/factors.md, docs/established/{SEAR-EDGE,FE-SEAR-1219,FE-PLATES-1219,SLOT-TBONE,CAM-FLOOR,SEAR-7075B}.md, data/fe_fields/*/*.json (allowable_MPa, governing_peak), px2_twin/sims/carriage_statics/{plate_notch_fe,rear_stop_study}.py, px2_twin/core/schema.py.
