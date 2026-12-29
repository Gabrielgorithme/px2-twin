"""Reads a Winder solve whose client was stopped before it ended: mesh from its own .inp, stresses from its .frd -> one more row in docs/fe/handle_key_seat/seat.json. Nothing is solved or meshed (the mesher does not give the same mesh twice).
Run: python docs/cad/HANDLE-LIP-CAD/finished_solve.py <cache key> <row name>"""
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from tools.fe import api, ccx  # noqa: E402

key, name = sys.argv[1:3]
sys.argv = sys.argv[:1]
_s = importlib.util.spec_from_file_location("seat", ROOT / "docs/fe/handle_key_seat/seat.py")
T = importlib.util.module_from_spec(_s)
_s.loader.exec_module(T)
d = api.settings()["cache"] / key
inp, = d.glob("*.inp")
log = inp.with_suffix(".log") if inp.with_suffix(".log").exists() else d / "log.txt"      # a normal run moves the first into the second
assert "Total CalculiX Time" in log.read_text(errors="replace"), "not finished"
X, tets, body, where = [], [], [], None
for ln in inp.read_text().splitlines():
    if ln.startswith("*"):
        where = "node" if ln.startswith("*NODE, NSET=NALL") else int(ln.split("ELSET=B")[1]) if ln.startswith("*ELEMENT") else None
    elif where == "node":
        X.append([float(v) for v in ln.split(",")[1:4]])
    elif where is not None:
        q = [int(v) for v in ln.replace(" ", "").strip(",").split(",")]
        assert len(q) == 11, ln
        tets.append(q[1:])
        body.append(where)
X, tets = np.array(X), np.array(tets) - 1
frd = ccx.read_frd(inp.with_suffix(".frd"), len(X))
vm = ccx.von_mises(frd["STRESS"])


class Fields(dict):
    def fields(self):
        return self


r = Fields(nodes=X, tets=tets, body=np.array(body), vm=vm)
row = {"key": key, "nodes": len(X), "read_from": "its .inp and .frd, HANDLE-LIP-CAD (the client had been stopped)", "max_disp_mm": round(float(np.linalg.norm(frd["DISP"], axis=1).max()), 3),
       "parts": T.F.peaks(r, ("left half", "left long link", "key", "right half", "right long link", "short link", "tongue"))}
f = ROOT / "docs/fe/handle_key_seat/seat.json"
out = json.loads(f.read_text(encoding="utf-8"))
if name in out and out[name].get("read_from") is None:                 # a row the seat script wrote: compare, don't replace
    print("already there; tongue", out[name]["parts"]["tongue"]["MPa_at_x_y_z"][:2], "read here", row["parts"]["tongue"]["MPa_at_x_y_z"][:2], "key", out[name]["parts"]["key"]["u_knock"], row["parts"]["key"]["u_knock"], "disp", out[name]["max_disp_mm"], row["max_disp_mm"])
else:
    out[name] = row
    f.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(name, {k: (v["u_knock"], v["MPa_at_x_y_z"][0]) for k, v in row["parts"].items()}, row["max_disp_mm"])
