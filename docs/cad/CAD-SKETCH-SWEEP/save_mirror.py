"""MirrorSliderBody_OutPlateV2 follows the folded outer plate: opened with it, rebuilt, compared with its shape before the fold
(state, from read_state.py "before"), saved only if it is the same. The plate itself is opened read-only and never saved."""
import hashlib
R = "C:/Users/gabri/OneDrive/PX2/Components/"
START = "6c4ec3a2e184cb1477fc31800b4b06e3d963eb9a6103455d697e1baf3130a44c"


def sha(p):
    return hashlib.sha256(open(R + p + ".SLDPRT", "rb").read()).hexdigest()


M, P = "MirrorSliderBody_OutPlateV2", "SliderBody_OutPlateV2"
assert not docs() and sha(M) == START, [x.GetPathName() for x in docs()]
plate0, saved = sha(P), None
try:
    open_doc(R + P + ".SLDPRT", readonly=True)
    d = open_doc(R + M + ".SLDPRT")
    activate(d)
    err0 = [str(e) for e in whats_wrong(d)]
    bad = rebuild(d) or whats_wrong(d)
    q = shape_compare(state["sweep_snap"][M], d)
    print("before rebuild", err0, "after", bad, {k: q[k] for k in ("ok", "max_gap_mm", "volume_change_mm3", "box_change_mm", "features")})
    print("open", [(x.GetTitle(), x.GetSaveFlag()) for x in docs()])
    if q["ok"] and not bad:
        saved = save_verified(d)
finally:
    for t in [x.GetTitle() for x in docs()]:
        swApp.CloseDoc(t)
result = {"saved": saved, "mirror": sha(M), "plate_unchanged": sha(P) == plate0}
