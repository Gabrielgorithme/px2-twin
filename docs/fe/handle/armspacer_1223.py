"""ARMSPACER-FIELD: FE-HANDLE's three ArmSpacer cases (same force, face and clamps; mesh changes in case_1223) on today's bar (1.4 mm shorter than the one of 12-09).

    python -m docs.fe.handle.armspacer_1223           # solve on Winder (checkpointed, cached)
    python -m docs.fe.handle.armspacer_1223 --write   # + fe_handle_results.json and the manifest entry
The previous records stay in fe_handle_results.json under "superseded_12_09". fe_handle.py's and register.py's main() are
not used: they would also redo the mid-plate, which later tasks registered in place.
"""

from __future__ import annotations

import json
import math
import sys

from docs.fe.handle import fe_handle as H
from tools import fe
from tools.fe import twin

MAN = twin.FIELDS / "manifest.d" / "FE-HANDLE.json"
BODY = "armspacer_hand_peak_e40_body"
OLD_SET = "px2_2026-12-04"   # the bar FE-HANDLE solved
POCKET = [dict(where=f"ArmSpacer round pocket, sharp floor corner, {end} end (a sharp corner of the model: singular)",
               at_B=[round(-9.91 + sg * 3.1 * math.cos(a), 3), round(3.1 * math.sin(a), 3), -4.54], radius_mm=1.1)
          for end, sg in (("rear", -1), ("front", 1)) for a in (math.radians(-35), 0.0, math.radians(35))]
TAG = "ARMSPACER-FIELD 12-23"


def _write(p, d, indent: int = 1) -> None:
    p.write_text(json.dumps(d, indent=indent) + "\n", encoding="utf-8", newline="\n")


def case_1223(H_xz, **kw) -> dict:
    """fe_handle.armspacer_case (same force, face, clamps, material, base mesh) with two changes:
    - The mesh is fine along the two clamped ends of the top face. The load goes on the elements whose nodes all lie
      inside |y| 4.45 mm; with 1 mm elements that left out whole rows, by mesh: only 34-53 of the old bar's 66 mm2 and
      24-37 of today's 50 mm2 carried the force, off centre.
    - The sharp floor corner of the round pocket in the top face (centre x -9.91, r 3.1, floor z -4.54) is a not-converged
      region, three balls at each end along the bar (its stress grows with every refinement)."""
    case = H.armspacer_case(H_xz, **kw)
    case["refine"] = [dict(at=[x, y, -1.75], r=1.2, h=0.25) for y in (-4.5, 4.5) for x in (-14.4, -13, -11.6, -10.2, -8.8, -7.4, -6, -4.6)]
    case["not_converged"] = [dict(b) for b in POCKET]
    return case


def solve(mesh_set: str | None = None) -> dict:
    h = H.hand_force()["hand_peak_E40"]["H_xz"]
    out = {}
    for kw in ({"body": True},) if mesh_set else ({}, {"mid": True}, {"body": True}):
        case = case_1223(h, **kw)
        if mesh_set:
            case.update(name=case["name"] + "_oldbar", geometry={"part": "ArmSpacer#1", "mesh_set": mesh_set})
        r = fe.checkpoint_solve(H.CKPT, case["name"], case, where="winder", post_fn=H.armspacer_post)
        s = out[case["name"]] = H._summary(r, r.get("checkpoint_post") or {})
        print(case["name"], json.dumps({k: s[k] for k in ("key", "n_nodes", "peak_vm_MPa", "peak_at_B", "u", "change_pct",
                                                         "converged", "applied_N", "eq_err_pct", "spots", "warnings")}), flush=True)
    return out


def write(new: dict, oldbar: dict) -> None:
    from docs.fe.handle import register as G   # reads the results file at import
    res = G.RES
    ms = twin.mesh_set_info()["id"]
    for name, s in new.items():
        old = res["solves"][name]
        if old["key"] != s["key"]:
            res["solves"][name] = dict(s, mesh_set=ms, source=f"{TAG}: docs/fe/handle/armspacer_1223.py", superseded_12_09=old)
    patch, body = new["armspacer_hand_peak_e40_mid"], new[BODY]
    # the clamped end-face edge is no longer a region: with the whole face loaded the unwindowed study converges elsewhere
    nc = [dict(where=q["where"], source_study=BODY, at_B=q["at_B"], radius_mm=q["radius_mm"],
               values_MPa=[dict(vm=v, nodes=p["nodes"]) for v, p in zip(q["values_MPa"], body["peaks_by_pass"])],
               note="sharp internal corner in the model, where a cutter leaves a radius; highest values there in the three meshes")
          for q in fe.load(body["key"])["not_converged"]]
    nc.append(G._nc("ArmSpacer top face, rim of the round pocket (edge of the hand-load patch: singular)", patch, 1.5,
                    f"{patch['change_pct']:+.1f} % between densities"))
    res["not_converged"][BODY] = nc
    res["quoted"][BODY].update(key=body["key"], vm_MPa=body["peak_vm_MPa"], at_B=body["peak_at_B"], u=body["u"],
                               converged=body["converged"], change_pct=body["change_pct"])
    res["armspacer_oldbar_same_mesh_rule"] = oldbar
    _write(H.OUT, res, indent=2)
    d = json.loads(MAN.read_text(encoding="utf-8"))
    e = next(e for e in d["entries"] if e["part"] == "ArmSpacer#1")
    if e["fe_key"] != body["key"]:
        e["source"] += f" [{TAG}: re-solved on the bar 1.4 mm shorter ({ms}), docs/fe/handle/armspacer_1223.py; was {e['fe_key']}]"
        e["fe_key"] = body["key"]
    e["not_converged"] = nc
    _write(MAN, d)


if __name__ == "__main__":
    got = solve()
    old = solve(OLD_SET)   # like for like: the old bar with today's mesh rule
    if "--write" in sys.argv:
        write(got, old)
