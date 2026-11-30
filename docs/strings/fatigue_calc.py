"""STR-05: strain-life numbers for the PX2 limbs (pultruded E-glass), from literature.

Run from the repository root:  python docs/strings/fatigue_calc.py [--twin]
Add --twin to also pull the brace / full-draw surface strain of the target build from draw_force.

Every material number here is `assumed` (literature). Nothing is simulated except the --twin block.
Two S-N forms are used, exactly as the sources fit them:
  linear (MSU, SAND97-3002):  S/S0 = 1 - b log10 N
  power  (MSU, AIAA 2012):    S = A N^B   ->  eps(N) = eps_1e6 * (N/1e6)^B
Strain = stress / E for these fibre-dominated, linear-elastic laminates (sources report it that way).
"""
from __future__ import annotations

import math
import sys

# --- Sources -----------------------------------------------------------------------------------
# [S97]  Mandell J.F., Samborsky D.D., "DOE/MSU Composite Material Fatigue Database: Test Methods,
#        Materials, and Analysis", SAND97-3002, Sandia National Laboratories, Dec 1997.
#        Table on pdf p.116 "Properties of Pultruded EE Blade Materials", R = 0.1 / -1 / 10.
# [A12]  Samborsky D.D., Mandell J.F., Miller D., "The SNL/MSU/DOE Fatigue of Composite Materials
#        Database: Recent Trends", AIAA SDM 2012. Table 7(a), R = 0.1, aligned-strand UD laminates.
# [S02]  Mandell J.F., Samborsky D.D., Cairns D.S., "Fatigue of Composite Materials and Substructures
#        for Wind Turbine Blades", SAND2002-0771, 2002. Sec. 7 (time under load), p.21 (Miner 0.1).

# Pultruded EE blade material [S97 p.116], tension-tension R = 0.1. eps0 = static tensile failure strain.
PULTRUDED_EE = [
    # name, resin, Vf %, b (R=0.1), eps at 1e6 %, static tensile strain %, static compressive strain %
    ("EEAP", "polyester", 48, 0.101, 0.82, 1.9, 2.5),
    ("EEAV", "vinyl ester", 49, 0.100, 0.75, 2.1, 2.3),
    ("EEB", "vinyl ester", 43, 0.100, 0.75, 2.2, 1.6),
    ("EEC", "vinyl ester", 49, 0.100, 0.70, 2.0, 1.5),
]
# Compression-compression R = 10 [S97 p.116]: b and eps at 1e6 (only EEAP, EEAV tested).
PULTRUDED_EE_R10 = {"EEAP": (0.088, 1.25), "EEAV": (0.077, 1.30)}
# Fully reversed R = -1 [S97 p.116] (EEAV only): b, eps at 1e6.
PULTRUDED_EE_RM1 = {"EEAV": (0.068, 0.70)}

# Aligned-strand UD laminates [A12 Table 7(a)], R = 0.1: resin, UTS MPa, B, eps at 1e6 %.
ALIGNED_STRAND = [
    ("AS-EP5", "epoxy", 1369, -0.072, 1.20),
    ("AS-VE4", "vinyl ester", 1340, -0.088, 1.23),
    ("AS-UP5", "polyester", 1382, -0.123, 0.79),
]

N_TARGET = 1e5
LIFE_FACTOR = 10.0  # [S02 p.21]: Miner sum 0.1 instead of 1.0 == factor 10 on life at constant amplitude


def lin_eps(eps_ref: float, n_ref: float, b: float, n: float) -> float:
    """eps(N) on the linear MSU curve anchored at (n_ref, eps_ref)."""
    s0 = eps_ref / (1.0 - b * math.log10(n_ref)) if n_ref > 1 else eps_ref
    return s0 * (1.0 - b * math.log10(n))


def lin_life(eps_ref: float, n_ref: float, b: float, eps: float) -> float:
    s0 = eps_ref / (1.0 - b * math.log10(n_ref)) if n_ref > 1 else eps_ref
    return 10 ** ((1.0 - eps / s0) / b)


def pow_eps(eps_1e6: float, B: float, n: float) -> float:
    return eps_1e6 * (n / 1e6) ** B


def pow_life(eps_1e6: float, B: float, eps: float) -> float:
    return 1e6 * (eps / eps_1e6) ** (1.0 / B)


def rows():
    out = []
    for name, resin, vf, b, e6, et, _ec in PULTRUDED_EE:
        # two anchors: the fitted 1e6 strain, and the static strain (N = 1)
        out.append((f"{name} (anchor 1e6)", resin, "pultruded EE, R=0.1",
                    lin_eps(e6, 1e6, b, N_TARGET), lin_eps(e6, 1e6, b, N_TARGET * LIFE_FACTOR),
                    lin_life(e6, 1e6, b, 1.0), lin_life(e6, 1e6, b, 1.2)))
        out.append((f"{name} (anchor static)", resin, "pultruded EE, R=0.1",
                    lin_eps(et, 1, b, N_TARGET), lin_eps(et, 1, b, N_TARGET * LIFE_FACTOR),
                    lin_life(et, 1, b, 1.0), lin_life(et, 1, b, 1.2)))
    for name, resin, _uts, B, e6 in ALIGNED_STRAND:
        out.append((name, resin, "aligned-strand UD, R=0.1",
                    pow_eps(e6, B, N_TARGET), pow_eps(e6, B, N_TARGET * LIFE_FACTOR),
                    pow_life(e6, B, 1.0), pow_life(e6, B, 1.2)))
    return out


def compression_rows():
    out = []
    for name, _resin, _vf, _b, _e6, _et, ec in PULTRUDED_EE:
        if name in PULTRUDED_EE_R10:
            bc, ec6 = PULTRUDED_EE_R10[name]
            out.append((name, "R=10 data", lin_eps(ec6, 1e6, bc, N_TARGET), lin_eps(ec, 1, bc, N_TARGET)))
        else:  # no R=10 data: borrow the bracket of tested b values with this material's static strain
            out.append((name, "static x b 0.077-0.088",
                        lin_eps(ec, 1, 0.088, N_TARGET), lin_eps(ec, 1, 0.077, N_TARGET)))
    return out


def twin_block():
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
    from px2_twin.core.cad_import import load_snapshot
    from px2_twin.core.engine import load_preset
    from px2_twin.sims.draw_force.sim import SIM

    cad = load_snapshot()
    for name in ("frozen_2026_11_29", "cad_baseline"):
        out, _ = SIM.run(load_preset(name), cad, {})
        o = out if isinstance(out, dict) else out.model_dump()
        eb, ef = o["brace"]["strain_pct"], o["peak_strain_pct"]
        print(f"  {name:20s} brace {eb:.3f} %  full draw {ef:.3f} %  R = {eb / ef:.3f}  (simulated, bending only)")


def main():
    print(f"Tension face, strain-life at N = {N_TARGET:.0e} (mean curve) and at {N_TARGET * LIFE_FACTOR:.0e} "
          f"(= 1e5 with factor {LIFE_FACTOR:.0f} on life). All values assumed (literature).")
    print(f"{'dataset':28s} {'resin':12s} {'eps@1e5 %':>9s} {'eps@1e6 %':>9s} {'N@1.0%':>10s} {'N@1.2%':>10s}")
    for name, resin, _src, e5, e6, n10, n12 in rows():
        print(f"{name:28s} {resin:12s} {e5:9.2f} {e6:9.2f} {n10:10.3g} {n12:10.3g}")
    print("\nCompression face (pultruded EE), eps at 1e5 %, two estimates:")
    for name, how, a, b in compression_rows():
        print(f"  {name:5s} {how:24s} {a:.2f}  {b:.2f}")
    b, e6 = PULTRUDED_EE_RM1["EEAV"]
    print(f"\nFully reversed R=-1, EEAV: eps@1e5 = {lin_eps(e6, 1e6, b, 1e5):.2f} %  (only relevant to dry fire / ringing)")
    if "--twin" in sys.argv:
        print("\nTwin demand:")
        twin_block()


if __name__ == "__main__":
    main()
