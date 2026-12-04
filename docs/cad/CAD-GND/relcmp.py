"""Compare two snapshots: each component's pose relative to a frame component."""
import json, sys, numpy as np
FRAME = "A. Slider-1/SliderBody_MidPlate2-1"
def load(f): return json.load(open(f))["components"]
def H(v):
    m = np.eye(4); m[:3,:3] = np.array(v["T"][:9]).reshape(3,3); m[3,:3] = v["T"][9:12]; return m  # row-vector convention
def rel(D, k):
    return H(D[k]) @ np.linalg.inv(H(D[FRAME]))
def compare(fa, fb, tol=1e-6, show=40):
    A, B = load(fa), load(fb)
    bad = []
    for k in A:
        if k not in B: bad.append((k, "missing")); continue
        if A[k]["supp"] != B[k]["supp"]: bad.append((k, "supp %s->%s" % (A[k]["supp"], B[k]["supp"])))
        if A[k]["supp"] == 0 and B[k]["supp"] == 0: continue
        ra, rb = rel(A, k), rel(B, k)
        dT = np.abs(ra[3,:3]-rb[3,:3]).max(); dR = np.abs(ra[:3,:3]-rb[:3,:3]).max()
        if dT > tol or dR > tol: bad.append((k, "dT %.3e m dR %.3e  rel_x %.4f->%.4f mm" % (dT, dR, ra[3,0]*1e3, rb[3,0]*1e3)))
    for k in B:
        if k not in A: bad.append((k, "new"))
    fA = A[FRAME]["T"][9:12]; fB = B[FRAME]["T"][9:12]
    print("frame world T (mm):", np.round(np.array(fA)*1e3, 4), "->", np.round(np.array(fB)*1e3, 4))
    print("components differing relative to frame (tol %g):" % tol, len(bad))
    for b in bad[:show]: print("  ", b)
    return bad
if __name__ == "__main__":
    compare(sys.argv[1], sys.argv[2], float(sys.argv[3]) if len(sys.argv) > 3 else 1e-6)
