"""STRETCH-ON: the build p2_sized with strings of fixed length (old) and with strings that stretch (new), whole DAG.

    python -m docs.strings.STRETCH-ON.compare is not importable (the dash): run it by path from the repo root:
    python docs/strings/STRETCH-ON/compare.py run old 35      # one case -> scratch/stretchon/<old|new>_<E>.json
    python docs/strings/STRETCH-ON/compare.py table           # all cases -> docs/strings/STRETCH-ON/compare.json + a table

Same code for both: old = the definition without its string_stretch entry (bit-identical to the twin before the switch).
E 35 GPa is the page's limb, E 37 the design case. Simulated on assumed inputs."""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
OUT = ROOT / "scratch" / "stretchon"
HERE = Path(__file__).resolve().parent


def run(case: str, e_gpa: float) -> None:
    from px2_twin.core.cad_import import load_snapshot
    from px2_twin.core.engine import TwinEngine
    from px2_twin.twin import build as B

    defn = B.load_definition("p2_sized")
    if case == "old":
        defn.pop("string_stretch")
    own = B.build_design

    def with_e(d):
        out = own(d)
        out.limbs_strings.E_GPa = float(e_gpa)
        return out

    B.build_design = with_e
    t0 = time.time()
    res = B._run_uncached("p2_sized", defn, TwinEngine(), load_snapshot(B._v(defn, "cad_snapshot")))
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"{case}_{e_gpa:g}.json").write_text(res.model_dump_json(), encoding="utf-8", newline="\n")
    print(f"{case} E {e_gpa:g}: {time.time() - t0:.0f} s")


def rows(d: dict) -> dict[str, float]:
    s, b = d["sims"], d["summary"]["build"]
    df, sd, st = s["draw_force"], s["shot_dynamics"], b["seat"]
    chk = {c["id"]: c for c in d["checks"]}
    r = {
        "latched force on the nut, N": st["nut"]["latched"]["hook_N"],
        "full draw on the hooks, N": st["sliders"]["full_draw_N"],
        "rear stop on the hooks, N": st["sliders"]["rear_stop_N"],
        "string tension Tp at rear stop, N": st["sliders"]["rear_stop_Tp_N"],
        "cable tension Ts at rear stop, N": st["sliders"]["rear_stop_Ts_N"],
        "hand force, whole cocking, N": st["sliders"]["hand_peak_N"],
        "limb strain at full draw (total), %": df["points"][-1]["strain_total_pct"],
        "limb strain, cocking peak (total), %": st["sliders"]["rear_stop_strain_total_pct"],
        "draw_strain check (surface), %": df["peak_strain_pct"],
        "stored energy at full draw, J": df["stored_energy_J"],
        "hook work minus stored energy, mJ": 1e3 * (df["work_hook_J"] - df["stored_energy_J"]),
        "energy for the shot, J": sd["E_shot_J"],
        "latched energy from the draw curve, J": st["nut"]["latched"]["dU_J"],
        "shot potential against the draw curve, mJ": 1e3 * sd["Uc_residual_J"],
        "worst energy residual in a shot, mJ": 1e3 * max([q["energy_residual_max_J"] for q in sd["rows"]]
                                                          + [sd["dry_fire"]["energy_residual_max_J"]]),
        "dry fire nock speed at brace, m/s": sd["dry_fire"]["v_bolt_mps"],
        "trigger pull at this load, N": s["latch_contact"]["peak_trigger_pull_N"],
        "lightest trigger pull (judged), N": chk["latch_trigger_pull_min"]["value"],
        "190 gr likely energy (11 J check), J": chk["bolt_energy_floor_target"]["value"],
        "BAL-02 energy for the shot, J": s["shot_energy"]["E_shot_J"],
        "brace string tension, N": df["brace"]["Tp_N"],
    }
    for q in sd["rows"]:
        g = f"{q['bolt_gr']:g} gr"
        r[f"{g}: bolt energy upper, J"] = q["KE_bolt_J"]
        r[f"{g}: bolt speed upper, m/s"] = q["v_bolt_mps"]
        for k, n in (("Tp_peak_N", "string peak in the shot"), ("Ts_peak_N", "cable peak in the shot"),
                     ("clamp_peak_N", "load on the limb clamp peak")):
            r[f"{g}: {n}, N"] = q[k]
    return r


def table() -> None:
    res = {p.stem: json.loads(p.read_text(encoding="utf-8")) for p in sorted(OUT.glob("*_3?.json"))}
    r = {k: rows(v) for k, v in res.items()}
    (HERE / "compare.json").write_text(json.dumps(r, indent=1) + "\n", encoding="utf-8", newline="\n")
    es = sorted({k.split("_")[1] for k in r})
    print("| Quantity | " + " | ".join(f"E {e} old | E {e} new | %" for e in es) + " |")
    for q in r[f"new_{es[0]}"]:
        cells = []
        for e in es:
            a, b = r[f"old_{e}"][q], r[f"new_{e}"][q]
            cells.append(f"{a:.4g} | {b:.4g} | {100 * (b / a - 1) if a else 0:+.1f}")
        print(f"| {q} | " + " | ".join(cells) + " |")
    for e in es:
        o, n = ({c["id"]: c for c in res[f"{k}_{e}"]["checks"]} for k in ("old", "new"))
        print(f"\nchecks E {e}: ids equal {sorted(o) == sorted(n)}")
        for i in n:
            a, b = o.get(i), n[i]
            if a is None or a["value"] != b["value"] or a["status"] != b["status"]:
                print(f"  {i}: {a and a['value']} -> {b['value']} {b['unit']} (limit {b['limit']}) "
                      f"{a and a['status']} -> {b['status']}")


if __name__ == "__main__":
    table() if sys.argv[1] == "table" else run(sys.argv[2], float(sys.argv[3]))
