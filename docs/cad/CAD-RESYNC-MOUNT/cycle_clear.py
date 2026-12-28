"""CAD-RESYNC-MOUNT: smallest gaps round the new mount over the twin's whole cycle (Play), old mesh set against new, and the nut's turn against the guide.
Every moving part is posed as the page poses it (partmap, T = pose(u) o cad_pose^-1); surfaces as points about 0.35 mm apart, so a gap reads up to 0.05 mm high above 1 mm.
Cords: string_clearance.py's own drawn tubes. The safety button also slides: its travel is swept from its CAD place (parts moving in Play never move it).

    python docs/cad/CAD-RESYNC-MOUNT/cycle_clear.py      -> cycle_clear.json      (needs scratch/mount_payload.json and _dry.json: payload.py; then `cable`)
Label: simulated poses on CAD meshes."""
import json
import re
import sys
from pathlib import Path

import numpy as np
import trimesh
from scipy.spatial import cKDTree

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(REPO))
from tools.fe import twin  # noqa: E402

SETS = {"old": "px2_2026-12-25", "new": "px2_2026-12-27"}
MOUNT = r"^(Tensioner|CableKnob|M8|M6x20|M6 (Nut|Washer))"
NEAR = np.array([[-262, -62, -14], [-160, 62, 40.0]])
rot = lambda ax, a: trimesh.transformations.rotation_matrix(np.radians(a), ax)  # noqa: E731


def pts(node, ms, keep=None):
    m = twin.part_mesh(node, ms, merged=False)
    q = np.vstack([m.vertices, trimesh.sample.sample_surface(m, int(min(60000, max(3000, m.area / 0.06))), seed=1)[0]])
    return q


def mat(p):
    T = rot(np.array(p["axis_B"], float), p["angle_deg"])
    T[:3, 3] = p["origin_B"]
    return T


def main():
    out = {"label": __doc__.split("Label: ")[1].strip(), "gaps_mm": {}, "nut": {}}
    pay = {k: json.loads((REPO / f"scratch/mount_payload{k}.json").read_text(encoding="utf-8"))["samples"] for k in ("", "_dry")}
    for tag, ms in SETS.items():
        pm = json.loads((REPO / f"px2_twin/web/3d/twin/partmap_{ms}.json").read_text(encoding="utf-8"))["parts"]
        names = [x["node"] for x in json.loads((REPO / f"data/meshes/{ms}/parts.json").read_text(encoding="utf-8"))["parts"]]
        mount = {n: pts(n, ms) for n in names if re.search(MOUNT, n)}
        tree = {n: cKDTree(q) for n, q in mount.items()}
        names_m, stack = list(mount), np.vstack(list(mount.values()))
        whose, every = np.repeat(np.arange(len(mount)), [len(q) for q in mount.values()]), cKDTree(stack)
        coarse = cKDTree(stack[::15])
        near = lambda q, d=14.0: ((q > NEAR[0] - d) & (q < NEAR[1] + d)).all(1)  # noqa: E731
        res = {}
        for g, r in pm.items():
            if not isinstance(r, dict) or not r.get("animated") or "cad_pose" not in r:
                continue
            inv = np.linalg.inv(mat(r["cad_pose"]))
            seen = {}
            for k, S in pay.items():
                for i, s in enumerate(S):
                    p = (s.get("poses") or {}).get(g)
                    if p:
                        seen.setdefault(tuple(np.round((mat(p) @ inv)[:3].ravel(), 2)), (k or "shot", i, s["phase"], mat(p) @ inv))
            for n in r["nodes"]:
                if n not in names:
                    continue
                q = pts(n, ms)
                best, few = (9e9,), q[np.random.default_rng(0).permutation(len(q))[:1500]]
                rank = []                                          # poses in order of a coarse gap: once it is 8 mm above the best, the rest cannot win
                for where in seen.values():
                    v = few @ where[3][:3, :3].T + where[3][:3, 3]
                    rank.append((float(coarse.query(v, distance_upper_bound=40.0)[0].min()), where))
                for c, where in sorted(rank, key=lambda x: x[0]):
                    if c > min(best[0], 8.0) + 8.0:
                        break
                    v = q @ where[3][:3, :3].T + where[3][:3, 3]
                    v = v[near(v)]
                    if len(v):
                        d, k = every.query(v, distance_upper_bound=min(12.0, best[0]))
                        j = int(d.argmin())
                        if d[j] < best[0]:
                            best = (float(d[j]), names_m[whose[k[j]]], v[j].round(1).tolist(), where[0], where[2])
                print(tag, n, best[:2], flush=True)
                if best[0] < 8:
                    res[n] = {"gap": round(best[0], 2), "to": best[1], "at_B": best[2], "run": best[3], "phase": best[4]}
        for n in names:                                            # parts at rest beside the mount
            if n in mount or re.search(r"^(Riser|SliderBody|MirrorSlider|Handle|Load|10x12)", n):
                continue
            q = pts(n, ms)
            q = q[near(q, 0)]
            if len(q) and n not in res:
                b = min(((float(t.query(q)[0].min()), m) for m, t in tree.items()))
                if b[0] < 4:
                    res[n + " (at rest)"] = {"gap": round(b[0], 2), "to": b[1]}
        s = pts("SafetyBolt#1", ms)
        t = tree["Tensioner#1"]
        res["SafetyBolt#1 slid along y"] = {f"{dy:+.1f}": round(float(t.query(s + [0, dy, 0])[0].min()), 2) for dy in np.arange(-3, 3.1, 1.0)}
        out["gaps_mm"][tag] = dict(sorted(res.items(), key=lambda kv: kv[1].get("gap", 99)))
        nut, gd = pts("NutV2#1", ms), pts("BoltGuide#1", ms)
        o = pm["nut"]["cad_pose"]["origin_B"]
        rad = lambda q: np.hypot(q[:, 0] - o[0], q[:, 2] - o[2])  # noqa: E731
        full = cKDTree(np.column_stack([rad(nut), nut[:, 1]])).query(np.column_stack([rad(gd), gd[:, 1]]))[0]
        inv, turn = np.linalg.inv(mat(pm["nut"]["cad_pose"])), {}
        tg = cKDTree(gd)
        for k, S in pay.items():
            for x in S:
                p = (x.get("poses") or {}).get("nut")
                if p:
                    turn[round(p["angle_deg"], 1)] = p
        d = {a: float(tg.query(nut @ (mat(p) @ inv)[:3, :3].T + (mat(p) @ inv)[:3, 3])[0].min()) for a, p in turn.items()}
        a = min(d, key=d.get)
        out["nut"][tag] = {"gap_over_a_full_turn_mm": round(float(full.min()), 2), "guide_point_B": gd[int(full.argmin())].round(2).tolist(),
                           "gap_over_the_turns_in_Play_mm": round(d[a], 2), "at_nut_angle_deg": a, "nut_angles_deg": [min(d), max(d)]}
    (HERE / "cycle_clear.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(out, indent=0)[:6000])


def cable():
    """The cable's straight part (from the end of the knob's eye, 22 mm out, to the cam; radius of data/string_spec.json's cable) over the whole cycle, to every part that
    stands still, both sets. Parts that move with the cable's own cam and limb tips are left out."""
    spec = json.loads((REPO / "data/string_spec.json").read_text(encoding="utf-8"))
    r = float(spec["cable"]["d_mm"]) / 2 if "d_mm" in spec.get("cable", {}) else 1.121
    f = HERE / "cycle_clear.json"
    out = json.loads(f.read_text(encoding="utf-8"))
    out["cable_to_still_parts_mm"] = {"cable_radius_mm": r}
    lines = {}
    for k in ("", "_dry"):
        for s in json.loads((REPO / f"scratch/mount_payload{k}.json").read_text(encoding="utf-8"))["samples"]:
            for side in ("left", "right"):
                a, b = np.array(s["shapes"][f"cable_secondary_{side}"]["points_B"])[[0, -1]]
                u = (b - a) / np.linalg.norm(b - a)
                lines[side, *np.round(b, 0)] = (a + 22 * u, b, k or "shot", s["phase"])
    P = np.vstack([a + np.linspace(0, 1, 260)[:, None] * (b - a) for a, b, *_ in lines.values()])
    tree = cKDTree(P)
    for tag, ms in SETS.items():
        pm = json.loads((REPO / f"px2_twin/web/3d/twin/partmap_{ms}.json").read_text(encoding="utf-8"))["parts"]
        moving = {n for x in pm.values() if isinstance(x, dict) and x.get("animated") for n in x["nodes"]}
        res = {}
        for x in json.loads((REPO / f"data/meshes/{ms}/parts.json").read_text(encoding="utf-8"))["parts"]:
            n = x["node"]
            if n in moving or re.search(r"(?i)cable|string|limb", n):
                continue
            q = pts(n, ms)
            d, j = tree.query(q, distance_upper_bound=20.0)
            if d.min() < 20:
                res[n] = round(float(d.min()) - r, 2)
        out["cable_to_still_parts_mm"][tag] = dict(sorted(res.items(), key=lambda kv: kv[1])[:14])
    f.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(len(lines), "cable places", json.dumps(out["cable_to_still_parts_mm"], indent=0))


if __name__ == "__main__":
    globals()[sys.argv[1] if len(sys.argv) > 1 else "main"]()
