"""TENSIONER-RESOLVE step 5: does the Tensioner's riser mount (two M4 countersunk screws into the riser lip, one per
side, x -241.6, y +-5.2; lock 3 "Tensioner mount stays as is") slip under the cable load? Hand check, `assumed` inputs.

Per side the screw takes the cable's x component (the y components of the two wings cancel inside the part):
P = 0.7533 Ts (TENS-ROOT's (b) brace direction). Friction holds while P <= mu Fp: preload Fp = 0.7 Rp As
(HANDLES' rule, assumed), mu 0.2 Al-Al dry (assumed). Past slip the countersunk head centres the screw and it carries
P in shear: yield margin 0.577 Rp As / P (HANDLES' row). The cross screw and cheeks in parallel are left out
(statically indeterminate, HANDLES 1.3), which is the conservative side for the riser screws.

    python docs/tens_resolve/m4_joint.py   -> docs/tens_resolve/m4_joint.json
"""
from __future__ import annotations

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
AS, MU, DX = 8.78, 0.2, 0.7533
GRADES = {"8.8": 640.0, "10.9": 940.0, "12.9": 1100.0}


def main():
    L = json.loads((HERE / "loads.json").read_text(encoding="utf-8"))
    cases = {"shot 190 gr": L["runs"]["shot 190 gr EA 222.5"]["Ts_N"],
             "dry EA 222.5 (twin, crossing)": L["runs"]["dry EA 222.5"]["Ts_N"],
             "dry EA 272 (twin, crossing)": L["runs"]["dry EA 272 (interp.)"]["Ts_N"],
             "dry EA 222.5 (true peak, scaled)": L["true_peak_Ts_N"]["222.5"],
             "dry EA 272 (true peak, scaled)": L["true_peak_Ts_N"]["272"]}
    out = {"note": "hand check, assumed preload (0.7 Rp As), mu 0.2, one screw per side", "cases": {}}
    for k, ts in cases.items():
        P = DX * ts
        r = {"Ts_N": ts, "P_per_screw_N": round(P, 1)}
        for g, rp in GRADES.items():
            fp = 0.7 * rp * AS
            r[g] = {"friction_capacity_N": round(MU * fp, 1), "slips": bool(P > MU * fp),
                    "shear_yield_margin": round(0.577 * rp * AS / P, 2)}
        out["cases"][k] = r
    (HERE / "m4_joint.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    for k, r in out["cases"].items():
        print(k, r["P_per_screw_N"], {g: (r[g]["slips"], r[g]["shear_yield_margin"]) for g in GRADES})


if __name__ == "__main__":
    main()
