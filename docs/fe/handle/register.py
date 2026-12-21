"""FE-HANDLE step 3: write data/fe_fields/manifest.d/FE-HANDLE.json from fe_handle_results.json, then export-all.

    python -m docs.fe.handle.register
No solving: export-all maps the cached Winder results onto the twin (idempotent).
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))

from px2_twin.core.allowables import SY_7075_MPA  # noqa: E402
from tools.fe import twin  # noqa: E402

HERE = Path(__file__).resolve().parent
RES = json.loads((HERE / "fe_handle_results.json").read_text(encoding="utf-8"))
MAN = REPO / "data" / "fe_fields" / "manifest.d" / "FE-HANDLE.json"
ALLOW = 276.0
NL = chr(10)
ALLOW_NAME = "6061-T6 Sy 276 MPa (BOM data/cad_exports/2026-12-07_p2, CAD assignment)"   # ArmSpacer
ALLOW_MP2 = SY_7075_MPA
ALLOW_NAME_MP2 = "7075-T6 Sy 460 MPa (CAD Plate (SS), Gabriel 12-14)"   # both MidPlate2


MP2_VIEW = dict(
    peak_to_nearest_vertex="fe_node",
    peak_note=("the FE peak sits inside the 3 mm plate just below a face (bore wall); its nearest twin vertex is an FE "
               "node within one element and reads lower: the FE peak is carried onto it (never lowers a value)"),
    display_mesh=False,
    display_mesh_note="drawn on the twin vertices, as FE-COCK's plates (FE-COCK decision 12: FE-TEX self-test budget)")


def entries() -> list[dict]:
    S = RES["solves"]
    L = RES["loads"]
    arm = S["armspacer_hand_peak_e40_body"]
    lat = S["midplate2_latched_517_mu030"]
    cok = S["midplate2_rear_stop_e40"]
    lp = L["latch_517_mu030"]
    hp = L["cocking"]["hand_peak_E40"]
    rs = L["cocking"]["rear_stop_E40"]
    nc = RES.get("not_converged", {})
    return [
        dict(part="ArmSpacer#1", fe_key=arm["key"], body=0, load_case="hand_peak_E40_cock", case_group="latched",
             load=(f"hand force {hp['hand_N']:.1f} N on the top face (fingers pulling the lever), both end faces "
                   "clamped to the lever plates; carriage_statics p2_pick hand peak, E35 x 40/35"),
             allowable_MPa=ALLOW, allowable_name=ALLOW_NAME,
             source="FE-HANDLE (docs/fe/handle/fe_handle.py), armspacer_hand_peak_e40_body",
             scaling=dict(mode="linear", channel="hand_N", ref_load_N=hp["hand_N"],
                          ref_source="carriage_statics p2_pick hand peak, E35 x 40/35 (FE-COCK loads)",
                          ratio_check=None, valid_u_max=1.0,
                          note="the hand force is the only load on the spacer"),
             not_converged=nc.get("armspacer_hand_peak_e40_body", []), display_mesh=False,
             display_mesh_note="drawn on the twin vertices, as FE-COCK's plates (FE-TEX self-test budget)"),
        dict(part="SliderBody_MidPlate2#1", mirror_parts=["SliderBody_MidPlate2#2"], fe_key=lat["key"], body=0,
             load_case="latched_517_mu030", case_group="latched",
             load=(f"latched at the nut, 517 N mu 0.30 (TRIG-FIX): nut pin {lp['nut_pin_N']:.0f} N, sear pin "
                   f"{lp['sear_pin_N']:.0f} N, trigger pivot {lp['trig_pin_N']:.0f} N, x 0.5 per side (bound: "
                   "MidPlate2 alone takes its side; thickness share 1/3 = 0.667 x these values); held at the four "
                   "M4 handle-stack bolts"),
             allowable_MPa=ALLOW_MP2, allowable_name=ALLOW_NAME_MP2,
             source="FE-HANDLE (docs/fe/handle/fe_handle.py), midplate2_latched_517_mu030",
             scaling=dict(mode="linear", channel="nut_string_N", ref_load_N=lp["F_N"],
                          ref_source="TRIG-FIX latch 517 N mu 0.30 (docs/fe/trig/loads.py CASES)",
                          ratio_check=dict(other_channel="N_ns_N", ref_ratio=lp["N_ns_N"] / lp["F_N"], tol=0.15),
                          valid_u_max=1.0,
                          note="pin forces scale with the string force while N_ns/F stays at the mu 0.30 latch"),
             not_converged=nc.get("midplate2_latched_517_mu030", []), **MP2_VIEW),
    ]


def _nc(where, s, radius, note, at=None):
    at = at or s["peak_at_B"]
    return dict(where=where, source_study=s["name"], at_B=at, radius_mm=radius,
                values_MPa=[dict(vm=p.get("vm"), at=p.get("at"), nodes=p.get("nodes")) for p in s["peaks_by_pass"]],
                note=note)


def finalize() -> None:
    """Mirror check, not_converged regions and the quoted (converged) peaks, written into fe_handle_results.json."""
    import numpy as np
    from scipy.spatial import cKDTree
    S = RES["solves"]
    a, b = twin.part_mesh("SliderBody_MidPlate2#1"), twin.part_mesh("SliderBody_MidPlate2#2")
    va = np.asarray(a.vertices).copy()
    va[:, 1] *= -1
    vb = np.asarray(b.vertices)
    RES["mirror_checks"] = {"midplate2": dict(
        strategy="single_solve_mirror_y", vol_1=round(float(a.volume), 3), vol_2=round(float(b.volume), 3),
        hausdorff_mm=round(float(max(cKDTree(vb).query(va)[0].max(), cKDTree(va).query(vb)[0].max())), 6))}
    clamp = S["armspacer_hand_peak_e40"]
    patch = S["armspacer_hand_peak_e40_mid"]
    nc = {"armspacer_hand_peak_e40_body": [
        _nc("ArmSpacer clamped end-face edge (fixed support at y -4.5, a support singularity)", clamp, 1.5,
            f"{clamp['change_pct']:+.1f} % between densities; not a stress"),
        _nc("ArmSpacer clamped end-face edge, other end (y +4.5), same support singularity", clamp, 1.5,
            "mirror of the y -4.5 region", at=[clamp["peak_at_B"][0], -clamp["peak_at_B"][1], clamp["peak_at_B"][2]]),
        _nc("ArmSpacer top face, edge of the hand-load patch (uniform traction ends at the face edge: singular)",
            patch, 1.5, f"{patch['change_pct']:+.1f} % between densities; not a stress")]}
    quoted = {}
    for field, ref in (("armspacer_hand_peak_e40_body", "armspacer_hand_peak_e40_body"),
                       ("midplate2_latched_517_mu030", "midplate2_latched_517_mu030_step"),
                       ("midplate2_rear_stop_e40", "midplate2_rear_stop_e40_step")):
        f, r = S[field], S.get(ref)
        if r is None:   # STEP reference not solved: nothing quoted (the test then fails, as it should)
            quoted[field] = None
            continue
        al, nm = (ALLOW_MP2, ALLOW_NAME_MP2) if field.startswith("midplate2") else (ALLOW, ALLOW_NAME)
        quoted[field] = dict(study=ref, key=r["key"], vm_MPa=r["peak_vm_MPa"], at_B=r["peak_at_B"],
                             u=round(r["peak_vm_MPa"] / al, 4), converged=r["converged"], change_pct=r["change_pct"],
                             allowable_name=nm)
        if field.startswith("midplate2") and not f["converged"]:
            bc = [-185.988, 9.0, 16.0] if "latched" in field else [-229.888, 9.0, 6.0]
            nc[field] = [_nc(f"MidPlate2 {'nut-pin' if 'latched' in field else 'lever-pivot'} bore wall, the twin's "
                             f"13-gon facets ({field}): whole bore masked", f, 2.3, at=bc, note=
                             f"masked on the twin field only: the faceted bore does not converge ({f['change_pct']:+.1f} %, "
                             f"peak at {f['peak_at_B']}); the STEP solve {ref} ({r['key']}, round bores) gives {r['peak_vm_MPa']:.1f} MPa "
                             f"({r['change_pct']:+.2f} %, at {r['peak_at_B']})")]
    RES["not_converged"] = nc
    RES["quoted"] = quoted
    (HERE / "fe_handle_results.json").write_text(json.dumps(RES, indent=1) + NL, encoding="utf-8", newline=NL)


def main() -> dict:
    finalize()
    MAN.write_text(json.dumps({"entries": entries()}, indent=1) + "\n", encoding="utf-8", newline="\n")
    if "--force" in sys.argv:   # re-map only FE-HANDLE's entries (a scratch manifest holding just them)
        tmp = REPO / "scratch" / "fe_handle_manifest" / "manifest.json"
        tmp.parent.mkdir(parents=True, exist_ok=True)
        tmp.write_text(MAN.read_text(encoding="utf-8"), encoding="utf-8", newline=NL)
        twin.export_all(manifest_path=tmp, force=True, quiet=False)
    r = twin.export_all(quiet=False)
    print("exported", len(r["exported"]), "skipped", len(r.get("skipped", [])))
    return r


if __name__ == "__main__":
    main()
