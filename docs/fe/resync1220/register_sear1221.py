"""CAD-RESYNC-1220: re-register FE-TRIG.json's Sear#1 field on SEAR-EDGE's stage C solve (SEAR-EDGE's note for this
task, docs/handoffs/SEAR-EDGE.md "Note for CAD-RESYNC-1220").

- fe_key f059a61ad6cdfcdf (FE-SEAR-1219, sharp 12-20 Sear) -> 79b21b56fb5a4a75 (SEAR-EDGE stage C, h 0.05, the rounded
  12-21 Sear, docs/fe/sear_edge/latched.py / latched.json), same latch row and load case, so the scaling block stays;
- the 22 not_converged spheres are removed: SEAR-EDGE's three-density check converges every one of them (largest
  B -> C change 1.20 %, latched.json "spots", all "converged": true);
- source / material text says which solve and which CAD.

Idempotent; writes LF. Run: python docs/fe/resync1220/register_sear1221.py
"""
from __future__ import annotations

import json
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
MAN = REPO / "data" / "fe_fields" / "manifest.d" / "FE-TRIG.json"
LAT = REPO / "docs" / "fe" / "sear_edge" / "latched.json"
OLD, NEW = "f059a61ad6cdfcdf", "79b21b56fb5a4a75"


def main() -> dict:
    lat = json.loads(LAT.read_text(encoding="utf-8"))
    c = lat["stages"]["C"]
    assert c["key"] == NEW, c["key"]
    assert lat["latch_row"] == "l2cad_v-0.52_c2.8_s-10.1_d600_mu030_rest-0.95", lat["latch_row"]
    assert len(lat["spots"]) == 22 and all(s["converged"] for s in lat["spots"])
    assert max(abs(s["change_B_to_C_pct"]) for s in lat["spots"]) < 5.0

    man = json.loads(MAN.read_text(encoding="utf-8"))
    es = [e for e in man["entries"] if e["part"] == "Sear#1"]
    assert len(es) == 1
    e = es[0]
    assert e["fe_key"] in (OLD, NEW), e["fe_key"]
    assert e["scaling"]["ref_load_N"] == 1040.5    # same latch row: the scaling reference stays
    n_nc = len(e.get("not_converged") or [])
    e["fe_key"] = NEW
    e.pop("not_converged", None)
    e["material"] = ("7075-T6 (the id keeps FE-TRIG's name '_4140' so the p2_pick variant on px2_2026-12-14 still pairs "
                     "with it; this field is the 7075-T6 rounded sear of Gabriel's 12-21 CAD, SEAR-EDGE)")
    e["source"] = ("SEAR-EDGE stage C (h 0.05, 608 428 nodes) on the rounded 12-21 CAD STEP (docs/fe/sear_edge/latched.py, "
                   "docs/fe/inputs/Sear_2026-12-21.step), CalculiX C3D10 via tools/fe on Winder, three densities, every "
                   "one of FE-SEAR-1219's 22 spots converged (largest h 0.1 -> 0.05 change 1.20 %); re-registered by "
                   "CAD-RESYNC-1220 (old key f059a61ad6cdfcdf, FE-SEAR-1219 sharp 12-20 Sear)")
    # the converged roller-axle bore peak (275.0 MPa, -0.04 % B -> C) lies 0.515 mm from the nearest vertex of the
    # twin's coarse Sear GLB (3682 vertices; FE element at the peak 0.065 mm): plain vertex sampling read 238.4 MPa
    # (-13.3 %, check 1 failed). main's conservative opt-in (FE-CAM; the trigger halves in this file use it) carries the
    # FE peak onto that one vertex, never lowering a value, recorded in check.peak_projected_to_vertex.
    e["peak_to_nearest_vertex"] = True
    e["peak_projection_note"] = (
        "Converged roller-axle bore peak (275.0 MPa, SEAR-EDGE stage C, -0.04 % from h 0.1 to 0.05) lies 0.515 mm "
        "from the nearest vertex of the twin's Sear GLB (3682 vertices; FE element 0.065 mm at the peak); vertex "
        "sampling read 238.4 MPa (-13.3 %). main's opt-in peak_to_nearest_vertex (FE-CAM) carries the FE peak onto "
        "that nearest vertex (conservative, check.peak_projected_to_vertex). CAD-RESYNC-1220.")
    MAN.write_text(json.dumps(man, indent=1, ensure_ascii=True) + "\n", encoding="utf-8", newline="\n")
    out = {"old_fe_key": OLD, "fe_key": NEW, "not_converged_removed": n_nc, "peak_vm_MPa": round(c["peak_vm_MPa"], 1)}
    print(json.dumps(out))
    return out


if __name__ == "__main__":
    main()
