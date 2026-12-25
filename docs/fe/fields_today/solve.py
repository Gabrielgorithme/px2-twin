"""FIELDS-TODAY: the rear limb holders, the latched sear and the left trigger, solved on the shapes in Gabriel's CAD since 12-23/12-24.

Models unchanged, only the STEP is new:
  holder  FE-RISER's rear_holder_case (docs/fe/riser/run_fe_riser.py), both sides, each at its place in the CAD record;
          latched and shot at FE-RISER's loads; dry fire at ledger #28's limb end 3920 N per cam (was 3789 N, DRY-PAST).
          Latched: the original's own refinement loop. Shot and dry fire: one solve on each of two fixed meshes, h 0.3 then 0.15 at the
          corners where the old and new peaks sit (short solves, beside other tasks' long ones). At 3789 N the left holder is the weighted
          sum of its two finer solves (linear, 0.96 x dry + 0.01 x shot), so that shape and load can be told apart in the old/new table
  sear    SEAR-EDGE's latched case (docs/fe/sear_edge/latched.py), 600 N mu 0.30, meshed under Winder's 250 000 node cap of 12-24:
          A h 0.2 at the spots SEAR-EDGE read over 220 MPa, 0.3 at its others (0.2 there); B adds h 0.1 at every spot or local peak of A
          over 200 MPa. SEAR-EDGE's third density (h 0.05, 608 000 nodes) moved those spots by 0.3 % at most
  trigger TRIGGER-FIELD's service model (docs/fe/trig_field/solve.py), two densities, 600 N mu 0.30
    python -m docs.fe.fields_today.solve [holder] [sear] [trigger]   -> results.json (solves cached by input hash)
Labels: geometry measured (SolidWorks STEP); loads simulated; stresses simulated (CalculiX C3D10, tools/fe).
"""
import gc
import hashlib
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))
from docs.fe.riser import run_fe_riser as H  # noqa: E402
from docs.fe.riser.loads import load_cases  # noqa: E402
from docs.fe.sear_edge import latched as S  # noqa: E402
from docs.fe.trig_field import solve as T  # noqa: E402
from tools import fe  # noqa: E402

OUT = HERE / "results.json"
STEPS = {
    "RearLimbHolder": ("docs/cad/DRYFIRE-GAINS/RearLimbHolder_o5.step", "e6960a328eb43a71c12d2505aa9c7ee10cc5b6487bff0c503deeee85dfade6c7"),
    "Sear": ("docs/cad/SEAR-ROUNDS-CAD/Sear_saved.step", "86bac2e77f2f09a6dd6cb4a3bc917dbc4ba8fb30ee0cd26978dbc49cdfc1e5e9"),
    "TriggerLeft": ("docs/cad/SAFE-POCKET-CAD/TriggerLeft_saved.step", "c922a5c704d5ad08b2d247750f6f3b74fc2ece57bf6b2063733f156f12e5e803"),
}
LIMB_END_N = 3920.0                         # per cam, two limbs: run2/lock/0_rules_and_sources.md #28
CORNERS = [[-342.7, 55.8, 29.0], [-342.7, 55.8, 18.0], [-341.8, 58.8, 30.6], [-341.8, 58.8, 16.2]]   # FE-RISER's and DRYFIRE-GAINS' peaks


TIGHT = [[-342.83, 55.72, 29.21], [-342.83, 55.72, 17.6], [-341.6, 59.5, 30.57], [-341.6, 59.5, 16.23]]      # on the peaks themselves: old dry fire, new latched


def tag(part):
    return "today_" + STEPS[part][1][:12]


# ---- rear limb holders
def geo_holder(gmsh, side=1):
    """Part frame -> frame B by the instance transform of the CAD record (rows of the rotation, then the place)."""
    t = json.loads((ROOT / "data/cad_sync/reference.json").read_text(encoding="utf-8"))["parts"]["RearLimbHolder"]["instances"][side - 1]["transform"]
    R, o = np.reshape(t[:9], (3, 3)).T, t[9:12]
    occ = gmsh.model.occ
    occ.affineTransform(occ.importShapes(str(ROOT / STEPS["RearLimbHolder"][0])), [float(v) for r in range(3) for v in (*R[r], o[r])])
    occ.synchronize()


def holder_load(state):
    lc = dict(load_cases()["dry_fire_EA300_E40" if state.startswith("dry") else state])
    if state == "dry_5050":
        lc.update(axial_N=LIMB_END_N / 2, clamp_N_cam=LIMB_END_N)
    return lc


def holder_case(state, side=1, mesh=None):
    c = H.rear_holder_case(holder_load(state))
    c.update(refine=[{"at": p, "r": 2.5, "h": 0.3} for p in CORNERS], h_peak=0.15)
    if mesh:
        c.update(refine=[{"at": p, "r": 1.5 if mesh == 1 else 1.1, "h": 0.3 / mesh} for p in TIGHT], converge=False)
    if side == 2:
        c = H.mirror_case(c, "RearLimbHolder#2")
    c.update(name=f"today_holder{side}_{state}" + (f"_m{mesh}" if mesh else ""), geometry={"py": "docs.fe.fields_today.solve:geo_holder", "args": {"side": side}, "cache_tag": f"{tag('RearLimbHolder')}_{side}"})
    return c


# ---- sear
def geo_sear(gmsh):
    S.STEP = ROOT / STEPS["Sear"][0]
    S.geo(gmsh)


def sear_case(stage, peaks=()):
    was = {s["region"]: s["C"] for s in json.loads(S.OUT.read_text(encoding="utf-8"))["spots"]}
    c = S.case("A")
    c["refine"] = [{"at": at, "r": r, "h": 0.2 if was[n] >= 220 else 0.3} for n, at, r, _ in S.spots()] + [{"at": p, "r": S.R_BALL, "h": 0.1} for p in peaks]
    c.update(name=f"today_sear_{stage}", geometry={"py": "docs.fe.fields_today.solve:geo_sear", "args": {}, "cache_tag": tag("Sear")})
    return c


# ---- left trigger
def geo_trigger(gmsh):
    T.STEPS["TriggerLeft"] = STEPS["TriggerLeft"][0]
    T.geo(gmsh)


def trigger_case(h_hole, h_neck):
    c = T.case(h_hole, h_neck)
    c.update(name=f"today_trigger_h{round(1000 * h_hole)}", geometry={"py": "docs.fe.fields_today.solve:geo_trigger", "cache_tag": tag("TriggerLeft")})
    return c


def holder_row(r, state):
    lc = holder_load(state)
    return {"key": r["key"], "nodes": int(r["n_nodes"]), "rear_N": lc["rear_N"], "axial_N": lc["axial_N"], "clamp_N_cam": lc["clamp_N_cam"],
            "strain_root_pct": lc["strain_root_pct"], **H.post_spots(r), "warnings": r.get("warnings") or []}


def run_holder():
    out, fine = {}, {}
    for side in (1, 2):
        out[f"{side}_latched_E40"] = holder_row(fe.solve(holder_case("latched_E40", side), where="winder", timeout_s=3600), "latched_E40")
        for state in ("dry_5050", "shot_154gr_E40"):
            a, b = (fe.solve(holder_case(state, side, m), where="winder", timeout_s=3600) for m in (1, 2))
            q = holder_row(b, state)
            q.update(change_pct=100 * (b["peak_vm"] / a["peak_vm"] - 1), coarse={"key": a["key"], "peak_vm": a["peak_vm"], "peak_at": a["peak_at"]})
            q["converged"] = abs(q["change_pct"]) <= 5.0
            out[f"{side}_{state}"], fine[side, state] = q, b
            print(side, state, json.dumps(q), flush=True)
    # the left holder at the old dry-fire load, on the finer mesh: (rear, butt) = a x dry + b x shot
    d, s = (fine[1, k].fields() for k in ("dry_5050", "shot_154gr_E40"))
    L = [holder_load(k) for k in ("dry_5050", "shot_154gr_E40", "dry_fire_EA300_E40")]
    a, b = np.linalg.solve([[L[0]["rear_N"], L[1]["rear_N"]], [L[0]["axial_N"], L[1]["axial_N"]]], [L[2]["rear_N"], L[2]["axial_N"]])
    from tools.fe.twin import interpolate, vm_of
    ids = np.flatnonzero(np.linalg.norm(d["nodes"] - np.array(out["1_dry_5050"]["peak_at"]), axis=1) < 1.0)
    X, got = d["nodes"][ids], interpolate(s["nodes"], s["tets"], s["stress"], d["nodes"][ids])        # the two meshes differ by a few nodes
    vm = vm_of(a * d["stress"][ids] + b * (got[0] if isinstance(got, tuple) else got))
    i = int(np.argmax(vm))
    out["1_dry_3789_sum"] = {"weights": [float(a), float(b)], "peak_vm": float(vm[i]), "peak_at": X[i].tolist()}
    print(out["1_dry_3789_sum"], flush=True)
    return out


def run_sear():
    out, peaks = {}, []
    for stage in "AB":
        r = fe.solve(sear_case(stage, peaks), where="winder", timeout_s=5400)
        out[stage] = S.post(r)
        for s in out[stage]["spots"] + out[stage]["local_peaks"] if stage == "A" else ():
            if s["vm_MPa"] > 200 and all(np.linalg.norm(np.subtract(s["at_B"], p)) > 0.3 for p in peaks):
                peaks.append(s["at_B"])
        out[stage]["refined_at"] = peaks if stage == "B" else []
        print(stage, out[stage]["key"], out[stage]["n_nodes"], out[stage]["peak_vm_MPa"], out[stage]["peak_at"], flush=True)
        del r
        gc.collect()
    return out


def run_trigger():
    out = {}
    for h in ((0.14, 0.28), (0.07, 0.20)):
        c = trigger_case(*h)
        r = fe.solve(c, where="winder", timeout_s=3600)
        out[c["name"]] = T.read(r, c)
        print(json.dumps(out[c["name"]]), flush=True)
    return out


def main(what):
    for p, (f, sha) in STEPS.items():
        assert hashlib.sha256((ROOT / f).read_bytes()).hexdigest() == sha, p
    for k in what or ("holder", "sear", "trigger"):
        res = {"holder": run_holder, "sear": run_sear, "trigger": run_trigger}[k]()
        out = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {"labels": __doc__.split("Labels: ")[1].strip(), "steps": STEPS}
        out[k] = res
        OUT.write_text(json.dumps(out, indent=1, default=str) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main(sys.argv[1:])
