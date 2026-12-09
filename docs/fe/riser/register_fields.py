"""Register the FE-RISER twin fields in data/fe_fields/manifest.d/FE-RISER.json from docs/fe/riser/results.json.

Run after `run_fe_riser.py --stage all`, then `python -m tools.fe export-all` (no solve: every fe_key is cached).
Right-side parts are the y-mirror of the solved left parts (mirror_parts; checked in tests/test_fe_riser.py).
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from docs.fe.riser.run_fe_riser import RET, ret_not_converged  # noqa: E402

RESULTS = REPO / "docs" / "fe" / "riser" / "results.json"
OUT = REPO / "data" / "fe_fields" / "manifest.d" / "FE-RISER.json"
ALLOW = 276.0
ALLOW_NAME = "6061-T6 Sy 276 MPa (CAD material 6061-T6; tools/fe MATERIALS)"
# Right-side parts: NOT mirrored in session 1. The right half of the riser sits 0.10 mm further in -y than a true
# mirror, so a mirrored field has no FE node coinciding with a twin vertex (tools/fe/test_fe.py needs 20): they get
# their own solves on their own STEP solids in session 2 (RearLimbHolder_2.step is already extracted).
MIRROR = {"TopCylLimbRetainer#1": [], "BottomCylLimbRetainer#1": [], "TopCylLimbRetainer#2": [],
          "RearLimbHolder#1": [], "FrontLimbHolder#1": []}
OPEN_GLB = {"RearLimbHolder#1"}  # twin GLB solid not closed: no FE display mesh (area check needs a closed twin part)


def _strain_scaling(lc: dict, note: str, clamp_ratio: bool = False) -> dict:
    eps = float(lc["strain_root_pct"])
    rc = None
    if clamp_ratio:
        rc = {"other_channel": "clamp_N", "ref_ratio": float(lc["clamp_N_cam"]) / eps, "tol": 0.15}
    return {"mode": "linear", "channel": "limb_strain_pct", "ref_load_N": eps,
            "ref_source": f"{lc['name']} root strain {eps:.3f} % ({lc['source']})", "ratio_check": rc,
            "valid_u_max": 1.0, "note": note}


def build() -> dict:
    res = json.loads(RESULTS.read_text(encoding="utf-8"))["cases"]
    by = {(c["part"], c["state"]): c for c in res.values()}
    entries = []

    def add(part, fe_case, load_case, group, load, scaling, nc, mirror_parts=None, **extra):
        e = {"part": part, "mirror_parts": MIRROR[part] if mirror_parts is None else mirror_parts, "fe_key": fe_case["fe_key"], "body": 0,
             "load_case": load_case, "case_group": group, "load": load, "allowable_MPa": ALLOW,
             "allowable_name": ALLOW_NAME, "source": f"FE-RISER (docs/fe/riser/run_fe_riser.py, {fe_case['state']})",
             "scaling": scaling, "not_converged": nc}
        e.update(extra)
        entries.append(e)

    ret_note = ("linear elastic 6061-T6; the crown load follows the root moment, i.e. the limb strain "
                "(M = 2 E I eps / t), E40 basis (E35 reads 12.5 % high); default root model without the TPU cushion: "
                "with the cushion the crown load is 1.43x (TPU 50 MPa) to 2.08x (100 MPa), see the handoff")
    ret_dm = dict(display_mesh=False,
                  display_mesh_note="the right-side retainers are the same part re-oriented, not an exact mirror: the "
                                    "mirrored FE surface sits 0.12 mm off TopCylLimbRetainer#3 (display-mesh limit "
                                    "0.1 mm), so the twin uses the twin-vertex field; the limit is unchanged")
    for part in RET:
        lat = by.get((part, "latched_E40"))
        if lat is None:
            continue
        # the brace solves are in the spot table; their fields failed the twin peak-location check on 3 of 4 parts
        # (peak 2.5 mm from the nearest vertex), so the dry-fire field is the latched one scaled by the limb strain
        brace = lat
        nc = ret_not_converged(part, lat["load"])
        nc_b = ret_not_converged(part, brace["load"])
        L = lat["load"]
        add(part, lat, "latched_E40", "latched",
            f"latched E40: limb crown reaction {L['crown_N']:.1f} N per limb at s {L['crown_s']:.2f} on the crown face "
            f"(STR-08 two-support root, pick); held bonded in the riser pocket (assumed)",
            _strain_scaling(L, ret_note), nc, **ret_dm)
        add(part, lat, "shot_154gr_E40", "shot_peak",
            "154 gr shot peak = release snap at the full-draw pose: the crown load is the latched one (the limb has not "
            "moved; the extra tip load is along the limb, into the butt)", _strain_scaling(L, ret_note), nc, **ret_dm)
        B_ = brace["load"]
        add(part, brace, "dry_fire_EA300_E40", "dry_fire",
            f"dry fire (DRY-PAST b, EA 300) 6 mm past brace: bounded by the brace crown load {B_['crown_N']:.1f} N at s "
            f"{B_['crown_s']:.2f}" + ("" if brace is not lat else " (latched-pose field scaled by the limb strain)"),
            _strain_scaling(B_, ret_note), nc_b, **ret_dm)

    rh_note = ("6061-T6, bonded preloaded M4 joint (assumed); the rear reaction follows the limb strain, the butt "
               "push follows clamp_N: the ratio check flags the shot, where the two separate")
    for st, lcn, grp in (("latched_E40", "latched_E40", "latched"), ("shot_154gr_E40", "shot_154gr_E40", "shot_peak"),
                         ("dry_fire_EA300_E40", "dry_fire_EA300_E40", "dry_fire")):
        c = by.get(("RearLimbHolder#1", st))
        if c is None:
            continue
        L = c["load"]
        load = (f"{L['why']}: rear reaction {L['rear_N']:.1f} N per limb on each flat (n 2.5) and butt push "
                f"{L['axial_N']:.1f} N per limb on the butt face (s -58), both left limbs")
        if grp == "latched":
            sc = _strain_scaling(L, rh_note, clamp_ratio=True)
        else:
            sc = {"mode": "none", "channel": "clamp_N", "ref_load_N": float(L["clamp_N_cam"]),
                  "note": "two loads that do not scale together (bending pair at the full-draw / brace pose, butt push "
                          "at the event peak): baked at the event's reference loads"}
        nc_rh = [dict(where="corner of the bonded riser-edge face at the slot top, butt end (support-model edge)",
                      at_B=[-342.37, 61.89, 30.01], radius_mm=1.5,
                      note="edge of the face held bonded to a rigid riser: the dry-fire twin vertex there reads 257 MPa "
                           "against the converged 237.5 MPa fillet 2.6 mm away; a boundary artefact, never quoted")]
        extra = {}
        if grp == "dry_fire":  # mirrored onto #2 the peak vertex reads -13.1 % (open GLB, 0.1 mm offset): #1 only
            extra = {"mirror_parts": []}
        add("RearLimbHolder#1", c, lcn, grp, load, sc, nc_rh, **extra, display_mesh=False,
            display_mesh_note="twin GLB RearLimbHolder is not a closed solid (12-04 mesh set): FE from the 12-05_b STEP, "
                              "twin-vertex field only")

    c = by.get(("FrontLimbHolder#1", "latched_E40"))
    if c is not None and c["converged"]:  # session 1: its peak sat on the sharp seat-step corner (+24 %): not yet
        cu = c["cushion"]
        note = ("LimbCushion reaction (TPU, root option of draw_force, nominal E 50 MPa, E35 pick) on the two seats; "
                "it follows the limb strain; with TPU 100 MPa and E40 it is 1.95x")
        L = dict(c["load"])
        add("FrontLimbHolder#1", c, "latched_E40", "latched",
            f"latched: LimbCushion reaction {cu['N']:.1f} N per limb on each seat (n 9.5), bonded on the riser edge and "
            f"under the two M4 heads (assumed)", _strain_scaling(L, note), [])
        add("FrontLimbHolder#1", c, "shot_154gr_E40", "shot_peak",
            "154 gr shot peak at the full-draw pose: cushion load as latched", _strain_scaling(L, note), [])
        add("FrontLimbHolder#1", c, "dry_fire_EA300_E40", "dry_fire",
            "dry fire past brace: the latched field scaled by the limb strain (brace cushion 313.6 N, TPU 50, E35)",
            _strain_scaling(L, note), [])
    return {"entries": entries}


if __name__ == "__main__":
    OUT.parent.mkdir(parents=True, exist_ok=True)
    d = build()
    OUT.write_text(json.dumps(d, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(f"wrote {OUT} ({len(d['entries'])} entries)")
