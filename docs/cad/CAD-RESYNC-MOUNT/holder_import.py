"""CAD-RESYNC-MOUNT: puts HOLDER-PINHOLE's slipping-joint solves (their own CalculiX decks, not tools/fe cases) into the tools/fe cache, so the twin's stress
pictures can read them. No new solve: node stresses of the finished .frd files, placed on the crossbow with the holder's transform in the 12-27 CAD read, the half
model completed by its mirror image. Only the holder (body 0) is taken. The right holder is the left one's mirror image about y -0.05.

    python docs/cad/CAD-RESYNC-MOUNT/holder_import.py      -> holder_import.json {state: key, peak}      (cache folder <key>, written once)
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
STUDY = REPO / "docs/dryfire/holder_pinhole/results.json"
SRC = {"dry": (STUDY, "dry:2600:p10fin:60LR20B30:mu50:snug:7075"), "shot": (STUDY, "shot:2600:p10fin:60LR20:mu50:snug:7075")}
YIELD = 460.0


def place():
    t = J(REPO / "data/cad_sync/pending/2026-12-27_resyncmount.json")["parts"]["RearLimbHolder"]["instances"][0]["transform"]
    u, _, w = np.linalg.svd(np.array(t[:9]).reshape(3, 3))
    return u @ w, np.array(t[9:12])


def main():
    R, T0 = place()
    out = {"label": "simulated (contact solve, friction and screw pull assumed)", "states": {}}
    for state, (file, case) in SRC.items():
        if not file.exists():
            print(state, "not solved yet")
            continue
        row = J(file)[case]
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
        k = int(np.argmax(vm))
        el = np.nonzero((N == k).any(1))[0]
        c = X[N[el][:, :4]]
        h = float(np.mean([np.linalg.norm(c[:, i] - c[:, j], axis=1).mean() for i in range(4) for j in range(i)]))
        key = "hp" + hashlib.sha256((row["folder"] + "|fire|2").encode()).hexdigest()[:14]
        o = settings()["cache"] / key
        o.mkdir(exist_ok=True)
        np.savez_compressed(o / "fields.npz", nodes=X, tets=N.astype(np.int32), body=np.zeros(len(N), int), disp=Q, stress=TS, vm=vm)
        r = {"status": "ok", "name": f"holder_pinhole_{state}", "key": key, "where": "winder", "n_nodes": len(X), "n_elements": len(N), "h": 3.0, "h_at_peak": h,
             "peak_vm": float(vm[k]), "peak_at": X[k].tolist(), "peak_body": 0, "peak_material": "7075-T6", "allowable": YIELD, "u": float(vm[k]) / YIELD, "clamp_skip": 0.0,
             "convergence": "see docs/dryfire/holder_pinhole", "converged": None, "linear": False, "warnings": [], "imported_from": {"folder": row["folder"], "case": case, "step": "fire"}}
        (o / "result.json").write_text(json.dumps(r, indent=1) + "\n", encoding="utf-8", newline="\n")
        out["states"][state] = {"fe_key": key, "case": case, "folder": row["folder"], "nodes": len(X), "peak_MPa": round(float(vm[k]), 1), "peak_at_B": X[k].round(2).tolist(),
                                "scan": [(q["at"], round(q["MPa"])) for q in row["steps"]["fire"]["holder_scan"][:4]]}
        print(state, out["states"][state])
    (HERE / "holder_import.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
