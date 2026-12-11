# CAD-GAB3 session 3: handle crank-relief geometry. Run from the repo root; needs the scratch pose pack scratch/p2_gab3 (CAD-Z pack + session-2 midarm meshes).
import sys, json, math, pathlib, numpy as np
sys.path.insert(0, '.')
import data.cad_exports.tools.cadz_pose_interference as m
PACK = pathlib.Path('scratch/p2_gab3')
TR = json.loads((PACK/'transforms.json').read_text())['components']
ASB = json.loads((PACK/'raw'/'cadz_asbuilt_reads.json').read_text())
cR = float(ASB['dims_mm']['crank_R']); mL = float(ASB['dims_mm']['midarm_L'])
xz = lambda n: np.array([TR[n]['Load']['T_mm'][0], TR[n]['Load']['T_mm'][2]], float)
O = xz('A. Arm-1/3x33 Dowel-1'); REAR = xz('A. Slider-1/5x33 Dowel-2'); CR = xz('A. Arm-1/3x27 Dowel-1')
def crank(rx):
    r = np.array([rx, REAR[1]]); d = np.linalg.norm(r-O); a = (cR**2-mL**2+d**2)/(2*d); h = math.sqrt(cR**2-a**2)
    u = (r-O)/d; p = O+a*u; n = np.array([-u[1], u[0]]); c1, c2 = p+h*n, p-h*n
    return c1 if np.linalg.norm(c1-CR) < np.linalg.norm(c2-CR) else c2
ang = lambda v: math.atan2(v[1], v[0])
A0 = ang(CR-O)
def load(n):
    c = TR[n]; return m.to_mf(m.load_stl_transformed(PACK/c['mesh'], c['Load']['R_rowvec'], c['Load']['T_mm']))
print('O', O, 'alpha_s', math.degrees(A0))
pairs = [('A. Arm-1/PlateArm-1', 'A. Handles-1/HandleLeft-1'), ('A. Arm-1/PlateArm_ M-1', 'A. Handles-1/HandleRight-1'), ('A. Arm-1/3x27 Dowel-1', 'A. Handles-1/HandleLeft-1')]
M = {}
for a, b in pairs:
    for n in (a, b):
        if n not in M: M[n] = load(n)
out = {}
for rx in [-180.5, -180.7944, -181.5, -182.5, -183.0, -183.5197, -184.0, -184.5]:
    da = ang(crank(rx)-O) - A0
    row = []
    for a, b in pairs:
        if 'Dowel' in a:  # dowel rides on crank pin: translate with crank, no matter rotation
            c = crank(rx); mat = m.rot_xz_4x3(0.0, CR); mat[0,3] += c[0]-CR[0]; mat[2,3] += c[1]-CR[1]
        else:
            mat = m.rot_xz_4x3(da, O)
        P = M[a].transform(mat.tolist()); I = P ^ M[b]
        v = I.volume()
        if v > 1e-6:
            V = np.asarray(I.to_mesh().vert_properties)[:, :3]
            r = np.hypot(V[:,0]-O[0], V[:,2]-O[1]); th = np.degrees(np.arctan2(V[:,2]-O[1], V[:,0]-O[0]))
            row.append((a.split('/')[-1], round(v,4), 'y', V[:,1].min().round(2), V[:,1].max().round(2), 'r', r.min().round(2), r.max().round(2), 'th', th.min().round(1), th.max().round(1)))
        else:
            row.append((a.split('/')[-1], 0.0, 'gap', round(P.min_gap(M[b], 3.0), 3)))
    print(rx, 'alpha', round(math.degrees(ang(crank(rx)-O)),2), row)
