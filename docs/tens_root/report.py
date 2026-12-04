"""TENS-ROOT: convergence table, margins (case x setting x material) and dry-fire capability, from fe_runs.jsonl.

Stresses = FE von Mises per kN of cable (nodal-averaged, TET10, `simulated`) x the cable tension Ts of each case
(TENS-OPT's loads, docs/tens_opt/wing_report.py loads_by_label: twin + BAL-03 after-shot model, `simulated`, E 35 GPa
`assumed`, E40 = x 40/35):
- shot: 154 gr at E40, cable direction at brace (the after-shot peak, AS-SIZE / BAL-04);
- rear stop: static at E40, cable direction at the rear stop;
- dry fire: one dry fire at the crossbow's dry-fire capability (the cam limit, TENS-OPT section 9: EA 280 kN today,
  271 at (b), 266 at (c); Ts by AS-SIZE's log-linear rule on the band 75 / 300 / 1200 kN), cable direction at brace;
  plus the largest EA the part takes without yield (DESIGN_LOCK section 2: no yield at one dry fire, EA 1200 where a
  sensible size allows it).
Allowables `assumed` (handbook, AS-SIZE): yield 6061-T6 276 MPa, 7075-T6 503 MPa. Margin = yield / stress.

Singular points (sharp re-entrant edges of a model, where the FE peak grows without bound with refinement) are listed
apart and kept out of the margins: in the mesh-boolean models of the force-line wing (`new`, O2, O3, O3w) the 90 deg
plan corner at (-199.4, 17.01) where the kept S-joggle meets the new outline (the real part has today's radius there),
O3's front notch at (-198.5, 17.0), and in N4 the front end of the r_in fillet and lower block under the plate at
(-201.0, 12.4, 17.9) (growth +16 % then +38 % on successive halvings: singular; real radius for TENS-ROOT2). The bearing zone (r <= 4.5 mm about the knob axis) is AS-SIZE's hand check
(contact), not read from the FE.

    python docs/tens_root/report.py   -> docs/tens_root/report.json, tables printed as markdown
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = next(p for p in HERE.parents if (p / "pyproject.toml").exists())
sys.path.insert(0, str(ROOT / "docs" / "tens_opt"))

SY = {"6061-T6": 276.0, "7075-T6": 503.0}
EA_CAP = {"a": 280.0, "b": 271.0, "c": 266.0}
LABEL = {"a": "today wing, knob (a)", "b": "new wing, knob (b)", "c": "new wing, knob C ((c) setting)"}
SINGULAR = [((-199.4, 17.01), 0.6, "plan corner where the kept S meets the new outline (modelling artefact)"),
            ((-198.48, 17.0), 0.6, "O3's front notch (re-entrant corner)"),
            ((-199.41, 17.12), 0.6, "O3's front notch, bottom"),
            ((-201.03, 12.37), 2.0, "N4: front end of the r_in fillet / lower block under the plate (z 17.9), a sharp "
                                    "re-entrant edge in the model; peak +16 / +38 % on successive halvings")]


def ts_at_ea(band, ea):
    pts = sorted(band.items())
    for (e0, l0), (e1, l1) in zip(pts, pts[1:]):
        if e0 <= ea <= e1:
            return l0 + (l1 - l0) * math.log(ea / e0) / math.log(e1 / e0)
    raise ValueError(ea)


def ea_at(band, limit):
    pts = sorted(band.items())
    if limit >= pts[-1][1]:
        return 1200.0
    if limit < pts[0][1]:
        return pts[0][0]
    for (e0, l0), (e1, l1) in zip(pts, pts[1:]):
        if l0 <= limit <= l1:
            return e0 * (e1 / e0) ** ((limit - l0) / (l1 - l0))


def loads():
    import wing_report as W
    L = W.loads_by_label()
    out = {}
    for k, lab in LABEL.items():
        r = L[lab]
        out[k] = dict(shot=r["154 gr E40"], rear_stop=r["rear stop E40"],
                      dry_fire=ts_at_ea(r["_band"], EA_CAP[k]), band=r["_band"])
    return out


def is_singular(at):
    for (x, y), r, why in SINGULAR:
        if math.hypot(at[0] - x, at[1] - y) < r:
            return why
    return None


def peaks(rec, case, reg):
    """(real peak, list of singular peaks) for one region and load case."""
    real, sing = None, []
    for p in rec["cases"][case]["regions"][reg]:
        w = is_singular(p["at"])
        if w:
            sing.append(dict(p, why=w))
        elif real is None:
            real = p
    return real, sing


def runs():
    out = {}
    for line in (HERE / "fe_runs.jsonl").read_text(encoding="utf-8").splitlines():
        r = json.loads(line)
        out.setdefault(r["job"]["series"] + "|" + r["job"].get("support", "clamp"), {})[r["job"]["level"]] = r
    return out


def main():
    LD = loads()
    R = runs()
    rep = dict(loads_N={k: {c: round(v, 1) for c, v in d.items() if c != "band"} for k, d in LD.items()},
               convergence={}, margins={}, singular={})
    for key, lev in sorted(R.items()):
        if "notch" in key:
            continue
        series, support = key.split("|")
        geo, knob = series.split("@")
        conv = []
        for L in sorted(lev):
            rec = lev[L]
            row = dict(level=L, n_tet=rec["n_tet"], secs=rec.get("secs"), mem_GB=rec.get("peak_mem_GB"))
            for case in ("brace", "rear stop"):
                rp, sg = peaks(rec, case, "root")
                wp, _ = peaks(rec, case, "wing")
                row[case] = dict(root=rp["vm"], root_at=rp["at"], wing=wp["vm"], wing_at=wp["at"])
                if sg:
                    rep["singular"].setdefault(key, {})[f"L{L} {case}"] = [(s["vm"], s["at"], s["why"]) for s in sg[:2]]
            conv.append(row)
        for i in range(1, len(conv)):
            for case in ("brace", "rear stop"):
                a, b = conv[i - 1][case]["root"], conv[i][case]["root"]
                conv[i][case]["root_change_%"] = round(100 * (b - a) / a, 1)
        rep["convergence"][key] = conv
        fin = conv[-1]
        ld = LD[knob]
        m = dict(level=fin["level"], per_kN={c: {g: fin[c][g] for g in ("root", "wing")} for c in ("brace", "rear stop")},
                 MPa={}, margin={}, largest_EA={})
        for g in ("root", "wing"):
            st = dict(shot=fin["brace"][g] * ld["shot"] / 1000, rear_stop=fin["rear stop"][g] * ld["rear_stop"] / 1000,
                      dry_fire=fin["brace"][g] * ld["dry_fire"] / 1000)
            m["MPa"][g] = {c: round(v, 0) for c, v in st.items()}
            m["margin"][g] = {mat: {c: round(sy / v, 2) for c, v in st.items()} for mat, sy in SY.items()}
            m["largest_EA"][g] = {mat: round(ea_at(ld["band"], sy / (fin["brace"][g] / 1000)), 0) for mat, sy in SY.items()}
        rep["margins"][key] = m
    (HERE / "report.json").write_text(json.dumps(rep, indent=1) + "\n", encoding="utf-8", newline="\n")
    print("| series | level | n_tet | root brace / RS, MPa per kN | change on halving, % | wing brace / RS | mem GB |")
    print("|---|---|---|---|---|---|---|")
    for key, conv in rep["convergence"].items():
        for r in conv:
            print(f"| {key} | L{r['level']} | {r['n_tet']} | {r['brace']['root']:.0f} / {r['rear stop']['root']:.0f} | "
                  f"{r['brace'].get('root_change_%', '-')} / {r['rear stop'].get('root_change_%', '-')} | "
                  f"{r['brace']['wing']:.0f} / {r['rear stop']['wing']:.0f} | {r['mem_GB']} |")
    print()
    print("| series (finest level) | part | shot / rear stop / dry fire, MPa | 6061 margins | 7075 margins | largest EA 6061 / 7075 |")
    print("|---|---|---|---|---|---|")
    for key, m in rep["margins"].items():
        for g in ("root", "wing"):
            s, a, b = m["MPa"][g], m["margin"][g]["6061-T6"], m["margin"][g]["7075-T6"]
            print(f"| {key} L{m['level']} | {g} | {s['shot']:.0f} / {s['rear_stop']:.0f} / {s['dry_fire']:.0f} | "
                  f"{a['shot']} / {a['rear_stop']} / {a['dry_fire']} | {b['shot']} / {b['rear_stop']} / {b['dry_fire']} | "
                  f"{m['largest_EA'][g]['6061-T6']:.0f} / {m['largest_EA'][g]['7075-T6']:.0f} |")
    print()
    print("loads N:", rep["loads_N"])
    print("singular:", json.dumps(rep["singular"])[:1500])


if __name__ == "__main__":
    main()
