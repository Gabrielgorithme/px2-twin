"""CAD-RESYNC-TRIM: the middle plate's latched stress picture on the trimmed plate (plate_solve.py, two densities, round holes), both plates.

  register   manifest.d/FE-HANDLE.json: the new solve in place of 55f96d3ee3620c4a; its two masked spots go (they were the old picture's faceted mesh; this solve converges);
             docs/fe/handle/fe_handle_results.json: the field's study and its quoted value, the old record kept under superseded_12_20
  shapes     data/fe_fields/field_shapes.json: the two rows, checked against the accepted CAD volume
    python docs/cad/CAD-RESYNC-TRIM/fields.py register ; python -m tools.fe.twin export... ; fields.py shapes"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(REPO))
from tools import fe  # noqa: E402
from tools.fe import field_shape as F  # noqa: E402

PART, OLD, STUDY, STEP = "SliderBody_MidPlate2#1", "55f96d3ee3620c4a", "midplate2_latched_517_mu030", "docs/fe/inputs/SliderBody_MidPlate2_frameB_2027-01-01.step"
MAN, RES = REPO / "data/fe_fields/manifest.d/FE-HANDLE.json", REPO / "docs/fe/handle/fe_handle_results.json"


def register():
    S = json.loads((HERE / "plate_solve.json").read_text(encoding="utf-8"))["solve"]
    r = fe.load(S["key"])
    assert S["converged"] and abs(S["change_pct"]) < 5
    d = json.loads(MAN.read_text(encoding="utf-8"))
    e = next(e for e in d["entries"] if e["part"] == PART)
    assert e["fe_key"] in (OLD, S["key"])
    e["fe_key"] = S["key"]
    e["load"] = e["load"].replace("held at the four M4 handle-stack bolts", "held at the two M4 handle bolts that are there")
    e["source"] = f"FE-HANDLE's latched case (docs/fe/handle/fe_handle.py) on the plate as saved 2027-01-01 (PLATE-TRIM-CAD), round holes, two densities: docs/cad/CAD-RESYNC-TRIM/plate_solve.py; was {OLD} on the untrimmed plate"
    e.pop("not_converged", None)
    MAN.write_text(json.dumps(d, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    q = json.loads(RES.read_text(encoding="utf-8"))
    was = q["solves"][STUDY]
    if was["key"] == OLD:
        new = {k: v for k, v in S.items() if k not in ("label", "step_sha256")} | {"mesh_set": None, "source": e["source"], "superseded_12_20": was}
        q["solves"][STUDY] = new
        q["not_converged"].pop(STUDY)
        q["quoted"][STUDY] |= {"study": STUDY, "key": S["key"], "vm_MPa": S["peak_vm_MPa"], "at_B": S["peak_at_B"], "u": round(S["peak_vm_MPa"] / 460.0, 4), "converged": True, "change_pct": S["change_pct"]}
        RES.write_text(json.dumps(q, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    print(r["key"], S["peak_vm_MPa"], S["change_pct"], S["where"])


def shapes():
    mine = [(e, p) for e, p in F.targets() if p.split("#")[0] == "SliderBody_MidPlate2"]
    F.write([F.make_row(e, p, step=STEP) for e, p in mine])
    print("\n".join(F.check()) or f"{len(F.rows())} fields: every shape is the part shown")


if __name__ == "__main__":
    globals()[sys.argv[1]]()
