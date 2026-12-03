"""TENS-OPT follow-up: dry-fire capability and shot margins with the cam's post roots as CAD-A drew them (R0.2), at
today's knob, along the (b)->(c) slot and on the take-up leg.

Limits: first-yield load of each root from the R0.2 FE (CAD-A re-run of AS-SIZE's models, finest mesh;
docs/as_size/cam_post_fe_r02.json, cam_h1_fe_r02.json), 7075-T6 yield 503 MPa (assumed). The other parts keep
AS-SIZE's coefficients (stress per N at its EA 300 row). Largest EA: AS-SIZE's log-linear rule between the band
points 75 / 300 / 1200 kN, on the loads solved at each knob position (BAL-03 lumped model, `slot_dry.json` and
`dryfire_anchor.json`). E 40: loads x 40/35 (CAD-A's rule). Normal-shot margins at E 35 / E 40 and the 1e5-shot
Goodman margin (max principal, AS-SIZE S-N: 240 MPa at 1e5, Su 572) for the two roots.

All loads simulated (assumed model inputs); FE simulated on an assumed model; allowables assumed.

    python docs/tens_opt/dryfire_r02.py   -> docs/tens_opt/dryfire_r02.json
"""
from __future__ import annotations

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
AS = HERE.parent / "as_size"
E40 = 40.0 / 35.0
SY7 = 503.0
SE, SU = 240.0, 572.0


def fe_per_kN(name, key):
    d = json.loads((AS / name).read_text(encoding="utf-8"))
    reg = d["runs"][-1]["regions"][key]  # finest mesh, as CAD-A
    return reg["vm_per_kN"], reg["s1_per_kN"]


POST = fe_per_kN("cam_post_fe_r02.json", "post root z 0.3..0.6 with the root radius")
LUG = fe_per_kN("cam_post_fe_r02.json", "lug and pillar (z < 0.28), outside 0.3 mm of the fixed bore")
PGROOVE = fe_per_kN("cam_post_fe_r02.json", "groove (post, z 0.6..3.6)")
H1 = fe_per_kN("cam_h1_fe_r02.json", "boss root with the root radius (z -0.6..0)")
H1LOBE = fe_per_kN("cam_h1_fe_r02.json", "lobe (z > 0), 1 mm inside the held cut")
H1GROOVE = fe_per_kN("cam_h1_fe_r02.json", "cable groove (z -3.6..-0.6)")

# load at first yield, N (key, limit)
LIMITS = {
    "cam primary post root R0.2 (Tp)": ("Tp", SY7 / POST[0] * 1000),
    "cam lug and pillar R0.2 model (Tp)": ("Tp", SY7 / LUG[0] * 1000),
    "cam primary groove (Tp)": ("Tp", SY7 / PGROOVE[0] * 1000),
    "cam H1 boss root R0.2 (Ts)": ("Ts", SY7 / H1[0] * 1000),
    "cam H1 lobe at boss root R0.2 model (Ts)": ("Ts", SY7 / H1LOBE[0] * 1000),
    "cam H1 cable groove (Ts)": ("Ts", SY7 / H1GROOVE[0] * 1000),
    # AS-SIZE hand coefficients (docs/handoffs/AS-SIZE.md section 2, EA 300 row)
    "CableKnob countersink, 6061 (Ts)": ("Ts", 276.0 / 85.0 * 1657.2),
    "M6 10.9 shear, clamped (Ts)": ("Ts", 0.577 * 940.0 / 124.0 * 1657.2),
    "Tensioner slot-end bearing 6 x 5.1, 6061 (Ts)": ("Ts", 276.0 / 81.0 * 1657.2),
    "Tensioner ligament shear-out 4.40, 6061 (Ts)": ("Ts", 0.577 * 276.0 / 46.0 * 1657.2),
}


def ea_at(loads: dict, limit: float):
    pts = sorted(loads.items())
    if limit >= pts[-1][1]:
        return 1200.0
    if limit < pts[0][1]:
        return pts[0][0]
    for (e0, l0), (e1, l1) in zip(pts, pts[1:]):
        if l0 <= limit <= l1:
            return e0 * (e1 / e0) ** ((limit - l0) / (l1 - l0))
    # non-monotonic band (EA 75 above EA 300 is not seen here); fall back to the upper segment
    return None


def goodman(smax):
    sa = sm = smax / 2.0
    return SE / (sa / (1.0 - sm / SU))


def case_table(name, runs):
    R = {(r["gr"], r["ea"]): r["peaks"] for r in runs}
    dry = {ea: R[(0.0, ea)] for ea in (75.0, 300.0, 1200.0)}
    out = dict(name=name, shot154=R[(154.0, 300.0)], shot250=R[(250.0, 300.0)], shot400=R[(400.0, 300.0)], dry=dry,
               caps={}, caps_E40={})
    for lab, (key, lim) in LIMITS.items():
        loads = {ea: dry[ea][key] for ea in dry}
        out["caps"][lab] = ea_at(loads, lim)
        out["caps_E40"][lab] = ea_at(loads, lim / E40)
    out["cap"] = min(v for v in out["caps"].values() if v is not None)
    out["cap_by"] = min(out["caps"], key=lambda k: out["caps"][k] if out["caps"][k] is not None else 1e9)
    out["cap_E40"] = min(v for v in out["caps_E40"].values() if v is not None)
    out["cap_E40_by"] = min(out["caps_E40"], key=lambda k: out["caps_E40"][k] if out["caps_E40"][k] is not None else 1e9)
    roots = {}
    for lab, (vm, s1), key in (("post root R0.2", POST, "Tp"), ("H1 boss root R0.2", H1, "Ts")):
        s = {gr: vm * R[(gr, 300.0)][key] / 1000 for gr in (154.0, 250.0, 400.0)}
        roots[lab] = dict(
            shot_MPa=s, margin={gr: SY7 / v for gr, v in s.items()}, margin_E40={gr: SY7 / (v * E40) for gr, v in s.items()},
            fatigue_1e5_margin=goodman(s1 * R[(154.0, 300.0)][key] / 1000),
            EA300_MPa=vm * dry[300.0][key] / 1000, EA300_margin=SY7 / (vm * dry[300.0][key] / 1000))
    out["roots"] = roots
    return out


def main():
    cases = []
    da = {c["case"]: c for c in json.loads((HERE / "dryfire_anchor.json").read_text(encoding="utf-8"))["cases"]}
    cases.append(dict(table=case_table("(a) today B(-188.19, 27.68)", da["today"]["runs"]), anchor=da["today"]["anchor"]))
    sd = json.loads((HERE / "slot_dry.json").read_text(encoding="utf-8"))["cases"]
    dial = json.loads((HERE / "slot_dial.json").read_text(encoding="utf-8"))
    leg = json.loads((HERE / "slot_leg.json").read_text(encoding="utf-8"))
    names = {}
    for s, r in zip(dial["s"], dial["rows"]):
        names[tuple(round(v, 3) for v in r["anchor"])] = f"dial s {s:.2f}" + (" = (b)" if s == 0 else " = forward end" if s < 0 else " = (c) as specified" if s == 1 else "")
    for k, r in zip(leg["k"], leg["rows"]):
        names[tuple(round(v, 3) for v in r["anchor"])] = f"leg {k:.1f} mm" + (" = (c) setting, s 0.993" if k == 0 else "")
    for c in sd:
        key = tuple(round(v, 3) for v in c["anchor"])
        cases.append(dict(table=case_table(names.get(key, str(key)), c["runs"]), anchor=c["anchor"]))
    out = dict(note=__doc__.split("\n\n")[1], limits_N={k: v[1] for k, v in LIMITS.items()},
               fe_per_kN=dict(post=POST, lug=LUG, post_groove=PGROOVE, h1=H1, h1_lobe=H1LOBE, h1_groove=H1GROOVE),
               cases=cases)
    (HERE / "dryfire_r02.json").write_text(json.dumps(out, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")
    print("limits N", {k: round(v[1]) for k, v in LIMITS.items()})
    for c in cases:
        t = c["table"]
        r = t["roots"]
        print(f"{t['name']:<34} cap E35 {t['cap']:.0f} ({t['cap_by'][:22]}) E40 {t['cap_E40']:.0f} ({t['cap_E40_by'][:22]}) | "
              f"post 154: {r['post root R0.2']['shot_MPa'][154.0]:.0f} m{r['post root R0.2']['margin'][154.0]:.2f}/{r['post root R0.2']['margin_E40'][154.0]:.2f} "
              f"fat {r['post root R0.2']['fatigue_1e5_margin']:.2f} EA300 {r['post root R0.2']['EA300_MPa']:.0f} | "
              f"H1 154: {r['H1 boss root R0.2']['shot_MPa'][154.0]:.0f} m{r['H1 boss root R0.2']['margin'][154.0]:.2f}/{r['H1 boss root R0.2']['margin_E40'][154.0]:.2f} "
              f"fat {r['H1 boss root R0.2']['fatigue_1e5_margin']:.2f} EA300 {r['H1 boss root R0.2']['EA300_MPa']:.0f}")
        print("     caps", {k[:26]: (round(v) if v else v) for k, v in t["caps"].items()})


if __name__ == "__main__":
    main()
