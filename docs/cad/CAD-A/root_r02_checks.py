"""CAD-A: AS-SIZE's cam post-root checks re-run at R0.2 (Gabriel's corner-radius end mills) instead of R0.25.

Inputs (simulated FE, same model, loads, BCs and meshes as AS-SIZE; only the root radius changes):
  docs/as_size/cam_post_fe_r02.json   primary R4.0 post, lug edge -2.5 deg, z_bot -4.2, root R0.2 (h 0.3/0.2/0.15)
  docs/as_size/cam_h1_fe_r02.json     H1 boss, Ø6.97 hole kept, root R0.2
and AS-SIZE's R0.25 files for the comparison. Loads, S-N data and the EA interpolation are AS-SIZE's
(docs/as_size/hand_checks.py: LOADS, FAT, DRY_EA, ea_for). Rule (AS-SIZE decision 5): no yield at the three
normal shots (margin >= 1.0 on 503 MPa) and the 1e5-shot Goodman check (margin >= 1.0). E 40 scales loads x40/35.

    python docs/cad/CAD-A/root_r02_checks.py      -> docs/cad/CAD-A/root_r02_checks.json
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
AS = HERE.parents[1] / "as_size"
sys.path.insert(0, str(AS))
import hand_checks as hc  # noqa: E402

SY = 503.0
E40 = 40.0 / 35.0
SE, SU = hc.FAT["7075-T6"]
ROOT_KEYS = {"post": "post root z 0.3..0.6 with the root radius", "h1": "boss root with the root radius (z -0.6..0)"}
LOAD_KEY = {"post": "Tp", "h1": "Ts"}
FILES = {("post", 0.25): "cam_post_fe.json", ("post", 0.2): "cam_post_fe_r02.json",
         ("h1", 0.25): "cam_h1_fe.json", ("h1", 0.2): "cam_h1_fe_r02.json"}


def goodman_margin(smax):
    sa = sm = smax / 2.0
    return SE / (sa / (1.0 - sm / SU))


def main():
    out = dict(task="CAD-A", what="cam post roots at R0.2 vs R0.25, AS-SIZE's checks",
               provenance="FE simulated (assumed model, AS-SIZE); loads simulated (BAL-04, E 35; E 40 x40/35 assumed); "
                          "yield 503 and S-N (240 at 1e5, Su 572) assumed handbook values",
               rule="pass = yield margin >= 1.0 at 154/250/400 gr (E 35 and E 40) and 1e5-shot Goodman margin >= 1.0",
               roots={})
    for root in ("post", "h1"):
        for rho in (0.25, 0.2):
            d = json.loads((AS / FILES[(root, rho)]).read_text(encoding="utf-8"))
            runs = d["runs"]
            reg = runs[-1]["regions"][ROOT_KEYS[root]]
            vm, s1 = reg["vm_per_kN"], reg["s1_per_kN"]
            key = LOAD_KEY[root]
            shots = {}
            for case in ("154 gr", "250 gr", "400 gr"):
                load = hc.LOADS[case][key]
                s = vm * load / 1000
                shots[case] = dict(load_N=load, vm_MPa=round(s, 1), margin=round(SY / s, 2),
                                   margin_E40=round(SY / (s * E40), 2))
            fat_smax = s1 * hc.LOADS["154 gr"][key] / 1000
            fat = round(goodman_margin(fat_smax), 2)
            load_at_yield = SY / vm * 1000
            ok = all(v["margin_E40"] >= 1.0 for v in shots.values()) and fat >= 1.0
            out["roots"][f"{root} R{rho}"] = dict(
                fe_file=f"docs/as_size/{FILES[(root, rho)]}", meshes_h=[r["h"] for r in runs],
                vm_per_kN_by_mesh=[r["regions"][ROOT_KEYS[root]]["vm_per_kN"] for r in runs],
                vm_per_kN=vm, s1_per_kN=s1, normal_shots=shots,
                fatigue_1e5=dict(s_max_MPa=round(fat_smax, 1), margin=fat),
                dry_fire=dict(load_at_yield_N=round(load_at_yield, 1),
                              EA300_vm_MPa=round(vm * hc.LOADS["dry fire EA 300"][key] / 1000, 1),
                              EA300_margin=round(SY / (vm * hc.LOADS["dry fire EA 300"][key] / 1000), 2),
                              largest_EA_kN_E35=hc.ea_for(key, load_at_yield),
                              largest_EA_kN_E40=hc.ea_for(key, load_at_yield / E40)),
                passes_normal_shots_and_fatigue=bool(ok))
    for k, v in out["roots"].items():
        print(k, v["vm_per_kN"], {c: (s["vm_MPa"], s["margin"], s["margin_E40"]) for c, s in v["normal_shots"].items()},
              "fat", v["fatigue_1e5"], "dry", v["dry_fire"], "PASS" if v["passes_normal_shots_and_fatigue"] else "FAIL")
    (HERE / "root_r02_checks.json").write_text(json.dumps(out, indent=1), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
