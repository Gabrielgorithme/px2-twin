"""CAD-RESYNC-MOUNT: the twin's stress pictures of the Tensioner, the two cable knobs and the two rear limb holders on the shapes in his CAD.

    python docs/cad/CAD-RESYNC-MOUNT/fields.py entries      -> data/fe_fields/manifest.d/CAD-RESYNC-MOUNT.json (the older entries stay in their files, superseded)
    python docs/cad/CAD-RESYNC-MOUNT/fields.py shapes       -> field_shapes.json: solved shape confirmed, or marked older with the task that ends it (after export-all)
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(REPO))
from tools.fe import field_shape as F  # noqa: E402
from tools.fe.case import settings  # noqa: E402
from tools.fe.twin import manifest_entries  # noqa: E402

TASK, SET = "CAD-RESYNC-MOUNT", "px2_2026-12-27"
MAN = REPO / f"data/fe_fields/manifest.d/{TASK}.json"
J = lambda n: json.loads((HERE / n).read_text(encoding="utf-8"))  # noqa: E731
SY, FAT = (460.0, "7075-T6 Sy 460 MPa (rows.json)"), (338.0, "7075-T6 fatigue 338 MPa, 25 000 cycles (px2_twin/core/allowables.py)")
WHY = "solved on the part before the edits of 12-26 and 12-27; replaced by the entry below (CAD-RESYNC-MOUNT)"
OLDER = {"RiserLeft": ("holes for the 10 mm pin of the rear limb holder since 12-27 (1.5 % of the metal); u 0.48 at them in a dry fire (docs/dryfire/holder_pinhole)", "RISER-FLAT"),
         "RiserRight": ("holes for the 10 mm pin of the rear limb holder since 12-27 (1.5 % of the metal); u 0.48 at them in a dry fire (docs/dryfire/holder_pinhole)", "RISER-FLAT")}


# the metal round the knob's hole, where the arm alone has no screw
JOINT = [{"where": f"knob joint ({i} of 3), {'+' if s > 0 else '-'}y side", "at_B": [-189.5, (38.55 if s > 0 else -38.65), z], "radius_mm": 12.0} for i, z in enumerate((9.0, 14.0, 19.0), 1) for s in (1, -1)]


# In the contact solve the knob starts pushed along the cable's pull against its screw (0.076 mm on its nodes); in his CAD it sits centred. Same shape: the picture is moved back.
KNOB = [round(-0.075 * c, 4) for c in (0.75328863, 0.65769008)]


def entries():
    m, h, t = J("mount_solve.json"), J("holder_import.json")["states"], json.loads((REPO / "docs/dryfire/parts/takeup.json").read_text(encoding="utf-8"))["sub"]["hole_small"]
    out, sup = [], [{"part": e["part"] if p == e["part"] else p, "load_case": e["load_case"], "why": WHY} for e, p in F.targets()
                    if p.split("#")[0] in ("Tensioner", "CableKnob", "RearLimbHolder") and f"_{'m8'}" not in e["load_case"] and "_slip" not in e["load_case"]]
    if MAN.exists():
        sup = json.loads(MAN.read_text(encoding="utf-8"))["supersedes"]
    fine = t["pocket"]["h 0.12"][0]
    joint = "shoulder screw D10 x 12 M8 clamped at 9.2 kN, friction 0.35 (assumed)"
    cases = {"shot": ("shot_190gr_1416N_m8", "shot_peak", "cable 1416 N, direction [0.753, 0.658], the design shot (190 gr, limb E 37)", FAT),
             "latched": ("latched_580N_m8", "latched", "cable 580 N, direction [0.904, 0.427], bow latched", FAT),
             "dry": ("dry_fire_5050N_m8", "dry_fire", "cable 5050 N, direction [0.753, 0.658], one dry fire (rule 28)", SY)}
    dry_src = f"MOUNT-TAKEUP's contact solve of arm, knob and screw on his part of 12-26 (plain hole; same solid as the saved CAD), docs/dryfire/parts/takeup.json hole_small; one density."
    note = "Contact and a clamped screw: solved at 5050 N only. The screw's own steady squeeze does not fade with the cable, so low loads read low at the joint."
    for n, (lc, group, load, (al, name)) in cases.items():
        spots = m[n]["max_vm_MPa"]
        e = {"part": "Tensioner#1", "sym_y": -0.05, "body": 0, "fe_key": m[n]["key"], "load_case": lc, "case_group": group, "allowable_MPa": al, "allowable_name": name, "load": load}
        src = f"the arm alone, linear, on his part of 12-26, docs/cad/{TASK}/mount_solve.py {n}; one density"
        if n == "dry":
            src += f". Pocket corner {spots['pocket corner']:.0f} MPa here, {m['contact']['max_vm_MPa']['pocket corner']:.0f} in the contact solve and {fine:.0f} on a finer mesh, which is the one judged (u {fine / 460:.2f})"
        e.update(source=src, load=f"{load}; solved on the arm alone",
                 scaling={"mode": "linear", "channel": "Ts_N", "ref_load_N": m[n]["Ts_N"], "ref_source": f"docs/cad/{TASK}/mount_solve.json", "ratio_check": None, "valid_u_max": 1.0,
                          "note": "linear elastic, away from the knob joint"},
                 not_converged=[{**q, "note": "the arm alone: the screw's steady squeeze round the hole is not in this solve; judged in docs/dryfire/parts/knob_edge.json (25 000 shots, u 0.44)"} for q in JOINT]
                 + [{"where": f"edge of the held face, {s}y side", "at_B": [-229.6, y, 23.0], "radius_mm": 2.0, "note": "the model holds the arm's root rigidly at the handle: a mark of the hold, not a stress of the part"}
                    for s, y in (("+", 10.5), ("-", -10.6))])
        e.update(display_mesh=False, display_mesh_note="Half model (cut at y -0.05): no display mesh; the twin-vertex field is drawn on both halves, as for the fields it replaces.", peak_to_nearest_vertex="bore_wall")      # the peak is on the corner's wall, 0.22 mm from the page's nearest point: that point shows it
        out.append(e)
        k = {"fe_key": m["contact"]["key"], "body": 1, "load_case": lc, "case_group": group, "allowable_MPa": SY[0], "allowable_name": SY[1],
             "load": f"{cases['dry'][2]}; {joint}" + ("" if n == "dry" else f". Shown here for {load.split(',')[0]}: scaled down from it, approximate"),
             "source": dry_src + " Knob with the smallest groove floor, D15.0; the larger ones read lower.", "scaling": {"mode": "none", "channel": "Ts_N", "ref_load_N": 5050.0, "ref_source": "docs/dryfire/settle", "valid_u_max": 1.0, "note": note},
             "display_mesh": False, "display_mesh_note": "twin-vertex field, as before", "peak_to_nearest_vertex": "fe_node"}
        out += [{"part": "CableKnob#1", "translate_B": [*KNOB, 0.0], **k}, {"part": "CableKnob#2", "mirror_y": True, "mirror_y0": -0.05, "translate_B": [KNOB[0], -KNOB[1], 0.0], **k}]
    txt = {"latched": ("latched_E40_slip", "latched", "full draw on the nut: rear reaction 551.4 N per limb on each flat. Drawn with the release snap's solve, the same pull with a butt push of 804 instead of 379 N per limb: an upper estimate", "two densities"),
           "shot": ("shot_154gr_E40_slip", "shot_peak", "release snap: rear reaction 551.4 N per limb on each flat and butt push 804.0 N per limb", "two densities"),
           "dry": ("dry_fire_5050N_slip", "dry_fire", "one dry fire (cable 5050 N, limb end 3920 N per cam): rear reaction 156.7 N per limb on each flat and butt push 1960.0 N per limb", "two densities")}
    for n, (lc, group, load, dens) in txt.items():
        r = h["shot" if n == "latched" else n]
        ref = {"latched": 0.732795, "shot": 1608.0, "dry": 3920.0}[n]
        k = {"fe_key": r["fe_key"], "body": 0, "load_case": lc, "case_group": group, "load": load, "allowable_MPa": SY[0], "allowable_name": SY[1],
             "source": f"HOLDER-PINHOLE's joint that can slip, on his part of 12-27 (7075-T6, 10 x 12 pin, screws at 2.69 kN, friction 0.05 under the heads and 0.1 elsewhere, assumed): "
                       f"{r['case']}, {dens}; brought in by docs/cad/{TASK}/holder_import.py. Peak {r['peak_MPa']:.0f} MPa",
             "scaling": {"mode": "none", "channel": "limb_strain_pct" if n == "latched" else "clamp_N", "ref_load_N": ref, "note": "a joint held by friction, a pin and two clamped screws: solved at this event's loads only, the screws' squeeze stays when the limbs let go"},
             "display_mesh": False, "display_mesh_note": "twin-vertex field, as before", "peak_to_nearest_vertex": "fe_node"}
        out += [{"part": "RearLimbHolder#1", **k}, {"part": "RearLimbHolder#2", "mirror_y": True, "mirror_y0": -0.05, **k}]
    MAN.write_text(json.dumps({"supersedes": sup, "entries": out}, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(len(out), "entries,", len(sup), "superseded;", len(manifest_entries()), "in all")


def plate():
    """The inner plates' moving-load field, in place in FE-MOVE.json as before (a part and load case is registered once): plate_solve.py and plate_stations.py."""
    s = json.loads((HERE / "plate_solve.json").read_text(encoding="utf-8"))["cases"]["midplateV2_station"]
    old, cache = "f0ecc4a2415d80c9", "moving_midplate_v8"
    meta = json.loads((settings()["cache"] / cache / "meta.json").read_text(encoding="utf-8"))
    assert meta["mesh_fe_key"] == s["key"], meta["mesh_fe_key"]
    diff = (meta.get("reference_vs_ccx") or {}).get("diff_pct", float("nan"))
    path = MAN.parent / "FE-MOVE.json"
    d = json.loads(path.read_text(encoding="utf-8"))
    (e,) = [e for e in d["entries"] if e["part"] == "SliderBody_MidPlateV2#1"]
    if e["fe_key"] != s["key"]:
        assert e["fe_key"] == old
        e["fe_key"], e["scaling"]["station_cache"] = s["key"], cache
        e["load"] = e["load"].replace("on the px2_2026-12-21 plates (T-bone slot)", "on the px2_2026-12-27 plates (PLATE-CAD's web round and closed guide pockets)")
        e["scaling"]["note"] = e["scaling"]["note"].rstrip(".") + f"; plate of 12-26: station study {s['key']} ({cache}, {TASK})."
        e["source"] = (f"{TASK} re-solve on his plate of 12-26 (PLATE-CAD): docs/cad/{TASK}/plate_solve.py, study {s['key']} ({s['n_nodes']:,} nodes; {s['peak_vm_MPa']:.1f} MPa, "
                       f"one density), stations plate_stations.py ({cache}; in-house vs CalculiX {diff:+.3f} %). Before: {old} on the 12-21 plates. " + e["source"])
        e["accuracy"]["note"] += f" [plate of 12-26 ({TASK}): stations re-built on {s['key']}; the slow-slide frames were not re-run; in-house reference against CalculiX {diff:+.3f} %]"
        path.write_text(json.dumps(d, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    print(e["fe_key"], cache, s)


def shapes():
    got, new, shown = F.rows(), [], {}
    for e, part in F.targets():
        name = part.split("#")[0]
        if name.endswith("SliderBody_MidPlateV2"):
            new.append(F.make_row(e, part, mesh_set=SET, note="solved on the plate of this set (PLATE-CAD, saved 12-26)"))
            continue
        if name in ("Tensioner", "CableKnob", "RearLimbHolder"):
            new.append(F.make_row(e, part, mesh_set=SET, note={"Tensioner": "solved on docs/cad/MOUNT-TAKEUP/Tensioner_hole.step, the saved part's shape (29050.1 mm3)",
                                                               "CableKnob": "the knob of the same solve, D15.0 groove floor, on the saved part to 0.3 mm at the hand-broken rims",
                                                               "RearLimbHolder": "solved on docs/cad/HOLDER-PINHOLE/RearLimbHolder_new.step, the saved part's shape"}[name]))
            continue
        r = got[(part, e["load_case"])]
        shown.setdefault(part, F.fingerprint(part, SET))
        d = F.difference(r["shape"], shown[part])
        if d > F.TOL:
            note, until = OLDER[name]
            new.append(dict(r, older={"note": note, "until": until}))
            print(f"{part} / {e['load_case']}: older shape, {100 * d:.3f} %")
    F.write(new)
    print("\n".join(F.check()) or f"{len(F.rows())} fields: every shape is the part shown, or marked older")


if __name__ == "__main__":
    globals()[sys.argv[1]]()
