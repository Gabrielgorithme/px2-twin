"""DRYFIRE-HITS: STRING-SWING's 30 draws again with the hold-down arm and the parts behind it in the string's way, longer.

    python -m docs.dryfire.hits.study [same | draws | gives] [ms]

`same`   the likely run of docs/dryfire/swing with nothing added: must repeat runs.json.
`draws`  the 30 sets of docs/dryfire/swing/study.py, arm and parts behind on.
`gives`  the same, and the guide and OutPlateV2's top strip bend and move under the string (parts.py): the run to read.
Histories go to scratch/settle/hits/<name>.npz, one record per run to runs.json. Needs scratch/settle as swing/study.py says.
Simulated on assumed inputs."""
from __future__ import annotations

import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

from docs.dryfire.swing import study as W  # puts numba on the path

import numpy as np

HERE = Path(__file__).resolve().parent
OUT = HERE / "runs.json"
SCR = W.S.SCR / "hits"
T_MS = 120.0
LOST = 0.02  # of the energy: a run is read up to where its balance is off by more (swing/study.py takes 0.01 for the string's peak)


def one(name: str, kw: dict, t_ms: float) -> tuple[str, dict]:
    from docs.dryfire.swing.model import Swing, SwingBow

    t0 = time.time()
    kw = dict(kw)
    c = W.S.case(kw.pop("case"))
    b = SwingBow(c["ft"], Swing(**kw))
    r = b.run3(b.solve(b.guess(), b.held_nut()), t_ms)
    bad = np.flatnonzero(~(r["err"] < LOST * r["E0"]))
    n = max(int(bad[0]) - 10, 0) if len(bad) else len(r["err"])
    h, g = r["h"][:n], r["g"][:n]
    sn = r["snap"][:n // 20]
    ns = b.ns
    X, Yy, Z = (sn[:, b.sidx] * 1e3, sn[:, b.sidx + 1] * 1e3, sn[:, b.nq:] * 1e3)
    late = np.arange(len(sn)) * 0.02 > 8.0
    xm = np.where(late[:, None], X[:, :ns], 9e9)
    i, j = np.unravel_index(xm.argmin(), xm.shape)
    rec = dict(valid_to_ms=round(n / 1000, 1), within_1_percent_to_ms=round(int(np.flatnonzero(~(r['err'] < 0.01 * r['E0']))[0]) / 1000 if (r['err'] >= 0.01 * r['E0']).any() else n / 1000, 1), err_J=float(r["err"][:n].max()), string_cam_N=float(h[:, 10].max()),
               furthest_back=dict(x_mm=float(X[i, j]), y_mm=float(Yy[i, j]), z_mm=float(Z[i, j]), t_ms=i * 0.02),
               passes_below_x=dict(), highest_mm=float(Z[late].max()), arm_max_lift_deg=float(np.degrees(g[:, 11].max())), seconds=0.0)
    for lim in (-155, -170, -180, -200, -226, -242, -306, -378):
        m = np.flatnonzero(late & (X[:, 0] < lim))
        if len(m):
            q = m[0]
            rec["passes_below_x"][str(lim)] = dict(t_ms=q * 0.02, z_mm=float(Z[q, 0]), back_mps=float((X[q - 1, 0] - X[min(q + 1, len(X) - 1), 0]) / 0.04))
    SCR.mkdir(parents=True, exist_ok=True)
    H = r["hits"][:n]
    rows = np.flatnonzero(H[:, :, 2].any(1))
    np.savez_compressed(SCR / (W.slug(name) + ".npz"), h=h[:, [0, 10]].astype(np.float32), g=g.astype(np.float32), rows=rows, hits=H[rows], bend=r['bend'][:n:4], err=r['err'][:n:20].astype(np.float32), ys=b.stn[:, 0], ns=ns,
                        snap=X.astype(np.float32), snap_y=Yy.astype(np.float32), snap_z=Z.astype(np.float32))
    rec["seconds"] = round(time.time() - t0)
    return name, json.loads(json.dumps(rec, default=float))


def main(what: str, t_ms: float) -> None:
    db = json.loads(OUT.read_text(encoding="utf-8")) if OUT.is_file() else {"label": "simulated on assumed inputs; mm, ms, N"}

    def save():
        OUT.write_text(json.dumps(db, indent=1) + "\n", encoding="utf-8", newline="\n")
    if what == "same":
        old = json.loads((HERE.parent / "swing" / "runs.json").read_text(encoding="utf-8"))["likely"]
        a, new = W.one("likely", W.BASE, 60.0)
        db["same"] = dict(what="swing's likely run repeated with nothing added: largest difference in any stored force, N",
                          N=max(abs(old[k][0] - new[k][0]) for k in old if k.endswith(("_first", "_later"))), deck_push_N=[old["deck_push_N"], new["deck_push_N"]])
        save()
        print(db["same"])
        return
    todo = {}
    for n, k in ({"likely": W.BASE} | {n: k for n, k in W.draws().items() if "no contact" not in n}).items():
        m = n if what == "draws" else n + ", gives"
        if m not in db:
            todo[m] = k | dict(behind=True, gives=what == "gives")
    with ProcessPoolExecutor(4) as ex:
        for f in as_completed([ex.submit(one, n, k, t_ms) for n, k in todo.items()]):
            n, r = f.result()
            db[n] = r
            save()
            f = r["furthest_back"]
            print(f"{n:18s} back {f['x_mm']:7.1f} z {f['z_mm']:5.1f} y {f['y_mm']:5.1f} t {f['t_ms']:5.1f} arm {r['arm_max_lift_deg']:6.1f} zmax {r['highest_mm']:.0f} ok to {r['valid_to_ms']} err {r['err_J']:.3f} {list(r['passes_below_x'])} {r['seconds']}s", flush=True)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "draws", float(sys.argv[2]) if len(sys.argv) > 2 else T_MS)
