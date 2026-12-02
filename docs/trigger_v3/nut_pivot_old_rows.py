"""TRIG-14: the pre-TRIG-12 step-1 rows as a runs file, for nut_pivot_compact.py's before/after table.

    python docs/trigger_v3/nut_pivot_old_rows.py <out.jsonl> [<commit>]

The runs of 2026-12-01 (legacy pull, legacy force evaluator) were in audit_out/trig14/runs.jsonl on Winder, which was
retired on 2026-12-02 with that disk. The same rows, with their statuses as computed then, are committed in
docs/trigger_v3/nut_pivot_tables.json at fab21ec8 (the head audited in TRIG-14.3, before the rerun). This reads them
back from git; nothing is recomputed. Every value `simulated`.
"""
import json
import subprocess
import sys


def main(out, commit="fab21ec8"):
    txt = subprocess.run(["git", "show", f"{commit}:docs/trigger_v3/nut_pivot_tables.json"], capture_output=True,
                         text=True, encoding="utf-8", check=True).stdout
    with open(out, "w", encoding="utf-8", newline="\n") as fh:
        for r in json.loads(txt)["rows"]:
            r = dict(r, F_req=r["F"], F_N=r["F"], step_div=1.0, kw=None)
            fh.write(json.dumps(r) + "\n")


if __name__ == "__main__":
    main(*sys.argv[1:])
