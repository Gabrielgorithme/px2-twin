"""SEAR-ROUNDS-DRAFT step 2: SEAR-STOP-RESOLVE's stop case (stop.py, unchanged loads, holds and refinement) on the sear with the
two larger rounds, as SolidWorks makes it: the STEP of the rehearsed copy (docs/cad/SEAR-ROUNDS-CAD/edit.py).
Stages as in stop.py: A (h 0.2 on the spots), then B (h 0.1) and C (h 0.05) balls r 0.4 at A's peaks of u >= 0.6; 408 N at A, B, C
and 600 N at B. Old = stop.json's "rounded" runs (today's CAD) at the same densities.
    python -m docs.fe.sear_stop.rounds   -> docs/fe/sear_stop/rounds.json   (checkpoint scratch/fe_sear_rounds_ckpt.json)
Labels: geometry measured (SolidWorks STEP of the rehearsed copy); loads simulated (Winkler law, estimate) and assumed (width split,
inertia shares); stresses simulated (CalculiX C3D10, tools/fe)."""
import hashlib
import json

from docs.fe.sear_stop import stop as S

STEP = ("docs/cad/SEAR-ROUNDS-CAD/Sear_rounds_2026-12-23.step", "f687bf50054b6877e8f7f35e40c77ab0c2561e91b8fab79159126c4bce5ef5f1")
S.STEPS["rounds"] = STEP
CKPT = S.ROOT / "scratch" / "fe_sear_rounds_ckpt.json"


def geo(gmsh):
    S.geo(gmsh, "rounds")


def run(ld, stage, peaks=()):
    L, c = S.case(ld, stage, "rounds", peaks)
    c["geometry"] = {"py": "docs.fe.sear_stop.rounds:geo", "args": {}, "cache_tag": "searrounds_" + STEP[1][:16]}
    r = S.fe.checkpoint_solve(CKPT, f"rounds_{ld}_{stage}", c, where="winder", timeout_s=3600.0)
    p = S.post(r, mask=True)
    p["unbalanced_torque_share"] = round(p["reaction_audit"]["per_fix"]["FIX2"]["mag_N"] * 1.5 / abs(L["T_half"]), 4)
    assert p["unbalanced_torque_share"] < 0.01 and min(p["bore_share_selected"].values()) > 0.99, p
    print(ld, stage, p["key"], p["n_nodes"], json.dumps({k: v["vm_MPa"] for k, v in p["spots"].items()}),
          json.dumps(p["local_peaks"][:5]), flush=True)
    return {"loads": L, **p}


def main():
    assert hashlib.sha256((S.ROOT / STEP[0]).read_bytes()).hexdigest() == STEP[1], STEP[0]
    old = json.loads(S.OUT.read_text(encoding="utf-8"))["runs"]
    runs = {"408_A": run("408", "A")}
    at = [s["at_B"] for s in runs["408_A"]["spots"].values() if s["vm_MPa"] >= 0.6 * S.LIM["408"]]
    for ld, stage in (("408", "B"), ("600", "B"), ("408", "C")):
        runs[f"{ld}_{stage}"] = run(ld, stage, at)
    rows = {}
    for k in S.SPOTS:
        o = {q: old[f"rounded_{q}"]["spots"][k]["vm_MPa"] for q in ("408_A", "408_B", "408_C", "600_B")}
        n = {q: runs[q]["spots"][k]["vm_MPa"] for q in o}
        rows[k] = {w: {**v, "B_to_C_pct": round(100 * (v["408_C"] / v["408_B"] - 1), 2), "u_408": round(v["408_C"] / S.LIM["408"], 3),
                       "u_600": round(v["600_B"] / S.LIM["600"], 3)} for w, v in (("old", o), ("new", n))}
    out = {"_labels": " ".join(__doc__.split("Labels: ")[1].split()), "step": STEP, "limits_MPa": S.LIM, "spots": rows, "runs": runs}
    (S.HERE / "rounds.json").write_text(json.dumps(out, indent=1, default=str) + "\n", encoding="utf-8", newline="\n")
    for k, v in rows.items():
        print(k, v)


if __name__ == "__main__":
    main()
