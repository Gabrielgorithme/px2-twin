"""The clearances of the new handle in his assembly, read from the assembly itself: 14 fold angles and the key pulled at both ends (clr_poses.py), limbs and strings latched (Load) and at rest (Preload)
(clr_mesh.py), and the cocking arm over its whole way. Every pair of parts where at least one is new. Runs outside SolidWorks -> clearances.json."""
import json, re, sys
from multiprocessing import Pool
from pathlib import Path
import manifold3d as mf
import numpy as np
import trimesh

ROOT = Path(__file__).resolve().parents[3]
S, FINE = ROOT / "scratch/clr", Path("C:/PX2work/wt2/w3/scratch/cad")
bow, poses = json.loads((S / "bow.json").read_text()), json.loads((S / "poses.json").read_text())
SEE = 3.0
hulls, cache = set(), {}


def M(p):
    T = np.eye(4)
    T[:3, :3], T[:3, 3] = np.array(p[:9]).reshape(3, 3).T, np.array(p[9:]) * 1e3
    return T


def solid(f):
    if f in cache:
        return cache[f]
    n, c = f.split("@")
    fine = [p for p in FINE.glob("*") if p.suffix.lower() == ".stl" and p.stem.lower() in (f"{n}_{c}".lower(), n.lower())]
    fine.sort(key=lambda p: -len(p.stem))
    if fine and "Cheek" not in n:                                  # the parts' fine meshes; the cheeks were changed since
        m = trimesh.load(fine[0])
    else:
        t = np.load(S / ("m_" + re.sub(r"[^\w.@-]", "_", f) + ".npy"))
        m = trimesh.Trimesh(t.reshape(-1, 3), np.arange(len(t) * 3).reshape(-1, 3), process=False)
    for dig in (5, 4, 3):
        q = m.copy()
        q.merge_vertices(digits_vertex=dig)
        q.update_faces(q.nondegenerate_faces())
        k = mf.Manifold(mf.Mesh64(np.asarray(q.vertices, float), np.asarray(q.faces, np.uint64)))
        if k.status() == mf.Error.NoError and k.volume() > 0:
            break
    else:
        k = mf.Manifold.hull_points(np.asarray(m.vertices, float))
        hulls.add(f)
    cache[f] = k
    return k


def near(a, b, d):
    p, q = a.bounding_box(), b.bounding_box()
    return not any(p[k] > q[k + 3] + d or q[k] > p[k + 3] + d for k in range(3))


mesh = {k.split("/", 1)[1]: v["mesh"] for k, v in bow["Load"]["parts"].items() if k.startswith("A. Handles-1/")}
NEW = json.loads((ROOT / "scratch/hn.json").read_text())
new = sorted(set(NEW.values()))
miss = [n for n in new if n not in mesh]
assert not miss, miss


THandles = {n: M(bow[n]["handles"]) for n in ("Load", "Preload")}
PLACE = {n: {k: M(v["place"]) for k, v in bow[n]["parts"].items() if not (k.startswith("A. Handles-1/") and k.split("/", 1)[1] in new)} for n in ("Load", "Preload")}
same = {k for k in PLACE["Load"] if k in PLACE["Preload"] and np.abs(PLACE["Load"][k] - PLACE["Preload"][k]).max() < 1e-3 and bow["Load"]["parts"][k]["mesh"] == bow["Preload"]["parts"][k]["mesh"]}
WAY = lambda r: "down" if r["angle"] < 6.03 else "folded" if r["angle"] > 118.74 else "between"
AT = lambda r: f"{r['angle']:.1f}, key gap {r['key_gap_mm']:.1f}"


def cropped(a, b):
    """what of a lies within SEE of b's box: the nearest points are in it"""
    q = b.bounding_box()
    return a ^ mf.Manifold.cube([q[k + 3] - q[k] + 2 * SEE + .02 for k in range(3)]).translate([q[k] - SEE - .01 for k in range(3)])


def measure(ka, kb):
    """overlap mm3, gap mm (SEE = further)"""
    v = (ka ^ kb).volume() if near(ka, kb, 0) else 0.0
    if v > 0.02:
        return round(v, 3), 0.0
    p, q = cropped(ka, kb), cropped(kb, ka)
    return 0.0, SEE if p.is_empty() or q.is_empty() else round(p.min_gap(q, SEE), 3)


def one_pose(job):
    """job: pose number, first pose or not. Parts that keep their place against each other are measured in the first pose only."""
    i, r0, r = job
    rel0 = {n: np.linalg.inv(M(r0["places"][n])) for n in new}
    t_ = {n: M(r["places"][n]) for n in new}
    T = {n: THandles["Load"] @ t_[n] for n in new}
    now = {n: solid(mesh[n]).transform(T[n][:3]) for n in new}
    res = []
    for x, a in enumerate(new):
        for b in new[x + 1:]:
            if i and np.abs(rel0[a] @ M(r0["places"][b]) - np.linalg.inv(t_[a]) @ t_[b]).max() < 1e-3:
                continue
            if near(now[a], now[b], SEE):
                res.append((WAY(r), a, b, *measure(now[a], now[b]), AT(r)))
        if i and np.abs(M(r0["places"][a]) - t_[a]).max() < 1e-3:
            continue
        for st in ("Load", "Preload"):
            for b, tb in PLACE[st].items():
                if st == "Preload" and b in same:
                    continue
                kb = still(st, b)
                if near(now[a], kb, SEE):
                    res.append((WAY(r) + (" at rest" if st == "Preload" else ""), a, b + ("" if b in same else f" [{st}]"), *measure(now[a], kb), AT(r)))
    return AT(r), res


def still(st, b, _c={}):
    if (st, b) not in _c:
        _c[st, b] = solid(bow[st]["parts"][b]["mesh"]).transform(PLACE[st][b][:3])
    return _c[st, b]


def arm_turn(job):
    """the arm turned down and back by t degrees from its rest: the nearest point to the folded handle"""
    t, r, fixed = job
    R = trimesh.transformations.rotation_matrix(np.radians(t), [0, 1, 0], np.array([-229.8867, 0, 6.0]))
    best = [40.0, None, None, t]                                   # fixed: the cheeks and M6 on the bow body, else the folding handle
    for b in PLACE["Preload"]:
        if re.match(r"A\. Arm-1/(PlateArm(_ M)?|ArmSpacer|M3x25)-", b):
            k = solid(bow["Preload"]["parts"][b]["mesh"]).transform((R @ PLACE["Preload"][b])[:3])
            for a in new:
                if a.startswith(("HandleCheek", "M6x16")) != fixed:
                    continue
                h = solid(mesh[a]).transform((THandles["Load"] @ M(r["places"][a]))[:3])
                if near(k, h, best[0]) and (g := k.min_gap(h, best[0])) < best[0]:
                    best = [round(g, 2), a, b, t]
    return best


if __name__ == "__main__":
    out = {"overlap": {}, "gap": {}}
    folded = next(r for r in poses if WAY(r) == "folded")
    order = [0, 13] + [i for i in range(1, 16) if i != 13]
    with Pool(4) as p:
        for at, res in p.imap_unordered(one_pose, [(i, poses[0], poses[i]) for i in order]):
            for way, a, b, v, g, w in res:
                k = f"{a} / {b}"
                if v and v > out["overlap"].get(k, [0])[0]:
                    out["overlap"][k] = [v, w]
                if not v and g < SEE and g < out["gap"].get(k, {}).get(way, [SEE])[0]:
                    out["gap"].setdefault(k, {})[way] = [g, w]
            print("done", at, "overlaps", len(out["overlap"]), flush=True)
            (Path(__file__).parent / "clearances.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
        out["arm_way_deg"] = [0, 132.7]
        for name, fixed in (("arm_to_folded_handle_mm", False), ("arm_to_cheeks_mm", True)):
            out[name] = min(p.map(arm_turn, [(float(t), folded, fixed) for t in np.r_[0:132.7:3, 132.7]]), key=lambda t: t[0])
            print(name, out[name])
    out["taken_as_hull"] = [f for f in sorted({mesh[n] for n in new} | {bow[s]["parts"][b]["mesh"] for s in PLACE for b in PLACE[s] if b.split("/")[0] != "x"}) if solid(f) is not None and f in hulls]
    (Path(__file__).parent / "clearances.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    print("HULLS", out["taken_as_hull"])
