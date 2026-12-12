"""FE-1212: the twin registrations of the 8 re-solved fields (5 retainers x 3 cases, midarm pair, release block).

  python docs/fe/fe1212/register.py            # dry run: map the new entries onto px2_2026-12-12 into scratch/fe1212_map
  python docs/fe/fe1212/register.py --apply    # write them into manifest.d/FE-RISER.json, FE-COCK.json, FE-TRIG.json

--apply belongs to the default switch (p2_pick -> px2_2026-12-12, export-all, the FINAL constant in
tests/test_fe_export.py): applied alone, the default set 12-07_final would carry fields of the 12-12 shapes.
Each new entry is the old one with the fe_key, load text, source and not_converged list of the 12-12 solve; holds,
allowables, scaling channel and case groups are unchanged.
"""

from __future__ import annotations

import copy
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

MD = REPO / "data" / "fe_fields" / "manifest.d"
RES = Path(__file__).resolve().parent / "results.json"
MAP_OUT = REPO / "scratch" / "fe1212_map"
MESH_SET = "px2_2026-12-12"


def new_entries() -> dict[str, list[dict]]:
    from docs.fe.fe1212.run_fe1212 import RET_PARTS, ret_case_1212, S0, S1
    from docs.fe.riser.loads import load_cases
    res = json.loads(RES.read_text(encoding="utf-8"))["solves"]
    lc = load_cases()["latched_E40"]
    out: dict[str, list[dict]] = {}
    # --- retainers (FE-RISER.json): three entries per part share the latched solve
    riser = json.loads((MD / "FE-RISER.json").read_text(encoding="utf-8"))["entries"]
    for part in RET_PARTS:
        c = ret_case_1212(part, lc)
        s = res[c["name"]]
        for e in [x for x in riser if x["part"] == part]:
            n = copy.deepcopy(e)
            n["fe_key"] = s["fe_key"]
            n["source"] = (f"FE-1212 on the 12-12 retainer (R300 crown, LIMB-CROWN2), FE-RISER's method "
                           f"(docs/fe/fe1212/run_fe1212.py, {c['name']})")
            band = f"s {S0:.1f}..{S1:.1f}"
            n["load"] = (e["load"].replace("at s 19.97 on the crown face", f"on the R300 crown face over the contact band {band}")
                         .replace("637.3 N at s 19.97", f"637.3 N over the R300 contact band {band}"))
            if n["load"] == e["load"] and "contact band s " not in n["load"]:   # idempotent on a second --apply
                n["load"] += f" [12-12 shape: crown load spread over LIMB-CROWN2's E40 contact band {band} mm]"
            # the twin mask needs a twin vertex inside each ball: the band-end balls get r 1.6 mm on the twin (the
            # nearest twin vertex of the outer two sits 1.51-1.53 mm away; the solve's own mask stays r 1.5)
            n["not_converged"] = [dict(x, radius_mm=1.6) if x["where"].startswith("end of the crown band") else x
                                  for x in c["not_converged"]]
            out.setdefault("FE-RISER.json", []).append(n)
    # --- midarm pair (FE-COCK.json)
    cock = json.loads((MD / "FE-COCK.json").read_text(encoding="utf-8"))["entries"]
    for part, slot in (("PlateMidarmV2#1", "fe1212_midarm_v2_rear_stop_e40"),
                       ("PlateMidarmV2_M#1", "fe1212_midarm_v2_m_rear_stop_e40")):
        s = res[slot]
        e = next(x for x in cock if x["part"] == part)
        n = copy.deepcopy(e)
        n["fe_key"] = s["fe_key"]
        n["source"] = f"FE-1212 on the 12-12 relieved midarm (CAD-GAB3), FE-COCK's case (docs/fe/fe1212/run_fe1212.py, {slot})"
        n["cad_mismatch_note"] = "FE on the 12-12 assembly STEP (PX2_2026-12-12_b), the same CAD as mesh set px2_2026-12-12"
        if s["converged"]:
            n["not_converged"] = []
        else:
            vals = s.get("peaks_by_pass") or []
            n["not_converged"] = [dict(where=f"{slot} peak (sharp CAD corner: two-density change {s['change_pct']:.2f} %)",
                                       at_B=[round(v, 3) for v in s["peak_at"]], radius_mm=1.0,
                                       values_MPa=vals, note="singular sharp corner, value grows with refinement: "
                                                             "not a finite stress")]
        out.setdefault("FE-COCK.json", []).append(n)
    # --- release block (FE-TRIG.json)
    # the one-ball pair (trig_block_ball.py, converged 3.46 %) replaces the plain pair (+18.4 %, not converged)
    sfx = "_hole" if "fe1212_trig_600_service_b14_block_hole" in res else ""
    if f"fe1212_trig_600_service_b14_block{sfx}" not in res or f"fe1212_trig_600_service_b28_block{sfx}" not in res:
        print("release block not solved yet: its entry is left as it is", flush=True)
        return out
    trig = json.loads((MD / "FE-TRIG.json").read_text(encoding="utf-8"))["entries"]
    s = res[f"fe1212_trig_600_service_b14_block{sfx}"]
    s28 = res[f"fe1212_trig_600_service_b28_block{sfx}"]
    b14, b28 = s["window_peaks"]["2"]["vm_MPa"], s28["window_peaks"]["2"]["vm_MPa"]
    e = next(x for x in trig if x["part"] == "TriggerReleaseBlock#1")
    n = copy.deepcopy(e)
    n["fe_key"] = s["fe_key"]
    n["source"] = (f"FE-1212: FE-TRIG's 3D trigger service sub-model with the block cut from the 12-12 STEP "
                   f"(docs/fe/fe1212/trig_block{'_ball' if sfx else ''}.py, fe1212_trig_600_service_b14_block{sfx}); same balls"
                   f"{' plus one r 0.35 ball at the hole edge' if sfx else ''}, holds, peak_in; "
                   f"two-density {b28:.1f} -> {b14:.1f} MPa ({100 * (b14 - b28) / b14:+.2f} %) against h 0.28 ({s28['fe_key']})")
    out.setdefault("FE-TRIG.json", []).append(n)
    return out


def dry_run() -> dict:
    from tools.fe import twin
    tmp = REPO / "scratch" / "fe1212_manifest"
    (tmp / "manifest.d").mkdir(parents=True, exist_ok=True)
    (tmp / "manifest.json").write_text(json.dumps({"format": "px2.fe_manifest", "entries": []}), encoding="utf-8", newline="\n")
    ents = [e for v in new_entries().values() for e in v]
    (tmp / "manifest.d" / "FE-1212.json").write_text(json.dumps({"entries": ents}, indent=1), encoding="utf-8", newline="\n")
    r = twin.export_all(manifest_path=tmp / "manifest.json", mesh_set=MESH_SET, out_root=MAP_OUT, force=True, quiet=True)
    table = {}
    for e in ents:
        name = e["load_case"]
        jp = MAP_OUT / twin._safe(e["part"]) / f"{name}.json"
        m = json.loads(jp.read_text(encoding="utf-8"))
        c = m["check"]
        table[f"{e['part']}/{name}"] = dict(
            governing_fe=m["governing_peak"]["fe_vm_MPa"], twin=m["governing_peak"]["twin_vm_MPa"],
            peak_diff_pct=c["peak_value_diff_pct"], within5=c["peak_value_within_5pct"],
            one_elem=c["peak_within_one_element"], n_match=c["n_matching_points"], max_rel=c["max_rel_diff_pct"],
            max_v2fe=c["max_vertex_to_fe_mm"], cad_mismatch=c.get("cad_glb_mismatch"), part_max=m["part_max"]["vm_MPa"])
    (Path(__file__).resolve().parent / "map_check_1212.json").write_text(
        json.dumps({"mesh_set": MESH_SET, "label": "simulated (FE-1212 solves) mapped on the 12-12 twin mesh",
                    "fields": table}, indent=1) + "\n", encoding="utf-8", newline="\n")
    for k, v in table.items():
        print(k, v, flush=True)
    return table


def apply() -> None:
    for fname, ents in new_entries().items():
        p = MD / fname
        d = json.loads(p.read_text(encoding="utf-8"))
        rep = {(e["part"], e["load_case"]): e for e in ents}
        d["entries"] = [rep.get((e["part"], e["load_case"]), e) for e in d["entries"]]
        p.write_text(json.dumps(d, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
        print("wrote", p, len(rep), "entries replaced", flush=True)


def record_riser() -> None:
    """FE-RISER's results.json holds every retainer solve its test checks (equilibrium, convergence, mirrors): add the
    five 12-12 solves as their own cases (state 'latched_E40_1212', so they pair with each other in the mirror check
    and the 12-05 cases stay as history)."""
    from tools import fe
    from docs.fe.fe1212.run_fe1212 import RET_PARTS, ret_case_1212
    from docs.fe.riser.loads import load_cases
    from docs.fe.riser.run_fe_riser import RIGHT_OF
    p = REPO / "docs" / "fe" / "riser" / "results.json"
    d = json.loads(p.read_text(encoding="utf-8"))
    lc = load_cases()["latched_E40"]
    res = json.loads(RES.read_text(encoding="utf-8"))["solves"]
    for part in RET_PARTS:
        c = ret_case_1212(part, lc)
        r = fe.load(res[c["name"]]["fe_key"])
        ra = r.get("reaction_audit") or {}
        up = r.get("unmasked_peak") or {}
        rec = dict(part=part, state="latched_E40_1212", fe_key=r["key"], load=lc, cushion=None, peak_vm=r["peak_vm"],
                   peak_at=r["peak_at"], u=r["u"], converged=r["converged"], change_pct=r.get("change_pct"),
                   eq_err_pct=ra.get("equilibrium_error_pct"), eq_ok=ra.get("equilibrium_ok"),
                   unmasked=dict(vm=up.get("vm"), at=up.get("at")), reaction_audit=ra, warnings=r.get("warnings") or [],
                   geometry="12-12 STEP (docs/fe/inputs/fe1212), R300 crown; crown load over the contact band s 20.2..24.5 "
                            "(FE-1212, docs/fe/fe1212/run_fe1212.py)", where=r["where"], allowable_MPa=r["allowable"])
        if part in RIGHT_OF:
            rec = dict(rec, mirror_of=RIGHT_OF[part])
        d["cases"][c["name"]] = rec
    p.write_text(json.dumps(d, indent=1) + "\n", encoding="utf-8", newline="\n")
    print("recorded", len(RET_PARTS), "retainer cases in", p, flush=True)


if __name__ == "__main__":
    if "--record-riser" in sys.argv:
        record_riser()
    elif "--apply" in sys.argv:
        apply()
    else:
        dry_run()
