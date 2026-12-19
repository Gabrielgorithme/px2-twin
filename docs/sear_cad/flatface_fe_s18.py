"""SEAR-CAD session 18: 3D FE (CalculiX via tools/fe, Winder) of the -y sear half with the flat stop face of the block
picked in flatface_s18.json ("pick": the 2.5 mm-backer block in the room the moved coil leaves), under the stop load
at the stiff ends of 98A (Gent 111 MPa, secant 200 MPa) at the 408 N and 600 N energies. Model, loads, holds and read
exactly session 17's (flatface_fe_s17.py: -y half = centre layer + cheek_m layer with the lug, face force on this half's
5.25 of 8.1 mm, d'Alembert shares as session 10, remainder through the lock pin); only the design and the law state
(force F and moment M of the real free-thickness block, flatface_s18.block_rows) change.
    python docs/sear_cad/flatface_fe_s18.py   -> docs/sear_cad/flatface_fe_s18.json
Labels: geometry simulated (CAD read-back outlines + the drawn lug); loads simulated (Winkler law, estimate) and assumed
(width split, inertia shares as session 10); stresses simulated (CalculiX C3D10, tools/fe, two-density check).
"""
import gc
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
for p in (str(ROOT), str(HERE)):
    if p not in sys.path:
        sys.path.insert(0, p)
from tools import fe  # noqa: E402
import flatface_fe_s17 as B  # noqa: E402

PICK = HERE / "flatface_s18.json"
OUT = HERE / "flatface_fe_s18.json"
CKPT = ROOT / "scratch" / "searcad_flatface_fe_s18_ckpt.json"
R_IN = 0.0     # inside-corner radius of the outlines (0: as drawn, sharp); "r05" runs use 0.5 (the smaller end mill)
CASES = None


def design():
    return json.loads(PICK.read_text())["pick"]


B.design = design


def _clean(g, dmin=0.04):
    """Drop outline vertices closer than dmin to the last kept one (the lug-outline union leaves edges down to
    0.0002 mm, which stalled gmsh for 23 min in session 18's first attempt)."""
    from shapely.geometry import Polygon
    pts = list(g.exterior.coords)[:-1]
    kept = [pts[0]]
    for q in pts[1:]:
        if (q[0] - kept[-1][0]) ** 2 + (q[1] - kept[-1][1]) ** 2 >= dmin * dmin:
            kept.append(q)
    if (kept[-1][0] - kept[0][0]) ** 2 + (kept[-1][1] - kept[0][1]) ** 2 < dmin * dmin:
        kept.pop()
    out = Polygon(kept).buffer(0)
    return max(getattr(out, "geoms", [out]), key=lambda q: q.area)


_profiles17 = B.profiles


def _drop_short(g, dmin=0.01):
    """Drop vertices closer than dmin to the last kept one (crossings of two near-equal outlines)."""
    return _clean(g, dmin)


def profiles(dz):
    import shapely
    pc, pk = _profiles17(dz)
    big = lambda g: max(getattr(g, "geoms", [g]), key=lambda q: q.area)
    pk = big(shapely.set_precision(pk, 0.005 if R_IN > 0 else 0.02))   # grid snap: no hair edges
    if R_IN > 0:   # milled inside corners: LOCAL closing by the end-mill radius, only within 1.5 mm of the lug
        # (session 19: the global closing of session 18 left 600-700 outline points and gmsh ran > 20 min; the local
        # one keeps ~180 and fills the 0.42 mm notch at the face's inner end). No grid snap after the fillet (a 0.02 mm
        # snap turned the arc into a +-45 deg staircase: +24 % between densities); the centre layer is taken as the
        # centre outline grown 0.01 mm, intersected with the cheek, so the shared edges are the cheek's own vertices.
        # zone: the lug's two junctions only (1.6 mm discs at the face's ends), so his other corners stay as drawn
        from shapely.geometry import Point
        q1, q2, _, _ = B.face_frame(dz)
        zone = Point(*q1).buffer(1.6, 32).union(Point(*q2).buffer(1.6, 32))
        fil = lambda g: big(g.union(g.intersection(zone).buffer(R_IN, 16).buffer(-R_IN, 16)).buffer(0)).simplify(
            0.006, preserve_topology=True)
        pk = fil(pk)
        pc = big(shapely.set_precision(pc, 0.005))
        pc = big(fil(pc).buffer(0.01, 4, join_style=2).intersection(pk))
        return pc, pk
    pc = big(shapely.set_precision(big(shapely.set_precision(pc, 0.02)).intersection(pk), 0.02))
    return pc, pk


B.profiles = profiles


def geo(gmsh, tag="pick", r_in=0.0):
    global R_IN
    R_IN = float(r_in)
    B.design = design
    B.profiles = profiles
    return B.geo(gmsh, tag)


def main():
    J = json.loads(PICK.read_text())
    dz = design()
    blk = J["blocks"][dz["variant"]]
    out = json.loads(OUT.read_text(encoding="utf-8")) if OUT.is_file() else {"runs": {}}
    for Ename in ("stiff_gent", "stiff_secant"):
        for ld in ("408", "600"):
            if CASES and f"{Ename}_{ld}" not in CASES:
                continue
            st = blk[Ename][ld]
            L = B.loads(dz, st)
            tag = f"{Ename}_{ld}" + ("_r%02d" % round(R_IN * 10) if R_IN > 0 else "")
            c = B.case(tag, dz, L)
            c["name"] = f"searcad_flatface_s18_{tag}"
            c["geometry"] = {"py": "docs.sear_cad.flatface_fe_s18:geo", "args": {"tag": "pick", "r_in": R_IN}, "cache_tag": ("s18f_" if R_IN > 0 else "s18c_") + dz["key"] + ("_rin%.2f" % R_IN if R_IN > 0 else "")}
            print(tag, "law", json.dumps(st), flush=True)
            r = fe.checkpoint_solve(CKPT, tag, c, where="winder", post_fn=B.post, timeout_s=3600.0)
            p = r.get("checkpoint_post") or B.post(r)
            p["u_lug"] = round(p["lug_vm_MPa"] / B.LIM[ld], 3)
            out["runs"][tag] = {"E_c_MPa": blk[Ename]["E_c_MPa"], "energy": ld, "law": st, "loads": L, **p}
            print(tag, json.dumps({k: p[k] for k in ("lug_vm_MPa", "lug_vm_at", "lug_max_tension_MPa", "u_lug",
                                                       "bore_vm_max_MPa", "converged")}), flush=True)
            out.update({"_labels": __doc__.split("Labels: ")[1].strip(), "design": dz, "limits_MPa": B.LIM})
            OUT.write_text(json.dumps(out, indent=1, default=str) + "\n", encoding="utf-8", newline="\n")
            gc.collect()


if __name__ == "__main__":
    # python flatface_fe_s18.py [R_IN [case,case]]  e.g. 0.5 stiff_gent_408,stiff_secant_600
    if len(sys.argv) > 1:
        R_IN = float(sys.argv[1])
    if len(sys.argv) > 2:
        CASES = sys.argv[2].split(",")
    main()
