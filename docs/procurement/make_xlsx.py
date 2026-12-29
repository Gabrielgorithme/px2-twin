"""Build the Excel copy of the shopping list from the CSVs in this folder, then check it.

    C:/Users/gabri/.venvs/px2-twin/Scripts/python.exe docs/procurement/make_xlsx.py [out.xlsx]

Sources (the CSVs are the truth; the xlsx is a copy for Gabriel):
  shopping_list.csv, tools_list.csv, screws_from_kits.csv, aliexpress_check.csv (HW-BUY3: the AliExpress listings
  priced against order C, none in the totals) and the substitution table in SHOPPING_LIST.md.
A line counts in the totals only when its `in_totals` starts with "yes". After writing, every price cell is read back
and compared with the CSV; any mismatch raises.
"""
import csv
import pathlib
import re
import sys

import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill

HERE = pathlib.Path(__file__).resolve().parent
DEFAULT_OUT = pathlib.Path("C:/Users/gabri/OneDrive/PX2/SHOPPING_LIST_2026-12-14.xlsx")
SHIPPING = {  # order letter -> (shop, shipping EUR, note)
    "B": ("Amazon.fr, one basket (several sellers)", 0.0, "free delivery on every line in the totals"),
    "H": ("visseriefixations.fr (France)", 0.0, "NOT READ: by weight, shown only at checkout, so 0.00 here understates order H"),
    "G": ("Scholz Mechanik (Germany)", 0.0, "NOT READ: the page shows no shipping cost, so 0.00 here understates order G"),
    "I": ("supermagnete.fr (ships from Germany)", 18.00, "6.90 shipping + 11.10 to reach the shop's 20.00 minimum order"),
    "F": ("filament2print.com (Spain)", 0.0, "NOT READ: free from 99 EUR to the EU; the France rate under 99 was not read "
          "(HW-LIST5), so 0.00 here understates order F"),
}
HEAD_FILL = PatternFill("solid", fgColor="DDE6F0")


def rows(name):
    return list(csv.DictReader(open(HERE / name, encoding="utf-8")))


def price(s):
    """First number of a price cell ('0 (in P11)' -> 0, '35.82' -> 35.82); None when there is none."""
    m = re.match(r"\s*([0-9]+(?:\.[0-9]+)?)", s or "")
    return float(m.group(1)) if m else None


def totals(parts):
    out = {}
    for r in parts:
        if not r["in_totals"].startswith("yes"):
            continue
        k = r["order_group"][0]
        out[k] = round(out.get(k, 0.0) + (price(r["price_eur_ttc"]) or 0.0), 2)
    return out


def substitutions():
    text = (HERE / "SHOPPING_LIST.md").read_text(encoding="utf-8")
    sub = []
    for line in text.splitlines():
        if re.match(r"\|\s*S\d+\s*\|", line):
            sub.append([c.strip() for c in line.strip().strip("|").split("|")])
    return sub


def sheet(wb, title, header, data, widths):
    ws = wb.create_sheet(title)
    ws.append(header)
    for c in ws[1]:
        c.font = Font(bold=True)
        c.fill = HEAD_FILL
    for d in data:
        ws.append(d)
    for i, w in enumerate(widths):
        ws.column_dimensions[openpyxl.utils.get_column_letter(i + 1)].width = w
    for row in ws.iter_rows(min_row=2):
        for c in row:
            c.alignment = Alignment(wrap_text=True, vertical="top")
    ws.freeze_panes = "A2"
    return ws


def num(s):
    p = price(s)
    return p if p is not None and re.fullmatch(r"\s*[0-9.]+\s*", s or "") else s


def build(out):
    parts, tools, screws = rows("shopping_list.csv"), rows("tools_list.csv"), rows("screws_from_kits.csv")
    tot = totals(parts)
    wb = openpyxl.Workbook()
    wb.remove(wb.active)
    orders = []
    for k, (shop, ship, note) in SHIPPING.items():
        what = ", ".join(r["id"] for r in parts if r["order_group"].startswith(k) and r["in_totals"].startswith("yes"))
        orders.append([k, shop, what, tot.get(k, 0.0), ship, None, note])
    ws = sheet(wb, "Orders", ["Order", "Shop", "What", "Items EUR", "Shipping EUR", "Total EUR", "Note (shipping assumed?)"],
               orders, [8, 30, 42, 13, 13, 13, 60])
    for i in range(2, 2 + len(orders)):
        ws[f"F{i}"] = f"=D{i}+E{i}"
    n = 2 + len(orders)
    ws.append(["All", "Grand total", "", f"=SUM(D2:D{n - 1})", f"=SUM(E2:E{n - 1})", f"=SUM(F2:F{n - 1})",
               "HW-BUY first pass: 393.70 (see 'What changed' in SHOPPING_LIST.md)"])
    ws.append([])
    ws.append(["", "Out of the totals", "", "", "", "", ""])
    for r in parts:
        if not r["in_totals"].startswith("yes"):
            ws.append([r["order_group"], r["id"] + " " + r["part"], r["in_totals"], "", "", "", r["price_eur_ttc"]])
    maybe = round(sum(price(s["maybe_price_eur_ttc"]) or 0 for s in screws if s["maybe_if_not_in_kit"] == "yes"), 2)
    ws.append(["maybe", "Screws you may not have (check your kits first)", ", ".join(s["id"] for s in screws if s["maybe_if_not_in_kit"] == "yes"), maybe, "", "",
               "not in the totals"])
    sheet(wb, "Parts", ["Order / shop", "Line id", "Part", "Purpose", "Quantity", "Price EUR (TTC)", "Link",
                        "Spec to buy", "Pack", "In totals?", "What changed (second pass)", "Notes / substitution"],
          [[r["order_group"], r["id"], r["part"], r["purpose_mechanism"],
            f"need {r['qty_needed']} / buy {r['qty_buy']}", num(r["price_eur_ttc"]), r["link"], r["spec"], r["pack"],
            r["in_totals"], r["second_pass_change"], r["substitution"]] for r in parts],
          [22, 8, 28, 40, 22, 14, 34, 50, 30, 24, 40, 50])
    sheet(wb, "Screws from kits", ["Id", "Size", "Head / standard", "Grade", "Qty", "Where it goes",
                                   "Maybe (check your kits first)?", "Maybe price EUR (TTC)", "Maybe link", "Note"],
          [[s["id"], s["size_length"], s["head_standard"], s["grade"], s["qty"], s["where_it_goes"],
            s["maybe_if_not_in_kit"], num(s["maybe_price_eur_ttc"]), s["maybe_link"], s["note"]] for s in screws],
          [6, 16, 26, 26, 14, 46, 12, 12, 34, 40])
    sheet(wb, "Tools", ["Order / shop", "Line id", "Tool", "Used for", "Size / tolerance", "Skip workaround",
                        "Price EUR (TTC)", "Link", "Pack / note"],
          [[t["order_group"], t["id"], t["tool"], t["used_for"], t["size_tolerance"], t["can_skip_workaround"],
            num(t["price_eur_ttc"]), t["link"], t["pack"]] for t in tools],
          [18, 8, 30, 45, 24, 40, 12, 34, 30])
    ali = rows("aliexpress_check.csv")
    sheet(wb, "AliExpress check", ["Order-C line", "Need", "Variant", "Pack", "Price EUR (TTC)", "Shipping to France",
                                   "Delivery", "What the listing states", "Verdict", "Link", "Date seen"],
          [[a["line"], a["need"], a["variant"], a["pack"], num(a["price_eur_ttc"]), a["shipping_fr"], a["delivery"],
            a["listing_claims"], a["verdict"], a["link"], a["date_seen"]] for a in ali],
          [26, 26, 12, 8, 12, 26, 20, 50, 60, 34, 11])
    sheet(wb, "Substitutions", ["#", "Part", "Change", "Function check (numbers)", "CAD change it needs"],
          substitutions(), [6, 30, 55, 70, 40])
    wb.save(out)
    check(out, parts, tools, screws, ali)
    return tot, maybe


def same(cell, text):
    """True when the xlsx cell holds the CSV text: equal numbers for numeric text, equal strings otherwise."""
    want = num(text or "")
    if isinstance(want, float):
        return isinstance(cell, (int, float)) and abs(cell - want) < 0.005
    return str(cell if cell is not None else "") == str(want)


def check(out, parts, tools, screws, ali):
    wb = openpyxl.load_workbook(out)
    bad = []
    got = {r[1]: r[5] for r in wb["Parts"].iter_rows(min_row=2, values_only=True)}
    for r in parts:
        if not same(got[r["id"]], r["price_eur_ttc"]):
            bad.append((r["id"], got[r["id"]], r["price_eur_ttc"]))
    got = {r[1]: r[6] for r in wb["Tools"].iter_rows(min_row=2, values_only=True)}
    bad += [(t["id"], got[t["id"]], t["price_eur_ttc"]) for t in tools if not same(got[t["id"]], t["price_eur_ttc"])]
    got = {r[0]: r[7] for r in wb["Screws from kits"].iter_rows(min_row=2, values_only=True)}
    bad += [(s["id"], got[s["id"]], s["maybe_price_eur_ttc"]) for s in screws
            if not same(got[s["id"]], s["maybe_price_eur_ttc"])]
    got = [r[4] for r in wb["AliExpress check"].iter_rows(min_row=2, values_only=True)]
    bad += [(a["line"] + " " + a["variant"], g, a["price_eur_ttc"]) for a, g in zip(ali, got)
            if not same(g, a["price_eur_ttc"])]
    if len(got) != len(ali):
        bad.append(("AliExpress check rows", len(got), len(ali)))
    tot = totals(parts)
    for row in wb["Orders"].iter_rows(min_row=2, max_row=1 + len(SHIPPING), values_only=True):
        if abs(row[3] - tot.get(row[0], 0.0)) > 0.005:
            bad.append(("order " + row[0], row[3], tot.get(row[0])))
    if bad:
        raise SystemExit(f"price mismatch xlsx vs CSV: {bad}")
    print(f"checked {len(parts)} parts, {len(tools)} tools, {len(screws)} screws, {len(ali)} AliExpress lines: "
          "every price matches the CSVs")


if __name__ == "__main__":
    out = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_OUT
    tot, maybe = build(out)
    ship = sum(v[1] for v in SHIPPING.values())
    print("order items:", tot, "shipping:", ship, "grand total:", round(sum(tot.values()) + ship, 2), "| maybe screws:", maybe)
