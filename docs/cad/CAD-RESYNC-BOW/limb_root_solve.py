"""CAD-RESYNC-BOW: the parts that hold the limbs, solved on his CAD of 12-29 for the twin's stress pictures: limb posts, riser halves; front holder taken over.

    python docs/cad/CAD-RESYNC-BOW/limb_root_solve.py loads                 -> limb_root.json "loads"
    python docs/cad/CAD-RESYNC-BOW/limb_root_solve.py post_top_dry_a ...    post_{top|bottom}_{latched|shot|dry}_{a|b}   (a coarse, b fine)
    python docs/cad/CAD-RESYNC-BOW/limb_root_solve.py riser_latched ...     riser_{latched|shot|dry}
    python docs/cad/CAD-RESYNC-BOW/limb_root_solve.py front                 -> FEWER-SCREWS' contact solve of the same shape, put in the tools/fe cache (no solve)

Posts: RETAINER-FLAT's contact model (docs/retainer_flat/post.py: riser web, two steel pins, no friction, M5 at 5 kN), with the post itself read from the saved
part's STEP instead of drawn. Post frame: x = s (towards the limb's tip), y = n (towards the limb), z away from the web's middle. The lower post is solved the same way
up and turned over on the twin; the M5 pulls on its thread instead of a seat.
Riser half: frame B, linear, his RiserLeft alone, held where the body and the clamp grip it. The posts' push enters through the two 5 mm
pin holes, 60 % of the limbs' push along through the 10 mm one, each as a pin presses; the holders' pull and the rest of the push through their M4 threads. Not in it: the M5's squeeze on the web, screws' own pull.
Loads per limb, hardest cushion (100 MPa, assumed, never measured): the case the parts were judged at. Everything simulated.
"""
import hashlib
import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(REPO))
from docs.retainer_flat import post as P  # noqa: E402
from tools import fe  # noqa: E402

OUT = HERE / "limb_root.json"
STEPS = "docs/cad/POSTS-SCREWS-CAD/step"
STEP = {"top": f"{STEPS}/TopCylLimbRetainer.step", "bottom": f"{STEPS}/BottomCylLimbRetainer.step", "riser": "docs/cad/CAD-RESYNC-BOW/steps/RiserLeft.step",
        "front": f"{STEPS}/FrontLimbHolder.step"}
RECORD = "data/cad_sync/records/2026-12-29_resyncbow.json"
CROWN = Path("C:/PX2work/scratch/ahead/RETAINER-FLAT/crown.json")
J = lambda p: json.loads((REPO / p).read_text(encoding="utf-8"))  # noqa: E731
AX, Z0 = (7.6398, -20.1509), 5.6562 - P.WEB                                     # post axis in the part's axes, part z of the web's middle
HOLE, PIN, PX, PY, DEP, FR, PE, PR = 2.515, 2.502, 7.5, 2.0, 4.6, 0.5, 6.6, 0.3  # hole as drawn; thinnest pin and its end as judged (POST-ONE-KIND)
YP = PY + HOLE - PIN + P.TIGHT                                                    # the pin touches the side of the hole that presses it
A15 = math.radians(15.0)
T, N = [math.cos(A15), math.sin(A15), 0.0], [-math.sin(A15), math.cos(A15), 0.0]
FAT7 = 338.0
PIN_SHARE = 0.6     # of the limbs' push along: HOLDER-PINHOLE's contact solve of the dry fire, 3920 N less 1020 of friction and 570 on the screws; in a shot the pin takes less


def save(k, v):
    d = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
    d.setdefault(k[0], {})[k[1]] = v
    OUT.write_text(json.dumps(d, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")


def loads():
    """Post, cushion and rear push per limb: the root model at 26 and 50 MPa, carried on in a straight line to 100 (as RETAINER-FLAT did); limb end from this task's shots."""
    c, s = json.loads(CROWN.read_text(encoding="utf-8")), J("docs/cad/CAD-RESYNC-BOW/shot.json")
    far = lambda k, q: c[f"{k} | 50.0"][q] + (c[f"{k} | 50.0"][q] - c[f"{k} | 26.0"][q]) * 50 / 24  # noqa: E731
    judged = {"shot": 1308.0, "dry": 1540.0}                                      # RETAINER-FLAT, POST-ONE-KIND
    end = {"latched": c["dry | full draw | 50.0"]["MVP"][2], "shot": s["shot 190 gr new"]["first_swing"]["limb_end"][0], "dry": 3920.0}   # both limbs; dry: judged value, 3781 found
    for k, n in (("latched", "shot | full draw"), ("shot", "shot | after release, 0.76 ms"), ("dry", "dry | second swing, 12.27 ms")):
        q = {w: round(far(n, w + "_N")) for w in ("post", "cushion", "rear")}
        q["post"] = judged.get(k, q["post"])
        q["limb_end"] = round(end[k] / 2)
        save(("loads", k), dict(q, unit="N per limb", source=f"crown.json '{n}'"))
        print(k, q)


# ------------------------------------------------------------------ posts
def post_build(gmsh, step):
    o = gmsh.model.occ
    post = [v for v in o.importShapes(str(REPO / step)) if v[0] == 3]
    o.affineTransform(post, [0, -1, 0, AX[1], 1, 0, 0, -AX[0], 0, 0, 1, -Z0 - P.PRESS, 0, 0, 0, 1])
    web = [(3, o.addCylinder(0, 0, 0, 0, 0, P.WEB, 16))]
    web, _ = o.cut(web, [(3, o.addCylinder(0, 0, -1, 0, 0, 6, 3.0))])
    pins = [(3, o.addCylinder(x, YP, 0, 0, 0, PE, PIN)) for x in (PX, -PX)]
    o.synchronize()
    rim = [[e for _, e in gmsh.model.getBoundary(gmsh.model.getBoundary([c], oriented=False), combined=False, oriented=False) if gmsh.model.getBoundingBox(1, e)[2] > PE - 0.01] for c in pins]
    pins = [o.fillet([c[1]], sorted(set(e)), [PR])[0] for c, e in zip(pins, rim)]
    web, _ = o.cut(web, pins, removeTool=False)
    o.fragment(web, pins)
    o.synchronize()


def post_case(which, load, mesh):
    q = J(OUT.relative_to(REPO))["loads"][load]
    root, m = {"a": (1.4, dict(h=2.0, ring=0.7, few=True, spots=0.6)), "b": (1.0, dict(h=1.4, ring=0.4, few=True, spots=0.4, end=0.1))}[mesh]
    c = P.case("new", q["post"], 7.0 if load != "shot" else 7.2, 5000.0, root=root, **m, db=3.0, px=PX, py=PY, pr=2.5, cham=0.3, dep=DEP, fr=FR, pround=PR, pe=PE, slack=HOLE - PIN)
    c["name"] = f"bow_post_{which}_{load}_{mesh}"
    c["geometry"] = {"py": "docs.cad.CAD-RESYNC-BOW.limb_root_solve:post_build", "args": {"step": STEP[which]}, "cache_tag": "p1"}
    con = c["contacts"][:1]
    for i, x in enumerate((PX, -PX)):
        lo, hi = [x - 3, PY - 3, P.WEB - 0.01], [x + 3, PY + 3.1, P.WEB + DEP - FR + 0.01]
        con.append(fe.contact({"cyl": [[x, PY, 0], [0, 0, 1], HOLE], "tol": 0.003, "body": 0, "box": [lo, hi]}, {"body": 2 + i, "box": [lo, [*hi[:2], PE - 0.01]]}, 0.0, P.K))
    c["contacts"] = con
    if which == "bottom":                                                         # M5 x 50 from the upper post's seat: its thread holds from the web to z 18.4
        c["loads"][1] = fe.force({"cyl": [[0, 0, 0], [0, 0, 1], 2.1], "tol": 0.2, "body": 0, "box": [[-3, -3, 2.9], [3, 3, 18.4]], "centroid": True}, [0, 0, -5000.0])
    c["peak_in"] = {"box": [[-13, -13, P.WEB - 0.1], [13, 13, 30.0]]}
    return c


# ------------------------------------------------------------------ riser half
def rigid(part):
    t = np.array(J(RECORD)["parts"][part]["instances"][0]["transform"], float)
    u, _, v = np.linalg.svd(t[:9].reshape(3, 3).T)
    return u @ v, t[9:12]


def riser_build(gmsh, riser, record):
    o = gmsh.model.occ
    v = [x for x in o.importShapes(str(REPO / riser)) if x[0] == 3]
    R, t = rigid("RiserLeft")
    m = np.eye(4)
    m[:3, :3], m[:3, 3] = R, t
    o.affineTransform(v, m.ravel().tolist())
    o.synchronize()
    small = [k for k in gmsh.model.getEntities(2) if o.getMass(*k) < 3.0]           # the 1 mm rounds of the pockets' rims don't mesh coarse
    gmsh.model.mesh.setSize([q for q in gmsh.model.getBoundary(small, combined=False, oriented=False, recursive=True) if q[0] == 0], 0.5)
    gmsh.option.setNumber("Mesh.MeshSizeExtendFromBoundary", 0)


def riser_case(load):
    """What the limbs do to one riser half. Posts: 2 x push over the two 5 mm pins, as a post at s = sc leans on them. Rear holder: the limbs' push along, 60 % on the 10 mm pin and the rest at its two
    M4 (friction and screws); its lift (limbs at
    s -50, the middle of the holder's flats) on its two M4 threads by moments about the pin, which sits level with the limbs. Front holder: one cushion's push on each M4 thread."""
    q = J(OUT.relative_to(REPO))["loads"][load]
    at = lambda s, n, z=23.4: [-286.43 + s * T[0] + n * N[0], 72.74 + s * T[1] + n * N[1], z]  # noqa: E731
    sc, z, span = 7.2 if load == "shot" else 7.0, [[-400, -200, 16.0], [-200, 200, 31.0]], (-31.5, -54.5)
    post = [-269.80, 69.95]                                                       # both posts' axis
    pin5 = {s: [post[0] + s * T[0] + PY * N[0], post[1] + s * T[1] + PY * N[1], 23.4] for s in (PX, -PX)}
    ld = [fe.bearing({"cyl": [pin5[s], [0, 0, 1], 2.5], "tol": 0.12, "body": 0, "box": [[-400, -200, 20.8], [-200, 200, 26.0]]}, [-2 * q["post"] * w * x for x in N]) for s, w in ((PX, (sc + PX) / (2 * PX)), (-PX, (PX - sc) / (2 * PX)))]
    ld.append(fe.bearing({"cyl": [at(-44.5, 0), N, 5.0], "tol": 0.2, "box": z}, [-2 * q["limb_end"] * PIN_SHARE * x for x in T]))
    far = (-50.0 - span[0]) / (span[1] - span[0])
    side = q["limb_end"] * (1 - PIN_SHARE)
    for s, F, G in ((span[0], 2 * q["rear"] * (1 - far), side), (span[1], 2 * q["rear"] * far, side), (15.93, q["cushion"], 0.0), (7.93, q["cushion"], 0.0)):
        ld.append(fe.force({"cyl": [at(s, 0), N, 1.65], "tol": 0.2, "box": z}, [F * a - G * b for a, b in zip(N, T)]))
    c = pin5[PX]
    edge = [[c[0] + 2.5 * math.cos(A15 + math.radians(d)), c[1] + 2.5 * math.sin(A15 + math.radians(d)), h] for h in (21.2, 25.6) for d in (0, 180, 270)]
    return dict(name=f"bow_riser_{load}", geometry={"py": "docs.cad.CAD-RESYNC-BOW.limb_root_solve:riser_build", "args": {"riser": STEP["riser"], "record": RECORD}, "cache_tag": "r2"}, material=P.AL7075,
                fix=[fe.fix({"plane": ["z", 23.0], "normal": [0, 0, -1], "tol": 0.03, "box": [[-306.2, 0.0, 22.9], [-235.5, 17.8, 23.1]]}),
                     fe.fix({"plane": ["z", 27.0], "normal": [0, 0, 1], "tol": 0.03, "centroid": True, "box": [[-305.7, 0.0, 26.9], [-241.8, 18.5, 27.1]]})],
                loads=ld, h=2.0, fields=["2.0"], refine=[{"at": pin5[s], "r": 4.5, "h": 0.7} for s in (PX, -PX)] + [{"at": e, "r": 0.8, "h": 0.3} for e in edge],
                second_order_linear=1, high_order_optimize=0, straighten_bad=True, allowable=460.0 if load == "dry" else FAT7, converge=True)


def front():
    """FEWER-SCREWS' solve of the holder now in the CAD (shape pock3_two, hardest cushion, the limb at its worst place of full draw, shot and dry fire), a quarter model with its
    screws and friction: completed by its mirror images, in the part's own axes, as a tools/fe result. No new solve (as docs/cad/CAD-RESYNC-MOUNT/holder_import.py)."""
    from docs.dryfire.clamp_bore.cycle import steps as frd_steps
    from tools.fe import ccx
    from tools.fe.case import settings
    case = "pock3_two:both:2690:el52:a"
    row = J("docs/fe/fewer_screws/front_results.json")[case]
    d = settings()["cache"] / row["key"]
    z = np.load(d / "mesh.npz")
    st = frd_steps(next(d.glob("*.frd")), len(z["nodes"]))[-1]
    tets = z["tets"][z["body"] == 0]
    used, inv = np.unique(tets, return_inverse=True)
    inv, X0, S0, U0 = inv.reshape(tets.shape), z["nodes"][used] + [0, 0, 2.0], st["STRESS"][used], st["DISP"][used]      # its z 0 is the old outer face
    X, S, U, N = [], [], [], []
    for k, (a, b) in enumerate(((1, 1), (-1, 1), (1, -1), (-1, -1))):
        X.append(X0 * [a, b, 1])
        U.append(U0 * [a, b, 1])
        S.append(S0 * [1, 1, 1, a * b, b, a])                                     # xx yy zz xy yz zx
        t = inv + k * len(used)
        N.append(t if a * b > 0 else t[:, [0, 2, 1, 3, 6, 5, 4, 7, 9, 8]])
    X, S, U, N = np.vstack(X), np.vstack(S), np.vstack(U), np.vstack(N)
    _, first, back = np.unique(X.round(6) + 0.0, axis=0, return_index=True, return_inverse=True)      # nodes on the two cut planes are one node
    N, X, S, U = back.ravel()[N], X[first], S[first], U[first]
    vm = ccx.von_mises(S)
    k = int(vm.argmax())
    c = X[N[(N == k).any(1)][:, :4]]
    h = float(np.mean([np.linalg.norm(c[:, i] - c[:, j], axis=1).mean() for i in range(4) for j in range(i)]))
    vol = float(np.abs(np.linalg.det(X[N[:, 1:4]] - X[N[:, :1]])).sum() / 6)
    key = "fs" + hashlib.sha256((row["key"] + "|last|4").encode()).hexdigest()[:14]
    o = settings()["cache"] / key
    o.mkdir(exist_ok=True)
    np.savez_compressed(o / "fields.npz", nodes=X, tets=N.astype(np.int32), body=np.zeros(len(N), int), disp=U, stress=S, vm=vm)
    r = {"status": "ok", "name": "fewer_screws_front", "key": key, "where": "winder", "n_nodes": len(X), "n_elements": len(N), "h": 2.6, "h_at_peak": h, "peak_vm": float(vm[k]), "peak_at": X[k].tolist(), "peak_body": 0,
         "peak_material": "7075-T6", "allowable": 460.0, "u": float(vm[k]) / 460.0, "clamp_skip": 0.0, "convergence": "see docs/fe/fewer_screws/front_results.json", "converged": None, "linear": False, "warnings": [],
         "imported_from": {"folder": row["key"], "case": case, "step": "limb 1.10 mm into the cushion"}}
    (o / "result.json").write_text(json.dumps(r, indent=1) + "\n", encoding="utf-8", newline="\n")
    save(("solves", "front"), dict(key=key, nodes=len(X), volumes_mm3=[round(vol, 1)], peak_vm_MPa=float(vm[k]), peak_at=X[k].tolist(), judged_MPa=max(q["MPa"] for q in row["steps"][-1]["zones"].values()),
                                   push_per_cushion_N=row["steps"][-1]["push_N"], source=case, folder=row["key"], label="simulated, taken over, no new solve"))
    print(key, len(X), "nodes, volume", round(vol, 1), "peak", round(float(vm[k]), 1), X[k].round(2), "box", X.min(0).round(2), X.max(0).round(2))


def run(name):
    kind, *a = name.split("_")
    c = post_case(*a) if kind == "post" else riser_case(*a)
    r = fe.solve(c, timeout_s=5400)
    f = r.fields()
    vol = [float(np.abs(np.linalg.det(f["nodes"][t[:, 1:4]] - f["nodes"][t[:, :1]])).sum() / 6) for t in (f["tets"][f["body"] == b] for b in range(int(f["body"].max()) + 1))]
    save(("solves", name), dict(key=r.key, nodes=len(f["nodes"]), volumes_mm3=[round(v, 1) for v in vol], peak_vm_MPa=r.peak_vm, peak_at=r.peak_at, peak_body=r["peak_body"], converged=r.get("converged"),
                                change_pct=r.get("change_pct"), h_at_peak=r["h_at_peak"], equilibrium=(r.get("reaction_audit") or {}).get("equilibrium_ok"), warnings=[w[:300] for w in (r.get("warnings") or [])]))


if __name__ == "__main__":
    for n in sys.argv[1:]:
        if n in ("loads", "front"):
            globals()[n]()
        else:
            try:
                run(n)
            except Exception as e:  # noqa: BLE001  (one case failing must not stop the batch)
                print(n, "FAILED", type(e).__name__, str(e)[:600], flush=True)
