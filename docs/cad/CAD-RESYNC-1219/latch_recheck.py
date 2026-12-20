"""CAD-RESYNC-1219: TRIG-CHK1 latch checks (517 / 600 N) and the TRIG-HW final load cases re-run on SEAR-CAD's merged
sear and spring, with SEAR-CAD's latch twin (docs/sear_cad/latch_cad.py -> docs/sear_bush/bush_twin.py, nothing edited).

The sear's latch geometry (nose, lobe, pivot) is unchanged by SEAR-CAD (its handoff, Part C); what the merge changes in
the latch twin is the sear spring torque at the latch: s -14.0 N mm (old stock spring) -> s -12.7 .. -10.1 N mm (new
1.4 mm stock spring, SEAR-CAD session 18 band). Each spring value is run at the drawn rest -0.95 deg on the four
TRIG-HW final loads (517 / 600 N x mu 0.05 / 0.30).

    python docs/cad/CAD-RESYNC-1219/latch_recheck.py run [workers]   -> audit_out/cad_resync_1219/latch/rows.jsonl
    python docs/cad/CAD-RESYNC-1219/latch_recheck.py table           -> docs/cad/CAD-RESYNC-1219/latch_recheck.json
Labels: simulated (2D latch twin); spring torques and tolerance-free nominal geometry assumed (SEAR-CAD design values).
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "docs" / "sear_cad"))
import latch_cad as LC  # noqa: E402

LC.RAW = ROOT / "audit_out" / "cad_resync_1219" / "latch"
SPRINGS = {"old (s -14.0, 12-16 spring)": "l2cad_v-0.52_c2.8_s-14.0",
           "new, low end (s -12.7)": "l2cad_v-0.52_c2.8_s-12.7",
           "new, high end (s -10.1)": "l2cad_v-0.52_c2.8_s-10.1"}
LOADS = ("d517_mu005", "d517_mu030", "d600_mu005", "d600_mu030")
REST = -0.95


def _tasks():
    return [("nom", (d, l, REST, None, False)) for d in SPRINGS.values() for l in LOADS]


def run(workers="3"):
    from concurrent.futures import ProcessPoolExecutor
    import multiprocessing as mp
    B = LC.patch("nom")
    LC.RAW.mkdir(parents=True, exist_ok=True)
    path = LC.RAW / "rows.jsonl"
    done = {json.loads(l)["case_band"] for l in path.read_text().splitlines() if l.strip()} if path.exists() else set()
    todo = [t for t in _tasks() if LC.cname(*t) not in done]
    print(f"{len(todo)} to run", flush=True)
    with ProcessPoolExecutor(max_workers=int(workers), mp_context=mp.get_context("spawn"), max_tasks_per_child=1) as ex:
        for task, r in zip(todo, ex.map(LC._job, todo)):
            r["case_band"] = LC.cname(*task)
            with path.open("a", encoding="utf-8", newline="\n") as f:
                f.write(json.dumps(r, default=str) + "\n")
            s = B.summary(r)
            print(f"{r['case_band']:56s} cap {s.get('captured')} rel {s.get('released')} break {s.get('R7_break_deg')} "
                  f"pull {s.get('R8_lower_N')}-{s.get('R8_upper_N')} R3 {s.get('R3_mm')} fails {s.get('fails')}", flush=True)


def table():
    B = LC.patch("nom")
    rows = {}
    for l in (LC.RAW / "rows.jsonl").read_text(encoding="utf-8").splitlines():
        if l.strip():
            r = json.loads(l)
            rows[r["case_band"]] = B.summary(r)
    out = {"_labels": "simulated (2D latch twin, SEAR-CAD design l2cad_v-0.52_c2.8, rest -0.95 deg, nominal "
                      "geometry); spring torques assumed (SEAR-CAD band)", "springs": SPRINGS, "rows": {}}
    for lab, d in SPRINGS.items():
        for l in LOADS:
            out["rows"][f"{d}|{l}"] = rows.get(LC.cname("nom", (d, l, REST, None, False)))
    (HERE / "latch_recheck.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    print("| load | spring | capture / release | break deg | pull N (low-high) | R1 mm | R3 mm | R4 mm | N_ns N | fails |")
    print("|---|---|---|---|---|---|---|---|---|---|")
    for l in LOADS:
        for lab, d in SPRINGS.items():
            s = out["rows"][f"{d}|{l}"] or {}
            print(f"| {l} | {lab} | {s.get('captured')} / {s.get('released')} | {s.get('R7_break_deg')} | "
                  f"{s.get('R8_lower_N')}-{s.get('R8_upper_N')} | {s.get('R1_mm')} | {s.get('R3_mm')} | {s.get('R4_mm')} | "
                  f"{s.get('N_ns')} | {', '.join(s.get('fails') or []) or 'none'} |")


if __name__ == "__main__":
    {"run": run, "table": table}[sys.argv[1]](*sys.argv[2:])
