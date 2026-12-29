"""CAD-RESYNC-HANDLE: the twin's own answer (p2_sized, what the page asks for), saved for the clearance checks: scratch/handle_payload[_dry].json.

    python docs/cad/CAD-RESYNC-HANDLE/payload.py [dry]"""
import json
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))
from fastapi.testclient import TestClient  # noqa: E402

from px2_twin.api import server  # noqa: E402

dry = "dry" in sys.argv
req = {"build": "p2_sized", "bolt_gr": 190, "dry_fire": dry, "ea_kN": 300, "n": 241, "include_shapes": True, "effort": True, "ringdown": True, "smooth": True, "fe": False}
with TestClient(server.app) as c:
    while (r := c.post("/api/twin/timeline", json=req)).status_code in (202, 503):
        time.sleep(10)
assert r.status_code == 200, r.text[:500]
p = r.json()
out = REPO / f"scratch/handle_payload{'_dry' if dry else ''}.json"
out.write_text(json.dumps(p), encoding="utf-8", newline="\n")
s = p["samples"]
print(out, len(s), "samples", list(p), sorted({q["phase"] for q in s}), list(s[0]), list(s[0]["poses"]), sep="\n")
