"""SHOT-CORD step 3: every part a normal shot loads, over 25 000 shots, at the old shot load and at the new set.

    python -m docs.ballistics.cord.parts        writes loads.json, parts.json and parts.md from runs.json and screw.json

No new solve. u = recorded stress x load ratio / limit, each part with its own load; exact for linear solves, an estimate for contact
spots. Loads per side, N; limb E 37 GPa, 190 gr. The set is the highest peak of each load over all 190 gr runs with the cord of the
dry-fire rule (EA 313 kN); the peaks don't fall at the same instant, so using them together is on the safe side. Limits: 7075-T6
338 MPa from 0 to maximum (ledger #24), targets u 0.85 (#23) and cam margin 1.3 (#26). Simulated on assumed inputs."""

from __future__ import annotations

import json
import math
from pathlib import Path

from docs.ballistics.free_tip.parts import m12
from docs.dryfire.rejudge.rejudge import W3, screw

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
RUNS = json.loads((HERE / "runs.json").read_text(encoding="utf-8"))
KEY = dict(Ts="Ts_knob", Tp="Tp_cam", pin="axle", clamp="limb_end")
SF, E7 = 338.0, 71700.0
OLD = dict(Ts=1376.4, Tp=626.7, pin=1763.9, clamp=1488.6)


def peaks(r: dict) -> dict:
    p = {k: max(v) for k, v in r["peak"].items()}
    return dict(Ts=max(p["Ts_knob"], p["Ts_cam"]), Tp=max(p["Tp_cam"], p["Tp_nock"]), pin=p["axle"], clamp=p["limb_end"])


def span(eas: tuple, gr: int = 190) -> dict:
    rows = [peaks(r) for n, r in RUNS.items() for ea in [float(n.split("EA ")[1].split(" |")[0])] if n.startswith(f"{gr} gr") and eas[0] <= ea <= eas[1]]
    return dict(runs=len(rows), low={k: min(r[k] for r in rows) for k in OLD}, middle={k: sorted(r[k] for r in rows)[len(rows) // 2] for k in OLD},
                high={k: max(r[k] for r in rows) for k in OLD})


def yielded(peeq: float, load: float) -> float:
    """Elastic stress per newton of a spot whose elastic-plastic solve left the strain ``peeq`` at ``load`` (Neuber, by hand)."""
    return math.sqrt(460.0 * (460.0 / E7 + peeq) * E7) / load


def knob_lip(ts: float) -> float:
    """DRYFIRE-GAINS' knob, the lip's worst spot (cos law) at the new torque's highest clamp, 6.25 kN; whole stress on the limit."""
    c = json.loads((REPO / "docs/dryfire/gains/knob.json").read_text(encoding="utf-8"))["L2 d0.4 rh5.88"]["cases"]
    a, b = (max(v[0] for v in c[f"shot 1416 | eye_cos | preload {p} kN"]["surface"].values()) for p in ("4.167", "5.833"))
    k = (b - a) / (5.833 - 4.167)
    fixed = b - k * 5.833
    return k * 6.25 + fixed * ts / 1416.0


def rows() -> list[tuple]:
    fe = json.loads((REPO / "docs/dryfire/settle/parts_fe.json").read_text(encoding="utf-8"))
    neck = fe["cam_t5_string_fine"]["peaks"][0]["vm_MPa"] / 2500.0
    sc = json.loads((HERE / "screw.json").read_text(encoding="utf-8"))["cases"]
    both = lambda L: max(L["Tp"] / 645.85, L["Ts"] / 1415.75)  # noqa: E731
    fea = max(sc["low_shot"]["swing_MPa"], sc["high_shot"]["swing_MPa"])
    fe_hi = max(sc["low_2700"]["swing_MPa"] / 2700.0, fea / 1348.7)
    return [
        ("Cam in his CAD (d13)", "worst spot", lambda L: 175.4 * both(L), SF, 1 / 1.3, "simulated", "cam_dryproof/fe.json cad_shot_fine"),
        ("Next cam (CAM-TRACKS t5)", "round by the cable groove", lambda L: 171.2 * both(L), SF, 1 / 1.3, "simulated", "cam_tracks/fe.json t5_shot_fine"),
        ("Next cam (CAM-TRACKS t5)", "string post neck", lambda L: neck * L["Tp"], SF, 1 / 1.3, "simulated", "dryfire/settle/parts_fe.json"),
        ("Cable knob", "lip, highest clamp", lambda L: knob_lip(L["Ts"]), SF, 0.85, "simulated, clamp assumed", "dryfire/gains/knob.json"),
        ("Knob screw M6x20 12.9", "bending, hand upper bound (all the pull on the screw)", lambda L: 0.5 * L["Ts"] * 3.5 / W3, 256.0, 0.85, "assumed (hand)", "free_tip/parts.py"),
        ("Knob screw M6x20 12.9", "bending, read from the contact solves", lambda L: fe_hi * L["Ts"], 256.0, 0.85, "simulated, one density", "screw.json"),
        ("Knob screw M6x20 12.9", "same, screw finger loose, no friction", lambda L: sc["loose_h40"]["swing_MPa"] / 1348.7 * L["Ts"], 256.0, 0.85, "simulated, one density", "screw.json"),
        ("Knob screw M6x20 12.9", "one shot, on yield", lambda L: screw(L["Ts"], 6250.0), 1100.0, 0.85, "assumed (hand, upper bound)", "dryfire/rejudge/rejudge.py"),
        ("Tensioner", "knob slot edge", lambda L: 169.3 / 1348.7 * L["Ts"], SF, 0.85, "simulated (shape of 12-22; 12-23 edit within 5 %)", "tens_resolve/slot_nose/results.json"),
        ("Tensioner", "rear corner", lambda L: 366.0 / 3481.1 * L["Ts"], SF, 0.85, "simulated", "dryfire/gains/results.json"),
        ("Tensioner screws M4x12", "shear with twist", lambda L: m12(L["Ts"]), 1.0, 0.85, "assumed (hand, upper bound)", "free_tip/parts.py"),
        ("Limb clamp", "slot face over the bore", lambda L: yielded(0.0022, 4750.0) * L["pin"], SF, 0.85, "simulated, scaled: estimate", "dryfire/settle/README.md 7"),
        ("Limb clamp", "wall by the limb slot", lambda L: 437.0 / 4534.5 * L["pin"], SF, 0.85, "simulated, scaled: estimate", "dryfire/gains/results.json"),
        ("Limb clamp cap", "mouth of the bore", lambda L: yielded(0.00289, 4750.0) * L["pin"], SF, 0.85, "simulated, scaled: estimate", "dryfire/settle/README.md 7"),
        ("Cam axle, ASP23", "bending", lambda L: 526.0 / 1814.5 * L["pin"], 951.6, 0.85, "simulated; limit of a sister steel", "axle_bend/results.json"),
        ("Rear limb holder, 6061", "inner corner", lambda L: 218.4 / 3752.9 * L["clamp"], 276.0, 0.85, "simulated; yield governs (hand)", "dryfire/gains/results.json"),
        ("Riser", "window end", lambda L: 0.0916601 * L["clamp"], SF, 0.85, "simulated", "effort/rows.json riser_window_end_fatigue"),
        ("Cam bearing HK0608 (Koyo)", "static rating, a guideline he closed 12-20", lambda L: L["pin"], 1950.0, 0.85, "maker's rating", "reviews/CAM_BEARING_2026-12-14.md"),
        ("Cable", "at the knob eye, one pull", lambda L: L["Ts"], 4777.0, 0.85, "assumed strength; no fatigue data", "STR-SIZE"),
        ("String", "at the cam post, one pull", lambda L: L["Tp"], 3091.0, 0.85, "assumed strength; no fatigue data", "STR-SIZE"),
    ]


def main() -> None:
    L = dict(old=OLD, best_209=span((209, 209)), cord_170_250=span((170, 250)), cord_313=span((313, 313)),
             bolts={f"{gr} gr": dict(cord_209=peaks(RUNS[f"{gr} gr EA 209"]), cord_170_250=span((170, 250), gr)["high"], cord_313=peaks(RUNS[f"{gr} gr EA 313"])) for gr in (190, 250, 400)},
             bolt_mps={n: r["bolt_mps"] for n, r in RUNS.items() if "|" not in n})
    hi = {k: float(math.ceil(v / 10.0) * 10) for k, v in L["cord_313"]["high"].items()}
    L["set"] = hi
    best = L["best_209"]["middle"]
    (HERE / "loads.json").write_text(json.dumps(L, indent=1) + "\n", encoding="utf-8", newline="\n")
    out = [dict(part=p, spot=s, limit=lim, target=round(t, 3), label=lab, source=src, u_old=round(f(OLD) / lim, 2), u_best=round(f(best) / lim, 2),
                u_set=round(f(hi) / lim, 2), ok=f(hi) / lim <= t) for p, s, f, lim, t, lab, src in rows()]
    (HERE / "parts.json").write_text(json.dumps(dict(note=__doc__, rows=out), indent=1) + "\n", encoding="utf-8", newline="\n")
    md = ["Written by `parts.py`. Loads N per side (cable / string / axle / limb end): old " + " / ".join(f"{OLD[k]:.0f}" for k in OLD)
          + "; best cord 209 kN " + " / ".join(f"{best[k]:.0f}" for k in ("Ts", "Tp", "pin", "clamp")) + "; **set, 313 kN "
          + " / ".join(f"{hi[k]:.0f}" for k in ("Ts", "Tp", "pin", "clamp")) + "**.", "",
          "| Part | Spot | u old | u best cord | **u new set** | Target | Holds | Label | Source |", "|" + "---|" * 9]
    md += [f"| {r['part']} | {r['spot']} | {r['u_old']:.2f} | {r['u_best']:.2f} | **{r['u_set']:.2f}** | {r['target']:.2f} | {'yes' if r['ok'] else '**no**'} | {r['label']} | {r['source']} |" for r in out]
    (HERE / "parts.md").write_text("\n".join(md) + "\n", encoding="utf-8", newline="\n")
    print("\n".join(md))
    print(json.dumps({k: v for k, v in L.items() if k != "bolt_mps"}, indent=0, default=float))
    print(json.dumps(L["bolt_mps"]))


if __name__ == "__main__":
    main()
