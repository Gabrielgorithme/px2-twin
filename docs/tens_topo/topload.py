"""BAR-TOP-LOAD: the knob hole of the final bar at the strongest dry fire (5350 N) over the knob sizes, spigot plays and screw pulls his build sheet allows; and the knob's screw on this bar. Simulated on assumed loads.

Models are judge.py's (`contact`: whole half bar; `tip`: arm cut 16.5 mm behind the knob, hole's edge meshed fine). Here the bar is always Tensioner_final.step and its hole keeps D13.02: play is taken off or added on the spigot, as he makes it.
Build sheet (docs/dryfire/knob_b/README.md, BUILD_STRINGS.md section 4): floor D16.6 to 19.0, play 0 to 0.02 on the diameter, 4 N.m = 2.8 to 4.2 kN of pull (K 0.24 to 0.16 assumed).

    python -m docs.tens_topo.topload whole <floor>,<play on D, um>,<delta, um>,<Ts> ...
    python -m docs.tens_topo.topload tip <floor>,<play>,<delta>,<Ts>:<mm>[:<deg from the pull>] ...      hangs on the whole solve of the same load (floor 16.6, play 20, delta 30)
    python -m docs.tens_topo.topload screw <mm> [<floor>]    old bar against final bar, nominal stress as docs/dryfire/knob_mesh/judge.py
    python -m docs.tens_topo.topload gather                 scratch/topload/*.json -> topload.json
delta: how much too high the screw's cone is drawn: its pull (30 -> 4.2 kN)."""
from __future__ import annotations

import json
import os
import sys

import numpy as np

from docs.tens_topo import judge as J

B, P, S, REPO = J.B, J.P, J.S, J.REPO
OUT, TMP = B.HERE / "topload.json", REPO / "scratch/topload"
RH, ZF = 6.51, 16.5                                              # the hole as drawn; where its flare starts
LONG = 15.5                                                     # where the flare of Tensioner_flare.step starts
SHAPE = "final"
WHERE = os.environ.get("TOPLOAD_WHERE", "winder")              # or local: a second lane, behind tools/fe's memory gate


def joint(spec, hole=RH):
    """knob_b/model.py's case for one fit and load."""
    from docs.dryfire.knob_b import model as K
    floor, play, delta, Ts = (float(q) for q in spec.split(","))
    gap = play / 2000
    K.CASES["TL"] = dict(K.C0, geo=dict(floor=floor, spig=round(hole - gap, 5), gap=round(gap, 5), delta=delta / 1000), Ts=Ts)
    return K.case("TL")


def label(spec):
    return spec.replace(".", "p").replace(",", "_").replace(":", "_").replace(" ", "").replace("@", "_").replace("~", "_")


def screw_section(f, z0=14.2, z1=14.95):
    """Pull (N), bending (N.mm, two axes), shear (N) of the screw's round section just below its first thread."""
    X, t = f["nodes"], f["tets"]
    q = X[t[:, :4]]
    vol, mid, sig = np.abs(np.linalg.det(q[:, 1:] - q[:, :1])) / 6, q.mean(1), f["stress"][t[:, :4]].mean(1)
    m = (f["body"] == 2) & (mid[:, 2] > z0) & (mid[:, 2] < z1)
    w, A, d = vol[m] / vol[m].sum(), np.pi * (5.06 / 2) ** 2, mid[m][:, :2] - S
    return [float(w @ sig[m, 2] * A), *[float((w * sig[m, 2]) @ d[:, i] * A) for i in (0, 1)], float(w @ sig[m, 4] * A), float(w @ sig[m, 5] * A)]


def last(r):
    from docs.dryfire.knob_b import model as K
    return K.T.sc.increments(r)[-1]


def put(kind, spec, row):
    TMP.mkdir(parents=True, exist_ok=True)
    (TMP / f"{kind}_{label(spec)}.json").write_text(json.dumps({"kind": kind, "spec": spec, "row": row}, default=float), encoding="utf-8", newline="\n")
    print("DONE", kind, spec, json.dumps(row, default=float), flush=True)


def whole_case(spec):
    c = joint(spec)
    c["name"] = "TLW_" + label(spec)
    c["geometry"] = {"py": "docs.tens_topo.judge:contact_geometry", "cache_tag": "j1", "args": dict(c["geometry"]["args"], shape=SHAPE, sha=J.sha(SHAPE))}
    c["refine"] = c["refine"] + J.spots(SHAPE, False)
    return c


def whole(spec):
    from tools import fe
    r = fe.solve(whole_case(spec), where=WHERE, timeout_s=5400, quiet=True)
    t, f = last(r)
    on = np.isin(np.arange(len(f["nodes"])), np.unique(f["tets"][f["body"] == 1]))
    put("whole", spec, dict(key=r["key"], load_fraction=t, nodes=r["n_nodes"], equilibrium_error_pct=r["reaction_audit"].get("equilibrium_error_pct"), warnings=r["warnings"],
                            knob_moves_mm=f["disp"][on].mean(0).round(3).tolist(), screw_section=screw_section(f)))


def tip_case(spec):
    from docs.dryfire.knob_mesh import edge as E
    from tools import fe
    fit, h, *at = spec.split(":")
    fit, _, trial = fit.partition("@")                           # @bridge~r8h3: another flare, cut here into that STEP; @flare: the STEP that has it; @mu0.1: friction at all three contacts; @D12: hole and spigot that much slimmer (12.02 in the bar)
    c, Ts, shape, flare = joint(fit), fit.split(",")[3], SHAPE, {}
    if trial.startswith("mu"):
        c["contacts"] = [dict(q, mu=float(trial[2:])) for q in c["contacts"]]
    elif trial.startswith("D"):
        rh = float(trial[1:]) / 2 + 0.01
        c, flare = joint(fit, rh), {"hole": rh, "mouth": 6.0, "flare": 2.5}
    elif trial == "flare":                                       # the finished STEP with the longer flare, nothing cut here
        shape = trial
    elif trial:
        shape, rh = trial.split("~r")
        flare = dict(zip(("mouth", "flare"), map(float, rh.split("h"))))
    key = fe.case_key(whole_case(f"16.6,20,30,{Ts}"))
    old, E.ZE, E.RH = (E.ZE, E.RH), LONG if shape == "flare" else 19.0 - flare.get("flare", 19.0 - ZF), flare.get("hole", RH)
    try:
        e = E.case("small_dry", float(h), float(at[0]) if at else None)
    finally:
        E.ZE, E.RH = old
    c["name"] = "TLT_" + label(spec)
    c["geometry"] = {"py": "docs.tens_topo.topload:slim_geometry" if "hole" in flare else "docs.tens_topo.judge:tip_geometry", "cache_tag": "t1", "args": dict(c["geometry"]["args"], shape=shape, sha=J.sha(shape), **flare)}
    c["fix"] = [fe.fix_field(fe.plane("y", J.YC, body=0), key, body=0)]
    c["fields"], c["refine"] = c["fields"] + e["fields"], e["refine"]
    return c


def slim_geometry(gmsh, shape, hole, mouth, flare, sha="", **g):
    """tip_geometry with another hole in the same outside: his hole filled from its floor to the arm's top, then cut again at radius `hole` with its flare."""
    from docs.dryfire.knob_b import model as K
    occ = gmsh.model.occ

    def bar(q):
        w = occ.intersect(J.half(q, shape), [(3, occ.addBox(-260, J.YC, 0, 100, 60, 40))])[0]
        w = occ.fuse(w, [(3, occ.addCylinder(*K.S, 13.0, 0, 0, K.Z1 - 13.0, 7.3))])[0]
        r, z = hole + mouth, K.Z1 - flare
        tool = occ.cut([(3, occ.addCylinder(*K.S, z, 0, 0, flare + 0.2, r - np.sqrt(mouth**2 - (flare + 0.2) ** 2)))], [(3, occ.addTorus(*K.S, z, r, mouth))])[0]
        return K.M.one(occ.cut(w, tool)[0], "tip")
    old, K.M.bar = K.M.bar, bar
    try:
        K.knob(gmsh, **g)
    finally:
        K.M.bar = old


def read_hole(f, zf=ZF, rh=RH):
    """Highest bar node of the hole's upper half on each flank, and the highest stress at set depths into the metal from the line where the flare starts."""
    from docs.dryfire.knob_mesh import edge as E
    from docs.dryfire.knob_mesh import thread as TH
    from tools.fe import ccx
    X, v = f["nodes"], f["vm"]
    on = np.zeros(len(X), bool)
    on[np.unique(f["tets"][f["body"] == 0])] = True
    on &= (np.hypot(*(X[:, :2] - S).T) < 9) & (X[:, 2] > 14)
    d = X[:, :2] - S
    a = np.degrees(np.arctan2(d[:, 1], d[:, 0]) - np.arctan2(E.D[1], E.D[0])) % 360
    o = {}
    for k, m in (("flank at 280 deg", on & (a > 180)), ("flank at 80 deg", on & (a <= 180))):
        i = np.flatnonzero(m)[v[m].argmax()]
        o[k] = [round(float(v[i]), 1), round(float(a[i]), 1), *X[i].round(2).tolist()]
    old, E.ZE, E.RH = (E.ZE, E.RH), zf, rh
    try:
        for q in (0.065, 0.13, 0.41):
            pts = E.round_edge(q)
            s, g = ccx.von_mises(TH.stress_at(f, pts, 0)), np.array([E.angle(p) for p in pts])
            o[f"at {q} mm, 280 / 80 deg"] = [round(float(s[g > 180].max()), 1), round(float(s[g <= 180].max()), 1)]
    finally:
        E.ZE, E.RH = old
    bar = np.isin(np.arange(len(X)), np.unique(f["tets"][f["body"] == 0]))
    for k, m in (("hole's floor and screw's seat", bar & (np.hypot(*d.T) < 9) & (X[:, 2] <= 14)), ("bar beside the knob", bar & (np.hypot(*d.T) >= 9) & (X[:, 1] > J.YC + 4))):
        i = np.flatnonzero(m)[v[m].argmax()]
        o[k] = [round(float(v[i]), 1), *X[i].round(2).tolist()]
    over = on & (v > 460)
    o["over 460 MPa, mm into the wall, along z"] = [round(float((np.hypot(*d[over].T) - rh).max()), 3), round(float(np.ptp(X[over][:, 2])), 3)] if over.any() else None
    return o


def tip(spec):
    from tools import fe
    c = tip_case(spec)
    r = fe.solve(c, where=WHERE, timeout_s=3600, quiet=True)
    t, f = last(r)
    put("tip", spec, dict(key=r["key"], driver=c["fix"][0]["field_key"], load_fraction=t, nodes=r["n_nodes"], equilibrium_error_pct=r["reaction_audit"].get("equilibrium_error_pct"), warnings=r["warnings"], **read_hole(f, LONG if c["geometry"]["args"]["shape"] == "flare" else 19.0 - c["geometry"]["args"].get("flare", 19.0 - ZF), c["geometry"]["args"].get("hole", RH)),
                          highest_knob_node=round(float(f["vm"][np.unique(f["tets"][f["body"] == 1])].max()), 1), screw_section=screw_section(f)))


# the whole solves on the old bar (knob_b/results.json, knob_mesh/whole.json) at this script's mesh sizes: squeeze alone, 2070 N, 5050 N
OLD = {"16.6": ("5dc86af4e3d26ea6", "M_ring", "f72e4d72a1485efa"), "19.0": ("M_big_clamp", "M_big_ring", "b69f8a7784272f94")}
STEPS = {"squeeze alone": 1, "shot with ringing": 2070, "dry fire": 5050}


OLD_CUTS = {"16.6": ("small_clamp_coarse", "small_ring", "small_dry_coarse"), "19.0": ("big_clamp", "big_ring", "big_dry_coarse")}      # thread.py's names: its cut-outs are in the cache


def screw(h=0.0375, floors=tuple(OLD)):
    """Screw just below its first thread by KNOB-B-MESH's own method and limits (thread.py's cut-out, judge.py `screw`), old bar and final bar alike. A whole solve's own screw is too coarse to read its bending.
    2070 N is the 1520 N shot with more ringing than any place of either bar shows (1.354 old, 1.32 final)."""
    from docs.dryfire.knob_mesh import judge as KJ
    from docs.dryfire.knob_mesh import thread as TH
    from tools import fe
    done = {}
    for p in TMP.glob("whole_*.json"):
        q = json.loads(p.read_text(encoding="utf-8"))
        done[q["spec"]] = q["row"]["key"]
    for floor in floors:
        old = OLD[floor]
        for who, keys in {"old bar": [TH.W(k) if k.startswith("M_") else k for k in old], "final bar": [done.get(f"{floor},20,30,{t}") for t in STEPS.values()]}.items():
            if None in keys:
                print("not solved yet:", who, floor)
                continue
            cut = []
            for what, k in zip(STEPS, keys):
                n = f"fin{floor[:2]}_{what[:2]}" if who[0] == "f" else OLD_CUTS[floor][list(STEPS).index(what)]
                if who[0] == "f":
                    TH.DRIVERS[n] = (k, dict(floor=float(floor)))
                cut.append(fe.solve(TH.case(n, h), where="local", timeout_s=1500, quiet=True)["key"])
            put("screw", f"{who}, floor {floor}, cut-out at {h} mm", dict(whole_solves=keys, cut_outs=cut, **KJ.screw(*cut), thread_dry_MPa_at_0p41={k: v["at 0.41 mm"] for k, v in TH.read(cut[2]).items()}))


def gather():
    d = {"label": "simulated on assumed loads; MPa; specs: knob floor mm, play on the diameter um, screw's cone too high um, cable N : mesh mm : fine flank deg from the pull"}
    if OUT.exists():
        d |= {k: v for k, v in json.loads(OUT.read_text(encoding="utf-8")).items() if k != "label"}
    for p in sorted(TMP.glob("*.json")):
        q = json.loads(p.read_text(encoding="utf-8"))
        d.setdefault(q["kind"], {})[q["spec"]] = q["row"]
    OUT.write_text(json.dumps(d, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    if sys.argv[1] == "gather":
        gather()
    elif sys.argv[1] == "screw":
        screw(float(sys.argv[2]), sys.argv[3:] or tuple(OLD))
    else:
        for q in sys.argv[2:]:
            globals()[sys.argv[1]](q)
