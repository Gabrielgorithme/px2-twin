"""TRIG-REVIEW-CHK: one-off edit of docs/procurement/shopping_list.csv (findings 1, 2, 4). Run once; idempotent."""
import csv
from pathlib import Path

P = Path(__file__).resolve().parents[1] / "procurement" / "shopping_list.csv"
rows = list(csv.DictReader(open(P, encoding="utf-8")))
cols = list(rows[0].keys())
by = {r["id"]: r for r in rows}
D = "2026-12-14"

r = by["P01"]
r["spec"] = ("Design: music wire EN 10270-1 DH, d 0.70, De 3.80 (D 3.10), 27 active / 29 total, L0 31.5, ends closed and "
             "ground, rate 3.04 N/mm, solid 20.3. BUY (substitute S1): spring-steel long spring d 0.70 x De 4.0 x 300 mm, "
             "cut to free length about 31.5, cut end ground flat (not closed: closing a hard-drawn coil needs heat). "
             "ACCEPT BY FORCE on a kitchen scale (TRIG-REVIEW-CHK, replaces the n 17.5-25.9 coil count): pressed to "
             "L 24.66 it reads 1.90-2.00 kg (18.6-19.6 N), and pressed to L 22.76 (trigger at 15.1 deg) at most "
             "2.68 kg (26.3 N). The band is 1 N (about 0.3 mm) wide: too light, a 0.2 mm shim under it (+0.6 N); too heavy, grind the free "
             "length 0.1-0.2 mm shorter")
r["sim_requirement"] = ("TRIG-HW: 20.8 N at L 24.66 (150.3 N·mm, arm 7.23). Floor: R8 >= 15 N at 517 N mu 0.05 needs "
                        ">= 134 N·mm at rest with the S2 sear spring bent to 55 N·mm (twin 14.98 N at 132.2, "
                        "TRIG-REVIEW-CHK). Cap: cocking balance >= 1.5 (TRIG-HW 4.2) needs <= 26.3 N at 15.1 deg with "
                        "S2 at its 45 N·mm low end (docs/trig_review_chk/pair.json). Heavy end 19.6 N (143.7 N·mm at 3 deg): held trigger "
                        "not self-opening at the real 331 N latched load mu 0.30 (R6; twin -0.05 deg, +0.01 at the old 20.5 N end)")
r["substitution"] = ("S1: De 4.0 instead of 3.8 (no 0.7 x 3.8 stock found). Accepted by force, not by counting coils: "
                     "the 68.1/n rate moves 11 % for a 0.02 mm wire error and 9 % more for the OD, so the count does "
                     "not fix the force. The old band n 17.5-25.9 let the cocking balance fall to 1.07 with the stock "
                     "sear spring (rule 1.5; TRIG-REVIEW-CHK). Accepted pieces have n about 23.7-25.0, tau at 22.1 deg "
                     "<= 0.39 Rm. If a 0.7 x 3.8 is found, buy it and skip the CAD change. | Amazon.fr listing "
                     "(spring steel, read on page). No 0.7 x 3.8 on Amazon.fr or AliExpress (both searched 2026-12-14).")
r["second_pass_change"] = "TRIG-REVIEW-CHK 12-14: acceptance by force on a kitchen scale (1.90-2.00 kg at 24.66, <= 2.68 kg at 22.76) instead of n 17.5-25.9; heavy end 2.09 -> 2.00 kg after audit round 1 (R6 at 331 N)"

r = by["P02"]
r["sim_requirement"] = ("TRIG-HW: sear closing 28.1 N·mm at latch (twin); cocking balance: sear closing >= 1.5 x the "
                        "trigger spring's opening push from sear -31 to -19 deg (TRIG-HW 4.2). With S2 this needs the "
                        "latch torque bent up to 45-55 N·mm and S1 accepted by force (TRIG-REVIEW-CHK)")
r["substitution"] = ("S2: Di 3.6 instead of 3.0: rate -12.5 % (8.09 N·mm/deg). BEND the S2 leg so that, held at its "
                     "installed angle (included 197.2 deg), the S1 leg pushes 0.66-0.80 kg on a kitchen scale at "
                     "7.0 mm from the coil axis (45-55 N·mm; design was 34.6). Then the cocking balance is >= 1.50 "
                     "with every accepted S1 and the wire is at most 1066 MPa = 0.49 Rm (design 0.48). More preload "
                     "is harmless to the latch: the twin's rows move by <= 0.06 N and 0.01 deg (TRIG-REVIEW-CHK). "
                     "At 34.6 N·mm the balance was 1.07-1.59 over the old S1 band (HW-BUY quoted 1.38 against '> 1', "
                     "but TRIG-HW's rule is 1.5). Coil R3.0 instead of R2.7: safety tooth clearance 1.06 -> 0.76. "
                     "Fallback: wind it from Ø1.2 music wire (P07). | Price read is the listing's default variant "
                     "(1.2x8 3 laps 60°); the 1.2x6 180° variant price did not load. Same family, cheaper default: "
                     "B0CMM953P8 at 12.24.")
r["second_pass_change"] = "TRIG-REVIEW-CHK 12-14: latch torque 34.6 -> 45-55 N·mm by the bend, checked on a kitchen scale (cocking balance 1.5 restored)"

NEEDLE_NOTE = ("123roulement product and listing pages refuse automated reads (403, 12-14); the Ø1 needles of P23 "
               "were 1.09 each there, the Ø3 price is not read")
r = by["P10"]
r.update({"order_group": "D 123roulement.com (French site)",
          "part": "Needle roller Ø3 x 23.8 ISO 3096 (TriggerPivotPin)",
          "spec": ("ISO 3096 / DIN 5402-3 needle roller 3 x 23.8 (NRB-3X23.80, INA or generic), Ø3 0/-0.010, "
                   ">= 58 HRC, ground; used as bought, no cut"),
          "sim_requirement": ("TRIG-HW 5: parts turn on Ø3 h6 pins in H7 bores (0-0.016 clearance), Rm about 2000 "
                              "(sear pin 834 MPa at 600 N <= 0.6 Rm); tilt 0.69 mrad with the pins bonded under ~50 N"),
          "qty_needed": "3", "qty_buy": "6 (3 spare)", "source_rank": "3 French site",
          "link": "https://www.123roulement.com/accessoire/bille-aiguille/aiguille (listed as AIGUILLE NRB-3X23.80-INA)",
          "search_term": "NRB-3X23.80", "pack": "per piece", "price_eur_ttc": "not read",
          "shipping_fr": "in order D (Colissimo 5.49 assumed, shared)",
          "substitution": ("TRIG-REVIEW-CHK finding 1: an ISO 8734 m6 dowel is 3.002-3.008, so in the sear's and the "
                           "trigger's reamed Ø3 H7 bores (3.000-3.010) it sits between 0.008 tight and 0.008 loose: a "
                           "part can bind on its own pivot. The needle roller is the h-fit the design assumed "
                           "(clearance 0-0.020 in H7), >= 58 HRC (Rm >= 2000 as TRIG-HW assumed; the lock's dowel value "
                           "is 1300), already 23.8 long for the |y| <= 12.0 span (0.1 shorter per end, still 0.6 below "
                           "the plate faces). Nut bore 3.02 +-0.01: play +0.012 at most, latch rows unaffected. "
                           "Alternative not taken: keep m6 dowels and open the sear and trigger bores to 3.02 (a "
                           "non-stock reamer, a quote-pack drawing change, and the nose hardness gap stays). | "
                           + NEEDLE_NOTE),
          "cad_change": "TriggerPivotPin length 24 -> 23.8 (model only; holes unchanged). NOT APPLIED (follow-up)",
          "date_seen": D, "in_totals": "no: price not read (order D, 123roulement blocks automated reads)",
          "second_pass_change": "TRIG-REVIEW-CHK 12-14: needle roller 3 x 23.8 instead of an m6 dowel cut from P14"})

r = by["P12"]
r["purpose_mechanism"] = "Limb-tip cross pins (TIP-PIN) and the other 3x10 dowels of the BOM (the sear nose dowel is now P27)."
r["qty_needed"] = "4"
r["qty_buy"] = "4 piece(s) of P14 (3 x 40) cut to 10"
r["second_pass_change"] = ("cut from the P14 3x40 stock instead of its own pack (7.40) | TRIG-REVIEW-CHK 12-14: sear "
                           "nose dowel moved to P27 (needle roller 3 x 9.8), 5 -> 4 pieces")

r = by["P14"]
r["part"] = "Ø3 dowel stock 3 x 40 (covers P12, P13, P14, P15)"
r["spec"] = ("DIN 6325 / ISO 8734 3 m6 x 40, hardened steel (Reyher). Cut plan, one dowel per stock piece (each keeps one "
             "factory chamfer): 2 x 33 (P14), 1 x 27 (P13), 4 x 10 (P12), 2 x 7.5 (P15) = 9 pieces of 500, 9 cuts at "
             "about 1 mm each (kerf + face grind). The pivot pins (P10) and the sear nose dowel (P27) are needle "
             "rollers (TRIG-REVIEW-CHK)")
r["qty_needed"] = "9 (2 x 33, 1 x 27, 4 x 10, 2 x 7.5)"

r = by["C01"]
r.update({"order_group": "D 123roulement.com (French site)",
          "part": "Loctite 641 retaining compound 10 ml (medium strength, removable)",
          "purpose_mechanism": ("Retains the pins in the plates (TRIG-HW) and any loose dowel, so they don't turn or "
                                "walk; the pins come out again with a pin punch (the release block swap needs the "
                                "trigger pivot pin out)."),
          "spec": "Loctite 641 medium-strength retaining compound, 10 ml (for slip fits, disassembly with hand tools)",
          "sim_requirement": ("No load case uses the bond (metal carries every load, DESIGN_LOCK 3). Need: stop a pin "
                              "turning (largest friction torque 0.30 N·m, sear pin at 600 N mu 0.15) and walking "
                              "(grams): 641 at 2.4 MPa derated gives about 0.27 N·m and 180 N per pin (hand, "
                              "TRIG-REVIEW-CHK); a pin that turns anyway only wears its plate hole"),
          "qty_needed": "1", "qty_buy": "1", "source_rank": "3 French site",
          "link": "https://www.123roulement.com (123bearing lists Loctite 641 10 ml; Amazon.fr listing not found)",
          "search_term": "Loctite 641 10 ml", "pack": "10 ml",
          "price_eur_ttc": "14.20 (search result at Klium.be, not read on a product page)",
          "shipping_fr": "in order D (Colissimo 5.49 assumed, shared)",
          "substitution": ("S10 (TRIG-REVIEW-CHK finding 4): 641 instead of 648. 648 (and the 638 the bench sheet "
                           "named) needs about 250 °C to release, which is bad for 7075-T6, and the bench sheet bonds "
                           "every pin before the first spring-in test, which locks the release block Gabriel kept "
                           "separate 'so I can swap it out'. The blue threadlocker (C02) has no published "
                           "cylindrical-joint strength, so it is not used on pins. 641 is fine for the 0-0.020 "
                           "needle-roller clearance"),
          "cad_change": "none", "date_seen": D,
          "in_totals": "no: price not read on a product page (order D)",
          "second_pass_change": "TRIG-REVIEW-CHK 12-14: Loctite 648 5 ml (13.08, Amazon.fr) -> 641 10 ml (order D, price not read)"})

new = []
if "P27" not in by:
    q = dict(by["P10"])
    q.update({"id": "P27", "part": "Needle roller Ø3 x 9.8 ISO 3096 (sear nose dowel)",
              "purpose_mechanism": "The sear's nose: the latch contact that the nut's catch face pushes on.",
              "spec": ("ISO 3096 / DIN 5402-3 needle roller 3 x 9.8 (NRB-3X9.80), Ø3 0/-0.010, >= 58 HRC, used as "
                       "bought; pressed into the sear's nose hole (hole Ø3 R7, follow-up drawing note)"),
              "sim_requirement": ("R9a: nose contact 2883 MPa at 600 N against 3000 MPa, an allowable derived for steel "
                                  ">= 58 HRC (trigger_v2 D6); ISO 8734 is 550-650 HV (about 52-58 HRC)"),
              "qty_needed": "1", "qty_buy": "4 (3 spare)", "search_term": "NRB-3X9.80",
              "link": "https://www.123roulement.com/accessoire/bille-aiguille/aiguille",
              "substitution": ("TRIG-REVIEW-CHK finding 1: closes the hardness gap under the 3000 MPa allowable. 9.8 "
                               "in the 10.5 sear stack (0.35 short per side), contact width 6.6 covered. The needle "
                               "must not turn in its hole (a rolling nose would take the nut-sear friction below the "
                               "twin's 0.05 floor): the sear drawing's nose hole becomes Ø3 R7 (2.980-2.990, 0-0.020 "
                               "interference, metal-held), follow-up. Until then keep an m6 dowel there. | "
                               + NEEDLE_NOTE),
              "cad_change": "Sear nose hole Ø3 H7 -> Ø3 R7 on the drawing; nose dowel model 10 -> 9.8. NOT APPLIED (follow-up)",
              "second_pass_change": "TRIG-REVIEW-CHK 12-14: new line (sear nose dowel as a needle roller)"})
    new.append(q)
out = []
for r0 in rows:
    out.append(r0)
    if r0["id"] == "P10":
        out += new
lines = [cols] + [[r0[c] for c in cols] + list(r0.get(None) or []) for r0 in out]   # keeps F07's extra cell
with open(P, "w", encoding="utf-8", newline="") as f:
    csv.writer(f, lineterminator="\n").writerows(lines)
print("rows", len(out))
