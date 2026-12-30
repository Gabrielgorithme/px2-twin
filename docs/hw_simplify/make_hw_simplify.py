"""HW-SIMPLIFY (2026-12-14): simpler, cheaper stock-hardware ideas for Prototype 2, ranked; writes the CSVs and Excel.

    C:/Users/gabri/.venvs/px2-twin/Scripts/python.exe docs/hw_simplify/make_hw_simplify.py [out.xlsx]

The tables below are the source; ideas.csv, parts_considered.csv and the xlsx are copies. Study only: nothing here
changes the CAD, the twin, a test or the shopping list.

Score (a ranking aid, not physics): value / effort x risk factor.
  value  = euros saved (low end of any range) + 5 per hand step removed (at most 3 counted)
           + 15 when it removes a part that has no stock source under the 12-14 hobby rule
  effort = none 1, small 2, medium 3, big 5 (CAD or sourcing work of the follow-up task)
  risk   = low 1.0, medium 0.6, high 0.4
"""
import csv
import pathlib
import sys

import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill

HERE = pathlib.Path(__file__).resolve().parent
DEFAULT_OUT = pathlib.Path("C:/Users/gabri/OneDrive/PX2/_archive/2026-12 reviews/HW_SIMPLIFY_2026-12-14.xlsx")
EFFORT = {"none": 1, "small": 2, "medium": 3, "big": 5}
RISK = {"low": 1.0, "medium": 0.6, "high": 0.4}

# id, parts, idea, what changes / why easier, eur_saved_low, eur_note, steps_removed, unsourced_fixed,
# margin effect, margin label, cad effort, risk, risk note, follow-up task
IDEAS = [
    ("I1", "SafetyStopBolt, DetentWire (P04), TriggerRight",
     "Trigger rest/overtravel stop bolt becomes a plain Ø4 stock pin; detent wire dropped",
     "Today the stop bolt is a turned Ø4 h6 part with a Ø2.6 neck and a V-groove, hardened 58-62 HRC (TRIG-HW 8.3, "
     "CAD-D5): no stock source and turning/hardening steel is excluded (12-14). The neck only existed for the old Safe "
     "position, which CAD-D5 removed. New: TriggerRight's 3.0 keyhole groove becomes the same 4.4 slot as TriggerLeft "
     "(centre R 7.1278, caps R2.20, same cap centres), so both halves stop on a plain Ø4. Bolt = ISO 8734 Ø4x24 dowel "
     "(add to order C) or the shank of a Ø4 HSS drill, rough cut (0.5 recessed each side instead of flush). Axial "
     "retention: bonded with 648 into one eccentric bush (the bushes are locked with threadlocker after setting anyway); "
     "the lever plates already cover the bolt ends at 0.3-1.0 mm (CAD-D5). The P04 Ø0.5 wire (21.99 EUR for 250 g) and "
     "its bending step go.",
     21.99, "P04 21.99 removed; turned bolt (quote 10-20, assumed) replaced by a drill shank (0) or 4x24 dowel (~10, assumed)",
     2, True,
     "150 N yank, 667 N on the bolt: full Ø4 section 301 MPa (TRIG-HW) vs Rm 1300 (ISO 8734, lock value) = factor 4.3; "
     "today's neck root 690 MPa vs Rm 2000 = 2.9. TriggerRight bears on Ø4 instead of Ø2.6 (lower). Rest and "
     "overtravel angles unchanged (same cap centres and radii as TriggerLeft); ring wall 1.5 unchanged (the ring is "
     "already offset from the TriggerLeft slot). The plunger (y -1.4..+1.4) already bears on the Ø4 land at y "
     "+0.3..+1.4 (the neck starts at y +0.3, CAD-D5), so the trigger spring preload does not change",
     "assumed (hand, on TRIG-HW's simulated 667 N)", "medium", "low",
     "Retention now relies on 648 in one bush plus the lever cover; TRIG-CHK1 rest/overtravel rows must be re-read on "
     "the new slot. SafetyBolt (SAFE-NEW, SAFE-SOURCE) is a different part and is not touched",
     "T1 TRIG-STOCK"),
    ("I2", "TriggerBlockDowel (P20)",
     "Release-block Ø1 dowel cut from the Ø1.0 music wire already bought (P06)",
     "The Ø1 x 9.3 dowel carries 0 N at all 7 roller points; the block's end face locates it and the hole is a plain "
     "Ø1.10 drill (TRIG-NOBLOCK). A piece of P06 Ø1.0 music wire (bought anyway for the bolt-hold spring) cut with side "
     "cutters does the same job. The 1 x 16 dowel pack and one cut of a hardened dowel go.",
     7.40, "P20 7.40 removed", 1, False,
     "Dowel load 0 N; hole bearing bound 51.8 MPa unchanged (TRIG-NOBLOCK). Music wire Rm about 2000-2400 MPa vs "
     "dowel 1300: stronger", "assumed (TRIG-NOBLOCK hand check)", "none", "low",
     "Wire Ø1.00 ±0.01 in a Ø1.10 hole: the same loose fit TRIG-NOBLOCK already allows", "T2 HW-LIST3"),
    ("I3", "BoltHold pivot (P19 rod, F03 e-clip kit)",
     "BoltHold pivot on an M2 screw tapped into the bracket ear, instead of a soft rod with a filed groove and an e-clip",
     "Today: Ø2 soft rod with a Ø1.48 x 0.44 groove filed by hand for a DIN 6799 e-clip (0.01 radial clearance, CAD-E "
     "D2), plus a 300-piece e-clip kit used for one clip. New: M2 x 10 socket screw through the arm (Ø2.1 hole) into an "
     "M2 thread in the 2.5 mm 5052 ear (the arm already needs an M2 tap for its set screw). Arm load under 4 N. An M3 "
     "pivot does not fit: the arm's M2 hole sits 3.0 from the pivot (ligament would fall from 1.2 to 0.6 mm) and the "
     "spring coils (mean Ø4.5) leave only 0.25 radial on Ø3.",
     11.77, "P19 7.99 + F03 11.78 = 19.77 removed; an M2 screw pack if the kits lack M2 (~8, assumed)", 1, False,
     "Pivot load < 4 N (HW-BUY S5); M2 thread in 2.5 mm 5052 for a few N: large margin; spring clearance over the "
     "pivot unchanged (Ø2 shank)", "assumed (hand)", "small", "low",
     "Arm turns on thread crests (about 0.1 mm more play at the foot); the socket head (Ø3.8 x 2) sits where the 0.4 mm e-clip was: its clearance to the bolt and BoltGuide is the CAD check (low-head ISO 7984 if tight); threadlocker on the ear thread",
     "T3 BOLTHOLD-PIVOT"),
    ("I4", "Order C dowels (P14 3x40, P16 5x36, P17 6x26)",
     "Buy the hardened m6 dowels in their exact lengths from AliExpress (GB/T 119.2 hardened) instead of order C",
     "Order C is 77.25 EUR with 20 EUR shipping assumed, for a 500-piece 3x40 pack of which 13 are used, and 18 cuts of "
     "hardened pins. AliExpress (his source no. 2) sells GB/T 119.2 hardened m6 pins by length in small packs. Exact "
     "lengths (3x24, 3x27 or 28, 3x33 or 32, 3x10, 3x8, 5x32 or 35, 6x25, 2x24) would remove nearly every cut. Prices "
     "NOT read in this study: a sourcing follow-up must confirm hardness (HRC 58-62 stated), m6 and prices.",
     30.0, "assumed 30-55 EUR (order C 77.25 vs an unread AliExpress basket); not verified", 3, False,
     "None if the listing states hardened (58-62 HRC) and m6; bench file test on arrival", "assumed (no listing read)",
     "small", "medium",
     "Hardness and diameter class of unbranded pins; latch pivots in the frozen nut (bore 3.02 ±0.01) need m6; keep "
     "order C as the fallback", "T4 HW-BUY3"),
    ("I5", "StopPin2x24 (x4), 6X25 limb axle pins (x2)",
     "Use the Ø2 and Ø6 dowels at their bought length (2x25, 6x26) instead of grinding 1 mm off",
     "Grinding 1 mm off a hardened pin to a flush length is the precision work the 12-14 rule excludes. 2x25: flush with "
     "the 25-wide plate stack (as the stop bolt), if the lever sweep clears it (CAD-D5: lever 0.3-1.0 mm off the outer "
     "faces near the bolt). 6x26: the 6X25 ends 0.1 inside the tab end face (CAD-B), so the bore goes 1 mm deeper or "
     "the pin stands 0.9 proud where clear. Moot if I4 delivers exact lengths.",
     0.0, "0 EUR; 6 grinding operations removed", 3, False,
     "Pin strength unchanged (same diameter); limb axle bearing length same or +1 mm (DRY-PAST margin 1.88 same or "
     "higher)", "assumed (geometry)", "small", "low",
     "A protruding end could rub the lever or a neighbour: interference over the lever sweep and stow is the check",
     "T5 DOWEL-LEN"),
    ("I6", "TriggerPlunger (P24)",
     "Plunger cut from the Ø3 dowel stock (487 spare pieces) instead of a Ø2.8 HSS drill",
     "Bundled with S1's trigger-half channel edit, which is needed anyway (spring section 3.9 to 4.3): the plunger "
     "section goes 2.9 to 3.1 wide (1.55 deep per half). Saves the drill pack (or a spare drill).",
     6.29, "P24 6.29 removed (0 if a spare Ø2.8 drill exists)", 0, False,
     "Tower wall at the plunger 1.20 to 1.10 mm (S1 accepts 1.0 at the spring); plunger load about 30 N; a ±0.3 cut "
     "length moves the rest force about ±0.9 N, inside S1's 18-31 N band", "assumed (hand)", "small", "low",
     "Only worth it in the same CAD pass as S1", "T1 TRIG-STOCK"),
    ("I7", "K14 M4x12 countersunk (Tensioner on the riser lip)",
     "Allow 10.9 or better for K14 (as K17) instead of 12.9 only",
     "Kit countersunk screws are usually 10.9 (or 8.8/A2); 12.9 forces a 'maybe' purchase of a second variant of the "
     "black 12.9 listing. 10.9 keeps a shear margin above 1.",
     15.79, "maybe-list K14 pack 15.79, only if the kit has 10.9 M4x12 countersunk", 0, False,
     "Shear margin 2.16 (12.9) to 1.85 (10.9, scaled by Rp 940/1100) at the worst unstopped dry fire; 8.8 gives 1.26 "
     "(HANDLES)", "assumed (hand on simulated dry-fire load)", "none", "medium",
     "Lowers a margin from 2.16 to 1.85 (still above 1); never A2. Gabriel's call",
     "T2 HW-LIST3"),
    ("I8", "EccentricBush (x2)",
     "Make the eccentric bushes to fit on assembly instead of to a ±0.005 band",
     "Drawing today: OD Ø6.50 -0.01/-0.02, offset 0.200 ±0.01 (TRIG-HW 8.3), which needs a micrometer. New note: OD "
     "milled to turn by hand in the reamed Ø6.5 H7 hole without shake, offset 0.20 ±0.03; the set rest angle is what "
     "matters, and it is set and locked on the bench.",
     0.0, "0 EUR; no micrometer-band work", 1, False,
     "Adjustment ±1.585 deg becomes ±1.35-1.82 deg; the 'mark down at most 39 deg' rule must be read as 'rest at most "
     "-1.0 deg' (measured angle), which is what it protects", "assumed (hand: 1.585 x offset/0.20)", "none", "low",
     "Bench rule wording changes (angle, not mark count)", "T2 HW-LIST3"),
    ("I9", "Screws K03-K07, K10-K13 (M3x4, M3x6, M3x25, M4x14, M4x18)",
     "Move odd screw lengths to common kit lengths where the holes allow",
     "S7 asks to cut M3x4/x6 from M3x8, M3x25 from x30 and M4x18 from x20. Check each blind hole: an M3x6/M3x8, M3x20 "
     "or M4x16/x20 may fit as is or with a hole 1-2 mm deeper.",
     0.0, "0 EUR; up to about 5 screw cuts", 3, False,
     "Thread engagement kept at >= 1.5 d in aluminium per hole (to be listed)", "assumed", "small", "low",
     "A deeper hole may break into a pocket: each one is checked in CAD", "T6 SCREW-LEN"),
    ("I10", "Sear plates (4140 Q&T)",
     "Mill the sear plates from bought 4140 pre-hardened plate at home instead of a quote order",
     "The design value Sy 655 MPa is 4140 in the pre-hardened state (about 28-32 HRC), sold as flat bar; no heat "
     "treatment is needed. Removes one quote order if the sear is still planned there.",
     15.0, "assumed: quote 30-60 (TRIG-HW) minus about 15 of stock", 1, False,
     "None if the material is 4140 QT with Sy >= 655 MPa (TRIG-CHK2 cheek margins unchanged)", "assumed",
     "medium", "high",
     "Steel at 30 HRC on a Genmitsu, 1.75 mm cheeks, latch-critical faces; wait for SEAR-BUSH", "T7 SEAR-HOME"),
]

# Every part looked at that got no idea, with the reason (bought and small machined parts; big plates are not small
# machined parts but are listed when a stock item was asked about).
KEPT = [
    ("P01 TriggerSpring", "S1 already the cheapest stock route (De 4.0 long spring cut, coils counted); no 0.7 x 3.8 sold"),
    ("P02 SearSpring", "Stock 180 deg spring with re-bent legs; winding from P07 is the fallback; nothing simpler found"),
    ("P03 BoltHoldSpring", "2 hand-wound coils from P06 on a Ø3 rod: minutes of work, wire bought anyway; a stock 2-coil "
     "Ø1.0 torsion spring with these legs is not a catalogue item"),
    ("P06 / P07 music wire", "P06 needed (bolt-hold spring, and I2); P07 optional, already out of the total"),
    ("P11 Ø2 stock 2x25", "One pack covers every Ø2; see I5 for the 1 mm grind"),
    ("P21 sear lock pin Ø1.5", "Ø2 from P11 would cut the cheek wall 1.548 to 1.30 mm (812 N on the pin, TRIG-CHK2): keep"),
    ("P10/P12/P13/P14/P15 Ø3 pins", "Stay hardened m6 (nut bore 3.02 ±0.01, crank pin 581 MPa = 0.45 Rm); see I4 for source"),
    ("P16 rear carriage pin 5x33", "Rough cut of a 5x36 is allowed (length not critical); a 5x32 would shorten engagement"),
    ("C01 Loctite 648, C02 threadlocker", "Cheapest already; C02 skip if he has any"),
    ("F03 e-clip kit", "Goes with I3"),
    ("H01 wood-handle sleeves", "Optional, not in the totals"),
    ("K01 M2.5x16 12.9", "12.9 needed: CAR-W no-gap margin 1.08 oiled"),
    ("K02 M2x4 cone-point set screw", "Sets the BoltHold foot; an M3 set screw would cut the arm ligaments from 1.2 to about 0.95 mm (CAD-E D3); kept"),
    ("K08 M3x8 countersunk", "Any grade, kit item"),
    ("K16 M5x50", "Kit length issue only; M5 threaded rod + 2 nuts is the no-buy fallback (no CAD change)"),
    ("K17 M6x20 countersunk", "10.9 or better required (AS-SIZE-FE margin 1.07)"),
    ("K09/K15/K18/K19 nuts, washers, M6x16", "Kit items"),
    ("M3 / M5 4 mm POM spacers", "Cut from scrap POM: free already"),
    ("2x1 / 2x2 / 4.3x0 oblong sliders, IgliCoating (iglidur W300)", "Oblong custom shapes in slots, FE-MOVE models "
     "them; no stock shape. Their stock material is not on the shopping list (idea for HW-BUY)"),
    ("CableKnob (6061)", "Custom string grooves, sized by AS-SIZE-FE; no stock part"),
    ("ArmSpacer, FrontSpacer, FrontLock, SliderSpacer, ExtLimbClamp", "Custom outlines (stow notch, grip FE field, K01 "
     "clamp stack); a washer stack would change the K01 no-gap stack"),
    ("BoltHoldArm, BoltHoldBracket", "Small milled/bent aluminium, cheap; pivot in I3"),
    ("TriggerReleaseBlock (7075)", "Decided 12-11 (TRIG-NOBLOCK option 1); dowel in I2"),
    ("LimbClampSpacer (PLA), LimbCushion (TPU)", "Printed, already the cheapest"),
    ("EXCLUDED: SearRoller, SearNeedle, SearRollerAxle", "SEAR-BEARING / SEAR-BUSH"),
    ("EXCLUDED: SafetyBolt, SafetyDetentWire (P05), P25", "SAFE-SOURCE"),
    ("EXCLUDED: NutV2", "Frozen (DESIGN_LOCK 3)"),
]

TASKS = [
    ("T1 TRIG-STOCK", "I1, I6", "needs_sw",
     "SolidWorks: trigger stop bolt as a plain Ø4 stock pin (TriggerRight slot = TriggerLeft's), detent wire removed, "
     "plunger Ø3 from dowel stock, with S1's spring channel 4.3",
     "TriggerLeft/Right, SafetyStopBolt and DetentWire edited per HW-SIMPLIFY I1/I6 with section 6 in full; rest, "
     "overtravel and safety angles and TRIG-CHK1's stop rows re-read (unchanged within 0.05 deg or listed); interference "
     "clean over trigger travel and lever sweep; shopping list: P04 and P24 out, Ø4 pin in; handoff with ## Decisions."),
    ("T2 HW-LIST3", "I2, I7, I8", "no CAD",
     "Shopping list and drawing notes: block dowel from P06 wire, K14 10.9 or better if Gabriel picks it, eccentric bush "
     "fit-on-assembly note",
     "SHOPPING_LIST.md, CSVs and Excel updated (P20 out, K14 grade per Gabriel's pick), TriggerBlockDowel material note "
     "and eccentric bush note with the -1.0 deg rest rule worded as an angle; totals re-checked by make_xlsx.py."),
    ("T3 BOLTHOLD-PIVOT", "I3", "needs_sw",
     "SolidWorks: BoltHold pivot on an M2 screw in a tapped ear, rod and e-clip removed",
     "BoltHoldBracket ear M2 tapped, BoltHoldArm hole Ø2.1, pivot part = M2x10 ISO 4762 (or low-head ISO 7984); spring clearance and arm swing "
     "unchanged (numbers), interference clean with the bolt seated; P19 and F03 out of the list."),
    ("T4 HW-BUY3", "I4", "sourcing",
     "AliExpress hardened m6 dowels in exact lengths vs order C",
     "Every order-C length priced on AliExpress listings that state hardened 58-62 HRC and m6 (links, pack, shipping to "
     "France, date); kept only if the basket beats 77.25 EUR; latch pivots stay m6; list and Excel updated or the "
     "reason to keep order C stated."),
    ("T5 DOWEL-LEN", "I5", "needs_sw (read-only check, then length edit)",
     "Ø2 and Ø6 dowels at their bought length (only if T4 does not give exact lengths)",
     "2x25 and 6x26 checked against the lever sweep and stow (interference 0) and the 6X25 bore depth; lengths edited or "
     "the clash stated; no hardened pin needs grinding."),
    ("T6 SCREW-LEN", "I9", "needs_sw",
     "Odd screw lengths to common kit lengths",
     "Each of M3x4, M3x6, M3x25, M4x14, M4x18 moved to a common length or kept with the reason; thread engagement and "
     "hole depth per hole listed; screws_from_kits.csv updated."),
    ("T7 SEAR-HOME", "I10", "decision + no CAD",
     "Sear plates from 4140 pre-hardened bar, milled at home (after SEAR-BUSH)",
     "Stock 4140 QT bar sourced (Sy >= 655 stated), machining plan for his mill with feeds for 30 HRC, cheek and nose "
     "faces checked against TRIG-CHK2; Gabriel's go before anything is bought."),
]

COLS = ["rank", "id", "parts", "idea", "what_changes_and_why", "eur_saved_low", "eur_note", "hand_steps_removed",
        "removes_unsourced_part", "margin_effect", "margin_label", "cad_effort", "risk", "risk_note", "follow_up_task",
        "score", "gabriels_pick"]


def score(i):
    value = i[4] + 5 * min(i[6], 3) + (15 if i[7] else 0)
    return round(value / EFFORT[i[10]] * RISK[i[11]], 1)


def ranked():
    out = sorted(IDEAS, key=lambda i: -score(i))
    return [dict(zip(COLS, [n + 1, *i, score(i), ""])) for n, i in enumerate(out)]


def write_csv(path, cols, rows):
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        w = csv.DictWriter(f, fieldnames=cols, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def sheet(wb, title, cols, rows, widths):
    ws = wb.create_sheet(title)
    ws.append(cols)
    for c in ws[1]:
        c.font = Font(bold=True)
        c.fill = PatternFill("solid", fgColor="DDE6F0")
    for r in rows:
        ws.append([r[c] for c in cols])
    for n, w in enumerate(widths):
        ws.column_dimensions[openpyxl.utils.get_column_letter(n + 1)].width = w
    for row in ws.iter_rows(min_row=2):
        for c in row:
            c.alignment = Alignment(wrap_text=True, vertical="top")
    ws.freeze_panes = "C2"
    return ws


def main():
    out = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_OUT
    ideas = ranked()
    kept = [{"part": p, "why_kept": w} for p, w in KEPT]
    tasks = [dict(zip(["task", "ideas", "kind", "draft_title", "draft_acceptance"], t)) for t in TASKS]
    write_csv(HERE / "ideas.csv", COLS, ideas)
    write_csv(HERE / "parts_considered.csv", ["part", "why_kept"], kept)
    write_csv(HERE / "follow_up_tasks.csv", ["task", "ideas", "kind", "draft_title", "draft_acceptance"], tasks)

    wb = openpyxl.Workbook()
    wb.remove(wb.active)
    xcols = ["rank", "id", "gabriels_pick", "idea", "parts", "eur_saved_low", "eur_note", "margin_effect",
             "margin_label", "cad_effort", "risk", "risk_note", "follow_up_task", "what_changes_and_why",
             "hand_steps_removed", "removes_unsourced_part", "score"]
    ws = sheet(wb, "Ideas (ranked)", xcols, ideas, [5, 5, 14, 40, 28, 9, 30, 45, 18, 9, 8, 35, 16, 70, 8, 8, 7])
    ws.cell(row=1, column=3).value = "Gabriel's pick"
    ws.cell(row=1, column=3).fill = PatternFill("solid", fgColor="FFF2CC")
    sheet(wb, "Follow-up tasks", ["task", "ideas", "kind", "draft_title", "draft_acceptance"], tasks,
          [18, 10, 16, 60, 90])
    sheet(wb, "Parts kept", ["part", "why_kept"], kept, [45, 100])
    notes = wb.create_sheet("Read me")
    for line in (__doc__ or "").strip().splitlines():
        notes.append([line])
    notes.column_dimensions["A"].width = 120
    out.parent.mkdir(parents=True, exist_ok=True)
    wb.save(out)

    back = openpyxl.load_workbook(out)["Ideas (ranked)"]
    assert back.cell(row=1, column=3).value == "Gabriel's pick"
    assert all(back.cell(row=r, column=3).value in (None, "") for r in range(2, back.max_row + 1))
    assert back.max_row == len(IDEAS) + 1
    print(f"wrote {out} ({len(IDEAS)} ideas, {len(TASKS)} tasks, {len(KEPT)} parts kept)")
    for r in ideas:
        print(r["rank"], r["id"], r["score"], r["eur_saved_low"], r["cad_effort"], r["risk"], r["follow_up_task"])


if __name__ == "__main__":
    main()
