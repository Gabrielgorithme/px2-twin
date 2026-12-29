"""BOW-FIELDS: the 16 pictures' entries on their new solves (results.json, fe.json).

Arms, middle arms, outer plate, spacer and cams keep their place, name, load and scaling in the manifest file that holds them; the sear and the trigger halves, whose names carry
the date of the old shape, get new entries in manifest.d/BOW-FIELDS.json. The old field files are copied to data/fe_fields/_archive/BOW-FIELDS_superseded first.
    python -m docs.fe.bow_fields.register archive|entries|shapes     (entries, then python -m tools.fe export-all, shapes, python -m tools.fe.mesh_edges)
"""
import json
import shutil
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))
from tools import fe  # noqa: E402
from tools.fe import field_shape as F, twin  # noqa: E402

D, ARCH, SET = twin.FIELDS / "manifest.d", twin.FIELDS / "_archive/BOW-FIELDS_superseded", "px2_2026-12-29"
R = json.loads((HERE / "results.json").read_text(encoding="utf-8")) if (HERE / "results.json").exists() else {}
TAG, RUN, NEW = "BOW-FIELDS 12-29", "docs/fe/bow_fields/solve.py", "latched_600N_mu030_saved_1229"
OLD = {("Sear#1", "latched_600N_mu030_saved_1224"): "FIELDS-TODAY", ("TriggerLeft#1", "latched_600N_mu030_saved_1224"): "FIELDS-TODAY", ("TriggerRight#1", "latched_600N_mu030_saved_1222"): "TRIGGER-FIELD"}
J = lambda p: json.loads(Path(p).read_text(encoding="utf-8"))  # noqa: E731


def dump(p, d, indent=1):
    ascii_ = "\\u" in Path(p).read_text(encoding="utf-8") if Path(p).exists() else True
    Path(p).write_text(json.dumps(d, indent=indent, ensure_ascii=ascii_) + "\n", encoding="utf-8", newline="\n")


def archive():
    n = 0
    for (part, case), r in F.rows().items():
        if r.get("older"):
            src = twin.FIELDS / twin._safe(part)
            for f in [src / f"{case}.json", *(src / q for q in J(src / f"{case}.json")["files"].values() if isinstance(q, str) and q.startswith(case))]:
                (ARCH / src.name).mkdir(parents=True, exist_ok=True)
                shutil.copy2(f, ARCH / src.name / f.name)
                n += 1
    print(n, "files archived")


def record(kind, study, key, extra):
    """The study's row in its own results file: the new solve, the one it replaces kept inside."""
    p, base = ((ROOT / "docs/fe/cocking/fe_cock_results.json", "fe_cock") if kind == "cock" else (ROOT / "docs/fe/handle/fe_handle_results.json", "handle"))
    d = J(p)
    s = d["solves"][study]
    if s["key"] == key:
        return
    r = fe.load(key)
    if kind == "cock":
        from docs.fe.cocking import fe_cock as K
        new = K._base_summary(r, *K._check_eq(r))
    else:
        from docs.fe.handle import fe_handle as H
        new = H._summary(r, {})
    d["solves"][study] = {**new, **extra, "mesh_set": SET, "source": f"{TAG}: {RUN}", "superseded_before_12_29": s}
    if kind != "cock":
        d["quoted"][study].update(key=key, vm_MPa=new["peak_vm_MPa"], at_B=new["peak_at_B"], u=new["u"], converged=new["converged"], change_pct=new["change_pct"])
        d["not_converged"][study] = extra["_nc"]
        d["solves"][study].pop("_nc")
    dump(p, d, 1 if kind == "cock" else 2)


def swap(e, row, what):
    if e["fe_key"] != row["key"]:
        e["source"] += f" [{TAG}: solved again on {what}, {RUN}; was {e['fe_key']}]"
        e["fe_key"] = row["key"]
    for k in ("allow_cad_mismatch", "cad_mismatch_note"):
        e.pop(k, None)


def passes(row):
    return ", ".join(f"{v:.0f}" for v, _ in row["passes"])


def in_place():
    p = D / "FE-COCK.json"
    d = J(p)
    live = {(q["part"], q["load_case"]) for q in twin.manifest_entries()}
    for part, k, study, what in (("PlateArm#1", "arm_L", "platearm_rear_stop_e40", "his arm of 12-29 (ring at the crank, bigger hub, blind holes)"),
                                 ("PlateArm_ M#1", "arm_R", "platearm_m_hand_peak_e40", "his right arm of 12-29"),
                                 ("PlateMidarmV2#1", "mid_L", "midarm_v2_rear_stop_e40", "his middle arm of 12-29 (neck 0.5 mm thicker, new trigger pocket, no front screw)"),
                                 ("PlateMidarmV2_M#1", "mid_R", "midarm_v2_m_rear_stop_e40", "his right middle arm of 12-29"),
                                 ("SliderBody_OutPlateV2#1", "outplate", "outplate_v2_glb_rear_stop_e40", "his plate of 12-29, the CAD's own solid")):
        (e,) = [q for q in d["entries"] if q["part"] == part and (part, q["load_case"]) in live]
        row = R[k]
        assert row["equilibrium_ok"]
        swap(e, row, what)
        e["not_converged"] = nc_of(k)
        if k == "outplate":
            for q in ("field_note",):
                e.pop(q, None)
            e["governing_peak_note"] = f"rear slot flank, {row['peak_vm_MPa']} MPa, u {row['u']:.2f} on 460; three meshes {passes(row)} MPa"
            e["peak_note"] = f"12-29 plate ({row['key']}): solved on the CAD's own round slot, so the rear flank settles ({row['change_pct']:+.1f} %) and nothing is masked any more; before, the twin's flat facets made it climb"
        if row["converged"] is not True:
            assert e["not_converged"], f"{part}: not converged and nothing marked"
        record("cock", study, row["key"], {})
    dump(p, d)
    p = D / "FE-HANDLE.json"
    d = J(p)
    (e,) = [q for q in d["entries"] if q["part"] == "ArmSpacer#1"]
    row, r = R["spacer"], fe.load(R["spacer"]["key"])
    swap(e, row, "the bar with the 2.2 mm magnet pocket")
    e["not_converged"] = [dict(where=q["where"], source_study="armspacer_hand_peak_e40_body", at_B=q["at_B"], radius_mm=q["radius_mm"],
                               values_MPa=[dict(vm=v, nodes=w["nodes"]) for v, w in zip(q["values_MPa"], r["peaks_by_pass"])],
                               note="sharp internal corner in the model, where a cutter leaves a radius") for q in r["not_converged"]] + [q for q in e["not_converged"] if "rim of the round pocket" in q["where"]]
    record("handle", "armspacer_hand_peak_e40_body", row["key"], {"_nc": e["not_converged"]})
    dump(p, d)
    p, cams = D / "CAD-RESYNC-LAST.json", J(HERE / "fe.json")
    d = J(p)
    for e in d["entries"]:
        if e["part"] != "LeftCam#1":
            continue
        k = {"latched_E35_cf1": "latched_mid", "shot_190gr_E37_cf1": "shot_mid", "dry_fire_5050N_cf1": "cable_fine"}[e["load_case"]]
        q, old = cams[f"dot_{k}"], e["fe_key"]
        assert abs(q["Ts_N"] / e["scaling"]["ref_load_N"] - 1) < 1e-4
        if old == q["key"]:
            continue
        v = q["peaks"][0]["vm_MPa"]
        conv = f"two densities, {cams['dot_cable_mid']['peaks'][0]['vm_MPa']} / {v} MPa" if k == "cable_fine" else f"one density, {v} MPa"
        e.update(fe_key=q["key"], source=f"{TAG}: CAM-FLOW-CAD's model on the saved cam with Gabriel's dot, docs/cad/CAD-RESYNC-BOW/steps/LeftCam.step, {RUN}; {conv} at the cable groove's foot. Before: {old}, LeftCam_cf1.step")
    dump(p, d)


def nc_of(k):
    return NC.get(k, [])


NC = {}


def old_entry(part, case):
    return next(json.loads(json.dumps(e)) for e in J(D / f"{OLD[part, case]}.json")["entries"] if (e["part"], e["load_case"]) == (part, case))


def new_file():
    from docs.fe.trig_field import register as TR
    out = []
    for (part, case) in OLD:
        e, name = old_entry(part, case), part.split("#")[0]
        if name == "Sear":
            a, b = R["sear"]["A"], R["sear"]["B"]
            ch = max(abs(q["vm_MPa"] / p["vm_MPa"] - 1) for p, q in zip(a["spots"], b["spots"]) if q["vm_MPa"] > 200)
            assert ch < 0.05, ch
            e.update(fe_key=b["key"], source=f"{TAG} ({RUN}): SEAR-EDGE's model on the sear saved 12-28 (0.3 mm pads in the roller's pocket); peak {b['peak_vm_MPa']:.1f} MPa; every spot over 200 MPa within {100 * ch:.1f} % from h 0.2 to 0.1")
        else:
            a, b = (R["trigger"][f"bowfields_trigger_h{h}"] for h in (140, 70))
            u, v = (q["parts"][name]["peak"]["vm_MPa"] for q in (a, b))
            rot, move = TR.placement(name)
            e.update(fe_key=b["key"], rotate_B=rot, translate_B=move, source=f"{TAG} ({RUN}): TRIGGER-FIELD's model with both halves as saved 12-29; peak {v} MPa, {100 * (v / u - 1):+.1f} % between two densities")
        e["load_case"] = NEW
        out.append(e)
    dump(D / "BOW-FIELDS.json", {"supersedes": [{"part": p, "load_case": c, "why": "solved on the part before the edits of 12-28 and 12-29; replaced by the entry below (BOW-FIELDS)"} for p, c in OLD], "entries": out})


def entries():
    in_place()
    new_file()
    print(len(twin.manifest_entries()), "entries")


def shapes():
    old, keys = F.rows(), {R[k]["key"] for k in ("arm_L", "arm_R", "mid_L", "mid_R", "outplate", "spacer")}
    mine = {k for k, r in old.items() if r.get("older")} | {(p, NEW) for p, _ in OLD} | {(p, e["load_case"]) for e, p in F.targets() if e["fe_key"] in keys}
    note = {"PlateArm_ M": "solved on the left arm's export mirrored, with its own screw holes (docs/fe/bow_fields/geom.json)", "PlateMidarmV2_M": "solved on the left middle arm's export mirrored, with its own screw hole (docs/fe/bow_fields/geom.json)",
            "ArmSpacer": "solved on this mesh set's part"}
    F.write([F.make_row(e, p, mesh_set=SET, note=note.get(p.split("#")[0], "solved on the saved part's export, docs/cad/CAD-RESYNC-BOW/steps")) for e, p in F.targets() if (p, e["load_case"]) in mine])
    print("\n".join(F.check()) or f"{len(F.rows())} fields: every shape is the part shown")


if __name__ == "__main__":
    globals()[sys.argv[1]]()
