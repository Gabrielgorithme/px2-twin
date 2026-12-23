"""CAD-TOUCH: the twin's limb against the retainer crown and the TPU pad, at every cycle sample (2D, mid-width plane).

The twin draws each limb's free length on the sim's limb shape (contract `points_B`, first point = clamp exit) with
every vertex keeping its offset from the centreline (animate.js poseLimbPoints); the faces are therefore the shape
offset by +-2.5 mm (the limb is 5 mm thick). The retainers and the TPU pads do not move (riser parts). Each is
sectioned in the twin mesh at the limb's mid-width plane (both are prisms along z there: CAD-TOUCH session 2 found
the crown depth uniform across the limb width). The overlap is the deepest point of the section inside the strip
|n| < 2.5 around the drawn centreline; --offset applies the twin's crown clearance offset (animate.js limbCrownOffset,
mirrored here, numbers read from animate.js).

Run: python docs/cad_touch/twin_limb_overlap.py [--build p2_sized] [--n 241] [--offset] [--out ...json]
(without --offset: the drawing before CAD-TOUCH; with it: animate.js's LIMB_CROWN_OFFSET).
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO))

MESH = REPO / "px2_twin/web/3d/meshes/px2_2026-12-12/px2.glb"  # CAD-TOUCH's set; --mesh picks another (TWIN-MESH)
PARTMAP = REPO / "px2_twin/web/3d/twin/partmap_px2_2026-12-12.json"


def use_mesh(mesh_id: str) -> None:
    global MESH, PARTMAP
    MESH = REPO / f"px2_twin/web/3d/meshes/{mesh_id}/px2.glb"
    PARTMAP = REPO / f"px2_twin/web/3d/twin/partmap_{mesh_id}.json"
HALF_T = 2.5


def sections():
    import trimesh

    sc = trimesh.load(MESH)
    pm = json.loads(PARTMAP.read_text(encoding="utf-8"))
    out = {}
    geo = {}
    for n in sc.graph.nodes_geometry:
        if any(k in n for k in ("LimbRetainer", "LimbCushion", "25mm Limb")):
            T, g = sc.graph[n]
            m = sc.geometry[g].copy()
            m.apply_transform(T)
            geo[n] = m
    for sid, node in pm["limbs"]["shapes"].items():
        lm = geo[node]
        zc = float(lm.bounds.mean(axis=0)[2])
        ysign = np.sign(lm.bounds.mean(axis=0)[1])
        rec = {"node": node, "z_mid": zc}
        for kind, key in (("retainer", "LimbRetainer"), ("tpu", "LimbCushion")):
            cands = [k for k, m in geo.items() if key in k and np.sign(m.bounds.mean(axis=0)[1]) == ysign
                     and m.bounds[0][2] <= zc <= m.bounds[1][2]]
            if kind == "retainer":
                # the stray TopCylLimbRetainer#2 sits on BottomCylLimbRetainer#1: keep both, report each
                pass
            pts = {}
            for k in cands:
                m = geo[k]
                z = zc if kind == "retainer" else float(np.clip(zc, m.bounds[0][2] + 0.5, m.bounds[1][2] - 0.5))
                s = m.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1])
                if s is None:
                    continue
                P = []
                for e in s.entities:
                    v = s.vertices[e.points][:, :2]
                    for a, b in zip(v[:-1], v[1:]):
                        L = np.linalg.norm(b - a)
                        k_ = max(1, int(L / 0.05))
                        P.append(a + (b - a) * np.linspace(0, 1, k_ + 1)[:, None])
                pts[k] = np.vstack(P)
            rec[kind] = pts
        out[sid] = rec
    return out, geo


def strip_depth(C: np.ndarray, Q: np.ndarray, offset=None) -> tuple[float, float]:
    """Deepest point of the points Q inside the strip |n| < HALF_T around the polyline C (interior projections only).
    offset(s) shifts the centreline along its left normal at arc length s (the twin's crown clearance offset).
    Returns (depth_mm, arc_length_s_mm of the deepest point)."""
    seg = C[1:] - C[:-1]
    L = np.linalg.norm(seg, axis=1)
    cum = np.concatenate([[0.0], np.cumsum(L)])
    t = seg / L[:, None]
    nrm = np.stack([-t[:, 1], t[:, 0]], axis=1)
    best = (0.0, float("nan"))
    for i in range(len(seg)):
        d = Q - C[i]
        u = d @ t[i]
        m = (u >= 0) & (u <= L[i])
        if not m.any():
            continue
        s = cum[i] + u[m]
        n = d[m] @ nrm[i]
        if offset is not None:
            n = n - offset(s)
        pen = HALF_T - np.abs(n)
        j = int(np.argmax(pen))
        if pen[j] > best[0]:
            best = (float(pen[j]), float(s[j]))
    return best


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--build", default="p2_sized")
    ap.add_argument("--n", type=int, default=241)
    ap.add_argument("--out", default=str(REPO / "docs/cad_touch/twin_limb_overlap.json"))
    ap.add_argument("--offset", action="store_true", help="apply animate.js LIMB_CROWN_OFFSET (read from animate.js)")
    ap.add_argument("--mesh", help="mesh set id (default CAD-TOUCH's px2_2026-12-12; 'build' = the set index.json maps "
                                   "the build to)")
    a = ap.parse_args(argv)
    if a.mesh:
        idx = json.loads((REPO / "px2_twin/web/3d/meshes/index.json").read_text(encoding="utf-8"))
        use_mesh(idx["builds"][a.build] if a.mesh == "build" else a.mesh)
    from px2_twin.twin.service import TwinService

    sec, geo = sections()
    svc = TwinService()
    svc.warm(a.build)
    tl = json.loads(svc.timeline(a.build, n=a.n, include_shapes=True))
    S = tl["samples"]
    # animate.js draws the offset on the rigid clamp's builds only (crownRoot, 12-23)
    rigid = (tl["build"]["definition"].get("limb_root") or {}).get("value") != "crown_tpu"
    off = read_js_offset() if a.offset and rigid else None
    res = {"build": a.build, "n": len(S), "mesh": MESH.name, "offset": off, "limbs": {}}
    for sid, rec in sec.items():
        rows = []
        for i, s in enumerate(S):
            sh = (s.get("shapes") or {}).get(sid)
            if not sh:
                continue
            C = np.array(sh["points_B"])[:, :2]
            row = {"i": i, "u": s.get("u"), "phase": s.get("phase")}
            f = None
            if off is not None:
                # animate.js deformLimb: crownSign = -sign(cross(first tangent, last tangent)) of this sample's shape
                t0, t1 = C[1] - C[0], C[-1] - C[-2]
                f = _offset_fn(off, -float(np.sign(t0[0] * t1[1] - t0[1] * t1[0])))
                row["crown_sign"] = f.sign
            for kind in ("retainer", "tpu"):
                for k, Q in rec[kind].items():
                    d, sd = strip_depth(C, Q, f)
                    row[f"{kind}:{k}"] = [round(d, 4), round(sd, 2) if sd == sd else None]
            rows.append(row)
        summ = {}
        for key in rows[0]:
            if ":" in key:
                v = [r[key][0] for r in rows]
                j = int(np.argmax(v))
                summ[key] = {"max_mm": max(v), "at_i": rows[j]["i"], "phase": rows[j]["phase"], "s_mm": rows[j][key][1],
                             "min_mm": min(v), "samples": len(v)}
        res["limbs"][sid] = {"node": rec["node"], "z_mid": rec["z_mid"], "summary": summ, "rows": rows}
        print(sid, json.dumps(summ))
    Path(a.out).write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8", newline="\n")


def read_js_offset() -> dict:
    """LIMB_CROWN_OFFSET as written in animate.js (one source of the numbers)."""
    import re
    js = (REPO / "px2_twin/web/3d/animate.js").read_text(encoding="utf-8")
    m = re.search(r"LIMB_CROWN_OFFSET = (\{[^}]*\})", js)
    return {k: float(v) for k, v in re.findall(r"(\w+):\s*([-\d.]+)", m.group(1))}


def _offset_fn(prm, sign):
    """animate.js limbCrownOffset (LIMB_CROWN_OFFSET) times the crown sign."""
    from math import pi
    a, s0, s1, s2 = prm["amp_mm"], prm["s_start"], prm["s_full"], prm["s_end"]

    def f(s):
        s = np.asarray(s, float)
        up = np.clip((s - s0) / (s1 - s0), 0, 1)
        dn = np.clip((s2 - s) / (s2 - prm["s_hold"]), 0, 1)
        w = np.minimum(0.5 - 0.5 * np.cos(pi * up), 0.5 - 0.5 * np.cos(pi * dn))
        return sign * a * w
    f.sign = sign
    return f


if __name__ == "__main__":
    main()
