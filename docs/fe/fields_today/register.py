"""FIELDS-TODAY: writes data/fe_fields/manifest.d/FIELDS-TODAY.json from results.json: each entry is the one it replaces (loads, limits,
scaling, masks), with today's solve. Then: python -m tools.fe export-all, python -m tools.fe.field_shape confirm, python -m tools.fe.mesh_edges.
    python -m docs.fe.fields_today.register
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from docs.fe.trig_field import register as TR  # noqa: E402

D = ROOT / "data/fe_fields/manifest.d"
R = json.loads(Path(__file__).with_name("results.json").read_text(encoding="utf-8"))
RUN = "docs/fe/fields_today/solve.py"
HOLDER = {"latched_E40": ("latched_E40", "latched_E40_r5"), "shot_154gr_E40": ("shot_154gr_E40", "shot_154gr_E40_r5"),
          "dry_fire_EA300_E40": ("dry_5050", "dry_fire_5050N_r5")}
SEAR, TRIG = "latched_600N_mu030_saved_1224", "latched_600N_mu030_saved_1224"


def old(name, part, case):
    es = json.loads((D / f"{name}.json").read_text(encoding="utf-8"))["entries"]
    return json.loads(json.dumps(next(e for e in es if (e["part"], e["load_case"]) == (part, case))))


def holder(side, case):
    state, new = HOLDER[case]
    r, e = R["holder"][f"{side}_{state}"], old("FE-RISER", f"RearLimbHolder#{side}", case)
    assert r["converged"] and abs(r["change_pct"]) < 5 and r["eq_ok"], r
    e.update(fe_key=r["key"], load_case=new,
             source=f"FIELDS-TODAY ({RUN}): FE-RISER's model on the holder saved 12-23 (outer round R5); peak {r['peak_vm']:.1f} MPa, {r['change_pct']:+.1f} % between two densities")
    # the same held-face corner at the slot's other end (the holder is symmetric about z 23.4); the old mesh was too coarse to show it
    up = e["not_converged"][0]
    e["not_converged"].append(dict(up, where=up["where"].replace("slot top", "slot bottom"), at_B=[*up["at_B"][:2], round(46.8 - up["at_B"][2], 2)],
                                   note="the same edge of the face held bonded to a rigid riser, at the other end of the slot: 370 to 391 MPa at the settled dry fire on "
                                        "either mesh, 270 to 319 MPa in the old solves; a boundary artefact of the model, not judged"))
    if state == "dry_5050":
        limbs = "left" if side == 1 else "right"
        e["load"] = (f"one dry fire at the settled load (cable 5050 N, limb end {r['clamp_N_cam']:.0f} N per cam; ledger #28, DRYFIRE-SETTLE): rear reaction {r['rear_N']:.1f} N "
                     f"per limb on each flat (n 2.5, the brace pair) and butt push {r['axial_N']:.1f} N per limb on the butt face (s -58), both {limbs} limbs")
        e["scaling"]["ref_load_N"] = r["clamp_N_cam"]
    for b in e["scaling"].get("basis", []):
        b["fe_key"] = R["holder"][f"{side}_{'latched_E40' if b['ref_weight'] == 0 else 'shot_154gr_E40'}"]["key"]
    return e


def sear():
    a, c, e = R["sear"]["A"], R["sear"]["B"], old("FE-TRIG", "Sear#1", "L2_latched_600N_mu030_4140")
    ch = max(abs(q["vm_MPa"] / p["vm_MPa"] - 1) for p, q in zip(a["spots"], c["spots"]) if q["vm_MPa"] > 200)
    assert ch < 0.05, ch
    e.update(fe_key=c["key"], load_case=SEAR, material="7075-T6",
             source=f"FIELDS-TODAY ({RUN}): SEAR-EDGE's model on the sear saved 12-23/12-24 (nose corner R1.5, axle lugs R2.2), h 0.1; peak {c['peak_vm_MPa']:.1f} MPa; every spot "
                    f"over 200 MPa within {100 * ch:.1f} % from h 0.2 to 0.1",
             peak_to_nearest_vertex="bore_wall",
             peak_projection_note="The peak is halfway along the nose-dowel hole's wall, where the twin's sear has vertices only at the two rims (246 MPa there): it is carried to "
                                  "the nearest rim vertex, 0.63 mm away (never lowers a value).")
    return e


def trigger():
    a, b = (R["trigger"][f"today_trigger_h{h}"]["parts"]["TriggerLeft"]["peak"]["vm_MPa"] for h in (140, 70))
    e = old("TRIGGER-FIELD", "TriggerLeft#1", TR.CASE)
    rot, move = TR.placement("TriggerLeft")
    e.update(fe_key=R["trigger"]["today_trigger_h70"]["key"], load_case=TRIG, rotate_B=rot, translate_B=move,
             source=f"FIELDS-TODAY ({RUN}): TRIGGER-FIELD's model on the left half saved 12-23/12-24 (round safety pocket R2.15); peak {b} MPa, {100 * (b / a - 1):+.1f} % between two densities")
    return e


def main():
    why = "solved on an older shape of the part; replaced by the entry below (FIELDS-TODAY, 12-25)"
    gone = [(f"RearLimbHolder#{s}", c) for c in HOLDER for s in (1, 2)] + [("Sear#1", "L2_latched_600N_mu030_4140"), ("TriggerLeft#1", TR.CASE)]
    out = {"supersedes": [{"part": p, "load_case": c, "why": why} for p, c in gone],
           "entries": [holder(s, c) for c in HOLDER for s in (1, 2)] + [sear(), trigger()]}
    (D / "FIELDS-TODAY.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
