import sys, json
sys.path.insert(0, "docs/fe/fe_move")
import numpy as np
import move2 as M
from move2 import S, MV, fe, interpolate, _pin_rows, truth_case, _key, _timeline_samples
from px2_twin.twin import fe_fields as FF
from tools.fe.case import settings
from tools.fe.twin import fe_surface
samps = _timeline_samples()
root = FF.FE_FIELDS_DIR
part_dir = root / S.PART.split("#")[0]
meta_j = json.loads((part_dir / "L1_cocking_MID_BR_pick_7075.json").read_text(encoding="utf-8"))
sc = meta_j["scaling"]
enc = MV.load_moving_encoded(*(FF._resolve_moving_file(part_dir, root, sc["files"][k])[0] for k in ("coarse", "fine", "row")), sc["axis"])
rs = fe.load(meta_j["fe_key"])
with np.load(settings()["cache"] / sc["station_cache"] / "stations.npz") as z:
    sn = z["surf_nodes"].astype(np.int64)
X = rs.fields()["nodes"][sn].astype(float)
d_holes = np.min([np.hypot(X[:, 0] - hx, X[:, 2] - hz) for hx, hz in S.REAR_HOLES], axis=0)
d_front = np.min([np.hypot(X[:, 0] - hx, X[:, 2] - hz) for hx, hz in ((10.28, 18.0), (9.5, 0.97))], axis=0)
idx = 83
s, xF, n1, xR, n2 = _pin_rows(samps, idx)
case, zr = truth_case(f"s{idx}_{s['phase']}", xF, n1, xR, n2)
fd = fe.load(_key(case)).fields()
t0 = fd["tets"][fd["body"] == 0]
vm_c, _ = interpolate(fd["nodes"], t0, fd["vm"], X)
uc = np.maximum(vm_c, 0) / S.ALLOWABLE_MPA
ul = MV.live_u(enc, FF._moving_pins_for_sample(sc, s, {}), 1.0 / S.ALLOWABLE_MPA)
far = (np.linalg.norm(X - [xF, 5.5, 14.9], axis=1) > 6.55) & (np.linalg.norm(X - [xR, 5.5, zr], axis=1) > 9.55) & (d_holes > 2.5)
du = np.abs(ul - uc)
_, used = fe_surface(t0, full=False)
XT = fd["nodes"][used].astype(float); uT = fd["vm"][used] / S.ALLOWABLE_MPA
order = np.argsort(-np.where(far, du, -1))[:12]
print("n far > 0.03:", int((far & (du > 0.03)).sum()), "of", int(far.sum()), "; > 0.02:", int((far & (du > 0.02)).sum()))
print("far max du excluding 2.5 mm around front screw axes:", round(float(du[far & (d_front > 2.5)].max()), 5))
for i in order:
    dT = np.linalg.norm(XT - X[i], axis=1); j = np.argsort(dT)[:4]
    print([round(float(v), 2) for v in X[i]], "d_front_axis", round(float(d_front[i]), 3), "live", round(float(ul[i]), 4),
          "truth_interp", round(float(uc[i]), 4), "truth own nodes within", round(float(dT[j[-1]]), 2), "mm:", [round(float(v), 4) for v in uT[j]])
