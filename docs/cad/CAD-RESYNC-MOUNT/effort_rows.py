"""CAD-RESYNC-MOUNT: px2_twin/effort/rows.json and geometry.json on the parts saved 12-26 and 12-27: the new cable mount's rows and the rear limb holder's come
from effort_src.json, the old mount's stay as inactive references, and every row whose CAD file was saved again gets its new hash, with why it still holds.

    python docs/cad/CAD-RESYNC-MOUNT/effort_rows.py      (idempotent)
"""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(HERE))
import effort_src as E  # noqa: E402

SRC, MOD = "docs/cad/CAD-RESYNC-MOUNT/effort_src.json", "docs.cad.CAD-RESYNC-MOUNT.effort_src"
ROWS, GEOM = REPO / "px2_twin/effort/rows.json", REPO / "px2_twin/effort/geometry.json"
J = lambda p: json.loads((REPO / p).read_text(encoding="utf-8"))  # noqa: E731
YIELD = "7075-T6 yield 460 MPa, standard minimum (Gabriel 12-21, one value for the build: docs/audit_next_run/material_7075.md; assumed)"
FATIGUE = "7075-T6 fatigue 338 MPa at 25 000 cycles, 0 to max (5 000 shots x 5; ledger #24, px2_twin/core/allowables.py; assumed)"
PART = {"tensioner": ("tensioner", "^Tensioner$"), "knob": ("cable_anchor", "^CableKnob$"), "screw": ("knob_screw", "^M8x12 Shoulder$"), "holder": ("rear_holder", "^RearLimbHolder$")}
CLAMPED = "screw clamp 9.2 kN and friction 0.35 assumed"


def row(rid, part, check, load, src, tag, valid, note, allowable, basis, material="7075-T6", fatigue=False):
    """src: a path to {MPa, load} in effort_src.json (a line through zero), or the name of a line() there."""
    p, rx = PART[part]
    out = {"id": rid, "part": p, "contract_parts": [], "cad_products": [rx], "check": check + (", fatigue over 25 000 shots" if fatigue else ""), "load": load, "mode": "scaled", "k": None}
    if isinstance(src, str):
        pts = J(SRC)["mount"][src]["at_N_MPa"]
        a, b = pts[0][0], pts[1][0]
        k = (E.line(src, b) - E.line(src, a)) / (b - a)
        out.update(k=float(f"{k:.10g}"), offset=round(E.line(src, a) - k * a, 4))
        derive, key = {"kind": "py_line", "module": MOD, "fn": "line", "pre": [src], "post": [], "at": [a, b]}, f"mount.{src}.at_N_MPa"
    else:
        s, ld = src
        at = lambda q: __import__("functools").reduce(lambda v, k: v[k], q, J(SRC))  # noqa: E731
        out["k"] = float(f"{at(s) / at(ld):.7g}")
        derive, key = {"kind": "json_point", "stress": [SRC, s], "load": [SRC, ld]}, f"{'.'.join(s)} / {'.'.join(ld)}"
    out.update(n=1.0, stress_unit="MPa", allowable=allowable, allowable_basis=basis, material=material, source_file=SRC, source_key=key, tag=tag, valid_for=valid, active=True,
               **({"bolt_only": True} if fatigue else {}), note="CAD-RESYNC-MOUNT: " + note, derive=derive)
    return out


def new_rows():
    both, shots = "shots 154 / 250 / 400 gr and dry fire: linear in the cable load", "bolt shots, 25 000 cycles: linear in the cable load"
    line = "shots 154 / 250 / 400 gr and dry fire: straight line from the screw's squeeze alone to the solve at 5050 N of cable"
    m, h = J(SRC)["mount"], J(SRC)["holder"]
    two = f"simulated (the arm's corner meshed twice: {m['pocket']['coarser_MPa']:.0f} / {m['pocket']['MPa']:.0f} MPa; {CLAMPED})"
    return [
        row("tensioner_pocket_corner", "tensioner", "corner of the pocket under the plate's middle, yield", "Ts_N", (["mount", "pocket", "MPa"], ["mount", "pocket", "Ts_N"]), two, both,
            "u 0.85 at 5050 N, the new mount's worst spot (docs/dryfire/parts/takeup.json); the old mount's slot edge read 1.28", 460.0, YIELD),
        row("tensioner_rear_corner", "tensioner", "rear corner of the arm, yield", "Ts_N", (["mount", "rear_corner", "MPa"], ["mount", "rear_corner", "Ts_N"]), "simulated (two meshes, 357 / 357 MPa)", both, "u 0.78 at 5050 N", 460.0, YIELD),
        row("tensioner_pocket_corner_fatigue", "tensioner", "corner of the pocket under the plate's middle", "Ts_N", (["mount", "pocket", "MPa"], ["mount", "pocket", "Ts_N"]), two, shots, "below the hole's edge", 338.0, FATIGUE, fatigue=True),
        row("tensioner_hole_edge_fatigue", "tensioner", "edge of the knob hole under the washer, the screw's steady squeeze and the cable's swing", "Ts_N", "hole_edge_fatigue", "simulated, one density (docs/dryfire/parts/knob_edge.json shots)",
            "bolt shots, 25 000 cycles: line through 1520 N and 5050 N per shot; mostly the squeeze, so nearly flat", "u 0.44 at the design case, 0.51 if every shot pulled 5050 N; stress shown = KNOB-EDGE's u times 338 MPa", 338.0, FATIGUE, fatigue=True),
        row("cableknob_m8", "knob", "worst spot of the knob (groove or bore), screw clamped, yield", "Ts_N", "knob", "simulated (contact solves, one density, groove floors D15.0 and D17.4; screw clamp 7.84 to 9.2 kN and friction 0.2 to 0.35 assumed)", line,
            "u 0.65 at 5050 N, the higher of two solves; the old knob's lip read 1.33", 460.0, YIELD),
        row("cableknob_m8_fatigue", "knob", "worst spot of the knob (groove or bore), the screw's steady squeeze and the cable's swing", "Ts_N", "knob_fatigue", "simulated (KNOB-EDGE's two solves, one density, the swing raised by 1.67 for the smallest groove; screw clamp 7.84 kN and friction 0.2 assumed)",
            "bolt shots, 25 000 cycles: line through 1520 N and 5050 N per shot", "u 0.56 at the design case (Goodman, shown as u times 338 MPa)", 338.0, FATIGUE, fatigue=True),
        row("knob_screw_m8_core", "screw", "shoulder screw D10 x 12, M8 12.9: thread core, clamp and bending", "Ts_N", "screw_core", f"simulated (contact solve, one density; {CLAMPED})", line,
            "u 0.71 at 5050 N, mostly its own tightening; the old M6 read 1.93", 1080.0, "12.9 yield 1080 MPa (docs/handoffs/MOUNT-TAKEUP.md; assumed)", "12.9 steel"),
        row("knob_screw_m8_fatigue", "screw", "shoulder screw M8 12.9: thread core, half its swing from 0 to full", "Ts_N", (["mount", "screw_swing", "half_swing_MPa"], ["mount", "screw_swing", "Ts_N"]),
            "simulated (half difference of KNOB-EDGE's two solves, squeeze alone and dry fire, one density; screw clamp 7.84 kN and friction 0.2 assumed)", shots, "no notch factor on top: the limit is the rolled thread's own", 256.0,
            "rolled 12.9 thread, +-256 MPa at 25 000 cycles (docs/ballistics/free_tip/parts.py FAT_THREAD, from docs/reviews/LOADPATH_2026-12-22.md item 4; assumed)", "12.9 steel", True),
        row("rear_holder_dry", "holder", "mouth of the 10 mm pin's hole, yield", "clamp_N", (["holder", "dry_MPa"], ["holder", "dry_clamp_N"]), "simulated (joint that can slip, two densities 256 / 267 MPa; friction and screw pull assumed)",
            "the shot and the dry fire only: solved at 3920 N of limb end; in a shot the fatigue row governs", "u 0.58 in a dry fire (HOLDER-PINHOLE); 0.83 on the 6061 holder glued and screwed", 460.0, YIELD),
        row("rear_holder_fatigue", "holder", "outer edge behind the rear screw, steady squeeze and swing", "clamp_N", (["holder", "shot_fatigue_eq_MPa"], ["holder", "shot_clamp_N"]), "simulated (joint that can slip, two densities; friction and screw pull assumed)",
            "bolt shots, 25 000 cycles, at or above 1608 N of limb end; below, the screws' steady part makes it read low", "u 0.61 at 1608 N (docs/dryfire/holder_pinhole/shots.json, Goodman), shown as u times 338 MPa", 338.0, FATIGUE, fatigue=True)]


RETIRE = {"tensioner_slot_edge_3481": "tensioner_pocket_corner", "tensioner_slot_edge_fatigue": "tensioner_hole_edge_fatigue", "cableknob_groove": "cableknob_m8", "cableknob_countersink": "cableknob_m8", "cableknob_lip_dg": "cableknob_m8",
          "cableknob_lip_dg_fatigue": "cableknob_m8_fatigue", "knob_screw_bending_t6": "knob_screw_m8_core", "knob_screw_fatigue_contact": "knob_screw_m8_fatigue"}
SAME = {"riser_window_end": "solved on the riser before 12-27; that edit is the 10 mm pin's holes at the rear limb holder, 1.5 % of the metal, away from the window's end nearest the body (docs/cad/HOLDER-PINHOLE/CHANGE_LOG.md)",
        "slot_flank": "hand row on the slot's flanks, which PLATE-CAD leaves as they were: it rounds the notch at the web and closes the guide's pockets (docs/cad/PLATE-CAD/CHANGE_LOG.md)"}


def main():
    t = json.loads(ROWS.read_text(encoding="utf-8"))
    new = new_rows()
    ids = {r["id"] for r in new}
    rows = [r for r in t["rows"] if r["id"] not in ids]
    for r in rows:
        if r["id"] in RETIRE:
            r["active"] = False
            if "CAD-RESYNC-MOUNT" not in r["note"]:
                r["note"] = f"Reference only since CAD-RESYNC-MOUNT: the cable mount before 12-26; replaced by {RETIRE[r['id']]}. " + r["note"]
    t["rows"] = rows + new
    for g in t["no_model"]:
        if "^(Front|Rear)LimbHolder$" in g["cad_products"]:
            g["cad_products"][g["cad_products"].index("^(Front|Rear)LimbHolder$")] = "^FrontLimbHolder$"
            g["reason"] = g["reason"].replace("the rear limb holder and the riser clamp (6061) are judged in docs/dryfire/rejudge/table.md only (0.86 and 0.15 in the design dry fire)",
                                              "the rear limb holder has rows since CAD-RESYNC-MOUNT; the riser clamp (6061) is judged in docs/dryfire/rejudge/table.md only (0.15 in the design dry fire)")
            assert "rows since CAD-RESYNC-MOUNT" in g["reason"]
    ROWS.write_text(json.dumps(t, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    F, g = J("data/cad_sync/pending/2026-12-27_resyncmount.json")["cad_files"]["files"], json.loads(GEOM.read_text(encoding="utf-8"))
    q = g["rows"]
    for k in RETIRE:
        q.pop(k, None)
    for r in new:
        f = next(k for k in F if k.endswith(f"/{r['cad_products'][0].strip('^$')}.SLDPRT"))
        q[r["id"]] = {"parts": [{"cad": f, "sha256": F[f]["sha256"]}], "basis": {"tensioner": "solved on this save's shape (docs/cad/MOUNT-TAKEUP/Tensioner_hole.step)",
                      "cable_anchor": "solved with this save's knob drawn in the model (docs/dryfire/parts), 0.3 mm apart at most, at the hand-broken rims",
                      "knob_screw": "the solve's plain D10 x 12 shoulder and M8 thread core; undercuts not in the model", "rear_holder": "solved on this save's shape (docs/cad/HOLDER-PINHOLE/RearLimbHolder_new.step)"}[r["part"]]}
    left = []
    for k, v in q.items():
        off = [p for p in v["parts"] if F[p["cad"]]["sha256"] != p["sha256"]]
        if off:
            why = next((w for s, w in SAME.items() if k.startswith(s)), None)
            if why is None:
                left.append(k)
                continue
            for p in off:
                p["sha256"] = F[p["cad"]]["sha256"]
            v["basis"] = why
    g["note"] = re.sub(r"as read 2026-12-\d\d", "as read 2026-12-27", g["note"])
    GEOM.write_text(json.dumps(g, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(len(t["rows"]), "rows; still on an older save:", left)
    for r in new:
        print(r["id"], r["k"], r.get("offset"), r["allowable"])


if __name__ == "__main__":
    main()
