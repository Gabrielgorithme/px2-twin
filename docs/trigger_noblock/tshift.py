"""TRIG-NOBLOCK: the release block slid along its own back (= tangent to the face at the latched contact, +t = away
from the pocket end wall), as a loose dowel hole or a block made off-size would let it. True latch-twin runs at 600 N
mu 0.30 / mu_st 0.005 and 517 N mu 0.05 / mu_st 0.001 (the R8 extremes), TRIG-CHK1 / TRIG-FIX machinery
(docs/trigger_chk1/chk1.py run_case, docs/trigger_fix/trigfix.py spec and rules), decided finger groove +-3.0 at s +0.25.
The shift goes through tol_st_face_mm, which the generator applies as -d * tol elementwise in both places it is used
(_trigger and contact_features), so a 2-vector gives any in-plane shift; `info` checks the face-arc centre moves by it.

    python docs/trigger_noblock/tshift.py info | run | normal | table   (run: 10 runs, normal: 2, about 1 min each)"""
import json, sys
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[2]
for q in (ROOT, ROOT / "docs" / "trigger_v3", ROOT / "docs" / "trigger_chk1", ROOT / "docs" / "trigger_fix"):
    sys.path.insert(0, str(q))
import chk1  # noqa
import trigfix as T  # noqa
OUT = ROOT / "audit_out" / "noblock" / "tshift.jsonl"   # raw rows (gitignored)
TABLE = Path(__file__).resolve().parent / "tshift_table.json"

def tol_for(s_t, s_n=0.0):
    from px2_twin.sims.latch_contact import trigger_v3 as G
    p = {**G.DEFAULTS, **T.params0()}
    d = np.asarray(G.derive(p)["d_t"], float)
    t = np.array([-d[1], d[0]])
    if t[1] < 0:
        t = -t
    v = t * s_t - d * s_n
    return [float(-v[0] / d[0]), float(-v[1] / d[1])], d.tolist(), t.tolist()

if __name__ == "__main__":
    if sys.argv[1] == "info":
        print(tol_for(0.1))
        from px2_twin.sims.latch_contact import trigger_v3 as G
        p0 = T.params0(); p1 = dict(p0); p1["tol_st_face_mm"] = tol_for(0.1)[0]
        a = G.contact_features(p0)["sear_trigger"]["blade"]["chain_rel_trigger_B"][0]
        b = G.contact_features(p1)["sear_trigger"]["blade"]["chain_rel_trigger_B"][0]
        print(a["c"], b["c"], np.subtract(b["c"], a["c"]))
    elif sys.argv[1] == "run":
        cases = [(0.30, 0.005, 600.0), (0.05, 0.001, 517.0)]
        tasks = []
        for s in (0.0, -0.05, 0.05, -0.10, 0.10):
            for mu, ms, F in cases:
                dev = {"_mu_st": ms} if s == 0 else {"tol_st_face_mm": tol_for(s)[0], "_mu_st": ms}
                tasks.append((f"t{s:+.2f}_st{ms:.3f}", dev, mu, F, False, "eye40"))
        T.run_parallel(tasks, OUT)
    elif sys.argv[1] == "normal":
        # face sunk 0.01 along its normal (an upper bound on the 7075 dent + extra elastic approach, ~0.006)
        tasks = [(f"n-0.010_st{ms:.3f}", {"tol_st_face_mm": -0.01, "_mu_st": ms}, mu, F, False, "eye40")
                 for mu, ms, F in [(0.30, 0.005, 600.0), (0.05, 0.001, 517.0)]]
        T.run_parallel(tasks, OUT)
    elif sys.argv[1] == "table":
        T.GROOVE_S, T.GROOVE_HALF = 0.25, 3.0
        arms = T.finger_arms()
        rows = []
        for l in OUT.read_text().splitlines():
            r = json.loads(l)
            if "error" in r:
                print(r["case"], r["error"]); continue
            o = T.rules(r, arms)
            keep = {k: o[k] for k in ("capture", "release", "R1", "R3", "R4", "R6", "R7", "R8", "R12_push")}
            print(r["case"], r["F_case"], r["mu"], keep)
            rows.append({"case": r["case"], "F_N": r["F_case"], "mu": r["mu"], "mu_st": r["mu_st"],
                         "R3_mm": round(keep["R3"][0], 4), "R4_mm": round(keep["R4"][0], 4), "R6_deg": keep["R6"][0],
                         "R7_deg": round(keep["R7"][0], 3), "R8_upper_N": keep["R8"][0]["upper_N"],
                         "R8_lower_N": keep["R8"][0]["lower_N"],
                         "fails": [k for k, v in keep.items() if not v[1]]})
        rows.sort(key=lambda x: (x["F_N"], x["case"]))
        TABLE.write_text(json.dumps({"provenance": "simulated (2D latch twin, true runs); finger band and roller "
                                     "friction assumed", "rows": rows}, indent=1) + "\n", encoding="utf-8", newline="\n")
