"""TWIN-REVIEW-FIX: the twin's cam fields on Gabriel's edited LeftCam (FE-1212 trial 13 = his 12-13 17:02 LeftCam).

FE-1212 solved FE-CAM's three registered cases on trial 13's STEP (docs/fe/fe1212/cam_twin_fields.json; Gabriel's
STEP is the same solid). This replaces FE-CAM's three pre-edit entries in manifest.d/FE-CAM.json by those solves,
with the same part, mirror, case group, allowable and scaling mode; the load text, reference loads, source and the
not-converged list follow the new solves. No solve is run here: the results are in the fe cache by key.

  python docs/twin_review/register_cam.py              # dry run: map onto the active mesh set into scratch/trf_map
  python docs/twin_review/register_cam.py --apply      # write the three entries into manifest.d/FE-CAM.json
  python docs/twin_review/register_cam.py --effort     # write cam_effort_trial13.json, the Effort cam rows' source
"""

from __future__ import annotations

import copy
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

MD = REPO / "data" / "fe_fields" / "manifest.d" / "FE-CAM.json"
CTF = REPO / "docs" / "fe" / "fe1212" / "cam_twin_fields.json"
MAP_OUT = REPO / "scratch" / "trf_map"

# Edge 211 of trial 13 (= Gabriel's LeftCam): a sharp 270 deg inside edge, part (-1.753, 15.695, 0) -> (-1.211, 17.05, 0),
# 1.46 mm long, where the raised floor's z 0 underside meets the window wall (FE-1212 session 18). Frame B points at
# 0.1 / 0.37 / 0.63 / 0.9 of its length (rigid fit of the pass-0/1 spot pairs part -> B, error 0.0006 mm).
EDGE211_B = [[-64.883, 69.043, 23.317], [-65.063, 68.692, 23.317], [-65.236, 68.355, 23.317], [-65.416, 68.004, 23.317]]
EDGE211_R = 0.3   # the converged floor-end step corner (part z 0.405) stays outside every ball (>= 0.40 mm away)
EDGE211_VALUES = [271.0, 287.5, 443.9]   # MPa at h 0.108 (FE-1212 pass 1) / 0.075 / 0.031 mm (FE-AUTOREF 40dbcbe6ed5af619)
EDGE211_NOTE = ("sharp 270 deg inside edge 211 (raised floor underside against the window wall, no CAD round): "
                "271 -> 287.5 -> 443.9 MPa as h 0.108 -> 0.075 -> 0.031 mm, then 371.6 / 351.3 at h 0.035 / 0.029 "
                "(FE-AUTOREF, unresolved at h_min); singular as drawn, never quoted as a stress. FE-1212 trial 18's "
                "R0.1 round (step 10 of GABRIEL_CAM_EDIT.md, not applied to his LeftCam) converges it at 247 MPa")
CONV = ("two densities on this STEP (FE-1212): pass 0 e867cb1085692d2e -> pass 1 7d722f28235479d0 at 154 gr, "
        "R4.5 window corner 334.1 -> 338.8 MPa (+1.4 %), H1 root R0.5 332.7 -> 334.3 (+0.5 %); FE-AUTOREF's adaptive "
        "loop on the same case 332.2 MPa at the H1 root (d53a10fee4cfaae6, -0.6 %); converged worst spot by submodel "
        "A -> B 352.2 -> 352.9 MPa at the floor-end R0.2 step corner, margin 1.43 at 1404 N (cam_sub_trial13_AB.json)")


def new_entries(translate: bool = True) -> list[dict]:
    ctf = json.loads(CTF.read_text(encoding="utf-8"))
    old = json.loads(MD.read_text(encoding="utf-8"))["entries"]
    out = []
    for e in old:
        if e["part"] != "LeftCam#1":
            continue
        c = ctf["cases"][e["load_case"]]
        n = copy.deepcopy(e)
        n.pop("accuracy", None)   # TWIN-MESH's temporary mark (Gabriel 12-16): the field is now the edited cam's
        n["fe_key"] = c["fe_key"]
        L = c["loads"]
        what = {"latched": "latched", "shot_peak": "154 gr shot peak", "dry_fire": "dry fire"}[e["case_group"]]
        n["load"] = (f"{c['load_label']}: Tp {L['Tp_N']:.1f} N wrapped primary track + post, Ts {L['Ts_N']:.1f} N "
                     f"wrapped R11 cable groove + H1 boss, axle {L['axle_sim_N']:.1f} N; frictionless radial pin on "
                     f"the bore" + ("" if e["case_group"] == "latched" else ", D'Alembert spin-up torque"))
        n["source"] = (f"FE-1212 on Gabriel's edited LeftCam (12-13 17:02 = trial 13 STEP "
                       f"docs/fe/inputs/LeftCam_2026-12-12_trial13.step), FE-CAM's {what} case "
                       f"(docs/fe/fe1212/cam_twin_fields.py, {c['name']}); " + CONV)
        n["cam"] = "Gabriel's edited LeftCam, 12-13 17:02 (FE-1212 trial 13); trial 18's step 10 not applied"
        sc = n["scaling"]
        sc["ref_load_N"] = L["Ts_N"]
        sc["ref_source"] = c["load_label"]
        if "ratio_check" in sc:
            sc["ratio_check"]["ref_ratio"] = L["Tp_N"] / L["Ts_N"]
        n["not_converged"] = [dict(where=f"edge 211 sharp inside edge ({i + 1}/4)", at_B=list(p), radius_mm=EDGE211_R,
                                   values_MPa=list(EDGE211_VALUES), note=EDGE211_NOTE)
                              for i, p in enumerate(EDGE211_B)]
        if not translate:
            n.pop("translate_B", None)
            n.pop("translate_note", None)
            n["mirror_parts"] = [{k: v for k, v in m.items() if k != "translate_B"} for m in n["mirror_parts"]]
        out.append(n)
    assert [e["load_case"] for e in out] == ["latched_E35_p2_sized", "shot_154gr_E35_p2_sized", "dry_fire_EA300_b_plastic"]
    return out


def dry_run(translate: bool) -> dict:
    from tools.fe import twin
    tmp = REPO / "scratch" / "trf_manifest"
    (tmp / "manifest.d").mkdir(parents=True, exist_ok=True)
    for p in (tmp / "manifest.d").glob("*.json"):
        p.unlink()
    (tmp / "manifest.json").write_text(json.dumps({"format": "px2.fe_manifest", "entries": []}), encoding="utf-8", newline="\n")
    ents = new_entries(translate)
    (tmp / "manifest.d" / "TRF.json").write_text(json.dumps({"entries": ents}, indent=1), encoding="utf-8", newline="\n")
    out = MAP_OUT / ("t" if translate else "n")
    twin.export_all(manifest_path=tmp / "manifest.json", out_root=out, force=True, quiet=True)
    table = {}
    for e in ents:
        for part in [e["part"]] + [m["part"] for m in e["mirror_parts"]]:
            m = json.loads((out / twin._safe(part) / f"{e['load_case']}.json").read_text(encoding="utf-8"))
            c = m["check"]
            table[f"{part}/{e['load_case']}"] = dict(
                fe=round(m["governing_peak"]["fe_vm_MPa"], 2), twin=round(m["governing_peak"]["twin_vm_MPa"], 2),
                diff=round(c["peak_value_diff_pct"], 2), within5=c["peak_value_within_5pct"],
                one_elem=c["peak_within_one_element"], n_match=c["n_matching_points"],
                max_v2fe=round(c["max_vertex_to_fe_mm"], 4), nc_vertices=[len(x["vertices"]) for x in m["not_converged"]],
                part_max=round(m["part_max"]["vm_MPa"], 1))
    for k, v in table.items():
        print(k, v, flush=True)
    return table


EFFORT_OUT = Path(__file__).resolve().parent / "cam_effort_trial13.json"
EFFORT_REGIONS = {"H1 root R0.5 (FE-1212 spot h1_root_R05)": "h1_root_R05",
                  "post root R0.5 (FE-1212 spot post_root_R05)": "post_root_R05"}


def effort_source() -> dict:
    """The Effort cam rows' source: the same FE-1212 trial 13 solve the twin's cam field shows (154 gr shot, pass 1),
    in effort's fe_cases format. Only the shot case: the rows scale the shot's load direction (as the AS-SIZE rows
    did); the latched case's pairs are listed beside it, not as cases, with their ratio to the shot row."""
    ctf = json.loads(CTF.read_text(encoding="utf-8"))
    sh, la = ctf["cases"]["shot_154gr_E35_p2_sized"], ctf["cases"]["latched_E35_p2_sized"]
    case = dict(fe_key=sh["fe_key"], Tp_N=sh["loads"]["Tp_N"], Ts_N=sh["loads"]["Ts_N"],
                vm_MPa={reg: sh["spots"][spot]["vm_MPa"] for reg, spot in EFFORT_REGIONS.items()})
    lat = {reg: dict(vm_MPa=la["spots"][spot]["vm_MPa"], Tp_N=la["loads"]["Tp_N"], Ts_N=la["loads"]["Ts_N"],
                     ratio_to_shot_row=round((la["spots"][spot]["vm_MPa"] / la["loads"][ld])
                                             / (sh["spots"][spot]["vm_MPa"] / sh["loads"][ld]), 4))
           for (reg, spot), ld in zip(EFFORT_REGIONS.items(), ("Ts_N", "Tp_N"))}
    out = dict(task="TWIN-REVIEW-FIX", label="simulated",
               what="Effort cam rows on Gabriel's edited LeftCam (12-13 = FE-1212 trial 13), from the solve the twin's cam FE field shows",
               source=str(CTF.relative_to(REPO)).replace("\\", "/"), step=ctf["step"], convergence=CONV,
               cases={"shot_154gr_E35_p2_sized": case}, latched_for_reference=lat)
    EFFORT_OUT.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    return out


def apply() -> None:
    d = json.loads(MD.read_text(encoding="utf-8"))
    rep = {(e["part"], e["load_case"]): e for e in new_entries(True)}
    d["entries"] = [rep.get((e["part"], e["load_case"]), e) for e in d["entries"]]
    MD.write_text(json.dumps(d, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    print("wrote", MD, len(rep), "entries replaced", flush=True)


if __name__ == "__main__":
    if "--apply" in sys.argv:
        apply()
    elif "--effort" in sys.argv:
        print(json.dumps(effort_source(), indent=1))
    else:
        for tr in (True, False):
            print("translate_B" if tr else "no translate", flush=True)
            dry_run(tr)
