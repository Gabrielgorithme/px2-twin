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

from docs.fe.riser.run_fe_riser import (ALLOW_7075, RET, RIGHT_DY, clamp_not_converged, front_not_converged,  # noqa: E402
                                        ret_not_converged, riser_flange_ring_dense, riser_not_converged,
                                        riser_rear_not_converged)

# edges of the riser assembly's support model, read from the latched fields (never quoted): the corner of the bonded
# body-seat face and the riser's top/bottom edges along the fused rear-holder face (n 4.0)
RISER_MODEL_EDGES = (
    [dict(where="corner of the bonded body-seat face (support-model edge)", at_B=[-306.08, 17.65, 23.0], radius_mm=2.0,
          note="313 MPa at the end of the face held bonded to a rigid body; a boundary artefact, never quoted")]
    + [dict(where=f"riser {'top' if z_ > 20 else 'bottom'} edge along the fused rear-holder face (n 4.0) at x {x_}",
            at_B=[x_, y_, z_], radius_mm=2.0,
            note="re-entrant edge where the riser face meets the bonded holder face (120-190 MPa): support-model edge")
       for z_ in (30.0, 16.8) for x_, y_ in ((-342.0, 61.9), (-337.4, 63.2), (-331.2, 64.9), (-326.0, 66.3),
                                             (-321.0, 67.6), (-317.4, 68.6))])


def _on_twin(nc: list[dict], part: str) -> list[dict]:
    """Keep the not_converged balls that hold a twin vertex (the GLB's flat faces have vertices only at the edge
    ends: the balls in between mask nothing on the twin and export-all refuses an empty ball)."""
    import numpy as np
    from tools.fe.twin import part_mesh
    V = np.asarray(part_mesh(part).vertices)
    return [n for n in nc if (np.linalg.norm(V - np.asarray(n["at_B"]), axis=1) <= n["radius_mm"]).any()]


def _on_twin_mirrored(nc: list[dict], part: str, y0: float) -> list[dict]:
    """_on_twin for balls given on the left part and mirrored across y = y0 onto `part` at export."""
    keep = _on_twin([dict(n, at_B=[n["at_B"][0], 2.0 * y0 - n["at_B"][1], n["at_B"][2]]) for n in nc], part)
    kept = {(n["at_B"][0], round(2.0 * y0 - n["at_B"][1], 6), n["at_B"][2]) for n in keep}
    return [n for n in nc if (n["at_B"][0], round(n["at_B"][1], 6), n["at_B"][2]) in kept]


def _nc_side(nc: list[dict], part: str) -> list[dict]:
    """not_converged balls of the left case moved onto a right-side part (y -> -y - RIGHT_DY)."""
    if part not in ("TopCylLimbRetainer#3", "BottomCylLimbRetainer#2", "RearLimbHolder#2", "FrontLimbHolder#2"):
        return nc
    return [dict(n, at_B=[n["at_B"][0], -n["at_B"][1] - RIGHT_DY, n["at_B"][2]]) for n in nc]

RESULTS = REPO / "docs" / "fe" / "riser" / "results.json"
OUT = REPO / "data" / "fe_fields" / "manifest.d" / "FE-RISER.json"
# FE-RISER2: the fields its Winder solves add (RiserLeft/RiserRight dry fire) go in their own file (CALCULIX.md step 5);
# FE-RISER.json keeps the entries it had, with RiserRight's approximate tag settled by right_vs_mirror.json
OUT2 = REPO / "data" / "fe_fields" / "manifest.d" / "FE-RISER2.json"
RIGHT_CHECK = REPO / "docs" / "fe" / "riser" / "right_vs_mirror.json"
ALLOW = 276.0
ALLOW_NAME = "6061-T6 Sy 276 MPa (CAD material 6061-T6; tools/fe MATERIALS)"
# FE-RISER-MAT: the riser bodies are 7075-T6 (Gabriel 12-09); the retainers, holders and RiserClamp stay 6061-T6
ALLOW_RISER = ALLOW_7075
ALLOW_NAME_RISER = ("7075-T6 Sy 503 MPa (Gabriel 12-09: 'In this case I'll make it 7075'; CAD material to change at "
                    "the next CAD pass; solved at E 68.9 GPa, E 71.7 GPa moves the stresses 0 to +4.1 %)")
# Right-side parts: NOT mirrored in session 1. The right half of the riser sits 0.10 mm further in -y than a true
# mirror, so a mirrored field has no FE node coinciding with a twin vertex (tools/fe/test_fe.py needs 20): they get
# their own solves on their own STEP solids in session 2 (RearLimbHolder_2.step is already extracted).
MIRROR = {p: [] for p in ("TopCylLimbRetainer#1", "BottomCylLimbRetainer#1", "TopCylLimbRetainer#2",
                          "TopCylLimbRetainer#3", "BottomCylLimbRetainer#2", "RearLimbHolder#1", "RearLimbHolder#2",
                          "FrontLimbHolder#1", "FrontLimbHolder#2", "RiserLeft#1", "RiserRight#1",
                          "RiserClamp#1")}
OPEN_GLB = {"RearLimbHolder#1"}  # twin GLB solid not closed: no FE display mesh (area check needs a closed twin part)


def _strain_scaling(lc: dict, note: str, clamp_ratio: bool = False) -> dict:
    eps = float(lc["strain_root_pct"])
    rc = None
    if clamp_ratio:
        rc = {"other_channel": "clamp_N", "ref_ratio": float(lc["clamp_N_cam"]) / eps, "tol": 0.15}
    return {"mode": "linear", "channel": "limb_strain_pct", "ref_load_N": eps,
            "ref_source": f"{lc['name']} root strain {eps:.3f} % ({lc['source']})", "ratio_check": rc,
            "valid_u_max": 1.0, "note": note}


# session 3: the RiserClamp latched field failed the twin peak-value check (twin 7.1 vs FE 8.2 MPa, -13.3 %: the
# nearest twin vertex is 0.5 mm from the peak on the groove's R~1.2 bottom); held back (decision 8), not registered
CLAMP_HELD_BACK = {"latched_E40", "shot_154gr_E40", "dry_fire_EA300_E40"}  # session 4: -7.0 %, -11.8 % (groove fillet between twin vertices)


def build() -> dict:
    res = json.loads(RESULTS.read_text(encoding="utf-8"))["cases"]
    by = {(c["part"], c["state"]): c for c in res.values()}
    entries = []

    def add(part, fe_case, load_case, group, load, scaling, nc, mirror_parts=None, **extra):
        e = {"part": part, "mirror_parts": MIRROR[part] if mirror_parts is None else mirror_parts, "fe_key": fe_case["fe_key"], "body": 0,
             "load_case": load_case, "case_group": group, "load": load,
             "allowable_MPa": ALLOW_RISER if part in ("RiserLeft#1", "RiserRight#1") else ALLOW,
             "allowable_name": ALLOW_NAME_RISER if part in ("RiserLeft#1", "RiserRight#1") else ALLOW_NAME,
             "source": f"FE-RISER (docs/fe/riser/run_fe_riser.py, {fe_case['state']})",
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
    for part in list(RET) + ["TopCylLimbRetainer#3", "BottomCylLimbRetainer#2"]:
        lat = by.get((part, "latched_E40"))
        if lat is None or not lat["converged"]:
            continue
        left = lat.get("mirror_of") or part
        # the brace solves are in the spot table; their fields failed the twin peak-location check on 3 of 4 parts
        # (peak 2.5 mm from the nearest vertex), so the dry-fire field is the latched one scaled by the limb strain
        brace = lat
        nc = _nc_side(ret_not_converged(left, lat["load"]), part)
        nc_b = _nc_side(ret_not_converged(left, brace["load"]), part)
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
    nc_rh = [dict(where="corner of the bonded riser-edge face at the slot top, butt end (support-model edge)",
                  at_B=[-342.37, 61.89, 30.01], radius_mm=1.5,
                  note="edge of the face held bonded to a rigid riser: the dry-fire twin vertex there reads 257 MPa "
                       "against the converged 237.5 MPa fillet 2.6 mm away; a boundary artefact, never quoted")]
    for st, grp in (("latched_E40", "latched"), ("shot_154gr_E40", "shot_peak"), ("dry_fire_EA300_E40", "dry_fire")):
        for rh_part in ("RearLimbHolder#1", "RearLimbHolder#2"):
            c = by.get((rh_part, st))
            if c is None or not c["converged"]:
                continue
            L = c["load"]
            load = (f"{L['why']}: rear reaction {L['rear_N']:.1f} N per limb on each flat (n 2.5) and butt push "
                    f"{L['axial_N']:.1f} N per limb on the butt face (s -58), both "
                    f"{'left' if rh_part.endswith('#1') else 'right'} limbs")
            if grp == "latched":
                sc = _strain_scaling(L, rh_note, clamp_ratio=True)
            else:
                sc = {"mode": "none", "channel": "clamp_N", "ref_load_N": float(L["clamp_N_cam"]),
                      "note": "two loads that do not scale together (bending pair at the full-draw / brace pose, butt "
                              "push at the event peak): baked at the event's reference loads"}
            add(rh_part, c, st, grp, load, sc, _nc_side(nc_rh, rh_part), display_mesh=False,
                display_mesh_note="twin GLB RearLimbHolder is not a closed solid (12-04 mesh set): FE from the 12-05_b "
                                  "STEP, twin-vertex field only")

    fh_note = ("LimbCushion reaction (TPU, root option of draw_force, nominal E 50 MPa, E35 pick) on the two seats; "
               "it follows the limb strain; TPU 25 / 100 MPa: 0.51x / 1.95x (cushion 203 / 777 N)")
    for fh_part in ("FrontLimbHolder#1", "FrontLimbHolder#2"):
        c = by.get((fh_part, "latched_E40"))
        if c is None or not c["converged"]:
            continue
        cu = c["cushion"]
        L = dict(c["load"])
        nc = _on_twin(_nc_side(front_not_converged(), fh_part), fh_part)
        dm = dict(display_mesh=False, display_mesh_note="twin-vertex field (as the other FE-RISER parts)")
        add(fh_part, c, "latched_E40", "latched",
            f"latched: LimbCushion reaction {cu['N']:.1f} N per limb on each seat (n 9.5), bonded on the riser edge and "
            f"under the two M4 heads (assumed)", _strain_scaling(L, fh_note), nc, **dm)
        add(fh_part, c, "shot_154gr_E40", "shot_peak",
            "154 gr shot peak at the full-draw pose: cushion load as latched", _strain_scaling(L, fh_note), nc, **dm)
        add(fh_part, c, "dry_fire_EA300_E40", "dry_fire",
            "dry fire past brace: the latched field scaled by the limb strain (brace cushion 313.6 N, TPU 50, E35)",
            _strain_scaling(L, fh_note), nc, **dm)

    ri_note = ("RiserLeft with the retainers and holders fused on their seats (preloaded joints, no slip, assumed), "
               "held bonded on the body seat (z 23) and under the RiserClamp (z 27); default root model (no cushion)")
    rear = by.get(("RiserLeft#1 rear corner", "latched_E40"))
    for st, grp in (("latched_E40", "latched"), ("shot_154gr_E40", "shot_peak"), ("dry_fire_EA300_E40", "dry_fire")):
        c = by.get(("RiserLeft#1", st))
        # the riser field waits for the rear-corner check (369 MPa outside the pocket window in the latched solve)
        # session 2: the rear-corner check diverged (+42 %): a sharp corner, listed in not_converged
        if c is None or not c["converged"] or rear is None or rear["converged"] or rear["change_pct"] < 5.0:
            continue
        L = c["load"]
        sc = (_strain_scaling(L, ri_note, clamp_ratio=True) if grp == "latched" else
              {"mode": "none", "channel": "clamp_N", "ref_load_N": float(L["clamp_N_cam"]),
               "note": "bending pair and butt push do not scale together: baked at the event's reference loads"})
        add("RiserLeft#1", c, st, grp,
            f"{L['why']}: both left limbs, crown {L['crown_N']:.1f} N per retainer, rear {L['rear_N']:.1f} N per flat, "
            f"butt push {L['axial_N']:.1f} N per limb, through the fused retainers and holders", sc,
            _on_twin((riser_flange_ring_dense() if grp == "dry_fire" else riser_not_converged())
                     + riser_rear_not_converged() + RISER_MODEL_EDGES, "RiserLeft#1"),
            display_mesh=False,
            display_mesh_note="twin GLB RiserLeft is not a closed solid: FE from the 12-05_b STEP assembly, twin-vertex "
                              "field only",
            **({"study": "FE-RISER2"} if grp == "dry_fire" else {}))
    # session 5 (Gabriel 12-09 ~08:20: "Riser mirrored I don't see any issue with that"): RiserRight is not solved;
    # its fields are the RiserLeft fields mirrored across y = -RIGHT_DY / 2 (the right riser is the left one mirrored
    # with the 0.10 mm offset: y_right = -y_left - 0.10), tagged approximate (DESIGN_LOCK 3). The not_converged balls
    # are the left ones (export mirrors them the same way).
    # FE-RISER2: RiserRight solved on Winder for full draw and the shot (riser_right_case) and compared vertex by vertex
    # with these mirrored fields (compare_right.py -> right_vs_mirror.json). If every solved state agrees within the
    # twin check (5 %), the mirror stands for every state (dry fire included) and the approximate tag is dropped;
    # otherwise the tag stays on the mirrors and the solved states are registered from their own solves instead.
    y0 = -RIGHT_DY / 2.0
    chk = json.loads(RIGHT_CHECK.read_text(encoding="utf-8"))["states"] if RIGHT_CHECK.is_file() else {}
    mirror_ok = {"latched_E40", "shot_154gr_E40"} <= set(chk) and all(v["agrees"] for v in chk.values())
    for e in [e for e in entries if e["part"] == "RiserLeft#1"]:
        own = by.get(("RiserRight#1", e["load_case"]))
        if not mirror_ok and own is not None and own["converged"]:
            entries.append(dict(e, part="RiserRight#1", fe_key=own["fe_key"], study="FE-RISER2",
                                load=e["load"].replace("both left limbs", "both right limbs (loads mirrored)"),
                                source=f"FE-RISER2 (docs/fe/riser/run_fe_riser.py riser_right_case, {own['state']})",
                                # the solved case's own mask: the dense flange ring for shot and dry fire
                                # (riser_right_case, session 3), the left mask for latched (unchanged)
                                not_converged=_on_twin([dict(n, at_B=[n["at_B"][0], -n["at_B"][1] - RIGHT_DY,
                                                                      n["at_B"][2]])
                                                        for n in (e["not_converged"] if own["state"] == "latched_E40"
                                                                  else riser_flange_ring_dense()
                                                                  + riser_rear_not_converged() + RISER_MODEL_EDGES)],
                                                       "RiserRight#1"),
                                display_mesh_note="twin GLB RiserRight is not a closed solid: twin-vertex field only"))
            continue
        if mirror_ok:
            acc = dict(mirror_check={
                "note": "FE-RISER2: RiserRight solved on Winder (full draw, shot) agrees with this mirror within the "
                        "twin check (5 %): docs/fe/riser/right_vs_mirror.json",
                **{st: {"fe_peak_diff_pct": v["fe_peak_diff_pct"], "max_diff_pct_of_peak": v["max_diff_pct_of_peak"],
                        "right_fe_key": v["right_fe_key"]} for st, v in sorted(chk.items())}})
        else:
            acc = dict(accuracy={"level": "approximate",
                                 "note": "RiserLeft solve mirrored (Gabriel 12-09), RiserRight not solved: the right "
                                         "limbs' loads, supports and clamp are assumed the mirror of the left ones; "
                                         "geometry mirror exact (y -> -y - 0.10)"})
        r = dict(e, part="RiserRight#1", mirror_parts=[], mirror_y=True, mirror_y0=y0,
                 load=e["load"].replace("both left limbs", "both right limbs (mirror of the left side)"),
                 source=e["source"] + ", RiserLeft field mirrored onto RiserRight",
                 not_converged=_on_twin_mirrored(e["not_converged"], "RiserRight#1", y0),
                 display_mesh_note="twin GLB RiserRight is not a closed solid: twin-vertex field only, the RiserLeft "
                                   "solve mirrored across y = -0.05", **acc)
        entries.append(r)

    # session 3: RiserClamp, loaded by both risers' clamp-seat reactions of the same state, held under its M4 heads
    for st, grp in (("latched_E40", "latched"), ("shot_154gr_E40", "shot_peak"), ("dry_fire_EA300_E40", "dry_fire")):
        c = by.get(("RiserClamp#1", st))
        if c is None or not c["converged"] or st in CLAMP_HELD_BACK:
            continue
        L = c["load"]
        f1 = c["clamp_source"]["fix1_N"]
        sc = (_strain_scaling(L, "clamp-seat reaction of the riser model, linear in the limb loads", clamp_ratio=True)
              if grp == "latched" else
              {"mode": "none", "channel": "clamp_N", "ref_load_N": float(L["clamp_N_cam"]),
               "note": "baked at the event's reference loads (riser clamp-seat reaction of that event)"})
        add("RiserClamp#1", c, st, grp,
            f"{L['why']}: each riser pushes ({-f1[0]:.1f}, {-abs(f1[1]):.1f} toward the middle, {-f1[2]:.1f}) N into the "
            f"clamp underside (minus the clamp-seat reaction of {c['clamp_source']['riser_case']}, y-mirrored on the "
            f"right); held bonded under the eight M4 heads (assumed)", sc,
            _on_twin(clamp_not_converged(), "RiserClamp#1"))
    return {"entries": entries}


if __name__ == "__main__":
    OUT.parent.mkdir(parents=True, exist_ok=True)
    d = build()
    # FE-EXPORT edited the display_mesh_note of some entries in FE-RISER.json by hand: keep the file's note
    was = {(e["part"], e["load_case"]): e for e in json.loads(OUT.read_text(encoding="utf-8"))["entries"]} \
        if OUT.is_file() else {}
    for e in d["entries"]:
        w = was.get((e["part"], e["load_case"]))
        if w is not None and "display_mesh_note" in w and e["part"] not in ("RiserLeft#1", "RiserRight#1"):
            e["display_mesh_note"] = w["display_mesh_note"]
    new = [e for e in d["entries"] if e.pop("study", None) == "FE-RISER2"]
    old = [e for e in d["entries"] if e not in new]
    OUT.write_text(json.dumps({"entries": old}, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(f"wrote {OUT} ({len(old)} entries)")
    if new:
        OUT2.write_text(json.dumps({"entries": new}, indent=1) + "\n", encoding="utf-8", newline="\n")
        print(f"wrote {OUT2} ({len(new)} entries)")
