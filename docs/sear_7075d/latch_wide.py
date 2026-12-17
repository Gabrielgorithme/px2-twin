"""SEAR-7075D: latch-twin rows of the all-7075 sear (creep R7, pull floor R8, engagement R3, R1, hold, held) with the
7075 sear's own 3D compliance, the axle moved along the latched force line (v) and the trigger rest moved to hold the
floor, nominal and as tolerance Monte Carlo at TRIG-CHK1's Wide bands (D12 beside).

It drives SEAR-BUSH's twin (docs/sear_bush/bush_twin.py, unchanged) with three substitutions, applied in each worker:
  1. compliance: SEAR-BUSH used SEAR-7075's 4140 FE of the CAD-D2 sear plus a hand cheek-fork term (L2_EXTRA_517_CAD).
     Here both are replaced by the nose-dowel and axle displacements relative to the pivot pin from this task's 3D
     CalculiX run of today's sear in 7075 (pivot3d.py, run today_h080_y55, 600 N mu 0.30), scaled with F/600, as
     SEAR-BUSH scaled its offsets (offset method: assumed);
  2. tolerance sample: hold_twin.mc_devs (TRIG-CHK1 d12 bands, seed 1214) -> the same generator with chk1.BANDS[band],
     band "wide" (outline 0.05, holes 0.04, seats 0.03, faces 0.08) or "d12";
  3. raw rows go to audit_out/sear_7075d/ (git-ignored), never into SEAR-BUSH's cache.
Design names follow bush_twin.design: l2cad_v<v>_c<c>_s<s> (v: axle shift along the force line from B2, mm; c: the sear
close stop moved c deg from 2.03; s: sear spring torque at the latch, N mm). The cheek-fork hand term is zeroed (the 3D
run already holds the cheeks and the axle).

    python docs/sear_7075d/latch_wide.py run <set> [workers]     (sets as bush_twin.tasks_for, plus wmc:/dmc:)
    python docs/sear_7075d/latch_wide.py table                   -> docs/sear_7075d/latch_wide.json
Labels: latch twin simulated (2D); compliance simulated (3D FE); tolerance bands, springs, finger band assumed.
"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "docs" / "sear_bush"))
sys.path.insert(0, str(ROOT))
RAW = ROOT / "audit_out" / "sear_7075d"
OUT = HERE / "latch_wide.json"
P3D = HERE / "pivot3d.json"
COMP_RUN = "today_h080_y55"


COMP = "d2_7075"     # "d2_7075": SEAR-7075's 7075 run of the CAD-D2 sear + SEAR-BUSH's cheek-fork term (fallback)


def compliance():
    """Nose dowel and axle displacement minus the pivot pin's, frame B (x, z) mm at 600 N mu 0.30 (7075 sear).
    COMP "d2_7075": SEAR-7075's 3D 7075 run (CAD-D2 sear) plus SEAR-BUSH's cheek-fork term L2_EXTRA_517_CAD x 600/517
    (hand; the axle is steel); "p3d": this task's 3D run of today's sear (pivot3d.json u_rel_600_mm)."""
    if COMP == "p3d":
        d = json.loads(P3D.read_text())["runs"][COMP_RUN]["u_rel_600_mm"]
        return d["nose_dowel"], d["axle"]
    u = json.loads((ROOT / "docs" / "sear_7075" / "sear7075_fe.json").read_text())["cases"]["7075_600_mu030"]["u_mean_xz_mm"]
    pin = u["pivot_pin"]
    nose = [u["nose_dowel"][0] - pin[0], u["nose_dowel"][1] - pin[1]]
    ax = [u["roller_axle"][0] - pin[0] + (-0.02324) * 600 / 517, u["roller_axle"][1] - pin[1] + 0.00868 * 600 / 517]
    return nose, ax


def patch(band="wide"):
    import bush_twin as B
    import hold_twin as H
    import chk1
    B.RAW = RAW / COMP / band                       # spec files per band: sample i differs between bands
    B.L2_EXTRA_517 = (0.0, 0.0)
    B.L2_EXTRA_517_CAD = (0.0, 0.0)
    nose, axle = compliance()

    def offsets(F, rigid=False):
        if rigid:
            return [0.0, 0.0], [0.0, 0.0]
        f = F / 600.0
        return [nose[0] * f, nose[1] * f], [axle[0] * f, axle[1] * f]
    B.offsets = offsets
    if band not in ("d12", "nom"):
        def mc_devs(n=H.MC_N, seed=H.MC_SEED):
            rng = np.random.default_rng(seed)
            return [chk1.sample(rng, chk1.BANDS[band]) for _ in range(max(n, 40))]
        H.mc_devs = mc_devs
    return B


def _job(task):
    band, t = task
    B = patch(band)
    r = B._job(t)
    r["band"] = band
    return r


def tasks(which):
    """wmc:<design>:<rest>:<n0>-<n1>[:loads] = full sample at the Wide bands; dmc: = the same at D12; else bush_twin's."""
    import bush_twin as B
    if which.startswith(("wmc:", "dmc:")):
        band = "wide" if which.startswith("wmc") else "d12"
        return [(band, t) for t in B.tasks_for("fmc:" + which.split(":", 1)[1])]
    return [("nom", t) for t in B.tasks_for(which)]


def cname(band, t):
    import bush_twin as B
    return B.case_name(*t) + ("" if band in ("nom", "d12") else f"_{band}")


def run(which, workers="4"):
    from concurrent.futures import ProcessPoolExecutor
    import multiprocessing as mp
    B = patch("d12")
    RAW.mkdir(parents=True, exist_ok=True)
    path = RAW / f"rows_{COMP}.jsonl"
    done = set()
    if path.exists():
        done = {json.loads(l)["case_band"] for l in path.read_text(encoding="utf-8").splitlines() if l.strip()}
    todo = [t for w in which.split("+") for t in tasks(w) if cname(*t) not in done]
    print(f"{len(todo)} to run", flush=True)
    with ProcessPoolExecutor(max_workers=int(workers), mp_context=mp.get_context("spawn"), max_tasks_per_child=1) as ex:
        for task, r in zip(todo, ex.map(_job, todo)):
            r["case_band"] = cname(*task)
            with path.open("a", encoding="utf-8", newline="\n") as f:
                f.write(json.dumps(r, default=str) + "\n")
            s = B.summary(r)
            print(f"{r['case_band']:58s} {r.get('s')} s | hold {s.get('R6_hold_deg')} held {s.get('held_deg')} break "
                  f"{s.get('R7_break_deg')} pull {s.get('R8_lower_N')}-{s.get('R8_upper_N')} R1 {s.get('R1_mm')} "
                  f"R3 {s.get('R3_mm')} fails {s.get('fails')}", flush=True)


def rows():
    import bush_twin as B
    out = []
    for l in (RAW / f"rows_{COMP}.jsonl").read_text(encoding="utf-8").splitlines():
        if l.strip():
            r = json.loads(l)
            s = B.summary(r)
            s["band"] = r.get("band")
            s["case_band"] = r["case_band"]
            out.append(s)
    return out


def table():
    """docs/sear_7075d/latch_rows.json: per design, rest and band (nom / wide / d12): creep = largest break angle on the
    mu 0.30 loads, floor = smallest lower pull at 517 N mu 0.05, R3 range, draws, fails; with the margins to 4.0 deg,
    15 N and 0.8..1.0 mm."""
    import re
    groups = {}
    for s in rows():
        m = re.match(r"(l2cad_v[-0-9.]+_c[-0-9.]+_s[-0-9.]+)_(d\d+_mu\d+)_rest([-0-9.]+)(?:_mc(f\d+))?", s["case_band"])
        if not m:
            continue
        d, load, rest, mc = m.groups()
        band = "nom" if mc is None else s.get("band", "d12")
        g = groups.setdefault(f"{d}|rest{rest}|{band}", {"creep": [], "floor": [], "R3": [], "fails": set(), "draws": set()})
        if mc:
            g["draws"].add(mc)
        if "mu030" in load and s.get("R7_break_deg") is not None:
            g["creep"].append(s["R7_break_deg"])
        if load == "d517_mu005" and s.get("R8_lower_N") is not None:
            g["floor"].append(s["R8_lower_N"])
        if s.get("R3_mm") is not None:
            g["R3"].append(s["R3_mm"])
        g["fails"].update(s.get("fails") or [])
    out = {"_labels": "simulated (latch twin of SEAR-BUSH, 7075 compliance d2_7075); Wide = TRIG-CHK1 Wide bands, "
                      "D12 = SEAR-BUSH's basis; 12-draw samples, not bounds", "groups": {}}
    for k, g in sorted(groups.items()):
        if not (g["creep"] and g["floor"] and g["R3"]):
            continue
        c, f, r = max(g["creep"]), min(g["floor"]), (min(g["R3"]), max(g["R3"]))
        out["groups"][k] = {"draws": len(g["draws"]), "creep_max_deg": c, "creep_margin_deg": round(4.0 - c, 3),
                            "floor_min_N": f, "floor_margin_N": round(f - 15.0, 2), "R3_range_mm": list(r),
                            "R3_margin_mm": round(min(r[0] - 0.8, 1.0 - r[1]), 4), "fails": sorted(g["fails"]),
                            "passes": c <= 4.0 and f >= 15.0 and r[0] >= 0.8 and r[1] <= 1.0 and not g["fails"]}
    (HERE / "latch_rows.json").write_text(json.dumps(out, indent=1) + chr(10), encoding="utf-8", newline=chr(10))
    for k, v in out["groups"].items():
        print(k, v)


if __name__ == "__main__":
    if sys.argv[1] == "run":
        run(sys.argv[2], *(sys.argv[3:4] or ["4"]))
    elif sys.argv[1] == "table":
        table()
    elif sys.argv[1] == "rows":
        for s in rows():
            print(json.dumps(s))
