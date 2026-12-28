"""One part's own STEP (part frame) out of the whole-crossbow export: keeps the entities its shape needs, changes none.
    python docs/cad/OTHER-EDGES/pick.py PlateSliderV3 scratch/oe/PlateSliderV3.step"""
import re
import sys
from pathlib import Path

SRC = Path(__file__).resolve().parents[3] / "data/cad_exports/2026-12-27_CAD-RESYNC-MOUNT_raw/PX2_2026-12-27.STEP"


def pick(part: str, out: Path):
    txt = SRC.read_text(encoding="latin-1")
    head, data = txt.split("DATA;", 1)
    ent = dict(re.findall(r"#(\d+)\s*=\s*(.*?);\s*(?=#\d+\s*=|ENDSEC)", data, re.S))
    refs = {k: re.findall(r"#(\d+)", v) for k, v in ent.items()}
    prod = [k for k, v in ent.items() if re.match(rf"PRODUCT\s*\(\s*'{re.escape(part)}'", v)]
    assert len(prod) == 1, prod
    up = lambda kind, ids: [k for k, v in ent.items() if v.startswith(kind) and set(refs[k]) & set(ids)]  # noqa: E731
    form = up("PRODUCT_DEFINITION_FORMATION", prod)
    pdef = [k for k in up("PRODUCT_DEFINITION", form) if ent[k].startswith(("PRODUCT_DEFINITION ", "PRODUCT_DEFINITION("))]
    shape = up("PRODUCT_DEFINITION_SHAPE", pdef)
    sdr = up("SHAPE_DEFINITION_REPRESENTATION", shape)
    todo, keep = list(sdr), set()
    rep = {r for s in sdr for r in refs[s]}
    link = [k for k, v in ent.items() if v.startswith("SHAPE_REPRESENTATION_RELATIONSHIP") and set(refs[k]) & rep]
    todo += link
    while todo:
        k = todo.pop()
        if k not in keep:
            keep.add(k)
            todo += refs[k]
    body = "\n".join(f"#{k}={ent[k]};" for k in sorted(keep, key=int))
    out.write_text(head + "DATA;\n" + body + "\nENDSEC;\nEND-ISO-10303-21;\n", encoding="latin-1", newline="\n")
    print(part, len(keep), "entities")


if __name__ == "__main__":
    pick(sys.argv[1], Path(sys.argv[2]))
