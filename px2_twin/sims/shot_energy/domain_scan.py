"""Dense scan of the closure against the reference solution (audit BAL-02.3, finding 1).

python -m px2_twin.sims.shot_energy.domain_scan [preset] [json_out] [--workers N] [--x LATCHED_X_B]
python -m px2_twin.sims.shot_energy.domain_scan [preset] --report saved.json   (re-print a saved scan)

--x defaults to the CORE-04 latched x of the frozen preset (-183.126); give latch_contact's x for another preset
(cad_baseline: -183.136, auditor's run of audit BAL-02.3).

Grid: EA 100-1200 kN (12 values), zeta 0.02-0.2 (10 values), bolts 2-30 g (19 values), at the preset's
latched x on the nominal energy. Each point gives the closure's kept fraction (L + D) / E, the closure's
efficiency (if the kept fraction is below 1) and the reference's. The band of the closure inside its domain
(CLOSURE_KEPT_MAX, CLOSURE_ZETA_MIN of energy.py) is read off this grid, together with the band each lower
zeta would have given. Everything is simulated on assumed masses, EA and damping; the reference is the
yardstick (step-converged, energy drift a few mJ), not a measurement.
"""

from __future__ import annotations

import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor

from px2_twin.sims.shot_energy.energy import LATCHED_X_CORE04

EA_KN = (100, 125, 150, 200, 250, 300, 400, 500, 600, 800, 1000, 1200)
ZETAS = (0.02, 0.025, 0.03, 0.04, 0.05, 0.06, 0.075, 0.1, 0.15, 0.2)
BOLTS_G = (2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 16, 18, 20, 23, 26, 30)

_W: dict = {}


def _init(preset: str, x_b: float) -> None:
    from px2_twin.sims.shot_energy.elastic import ElasticFields
    from px2_twin.sims.shot_energy.study import _setup

    *_, p = _setup(preset)
    _W["p"], _W["f"] = p, ElasticFields(p)
    _W["s"] = p.s_at_x(x_b)


def _point(args: tuple[float, float, float]) -> dict:
    from px2_twin.sims.shot_energy.elastic import bow_response, reference_2dof

    ea_kn, z, g = args
    p, f, s = _W["p"], _W["f"], _W["s"]
    E = p.energy_above_brace(s)
    rb = bow_response(f, g, s, ea_kn * 1e3, z)
    kf = (rb["KE_bow_J"] + rb["E_stretch_J"] + rb["D_damp_J"]) / E
    m0 = float(p.m[0])
    ec = max(1.0 - kf, 0.0) * g / (g + m0)  # = launch(..., use="closure")["efficiency"] (same balance)
    q = reference_2dof(f, g, s, ea_kn * 1e3, z)
    return {"ea_kN": ea_kn, "zeta": z, "bolt_g": g, "kept_fraction": kf, "eff_closure": ec,
            "eff_reference": q["efficiency"], "diff_pt": (ec - q["efficiency"]) * 100, "drift_mJ": q["energy_drift_J"] * 1e3}


def scan(preset: str = "frozen_2026_11_29", workers: int = 4, x_b: float = LATCHED_X_CORE04) -> list[dict]:
    pts = [(ea, z, float(g)) for ea in EA_KN for z in ZETAS for g in BOLTS_G]
    with ProcessPoolExecutor(max_workers=workers, initializer=_init, initargs=(preset, x_b)) as ex:
        return list(ex.map(_point, pts, chunksize=8))


def band(rows: list[dict], kept_max: float, zeta_min: float) -> tuple[float, float, int]:
    d = [r["diff_pt"] for r in rows if r["kept_fraction"] <= kept_max and r["zeta"] >= zeta_min - 1e-12]
    return (min(d), max(d), len(d)) if d else (float("nan"), float("nan"), 0)


def report(rows: list[dict]) -> None:
    from px2_twin.sims.shot_energy.energy import CLOSURE_KEPT_MAX, CLOSURE_ZETA_MIN

    print(f"{len(rows)} points: EA {EA_KN[0]}-{EA_KN[-1]} kN ({len(EA_KN)}), zeta {ZETAS[0]}-{ZETAS[-1]} ({len(ZETAS)}), "
          f"bolts {BOLTS_G[0]}-{BOLTS_G[-1]} g ({len(BOLTS_G)}); reference energy drift max {max(abs(r['drift_mJ']) for r in rows):.1f} mJ")
    print(f"\nclosure - reference, points of efficiency, kept fraction <= {CLOSURE_KEPT_MAX}, by zeta (each zeta alone):")
    print("| zeta | in domain | min pt | max pt | worst point (EA kN, g) |")
    print("|---|---|---|---|---|")
    for z in ZETAS:
        sub = [r for r in rows if r["zeta"] == z and r["kept_fraction"] <= CLOSURE_KEPT_MAX]
        if not sub:
            continue
        lo = min(sub, key=lambda r: r["diff_pt"])
        hi = max(sub, key=lambda r: r["diff_pt"])
        print(f"| {z} | {len(sub)} | {lo['diff_pt']:+.2f} | {hi['diff_pt']:+.2f} | low {lo['ea_kN']}, {lo['bolt_g']:g}; high {hi['ea_kN']}, {hi['bolt_g']:g} |")
    print("\nband over the whole domain for each choice of the zeta limit (kept fraction <= "
          f"{CLOSURE_KEPT_MAX}):")
    for zm in ZETAS[:6]:
        lo, hi, n = band(rows, CLOSURE_KEPT_MAX, zm)
        print(f"  zeta >= {zm}: {n} points, {lo:+.2f} to {hi:+.2f} pt" + ("   <- CLOSURE_ZETA_MIN" if abs(zm - CLOSURE_ZETA_MIN) < 1e-12 else ""))
    lo, hi, n = band(rows, CLOSURE_KEPT_MAX, CLOSURE_ZETA_MIN)
    sub = [r for r in rows if r["kept_fraction"] <= CLOSURE_KEPT_MAX and r["zeta"] >= CLOSURE_ZETA_MIN - 1e-12]
    sp = [((1 + r["diff_pt"] / 100 / r["eff_reference"]) ** 0.5 - 1) * 100 for r in sub]  # speed error %, v ~ sqrt(eff)
    print(f"\nin the domain (kept <= {CLOSURE_KEPT_MAX}, zeta >= {CLOSURE_ZETA_MIN}): {n} of {len(rows)} points, "
          f"{lo:+.2f} to {hi:+.2f} pt of efficiency; bolt speed {min(sp):+.2f} to {max(sp):+.2f} %")
    print(f"  lightest in-domain bolt by EA at zeta {CLOSURE_ZETA_MIN} / 0.2 (g): " + "; ".join(
        f"{ea} kN " + " / ".join(
            f"{min((r['bolt_g'] for r in rows if r['ea_kN'] == ea and r['zeta'] == zz and r['kept_fraction'] <= CLOSURE_KEPT_MAX), default=float('nan')):g}"
            for zz in (CLOSURE_ZETA_MIN, 0.2)) for ea in EA_KN))


def main(argv: list[str]) -> None:
    opts, args, i = {}, [], 0
    while i < len(argv):
        if argv[i].startswith("--"):
            opts[argv[i][2:]] = argv[i + 1]
            i += 2
        else:
            args.append(argv[i])
            i += 1
    if "report" in opts:  # re-read a saved scan (no new runs)
        with open(opts["report"], encoding="utf-8") as fh:
            rows = json.load(fh)
        print(f"preset {args[0] if args else '?'}, from {opts['report']} (simulated on assumed masses, EA, damping)")
        report(rows)
        return
    workers = int(opts.get("workers", 4))
    x_b = float(opts.get("x", LATCHED_X_CORE04))
    preset = args[0] if args else "frozen_2026_11_29"
    t0 = time.time()
    rows = scan(preset, workers, x_b)
    print(f"preset {preset}, latched x {x_b}; {time.time() - t0:.0f} s with {workers} workers "
          "(simulated on assumed masses, EA, damping)")
    report(rows)
    if len(args) > 1:
        with open(args[1], "w", encoding="utf-8", newline="\n") as fh:
            json.dump(rows, fh, indent=0)
        print(f"wrote {args[1]}")


if __name__ == "__main__":
    main(sys.argv[1:])
