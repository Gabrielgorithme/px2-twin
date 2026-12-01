"""TRIG-18: dump, compare and tabulate latch_contact on the shipped presets. Every number is `simulated`.

    python docs/trigger_v3/preset_results.py dump <tree> <out_dir> [preset[@mu],...]
    python docs/trigger_v3/preset_results.py compare <dir_a> <dir_b>
    python docs/trigger_v3/preset_results.py table <dir_before> <dir_after> [out.md]
    python docs/trigger_v3/preset_results.py n1 [rev_before] [rev_after]

dump     runs latch_contact (with its upstream sims) of each preset with the code of <tree> (a clone or a
         `git archive` tree) and writes <out_dir>/<preset>.json: the whole output model, every check, and a
         full-precision trace (float.hex) of the solver: the pose at every frame, every hold test of the pull
         statics with its result and pose, and every evaluation of the trigger forces. `preset@0.30` overrides
         latch.mu. Default: every preset in <tree>/data/presets at its own mu.
compare  field by field: every leaf of output, checks and trace of every preset in both folders. Exit code 1 on
         any difference. Floats are compared exactly (the JSON holds repr / hex values).
table    the audit TRIG-01.1 N1 table: results of the shipped presets before and after.
n1       the whole of N1 in one command: `git archive` of rev_before (default d2976cb52ef7, origin/main before
         TRIG-01, the base of that audit) and of rev_after (default HEAD) into audit_out/trig18/n1/, a dump of each
         (two processes), and docs/trigger_v3/presets_before_after.md written from them. About 5 min on Winder.
"""
import json
import sys
import time
from pathlib import Path

MU_CASES = (0.05, 0.30)


def _hex(v):
    return float(v).hex() if isinstance(v, float) else v


def dump(tree: str, out_dir: str, which: str | None) -> None:
    tree_p = Path(tree).resolve()
    sys.path.insert(0, str(tree_p))
    from px2_twin.core.engine import TwinEngine, apply_overrides, load_preset
    from px2_twin.core.paths import PRESETS_DIR, PROJECT_DIR
    from px2_twin.sims.latch_contact import sim as S

    assert Path(PROJECT_DIR).resolve() == tree_p, f"px2_twin imported from {PROJECT_DIR}, not {tree_p}"
    out_p = Path(out_dir)
    out_p.mkdir(parents=True, exist_ok=True)
    jobs = which.split(",") if which else sorted(p.stem for p in Path(PRESETS_DIR).glob("*.json"))

    trace: list = []
    L = S._LatchSim

    def pose(s):
        return [_hex(s.nut.deg), _hex(s.searB.deg) if s.searB else None, _hex(s.trigB.deg) if s.trigB else None,
                _hex(float(s.sx)), _hex(float(s.sy)), _hex(float(s.t))]

    snap0 = L._snapshot_frame

    def snap(self, phase, force_info=None):
        trace.append(["frame", phase, *pose(self)])
        return snap0(self, phase, force_info)

    L._snapshot_frame = snap
    if hasattr(L, "_held_at"):
        held0 = L._held_at

        def held(self, deg, ref, *a, **k):
            r = held0(self, deg, ref, *a, **k)
            trace.append(["hold", _hex(float(deg)), bool(r), *pose(self)])
            return r

        L._held_at = held
    ev0 = S._eval_trigger_forces

    def ev(sim, *a, **k):
        fi = ev0(sim, *a, **k)
        trace.append(["forces", *[_hex(fi[k2]) if isinstance(fi[k2], float) else fi[k2]
                                  for k2 in ("N_ns", "N_st", "F_trig", "neutral_deg", "mu_min")]])
        return fi

    S._eval_trigger_forces = ev

    for job in jobs:
        name, _, mu = job.partition("@")
        d = load_preset(name)
        if mu:
            d = apply_overrides(d, {"latch.mu": float(mu)})
        del trace[:]
        t0 = time.perf_counter()
        res = TwinEngine().run(d, targets=["latch_contact"])
        dt = time.perf_counter() - t0
        lc = res.sims["latch_contact"]
        checks = [c.model_dump() for c in res.checks if c.sim == "latch_contact"]
        rec = {"preset": name, "mu": float(mu) if mu else None, "tree": str(tree_p),
               "seconds_latch_contact": round(res.timings_ms["latch_contact"] / 1000.0, 1), "seconds_total": round(dt, 1),
               "output": lc, "checks": checks, "trace": list(trace)}
        (out_p / (job.replace("@", "_mu") + ".json")).write_text(json.dumps(rec), encoding="utf-8")
        print(f"{job}: {dt:.1f} s, break {lc.get('sear_break_deg')}, {len(trace)} trace rows", flush=True)


def _diff(a, b, path, out):
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted(set(a) | set(b)):
            if k not in a or k not in b:
                out.append((f"{path}.{k}", a.get(k, "<absent>"), b.get(k, "<absent>")))
            else:
                _diff(a[k], b[k], f"{path}.{k}", out)
    elif isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            out.append((f"{path}.len", len(a), len(b)))
        for i, (x, y) in enumerate(zip(a, b)):
            _diff(x, y, f"{path}[{i}]", out)
    elif type(a) is not type(b) or a != b:
        out.append((path, a, b))


def _leaves(x) -> int:
    if isinstance(x, dict):
        return sum(_leaves(v) for v in x.values())
    if isinstance(x, list):
        return sum(_leaves(v) for v in x)
    return 1


def compare(dir_a: str, dir_b: str) -> int:
    fa = {p.name for p in Path(dir_a).glob("*.json")}
    fb = {p.name for p in Path(dir_b).glob("*.json")}
    bad = 0
    for only in sorted(fa ^ fb):
        print(f"{only}: in one folder only")
        bad += 1
    for f in sorted(fa & fb):
        a = json.loads((Path(dir_a) / f).read_text(encoding="utf-8"))
        b = json.loads((Path(dir_b) / f).read_text(encoding="utf-8"))
        out: list = []
        for part in ("output", "checks", "trace"):
            _diff(a[part], b[part], part, out)
        n = {part: _leaves(a[part]) for part in ("output", "checks", "trace")}
        print(f"{f}: {len(out)} differences in {n['output']} output + {n['checks']} check + {n['trace']} trace leaves; "
              f"latch_contact {a['seconds_latch_contact']} s -> {b['seconds_latch_contact']} s")
        for path, x, y in out[:12]:
            print(f"    {path}: {x!r} != {y!r}")
        bad += len(out)
    print("IDENTICAL" if not bad else f"DIFFERENT: {bad}")
    return 1 if bad else 0


def _check(rec, cid):
    return next((c for c in rec["checks"] if c["id"] == cid), None)


def table(dir_a: str, dir_b: str, out_md: str | None) -> str:
    cols = [("break deg", lambda r: r["output"]["sear_break_deg"], "{:.4f}"),
            ("latched nut angle deg", lambda r: r["output"]["th_latched_deg"], "{:.4f}"),
            ("peak pull N", lambda r: r["output"]["peak_trigger_pull_N"], "{:.2f}"),
            ("hold angle deg", lambda r: r["output"]["trigger_neutral_angle_deg"], "{:.2f}"),
            ("latched N_ns N", lambda r: r["output"]["latched_N_ns_N"], "{:.1f}"),
            ("latched N_st N", lambda r: r["output"]["latched_N_st_N"], "{:.1f}"),
            ("overtravel mm", lambda r: r["output"]["overtravel_mm"], "{:.4f}"),
            ("string lift mm", lambda r: r["output"]["max_string_lift_mm"], "{:.4f}"),
            ("mu_min", lambda r: r["output"]["mu_min_self_hold"], "{:.4f}"),
            ("Hertz MPa", lambda r: r["output"]["nut_sear_hertz_MPa"], "{:.1f}"),
            ("min push deg", lambda r: r["output"]["min_push_deg"], "{:.3f}"),
            ("corner check mm", lambda r: (_check(r, "latch_corner_contact") or {}).get("value"), "{}"),
            ("contact model", lambda r: r["output"].get("st_contact_model", "polygon (field absent)"), "{}")]
    lines = ["| preset | mu | " + " | ".join(c[0] for c in cols) + " | checks that changed status |",
             "|---|---|" + "---|" * (len(cols) + 1)]
    for f in sorted(p.name for p in Path(dir_b).glob("*.json")):
        b = json.loads((Path(dir_b) / f).read_text(encoding="utf-8"))
        new = not (Path(dir_a) / f).exists()            # a preset that did not exist before: one column of values
        a = b if new else json.loads((Path(dir_a) / f).read_text(encoding="utf-8"))
        cells = []
        for _, get, fmt in cols:
            va, vb = get(a), get(b)
            sa = fmt.format(va) if va is not None else "none"
            sb = fmt.format(vb) if vb is not None else "none"
            cells.append(sa if sa == sb else f"{sa} → {sb}")
        sa = {c["id"]: c["status"] for c in a["checks"]}
        sb = {c["id"]: c["status"] for c in b["checks"]}
        moved = [f"{k} {sa.get(k, 'absent')} → {sb.get(k, 'absent')}" for k in sorted(set(sa) | set(sb)) if sa.get(k) != sb.get(k)]
        fails = sorted(k for k, v in sb.items() if v == "FAIL")
        mu = _check(b, "latch_self_hold")["limit"]
        lines.append(f"| `{b['preset']}` | {mu} | " + " | ".join(cells) + " | "
                     + ("preset added after the base, no 'before'" if new else ("; ".join(moved) if moved else "none"))
                     + f" (FAIL after: {', '.join(fails) if fails else 'none'}) |")
    text = "\n".join(lines) + "\n"
    print(text)
    if out_md:
        Path(out_md).write_text(text, encoding="utf-8", newline="\n")
    return text


N1_HEAD = """# Shipped presets before and after TRIG-01 (audit TRIG-01.1, N1)

Written by `python docs/trigger_v3/preset_results.py n1` (TRIG-18). Do not edit by hand: run the command again.

Every number is `simulated`: the 2D latch twin (rigid parts, Coulomb friction, quasi-static), one full run of
`latch_contact` per preset with its own upstream sims, at the preset's own friction and steps. Frame B, mm, N, deg.

- before: `{before}` (`origin/main` before the merge of TRIG-01, the base of audit TRIG-01.1). The break was found by
  the stepping loop of `relax()` and reported on the output grid (0.25 deg, 0.125 for the candidate).
- after: `{after}`. The break comes from the contact-constrained statics on a 2^-12 deg lattice; the candidate's
  sear-trigger contact is exact (true circle on true lines and arcs); the presets without generator features
  (the three old ones and `asbuilt_2026_11_30`) keep the polygon contact.

A cell with one value did not change. `x → y` is before → after.

"""

N1_FOOT = """
Reading it:

- No check changes status in any preset that exists on both sides. The three old presets keep their FAILs; they are
  the design being replaced. `frozen_cad_nut_z16` keeps `latch_convergence` FAIL: its minimum push angle moves with
  the travel step (see `latching_step.md`), as on the base.
- `trigger_v3_candidate`: the R4 value read by `latch_corner_contact` went from 0.409 to 0.320 mm at mu 0.15 against
  a limit of 0.3. That 'before' is `origin/main`, not the faceted intermediate of the TRIG-01 branch (0.405 / 0.322 /
  0.292 at mu 0.05 / 0.15 / 0.30), which never was on main.
- `asbuilt_2026_11_30` did not exist on the base; its values are those of the current code only.
- The speed-up of TRIG-18 changes none of these numbers (`test_time.md`: every output field identical).

Files: dumps of both sides, with a full-precision solver trace, in `audit_out/trig18/n1/` (git-ignored).
"""


def n1(rev_before: str = "d2976cb52ef7", rev_after: str = "HEAD") -> None:
    import subprocess
    import zipfile
    root = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").exists())
    work = root / "audit_out" / "trig18" / "n1"
    work.mkdir(parents=True, exist_ok=True)
    full = {}
    procs = []
    for side, rev in (("before", rev_before), ("after", rev_after)):
        full[side] = subprocess.run(["git", "rev-parse", "--short=10", rev], cwd=root, capture_output=True, text=True,
                                    check=True).stdout.strip()
        tree = work / f"tree_{side}_{full[side]}"
        if not (tree / "pyproject.toml").exists():
            z = work / f"{side}_{full[side]}.zip"
            subprocess.run(["git", "archive", "--format=zip", "-o", str(z), rev], cwd=root, check=True)
            with zipfile.ZipFile(z) as zf:
                zf.extractall(tree)
        out = work / side
        for old in out.glob("*.json"):                   # dumps of an earlier run: moved aside, never deleted
            (out / "_archive").mkdir(exist_ok=True)
            old.replace(out / "_archive" / old.name)
        procs.append(subprocess.Popen([sys.executable, str(Path(__file__).resolve()), "dump", str(tree), str(out)]))
    assert all(p.wait() == 0 for p in procs), "a dump failed"
    text = table(str(work / "before"), str(work / "after"), None)
    doc = root / "docs" / "trigger_v3" / "presets_before_after.md"
    doc.write_text(N1_HEAD.format(before=full["before"], after=full["after"]) + text + N1_FOOT, encoding="utf-8", newline="\n")
    print(f"wrote {doc}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")     # tables hold non-ASCII characters
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "dump":
        dump(sys.argv[2], sys.argv[3], sys.argv[4] if len(sys.argv) > 4 else None)
    elif cmd == "compare":
        sys.exit(compare(sys.argv[2], sys.argv[3]))
    elif cmd == "table":
        table(sys.argv[2], sys.argv[3], sys.argv[4] if len(sys.argv) > 4 else None)
    elif cmd == "n1":
        n1(*sys.argv[2:4])
    else:
        print(__doc__)
        sys.exit(2)
