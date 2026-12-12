"""Dry run (in memory, on a copy) of the phase-2 accept commands on the sync2 record; reference.json untouched."""
import copy, sys, hashlib
sys.path.insert(0, '.')
from tools import cad_sync as C
REC = 'data/cad_sync/records/2026-12-12_sync2.json'
h0 = hashlib.sha256(open(C.REFERENCE, 'rb').read()).hexdigest()
reg = C.load_registry(); ref = copy.deepcopy(C.load_reference()); rec = C.read_json(REC)
CMDS = [(["M4x14", "SearNeedle"], "CAD-SYNC2-placement"), (["Tensioner"], "CAD-SYNC2-tensioner-fe")]
for names, by in CMDS:
    print(by, sorted(C.accept_parts(ref, rec, names, by, reg)))
g = C.guard(rec["parts"], ref, reg)
print("verdict", g["verdict"]); print("still refused:", sorted({f["part"] for f in g["findings"] if f["refuse"]}))
print("not in reference after accepts:", sorted(k for k in rec["parts"] if k not in ref["parts"]))
print("Tensioner ref mass_g", ref["parts"]["Tensioner"].get("mass_g"), ref["parts"]["Tensioner"].get("source", "")[:120])
assert h0 == hashlib.sha256(open(C.REFERENCE, 'rb').read()).hexdigest(); print("reference.json untouched")
