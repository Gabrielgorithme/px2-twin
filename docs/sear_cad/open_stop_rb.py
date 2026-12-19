"""SEAR-CAD session 11, Part C: option-zero stop rows re-stated on the sear AS SAVED (Gabriel 12-19), with the FE rates
of tooth3d_rb.json (lock pin at option A, the 0.19 mm step kept) instead of tooth3d_s10's (old hole, step filled).

Stop forces per sleeve modulus: unchanged, from open_stop_zero_s10.json (R2 ring law at the 7075 energy, simulated).
FE rates (MPa per N of total stop force, simulated, linear): tooth von Mises, pivot bore (S12 under the stop, now FE
instead of session 10's estimate), lock-pin hole edge (FE instead of the hand bearing rate), the step zone.
Limits (assumed, SEAR-7075C, as session 10): tooth / lock hole / step 369.8 (408 N, 25k) and 460 (600 N);
pivot bore under the stop 334.9 (408 N: latch + stop = two pulses a shot, 50k) and 460 (600 N).

    python docs/sear_cad/open_stop_rb.py   -> docs/sear_cad/open_stop_rb.json
"""
import json
import os
from pathlib import Path

HERE = Path(__file__).resolve().parent
LIM = {"408": {"al": 369.8, "bore": 334.9}, "600": {"al": 460.0, "bore": 460.0}}


def main():
    z = json.loads((HERE / "open_stop_zero_s10.json").read_text())
    src = os.environ.get("SEARCAD_OSRB_IN", "tooth3d_rb.json")     # session 12: tooth3d_rb_R0.5_n8.json
    rb = json.loads((HERE / src).read_text())
    k = rb["per_N_of_total_stop_force"]
    rows_def = {"tooth": ("tooth", "al"), "bore": ("bore", "bore"), "bore_off_split_edge": ("bore_off_split_edge", "bore"),
                "lock_hole": ("lock_hole", "al"), "step": ("step", "al")}
    rows = []
    for r in z["rows"]:
        row = {"E_c_MPa": r["E_c_MPa"]}
        for ld in ("408", "600"):
            F = r[ld]["F_N"]
            d = {"F_N": F}
            for name, (key, lim) in rows_def.items():
                s = k[key] * F
                d[f"{name}_MPa"] = round(s, 1)
                d[f"u_{name}"] = round(s / LIM[ld][lim], 3)
            d["u_tooth_s10"] = r[ld]["u_tooth_3D_cad"]
            row[ld] = d
        rows.append(row)

    def cap(key):
        ok = [x["E_c_MPa"] for x in rows if x["408"][key] <= 1.0 and x["600"][key] <= 1.0]
        return max(ok) if ok and ok[0] == rows[0]["E_c_MPa"] else None
    caps = {c: cap(c) for c in rows[0]["408"] if c.startswith("u_")}

    def cap_at(key, u_max):
        """E_c (interpolated between rows) where the worse of the 408 / 600 N rows reaches u_max; None if already
        over at the soft end, '> last' if never."""
        us = [max(x["408"][key], x["600"][key]) for x in rows]
        es = [x["E_c_MPa"] for x in rows]
        if us[0] > u_max:
            return None
        for i in range(1, len(us)):
            if us[i] > u_max:
                return round(es[i - 1] + (es[i] - es[i - 1]) * (u_max - us[i - 1]) / (us[i] - us[i - 1]), 1)
        return f"> {es[-1]}"
    caps_interp = {f"{c}@u{u}": cap_at(c, u) for c in ("u_tooth", "u_bore") for u in (1.0, 0.9, 0.85)}
    out = {"_labels": "stop forces hand on the R2 ring law (simulated, open_stop_zero_s10.json); stresses hand on "
                      "simulated FE rates (tooth3d_rb.json, CalculiX 3D); allowables assumed (SEAR-7075C)",
           "rates_MPa_per_N": k, "fe_converged": rb.get("converged"), "fe_convergence": rb.get("convergence"),
           "source": src, "rows": rows, "highest_E_c_passing_each_row_MPa": caps,
           "E_c_where_u_reached_MPa": caps_interp}
    (HERE / ("open_stop_rb.json" if src == "tooth3d_rb.json" else "open_stop_rb_" + src.replace("tooth3d_rb_", ""))).write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(caps), json.dumps(caps_interp))
    for x in rows:
        print(x["E_c_MPa"], {ld: {c: x[ld][c] for c in x[ld] if c.startswith("u_")} for ld in ("408", "600")})


if __name__ == "__main__":
    main()
