"""SEAR-CAD session 19: 3D FE (CalculiX via tools/fe, Winder) of the -y sear half AS DRAWN on the working copy
(scratch/s19/wc/Sear.SLDPRT: stop lug sector r 5.3-9.75 mm, beta 12 deg, R1.0 fillets at the face's foot and at the
outer junction), outlines read back from the CAD (docs/sear_cad/sear_rb_s19_outlines.json: centre layer = the split
face at z 5.25, cheek_m = the outer face at z 10.5 with the boss). Model, loads, holds and read exactly session 17/18's
(flatface_fe_s17: -y half = centre y 0..3.5 + cheek 3.5..5.25, face force on 5.25 of 8.1 mm, inertia shares, lock pin
reaction); only the outlines change. Layers: where the two read-back outlines differ by less than 0.04 mm they are
made one contour (no sliver faces); real steps (the centre proud of the cheek, or cut back) are kept.
    python docs/sear_cad/flatface_fe_s19.py [case,case] [uni]   -> docs/sear_cad/flatface_fe_s19.json
(uni: the cheek_m equal to the centre layer within 2.5 mm of the lug: the one-contour edit, predicted)
    python docs/sear_cad/flatface_fe_s19.py [case,case] s20   (session 20: outlines of the copy after the one-contour
    edit, docs/sear_cad/sear_rb_s20_outlines.json; own checkpoint, cache tag s20rb_, runs keyed <case>_s20)
    python docs/sear_cad/flatface_fe_s19.py [case,case] s20c  (the same, with the two load / layer-step spots outside the
    stop lug registered not_converged so the two-density check refines at the lug's own peak: the layer step at the
    root of the axle lug B(-202.11, 3.5, 4.71) r 1.0 and the nose-dowel bearing hole (load applied on its face) r 1.8)
    python docs/sear_cad/flatface_fe_s19.py [case,case] s20f  (the same s20 geometry, refined at the governing spot,
    the nose-arm corner 0.3 -> 0.15 mm (r 0.8; finer balls passed the 2.8 GB meshing guard); no automatic check: the two-density comparison is made by
    hand against the s20 run, spot by spot, with rb_field_s20.py)
Labels: geometry measured (CAD read-back); loads simulated (Winkler law, estimate) and assumed (width split, inertia
shares as session 10); stresses simulated (CalculiX C3D10, tools/fe, two-density check).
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
RB = HERE / "sear_rb_s19_outlines.json"
OUT = HERE / "flatface_fe_s19.json"
CKPT = ROOT / "scratch" / "searcad_flatface_fe_s19_ckpt.json"
CKPT20 = ROOT / "scratch" / "searcad_flatface_fe_s20_ckpt.json"
CASES = None
UNIFY = False    # "uni": the cheek_m made equal to the centre layer within 2.5 mm of the lug (the one-contour edit)
S20 = False      # "s20": read-back after session 20's one-contour edit
S20C = False     # "s20c": s20 + not_converged spots outside the lug (convergence checked at the lug's peak)
S20F = False     # "s20f": s20 with the lug mesh halved (hand two-density check)
NC20 = [{"where": "layer step at the root of the axle lug (Gabriel's outline, outside the stop lug)", "at_B": [-202.11, 3.5, 4.71], "radius_mm": 1.0},
        {"where": "nose-dowel bearing hole (load applied on its face, edge on the layer joint)", "at_B": [-192.1337, 3.5, 15.1907], "radius_mm": 1.8}]


def design():
    return json.loads(PICK.read_text())["pick"]


def profiles(dz=None):
    import shapely
    from shapely.geometry import Polygon
    big = lambda g: max(getattr(g, "geoms", [g]), key=lambda q: q.area)
    J = json.loads(RB.read_text())
    pk = big(shapely.set_precision(Polygon(J["cheek_m"]).buffer(0), 0.02))
    pc = big(shapely.set_precision(Polygon(J["centre"]).buffer(0), 0.02))
    if UNIFY:
        import flatface_fe_s17 as B17
        zone = B17.lug_part_pose(design()).buffer(2.5)
        pk = big(shapely.set_precision(pk.difference(zone).union(pc.intersection(zone)).buffer(0), 0.02))
    proud = pc.difference(pk).buffer(-0.02, 4).buffer(0.02, 4)       # centre beyond the cheek (real step)
    cut = pk.difference(pc).buffer(-0.02, 4).buffer(0.02, 4)         # centre cut back from the cheek (real step)
    pc2 = big(pk.union(proud).difference(cut).buffer(0))
    pc2 = big(shapely.set_precision(pc2, 0.02))
    return pc2, pk


def geo(gmsh, tag="rb", unify=False, rb=None):
    global UNIFY, RB
    UNIFY = bool(unify)
    if rb:
        RB = HERE / rb
    B.design = design
    B.profiles = lambda dz: profiles(dz)
    return B.geo(gmsh, tag)


def main():
    J = json.loads(PICK.read_text())
    dz = design()
    blk = J["blocks"][dz["variant"]]
    out = json.loads(OUT.read_text(encoding="utf-8")) if OUT.is_file() else {"runs": {}}
    B.design = design
    for Ename in ("stiff_gent", "stiff_secant"):
        for ld in ("408", "600"):
            tag = f"{Ename}_{ld}"
            if CASES and tag not in CASES:
                continue
            st = blk[Ename][ld]
            L = B.loads(dz, st)
            c = B.case(tag, dz, L)
            tag = tag + ("_uni" if UNIFY else "") + ("_s20" if S20 else "") + ("c" if S20C else "") + ("f" if S20F else "")
            if S20F:
                c["refine"] = c["refine"] + [dict(at=[-192.84, 3.6, 18.38], r=0.8, h=0.15)]   # nose-arm corner 0.3 -> 0.15
                c["converge"] = False
            if S20C:
                c["not_converged"] = NC20
            c["name"] = f"searcad_flatface_{'s20' if S20 else 's19'}rb_{tag}"
            args = {"tag": "rb", "unify": UNIFY}
            if S20:
                args["rb"] = "sear_rb_s20_outlines.json"
            c["geometry"] = {"py": "docs.sear_cad.flatface_fe_s19:geo", "args": args,
                             "cache_tag": ("s20c_" if S20C else "s20f_" if S20F else "s20rb_" if S20 else "s19rbu_" if UNIFY else "s19rb_") + dz["key"]}
            print(tag, "law", json.dumps(st), flush=True)
            r = fe.checkpoint_solve(CKPT20 if S20 else CKPT, tag, c, where="winder", post_fn=B.post, timeout_s=3600.0)
            p = r.get("checkpoint_post") or B.post(r)
            p["u_lug"] = round(p["lug_vm_MPa"] / B.LIM[ld], 3)
            out["runs"][tag] = {"E_c_MPa": blk[Ename]["E_c_MPa"], "energy": ld, "law": st, "loads": L, **p}
            print(tag, json.dumps({k: p[k] for k in ("lug_vm_MPa", "lug_vm_at", "lug_max_tension_MPa", "u_lug",
                                                       "bore_vm_max_MPa", "converged")}), flush=True)
            out.update({"_labels": __doc__.split("Labels: ")[1].strip(), "design": dz, "limits_MPa": B.LIM})
            OUT.write_text(json.dumps(out, indent=1, default=str) + "\n", encoding="utf-8", newline="\n")
            gc.collect()


if __name__ == "__main__":
    if len(sys.argv) > 1:
        CASES = sys.argv[1].split(",")
    if len(sys.argv) > 2 and sys.argv[2] == "uni":
        UNIFY = True
    if len(sys.argv) > 2 and sys.argv[2] in ("s20", "s20c", "s20f"):
        S20 = True
        S20C = sys.argv[2] == "s20c"
        S20F = sys.argv[2] == "s20f"
        RB = HERE / "sear_rb_s20_outlines.json"
    main()
