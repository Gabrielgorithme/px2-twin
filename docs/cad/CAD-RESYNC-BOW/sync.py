"""CAD-RESYNC-BOW: the registry's new parts and the accepts of the whole-bow read of 12-29. No SolidWorks.

    python docs/cad/CAD-RESYNC-BOW/sync.py registry | accept      (in this order, once each)

WHY names, for every part the guard refuses, the finished task that judged the change. accept stops if a refused part is not named.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from tools import cad_sync as cs  # noqa: E402

TASK, REC = "CAD-RESYNC-BOW", ROOT / "data/cad_sync/pending/2026-12-29_resyncbow.json"
NOISE = "place only, under 0.01 mm: the saved mates' rounding"
WHY = {
    'BOW-EDITS-CAD': ['LimbClamp', 'LimbClamp@Lower', 'MirrorLimbClamp', 'MirrorLimbClamp1@Lower', 'ExtLimbClamp', 'MirrorExtLimbClamp', 'LimbClampSpacer', 'MirrorLimbClampSpacer', 'M4x14', '6X25', 'Mirror6X25', 'PlateArm', 'PlateArm_ M', '3x31.4 Dowel', '3x33 Dowel', '5x33 Dowel', 'SafetyBolt', 'Magnet 10x3x2 N52'],
    'SMALL-EDITS-CAD': ['3x27 Dowel', 'Magnet 6x2 N52', 'ArmSpacer', 'BoltHoldArm', 'EccentricBush', '2x10 Dowel', 'SliderBody_MidPlateV2', 'MirrorSliderBody_MidPlateV2'],
    'OTHER-EDGES-CAD': ['TriggerLeft', 'TriggerRight'],
    'POSTS-SCREWS-CAD': ['TopCylLimbRetainer', 'BottomCylLimbRetainer', 'FrontLimbHolder', 'LimbCushion', 'RiserLeft', 'RiserRight', 'BoltHoldBracket', 'BoltHoldSpring', 'PlateMidarmV2', 'PlateMidarmV2_M', 'M4x10', 'M3x10', 'M3x6 Countersunk', '5x13.5 Dowel', 'SliderBody_OutPlateV2', 'MirrorSliderBody_OutPlateV2'],
    'CARRIAGE-TAPE-CAD, CARRIAGE-TOOTH-CAD': ['PlateSliderV3', 'PlateSliderV3_M', 'SliderSpacer', 'IgliCoating'],
    'TENSIONER-CHAMFER-CAD': ['Tensioner'],
    NOISE: ['10x12 Dowel', 'CableKnob', 'RearLimbHolder', 'M8 Nut', 'M8 Washer', 'M8x12 Shoulder'],
    'CARRIAGE-TAPE-CAD': ['3x7.5 Dowel'],
    'HANDLE-LOOK-CAD': ['HandleBowPiece', 'HandleLever', 'M6x18'],
}


def names():
    return {p: t for t, s in WHY.items() for p in s}


def registry():
    d = cs.read_json(cs.REGISTRY)
    p, n = d["parts"], d["no_sim_use"]
    p["3x31.4 Dowel"] = {"group": "lever pivot pin (BOW-EDITS-CAD: its own pin in closed holes; the 3x33 Dowel is the front carriage pin only)",
                         "used_by": ["TWIN-12 lever pivot pin row (lever_pivot_pin_bending_dowel)"], "drift_keys": [], "probes": ["cylinders", "position"],
                         "recipe": {"kind": "needs a task", "todo": "re-run the lever pivot pin row (TWIN-12, BODY-PINS)"}}
    p["3x33 Dowel"]["group"] = "front carriage pin"
    p["3x33 Dowel"]["used_by"][0] = "carriage_statics pins"
    p["FrontLimbHolder"]["also"].append("5x13.5 Dowel")
    p["FrontLimbHolder"]["group"] = p["FrontLimbHolder"]["group"].replace("LimbCushion:", "LimbCushion, and the 5x13.5 pins the lower posts stand on:")
    n["parts"] = sorted({*n["parts"], "M3x10", "M3x6 Countersunk", "M4x10", "M6x18", "Magnet 10x3x2 N52", "Magnet 6x2 N52"})
    n["notes"]["M3x10, M3x6 Countersunk, M4x10, M6x18"] = "standard screws of 12-28 and 12-29 (POSTS-SCREWS-CAD, HANDLE-LOOK-CAD): no sizing row (CAD-RESYNC-BOW)"
    n["notes"]["Magnet 10x3x2 N52, Magnet 6x2 N52"] = "lever and safety magnets (LEVER-MAGNET, MAGNET-DISC): their pull is in those studies, no sim reads the CAD part (CAD-RESYNC-BOW)"
    cs.write_json(cs.REGISTRY, d)
    rec = cs.read_json(REC)
    print("in neither list:", cs.coverage(cs.load_registry(), rec["parts"])["missing"])


def accept():
    ref, reg, rec, w = cs.load_reference(), cs.load_registry(), cs.read_json(REC), names()
    F = [f for f in cs.guard(rec["parts"], ref, reg)["findings"] if f["refuse"]]
    miss = sorted({f["part"] for f in F} - set(w))
    assert not miss, miss
    by = {}
    for f in F:
        by.setdefault(w[f["part"]], set()).add(f["part"])
    changed = {k for k in {*rec["parts"], *ref["parts"]} if (rec["parts"].get(k) or {}).get("instances") != (ref["parts"].get(k) or {}).get("instances")
               or (rec["parts"].get(k) or {}).get("mass_g") != (ref["parts"].get(k) or {}).get("mass_g")}
    for t, s in by.items():
        print(t, "->", cs.accept_parts(ref, rec, sorted(s), f"{TASK} (judged by {t})" if t != NOISE else f"{TASK} ({NOISE})", reg))
    rest = sorted(k for k in changed if (ref["parts"].get(k) or {}).get("instances") != (rec["parts"].get(k) or {}).get("instances") or k not in ref["parts"] or k not in rec["parts"])
    print("cosmetic, inside the guard's limits, taken with the read:", cs.accept_parts(ref, rec, rest, f"{TASK} (guard passed)", reg))
    cs.write_json(cs.REFERENCE, ref)
    g = cs.guard(rec["parts"], ref, reg)
    print(g["verdict"], [f["message"] for f in g["findings"]][:5], "| parts", len(ref["parts"]), len(rec["parts"]))
    assert g["verdict"] == "PASS" and set(ref["parts"]) == set(rec["parts"])
    print(cs.close_pending(REC.with_name(REC.stem + ".pending.json"), TASK))
    cs.write_json(cs.RECORDS / REC.name, rec)


if __name__ == "__main__":
    {"registry": registry, "accept": accept}[sys.argv[1]]()
