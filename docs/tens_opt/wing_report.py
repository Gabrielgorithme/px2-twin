"""TENS-OPT follow-up: Tensioner wing stresses, margins, dry-fire capability and mass for today's wing, (b)'s widened
wing and the new wing, with the root as drawn (the CAD's S-joggle) and filled (proposed), from the FE per kN
(wing_fe.json) and the cable loads at each knob position (twin, BAL-03 lumped after-shot model).

Load cases (cable tension Ts, simulated, E 35 GPa assumed; E 40 = x 40/35): the rear stop (static, cable direction at
the rear stop), the 154 / 250 / 400 gr shots and dry fire at EA 300 / 1200 kN (after-shot peaks, cable direction at
brace, as AS-SIZE). Stress = FE von Mises per kN x Ts (linear model). Allowables (assumed handbook, AS-SIZE): yield
6061-T6 276, 7075-T6 503 MPa; 1e5 shots Goodman on the max principal at 154 gr (6061: 130 / Su 310; 7075: 240 / 572).
Largest dry-fire EA: AS-SIZE's log-linear rule on the Ts band 75 / 300 / 1200 at that knob position.
Regions: "wing" (more than 4.5 mm from the knob axis) and "root" (joggle and wing y < 21, the joggle's front corner
left out: a cusp of the simplified model); the bearing zone is AS-SIZE's slot-end bearing hand check.

    python docs/tens_opt/wing_report.py   -> docs/tens_opt/wing_report.json
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from dryfire_r02 import ea_at  # noqa: E402

E40 = 40 / 35
SY = {"6061-T6": 276.0, "7075-T6": 503.0}
SE = {"6061-T6": (130.0, 310.0), "7075-T6": (240.0, 572.0)}
RHO = {"6061-T6": 2.70e-3, "7075-T6": 2.81e-3}
REG = {"wing": "wing (> 4.5 mm from the knob axis, y >= 21)",
       "root": "root: joggle and wing y < 21 (front corner left out)"}


def load(n):
    return json.loads((HERE / n).read_text(encoding="utf-8"))


def goodman(smax, mat):
    se, su = SE[mat]
    return se / ((smax / 2) / (1 - (smax / 2) / su))


def loads_by_label():
    cand = {r["name"]: r for r in load("candidates.json")["rows"]}
    da = {c["case"]: c for c in load("dryfire_anchor.json")["cases"]}
    dial, leg = load("slot_dial.json"), load("slot_leg.json")
    dry = {tuple(round(v, 3) for v in c["anchor"]): c for c in load("slot_dry.json")["cases"]}
    dr = {s: r for s, r in zip(dial["s"], dial["rows"])}
    lr = {k: r for k, r in zip(leg["k"], leg["rows"])}

    def pack(r, d):
        runs = {(x["gr"], x["ea"]): x["peaks"]["Ts"] for x in d["runs"]}
        return {"rear stop E40": r["rear_stop"]["Ts"] * E40, "154 gr": runs[(154.0, 300.0)],
                "154 gr E40": runs[(154.0, 300.0)] * E40, "250 gr": runs[(250.0, 300.0)],
                "400 gr": runs[(400.0, 300.0)], "dry fire EA 300": runs[(0.0, 300.0)],
                "dry fire EA 1200": runs[(0.0, 1200.0)], "_band": {ea: runs[(0.0, ea)] for ea in (75.0, 300.0, 1200.0)}}

    def k(r):
        return tuple(round(v, 3) for v in r["anchor"])
    return {"today wing, knob (a)": pack(cand["today"], da["today"]),
            "(b) widened wing, knob (b)": pack(cand["H115"], da["H115"]),
            "new wing, knob F (forward end)": pack(dr[-0.08], dry[k(dr[-0.08])]),
            "new wing, knob (b)": pack(dr[0.0], dry[k(dr[0.0])]),
            "new wing, knob C ((c) setting)": pack(lr[0.0], dry[k(lr[0.0])]),
            "new wing, knob L (leg end)": pack(lr[5.0], dry[k(lr[5.0])])}


def masses():
    import wing_geom as W
    from shapely.geometry import box
    geo = {"today": W.today_outline(), "(b) widened": W.b_outline(), "new": W.new_outline(),
           f"new R{W.NOSE_PROPOSED:g}": W.new_outline(W.NOSE_PROPOSED)}
    p = W.joggle_profile(7.0)
    fill = p.union(box(W.FILL_Y, 12.9, 18.0, 17.95)).buffer(0).buffer(1.0, 64).buffer(-1.0, 64).intersection(
        box(7.0, 12.9, 18.0, 23.0))
    fill_mm3 = (fill.area - p.area) * (-199.5 - W.ROOT_X[0])
    out = {}
    for k, (o, s) in geo.items():
        v = (o.area - s.area) * W.T
        out[k] = {m: dict(plate_g=v * RHO[m], with_fill_g=(v + fill_mm3) * RHO[m]) for m in RHO}
    out["fill_mm3"] = fill_mm3
    return out


def main():
    fe = load("wing_fe.json")["runs"]
    L = loads_by_label()
    M = masses()
    rows = []
    for r in fe:
        lab, fill = r["label"], r["fill_y"]
        ld = L[re.sub(r" R[0-9.]+,", ",", lab)]
        row = dict(label=lab, root="filled to y %.1f" % fill if fill else "as drawn (S-joggle)", knob=r["knob"],
                   n_tet=r["n_tet"], per_kN={}, stress={}, margin={}, fatigue={}, largest_EA={}, governs={})
        for reg, key in REG.items():
            b = r["cases"]["brace"][key]
            s = r["cases"]["rear stop"][key]
            row["per_kN"][reg] = dict(brace=b["vm_per_kN"], rear_stop=s["vm_per_kN"], at_brace=b["at"], at_rs=s["at"],
                                      s1_brace=b["s1_per_kN"])
            st = {c: (s["vm_per_kN"] if c == "rear stop E40" else b["vm_per_kN"]) * ld[c] / 1000
                  for c in ld if not c.startswith("_")}
            row["stress"][reg] = st
            for m in SY:
                row["margin"].setdefault(m, {})[reg] = {c: SY[m] / v for c, v in st.items()}
                row["fatigue"].setdefault(m, {})[reg] = goodman(b["s1_per_kN"] * ld["154 gr"] / 1000, m)
                row["largest_EA"].setdefault(m, {})[reg] = ea_at(ld["_band"], SY[m] / (b["vm_per_kN"] / 1000))
        for m in SY:
            mm = {reg: min(v for c, v in row["margin"][m][reg].items() if not c.startswith("dry")) for reg in REG}
            row["governs"][m] = dict(shot_margin_min=min(mm.values()), at=min(mm, key=mm.get),
                                     largest_EA=min(row["largest_EA"][m].values()))
        rows.append(row)
    out = dict(note=__doc__.split("\n\n")[1], masses=M, rows=rows)
    (HERE / "wing_report.json").write_text(json.dumps(out, indent=1, default=float) + "\n", encoding="utf-8",
                                           newline="\n")
    print("mass per wing, g:", {k: {m: (round(v[m]["plate_g"], 2), round(v[m]["with_fill_g"], 2)) for m in RHO}
                                for k, v in M.items() if k != "fill_mm3"}, "fill mm3", round(M["fill_mm3"], 1))
    print("| Wing, knob | root | FE per kN brace / RS: wing, root | Ts 154 gr E40 | wing / root MPa at 154 gr E40 | "
          "min shot margin E40 6061 / 7075 | 1e5 shots 6061 / 7075 | rear stop E40 MPa | largest EA 6061 / 7075 |")
    print("|---|---|---|---|---|---|---|---|---|")
    for w in rows:
        pk, st = w["per_kN"], w["stress"]
        mmin = {m: min(min(w["margin"][m][reg][c] for c in ("154 gr E40", "250 gr", "400 gr", "rear stop E40"))
                       for reg in REG) for m in SY}
        fat = {m: min(w["fatigue"][m].values()) for m in SY}
        print(f"| {w['label']} | {w['root']} | {pk['wing']['brace']:.0f} / {pk['wing']['rear_stop']:.0f}, "
              f"{pk['root']['brace']:.0f} / {pk['root']['rear_stop']:.0f} | {L[re.sub(r' R[0-9.]+,', ',', w['label'])]['154 gr E40']:.0f} | "
              f"{st['wing']['154 gr E40']:.0f} / {st['root']['154 gr E40']:.0f} | {mmin['6061-T6']:.2f} / {mmin['7075-T6']:.2f} | "
              f"{fat['6061-T6']:.2f} / {fat['7075-T6']:.2f} | {max(st['wing']['rear stop E40'], st['root']['rear stop E40']):.0f} | "
              f"{w['governs']['6061-T6']['largest_EA']:.0f} / {w['governs']['7075-T6']['largest_EA']:.0f} |")


if __name__ == "__main__":
    main()
