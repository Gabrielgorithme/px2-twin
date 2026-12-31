"""KNOB-B-CHECK: room round the largest knob (groove floor D19.0, rim D22), its cable's eye and the screw's head, over the twin's whole firing cycle: mesh distances, not subtraction.
Method and cycle of docs/tens_resolve/slot_nose/clearance.py. The bar the knob sits on and the old knob's own hardware are left out; the load cable is what the knob holds.

    python -m docs.dryfire.knob_b.room <+y|-y>     -> room.json, one hand each (they can run side by side)"""
from __future__ import annotations

import json
import sys
from argparse import Namespace

import numpy as np

from docs.dryfire.knob_b import model as B
from docs.tens_resolve.slot_nose import clearance as C

SET = "px2_2026-12-30"
OWN = ("Tensioner#", "CableKnob#", "M8x12 Shoulder#", "M8 Washer#", "M8 Nut#", "LoadCable")


def disc(r, z0, z1, side, step=1.0):
    """Points on a cylinder's side and both ends, 1 mm apart: at 10 mm from a part that reads at most 0.03 mm too far."""
    q = [np.c_[k * np.cos(t), k * np.sin(t), np.full(len(t), z)] for z in (z0, z1) for k in np.arange(step, r + 1e-9, step) for t in [np.linspace(0, 2 * np.pi, max(8, int(2 * np.pi * k / step)), endpoint=False)]]
    t = np.linspace(0, 2 * np.pi, int(2 * np.pi * r / step), endpoint=False)
    q += [np.c_[r * np.cos(t), r * np.sin(t), np.full(len(t), z)] for z in np.linspace(z0, z1, max(2, int((z1 - z0) / step) + 1))]
    return np.vstack(q) * [1, 1, 1] + [B.S[0], side * B.S[1], 0]


def main(hand):
    from tools import twin_motion_check as tm
    from tools.fe.twin import part_mesh
    pieces = {}
    for side, h in ((1, "+y"),) if hand == "+y" else ((-1, "-y"),):
        pieces[f"largest knob {h}"] = disc(11.0, B.Z1, B.TOP, side)
        pieces[f"smallest knob {h}"] = disc(9.8, B.Z1, B.TOP, side)
        pieces[f"cable's eye on the largest {h}"] = disc(9.5 + 2.957, B.ZG - 1.4785, B.ZG + 1.4785, side)
        pieces[f"screw head's face {h}"] = disc(5.8, B.PICK["face"], B.PICK["face"] + 0.1, side)
    names = [p["node"] for p in json.loads((B.M.G.REPO / f"data/meshes/{SET}/parts.json").read_text(encoding="utf-8"))["parts"]]
    M = {n: part_mesh(n, SET) for n in names if not n.startswith(OWN)}
    out = dict(label=f"simulated: mesh distances, points 1 mm apart, twin mesh set {SET}, the twin's dry-fire cycle", at_rest={}, cycle={})
    for k, x in pieces.items():
        r = [(n, *C.dist(m, x, 40.0)) for n, m in M.items()]
        out["at_rest"][k] = [[n, round(q, 2), a.round(1).tolist()] for n, q, a in sorted((v for v in r if np.isfinite(v[1])), key=lambda v: v[1])[:5]]
        print(k, out["at_rest"][k], flush=True)
    P = tm._payload(Namespace(payload=None, build="p2_pick", bolt_gr=190.0, ea_kN=300.0, dry_fire=True, smooth=True))
    pm, _ = tm._mesh_files(SET)
    known = {n for p in pm["parts"].values() for n in p["nodes"]}
    out["moving_parts_not_in_this_mesh_set"] = sorted(n for n in known if n not in M and not n.startswith(OWN))
    LIMB = {s: (*M[n].bounds[:, 2], 2 * M[n].volume / M[n].area) for s, n in pm["limbs"]["shapes"].items()}      # thickness: volume over half the surface
    print("limbs", LIMB, flush=True)
    best = {k: {} for k in pieces}
    last = {}
    for i, s in enumerate(P["samples"]):
        tag, poses = f"{s['phase']}.{s['segment']}", s.get("poses") or {}
        for pid, p in pm["parts"].items():
            ride = p.get("ride_with")
            pose, cad = (poses[pid], p["cad_pose"]) if poses.get(pid) is not None else (poses.get(ride), pm["parts"][ride]["cad_pose"]) if ride else (None, None)
            if pose is None:
                continue
            key = json.dumps([pose["origin_B"], pose["angle_deg"]])
            if last.get(pid) == key:
                continue
            last[pid] = key
            for k, x in pieces.items():
                y = tm._place(cad, pose, x)
                for n in p["nodes"]:
                    if n in M:
                        b = best[k].get(n, [40.0])[0]
                        q, _ = C.dist(M[n], y, b)
                        if q < b:
                            best[k][n] = [q, i, tag]
        for c, sh in (s.get("shapes") or {}).items():
            L = np.asarray(sh.get("points_B", []), float)
            if len(L) < 2:
                continue
            if c.startswith("limb_"):                            # a bending strip: its middle line widened to the limb's own height and thickness
                lo, hi, th = LIMB[c]
                for k, x in pieces.items():
                    flat = C.seg_dist(np.c_[L[:, :2], 0 * L[:, 0]], x * [1, 1, 0])[0] - th / 2
                    up = max(0.0, lo - x[:, 2].max(), x[:, 2].min() - hi)
                    q = float(np.hypot(max(flat, 0.0), up))
                    if q < best[k].get(c, [40.0])[0]:
                        best[k][c] = [q, i, tag]
                continue
            for k, x in pieces.items():
                own = c.startswith("cable_secondary") and np.linalg.norm(L[:, :2] - x[:, :2].mean(0), axis=1).min() < 16
                if own:                                          # the cable this knob holds
                    continue
                q = C.seg_dist(L, x)[0] - C.R_CABLE
                if q < best[k].get(c, [40.0])[0]:
                    best[k][c] = [q, i, tag]
    for k in pieces:
        out["cycle"][k] = [[n, round(v[0], 2), *v[1:]] for n, v in sorted(best[k].items(), key=lambda t: t[1][0])[:6]]
        print("cycle", k, out["cycle"][k], flush=True)
    out["samples"] = len(P["samples"])
    out["stages"] = list(dict.fromkeys(f"{s['phase']}.{s['segment']}" for s in P["samples"]))
    f = B.HERE / "room.json"
    d = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
    d[hand] = out
    f.write_text(json.dumps(d, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main(sys.argv[1])
