"""CAM-FEET: solves of the shapes of shape.py at the settled dry-fire loads (DRYFIRE-SETTLE) and the 190 gr shot, on Winder; CAM-TRACKS' model unchanged.

  cable  string 150 / cable 5050 N, axle 4750 N   the instant the cable peaks (the string is nearly slack then)
  neck   string 2630 / cable 2170 N, axle 3600 N  the instant the string peaks at its own post
  shot   CAM-DRYPROOF's 190 gr shot, string 646 / cable 1416 N
  python -m docs.cam_feet.run fe scr|mid|fine cable|neck|shot u1 ...   -> fe.json     (each level refines where the one before found its peaks)
  python -m docs.cam_feet.run clear|price u1 ...                       -> clear.json, price.json
"""
import json
import sys
from pathlib import Path

from docs.cam_dryproof import clear, price, run_fe
from docs.cam_feet.shape import step_of

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
LOADS = {"cable": (150.0, 5050.0, 4750.0), "neck": (2630.0, 2170.0, 3600.0)}
SEED = {"c2": "c1", "n1": "z2"}                                                         # solved before on this nearly equal shape: its peaks only place the balls of the first mesh


old = clear.step_of


def fe(level, tag, shapes):
    run_fe.step_of = run_fe.R.step_of = step_of
    run_fe.CKPT, run_fe.MAX_NODES, run_fe.wait_for_memory = REPO / f"scratch/cf/ckpt_{level}_{tag}.json", 250_000, lambda gb: None
    solve = run_fe.fe.checkpoint_solve
    run_fe.fe.checkpoint_solve = lambda *a, **k: solve(*a, **dict(k, where="winder"))
    if tag in LOADS:
        tp, ts, pin = LOADS[tag]
        run_fe.R.LOADS["x"] = ("dry_fire_EA300_b", dict(Tp_N=tp, Ts_N=ts, axle_sim_N=pin))
        run_fe.load_case = lambda t, s: run_fe.R.load_case("x")
    out = HERE / "fe.json"
    for s in shapes:
        # the solver refines where every earlier row of its file peaked: hand it this load's rows only (the shot: the cable's)
        tmp = REPO / f"scratch/cf/fe_{s}_{tag}_{level}.json"
        d = json.loads(out.read_text(encoding="utf-8")) if out.exists() else {}
        near = "cable" if tag == "shot" else tag
        rows = {k: v for k, v in d.items() if k.startswith(f"{s}_{near}_")}
        if s in SEED:
            q = dict(d[f"{SEED[s]}_{near}_mid"])
            q["peaks"] = [v for v in q["peaks"] if v["at_part"] != [-13.667, 15.597, -0.601]]        # c1's own notch, gone on c2
            rows.setdefault(f"{s}_{near}_{'mid' if level == 'fine' else 'scr'}", q)
        tmp.write_text(json.dumps(rows), encoding="utf-8", newline="\n")
        run_fe.OUT = tmp
        run_fe.solve(level, tag, s)
        new = json.loads(tmp.read_text(encoding="utf-8"))
        d = json.loads(out.read_text(encoding="utf-8")) if out.exists() else {}
        d.update({k: v for k, v in new.items() if k.startswith(f"{s}_{tag}_{level}")})
        out.write_text(json.dumps(d, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    what = sys.argv[1]
    if what == "fe":
        fe(sys.argv[2], sys.argv[3], sys.argv[4:])
    elif what == "price":
        price.step_of, price.OUT = step_of, HERE / "price.json"
        sys.argv = ["price", *sys.argv[2:]]
        price.main()
    elif what == "clear":
        clear.step_of, clear.__file__ = lambda t: old(t) if t == "today" else step_of(t), str(HERE / "clear.py")
        for t in sys.argv[2:]:
            clear.main(t)
