"""TRIG-CHEEK-REJUDGE: contact FE of the release-block dowel in the trigger cheek, on the halves and block saved in the CAD.

Half model (y = 0 is a symmetry plane): TriggerLeft, the Ø1 dowel and half the release block, from their SolidWorks STEPs.
Part frame turned so the pocket back is x = const and the lift that shears the cheek's thin edge is -x; z is the trigger's
width (cheek z -1.75..0, hole mouth at -1.75, mid-plane at -5.25). Loosest fit: hole 1.010, dowel 1.002; least
engagement 1.00 mm (block_geom.dowel_check). Three models: the old row's bound (the whole N_st lifts the block off its
pocket through the dowel), the seated block (the roller presses it into the pocket, the real path), the dowel alone.
    python docs/fe/trig_cheek/cheek_fe.py <case> ...      cases: see main(); gmsh can crash on these meshes, run it again
    python docs/fe/trig_cheek/cheek_fe.py reread          reads all solves from the cache, writes cheek_effort.json
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from px2_twin.core.allowables import SY_7075_MPA as SY  # noqa: E402
from tools import fe  # noqa: E402

OUT = Path(__file__).resolve().parent / "cheek_fe.json"
HALF = "docs/cad/TRIG-STOP-TRIM/TriggerLeft_saved.step"
BLOCK = "docs/cad/TRIG-SELFHOLD/TriggerReleaseBlock_saved.step"
A = -math.atan2(0.29255, 0.95625)                       # back face normal to +x (docs/trig_selfhold/fe_block.py)
HOLE = (17.6211, 7.3299)                                # dowel hole axis, part frame (read from both STEPs)
R_HOLE, R_PIN, R_BLK = 0.505, 0.501, 0.550
ENG, OVER = 1.00, 2e-4                                  # engagement; starting overlap that closes the contacts
X_CUT = 10.0


def axis():
    c, s = math.cos(A), math.sin(A)
    return c * HOLE[0] - s * HOLE[1], s * HOLE[0] + c * HOLE[1]


def geo(gmsh, half=HALF, block=BLOCK):
    occ = gmsh.model.occ
    hx, hy = axis()
    h = occ.importShapes(str(ROOT / half))
    occ.rotate(h, 0, 0, 0, 0, 0, 1, A)
    h, _ = occ.intersect(h, [(3, occ.addBox(X_CUT, -20, -5.25, 30, 40, 5.25))])
    h, _ = occ.cut(h, [(3, occ.addCylinder(hx, hy, -1.75, 0, 0, 1.20, R_HOLE))])
    b = occ.importShapes(str(ROOT / block))
    occ.rotate(b, 0, 0, 0, 0, 0, 1, A)
    b, _ = occ.intersect(b, [(3, occ.addBox(X_CUT, -20, 0, 30, 40, 3.5))])
    dp = -(R_HOLE - R_PIN) - OVER
    occ.translate(b, dp - (R_BLK - R_PIN) - OVER, 0, -5.25)
    occ.addCylinder(hx + dp, hy, -5.25, 0, 0, 3.5 + ENG, R_PIN)
    occ.synchronize()
    print("volumes", [(t, round(occ.getMass(3, t), 3)) for _, t in gmsh.model.getEntities(3)], flush=True)


def case(name, N, h, plastic=False, half=HALF, block=BLOCK):
    hx, hy = axis()
    order = {"half": 0, "block": 1, "pin": 2}
    al = {"name": "7075-T6", "E": 71700.0, "nu": 0.33, "Sy": SY}
    if plastic:
        al = dict(al, plastic=[[SY, 0.0], [SY + 5.0, 0.5]])            # perfectly plastic but for a trace of slope
    st = {"name": "dowel", "E": 210000.0, "nu": 0.30, "Sy": 1500.0}
    pin = lambda lo, hi, x0=-2: {**fe.cyl([hx - (R_HOLE - R_PIN), hy, 0], [0, 0, 1], R_PIN, tol=0.02),  # noqa: E731
                          "box": [[hx + x0, hy - 2, lo], [hx + 2, hy + 2, hi]], "body": order["pin"]}
    bore = {**fe.cyl([hx, hy, 0], [0, 0, 1], R_HOLE, tol=0.02), "box": [[hx - 2, hy - 2, -1.76], [hx + 2, hy + 2, -0.5]],
            "body": order["half"]}
    bbore = {**fe.cyl([hx - (R_HOLE - R_PIN) - (R_BLK - R_PIN), hy, 0], [0, 0, 1], R_BLK, tol=0.02),
             "box": [[hx + 0.05, hy - 2, -5.3], [hx + 2, hy + 2, -1.7]], "body": order["block"]}      # the side that pushes
    d = f"Sqrt((x-({hx:.3f}))^2+(y-({hy:.3f}))^2)"
    sym = lambda b: {"plane": ["z", -5.25], "tol": 1e-3, "body": order[b]}  # noqa: E731
    return dict(name=name, geometry={"py": "docs.fe.trig_cheek.cheek_fe:geo", "args": {"half": half, "block": block},
                                     "cache_tag": "g1"},
                material=[al, dict(al) if plastic else al, st], h=1.6, curvature=0,
                fields=[f"Min(1.6, {h}+0.45*Max(0, Sqrt((x-({hx - 0.55:.3f}))^2+(y-({hy:.3f}))^2"
                        f"+Max(0,Abs(z+1.35)-0.5)^2)-0.45))", f"Min(1.6, {2 * h}+0.5*Max(0, Sqrt(Max(0,{d}-0.55)^2"
                        f"+Max(0,Abs(z+1.35)-0.7)^2)))", f"Min(1.6, {max(3 * h, 0.25):.3f}+0.5*Max(0,{d}-0.55))"],
                # the ball also lowers gmsh's smallest size (h/10 = 0.16 mm otherwise, FE-TRIG D14)
                refine=[{"at": [hx - 0.6, hy, -1.45], "r": 0.3, "h": h}],
                fix=[fe.fix({"plane": ["x", X_CUT], "tol": 1e-3, "body": 0}, "xyz"),
                     fe.fix(sym("block"), "yz"), fe.fix(sym("pin"), "yz")],
                loads=[fe.force({"normal": [1, 0, 0], "box": [[hx + 0.7, hy - 1.6, -5.3], [hx + 1.2, hy + 2.5, -1.7]],
                                 "body": 1, "centroid": True}, [-N / 2, 0, 0])],
                contacts=[fe.contact(pin(-1.76, -0.7), bore), fe.contact(pin(-5.3, -1.74, 0.0), bbore)],
                peak_in={"box": [[hx - 3, hy - 3, -1.76], [hx + 3, hy + 3, 0.01]], "body": 0}, clamp_skip=0.0,
                allowable=[SY, SY, 1500.0], converge=False, first_inc=0.1 if plastic else 1.0)


def geo_seated(gmsh, half=HALF, block=BLOCK, over=OVER):
    """The block on its pocket back, pushed up the back (-y) as far as the loose dowel lets it go."""
    occ = gmsh.model.occ
    hx, hy = axis()
    h = occ.importShapes(str(ROOT / half))
    occ.rotate(h, 0, 0, 0, 0, 0, 1, A)
    h, _ = occ.intersect(h, [(3, occ.addBox(X_CUT, -20, -5.25, 30, 40, 5.25))])
    h, _ = occ.cut(h, [(3, occ.addCylinder(hx, hy, -1.75, 0, 0, 1.20, R_HOLE))])
    b = occ.importShapes(str(ROOT / block))
    occ.rotate(b, 0, 0, 0, 0, 0, 1, A)
    b, _ = occ.intersect(b, [(3, occ.addBox(X_CUT, -20, 0, 30, 40, 3.5))])
    dp = -(R_HOLE - R_PIN) - over
    occ.translate(b, 0, dp - (R_BLK - R_PIN) - over, -5.25)
    occ.addCylinder(hx, hy + dp, -5.25, 0, 0, 3.5 + ENG, R_PIN)
    occ.synchronize()


# roller contact on the block face at the latch, and the unit normal into the block (turned part frame):
# docs/trig_selfhold/fe_block.py contacts("new") on the saved block
LATCH_P, LATCH_N = (17.958, 1.307), (0.9995, -0.0317)
X_BACK, L_ROLL = 19.945, 5.4                            # pocket back; roller flat on the block


def roller_force(N, mu):
    """Roller on the block: N along the contact normal and mu N up the back (-y, the way that loads the dowel)."""
    n = np.array(LATCH_N) / np.hypot(*LATCH_N)
    return N * (n + mu * np.array([n[1], -n[0]]))


def seated(name, N, mu, h, plastic=False):
    """The real load path at the latch: roller pressing the block into its pocket, pocket without friction, so
    everything along the back goes to the dowel."""
    c = case(name, N, h, plastic)
    hx, hy = axis()
    dy = R_HOLE - R_PIN
    pin = lambda lo, hi, y1: {**fe.cyl([hx, hy - dy, 0], [0, 0, 1], R_PIN, tol=0.02),  # noqa: E731
                              "box": [[hx - 2, hy - 2, lo], [hx + 2, hy + y1, hi]], "body": 2}
    bore = {**fe.cyl([hx, hy, 0], [0, 0, 1], R_HOLE, tol=0.02), "body": 0,
            "box": [[hx - 2, hy - 2, -1.76], [hx + 2, hy + 2, -0.5]]}
    yb = hy - dy - (R_BLK - R_PIN)
    bbore = {**fe.cyl([hx, yb, 0], [0, 0, 1], R_BLK, tol=0.02), "body": 1,
             "box": [[hx - 2, hy + 0.05, -5.3], [hx + 2, hy + 2, -1.7]]}
    d = f"Sqrt((x-({hx:.3f}))^2+(y-({hy:.3f}))^2)"
    px, py = LATCH_P[0], LATCH_P[1] - dy - (R_BLK - R_PIN)
    fx, fy = roller_force(N / 2, mu)
    c.update(
        geometry={"py": "docs.fe.trig_cheek.cheek_fe:geo_seated", "args": {"half": HALF, "block": BLOCK}, "cache_tag": "s1"},
        fields=[f"Min(1.6, {h}+0.45*Max(0, Sqrt((x-({hx:.3f}))^2+(y-({hy - 0.55:.3f}))^2+Max(0,Abs(z+1.35)-0.5)^2)-0.45))",
                f"Min(1.6, {2 * h}+0.5*Max(0, Sqrt(Max(0,{d}-0.55)^2+Max(0,Abs(z+1.35)-0.7)^2)))",
                f"Min(1.6, {max(3 * h, 0.25):.3f}+0.5*Max(0,{d}-0.55))",
                f"Min(1.6, 0.14+0.5*Max(0,Sqrt((x-({px}))^2+(y-({py:.3f}))^2+Max(0,Abs(z+5.25)-2.7)^2)-0.12))"],
        refine=[{"at": [hx, hy - 0.6, -1.45], "r": 0.3, "h": h}],
        fix=[fe.fix({"plane": ["x", X_CUT], "tol": 1e-3, "body": 0}, "xyz"),
             fe.fix({"plane": ["z", -5.25], "tol": 1e-3, "body": 1}, "z"),
             fe.fix({"plane": ["z", -5.25], "tol": 1e-3, "body": 2}, "z"),
             fe.stabilize([hx, hy - dy - R_PIN, -5.25], "x", body=2)],
        loads=[fe.force({"box": [[px - 0.15, py - 0.12, -5.3], [px + 0.15, py + 0.12, -5.25 + L_ROLL / 2]], "body": 1,
                         "centroid": True}, [float(fx), float(fy), 0.0])],
        contacts=[fe.contact(pin(-1.76, -0.7, 2), bore), fe.contact(pin(-5.3, -1.74, 3), bbore),
                  fe.contact({"plane": ["x", X_BACK], "tol": 2e-3, "body": 1},
                             {"plane": ["x", X_BACK], "tol": 2e-3, "body": 0, "box": [[19, 0, -5.3], [21, 2.5, -1.74]]})])
    return c


def dowel_only(name, move, h):
    """The block moved up the back by `move` (mm), block and dowel guided at the mid-plane, no pocket contact: stress per
    newton on the dowel on two meshes (the force-driven seated model loses its contacts when refined). The force is the
    reaction at the fixed end; an overlap of 0.0015 mm at the start keeps the coarser far mesh in contact."""
    c = seated(name, 1.0, 0.0, h)
    hx, hy = axis()
    d = f"Sqrt((x-({hx:.3f}))^2+(y-({hy:.3f}))^2)"
    c["contacts"] = c["contacts"][:2]
    c["geometry"] = {"py": "docs.fe.trig_cheek.cheek_fe:geo_seated", "args": {"half": HALF, "block": BLOCK, "over": 1.5e-3},
                     "cache_tag": "d2"}
    c["fields"] = [f"Min(1.6, {h}+0.5*Max(0, Sqrt((x-({hx:.3f}))^2+(y-({hy - 0.55:.3f}))^2+Max(0,Abs(z+1.6)-0.2)^2)-0.25))",
                   f"Min(1.6, 0.26+0.7*Max(0,{d}-0.55))"]
    c["refine"] = [{"at": [hx, hy - 0.55, -1.7], "r": 0.2, "h": h}]
    c["fix"] = [c["fix"][0], fe.fix({"plane": ["z", -5.25], "tol": 1e-3, "body": 1}, "xz"),
                fe.fix({"plane": ["z", -5.25], "tol": 1e-3, "body": 1}, "y", value=-float(move)),
                fe.fix({"plane": ["z", -5.25], "tol": 1e-3, "body": 2}, "xz")]
    c["loads"] = []
    return c


def ring(f, body):
    """Nodes of one body: coordinates, von Mises, stress, displacement."""
    nb = np.zeros(len(f["nodes"]), int)
    nb[f["tets"].ravel()] = np.repeat(f["body"], 10)
    m = nb == body
    return f["nodes"][m], f["vm"][m], f["stress"][m], f["disp"][m]


def read(r, N):
    f = r.fields()                                      # N: the case's second word, N_st, or the travel of a d_ case
    hx, hy = axis()
    out = {"key": r["key"], ("N_st_N" if N > 1 else "travel_mm"): N, "nodes": int(r["n_nodes"]), "solve_s": round(r["solve_s"]),
           "equilibrium_error_pct": r.reaction_audit.get("equilibrium_error_pct"),
           "penetration_mm": r.get("max_penetration")}
    X, v, S, U = ring(f, 0)
    near = np.hypot(X[:, 0] - hx, X[:, 1] - hy) < 2.5
    at = lambda m, V=v, P=X: (round(float(V[m].max()), 1), [round(float(q), 3) for q in P[m][int(np.argmax(V[m]))]])  # noqa: E731
    d = np.hypot(X[:, 0] - hx, X[:, 1] - hy) - R_HOLE
    wall = (d < 0.01) & near
    out["cheek_peak_vm"] = at(near)
    out["cheek_vm_off_contact_0.1mm"] = at(near & (d > 0.1) & (X[:, 2] > -1.76))
    out["cheek_at_hole"] = at(near & (d < 1.0))          # the pocket's own corner is 1.4 mm from the hole wall
    out["cheek_at_hole_0.1_off_the_wall"] = at(near & (d < 1.0) & (d > 0.1))
    if f.get("peeq") is not None:
        E = f["peeq"].ravel()[np.isin(np.arange(len(f["nodes"])), f["tets"][f["body"] == 0].ravel())]
        out["plastic_strain_at_hole"] = round(float(E[near & (d < 1.0)].max()), 4)
        out["plastic_strain_mid_ligament"] = round(float(E[near & (np.abs(d - 0.2) < 0.06) & (X[:, 0] < hx - 0.6)].max()), 4)
    edge = near & (X[:, 0] < hx - R_HOLE - 0.30)
    out["cheek_thin_edge_outside"] = at(edge)
    out["cheek_wall_z"] = {f"{z:.2f}": round(float(v[wall & (np.abs(X[:, 2] - z) < 0.08)].max()), 1)
                           for z in np.arange(-1.7, -0.5, 0.2) if (wall & (np.abs(X[:, 2] - z) < 0.08)).any()}
    m = near & (d > 0.1) & (d < 0.3) & (X[:, 1] < hy)
    out["loaded_side_0.1_to_0.3_off_the_wall"] = at(m)
    out["cheek_move_mm"] = round(float(-U[near, 0].min()), 4)
    P, w, _, Up = ring(f, 2)
    out["dowel_peak_vm"] = at(np.ones(len(P), bool), w, P)
    out["block_peak_vm"] = at(np.ones(len(ring(f, 1)[0]), bool), ring(f, 1)[1], ring(f, 1)[0])
    out["fixed_end_N"] = [round(float(q), 2) for q in np.array(r["reactions"]["FIX0"], float)]
    out["dowel_move_mm"] = round(float(-Up[:, 0].min()), 4)
    return out


def reread():
    """Read every solve in cheek_fe.json again from the cache."""
    got = json.loads(OUT.read_text(encoding="utf-8"))
    got = {a: read(fe.load(v["key"]), float(a.split("_")[1])) for a, v in got.items()}
    OUT.write_text(json.dumps(got, indent=1) + "\n", encoding="utf-8", newline="\n")
    effort(got)
    for a, v in got.items():
        print(a, {k: v.get(k) for k in ("cheek_at_hole", "cheek_at_hole_0.1_off_the_wall", "cheek_thin_edge_outside",
                                        "plastic_strain_at_hole", "plastic_strain_mid_ligament", "dowel_peak_vm")})


def effort(got):
    """cheek_effort.json, the source of the row trigger_cheek_seated_fe: the seated model 0.1 mm off the hole wall, raised
    by what the finer mesh adds there (dowel-only pair, per newton on the dowel)."""
    pt = "cheek_at_hole_0.1_off_the_wall"
    c, f = got["d_0.010_120"], got["d_0.010_70"]
    per = [v[pt][0] / v["fixed_end_N"][1] for v in (c, f)]
    edge = [v["cheek_at_hole"][0] / v["fixed_end_N"][1] for v in (c, f)]
    k = per[1] / per[0]
    region = "trigger cheek within 1 mm of the release dowel hole, 0.1 mm off its wall"
    out = {"labels": "simulated, assumed: roller friction 0.05, pocket without friction, loosest dowel fit",
           "mesh_factor_0.1_off_the_wall": round(k, 3), "mesh_factor_mouth_edge": round(edge[1] / edge[0], 3),
           "cases": {a: {"N_st_N": got[a]["N_st_N"], "seated_vm_MPa": got[a][pt][0],
                         "vm_MPa": {region: round(got[a][pt][0] * k, 1)},
                         "u_460": round(got[a][pt][0] * k / SY, 3), "mouth_edge_vm_MPa_not_converged": got[a]["cheek_at_hole"][0]}
                     for a in ("s_420.4_100_5", "s_285.7_100_5")}}
    out["at_408N_string"] = out["cases"].pop("s_285.7_100_5")        # the row reads "cases": the 600 N string only
    OUT.with_name("cheek_effort.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(out, indent=1))


def main():
    if sys.argv[1:] == ["reread"]:
        return reread()
    # <e|p>_<N>_<h in um>: the bound, e = elastic, p = perfectly plastic at yield; s_<N>_<h>_<100 x roller friction>: seated;
    # d_<block travel in mm>_<h>: dowel only
    for a in sys.argv[1:]:
        kind, N, h = a.split("_")[:3]
        name = "cheek_" + a.replace(".", "p")
        c = (seated(name, float(N), int(a.split("_")[3]) / 100, int(h) / 1000) if kind == "s"
             else dowel_only(name, float(N), int(h) / 1000) if kind == "d"
             else case(name, float(N), int(h) / 1000, plastic=kind == "p"))
        r = fe.solve(c, timeout_s=3000)
        got = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}      # another run may have written
        got[a] = read(r, float(N))
        print(a, json.dumps(got[a]), flush=True)
        OUT.write_text(json.dumps(got, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
