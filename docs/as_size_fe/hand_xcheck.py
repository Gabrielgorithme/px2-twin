"""AS-SIZE-FE: this task's load set and the hand cross-checks of the parts whose governing section is simple.

Loads (`simulated`, BAL-03 lumped model at the knob settings of TENS-OPT, docs/tens_opt/dryfire_r02.json; E 40 =
E 35 x 40/35 `assumed`, as BAL-04 / CAD-A):
- 154 gr shot E40 at the worst setting on the slot, (c) B(-196.95, 39.99) (every load is largest there or within 1 %);
- rear stop E40: cable Ts 805 N at (c) (TENS-ROOT table); primary Tp <= 600 N (the string-force hard limit, an upper bound); tip load per limb 367 N axial (STR-08, E 40, cushion
  stiff, worst) -> clamp load (both limbs) 2 x 367 / 0.8343 = 880 N along the full-draw tip direction; axle = clamp;
- one dry fire at the cam's EA limit at (c), EA 266 kN (E35; cap of TENS-OPT section 9), loads by AS-SIZE's
  log-linear rule between the band points of the (c) solve.
Allowables `assumed` (handbook, as AS-SIZE). Margin = allowable / stress.

    python docs/as_size_fe/hand_xcheck.py   -> docs/as_size_fe/hand_xcheck.json
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = next(p for p in HERE.parents if (p / "pyproject.toml").exists())
E40 = 40.0 / 35.0


def load_set():
    d = json.loads((ROOT / "docs" / "tens_opt" / "dryfire_r02.json").read_text(encoding="utf-8"))
    c = next(c["table"] for c in d["cases"] if c["table"]["name"].startswith("leg 0.0 mm = (c)"))
    cap = c["cap"]
    dry = {}
    for k in ("Tp", "Ts", "axle", "clamp"):
        l0, l1 = c["dry"]["75.0"][k], c["dry"]["300.0"][k]
        f = math.log(cap / 75.0) / math.log(300.0 / 75.0)
        dry[k] = l0 + f * (l1 - l0)
    shot = {k: v * E40 for k, v in c["shot154"].items()}
    rs_clamp = 2 * 367.0 / (561.415 / 672.957)
    # Tp at the rear stop: bounded by the hard limit on the string force, 600 N at E 40 (DESIGN_LOCK section 2)
    rear = dict(Tp=600.0, Ts=805.0, axle=rs_clamp, clamp=rs_clamp)
    return dict(setting=c["name"], cap_EA_kN=round(cap, 1),
                cases={"154 gr E40": {k: round(v, 1) for k, v in shot.items()},
                       "rear stop E40": {k: (None if v is None else round(v, 1)) for k, v in rear.items()},
                       f"dry fire EA {cap:.0f} (cam limit)": {k: round(v, 1) for k, v in dry.items()}},
                fe_per_kN_cam_r02=d["fe_per_kN"], limits_N=d["limits_N"])


SY = {"6061-T6": 276.0, "7075-T6": 503.0, "M6 10.9": 940.0, "dowel": 1300.0, "alloy steel (CAD)": 620.4,
      "CuSn8": 200.0}
M6 = dict(d3=4.773, As=20.1)


def rows(L):
    out = []

    def add(part, section, key, coef, allow, simple, why, xcheck, note=""):
        for case, ld in L["cases"].items():
            F = ld.get(key)
            if F is None:
                continue
            v = coef(F) if callable(coef) else coef * F
            out.append(dict(part=part, section=section, case=case, load=key, load_N=F, value_MPa=round(v, 1),
                            allowable=allow, margin=round(allow / v, 2), simple=simple, why=why, xcheck=xcheck,
                            note=note))
    # axle pin: simple beam
    zp = math.pi * 6.0 ** 3 / 32
    c_pin = (17.2 / 4 - 8.4 / 8) / zp
    for mat in ("dowel", "alloy steel (CAD)"):
        add(f"6x25 axle pin ({mat})", "mid-span bending, span 17.2 between bore centres, cam load over 8.4", "axle",
            c_pin, SY[mat], True, "round pin in 3-point bending: a beam",
            "clevis-pin formula M = F/2 (g/2 + t/2) - F/2 (b/4), g 9.2, t 8, b 8.4: 3.25 F, identical; reactions at the "
            "bore inner edges (stiff pin, edge loading) give 1.25 F: AS-SIZE's value is the upper bound")
    add("Bore sleeve 6/10 x 8.4 (CuSn8)", "pin bearing, cos peak", "axle", 4 / math.pi / (6.0 * 8.4), SY["CuSn8"], True,
        "bearing of a close-fit pin", "mean pressure F/(d L) x 4/pi; the cos law is the standard close-fit peak")
    add("Cam bore Ø10 (7075-T6)", "sleeve bearing, cos peak", "axle", 4 / math.pi / (10.0 * 8.4), SY["7075-T6"], True,
        "bearing", "as above")
    add("Cam bore Ø10 (7075-T6)", "shear-out, wall 4.5 to the R9.5 groove bottom", "axle", 1 / (2 * 4.5 * 8.4),
        0.577 * SY["7075-T6"], True, "two shear planes in front of a pin", "lug shear-out (Bruhn): same 2 e t planes")
    p_peak = 4 / math.pi / (10.0 * 8.4)
    add("Cam bore Ø10 (7075-T6)", "1.0 wall behind the R7.5 hub groove (if kept): strip 3.0 fixed-fixed", "axle",
        math.cos(math.radians(46)) * p_peak * 3.0 ** 2 / (2 * 1.0 ** 2), SY["7075-T6"], True,
        "thin strip, but bounded: an upper bound with a margin above 4",
        "even with a notch factor of 2 at the strip ends the margin stays above 2 (no FE needed)")
    add("LimbClamp half-bore (7075-T6, CAD-B)", "bearing F/2 on 6.05 x 8, x2 edge loading", "axle",
        2.0 / (6.05 * 8.0), SY["7075-T6"], True, "bearing", "the clamp FE's bore zone (clamp_fe.py) also gives it")
    # M6 countersunk 10.9: AS-SIZE's two rows, then the combination it left out (preload tension + bending once
    # the joint slips: mu P < Ts for any preload an M6 can hold, see the handoff)
    A3 = math.pi / 4 * M6["d3"] ** 2
    Z3 = math.pi * M6["d3"] ** 3 / 32
    add("M6x16 countersunk 10.9", "AS-SIZE clamped: shear on d3, 4/3 peak", "Ts", 4 / 3 / A3, 0.577 * SY["M6 10.9"],
        True, "bolt", "valid only if the joint does not slip: mu P >= Ts needs P >= 12 kN at mu 0.15 (not reachable)")
    add("M6x16 countersunk 10.9", "AS-SIZE no preload: cantilever 2.5 from the wing face, von Mises", "Ts",
        lambda F: math.sqrt((2.5 * F / Z3) ** 2 + 3 * (4 / 3 * F / A3) ** 2), SY["M6 10.9"], True, "bolt", "")
    for P in (3000.0, 5000.0, 8000.0):
        for arm in (2.5, 3.5):
            add("M6x16 countersunk 10.9", f"preload {P/1000:.0f} kN on As + cantilever {arm} from the wing face, von Mises",
                "Ts", lambda F, P=P, arm=arm: math.sqrt((P / M6["As"] + arm * F / Z3) ** 2 + 3 * (4 / 3 * F / A3) ** 2),
                SY["M6 10.9"], True, "bolt in tension and bending: a beam",
                "arm 2.5: AS-SIZE's; 3.5: the head's cone contact centroid (knob z 2.2-3.0) plus 1 mm of slot-edge "
                "crush (sensitivity)")
    # strings (cord not chosen: assumed strengths)
    add("Cable (eyes on R8 and R7.5)", "tension vs 7200 N at the eye (assumed cord)", "Ts", 1.0, 7200.0, True,
        "a rope: no section to model", "", note="value in N")
    add("Primary string half (eye on R4.0)", "tension vs 6000 N at the eye (assumed cord)", "Tp", 1.0, 6000.0, True,
        "a rope", "", note="value in N")
    # cam roots: AS-SIZE / CAD-A R0.2 FE per kN, linear scaling
    fe = L["fe_per_kN_cam_r02"]
    for nm, key, k in (("Cam primary post root R0.2", "Tp", "post"), ("Cam H1 boss root R0.2", "Ts", "h1"),
                       ("Cam lug and pillar R0.2 model", "Tp", "lug"), ("Cam H1 lobe at the boss root", "Ts", "h1_lobe"),
                       ("Cam primary groove", "Tp", "post_groove"), ("Cam H1 cable groove", "Ts", "h1_groove")):
        add(nm, "FE per kN x load (scaled)", key, fe[k][0] / 1000.0, SY["7075-T6"], False, "already 3D FE (CAD-A r02)",
            "scaling check: converged (<1 %), linear, load direction fixed by the cam's own groove (not the knob)")
    return out


def main():
    L = load_set()
    out = dict(task="AS-SIZE-FE", provenance="loads simulated (BAL-03 lumped model via TENS-OPT, E40 x40/35 assumed); "
               "allowables and hand methods assumed", loads=L, rows=rows(L))
    (HERE / "hand_xcheck.json").write_text(json.dumps(out, indent=1), encoding="utf-8", newline="\n")
    print(json.dumps(L["cases"], indent=1), L["cap_EA_kN"])
    for r in out["rows"]:
        print(f"{r['part'][:34]:34s} {r['section'][:60]:60s} {r['case'][:22]:22s} {r['value_MPa']:8.1f} {r['margin']:6.2f}")


if __name__ == "__main__":
    main()
