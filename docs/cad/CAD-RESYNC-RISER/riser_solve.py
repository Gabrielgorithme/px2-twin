"""CAD-RESYNC-RISER: his RiserLeft saved 12-30 (R6 window corner, its real 1 mm rims) for the twin's stress pictures and the Effort row.

    python docs/cad/CAD-RESYNC-RISER/riser_solve.py latched shot dry_a dry_b dry_d      -> riser_solve.json      (Winder, linear, cached)

Supports, loads and holes are docs/cad/CAD-RESYNC-BOW/limb_root_solve.py's; the 10 mm pin takes 80 % of the push along the limb (POST-SWING; 60 % before, which took friction off twice).
latched, shot: the pushes the last pictures had (limb_root.json). dry: the string's pull alone, nine dry fires in ten (POST-SWING load.json "pull_nine_in_ten"): the post's push comes at another instant.
Meshes of the dry fire, RISER-CORNER-CAD's: a both window corners fine (0.30 / 0.25 mm), b the corner by the body at 0.18, d the neighbour window's corner at 0.16. Simulated on assumed inputs."""
import hashlib
import importlib
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))
from docs.dryfire.swing.posts import riser as R  # noqa: E402
from tools import fe  # noqa: E402

C = importlib.import_module("docs.cad.RISER-CORNER-CAD.solve")
L, OUT = R.L, HERE / "riser_solve.json"
STEP, RECORD = "docs/cad/CAD-RESYNC-RISER/steps/RiserLeft.step", "data/cad_sync/pending/2026-12-30_resyncriser.json"
RECORD = RECORD if (REPO / RECORD).exists() else RECORD.replace("pending", "records")
SPOTS = {"window corner by the body": ((-287.0, 26.0), 5.5), "neighbour window's corner": ((-278.4, 23.6), 2.6), "10 mm pin's hole (smooth push, reads high)": ((-330.19, 65.05), 5.5), "front 5 mm pin's hole": ((-263.07, 73.82), 3.2)}


def loads(n):
    if n != "dry":
        return json.loads((HERE.parent / "CAD-RESYNC-BOW/limb_root.json").read_text(encoding="utf-8"))["loads"][n]
    q = json.loads((REPO / "docs/dryfire/swing/posts/load.json").read_text(encoding="utf-8"))["pull_nine_in_ten"]
    return dict(post=q["post"], cushion=q["cushion"], rear=q["rear"], limb_end=q["along"], unit="N per limb", source="docs/dryfire/swing/posts/load.json pull_nine_in_ten")


def case(name):
    n, _, m = name.partition("_")
    real, L.PIN_SHARE = L.J, R.SHARE
    L.J = lambda p: {"loads": {n: loads(n)}} if Path(p).name == "limb_root.json" else real(p)
    try:
        c = L.riser_case(n)
    finally:
        L.J = real
    if m:
        c = {**C.case("along", m), "loads": [f for f in c["loads"] if max(abs(x) for x in f.get("bearing") or f["force"]) > 1e-9], "allowable": 460.0}
    c |= dict(name=f"resync_riser_{name}", geometry={"py": "docs.cad.CAD-RESYNC-BOW.limb_root_solve:riser_build", "args": {"riser": STEP, "record": RECORD}, "cache_tag": "rr1"})
    return c


def main():
    out = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
    out.update(label="simulated on assumed inputs, linear", step=STEP, step_sha256=hashlib.sha256((REPO / STEP).read_bytes()).hexdigest(), pin_share=R.SHARE)
    for name in sys.argv[1:]:
        r = fe.solve(case(name), timeout_s=3600)
        f = r.fields()
        X, T, vm = f["nodes"], f["tets"], f["vm"]
        held = ((X[:, 1] < 19.6) & (np.abs(X[:, 2] - 23) < 0.6) & (X[:, 0] > -309)) | ((X[:, 1] < 20.5) & (np.abs(X[:, 2] - 27) < 0.6) & (X[:, 0] > -309))      # as RISER-CORNER-CAD read_u.py
        spots = {}
        for k, (at, rad) in SPOTS.items():
            i = np.flatnonzero((np.linalg.norm(X[:, :2] - np.array(at), axis=1) < rad) & ~held)
            j = i[vm[i].argmax()]
            spots[k] = [round(float(vm[j]), 1), X[j].round(2).tolist()]
        j = int(np.where(held, vm, 0).argmax())
        out.setdefault("cases", {})[name] = dict(key=r.key, loads=loads(name.split("_")[0]), nodes=len(X), volume_mm3=round(float(np.abs(np.linalg.det(X[T[:, 1:4]] - X[T[:, :1]])).sum() / 6), 1), peak_vm_MPa=round(r.peak_vm, 1),
                                                 peak_at=[round(x, 2) for x in r.peak_at], spots_MPa=spots, held_edge_not_read=[round(float(vm[j]), 1), X[j].round(2).tolist()], converged=r.get("converged"), change_pct=r.get("change_pct"),
                                                 equilibrium=(r.get("reaction_audit") or {}).get("equilibrium_ok"), warnings=[w[:300] for w in r.get("warnings") or []])
        OUT.write_text(json.dumps(out, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")
        print(name, json.dumps(out["cases"][name], default=float), flush=True)


if __name__ == "__main__":
    main()
