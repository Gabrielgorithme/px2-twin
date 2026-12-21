"""ALLOWABLE-7075: every recorded 7075-T6 allowable and utilisation, old (commit BASE) -> new (this tree).

Stresses are not touched: both u columns divide the same stress. Fields: the peak on the twin's own mesh.
    python docs/allowable_7075/table.py   -> docs/allowable_7075/table.md
"""
from __future__ import annotations

import json
import subprocess
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
BASE = "a1533f89"
LINES = (0.85, 1.0)
# rows over 1.0 were solved on shapes Gabriel has changed since: said in the table, with what replaces each
OLD_SHAPE = {
    "Tensioner": "**old shape** (before his R3.5 fillet, 12-21); replaced by TENSIONER-FILLET-REJUDGE, dry-fire load by DRYFIRE-REJUDGE",
    "cam": "**old shape** (before the 12-20 floor end); replaced by the ramp rows of `docs/cam_floor/factors.md`",
}


def shape_note(name: str, u: float) -> str:
    if u <= 1.0:
        return ""
    note = OLD_SHAPE["Tensioner" if "Tensioner" in name else "cam"] if "Tensioner" in name or "cam" in name else ""
    if not note or "cam in the CAD" in name:
        raise SystemExit(f"{name}: over 1.0 and not on a known old shape: judge it")
    return note


def new(p: str):
    return json.loads((REPO / p).read_text(encoding="utf-8"))


def old(p: str):
    r = subprocess.run(["git", "show", f"{BASE}:{p}"], capture_output=True, cwd=REPO, check=True)
    return json.loads(r.stdout.decode("utf-8"))


def cross(a, b) -> str:
    if a is None or b is None:
        return ""
    return ", ".join(f"{'over' if b > t else 'under'} {t:g}" for t in LINES if (a > t) != (b > t))


def main() -> None:
    L = ["# ALLOWABLE-7075: old -> new tables", "",
         f"Written by `docs/allowable_7075/table.py` against commit {BASE}. Stresses simulated (or hand, as their row says) "
         "and unchanged; allowables assumed. u = stress / allowable.", ""]
    crossing = []

    def add(kind, name, s, ao, an, uo, un, note=""):
        c = cross(uo, un)
        L.append(f"| {name} | {s} | {ao:g} -> {an:g} | {uo:.3f} -> {un:.3f} | {c} |")
        if c:
            crossing.append(f"| {kind} | {name} | {s} | {uo:.3f} -> {un:.3f} | {c} | {shape_note(name, un)} |")

    head = ["| what | stress MPa | allowable MPa | u | crosses |", "|---|---|---|---|---|"]
    L += ["## Effort rows (allowable only; u depends on the load of the moment)", "",
          "| row | allowable old -> new | u changes by | active |", "|---|---|---|---|"]
    for f in ("rows.json", "rows_hand.json"):
        o = {r["id"]: r for r in old(f"px2_twin/effort/{f}")["rows"]}
        for r in new(f"px2_twin/effort/{f}")["rows"]:
            a, b = o[r["id"]]["allowable"], r["allowable"]
            if a != b:
                L.append(f"| {r['id']} | {a:g} -> {b:g} | x{a / b:.3f} | {'yes' if r.get('active', True) else 'no'} |")
    L += ["", "## FE fields (peak on the twin)", ""] + head
    for p in sorted((REPO / "data/fe_fields").glob("*/*.json")) + sorted((REPO / "data/fe_fields").glob("*/px2_*/*.json")):
        rel = p.relative_to(REPO).as_posix()
        n = json.loads(p.read_text(encoding="utf-8"))
        if not isinstance(n, dict) or "governing_peak" not in n:
            continue
        o = old(rel)
        a, b, g = o["allowable_MPa"], n["allowable_MPa"], n["governing_peak"]
        if a == b:
            continue
        vm = g["twin_vm_MPa"]
        name = rel[len("data/fe_fields/"):-5]
        add("field", name, round(vm, 1), a, b, vm / a, vm / b)
        fe = g.get("fe_vm_MPa")
        if fe and cross(fe / a, fe / b) != cross(vm / a, vm / b):
            add("field, FE peak", name + " (FE peak, not on a twin vertex)", round(fe, 1), a, b, fe / a, fe / b)
    L += ["", "## Effort rows at the twin's own loads (build p2_sized; live_rows.json) and at the latch's documented loads", ""] + head
    cam13 = []
    for r in new("docs/allowable_7075/live_rows.json")["rows"]:
        s = r["stress_MPa"]
        add("effort row", f"{r['row']}, {r['case']}", s, 503.0, 460.0, s / 503.0, s / 460.0)
        if r["row"].startswith("cam") and 503.0 / s >= 1.3 > 460.0 / s:
            cam13.append(f"- {r['row']}, {r['case']}: margin {503.0 / s:.2f} -> {460.0 / s:.2f}")
    add("effort row", "trigger_cheek_shear_out at N_st 385.4 N (600 N string, TRIG-MFG)", 256.6, 290.4, 265.42, 256.6 / 290.4, 256.6 / 265.42)
    add("effort row", "sear_stop_lug_408 at its 408 N reference", 292.4, 369.8, 338.0, 292.4 / 369.8, 292.4 / 338.0)
    add("contact, TRIG-NOBLOCK", "release block line contact at 600 N (shakedown)", 906.0, 1162.0, 1062.0, 906 / 1162, 906 / 1062)
    L += ["", "## Verdict tables (margins there; u = 1 / margin)", ""] + head
    for f, key, m, lab in (
            ("docs/e37_switch/verdicts.json", lambda r: r["id"], "new_margin", lambda r: f"{r['part']}: {r['check']}"),
            ("docs/bolt/bolt_190/rows.json", lambda r: r["id"], "margin_new", lambda r: r["what"]),
            ("docs/fe/platefix/verdicts.json", lambda r: r["part"] + r["spot"] + r["case"], "new_margin",
             lambda r: f"{r['part']}, {r['spot']}, {r['case']}")):
        o = {key(r): r for r in old(f)["rows"]}
        for r in new(f)["rows"]:
            a, b = o[key(r)][m], r[m]
            if a != b and a and b:
                s = r.get("new_value") or r.get("new_190") or r.get("stress_MPa") or "-"
                name = f"{f.split('/')[-2]} {r.get('id', '')}: {lab(r)}".replace(" : ", ": ").replace("|", "/")
                c = cross(1 / a, 1 / b)
                L.append(f"| {name} | {s} | | {1 / a:.3f} -> {1 / b:.3f} | {c} |")
                if c:
                    crossing.append(f"| verdict | {name} | {s} | {1 / a:.3f} -> {1 / b:.3f} | {c} | {shape_note(name, 1 / b)} |")
    f = "docs/cam_floor/factors.json"
    for o, r in zip(old(f)["rows"], new(f)["rows"]):
        for k, what in (("u_fatigue", "190 gr fatigue, today's Ts"), ("u_fatigue_bolt190", "190 gr fatigue, BOLT-190 Ts"), ("u_dry", "dry fire, linear")):
            if o.get(k) is None or o[k] == r[k]:
                continue
            shape = "cam in the CAD (ramp)" if r["shape"] == "ramp" else "cam before 12-20"
            name = f"cam_floor {r['spot']}, {shape}, {what}"
            c = cross(o[k], r[k])
            L.append(f"| {name} | | | {o[k]:.3f} -> {r[k]:.3f} | {c} |")
            if c:
                crossing.append(f"| verdict | {name} | | {o[k]:.3f} -> {r[k]:.3f} | {c} | {shape_note(name, r[k])} |")
    f = "docs/cam_h1_oval/factors.json"
    for o, r in zip(old(f)["rows"], new(f)["rows"]):
        for k in ("factor_154", "factor_190", "dry_margin"):
            name = f"cam_h1_oval {r['spot']}, {r['shape']}, {k}"
            c = cross(1 / o[k], 1 / r[k])
            L.append(f"| {name} | | | {1 / o[k]:.3f} -> {1 / r[k]:.3f} | {c} |")
            if c:
                crossing.append(f"| verdict | {name} | | {1 / o[k]:.3f} -> {1 / r[k]:.3f} | {c} | {shape_note(name, 1 / r[k])} |")
    top = ["## Every recorded u that crosses 0.85 or 1.0", "", "| kind | what | stress MPa | u | crosses | shape |", "|---|---|---|---|---|---|",
           *crossing, "", "## Cam rows that had margin 1.3 and no longer do (ledger row 26)", "", *cam13, ""]
    out = L[:4] + top + L[4:]
    (REPO / "docs/allowable_7075/table.md").write_text("\n".join(out) + "\n", encoding="utf-8", newline="\n")
    print("\n".join(top))


if __name__ == "__main__":
    main()
