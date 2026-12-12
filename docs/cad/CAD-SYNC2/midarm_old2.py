import json, numpy as np, trimesh, sys
sys.path.insert(0, 'docs/cad/CAD-SYNC2'); import midarm_scan as ms
sc = trimesh.load('data/meshes/px2_2026-12-07_final/px2.glb')
units = json.load(open('data/meshes/px2_2026-12-07_final/parts.json'))['units']
ref = json.load(open('data/cad_sync/reference.json'))['parts']
out = {}
for node, prod, step, crank, rear in [("PlateMidarmV2#1", "PlateMidarmV2", "scratch/PlateMidarmV2_2026-12-12.step", [70.4313, -0.1777], [-54.916, 3.4556]),
                                      ("PlateMidarmV2_M#1", "PlateMidarmV2_M", "scratch/PlateMidarmV2_M_2026-12-12.step", [96.0178, -58.3453], [-29.3296, -54.712])]:
    T, g = sc.graph[node]; old = sc.geometry[g].copy(); old.apply_transform(T)
    tf = ref[prod]['instances'][0]['transform']; R = np.array(tf[:9]).reshape(3, 3); t = np.array(tf[9:12])
    v = old.vertices.copy()
    if abs(v).max() < 1.0: v = v * 1000.0
    old.vertices = (v - t) @ R.T
    new = ms.mesh_step(step, 0.3)
    M, _, cost = trimesh.registration.icp(old.sample(15000), new.sample(30000), max_iterations=30, scale=False)
    print(node, "units", units, "old bbox part frame", np.round(old.bounds, 3).tolist(), "new", np.round(new.bounds, 3).tolist(),
          "icp residual mm", round(float(cost), 4), "icp shift mm", np.round(M[:3, 3], 4).tolist(), flush=True)
    out[node] = dict(icp_residual=float(cost), old=ms.scan(old, crank, rear), new=ms.scan(new, crank, rear),
                     old_volume=float(old.volume), new_volume=float(new.volume))
    for k in ("old", "new"):
        w = out[node][k]["worst"]
        print(" ", k, {a: round(b, 4) for a, b in w.items()}, "least A", round(out[node][k]["least_area"]["A"], 3),
              "at s", round(out[node][k]["least_area"]["s"], 2), flush=True)
json.dump(out, open('scratch/midarm_before_after.json', 'w'), indent=1, default=float)
