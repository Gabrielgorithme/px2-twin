"""Step 4b: the two export records that tests tie to derived.json take the same hashes, by the same rule (restamp.verdict, conditions a, b, c).

  data/latch_export/latch_2026-12-29/parts.json    the parts the latch sim reads
  docs/cad/CAD-RESYNC-BOW/sw_export.json           the STEP copies, the cam's FE among them (LeftCam)

The hash of the file the export really read stays beside the new one, in full (`sha256_at_export`, `sources_at_export`). Geometry, STEP hashes,
volumes and boxes are not touched. Anything the rule refuses keeps its hash and is printed.

    python docs/cad/CAD-HASH-2027/restamp_exports.py            # check only, writes nothing
    python docs/cad/CAD-HASH-2027/restamp_exports.py --write
"""
import json
import sys

import restamp as R

LATCH = R.REPO / "data/latch_export/latch_2026-12-29/parts.json"
STEPS = R.REPO / "docs/cad/CAD-RESYNC-BOW/sw_export.json"


def main(argv):
    f30, f31 = (R.read(R.REC / n)["cad_files"]["files"] for n in ("2026-12-30_resyncriser.json", "2026-12-31_sw2027.json"))
    ev, root, cache = R.read(R.HERE / "evidence.json")["files"], R.cad_dir(), {}

    def disk(cad):
        if cad not in cache:
            cache[cad] = R.sha256(root / cad) if (root / cad).is_file() else None
        return cache[cad]

    def stamp(rec, name):
        """Returns True when this record took today's hash."""
        why = R.verdict(rec, f30, f31, disk, ev)
        if why:
            print(f"  kept: {name} {rec['cad']}: {why}")
            return False
        old = rec["sha256"]
        rec.update(sha256=f31[rec["cad"]]["sha256"], sha256_at_export=old, restamped=R.WHY + old[:12])
        return True

    latch, steps = R.read(LATCH), R.read(STEPS)
    n = {"latch parts": sum(stamp(p, "latch") for p in latch["parts"])}
    before, moved = dict(latch["sources"]), 0
    for cad, h in before.items():
        rec = dict(cad=cad, sha256=h)
        if stamp(rec, "latch source"):
            latch["sources"][cad] = rec["sha256"]
            moved += 1
    if moved:
        latch["sources_at_export"] = before
    n["latch sources"] = moved
    n["STEP copies"] = sum(stamp(v, "STEP") for v in steps.values() if isinstance(v, dict) and "cad" in v)
    write = "--write" in argv
    print("re-stamped:" if write else "would re-stamp:", n)
    if write and any(n.values()):
        for p, d in ((LATCH, latch), (STEPS, steps)):
            p.write_text(json.dumps(d, indent=1) + "\n", encoding="utf-8", newline="\n")
    return n


if __name__ == "__main__":
    R.refusals()
    main(sys.argv[1:])
