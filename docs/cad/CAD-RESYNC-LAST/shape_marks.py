"""CAD-RESYNC-LAST: field_shapes.json on mesh set px2_2026-12-25. The cam rows are confirmed (solved on the saved shape); every field
whose part changed since its solve gets the page's quiet "older shape" marker, with what changed. The effort rows, not these
pictures, carry the renewed numbers.

    python docs/cad/CAD-RESYNC-LAST/shape_marks.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from tools.fe import field_shape as F  # noqa: E402

SET = "px2_2026-12-25"
WHY = {
    "LimbClamp": ("bore end chamfer and slot 0.1 mm further from the axle (DRYFIRE-GAINS, 12-23); renewed values in the Effort rows", "next clamp solve"),
    "MirrorLimbClamp": ("bore end chamfer and slot 0.1 mm further from the axle (DRYFIRE-GAINS, 12-23); renewed values in the Effort rows", "next clamp solve"),
    "CableKnob": ("thicker lip since 12-23 (DRYFIRE-GAINS); renewed values in the Effort rows", "CAD-RESYNC-MOUNT"),
    "RearLimbHolder": ("inner corner enlarged 12-23 (DRYFIRE-GAINS); u 0.83 in a dry fire on the new shape (docs/dryfire/settle/parts.md)", "next holder solve"),
    "Sear": ("nose corner R1.5 and axle lugs R2.2 since 12-24 (SEAR-ROUNDS-CAD); renewed values in the Effort rows", "next latched sear solve"),
    "Tensioner": ("0.009 % volume change on 12-23, away from the slot", "CAD-RESYNC-MOUNT"),
    "TriggerLeft": ("safety pocket deepened 12-24 (SAFE-POCKET-CAD), away from the cheek", "next trigger solve"),
}

if __name__ == "__main__":
    got, shown, new = F.rows(), {}, []
    for e, part in F.targets():
        name = part.split("#")[0].replace("_Lower", "").replace("Clamp1", "Clamp")
        if name in ("LeftCam", "MirrorLeftCam"):
            new.append(F.make_row(e, part, mesh_set=SET, note="solved on docs/cad/CAM-FLOW-CAD/LeftCam_cf1.step, the saved part's shape"))
            continue
        r = got[(part, e["load_case"])]
        shown.setdefault(part, F.fingerprint(part, SET))
        d = F.difference(r["shape"], shown[part])
        if d > F.TOL:
            note, until = WHY[name]
            new.append(dict(r, older={"note": note, "until": until}))
            print(f"{part} / {e['load_case']}: older shape, {100 * d:.3f} %")
    F.write(new)
    bad = F.check()
    print("\n".join(bad) or f"{len(F.rows())} fields: every shape is the part shown, or marked older")
