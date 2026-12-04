"""AS-SIZE-FE: the verdict table (AS-SIZE value vs FE value at this task's loads), convergence, margins.

Reads hand_xcheck.json (loads, hand rows), knob_fe.jsonl, clamp_fe.jsonl (levels 0..2). Values `simulated` (FE) or
hand; loads `simulated`; allowables `assumed` (7075-T6 503, 6061-T6 276, M6 10.9 940 MPa).

    python docs/as_size_fe/report.py   -> docs/as_size_fe/report.json (and prints the tables)
"""
from __future__ import annotations

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
SY = {"6061-T6": 276.0, "7075-T6": 503.0}


def last(path, key="level"):
    out = {}
    for line in open(path, encoding="utf-8"):
        r = json.loads(line)
        out[r[key]] = r
    return out


def main():
    H = json.loads((HERE / "hand_xcheck.json").read_text(encoding="utf-8"))
    L = H["loads"]["cases"]
    shot, rs, dry = L["154 gr E40"], L["rear stop E40"], L[[k for k in L if k.startswith("dry fire")][0]]
    K = last(HERE / "knob_fe.jsonl")
    C = last(HERE / "clamp_fe.jsonl")
    rep = dict(loads=L, convergence={}, knob={}, clamp={})

    # --- knob: lip peak per kN, L0 (full, 0.2) / L1 (half, 0.1) / L2 (half, 0.1 + 0.05 ball)
    lip = "upper lip (groove flank to countersink, z > 2.0)"
    ring = "bore and lower ring (r <= 5.5, z <= 2.0)"
    for case in ("eye", "eye_cos", "preload"):
        seq = [K[l]["cases"][case]["regions"][lip][0]["vm"] for l in sorted(K)]
        rep["convergence"][f"knob lip, {case}, MPa per kN"] = dict(levels=seq, last_change_pct=round(100 * (seq[-1] / seq[-2] - 1), 1),
                                                                    peak_mem_GB=[K[l]["peak_mem_GB"] for l in sorted(K)])
        seq = [K[l]["cases"][case]["regions"][ring][0]["vm"] for l in sorted(K)]
        rep["convergence"][f"knob countersink lower edge (contact edge), {case}"] = dict(levels=seq, last_change_pct=round(100 * (seq[-1] / seq[-2] - 1), 1))
    k2 = K[max(K)]
    for key, v in k2["combos"].items():
        vm = v["regions"][lip]["vm"]
        rep["knob"][key] = dict(lip_MPa=vm, margin_6061=round(SY["6061-T6"] / vm, 2), margin_7075=round(SY["7075-T6"] / vm, 2),
                                cone_open=v["cone_area_open_fraction"], edge_MPa=v["regions"][ring]["vm"])
    # --- clamp: per kN of clamp load, L0 (0.4) / L1 (0.2 balls) / L2 (0.1 balls)
    regs = {"plate": "tension wall as a plate, away from the half-bore (z -7..14.8, x 4..20)",
            "blind-end corner (wall side)": "tension wall (y -5.55..-2.55, x 4..20, z -9..14.8)",
            "tab and wall root": "tab and wall root (z < -9, outside the bore zone)",
            "spacer edge (fused-spacer corner)": "tension wall at the spacer edge (z 14.8..16)",
            "pin end edge (rigid pin)": "bore zone (r < 3.6 about the pin)",
            "end wall": "end wall and its corners (x < 4.0)"}
    for case in C[max(C)]["cases"]:
        for nm, rg in regs.items():
            seq = [C[l]["cases"][case]["regions"].get(rg, [{"vm": None}])[0]["vm"] for l in sorted(C)]
            rep["convergence"][f"clamp {nm}, {case}, MPa per kN"] = dict(
                levels=seq, last_change_pct=round(100 * (seq[-1] / seq[-2] - 1), 1) if None not in seq[-2:] else None)
    rep["convergence"]["clamp peak_mem_GB"] = [C[l]["peak_mem_GB"] for l in sorted(C)]
    c2 = C[max(C)]["cases"]
    for nm in ("plate", "blind-end corner (wall side)", "tab and wall root"):
        rg = regs[nm]
        row = {}
        for case, F in (("brace | uniform", shot["clamp"]), ("brace | exit on upper half (z > 1)", shot["clamp"]),
                        ("full draw | uniform", rs["clamp"])):
            v = c2[case]["regions"][rg][0]["vm"] * F / 1000
            row[f"{case} @ {F:.0f} N"] = dict(MPa=round(v, 1), margin=round(SY["7075-T6"] / v, 2))
        for case in ("brace | uniform", "brace | exit on upper half (z > 1)"):
            v = c2[case]["regions"][rg][0]["vm"] * dry["clamp"] / 1000
            row[f"dry fire {case} @ {dry['clamp']:.0f} N"] = dict(MPa=round(v, 1), margin=round(SY["7075-T6"] / v, 2))
        rep["clamp"][nm] = row
    # AS-SIZE's clamp value at these loads: clamped-edge plate 0.231 MPa/N of exit force x 0.3060 exit per N of clamp
    rep["clamp"]["AS-SIZE plate value"] = {k: round(0.231 * 0.3060 * F, 1) for k, F in
                                           (("154 gr E40", shot["clamp"]), ("rear stop E40", rs["clamp"]), ("dry fire", dry["clamp"]))}
    (HERE / "report.json").write_text(json.dumps(rep, indent=1), encoding="utf-8", newline="\n")
    print(json.dumps(rep["convergence"], indent=0))
    print(json.dumps(rep["clamp"], indent=1))
    for k, v in rep["knob"].items():
        print(f"{k:42s} {v}")


if __name__ == "__main__":
    main()
