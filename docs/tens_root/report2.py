"""TENS-ROOT2: options table, convergence and margins at (b) and (c) from fe_runs2.jsonl (root2.py's series).

Stresses = FE von Mises per kN (nodal-averaged TET10, `simulated`) x the cable tension of each case (TENS-ROOT's
loads, report.loads(): TENS-OPT's twin + BAL-03 after-shot model, `simulated`, E 35 `assumed`, E40 = x 40/35):
shot = 154 gr at E40 (brace direction), rear stop E40, dry fire at the cam's limit (EA 271 kN at (b), 266 at (c)).
Knob down the take-up leg (leg 2.0 mm, leg end L): the (c) loads are used (TENS-OPT section 8: hooks at the rear stop
554.7 / 552.3 N on the leg vs 557.3 at C, so the cable tension there is <= C's within 1 %, `assumed`).
Allowables `assumed` (AS-SIZE): yield 6061-T6 276, 7075-T6 503 MPa. Margin = yield / stress.

The bearing zone (r <= 4.5 mm about the knob) is the M6 shank's contact (AS-SIZE's hand check), not read here.

    python docs/tens_root/report2.py   -> docs/tens_root/report2.json, markdown tables printed
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
ROOT = next(p for p in HERE.parents if (p / "pyproject.toml").exists())
sys.path.insert(0, str(ROOT / "docs" / "tens_opt"))

import report as R1  # noqa: E402

SY = R1.SY
CASES = {  # case name -> (setting, load kind)
    "c brace": ("c", "shot"), "c rear stop": ("c", "rear_stop"), "c brace stiff": ("c", "shot"),
    "c brace washer R9": ("c", "shot"), "b brace": ("b", "shot"), "b rear stop": ("b", "rear_stop"),
    "c leg2 brace": ("c", "shot"), "c leg2 rear stop": ("c", "rear_stop"),
    "c L brace": ("c", "shot"), "c L rear stop": ("c", "rear_stop"),
}
SINGULAR = []  # (x, y) centre, radius, why: none found on the TENS-ROOT2 geometry (see the handoff, section 2)


def records():
    out = {}
    for line in (HERE / "fe_runs2.jsonl").read_text(encoding="utf-8").splitlines():
        r = json.loads(line)
        out.setdefault(r["job"]["series"], {})[r["job"]["level"]] = r
    return out


def real_peak(rec, case, reg):
    for p in rec["cases"][case]["regions"][reg]:
        if not any(math.hypot(p["at"][0] - x, p["at"][1] - y) < r for (x, y), r, _ in SINGULAR):
            return p
    return None


def main():
    LD = R1.loads()
    rep = dict(loads_N={k: {c: round(v, 1) for c, v in d.items() if c != "band"} for k, d in LD.items()},
               series={})
    for s, lev in sorted(records().items()):
        conv = []
        for L in sorted(lev):
            rec = lev[L]
            row = dict(level=L, n_tet=rec["n_tet"], secs=rec["secs"], mem_GB=rec["peak_mem_GB"], cases={})
            for case in rec["cases"]:
                row["cases"][case] = {reg: (lambda p: dict(vm=p["vm"], at=p["at"]))(real_peak(rec, case, reg))
                                      for reg in ("root", "wing")}
            conv.append(row)
        for i in range(1, len(conv)):
            for case, d in conv[i]["cases"].items():
                for reg in ("root", "wing"):
                    a = conv[i - 1]["cases"].get(case, {}).get(reg)
                    if a:
                        d[reg]["change_%"] = round(100 * (d[reg]["vm"] - a["vm"]) / a["vm"], 1)
        fin = conv[-1]
        marg = {}
        for case, d in fin["cases"].items():
            st, kind = CASES[case]
            ld = LD[st]
            for reg in ("root", "wing"):
                per = d[reg]["vm"]
                rows = {kind: per * ld[kind] / 1000}
                if kind == "shot":
                    rows["dry_fire"] = per * ld["dry_fire"] / 1000
                m = {k: dict(MPa=round(v, 0), **{mat: round(sy / v, 2) for mat, sy in SY.items()}) for k, v in rows.items()}
                if kind == "shot":
                    m["largest_EA_kN"] = {mat: round(R1.ea_at(ld["band"], sy / (per / 1000)), 0) for mat, sy in SY.items()}
                marg.setdefault(case, {})[reg] = m
        rep["series"][s] = dict(convergence=conv, margins=marg)
    (HERE / "report2.json").write_text(json.dumps(rep, indent=1) + "\n", encoding="utf-8", newline="\n")
    print("| series | level | n_tet | case | root MPa/kN (change %) | wing MPa/kN (change %) | mem GB |")
    print("|---|---|---|---|---|---|---|")
    for s, d in rep["series"].items():
        for r in d["convergence"]:
            for case, c in r["cases"].items():
                f = lambda q: f"{q['vm']:.0f} ({q.get('change_%', '-')}) at {q['at']}"
                print(f"| {s} | L{r['level']} | {r['n_tet']} | {case} | {f(c['root'])} | {f(c['wing'])} | {r['mem_GB']} |")
    print()
    print("| series | case | part | MPa | 7075 margin | 6061 margin | dry fire MPa / 7075 | largest EA 7075 / 6061 |")
    print("|---|---|---|---|---|---|---|---|")
    for s, d in rep["series"].items():
        for case, m in d["margins"].items():
            for reg, v in m.items():
                k = "shot" if "shot" in v else "rear_stop"
                df = v.get("dry_fire")
                ea = v.get("largest_EA_kN")
                print(f"| {s} | {case} | {reg} | {v[k]['MPa']:.0f} | {v[k]['7075-T6']} | {v[k]['6061-T6']} | "
                      f"{(str(int(df['MPa'])) + ' / ' + str(df['7075-T6'])) if df else '-'} | "
                      f"{(str(int(ea['7075-T6'])) + ' / ' + str(int(ea['6061-T6']))) if ea else '-'} |")
    print("loads N:", rep["loads_N"])


if __name__ == "__main__":
    main()
