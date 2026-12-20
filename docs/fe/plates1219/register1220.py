"""FE-PLATES-1219: register the 12-20 plate re-solves of docs/fe/plates1219/plates1219.json in place (same entries,
same files, as LIMB-TWIN's plates1217_register.py and FE-TEST-1219's midplate2_1219_register.py did; a (part, load_case)
may be registered only once, and test_fe_cock / test_fe_handle read their own manifest.d files).

- FE-COCK SliderBody_OutPlateV2#1 latched_rear_stop_E40_cock: aa3c84f446506585 -> 24b75513765727be (slot outplate_glb).
  The rear-slot-flank ball keeps centre and radius; its values are the new passes; the new peak must lie in it.
  peak_note re-derived from the new field (highest value outside the ball; governing value outside the ball and the
  held zones, clamp_skip 2.5 mm round each held hole, as the solve's own peak search).
- FE-HANDLE SliderBody_MidPlate2#1 latched_517_mu030: c9d8dfe195bfe6b2 -> 55f96d3ee3620c4a (slot midplate2). Nut-bore
  ball values = the solve's in-ball peaks; window-fillet ball values = the new passes (the peak must lie in it).
- fe_cock_results.json / fe_handle_results.json: the registered solve's record becomes the 12-20 one, the previous
  record kept under superseded_12_17 / superseded_12_19.
- FE-MOVE3 SliderBody_OutPlateV2#1 moving_cocking_outplate_E40 (--move3): 384dd522e1cb3536 -> the 12-20 station study,
  station cache moving_outplate_v4, TWIN-MESH-1220's TEMPORARY flag (allow_cad_mismatch, regions, note, accuracy-note
  prefix) removed.
- FE-MOVE SliderBody_MidPlateV2#1 (--move): the TEMPORARY flag's owner moves to CAD-RESYNC-1220 (coordinator 12-20
  ~11:30 option B): same flag, same regions, reason updated.

    python docs/fe/plates1219/register1220.py [--dry] [--move3] [--move]
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
for p in (REPO, HERE, REPO / "docs" / "fe" / "cocking", REPO / "docs" / "fe" / "fe_move"):
    sys.path.insert(0, str(p))

import numpy as np  # noqa: E402

import plates1219 as P  # noqa: E402
from plates1217_register import results_entry  # noqa: E402
from tools import fe  # noqa: E402

RES = json.loads(P.OUT.read_text(encoding="utf-8"))["cases"]
MAN = REPO / "data" / "fe_fields" / "manifest.d"
CLAMP_SKIP = 2.5
TAG = "FE-PLATES-1219 12-20"


def _vals(r) -> list[dict]:
    return [dict(vm=round(float(p["vm"]), 2), at=[round(float(v), 3) for v in p["at"]], nodes=int(p["nodes"]))
            for p in r["peaks_by_pass"]]


def _write(path: Path, d: dict, indent: int = 1) -> None:
    path.write_text(json.dumps(d, indent=indent, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")


def outplate(write: bool) -> dict:
    old_key, slot = "aa3c84f446506585", "outplate_glb"
    r = fe.load(RES[slot]["key"])
    f = r.fields()
    X, vm = f["nodes"], f["vm"]
    path = MAN / "FE-COCK.json"
    d = json.loads(path.read_text(encoding="utf-8"))
    es = [e for e in d["entries"] if e["part"] == "SliderBody_OutPlateV2#1"]
    assert len(es) == 1 and es[0]["fe_key"] in (old_key, r["key"]), es
    e = es[0]
    assert len(e["not_converged"]) == 1
    ball = e["not_converged"][0]
    c, rad = np.asarray(ball["at_B"], float), float(ball["radius_mm"])
    pk = np.asarray(r["peak_at"], float)
    dist = float(np.linalg.norm(pk - c))
    assert dist <= rad, f"new peak {pk} {dist:.2f} mm from the ball centre (R {rad}): not the masked spot"
    out = np.linalg.norm(X - c, axis=1) > rad
    held = np.zeros(len(X), bool)
    for (cx, cz), rr, _t in P.BODY_HOLES_1220:
        held |= np.hypot(X[:, 0] - cx, X[:, 2] - cz) < rr + CLAMP_SKIP
    i = int(np.argmax(np.where(out, vm, -1.0)))
    j = int(np.argmax(np.where(out & ~held, vm, -1.0)))
    xi, xj = X[i], X[j]
    rec = dict(old_key=old_key, new_key=r["key"], ball_values_new=[round(float(p["vm"]), 2) for p in r["peaks_by_pass"]],
               change_pct=round(float(r["change_pct"]), 2), peak_to_ball_centre_mm=round(dist, 3),
               peak_outside_ball_MPa=round(float(vm[i]), 2), peak_outside_ball_at=[round(float(v), 2) for v in xi],
               governing_outside_held_MPa=round(float(vm[j]), 2), governing_at=[round(float(v), 2) for v in xj],
               u_governing=round(float(vm[j]) / 276.0, 4))
    print("OutPlateV2", json.dumps(rec), flush=True)
    if not write:
        return rec
    if e["fe_key"] == old_key:
        e["fe_key"] = r["key"]
        e["source"] = (e["source"].split(" [FE-PLATES-1219")[0] +
                       f" [{TAG}: re-solved on the px2_2026-12-20 plate (pin D moved 2.5 mm, its held hole with it), "
                       f"docs/fe/plates1219/plates1219.py slot {slot}; was {old_key}]")
        ball["values_MPa"] = [dict(vm=float(p["vm"]), at=[float(v) for v in p["at"]], nodes=int(p["nodes"]))
                              for p in r["peaks_by_pass"]]
        ball["note"] = (ball["note"].split(" [12-20")[0] +
                        f" [12-20 re-solve {r['key']}: {r['change_pct']:+.1f} % on the last pass, peak {dist:.2f} mm "
                        f"from this ball's centre; highest value outside the ball {float(vm[i]):.1f} MPa]")
        e["peak_note"] = (
            f"12-20 plate ({r['key']}): the field's highest value outside the masked rear slot flank is "
            f"{float(vm[i]):.1f} MPa at ({xi[0]:.2f}, {xi[1]:.2f}, {xi[2]:.2f}), the re-entrant corner where STOPS-CAD's "
            f"boss round the held stop hole (-192.0, 22.4) meets the top edge z 23.0 (u {float(vm[i]) / 276.0:.2f} against "
            f"276 MPa; 143.7 MPa on the 12-17 solve aa3c84f446506585). That corner lies inside the solve's clamp_skip "
            f"{CLAMP_SKIP} mm (a bore held rigid in xyz, stiffer than the real screw), so it is not the governing peak; "
            f"the governing peak outside the masked flank and the held zones is {float(vm[j]):.1f} MPa at the lever "
            f"bore ({xj[0]:.2f}, {xj[1]:.2f}, {xj[2]:.2f}), u {float(vm[j]) / 276.0:.3f}; the masked study "
            f"{RES['outplate_glb_masked']['key']} puts its two-density check there: "
            f"{RES['outplate_glb_masked']['peak_vm_MPa']:.2f} MPa, converged "
            f"{RES['outplate_glb_masked']['change_pct']:+.1f} %. The 12-17 field's 125.4 MPa on the front slot flank "
            f"(-166.42, 12.5, 15.49), the edge of the slot-pin load patch, reads 108.7 MPa on this mesh (largest node "
            f"within 1 mm; a load-patch edge, mesh dependent; pin D is 44 mm away). [12-09 field: pivot-bore peak "
            f"119.1 MPa.]")
        _write(path, d)
    p = REPO / "docs" / "fe" / "cocking" / "fe_cock_results.json"
    d = json.loads(p.read_text(encoding="utf-8"))
    s = d["solves"]["outplate_v2_glb_rear_stop_e40"]
    if s["key"] != r["key"]:
        new = results_entry(r, s)
        new.pop("superseded_12_09")
        new["mesh_set"] = P.MESH_SET
        new["source"] = (f"{TAG}: docs/fe/plates1219/plates1219.py slot {slot} (plates1217 case on the 12-20 plate, "
                         f"pin D hold moved with the hole; same loads, supports, material, mesh rule)")
        new["superseded_12_17"] = s
        d["solves"]["outplate_v2_glb_rear_stop_e40"] = new
        _write(p, d)
    return rec


def midplate2(write: bool) -> dict:
    old_key, slot = "c9d8dfe195bfe6b2", "midplate2"
    r = fe.load(RES[slot]["key"])
    path = MAN / "FE-HANDLE.json"
    d = json.loads(path.read_text(encoding="utf-8"))
    es = [e for e in d["entries"] if e["part"] == "SliderBody_MidPlate2#1"]
    assert len(es) == 1 and es[0]["fe_key"] in (old_key, r["key"]), es
    e = es[0]
    nut_b, fil_b = e["not_converged"]
    assert "nut-pin bore" in nut_b["where"] and "fillet" in fil_b["where"]
    pk = np.asarray(r["peak_at"], float)
    dist = float(np.linalg.norm(pk - np.asarray(fil_b["at_B"], float)))
    assert dist <= float(fil_b["radius_mm"]), f"MidPlate2 new peak {pk} not on the window fillet"
    nut = [dict(vm=float(v), nodes=int(q["nodes"])) for v, q in zip(r["not_converged"][0]["values_MPa"], r["peaks_by_pass"])]
    rec = dict(old_key=old_key, new_key=r["key"], fillet_MPa=[round(float(q["vm"]), 2) for q in r["peaks_by_pass"]],
               fillet_old_MPa=[round(float(v["vm"]), 2) for v in fil_b["values_MPa"]][-3:],
               nut_ball_MPa=[round(v["vm"], 2) for v in nut], change_pct=round(float(r["change_pct"]), 2))
    print("MidPlate2", json.dumps(rec), flush=True)
    if not write:
        return rec
    tag = (f" [{TAG} re-solve {r['key']} on the px2_2026-12-20 plate (pin D moved): in-ball peaks "
           f"{[round(v['vm'], 1) for v in nut]} MPa]")
    ftag = (f" [{TAG} re-solve {r['key']} (h 0.16 -> 0.08 -> 0.04 mm): "
            f"{' -> '.join(f'{q['vm']:.1f}' for q in r['peaks_by_pass'])} MPa, {float(r['change_pct']):+.1f} % on the last "
            f"pass, not converged as before; the round-edged STEP value 108.99 MPa stays the quoted one]")
    if e["fe_key"] == old_key:
        e["fe_key"] = r["key"]
        e["source"] = (e["source"].split(" [FE-PLATES-1219")[0] +
                       f" [{TAG}: re-solved on the px2_2026-12-20 plate (pin D moved 2.5 mm; not a support, not "
                       f"loaded), docs/fe/plates1219/plates1219.py slot {slot}; was {old_key}]")
        nut_b["values_MPa"] = nut
        nut_b["note"] = nut_b["note"].split(" [FE-PLATES-1219")[0] + tag
        fil_b["values_MPa"] = fil_b["values_MPa"] + _vals(r)
        fil_b["note"] = fil_b["note"].split(" [FE-PLATES-1219")[0] + ftag
        _write(path, d)
    p = REPO / "docs" / "fe" / "handle" / "fe_handle_results.json"
    d = json.loads(p.read_text(encoding="utf-8"))
    s = d["solves"]["midplate2_latched_517_mu030"]
    if s["key"] != r["key"]:
        new = results_entry(r, s)
        new.pop("superseded_12_09")
        new["mesh_set"] = P.MESH_SET
        new["source"] = (f"{TAG}: docs/fe/plates1219/plates1219.py slot {slot} (midplate2_1219 case at h_peak 0.04 on "
                         f"the 12-20 plate; same loads, supports, material, mesh rule)")
        new["superseded_12_19"] = s
        d["solves"]["midplate2_latched_517_mu030"] = new
        for nc in d["not_converged"]["midplate2_latched_517_mu030"]:
            if nc.get("at_B") == nut_b["at_B"]:
                nc["values_MPa"] = nut
                nc["note"] = nc.get("note", "").split(" [FE-PLATES-1219")[0] + tag
            elif nc.get("at_B") == fil_b["at_B"]:
                nc["values_MPa"] = fil_b["values_MPa"]
                nc["note"] = nc.get("note", "").split(" [FE-PLATES-1219")[0] + ftag
        _write(p, d, indent=2)
    return rec


TEMP_PREFIX = "solved on the plate before pin D moved; TEMPORARY until FE-PLATES-1219 re-solves it. "


def move3(write: bool) -> dict:
    """FE-MOVE3 OutPlateV2 moving field: the 12-20 station study and stations; TWIN-MESH-1220's flag removed."""
    from tools.fe.case import settings
    old_key, new_key, cache = "384dd522e1cb3536", RES["outplate_station"]["key"], "moving_outplate_v4"
    meta = json.loads((settings()["cache"] / cache / "meta.json").read_text(encoding="utf-8"))
    assert meta["mesh_fe_key"] == new_key, meta["mesh_fe_key"]
    cyc = json.loads((HERE / "move3_1220.json").read_text(encoding="utf-8"))
    assert cyc["cycle"]["mesh_fe_key"] == new_key and cyc["cycle"]["station_cache"] == cache
    pk, rs = cyc["cycle"]["peak"], cyc["rear_stop"]
    r = fe.load(new_key)
    path = MAN / "FE-MOVE3.json"
    d = json.loads(path.read_text(encoding="utf-8"))
    (e,) = [e for e in d["entries"] if e["part"] == "SliderBody_OutPlateV2#1"]
    rec = dict(old_key=old_key, new_key=new_key, study_peak_MPa=round(float(r["peak_vm"]), 2),
               study_change_pct=round(float(r["change_pct"]), 2), reference_vs_ccx=meta.get("reference_vs_ccx"),
               cycle_peak=dict(u=pk["u_max"], MPa=round(pk["u_max"] * 276.0, 1), at=pk["at"], i=pk["i"]),
               rear_stop_moving_MPa=rs["moving_field"]["peak_MPa"])
    print("FE-MOVE3", json.dumps(rec), flush=True)
    if not write or e["fe_key"] == new_key:
        return rec
    e["fe_key"] = new_key
    e["scaling"]["station_cache"] = cache
    e["scaling"]["note"] = e["scaling"]["note"].replace("(FE-MOVE3).", "(FE-MOVE3); 12-20 plate, station study "
                                                        f"{new_key} (FE-PLATES-1219).")
    e["source"] = (f"FE-MOVE3 re-solved by FE-PLATES-1219 on the 12-20 plate (coordinator 12-20): station study {new_key} "
                   f"(docs/fe/plates1219/plates1219.py slot outplate_station: move3.station_case on the 12-20 shape cut "
                   f"from PX2_2026-12-20.STEP, docs/fe/inputs/fe_move3/SliderBody_OutPlateV2_1220.step, held at the "
                   f"rear body holes with pin D moved to (-210.50, 12.25); {r['convergence']}), stations "
                   f"docs/fe/plates1219/stations_outplate1220.py ({cache}; in-house vs CalculiX "
                   f"{meta['reference_vs_ccx']['diff_pct']:+.2f} %). Before: {old_key} on the 12-17 shape (LIMB-TWIN), "
                   f"02c10a050b1c7c43 on the 12-12 shape")
    for k in ("allow_cad_mismatch", "cad_mismatch_regions", "cad_mismatch_note"):
        e.pop(k, None)
    assert e["accuracy"]["note"].startswith(TEMP_PREFIX)
    e["accuracy"]["note"] = (e["accuracy"]["note"][len(TEMP_PREFIX):] +
                             f" [12-20 plate (FE-PLATES-1219): stations re-built on {new_key}; the slow-slide frames were "
                             f"not re-run: pin D moved 20.9 mm from the governing spot and the rear-stop read through the "
                             f"stations is {rs['moving_field']['peak_MPa']:.1f} MPa against CalculiX "
                             f"{rs['station_study_ccx']['peak_MPa']:.1f} MPa on the same mesh "
                             f"({rs['station_study_ccx']['moving_vs_this_peak_pct']:+.2f} %, far field du "
                             f"{rs['station_study_ccx']['far_max_du']:.4f})]")
    e["governing_peak_note"] = (
        f"cycle peak u {pk['u_max']:.3f} ({pk['u_max'] * 276.0:.1f} MPa vs 6061-T6 Sy 276), margin "
        f"{1.0 / pk['u_max']:.2f}, at {pk['at']}, sample {pk['i']} ({pk['phase']}), stations on the 12-20 shape ({cache}; "
        f"12-17 shape u 0.950, 262.1 MPa; 12-12 shape u 0.953, CalculiX c2f3396323157938 converged +2.0 %); bound share "
        f"0.5. Station study {new_key}: {float(r['peak_vm']):.2f} MPa at the boss corner beside the held stop hole "
        f"(-192.0, 22.4), inside the 2.5 mm clamp zone ({r['convergence']}; 12-17: 150.33 MPa, +4.0 %). " +
        e["governing_peak_note"].split("bound share 0.5. ", 1)[-1])
    _write(path, d)
    return rec


MOVE_OLD_NOTE_HEAD = "solved on the plate before pin D moved; TEMPORARY until FE-PLATES-1219 re-solves it."


def move_flag_owner(write: bool, resolve_note: str) -> None:
    """FE-MOVE MidPlateV2: same flag, same regions; owner CAD-RESYNC-1220 (coordinator 12-20 ~11:30 option B)."""
    path = MAN / "FE-MOVE.json"
    d = json.loads(path.read_text(encoding="utf-8"))
    (e,) = d["entries"]
    if "CAD-RESYNC-1220" in e["cad_mismatch_note"]:
        return
    head = ("solved on the plate before pin D moved and the backer slot changed; TEMPORARY until CAD-RESYNC-1220 "
            "re-solves it on the saved slot.")
    assert e["accuracy"]["note"].startswith(MOVE_OLD_NOTE_HEAD)
    e["accuracy"]["note"] = head + e["accuracy"]["note"][len(MOVE_OLD_NOTE_HEAD):]
    e["cad_mismatch_note"] = (
        head + " The 12-20 plate (CAD-RESYNC-1219, SEAR-CAD's edits) moved pin D 2.5 mm and put the backer-bar slot in "
        "place of the stop-dowel hole; SEAR-BACKER then saved a new slot (4.05 x 2.05 mm, BackerFlatHSS2x4) that "
        "px2_2026-12-20 does not hold yet. The field's governing spot is 203 mm from these changes; the solved mesh is "
        "1.27 mm off the 12-20 plate only inside cad_mismatch_regions; the slot area is judged by SEAR-BACKER's and "
        "HSS-FATIGUE's solves on the saved geometry, not by this field. " + resolve_note + " TEMPORARY (TWIN-MESH-1220 "
        "under the coordinator's approval in its spec and Gabriel's 12-16 temporary-measures rule; owner moved from "
        "FE-PLATES-1219 to CAD-RESYNC-1220 by the coordinator's 12-20 ~11:30 option B): CAD-RESYNC-1220 builds the mesh "
        "set with the saved slot, re-solves this field on it and removes this flag")
    if write:
        _write(path, d)


if __name__ == "__main__":
    w = "--dry" not in sys.argv
    outplate(w)
    midplate2(w)
    if "--move3" in sys.argv:
        move3(w)
