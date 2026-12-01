"""CAD-02 rework 2 (audit CAD-02.2 finding 1): run the handoff draw-force model for the Load secondary string and
store its value and its definition, so that build_cad02.py does not have to read outside the repository.

The convention of the 165.02 of HANDOFF 3.1 is the code of Handoff_2026-11-29/code/draw_force/strings.py, secondary():
L = span + s, span = straight from the post centre POST to the tangent point on the cam's secondary pitch curve,
s = arc length along that pitch curve from the tangent point to its fixed end.

Run on the MSI (needs the OneDrive handoff folder), from the clone root:
    python -I data/cad_exports/tools/read_handoff_secondary_cad02.py
Output: data/cad_exports/2026-12-01_CAD-02_raw/handoff_secondary_model.json  (provenance: simulated, the handoff model output; not a CAD read)
"""
import json
import sys as _sys
_sys.dont_write_bytecode = True
import sys
from pathlib import Path

HO = Path.home() / "OneDrive/PX2/Handoff_2026-11-29/code/draw_force"
sys.path.insert(0, str(HO))
import numpy as np  # noqa: E402
from geom import LOAD, P2, POST, to_world  # noqa: E402
from strings import secondary  # noqa: E402

s = secondary(LOAD["A"], LOAD["phi"])
fixed = to_world(P2, LOAD["A"], LOAD["phi"])[0]
out = {
    "source": "Handoff_2026-11-29/code/draw_force/strings.py secondary(LOAD['A'], LOAD['phi']) with geom.py constants, run 2026-12-01 on the MSI",
    "provenance": "simulated: output of the handoff draw-force model (arcs with rounded centres), not a CAD read",
    "definition": "L = span + s: span = straight from the post centre POST to the tangent point on the secondary pitch curve; s = arc length along the pitch curve from the tangent point to its fixed end",
    "frame_note": "points as the handoff code returns them (its world frame for the Load configuration)",
    "L": round(float(s["L"]), 4),
    "span": round(float(s["span"]), 4),
    "wrap": round(float(s["L"] - s["span"]), 4),
    "POST": [round(float(v), 4) for v in np.ravel(POST)],
    "tangent_point": [round(float(v), 4) for v in np.ravel(s["t"])],
    "fixed_point": [round(float(v), 4) for v in np.ravel(fixed)],
}
dst = Path(__file__).resolve().parents[1] / "2026-12-01_CAD-02_raw" / "handoff_secondary_model.json"
dst.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
print(json.dumps(out, indent=1))
