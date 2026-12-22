"""CAD-RESYNC-NEXT: put two occurrences of the exported STEP back where PX2.SLDASM stores them.

Any rebuild of Load (cad_sync's, and the one SolidWorks makes inside a STEP export) throws A. Slider-1/StopBlock98A-1 and
A. Slider-1/BackerFlatHSS2x4-1 by the same vector: the mate "Lock1" of A. Slider is solved wrongly while the slider is
flexible in PX2. As saved, in Preload and in A. Slider itself they are in place (load_as_saved.json, read 12-22 17:20).
This writes a second STEP beside the export with only those two placement origins changed, and the same two
placements into the record. Nothing else differs; the record keeps the rebuilt values under "placements".

    python docs/cad/CAD-RESYNC-NEXT/step_as_saved.py     (the export itself, 18 MB, is not committed; its hash is in the record)
"""
import json
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))
from tools import cad_sync as cs  # noqa: E402

HERE = Path(__file__).resolve().parent
REC = REPO / "data/cad_sync/pending/2026-12-22_resyncnext.json"
SRC = REPO / "data/cad_exports/2026-12-22_CAD-RESYNC-NEXT_raw/PX2_2026-12-22.STEP"
DST = SRC.with_name("PX2_2026-12-22_as_saved.STEP")
PARTS = ("StopBlock98A", "BackerFlatHSS2x4")

saved = json.loads((HERE / "load_as_saved.json").read_text(encoding="utf-8"))["as_saved"]
rec = cs.read_json(REC)
assert "placements" not in rec, "record already corrected"
parts = rec["parts"]
slider = saved["A. Slider-1"]
assert max(abs(a - b) for a, b in zip(slider[:12], [1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0])) < 1e-9, "A. Slider not at identity"

# every other placement of the read equals the saved one (needles: a free roll of 0.02 mm)
other = {}
for p in parts.values():
    for i in p["instances"]:
        d = max(abs(x - y * 1e3) for x, y in zip(i["transform"][9:], saved[i["name"]][9:12]))
        dr = max(abs(x - y) for x, y in zip(i["transform"][:9], saved[i["name"]][:9]))
        if d > 1e-3 or dr > 1e-6:
            other[i["name"]] = (round(d, 4), round(dr, 7))
print("read vs saved file, placements that differ (mm, rotation):", other)
assert all(n.split("/")[-1].rsplit("-", 1)[0] in PARTS or (d < 0.05 and r < 1e-6) for n, (d, r) in other.items()), other

text = SRC.read_bytes().decode("latin-1")
stm = {}
for s in text.split(";"):
    m = re.match(r"\s*#(\d+)\s*=\s*(.*)", s, re.S)
    if m:
        stm[int(m.group(1))] = m.group(2)
refs = lambda i: [int(x) for x in re.findall(r"#(\d+)", stm[i])]  # noqa: E731
of = lambda kind: [i for i, v in stm.items() if v.startswith(kind + " ")]  # noqa: E731
prod_of_def = {}
for d in of("PRODUCT_DEFINITION"):
    form = next(r for r in refs(d) if stm[r].startswith("PRODUCT_DEFINITION_FORMATION"))
    prod = next(r for r in refs(form) if stm[r].startswith("PRODUCT "))
    prod_of_def[d] = re.search(r"'([^']*)'", stm[prod]).group(1)
shape = {refs(i)[0]: i for i in of("PRODUCT_DEFINITION_SHAPE")}
cdsr = {refs(i)[1]: refs(i)[0] for i in of("CONTEXT_DEPENDENT_SHAPE_REPRESENTATION")}
moved, next_id = {}, max(stm) + 1
for n in of("NEXT_ASSEMBLY_USAGE_OCCURRENCE"):
    parent, child = refs(n)[:2]
    name = prod_of_def[child]
    if name not in PARTS:
        continue
    assert prod_of_def[parent] == "A. Slider", prod_of_def[parent]
    rel = cdsr[shape[n]]
    idt = next(r for r in refs(rel) if "ITEM_DEFINED_TRANSFORMATION" in stm[r])
    (inst,) = parts[name]["instances"]
    old, new = inst["transform"][9:], [round(v * 1e3, 5) for v in saved[inst["name"]][9:12]]
    hit = []
    for ax in refs(idt):
        o = refs(ax)[0]
        xyz = [float(v) for v in re.search(r"\(\s*([-\d.E+]+\s*,\s*[-\d.E+]+\s*,\s*[-\d.E+]+)\s*\)", stm[o]).group(1).split(",")]
        if max(abs(a - b) for a, b in zip(xyz, old)) < 1e-3:
            hit.append((ax, o))
    assert len(hit) == 1, (name, hit, [stm[r] for r in refs(idt)])
    ax, o = hit[0]
    # new entities, so an axis or point shared with something else is not touched
    k_pt, k_ax, next_id = next_id, next_id + 1, next_id + 2
    add = (f"#{k_pt} = CARTESIAN_POINT ( 'NONE',  ( {new[0]!r}, {new[1]!r}, {new[2]!r} ) ) ;\r\n"
           f"#{k_ax} = {stm[ax].rstrip().replace(f'#{o}', f'#{k_pt}', 1)} ;\r\n")
    # AXIS2_PLACEMENT3D is also an item of the assembly's SHAPE_REPRESENTATION: the transformation must point into it
    a_old = f"#{idt} = {stm[idt]};"
    a_new = f"#{idt} = {re.sub(rf'#{ax}(?!\d)', f'#{k_ax}', stm[idt])};"
    assert text.count(a_old) == 1
    text = text.replace(a_old, a_new + "\r\n" + add.rstrip("\r\n"))
    reps = [i for i in of("SHAPE_REPRESENTATION") if ax in refs(i)]
    for r in reps:
        b_old = f"#{r} = {stm[r]};"
        assert text.count(b_old) == 1
        stm[r] = re.sub(rf"#{ax}(?!\d)", f"#{ax}, #{k_ax}", stm[r], count=1)
        text = text.replace(b_old, f"#{r} = {stm[r]};")
    moved[inst["name"]] = dict(after_rebuild_mm=old, as_saved_mm=new)
    inst["transform"][9:] = new
assert len(moved) == 2, moved
DST.write_bytes(text.encode("latin-1"))
rec["placements"] = dict(
    basis="read after the rebuild; the two below are put back where PX2.SLDASM (Load) stores them, "
          "docs/cad/CAD-RESYNC-NEXT/step_as_saved.py", corrected=moved)
rec["step_after_rebuild"] = rec["step"]
rec["step"] = dict(path=cs.rel(DST), bytes=DST.stat().st_size, sha256=cs.sha256(DST))
cs.write_json(REC, rec)
print(json.dumps(moved, indent=1), rec["step"])
