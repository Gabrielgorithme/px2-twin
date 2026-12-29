"""CAD-RESYNC-LAST: renews px2_twin/effort/rows.json for the parts that changed since their rows were solved, moves the two design cases to
SHOT-CORD's and DRYFIRE-SETTLE's loads, and writes px2_twin/effort/geometry.json (the CAD file and hash behind every typed row, which
cad_stale compares with his CAD). Superseded rows stay as inactive references. Numbers: effort_src.json and the solves it names.

    python docs/cad/CAD-RESYNC-LAST/effort_rows.py      (idempotent)
"""
import importlib
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(REPO))
ROWS = REPO / "px2_twin/effort/rows.json"
GEOM = REPO / "px2_twin/effort/geometry.json"
SRC = "docs/cad/CAD-RESYNC-LAST/effort_src.json"
READ = "data/cad_sync/pending/2026-12-25_resynclast.json"
J = lambda p: json.loads((REPO / p).read_text(encoding="utf-8"))  # noqa: E731
E = J(SRC)
YIELD = "7075-T6 yield 460 MPa, standard minimum (Gabriel 12-21, one value for the build: docs/audit_next_run/material_7075.md; assumed)"
FATIGUE = "7075-T6 fatigue 338 MPa at 25 000 cycles, 0 to max (5 000 shots x 5; ledger #24, px2_twin/core/allowables.py; assumed)"
CAMS = dict(part="cams", contract_parts=["cam_left", "cam_right"], cad_products=["^LeftCam$", "^MirrorLeftCam$"])
CLAMP = ["limb_tip_left", "limb_tip_right"]


def at(rel, path):
    v = J(rel)
    for k in path:
        v = v[k]
    return float(v)


def row(rid, head, check, load, derive, source_file, source_key, tag, valid_for, note, fatigue=False, allowable=None, basis=None, material="7075-T6"):
    out = {"id": rid, **head, "check": check, "load": load, "mode": "scaled", "k": None, "n": 1.0, "stress_unit": "MPa",
           "allowable": allowable or (338.0 if fatigue else 460.0), "allowable_basis": basis or (FATIGUE if fatigue else YIELD), "material": material,
           "source_file": source_file, "source_key": source_key, "tag": tag, "valid_for": valid_for, "active": True,
           **({"bolt_only": True} if fatigue else {}), "note": "CAD-RESYNC-LAST: " + note, "derive": derive}
    if derive["kind"] == "json_point":
        out["k"] = float(f"{at(*derive['stress']) / at(*derive['load']):.7g}")
    else:
        f = getattr(importlib.import_module(derive["module"]), derive["fn"])
        a, b = derive["at"][0], derive["at"][-1]
        fa, fb = (f(*derive["pre"], t, *derive["post"]) for t in (a, b))
        k = (fb - fa) / (b - a)
        out = {**out, "k": float(f"{k:.10g}")}
        out = dict(list(out.items())[:list(out).index("k") + 1] + [("offset", round(fa - k * a, 4))] + list(out.items())[list(out).index("k") + 1:])
    return out


def cam_row(rid, region, check, load, tag_note, fatigue=False, only=None):
    """The solve that gives the most stress per newton of the row's load, so the line is never under the other one."""
    cases = [only] if only else ["shot", "neck" if load == "Tp_N" else "cable"]
    c = max(cases, key=lambda k: E["cam"][k]["MPa"][region] / E["cam"][k][load])
    vals = " / ".join(f"{v:.0f}" for v in E["cam"][c]["both_meshes"][region])
    src = {"shot": "190 gr shot, string 646 / cable 1416 N", "neck": "string's first dry-fire peak, string 2630 / cable 2170 N", "cable": "cable's dry-fire peak, cable 5050 N"}[c]
    when = "bolt shots, 25 000 cycles: linear" if fatigue else ("shots 154 / 250 / 400 gr and dry fire: linear")
    return row(rid, CAMS, check + (", fatigue over 25 000 shots" if fatigue else ", yield"), load,
               {"kind": "json_point", "stress": [SRC, ["cam", c, "MPa", region]], "load": [SRC, ["cam", c, load]]}, SRC, f"cam.{c}.MPa.{region} / {load}",
               f"simulated (3D FE of the cam saved 12-24" + (", then with Gabriel's dot; meshes " if len(E["cam"][c]["fe_keys"]) > 2 else "; two meshes ") + f"{vals} MPa)", f"{when} in the {'string' if load == 'Tp_N' else 'cable'}'s load, from the solve at the {src}", tag_note, fatigue)


def new_rows():
    neck, foot = "string post, neck of the groove", "round by the cable groove's foot"
    pic = "elastic: over 460 MPa it says the spot yields, not how high the stress goes"
    py = lambda fn, mod, at, pre=(), post=(): {"kind": "py_line", "module": mod, "fn": fn, "pre": list(pre), "post": list(post), "at": at}  # noqa: E731
    knob = dict(part="cable_anchor", contract_parts=[], cad_products=["^CableKnob$"])
    screw = dict(part="knob_screw", contract_parts=[], cad_products=[r"^M6x(16|20) Countersunk$"])
    clamp = dict(part="limb_tips", contract_parts=CLAMP, cad_products=["^LimbClamp$", "^MirrorLimbClamp1?$", r"^LimbClamp_Lower$", r"^MirrorLimbClamp1_Lower$"])
    cap = dict(part="limb_tips", contract_parts=CLAMP, cad_products=["^(Mirror)?ExtLimbClamp$"])
    pt = lambda p: {"kind": "json_point", "stress": [SRC, ["clamp", p]], "load": [SRC, ["clamp", "axle_N"]]}  # noqa: E731
    est = "simulated, estimate (elastic-plastic contact solve at axle 4750 N, two meshes, strain turned into elastic stress by hand)"
    out = [
        cam_row("cam_post_neck", "post_neck", neck, "Tp_N", f"u 1.65 in a dry fire (string 3100 N, docs/dryfire/swing; 1.40 at the first swing's 2630 N); {pic}. The solved mark is 0.50 % strain (docs/dryfire/count/cam_cycle.json, string 3130 N; 0.40 % at 2630 N), of the kind Gabriel accepts on the cams. At the shot the same spot reads 17 % less per newton", only="neck"),
        cam_row("cam_post_neck_fatigue", "post_neck", neck, "Tp_N", "the cam's worst spot over the shots: u 0.68 at the design case, margin 1.47 against the cams' 1.3 (string 940 N, its second swing: SHOT-SWING; 0.64 at 880 N). Taken from the string-peak solve, 20 % more per newton than the shot's own", True, "neck"),
        cam_row("cam_post_foot_cf", "post_foot", "string post, foot (z 0 to 0.6)", "Tp_N", "below the neck"),
        cam_row("cam_post_lug_cf", "post_lug", "string post, lug under the post (z under 0.28)", "Tp_N", "below the neck"),
        cam_row("cam_cable_foot", "cable_foot", foot, "Ts_N", f"u 1.31 at cable 5050 N; {pic}. Solved mark 0.26 % strain. Doesn't fall at the same instant as the string post's peak", only="cable"),
        cam_row("cam_cable_foot_fatigue", "cable_foot", foot, "Ts_N", "u 0.55 at the design case", True, "shot"),
        cam_row("cam_h1_groove_cf", "h1_groove", "cable boss, groove and its foot (z -3.6 to -0.6)", "Ts_N", "beside the governing round"),
        cam_row("cam_h1_hole_wall_cf", "h1_hole_wall", "cable boss, wall of the hole", "Ts_N", "beside the governing round"),
        cam_row("cam_h1_lobe_cf", "h1_lobe", "cable boss, lobe on the string's side (z over 0)", "Ts_N", "beside the governing round"),
        row("cableknob_lip_dg", knob, "thin lip between the cable groove and the countersink, screw clamped, yield", "Ts_N", py("knob", "docs.dryfire.sign.parts", [1300.0, 5350.0], ["eye_cos"]),
            "docs/dryfire/sign/parts.py", "knob('eye_cos', Ts): DRYFIRE-GAINS' solves of today's lip at two clamps (docs/dryfire/gains/knob.json)",
            "simulated (3D FE of today's knob; upper band: rope pressed as a cosine, not converged; screw clamp 5833 N assumed)",
            "the shot and the dry fire only: a constant (the screw's clamp) plus k Ts; not valid once the screw head lifts",
            f"u 1.33 at 5050 N on this upper band; with the rope's own wrap pressure, converged, u {E['lip_rope_wrap_u']:.2f}. The lip bends a little for good in either. CAD-RESYNC-MOUNT renews it with the new mount"),
        row("cableknob_lip_dg_fatigue", knob, "thin lip between the cable groove and the countersink, screw clamped, fatigue over 25 000 shots", "Ts_N", py("knob_lip", "docs.ballistics.cord.parts", [1000.0, 1600.0]),
            "docs/ballistics/cord/parts.py", "knob_lip(Ts): the cos law at the new torque's highest clamp, 6250 N (docs/dryfire/gains/knob.json)",
            "simulated (3D FE of today's knob; screw clamp 6250 N assumed, the highest of the band)", "bolt shots, 25 000 cycles: a constant (the screw's clamp) plus k Ts",
            "upper bound, the steady clamp part is counted as if it cycled too. u 0.78 at the design case", True),
        row("knob_screw_bending_t6", screw, "M6x20 12.9 knob screw: bending at the wing with its clamp and torsion, head seated", "Ts_N", py("screw", "docs.dryfire.rejudge.rejudge", [1300.0, 5350.0], [], [6250.0]),
            "docs/dryfire/rejudge/rejudge.py", "screw(Ts, 6250 N): BOW-PAPER's hand model at the highest clamp of 5.4-6.0 N m", "assumed (hand, upper bound: no help from friction)",
            "the shot and the dry fire only: a constant (the screw's clamp) plus k Ts, chord of the hand formula from 1300 to 5350 N (up to 0.1 % high inside)",
            "elastic stress at the skin, u 1.93 at 5050 N; the screw bends right through at u 1.10 (docs/dryfire/settle/parts.md). It is replaced after a dry fire. CAD-RESYNC-MOUNT renews it", False, 1100.0,
            "12.9 yield 1100 MPa (Rp0.2, docs/dryfire/rejudge/rejudge.py GRADES; assumed)", "12.9 steel"),
        row("knob_screw_fatigue_contact", screw, "M6x20 12.9 knob screw: bending at the wing, half its swing from 0 to full, fatigue over 25 000 shots", "Ts_N",
            {"kind": "json_point", "stress": ["docs/ballistics/cord/screw.json", ["cases", "loose_h40", "swing_MPa"]], "load": ["docs/ballistics/cord/screw.json", ["cases", "loose_h40", "Ts_N"]]},
            "docs/ballistics/cord/screw.json", "cases.loose_h40.swing_MPa / Ts_N", "simulated (read from the Tensioner's contact solves, one density; screw only finger tight, no friction)",
            "bolt shots, 25 000 cycles: linear in the cable load",
            "u 0.65 at the design case with the screw loose, 0.34 tightened. The hand upper bound it replaces (all the pull on the screw) reads 0.97 there: row knob_screw_fatigue, kept as a reference",
            True, 256.0, "rolled 12.9 thread, +-256 MPa at 25 000 cycles (docs/ballistics/free_tip/parts.py FAT_THREAD, from docs/reviews/LOADPATH_2026-12-22.md item 4; assumed)", "12.9 steel"),
        row("tensioner_slot_edge_3481", dict(part="tensioner", contract_parts=[], cad_products=["^Tensioner$"]), "knob slot edge (von Mises), yield", "Ts_N",
            {"kind": "json_point", "stress": ["docs/dryfire/gains/results.json", ["slot:old", "spots_MPa", "slot wall", 0]], "load": ["docs/dryfire/sign/parts.json", ["loads_N", "old", "Ts"]]},
            "docs/dryfire/gains/results.json", "slot:old.spots_MPa['slot wall'] at 3481.1 N", "simulated (contact FE of the CAD part, one density above 3245 N)",
            "shots 154 / 250 / 400 gr and dry fire, linear from the 3481 N solve; contact makes it read up to 3 % low at 3005 N and 7 % at 1349 N, where the fatigue row governs",
            "u 1.28 at 5050 N, over yield: 0.29 % permanent strain at the slot (docs/dryfire/settle/parts_fe.json). Replaces the 3005 N solve's line, which read 3.5 % over the design table there"),
        row("limbclamp_slot_face", clamp, "limb slot's face over the axle bore, yield", "axle_N", pt("slot_face_MPa"), SRC, "clamp.slot_face_MPa / clamp.axle_N", est,
            "shots 154 / 250 / 400 gr and dry fire: linear in the axle load", "u 1.16 at axle 4750 N as an elastic stress; the contact solve itself reads 503 / 493 MPa there (u 1.09 / 1.07) and leaves 0.14 / 0.22 % strain at a node, the mark Gabriel accepted 12-23. CLAMP-BORE's correction is in it (axle not held at its inner end)"),
        row("limbclamp_slot_face_fatigue", clamp, "limb slot's face over the axle bore, fatigue over 25 000 shots", "axle_N", pt("slot_face_MPa"), SRC, "clamp.slot_face_MPa / clamp.axle_N", est,
            "bolt shots, 25 000 cycles: linear in the axle load", "u 0.67 at the design case", True),
        row("limbclamp_cap_mouth", cap, "clamp cap, mouth of the axle bore, yield", "axle_N", pt("cap_mouth_MPa"), SRC, "clamp.cap_mouth_MPa / clamp.axle_N", est,
            "shots 154 / 250 / 400 gr and dry fire: linear in the axle load", "u 1.20 at axle 4750 N as an elastic stress; 0.289 / 0.278 % permanent strain on two meshes, not among the marks Gabriel accepted"),
        row("limbclamp_cap_mouth_fatigue", cap, "clamp cap, mouth of the axle bore, fatigue over 25 000 shots", "axle_N", pt("cap_mouth_MPa"), SRC, "clamp.cap_mouth_MPa / clamp.axle_N", est,
            "bolt shots, 25 000 cycles: linear in the axle load", "u 0.70 at the design case", True)]
    return out


RETIRE = {"cam_post_root": "cam_post_neck", "cam_post_groove": "cam_post_neck", "cam_post_lug": "cam_post_lug_cf", "cam_h1_boss_root": "cam_cable_foot", "cam_h1_groove": "cam_h1_groove_cf",
          "cam_h1_hole_wall": "cam_h1_hole_wall_cf", "cam_h1_lobe": "cam_h1_lobe_cf", "cam_window_corner": "cam_cable_foot", "cam_window_corner_fatigue": "cam_post_neck_fatigue",
          "cableknob_lip": "cableknob_lip_dg", "cableknob_lip_fatigue": "cableknob_lip_dg_fatigue", "knob_screw_bending": "knob_screw_bending_t6", "knob_screw_fatigue": "knob_screw_fatigue_contact",
          "tensioner_slot_edge": "tensioner_slot_edge_3481", "limbclamp_bore_end": "limbclamp_slot_face", "limbclamp_bore_end_fatigue": "limbclamp_slot_face_fatigue"}
WHY = {"cam": "solved on the cam before CAM-FLOW-CAD (12-24)", "cable": "solved on the lip before DRYFIRE-GAINS (12-23)", "knob": "drawn to 3550 N at the old torque's clamp" , "tensi": "its line read 3.5 % over the design table at 5050 N",
       "limbc": "solved on the clamp before DRYFIRE-GAINS (12-23), with the axle's inner end held (CLAMP-BORE)"}

# Rows whose CAD file was saved again after their solve, where the change does not reach the row: said here, one line each.
SAME = {
    "LeftCam": "hand row on the 10 x 8.4 mm bore, unchanged; the cam edits since only add metal round the hub (docs/cad/CAM-DRYPROOF-CAD/CHANGE_LOG.md)",
    "LimbClamp": "hand row; the slot moved 0.1 mm away from the axle on 12-23, so the wall is 3.1 where the row counts 3.0 (safe side)",
    "CableKnob": "hand row on the groove (D 15, d 3) and the M6 head's cone, both unchanged by the thicker lip of 12-23",
    "Tensioner": "solved on the save of 12-22; the 12-23 edit is 0.009 % of the volume, away from the slot",
    "TriggerLeft": "solved on the save of 12-22; the 12-24 edit deepens the safety pocket, away from the cheek",
    "TriggerRight": "solved on the save of 12-22; later saves leave the shape as it was",
    "StopBlock98A": "the 12-23 edit adds a hook behind the block; the landing face the strain is read on is unchanged (docs/cad/STOP-BLOCK-KEEP/CHANGE_LOG.md)",
    "Sear": "hand row or contact on the nose and bores, which the 12-24 rounds leave as they were (docs/cad/SEAR-ROUNDS-CAD/CHANGE_LOG.md)",
    "SliderBody": "hand row on the bore and the slot; the later saves clean sketches, volume the same within 0.00014 mm",
    "6X25": "the 26.1 mm axle the row was solved for, drawn 12-23 (AXLE-LENGTH-CAD)",
}
SOLVED = {"cam_": "solved on this save's shape (docs/cad/CAM-FLOW-CAD/LeftCam_cf1.step)", "cableknob_lip": "solved on this save's lip (DRYFIRE-GAINS)", "limbclamp_slot_face": "solved on this save's shape (DRYFIRE-GAINS session 2)",
          "limbclamp_cap": "solved on this save's shape", "sear_stop_lug": "solved on this save's shape (docs/fe/sear_stop/rounds.json)"}


def geometry(rows):
    """{row id: the CAD files behind it with their hashes at the 12-25 read, and why the row holds on them}."""
    rec = J(READ)
    part_file = {}
    for name, p in rec["parts"].items():
        part_file.setdefault(p["file"], set()).add(re.sub(r"@", "_", name))
        part_file[p["file"]].add(name.split("@")[0])
    files, out = rec["cad_files"]["files"], {}
    before = {x["cad"]: x["sha256"] for d in J("data/cad_sync/derived.json")["rows"] if d["derived"] == "data/meshes/px2_2026-12-22" for x in d["sources"]}
    for r in rows:
        if not r.get("active", True) or r["derive"]["kind"] == "identity":
            continue
        hit = sorted(f for f, names in part_file.items() if f in files and any(re.search(p, n) for p in r["cad_products"] for n in names))
        if not hit:
            out[r["id"]] = {"parts": [], "basis": "no CAD file: a cord, a bought screw or the limb, whose shape the row takes from its source"}
            continue
        basis = next((v for k, v in SOLVED.items() if r["id"].startswith(k) and not r["id"].startswith("cam_bore")), None)
        if basis is None:
            again = {next(k for k in SAME if Path(f).stem.removeprefix("Mirror").startswith(k)) for f in hit if files[f]["sha256"] != before.get(f)}
            basis = "; ".join(SAME[k] for k in sorted(again)) or "file unchanged since the accepted read of 12-22; the row's own source task read the part"
        out[r["id"]] = {"parts": [{"cad": f, "sha256": files[f]["sha256"]} for f in hit], "basis": basis}
    return out


def main():
    t = json.loads(ROWS.read_text(encoding="utf-8"))
    new = new_rows()
    ids = {r["id"] for r in new}
    rows = [r for r in t["rows"] if r["id"] not in ids]
    for r in rows:
        if r["id"] in RETIRE:
            r["active"] = False
            why = next(v for k, v in WHY.items() if r["id"].startswith(k))
            if "CAD-RESYNC-LAST" not in r["note"]:
                r["note"] = f"Reference only since CAD-RESYNC-LAST: {why}; replaced by {RETIRE[r['id']]}. " + r["note"]
        if r["id"].startswith("sear_stop_lug"):
            n = r["id"][-3:]
            r["cases"] = {f"shot{n}_98A_stiff_{k}": E["sear"][f"stiff_{k}_{n}"] for k in ("gent", "secant")}
            r["derive"]["cases"] = {f"shot{n}_98A_stiff_{k}": ["sear", f"stiff_{k}_{n}"] for k in ("gent", "secant")}
            r["source_file"], r["source_key"] = SRC, "sear.stiff_*"
            r["note"] = (f"CAD-RESYNC-LAST: the sear saved 12-24 (nose corner R1.5, axle lugs R2.2; docs/fe/sear_stop/rounds.json). Governing spot now the roller-axle bore, "
                         f"{E['sear']['stiff_secant_408']} MPa at 408 N (was the nose corner, 305.0), {E['sear']['stiff_secant_600']} at 600 N (was 401.8). The gent cases are scaled by the block's force.")
        if r["id"] == "tensioner_slot_edge_fatigue":
            r["note"] = "TWIN-HONEST; u 0.56 at the design case of CAD-RESYNC-LAST (0.51 before)."
        if r["id"].startswith("riser_window_end"):
            r["note"] = re.sub(r" u 0\.\d+ in the design case.*", "", r["note"])
    first = next(i for i, r in enumerate(rows) if r["id"] == "cam_post_root")
    t["rows"] = rows[:first] + [r for r in new if r["part"] == "cams"] + rows[first:] + [r for r in new if r["part"] != "cams"]
    S, D = E["loads_N"]["shot"], E["loads_N"]["dry_fire"]
    ld = lambda x: {"Tp_N": x["Tp"], "Ts_N": x["Ts"], "axle_N": x["pin"], "clamp_N": x["clamp"]}  # noqa: E731
    t["design_case"] = {"note": "TWIN-HONEST: the loads the design tables judge at, beside the loads the page's own shot gives. Peaks per side, not at one instant, simulated on assumed inputs.",
                        "shot": {"label": "190 gr bolt, limb E 37 GPa, cord EA 313 kN, cam free, highest of 12 runs, string nine in ten of 60 (likely cord 209 kN: cable about 1250 N)", "loads": ld(S),
                                 "source_file": "docs/ballistics/cord/loads.json", "source_key": "set (Ts, pin, clamp); Tp_N: docs/dryfire/swing/shot/load.json design.shot_string_N (nine shots in ten, every swing: SHOT-SWING; 880 N before)"},
                        "dry_fire": {"label": "dry fire, limb E 37 GPa, cord EA 313 kN (cable 5050 N, 4620 to 5350)", "loads": ld(D),
                                     "source_file": "docs/dryfire/settle/runs.json", "source_key": "'real, cam t5, flat loss 0.05' (rounded: docs/dryfire/settle/README.md); Tp_N: docs/dryfire/swing/load.json design_N (the string's later swings, STRING-SWING; 2630 N in the first swing); clamp_N: docs/dryfire/swing/shot/load.json design.dry_limb_end_N (nine dry fires in ten, every swing: SHOT-SWING; 3920 N before)"}}
    ROWS.write_text(json.dumps(t, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    g = geometry(t["rows"] + J("px2_twin/effort/rows_hand.json")["rows"])
    GEOM.write_text(json.dumps({"format": "px2_effort_geometry", "note": "The CAD file and SHA-256 behind every active typed Effort row (rows.json and rows_hand.json), as read 2026-12-25. python -m px2_twin.cad_stale "
                    "lists a row when a file differs: re-solve it, or, if the edit does not reach the row, record the new hash with the reason in basis. Pass-through rows (a sim's own stress) are not listed.",
                    "rows": g}, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(len(t["rows"]), "rows,", len(g), "with geometry;", sum(not v["parts"] for v in g.values()), "without a CAD file:", [k for k, v in g.items() if not v["parts"]])


if __name__ == "__main__":
    main()
