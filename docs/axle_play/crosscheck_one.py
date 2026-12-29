"""AXLE-PLAY step 4 / AXLE-PRESS-CHECK: one CalculiX case of LIMB-PRESS's opened pocket on Winder, in its own file, so that both can wait in the queue at once.

The clamp is the one Gabriel picked on 2026-12-28: AXLE-CAP-FLUSH's solid one (closed_clamp.step, one metal round the axle, its pocket already opened 0.10).
"capped" takes LIMB-PRESS's clamp with the separate cap instead (the shape of press.json). Loads, limb, holds and mesh sizes are pocket.py's.

    python -m docs.axle_play.crosscheck_one shot [solid|capped] [winder|local]     -> crosscheck_shot.json     (and dry; capped: crosscheck_shot_capped.json)
    python -m docs.axle_play.crosscheck_one mesh              mesh only: node count, held and loaded areas
    python -m docs.axle_play.crosscheck_one own               LIMB-PRESS's own solver on the solid clamp -> crosscheck_own.json
    python -m docs.axle_play.crosscheck_one judged            same, on the cases LIMB-PRESS judges -> crosscheck_judged.json"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

from docs.limb_press import ccx
from docs.limb_press import press as S
from docs.limbclamp_one import pocket as P
from tools import fe

HERE = Path(__file__).resolve().parent
SOLID = HERE.parents[1] / "docs/axle_cap_flush/closed_clamp.step"
EXPECT = dict(expect_s=2700, peak_gb=5.0)      # said to Winder's queue; from pocket.json's 0.7 mesh


def solid(occ, lead=None, lower=False):
    v = [x for x in occ.importShapes(str(SOLID)) if x[0] == 3]
    assert len(v) == 1
    return v


def build(gmsh):
    """pocket.py's build with the solid clamp in place of its new one"""
    keep, P.clamp = P.clamp, solid
    try:
        P.build(gmsh, "new")
    finally:
        P.clamp = keep


def case(state, shape="solid", mesh=0.7):
    c = ccx.case("open", state, mesh)
    if shape == "solid":
        c["name"] = c["name"].replace("open", "solid")
        c["geometry"] = dict(py="docs.axle_play.crosscheck_one:build", args={}, cache_tag="solid_" + hashlib.sha256(SOLID.read_bytes().replace(b"\r\n", b"\n")).hexdigest()[:12])
    return c


def ref(state):
    return json.loads((S.HERE / "press.json").read_text(encoding="utf-8"))["cases"][f"opened|{state}|mu 0.15|isotropic 37 GPa, as pocket.py"]


def write(name, out):
    (HERE / name).write_text(json.dumps(out, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")


def solve(state, shape="solid", where="winder"):
    from tools.fe import ccx as run
    plain = run.run_ccx
    run.run_ccx = lambda inp, where, t, hint=None: plain(inp, where, t, hint={**(hint or {}), **EXPECT})
    try:
        r = fe.solve(case(state, shape), where=where, timeout_s=7000, quiet=True)
    finally:
        run.run_ccx = plain
    m, q = S.from_ccx(r["key"]), ref(state)
    f = q["axle_wall_N"] / m["axle_wall_N"]
    out = dict(label="simulated", clamp=shape, key=r["key"], n_nodes=r["n_nodes"], solve_s=r["solve_s"], warnings=r["warnings"], equilibrium_error_pct=r["reaction_audit"]["equilibrium_error_pct"],
               spots=P.post(r), means=m, mean_1mm_MPa={k: dict(press_json=q["mean_1mm"][k], calculix=m["mean_1mm"][k], calculix_scaled=round(m["mean_1mm"][k] * f, 1)) for k in ("MPa", *S.SPOTS)})
    write(f"crosscheck_{state}{'' if shape == 'solid' else '_' + shape}.json", out)
    print("DONE", state, shape, out["mean_1mm_MPa"], flush=True)


def mesh_only():
    from tools.fe.case import normalise
    from tools.fe.mesh import build_mesh, faces_or_fail
    for shape in ("capped", "solid"):
        c = normalise(case("shot", shape))
        m, _ = build_mesh(c, c["h"], list(c["refine"]))
        area = lambda q: round(float(m.bf_area[faces_or_fail(m, q, "x")].sum()), 1)  # noqa: E731
        print(shape, len(m.nodes), "nodes; held mm2", area(c["fix"][0]["on"]), "loads", [area(q["on"]) for q in c["loads"]], "contacts", [(area(q["slave"]), area(q["master"])) for q in c["contacts"]], flush=True)


def on_own(rows, name):
    """LIMB-PRESS's solver on the capped clamp (must give press.json back) and on the solid one; rows: (label, limb, k, friction)"""
    out, keep = dict(label="simulated"), S.clamp
    for label, mat, k, mu in rows:
        L = S.build_limb(k, mat)
        for shape, body in (("capped", "new"), ("solid", "solid")):
            S.clamp = keep if shape == "capped" else solid
            try:
                C = S.on_limb(L, S.build_clamp(body, 1.4))
            finally:
                S.clamp = keep
            for st in ("shot", "dry"):
                p, q, _ = S.contact(L, C, S.gap(L, **S.SHAPES["opened"][1]), st, mu=mu)
                key = f"{shape}|{st}{label}"
                out[key] = S.report(L, p, q, C)
                print(key, out[key]["mean_1mm"], flush=True)
    write(name, out)


def own():
    on_own([("", "iso", 1.0, 0.15)], "crosscheck_own.json")


def judged():
    """the values LIMB-PRESS judges: limb with its real stiffness across the fibres, coarse and fine"""
    on_own([(f"|mu {mu}{t}", "nom", k, mu) for t, k in (("", 1.0), ("|fine", 0.75)) for mu in (0.0, 0.15)], "crosscheck_judged.json")


if __name__ == "__main__":
    {"mesh": mesh_only, "own": own, "judged": judged}.get(sys.argv[1], lambda: solve(*sys.argv[1:]))()
