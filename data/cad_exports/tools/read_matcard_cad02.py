"""Extract the limb material card from the CAD material database into a raw json (CAD-02).

    python data/cad_exports/tools/read_matcard_cad02.py "<onedrive_px2>/Materials/PX2 Materials.sldmat"

Writes data/cad_exports/2026-12-01_CAD-02_raw/raw_limb_material_card.json. The card values are `assumed`
(the card's own Source text says "typical"); this only copies what the CAD holds.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
src = Path(sys.argv[1])
text = src.read_bytes().decode("utf-16")
name = "GFRP UD glass-epoxy (bow limb)"
i = text.index(f'<material name="{name}"')
block = text[i:text.index("</material>", i)]
props = {m.group(1): float(m.group(2)) for m in re.finditer(r'<(\w+) displayname="[^"]*" value="([-0-9.eE]+)"', block)}
srcprop = re.search(r'<prop name="Source"[^>]*value="([^"]*)"', block)
out = {"_meta": {"read": "text of PX2 Materials.sldmat (UTF-16 XML), material block copied; SI units as stored", "file": src.name},
       "material": name, "physicalproperties_SI": props, "source_text": srcprop.group(1) if srcprop else None}
dst = ROOT / "data/cad_exports/2026-12-01_CAD-02_raw/raw_limb_material_card.json"
dst.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
print(out)
