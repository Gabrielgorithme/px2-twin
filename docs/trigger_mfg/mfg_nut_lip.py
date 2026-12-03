"""TRIG-MFG: locate the 7075 max principal / von Mises in the section boxes that rose on newD (600 N mu 0.30, s 1.345
and -0.015, every gap set, common old+newD grid), with the distance to the nearest contact node.
    python docs/trigger_mfg/mfg_nut_lip.py 1   (or 2)   -> docs/trigger_mfg/mfg_nut_lip.json
Loads simulated; stresses assumed (2D plane strain FE, rigid contact)."""
import json, sys, numpy as np
from pathlib import Path
sys.path.insert(0, 'docs/trigger_mfg'); sys.path.insert(0, 'docs/trigger_chk2')
import mfg_nut_fe as F, chk2v2_sections_fe as SF
NG, M3 = F.NG, F.M3
lvl = int(sys.argv[1])
allres = {}
for gname in ("newD", "old"):
    g = F.GEOMS[gname]; pb = F.Problem(g, lvl, F.GEOMS[F.COMMON[gname]]); M = pb.M
    sel = np.where(M.mats == 3)[0]; X = M.Pu[M.map[M.cells[sel]]].mean(axis=1)
    cn = np.array([M.Pu[a] for L in pb.lines.values() for (_, a) in L["pairs"]])
    dmin = np.min(np.hypot(X[:, None, 0] - cn[None, :, 0], X[:, None, 1] - cn[None, :, 1]), axis=1)
    scale = M3.N_NS[(600, 0.3)] / F.W
    best = {}
    for gsn, gs in F.gap_sets(g).items():
        for k in (len(M3.S_TRAVEL) - 1, 0):
            for fdir in (1, -1):
                lam, lam_t, w, d0 = pb.solve_case(k, scale, 0.3, fdir, gs, "free")
                u = pb.displacement(k, scale, 0.3, fdir, lam, lam_t)
                vm, smin, smax = SF.cell_stress(M, u, sel, 0.33)
                for name in ("floor lip, under the deep floor", "shoulder region to the R8 periphery", "pocket end to bore"):
                    s0, z0, s1, z1 = F.SECTIONS_LOCAL[name]
                    for dl in (0.1, 0.2, 0.3):
                        m = (X[:, 0] >= s0) & (X[:, 0] <= s1) & (X[:, 1] >= z0) & (X[:, 1] <= z1) & (dmin > dl)
                        i = np.where(m)[0][np.argmax(smax[m])]; j = np.where(m)[0][np.argmax(vm[m])]
                        key = (name, dl)
                        if key not in best or smax[i] > best[key][0]:
                            best[key] = (round(float(smax[i]), 1), [round(float(v), 3) for v in X[i]], round(float(dmin[i]), 3),
                                         round(float(vm[j]), 1), [round(float(v), 3) for v in X[j]], gsn, k, fdir)
    for k, v in sorted(best.items()):
        print(gname, k, v)
    allres[gname] = {f"{k[0]} | >{k[1]} mm from contact": dict(zip(("s1_max", "s1_at_local", "d_contact", "vm_max", "vm_at_local", "gaps", "k", "fdir"), v)) for k, v in best.items()}
out = Path("docs/trigger_mfg/mfg_nut_lip.json")
old = json.loads(out.read_text()) if out.exists() else {}
old[f"L{lvl}"] = allres
out.write_text(json.dumps(old, indent=1) + "\n", encoding="utf-8", newline="\n")
