"""PLATE-BAR-FIT: the inner middle plate (MidPlateV2) beside the cable bar, before against after the trim -> strength.json. Simulated, linear elastic; one density, two for the latched load (u over 0.6).

Three loads, on the plate alone (the loads of its last studies and of the plate beside it):
  latched   600 N at the nut, friction 0.30: the three latch pins push on their holes (PLATE-TRIM-CAD). Held behind the trimmed edge, x < -245, so the
            whole push of one side goes through the trimmed part (share 0.5 per side on this one plate of three: assumed, upper bound)
  lever     the lever's pivot at the rear stop (PLATE-TRIM-CAD), same share, held at the three latch pin holes: again all of it goes past the edge
  carriage  MID-BR's cocking load, held at the four rear holes, the case of the plate's own picture (CAD-RESYNC-BOW/plate_solve.py), without the outer plate
    python docs/cad/PLATE-BAR-FIT/strength.py            (eight solves, two at a time)"""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path[:0] = [str(REPO), str(REPO / "docs/fe/crosscheck")]
from docs.fe.handle import fe_handle as H  # noqa: E402
from px2_twin.core.allowables import FATIGUE_7075_25K_MPA as ALLOW  # noqa: E402
from tools import fe  # noqa: E402

M = [0, 1, 0, -235.886735, 0, 0, -1, 7.5, -1, 0, 0, 0]          # part -> frame B, read in PX2.SLDASM 2027-01-02
LATCH = [H.NUT_C, H.SEAR_C, H.TRIG_C]
bore = lambda c: fe.cyl([c[0], 6.5, c[1]], [0, 1, 0], 1.5, tol=0.08, centroid=True)  # noqa: E731


def plate(gmsh, step=""):
    occ = gmsh.model.occ
    occ.affineTransform(occ.importShapes(str(HERE / step)), M)
    occ.synchronize()


def case(kind, tag):
    kind, fine = kind.split(" ")[0], "fine" in kind
    at = lambda c, r, h: dict(at=[c[0], 6.5, c[1]], r=r, h=h)  # noqa: E731
    refine = [at(c, 3.0, 0.4) for c in (*LATCH, H.LEVER_C)] + [at(c, 3.0, 0.35) for c in ((-226.5, 13.3), (-223.5, 14.8), (-219.5, 17.0), (-216.0, 14.5))]
    if kind == "latched":
        lp = H.latch_pin_forces("600_mu030")
        loads = [fe.bearing(bore(c), [H.SIDE_SHARE * lp[k][0], 0.0, H.SIDE_SHARE * lp[k][1]]) for c, k in zip(LATCH, ("nut_pin", "sear_pin", "trig_pin"))]
        fix = [fe.fix({"box": [[-266, 5, -20], [-245, 8, 14]]})]
    elif kind == "lever":
        f = -np.asarray(H.hand_force()["rear_stop_E40"]["R_piv_vec_N"], float) * H.SIDE_SHARE
        loads, fix = [fe.bearing(bore(H.LEVER_C), [float(f[0]), 0.0, float(f[1])])], [fe.fix([bore(c) for c in LATCH])]
    else:
        import mid_br as MB
        c = MB.pick_case(True, final_cad=True)
        loads = [{**q, "on": {k: v for k, v in q["on"].items() if k != "body"}} for q in c["loads"]]
        refine += [b for b in c["refine"] if b["r"] == 2.5]
        fix = [fe.fix([bore(x) for x in (*LATCH, H.LEVER_C)])]
    if fine:
        refine = [dict(q, h=0.24) if q["h"] == 0.35 else q for q in refine]        # the trimmed edge only
    return dict(name=f"platebar_{kind}_{tag}" + "_fine" * fine, geometry={"py": "docs.cad.PLATE-BAR-FIT.strength:plate", "cache_tag": "b1" if tag == "before" else "redraw", "args": {"step": f"plate_{tag}.step"}},
                material="7075-T6", allowable=ALLOW, converge=False, h=1.6, refine=refine, fix=fix, loads=loads)


def post(r):
    f = r.fields()
    X, vm = f["nodes"], f["vm"]
    at = lambda m: {"MPa": round(float(vm[m].max()), 1), "u": round(float(vm[m].max()) / ALLOW, 3), "at_B": X[m][vm[m].argmax()].round(2).tolist()}  # noqa: E731
    d = lambda c: np.hypot(X[:, 0] - c[0], X[:, 2] - c[1])  # noqa: E731
    rear, holes = (X[:, 0] > -243) & (X[:, 0] < -182), np.min([d(c) for c in (*LATCH, H.LEVER_C)], 0) < 2.2
    edge = (X[:, 0] > -230) & (X[:, 0] < -210) & (X[:, 2] > 12.95) & (d((-216.0, 13.2)) > 1.05)
    return {"fe_key": r.key, "the trimmed edge": at(edge), "stop pin's hole under it": at(d((-216.0, 13.2)) < 1.05), "rear of the plate, outside the pin holes": at(rear & ~holes),
            "pin holes": at(holes), "nodes": len(X), "equilibrium_ok": bool(r.reaction_audit.get("equilibrium_ok")), "warnings": list(r.warnings or [])}


if __name__ == "__main__":
    J = [(k, t) for k in ("latched", "lever", "carriage", "latched fine") for t in ("before", "after")]
    if len(sys.argv) > 1:                                     # one case in a process of its own: gmsh is not thread safe
        print(json.dumps(post(fe.solve(case(*J[int(sys.argv[1])]), quiet=True))))
        sys.exit()
    out = {"_allowable": f"7075-T6 fatigue at 25 000 cycles, {ALLOW:g} MPa, assumed (px2_twin/core/allowables.py)", "_label": "simulated, one density, latched also on a finer mesh; loads and holds: strength.py"}
    for i in range(0, len(J), 2):
        ps = [subprocess.Popen([sys.executable, __file__, str(j)], stdout=subprocess.PIPE, text=True, cwd=REPO) for j in (i, i + 1)]
        for (k, t), p in zip(J[i:i + 2], ps):
            o = p.communicate()[0]
            assert p.returncode == 0, (k, t)
            out[f"{k} {t}"] = json.loads(o.strip().splitlines()[-1])
            print(k, t, json.dumps(out[f"{k} {t}"]), flush=True)
    (HERE / "strength.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
