"""CAD-RESYNC-REAR: the stress pictures of the riser halves, both limb holders and the outer body plates on the shapes saved 1 January (SCREW-HEADS-CAD), each entry in place in its own manifest file.

    python docs/cad/CAD-RESYNC-REAR/fields.py archive | entries [parts] | right | cock_record | shapes     (archive, entries, then python -m tools.fe export-all, shapes, python -m tools.fe.mesh_edges)

Riser: riser_solve.py. Holders: SCREW-HEADS' contact solves and holder_solve.py, brought in by holder_import.py. Outer plates: outplate_solve.py (moving load with its stations, and the rear stop).
The folding handle has no picture, as before: the page shows the shot's loads, the handle is loaded by the hand."""
import json
import shutil
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(REPO))
from tools.fe import field_shape as F  # noqa: E402
from tools.fe import twin  # noqa: E402
from tools.fe.case import settings  # noqa: E402

TASK, SET, REC = "CAD-RESYNC-REAR", "px2_2027-01-01_rear", "data/cad_sync/records/2027-01-01_wholebow_rear.json"
ARCH = twin.FIELDS / f"_archive/{TASK}_superseded"
PARTS = ("RiserLeft", "RiserRight", "FrontLimbHolder", "RearLimbHolder", "SliderBody_OutPlateV2", "MirrorSliderBody_OutPlateV2")
NEWCASE = {"latched_765N_6mm": "latched_844N_7mm", "shot_765N_6mm": "shot_844N_7mm", "dry_765N_6mm": "dry_844N_7mm", "shot_154gr_E40_slip": "shot_190gr_E37_slip", "dry_fire_5050N_slip": "dry_fire_nine_in_ten_slip"}
J = lambda p: json.loads((REPO / p).read_text(encoding="utf-8"))  # noqa: E731
H = f"docs/cad/{TASK}"


def archive():
    """copies of every picture this task replaces; the ones whose name changes leave the folder the page reads"""
    n = 0
    for e, part in F.targets():
        if part.split("#")[0] in PARTS:
            src = twin.FIELDS / twin._safe(part)
            for f in sorted(src.glob(e["load_case"] + ".*")):
                to = ARCH / src.name / f.name
                to.parent.mkdir(parents=True, exist_ok=True)
                if not to.exists():
                    (shutil.move if e["load_case"] in NEWCASE else shutil.copy2)(f, to)
                    n += 1
    print(n, "files archived in", ARCH.relative_to(REPO).as_posix())


def place(i):
    t = np.array(J(REC)["parts"]["FrontLimbHolder"]["instances"][i]["transform"], float)
    u, _, v = np.linalg.svd(t[:9].reshape(3, 3).T)
    R = u @ v
    assert np.linalg.det(R) > 0 and np.abs(R - t[:9].reshape(3, 3).T).max() < 1e-4
    return {"rotate_B": {"R": R.round(9).tolist(), "about": [0.0, 0.0, 0.0], "fit": f"the part's place in the CAD read {REC} (exact, not fitted)"}, "translate_B": t[9:12].round(6).tolist()}


def riser(e, r):
    k = {"shot_peak": "shot", "latched": "latched", "dry_fire": "dry"}[e["case_group"]]
    c = r["dry_a" if k == "dry" else k]
    s, src = c["spots_MPa"], f"{H}/riser_solve.py {k}: his RiserLeft of 2027-01-01 (front holes 2.5 for M3) alone, linear, pins pressing their holes without friction, the 10 mm pin with 80 % of the push along the limb; "
    if k == "dry":
        a, b = "window corner by the body", "neighbour window's corner"
        src += (f"window corner by the body {s[a][0]:.0f} MPa (finer mesh {r['dry_b']['spots_MPa'][a][0]:.0f}), the neighbour window's corner {s[b][0]:.0f} ({r['dry_d']['spots_MPa'][b][0]:.0f}), u 0.67, about 0.80 if the riser rings with the bow's body held still. "
                "The 10 mm pin's hole reads high here, the pin being a smooth push: 0.55 in contact on an earlier shape (docs/handoffs/POST-SWING.md). Left out: the M5's and the holders' screws' own squeeze")
    else:
        src += (f"two densities, {c['change_pct']:+.1f} %" if c.get("change_pct") is not None else "one density") + ". Left out: the M5's and the holders' screws' own squeeze"
    e.update(fe_key=c["key"], source=src + ". Cushion push as in the solve before; the stiffer front holder takes up to 844 N from the hardest cushion")
    e["scaling"]["ref_source"] = e["scaling"]["ref_source"].replace("docs/cad/CAD-RESYNC-RISER/riser_solve.json", f"{H}/riser_solve.json")


def front(e, f):
    e["load_case"] = NEWCASE.get(e["load_case"], e["load_case"])
    own = e["load"].split("(this load's own: ")[1].split(")")[0] if "(this load's own: " in e["load"] else None
    e.update(place(0), fe_key=f["fe_key"], load="844 N on each cushion, pressed 1.10 mm, the worst of full draw, shot and dry fire" + (f" (this load's own, on the softer holder before: {own.split(',')[0]})" if own else "") + ", hardest cushion (assumed); two M3 countersunk at 2.2 kN",
             source=f"SCREW-HEADS' contact solve of this shape ({f['case']}, docs/screws/front_flush.json), a quarter completed by its mirror images; two densities, 334 and 330 MPa between the holes, u 0.73. Judged on yield: much of it is the screws' steady squeeze")
    e["mirror_parts"] = [{"part": "FrontLimbHolder#2", **place(1)}]


def rear(e, h):
    dry = e["case_group"] == "dry_fire"
    q = h["dry" if dry else "shot"]
    e["load_case"] = NEWCASE.get(e["load_case"], e["load_case"])
    model = ("SCREW-HEADS' joint that can slip, on his part of 2027-01-01 (7075-T6, face 1.0 out, two M4 low heads at about 2.6 kN, 10 x 12.5 pin, friction 0.05 under the heads and 0.1 elsewhere, assumed): "
             f"{q['case']}; brought in by {H}/holder_import.py. Peak {q['peak_MPa']:.0f} MPa")
    if dry:
        e.update(fe_key=q["fe_key"], load="one dry fire, nine of ten push less: 2190 N along each limb's root, rear reaction 156.7 N per limb on each flat",
                 source=model + f", one density here ({H}/holder_solve.py); the ringing dry fire, 2689 N per limb, 332 and 327 MPa on two, u 0.72 (docs/screws/rear_flush.json)")
        e["scaling"].update(ref_load_N=4080.0, note="a joint held by friction, a pin and two clamped screws: solved at this event's loads only (4380 N a side at the limbs' root, which goes with 4080 N at the limb ends, clamp_N)")
    else:
        what = "the design shot (190 gr, limb E 37): rear reaction 551.4 N per limb on each flat and 949 N along each limb's root"
        e.update(fe_key=q["fe_key"], load=what if e["case_group"] == "shot_peak" else "full draw on the nut: rear reaction 551.4 N per limb on each flat. Drawn with the design shot's solve, the same pull with a push of 949 N along each limb's root: an upper estimate",
                 source=model + ", two densities 231 and 232 (docs/screws/rear_flush.json); over 25 000 shots u 0.67")
        if e["case_group"] == "shot_peak":
            e["scaling"]["ref_load_N"] = 1720.0


def entries():
    only = sys.argv[2].split(",") if len(sys.argv) > 2 else PARTS      # some parts first, while the others still solve: front() is not made to run twice
    r, h = J(f"{H}/riser_solve.json")["cases"], J(f"{H}/holder_import.json")["states"]
    st, stop = J(f"{H}/outplate_solve.json")["cases"]["outplate_station"], J(f"{H}/outplate_rearstop.json")["outplate"]
    cache = "moving_outplate_v6"
    meta = json.loads((settings()["cache"] / cache / "meta.json").read_text(encoding="utf-8"))
    assert st["key"] in meta.values() and stop["converged"]
    diff = meta["reference_vs_ccx"]["diff_pct"]
    for name in ("CAD-RESYNC-BOW", "CAD-RESYNC-MOUNT", "FE-COCK", "FE-MOVE3"):
        p = twin.FIELDS / f"manifest.d/{name}.json"
        text = p.read_text(encoding="utf-8")
        d = json.loads(text)
        for e in d["entries"]:
            part, was = e["part"].split("#")[0], e.get("fe_key")
            if part not in only:
                continue
            if part == "RiserLeft":
                riser(e, r)
            elif part == "FrontLimbHolder":
                front(e, h["front"])
            elif part == "RearLimbHolder":
                rear(e, h)
            elif e["load_case"] == "latched_rear_stop_E40_cock" and was != stop["key"]:
                e["fe_key"] = stop["key"]
                e["source"] += f" [{TASK} 2027-01-01: solved again on his plate of that day, front screw countersunk, {H}/outplate_solve.py rearstop; was {was}]"
                e["governing_peak_note"] = f"rear slot flank, {stop['peak_vm_MPa']} MPa, u {stop['u']:.2f} on 460; three meshes " + ", ".join(f"{q[0]:.0f}" for q in stop["passes"]) + " MPa"
                e["peak_note"] = e["peak_note"].replace(f"12-29 plate ({was})", f"2027-01-01 plate ({stop['key']})")
            elif e["load_case"] == "moving_cocking_outplate_E40" and was != st["key"]:
                e["fe_key"], e["scaling"]["station_cache"] = st["key"], cache
                e["scaling"]["note"] = e["scaling"]["note"].rstrip(".") + f"; plate of 2027-01-01: station study {st['key']} ({cache}, {TASK})."
                e["source"] = f"{TASK} re-solve on his plate of 2027-01-01 (front screw countersunk): {H}/outplate_solve.py, study {st['key']} ({st['n_nodes']:,} nodes; {st['peak_vm_MPa']:.1f} MPa), stations outplate_solve.py stations ({cache}; in-house vs CalculiX {diff:+.3f} %). Before: {was}. " + e["source"]
                e["accuracy"]["note"] += f" [plate of 2027-01-01 ({TASK}): stations re-built on {st['key']}; the slow-slide frames were not re-run; in-house reference against CalculiX {diff:+.3f} %]"
            print(name, e["part"], e["load_case"], was, "->", e["fe_key"])
        p.write_text(json.dumps(d, indent=1, ensure_ascii=text.isascii()) + "\n", encoding="utf-8", newline="\n")


def right():
    """the moving picture of the right outer plate gets an entry of its own: since 2027-01-01 that plate is no longer the left one's mirror image (2.5 thread hole at the front screw, no countersink), 0.9 mm apart there"""
    st = J(f"{H}/outplate_solve_right.json")["cases"]["outplate_station"]
    cache = "moving_outplate_v6r"
    meta = json.loads((settings()["cache"] / cache / "meta.json").read_text(encoding="utf-8"))
    assert st["key"] in meta.values()
    diff, name = meta["reference_vs_ccx"]["diff_pct"], "MirrorSliderBody_OutPlateV2#1"
    p = twin.FIELDS / "manifest.d/FE-MOVE3.json"
    text = p.read_text(encoding="utf-8")
    d = json.loads(text)
    i, e = next((i, e) for i, e in enumerate(d["entries"]) if e["part"] == "SliderBody_OutPlateV2#1")
    d["entries"] = [q for q in d["entries"] if q["part"] != name]
    e.pop("mirror_parts", None)
    n = json.loads(json.dumps(e))
    n.update(part=name, mirror_y=True, fe_key=st["key"])
    n["scaling"]["station_cache"] = cache
    left = J(f"{H}/outplate_solve.json")["cases"]["outplate_station"]["key"]
    for box, k in ((n, "source"), (n["scaling"], "note"), (n["accuracy"], "note")):
        box[k] = box[k].replace(left, st["key"]).replace("moving_outplate_v6", cache)
    n["source"] = (f"{TASK}: his right plate of 2027-01-01 in its own shape (2.5 thread hole at the front screw), solved mirrored to the left: {H}/outplate_solve.py right, study {st['key']} ({st['n_nodes']:,} nodes; {st['peak_vm_MPa']:.1f} MPa), "
                   f"{cache}; in-house vs CalculiX {diff:+.3f} %. Until then it was drawn as the left plate's mirror image")
    d["entries"].insert(i + 1, n)
    p.write_text(json.dumps(d, indent=1, ensure_ascii=text.isascii()) + "\n", encoding="utf-8", newline="\n")
    print(name, st["key"], diff)
    rear_stop(name)


def rear_stop(name):
    """the rear stop's picture, both outer plates: each on its own solve, drawn on the solve's surface. On the plate's own points the peak (an edge evenly loaded through the thickness) falls between two of them, 0.63 mm off where 0.28 is allowed"""
    k = {"SliderBody_OutPlateV2#1": J(f"{H}/outplate_rearstop.json")["outplate"], name: J(f"{H}/outplate_rearstop_right.json")["outplate"]}
    assert all(q["converged"] for q in k.values())
    p = twin.FIELDS / "manifest.d/FE-COCK.json"
    text = p.read_text(encoding="utf-8")
    d = json.loads(text)
    case = "latched_rear_stop_E40_cock"
    d["entries"] = [q for q in d["entries"] if q["part"] != name]
    i, e = next((i, e) for i, e in enumerate(d["entries"]) if e["part"] == "SliderBody_OutPlateV2#1" and e["load_case"] == case)
    e.pop("mirror_parts", None)
    e.update(display_mesh=True, display_mesh_note=f"{TASK}: drawn on the solve's own surface, like the moving picture of the same plate; on the twin's vertices the peak on the slot's edge fell 0.63 mm from the nearest one (FE-COCK decision 12 kept it there for FE-TEX's sample-step budget: read again by this task)")
    n = json.loads(json.dumps(e))
    q = k[name]
    n.update(part=name, mirror_y=True, fe_key=q["key"], source=f"{TASK}: FE-COCK's rear stop on his right plate of 2027-01-01 in its own shape (2.5 thread hole at the front screw), solved mirrored to the left, {H}/outplate_solve.py right rearstop. Until then drawn as the left plate's mirror image",
             governing_peak_note=f"rear slot flank, {q['peak_vm_MPa']} MPa, u {q['u']:.2f} on 460; three meshes " + ", ".join(f"{v[0]:.0f}" for v in q["passes"]) + " MPa", peak_note=f"solved on the CAD's own round slot, last two meshes {q['change_pct']:+.1f} %")
    d["entries"].insert(i + 1, n)
    p.write_text(json.dumps(d, indent=1, ensure_ascii=text.isascii()) + "\n", encoding="utf-8", newline="\n")
    print(name, case, q["key"], q["peak_vm_MPa"])


def cock_record():
    """FE-COCK's own results file: the left plate's row becomes this task's solve with the one it replaces kept inside (as docs/fe/bow_fields/register.py did), and the right plate gets a row, now that it has its own solve"""
    from docs.fe.cocking import fe_cock as K
    from tools import fe
    p = REPO / "docs/fe/cocking/fe_cock_results.json"
    text = p.read_text(encoding="utf-8")
    d = json.loads(text)
    s, study = d["solves"], "outplate_v2_glb_rear_stop_e40"
    for name, side in ((study, ""), (f"{study}_right", "_right")):
        key, was = J(f"{H}/outplate_rearstop{side}.json")["outplate"]["key"], s.get(name)
        if was and was["key"] == key:
            continue
        r = fe.load(key)
        s[name] = {**K._base_summary(r, *K._check_eq(r)), "mesh_set": SET, "source": f"{TASK} 2027-01-01: {H}/outplate_solve.py {'right ' if side else ''}rearstop", **({"superseded_before_2027_01_01": was} if was else {})}
        print(name, was and was["key"], "->", key, s[name]["peak_vm_MPa"], s[name]["change_pct"])
    p.write_text(json.dumps(d, indent=1, ensure_ascii="\\u" in text) + "\n", encoding="utf-8", newline="\n")


def shapes():
    note = {"Riser": f"solved on {H}/steps/RiserLeft.step, the saved part (right: its mirror image)", "FrontLimbHolder": f"SCREW-HEADS' shape p7c; every skin node within 0.002 mm of the saved part ({H}/holder_shape.json)",
            "RearLimbHolder": f"SCREW-HEADS' shape; 99.6 % of its skin nodes within 0.05 mm of the saved part, one recess edge 0.41 mm off where it carries 35 MPa ({H}/holder_shape.json)",
            "OutPlateV2": f"solved on {H}/steps/SliderBody_OutPlateV2.step, his left plate; the right one has a 2.5 thread hole instead of the countersink at the front screw, and a solve of its own shape for the moving picture"}
    F.write([F.make_row(e, p, mesh_set=SET, note=next(v for k, v in note.items() if k in p)) for e, p in F.targets() if p.split("#")[0] in PARTS])
    print("\n".join(F.check()) or f"{len(F.rows())} fields: every shape is the part shown")


if __name__ == "__main__":
    globals()[sys.argv[1]]()
