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


def design():
    return json.loads(PICK.read_text())["pick"]


B.design = design


def geo(gmsh, tag="pick"):
    B.design = design
    return B.geo(gmsh, tag)


def main():
    J = json.loads(PICK.read_text())
    dz = design()
    blk = J["blocks"][dz["variant"]]
    out = json.loads(OUT.read_text(encoding="utf-8")) if OUT.is_file() else {"runs": {}}
    for Ename in ("stiff_gent", "stiff_secant"):
        for ld in ("408", "600"):
            st = blk[Ename][ld]
            L = B.loads(dz, st)
            tag = f"{Ename}_{ld}"
            c = B.case(tag, dz, L)
            c["name"] = f"searcad_flatface_s18_{tag}"
            c["geometry"] = {"py": "docs.sear_cad.flatface_fe_s18:geo", "args": {"tag": "pick"}, "cache_tag": "s18_" + dz["key"]}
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
    main()
