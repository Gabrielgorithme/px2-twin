"""STOP-98A-CAP: the squash of StopBlock98A by a second way, a large-strain CalculiX solve of the block as saved.

Block: STOP-BLOCK-KEEP's outline of the CAD (docs/cad/STOP-BLOCK-KEEP/shape.py) plus his 0.2 mm rounds on its long edges; its volume and flat
landing face are checked against the CAD read-back before any solve. Frame = the block's part frame: origin on the sear pivot,
x along the pivot, y radial, z the way the lug pushes. Lug (r 5.3-9.75) and bar (4 x 2 flat, placed by its CAD corner) are rigid: every node is
prescribed; the lug turns about the pivot in 1 deg steps. Contact with friction on both, the hook sits on the bar, nothing glued.
Three rubbers, E only a scale (stress, force and energy scale with it, the shape of the squash does not):
  neo    neo-Hookean, nu 0.49 (stiffens in compression)
  sheet  the Flexfill 98A sheet's own curve (12.1 MPa at 10 %, 22.1 MPa at 50 % elongation, DIN 53504), elastic-plastic, mirrored
  printed the measured squash of printed TPU 95A cubes (M. Sardinha et al., Rapid Prototyping J. 31(11), 2025, doi 10.1108/RPJ-06-2024-0241, table 6), as
         an elastic-plastic curve: loading only, the nearest measured shape to a printed 98A
The bench coupon (10 x 10 x 4 between steel bars, item 7) is solved with the same rubbers, so E_c means what the bench will read.
    python -m docs.fe.stop_block.squash run CASE   |   python -m docs.fe.stop_block.squash post
Labels: simulated; rubber laws, friction and nu assumed."""
import io
import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path[:0] = [str(REPO), str(REPO / "docs/cad/STOP-BLOCK-KEEP")]
import shape as s  # noqa: E402
from tools.fe import ccx, mesh as M  # noqa: E402

WORK = REPO / "scratch/stop_block"
E0 = 100.0
SHEET = [(8.0, 0.0), (13.31, 0.0121), (33.15, 0.198), (52.0, 0.375), (70.0, 0.55)]   # true stress, log plastic strain
PRINTED = [(2.6, 0.0), (4.86, 0.0359), (7.52, 0.1157), (11.95, 0.5224), (18.27, 0.943)]   # printed TPU 95A cubes squashed to 70 % (Sardinha 2025, table 6, C2)
CASES = {"printed_h6": dict(mat="printed", mu=0.3, h=0.6), "neo_h6": dict(mat="neo", mu=0.3, h=0.6), "sheet_h6": dict(mat="sheet", mu=0.3, h=0.6),   # half, no hook
         # both halves, the hook, and the printed spacer on pin D 0.07 mm behind it; dry and slippery
         "full_dry": dict(mat="printed", mu=0.3, h=0.9, full=1, spacer=1, to=6), "full_slip": dict(mat="printed", mu=0.15, h=0.9, full=1, spacer=1, to=6),
         "full_printed": dict(mat="printed", mu=0.3, h=0.9, full=1),                       # with its hook, no spacer
         **{f"coupon_{k}": dict(mat=m, mu=mu, h=0.8, coupon=1) for k, m, mu in (("printed", "printed", 0.3), ("printed_mu05", "printed", 0.05),
                                                                               ("printed_mu60", "printed", 0.6), ("neo", "neo", 0.3), ("sheet", "sheet", 0.3))}}
SHOT = {"408": 245.7 * 1.0040437560960789, "600": 426.4 * 1.0040437560960789}        # mJ, SEAR-CAD's shot energies (flatface_s17.py)
THETA = list(range(1, 16))


def block(gmsh, bar=4.0, every=False, half=False, spacer=False):
    """every: all nine long edges rounded, to check against the CAD's volume. The solve keeps the two at the landing face;
    the other seven (back, hook) only cost elements."""
    occ = gmsh.model.occ
    s.build(gmsh, not half)
    occ.synchronize()
    v = gmsh.model.getEntities(3)[0][1]
    k = s.corners()
    pts = [(6.0, 0.0), (9.75, 0.0), *([] if not every else [s.F0, s.F1, k["A"], k["S"], k["F"], k["G"], k["H"]])]     # every long edge his rounds are on (read from the mesh set)
    ed = []
    for _, e in gmsh.model.getEntities(1):
        b = gmsh.model.getBoundingBox(1, e)
        if b[3] - b[0] > 3 and b[4] - b[1] < 1e-3 and b[5] - b[2] < 1e-3 and any(math.dist((b[1], b[2]), q) < 2e-3 for q in pts):
            ed.append(e)
    print("rounded edges", len(ed))
    occ.fillet([v], ed, [0.2])
    occ.synchronize()
    vol = occ.getMass(3, gmsh.model.getEntities(3)[0][1])
    flat = [occ.getMass(2, f) for _, f in gmsh.model.getEntities(2) if abs(gmsh.model.getBoundingBox(2, f)[2]) < 1e-3 and abs(gmsh.model.getBoundingBox(2, f)[5]) < 1e-3]
    print(f"block volume {vol:.3f} (CAD 166.667), flat landing face {sum(flat):.3f} (CAD 27.135)")
    if every:
        assert abs(vol - 166.667) < 0.01, vol
        return
    assert abs(sum(flat) - 27.135) < 0.01
    lug = occ.addBox(-0.5, 5.3, -1.0, 9.1, 4.45, 1.0)
    p = [s.off(s.F, -bar, 0), s.F, s.S, s.off(s.S, -bar, 0)]
    q = [occ.addPoint(-0.5, *c) for c in p]
    f = occ.addPlaneSurface([occ.addCurveLoop([occ.addLine(q[i], q[(i + 1) % 4]) for i in range(4)])])
    occ.extrude([(2, f)], 9.1, 0, 0)
    occ.synchronize()
    for tag, at, r in ((lug, [(9.75, 0.0)], 0.2), (lug + 1, [s.F, s.S], 0.25)):           # edges broken, as the bench sheet asks
        ed = [e for _, e in gmsh.model.getBoundary([(3, tag)], recursive=False, oriented=False) for e in
              [x[1] for x in gmsh.model.getBoundary([(2, e)], oriented=False)]]
        ed = [e for e in sorted(set(ed)) if any(math.dist(gmsh.model.getBoundingBox(1, e)[1:3], q) < 2e-3 and math.dist(gmsh.model.getBoundingBox(1, e)[4:6], q) < 2e-3 for q in at)]
        assert len(ed) == len(at), ed
        occ.fillet([tag], ed, [r])
    if spacer:                                                # SearSpringSpacerA on pin D, held rigid: x 3.125-8.1, radius 2.48 (read from the mesh set)
        occ.addCylinder(3.125, 11.72, 9.83, 4.975, 0, 0, 2.48)
    if half:                                                  # x = 4.05 is the plane of symmetry of the block without its hook
        for v3 in occ.getEntities(3):                          # one at a time: together, gmsh would glue the touching faces
            occ.intersect([v3], [(3, occ.addBox(-2, 0, -5, 6.05, 20, 20))])


def coupon(gmsh):
    o = gmsh.model.occ
    o.addBox(0, 0, 0, 5, 5, 4)                # a quarter, symmetric about x = 0 and y = 0
    o.addBox(0, 0, -1, 6.5, 6.5, 1)
    o.addBox(0, 0, 4, 6.5, 6.5, 1)


def rot(X, a):
    c, d = math.cos(a), math.sin(a)
    return np.c_[X[:, 0], c * X[:, 1] - d * X[:, 2], d * X[:, 1] + c * X[:, 2]]


def rubber(mat):
    if mat == "neo":
        return f"*HYPERELASTIC, NEO HOOKE\n{E0 / (4 * 1.49):.8g},{6 * 0.02 / E0:.8g}\n"
    if mat == "printed":
        return "*ELASTIC\n70.,0.49\n*PLASTIC\n" + "".join(f"{a},{b}\n" for a, b in PRINTED)
    return "*ELASTIC\n160.,0.49\n*PLASTIC\n" + "".join(f"{a},{b}\n" for a, b in SHEET)


def run(name):
    c = CASES[name]
    (WORK / name).mkdir(parents=True, exist_ok=True)
    open(WORK / name / 'started', 'x').close()          # one run per case; move the folder's marker to run it again
    cp = c.get("coupon")
    geo = {"py": "docs.fe.stop_block.squash:" + ("coupon" if cp else "block"), "args": {} if cp else {"bar": c.get("bar", 4.0), "half": not c.get("full"), "spacer": bool(c.get("spacer"))}}
    m, _ = M.build_mesh({"geometry": geo, "mesh_threads": 1, "curvature": 6}, c["h"], [])
    X, ids = m.nodes, [np.unique(m.tets[m.body == b]) for b in range(3 + bool(c.get('spacer')))]
    cen = [X[i].mean(0) for i in ids]
    size = [len(i) for i in ids]
    vol = [np.ptp(X[i], axis=0) for i in ids]
    lug = min(range(3), key=lambda b: cen[b][2])
    bar = max((b for b in range(3) if b != lug), key=lambda b: cen[b][2])
    tpu = ({0, 1, 2} - {lug, bar}).pop()
    print(name, "nodes", size, "lug/bar/tpu", lug, bar, tpu, [v.round(2).tolist() for v in vol], flush=True)
    b = io.StringIO()
    b.write("*HEADING\n" + name + "\n*NODE, NSET=NALL\n")
    np.savetxt(b, np.c_[np.arange(1, len(X) + 1), X], fmt="%d,%.9g,%.9g,%.9g")
    if c.get("spacer"):                                   # the fourth body: fixed, like the bar
        ids[bar] = np.r_[ids[bar], ids[3]]
    for k in range(m.n_bodies):
        el = np.nonzero(m.body == k)[0]
        b.write(f"*ELEMENT, TYPE=C3D10, ELSET=B{k}\n")
        np.savetxt(b, np.c_[el + 1, m.tets[el] + 1], fmt="%d", delimiter=",")
        b.write(f"*MATERIAL, NAME=M{k}\n" + (rubber(c["mat"]) if k == tpu else "*ELASTIC\n200000.,0.3\n") + f"*SOLID SECTION, ELSET=B{k}, MATERIAL=M{k}\n")
    for k, n in ((lug, "LUG"), (bar, "BAR"), (tpu, "TPU")):
        b.write(f"*NSET, NSET={n}\n" + "\n".join(str(i + 1) for i in ids[k]) + "\n")
    fb, n, ce = m.body[m.bf_elem], m.bf_normal, m.bf_centroid

    def surf(nm, mask):
        f = np.nonzero(mask)[0]
        assert len(f), nm
        b.write(f"*SURFACE, NAME={nm}, TYPE=ELEMENT\n" + "".join(f"{e + 1},S{i}\n" for e, i in zip(m.bf_elem[f], m.bf_face[f])))
    t = fb == tpu
    if cp:
        surf("SL", t & (n[:, 2] < -0.9))
        surf("SB", t & (n[:, 2] > 0.9))
        surf("MB", (fb == bar) & (n[:, 2] < -0.9))
        surf("ML", (fb == lug) & (n[:, 2] > 0.9))
    else:
        surf("SL", t & (ce[:, 2] < 0.21) & (n[:, 2] < -0.3))
        dn = (ce[:, 1] - s.F[0]) * s.N[0] + (ce[:, 2] - s.F[1]) * s.N[1]
        du = (ce[:, 1] - s.F[0]) * s.U[0] + (ce[:, 2] - s.F[1]) * s.U[1]
        near = ((abs(dn) < 0.02) & (du < 0.02)) | ((abs(du) < 0.02) & (dn > -0.02) & (dn < 2.02)) | ((np.hypot(du, dn) < 0.3) | (np.hypot(du, dn - 2) < 0.3)) | ((abs(dn - 2) < 0.02) & (du < 0.02))
        surf("SB", t & near & (abs(n[:, 0]) < 0.5))
        surf("MB", (fb == bar) & (abs(n[:, 0]) < 0.5))
        if c.get("spacer"):
            surf("SC", t & (abs(n[:, 0]) < 0.5) & (np.hypot(ce[:, 1] - 11.72, ce[:, 2] - 9.83) < 3.4))
            surf("MC", (fb == 3) & (abs(n[:, 0]) < 0.5) & (ce[:, 1] < 11.9) & (ce[:, 2] < 11.5))
        surf("ML", (fb == lug) & (n[:, 2] > 0.9))
    K = 30 * E0
    b.write(f"*SURFACE INTERACTION, NAME=SI\n*SURFACE BEHAVIOR, PRESSURE-OVERCLOSURE=LINEAR\n{K}\n*FRICTION\n{c['mu']},{K / 20}\n")
    b.write("*CONTACT PAIR, INTERACTION=SI, TYPE=SURFACE TO SURFACE\nSL,ML\n*CONTACT PAIR, INTERACTION=SI, TYPE=SURFACE TO SURFACE\nSB,MB\n" + ("*CONTACT PAIR, INTERACTION=SI, TYPE=SURFACE TO SURFACE\nSC,MC\n" if c.get("spacer") else ""))
    # soft grounds on every 40th rubber node, only to hold the free block before contact (0.02 N/mm each)
    g = ids[tpu][::40]
    ne = len(m.tets)
    for d in (1, 2, 3):
        b.write(f"*ELEMENT, TYPE=SPRING1, ELSET=G{d}\n" + "".join(f"{ne + (d - 1) * len(g) + j + 1},{i + 1}\n" for j, i in enumerate(g)))
        b.write(f"*SPRING, ELSET=G{d}\n{d}\n0.02\n")
    b.write("*BOUNDARY\nBAR,1,3\n")
    if cp:
        for d in (0, 1):
            b.write("".join(f"{i + 1},{d + 1},{d + 1}\n" for i in ids[tpu] if X[i, d] < 1e-6))
    elif not c.get("full"):
        b.write("".join(f"{i + 1},1,1\n" for i in ids[tpu] if X[i, 0] > 4.05 - 1e-6))
    path = [0.2, 0.4, 0.6, 0.8] if cp else THETA[:c.get('to', 99)]
    for a in path:
        U = np.c_[0 * X[ids[lug], :2], np.full(size[lug], a)] if cp else rot(X[ids[lug]], math.radians(a)) - X[ids[lug]]
        b.write("*STEP, NLGEOM, INC=400\n*STATIC, SOLVER=PARDISO\n0.25,1.0,1e-4,0.5\n*BOUNDARY\n")
        b.write("".join(f"{i + 1},{d + 1},{d + 1},{u[d]:.9g}\n" for i, u in zip(ids[lug], U) for d in range(3)))
        b.write("*NODE PRINT, NSET=LUG, FREQUENCY=9999\nRF\n*NODE PRINT, NSET=BAR, TOTALS=ONLY, FREQUENCY=9999\nRF\n")
        b.write("*NODE PRINT, NSET=TPU, FREQUENCY=9999\nU\n*NODE FILE, FREQUENCY=9999\nU\n*CONTACT FILE, FREQUENCY=9999\nCDIS,CSTR\n*END STEP\n")
    d = WORK / name
    d.mkdir(parents=True, exist_ok=True)
    (d / f"{name}.inp").write_text(b.getvalue(), encoding="ascii", newline="\n")
    np.savez_compressed(d / "mesh.npz", X=X, tets=m.tets[m.body == tpu], lug=ids[lug], tpu=ids[tpu], path=np.array(path, float))
    print(name, ccx.run_ccx(d / f"{name}.inp", "local", 900.0, {"n_nodes": len(X), "nonlinear": True}), flush=True)


if __name__ == "__main__" and sys.argv[1] == "check":
    import gmsh
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    block(gmsh, every=True)
    gmsh.finalize()
if __name__ == "__main__" and sys.argv[1] == "run":
    run(sys.argv[2])
