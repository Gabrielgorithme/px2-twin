"""CAD-RESYNC-TRIM: the two Effort rows of the sear's stop block on the saved block, with his 0.2 mm rounds (block_strain.json, "strips": the
rounds carry nothing, the upper bound). The middle plate has no Effort row; its stress is in its picture.
    python docs/cad/CAD-RESYNC-TRIM/effort_rows.py"""
import hashlib
import json
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
SRC = "docs/cad/CAD-RESYNC-TRIM/block_strain.json"
CAD = "Components/StopBlock98A.SLDPRT"
ROWS, GEOM = (REPO / "px2_twin/effort" / f for f in ("rows.json", "geometry.json"))
ORDER = ("soft_gent", "nominal_gent", "stiff_gent", "nominal_secant", "stiff_secant")


def write(p, d, **k):
    p.write_text(json.dumps(d, indent=1, **k) + "\n", encoding="utf-8", newline="\n")


b = json.loads((REPO / SRC).read_text(encoding="utf-8"))["blocks"]
t = json.loads(ROWS.read_text(encoding="utf-8"))
g = json.loads(GEOM.read_text(encoding="utf-8"))
sha = hashlib.sha256((Path("C:/Users/gabri/OneDrive/PX2") / CAD).read_bytes()).hexdigest()
for load in ("408", "600"):
    k = f"sear_stop_block_strain_{load}"
    r = next(r for r in t["rows"] if r["id"] == k)
    r["cases"] = {f"shot{load}_98A_{m}": b["strips"][m][load]["strain_max"] for m in ORDER}
    r["derive"]["cases"] = {f"shot{load}_98A_{m}": ["blocks", "strips", m, load, "strain_max"] for m in ORDER}
    r["source_file"], r["source_key"] = SRC, f"blocks.strips[*].{load}.strain_max"
    s = {n: b[n]["soft_gent"][load]["strain_max"] for n in b}
    r["note"] = (f"CAD-RESYNC-TRIM: the saved block, its landing face rounded 0.2 mm on both long edges (Gabriel, 2027-01-01). SEAR-CAD session 18's law, softest 98A (42.3 MPa): "
                 f"{s['strips']} if the rounds carry nothing (shown, upper bound), {s['rounds']} if they close as drawn; {s['sharp']} with sharp edges. The cap is assumed; the softest 98A is bench item 7.")
    g["rows"][k] = {"parts": [{"cad": CAD, "sha256": sha}], "basis": f"landing face 3.35 x 8.1 mm flat plus the rounds, as read by PLATE-TRIM-CAD on this save; solved in {SRC}"}
write(ROWS, t, ensure_ascii=False)
write(GEOM, g)
