"""CAD-RESYNC-REAR: puts SCREW-HEADS' contact solves of the two limb holders now in his CAD (their own CalculiX decks, not tools/fe cases) into the tools/fe cache, so the twin's
stress pictures can read them. No new solve: node stresses of the finished .frd files. The rear holder as docs/cad/CAD-RESYNC-MOUNT/holder_import.py does it (half model, placed on the crossbow by the
CAD read), the front one as docs/cad/CAD-RESYNC-BOW/limb_root_solve.py front() (quarter model, left in the part's own axes). Each is checked against the saved part: volume, and distance of the
twin's own corners to the solved surface.

    python docs/cad/CAD-RESYNC-REAR/holder_import.py      -> holder_import.json      (cache folder <key>)
"""
import hashlib
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(REPO))
from docs.dryfire.clamp_bore.cycle import steps as frd_steps  # noqa: E402
from docs.dryfire.holder import model as M  # noqa: E402
from tools.fe import ccx  # noqa: E402
from docs.dryfire.holder.model import settings  # noqa: E402

J = lambda p: json.loads(Path(p).read_text(encoding="utf-8"))  # noqa: E731
SRC = {"dry": (HERE / "holder_solve.json", "nine:2800:60LR20B20:low2"), "shot": (REPO / "docs/screws/rear_flush.json", "shotnow:2600:60LR20:low1")}
FRONT = (REPO / "docs/screws/front_flush.json", "p7c:both:3600:el52:a")
REC, SET = REPO / "data/cad_sync/records/2027-01-01_wholebow_rear.json", "px2_2027-01-01_rear"
YIELD = 460.0


def place():
    t = J(REC)["parts"]["RearLimbHolder"]["instances"][0]["transform"]
    u, _, w = np.linalg.svd(np.array(t[:9]).reshape(3, 3))
    return u @ w, np.array(t[9:12])


def volume(X, N):
    return float(np.abs(np.linalg.det(X[N[:, 1:4]] - X[N[:, :1]])).sum() / 6)


def off_twin(X, N, node, R=np.eye(3), t=np.zeros(3)):
    """how far the twin's corners of this part lie from the solved solid's skin, mm: [90 % under, worst]"""
    import trimesh
    F = np.sort(np.vstack([N[:, [0, 1, 2]], N[:, [0, 1, 3]], N[:, [0, 2, 3]], N[:, [1, 2, 3]]]), 1)
    q, n = np.unique(F, axis=0, return_counts=True)
    skin = trimesh.Trimesh(X @ R.T + t, q[n == 1], process=False)
    sc = trimesh.load(REPO / "data/meshes" / SET / "px2.glb", force="scene", process=False)
    d = trimesh.proximity.closest_point(skin, np.unique(sc.geometry[sc.graph[node][1]].vertices.round(4), axis=0))[1]
    return [round(float(np.percentile(d, 90)), 3), round(float(d.max()), 3)]


def store(key, name, X, N, U, S, h, source, skip=0.0):
    vm = ccx.von_mises(S)
    k = int(vm.argmax())
    o = settings()["cache"] / key
    o.mkdir(exist_ok=True)
    np.savez_compressed(o / "fields.npz", nodes=X, tets=N.astype(np.int32), body=np.zeros(len(N), int), disp=U, stress=S, vm=vm)
    c = X[N[(N == k).any(1)][:, :4]]
    hp = float(np.mean([np.linalg.norm(c[:, i] - c[:, j], axis=1).mean() for i in range(4) for j in range(i)]))
    r = {"status": "ok", "name": name, "key": key, "where": "winder", "n_nodes": len(X), "n_elements": len(N), "h": h, "h_at_peak": hp, "peak_vm": float(vm[k]), "peak_at": X[k].tolist(), "peak_body": 0,
         "peak_material": "7075-T6", "allowable": YIELD, "u": float(vm[k]) / YIELD, "clamp_skip": 0.0, "convergence": "see docs/screws", "converged": None, "linear": False, "warnings": [], "imported_from": source}
    (o / "result.json").write_text(json.dumps(r, indent=1) + "\n", encoding="utf-8", newline="\n")
    return vm, k


def front():
    row = J(FRONT[0])[FRONT[1]]
    d = settings()["cache"] / row["key"]
    z = np.load(d / "mesh.npz")
    st = frd_steps(next(d.glob("*.frd")), len(z["nodes"]))[-1]
    tets = z["tets"][z["body"] == 0]
    used, inv = np.unique(tets, return_inverse=True)
    X0, S0, U0, inv = z["nodes"][used], st["STRESS"][used], st["DISP"][used], inv.reshape(tets.shape)
    X0 = X0 - [0, 0, X0[:, 2].min()]                                                    # the part's z 0 is its outer face
    X, S, U, N = [], [], [], []
    for k, (a, b) in enumerate(((1, 1), (-1, 1), (1, -1), (-1, -1))):
        X.append(X0 * [a, b, 1])
        U.append(U0 * [a, b, 1])
        S.append(S0 * [1, 1, 1, a * b, b, a])                                          # xx yy zz xy yz zx
        t = inv + k * len(used)
        N.append(t if a * b > 0 else t[:, [0, 2, 1, 3, 6, 5, 4, 7, 9, 8]])
    X, S, U, N = np.vstack(X), np.vstack(S), np.vstack(U), np.vstack(N)
    _, first, back = np.unique(X.round(6) + 0.0, axis=0, return_index=True, return_inverse=True)      # nodes on the two cut planes are one node
    N, X, S, U = back.ravel()[N], X[first], S[first], U[first]
    key = "fs" + hashlib.sha256((row["key"] + "|last|4").encode()).hexdigest()[:14]
    vm, k = store(key, "screw_heads_front", X, N, U, S, 2.6, {"folder": row["key"], "case": FRONT[1], "step": "limb 1.10 mm into the cushion"})
    p = J(REC)["parts"]["FrontLimbHolder"]
    t = np.array(p["instances"][0]["transform"])
    return dict(fe_key=key, case=FRONT[1], folder=row["key"], nodes=len(X), peak_MPa=round(float(vm[k]), 1), peak_at_part=X[k].round(2).tolist(), push_per_cushion_N=row["steps"][-1]["push_N"],
                volume_mm3=[round(volume(X, N), 1), round(p["volume_mm3"], 1)], twin_corners_off_mm=off_twin(X, N, "FrontLimbHolder#1", t[:9].reshape(3, 3).T, t[9:12]), box=[X.min(0).round(2).tolist(), X.max(0).round(2).tolist()])


def main():
    R, T0 = place()
    out = {"label": "simulated (contact solve, friction and screw pull assumed)", "states": {}}
    for state, (file, case) in SRC.items():
        if not file.exists():
            print(state, "not solved yet")
            continue
        row = J(file)
        row = row.get("cases", row)[case]
        d = settings()["cache"] / row["folder"]
        z = np.load(d / "mesh.npz")
        frd = next(d.glob("*.frd"))
        s = frd_steps(frd, len(z["nodes"]))[list(row["steps"]).index("fire")]
        tets = z["tets"][z["body"] == 0]
        used, inv = np.unique(tets, return_inverse=True)
        L, S, U = z["nodes"][used], s["STRESS"][used], s["DISP"][used]
        P = np.column_stack([-(L[:, 0] + 28.0), L[:, 1] - 4.0, -L[:, 2]])               # limb root axes -> part frame (holder_cad/run.py build)
        A = np.diag([-1.0, 1.0, -1.0])
        tens = lambda s: np.array([[s[:, 0], s[:, 3], s[:, 5]], [s[:, 3], s[:, 1], s[:, 4]], [s[:, 5], s[:, 4], s[:, 2]]]).transpose(2, 0, 1)  # noqa: E731
        six = lambda q: np.column_stack([q[:, 0, 0], q[:, 1, 1], q[:, 2, 2], q[:, 0, 1], q[:, 1, 2], q[:, 2, 0]])  # noqa: E731
        TS, X, Q, N = [], [], [], []
        for k, m in enumerate((np.eye(3), np.diag([1.0, 1.0, -1.0]))):                  # the half solved, then its mirror image about the part's middle
            B = R.T @ m @ A                                                             # column form: x_B = B x_local + ...
            X.append((P @ m) @ R + T0)
            Q.append(U @ B.T)
            TS.append(six(B @ tens(S) @ B.T))
            on = np.abs(P[:, 2]) < 1e-6                                                 # nodes on the middle plane: one node for both halves, so the plane is no outside face
            t = np.where(on & (k == 1), np.arange(len(used)), np.arange(len(used)) + k * len(used))[inv.reshape(tets.shape)]
            N.append(t if k == 0 else t[:, [0, 2, 1, 3, 6, 5, 4, 7, 9, 8]])
        assert on.sum() > 100 and abs(X[0][on] - X[1][on]).max() < 1e-6
        X, Q, TS, N = np.vstack(X), np.vstack(Q), np.vstack(TS), np.vstack(N)
        keep, N = np.unique(N, return_inverse=True)                                     # drop the second copy of those nodes
        N, X, Q, TS = N.reshape(-1, 10), X[keep], Q[keep], TS[keep]
        vm = ccx.von_mises(TS)
        assert (keep[: len(used)] == np.arange(len(used))).all() and abs(vm[: len(used)] - ccx.von_mises(S)).max() < 1e-3
        key = "hp" + hashlib.sha256((row["folder"] + "|fire|2").encode()).hexdigest()[:14]
        _, k = store(key, f"screw_heads_rear_{state}", X, N, Q, TS, 3.0, {"folder": row["folder"], "case": case, "step": "fire"})
        out["states"][state] = {"fe_key": key, "case": case, "folder": row["folder"], "nodes": len(X), "peak_MPa": round(float(vm[k]), 1), "peak_at_B": X[k].round(2).tolist(),
                                "volume_mm3": [round(volume(X, N), 1), round(J(REC)["parts"]["RearLimbHolder"]["volume_mm3"], 1)], "twin_corners_off_mm": off_twin(X, N, "RearLimbHolder#1"),
                                "scan": [(q["at"], round(q["MPa"])) for q in row["steps"]["fire"]["holder_scan"][:4]]}
        print(state, out["states"][state])
    out["states"]["front"] = front()
    print("front", out["states"]["front"])
    (HERE / "holder_import.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
