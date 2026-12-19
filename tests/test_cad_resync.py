"""CAD-RESYNC-AUTO: a merged task that saved Gabriel's CAD queues one CAD-RESYNC task; a read-only needs_sw task
queues none; never two for one merge; the queue is validated by run2's own validate_queue (hot-reload checks).
Temp CAD folder, temp backups, temp QUEUE.json: nothing real is read or written."""
from __future__ import annotations

import importlib.util
import json
import os
import subprocess
import sys
import zipfile
from pathlib import Path

import pytest

from px2_twin import cad_stale as CS
from tools import cad_resync as R

REPO = Path(__file__).resolve().parents[1]


def _run2_validate():
    spec = importlib.util.spec_from_file_location("run2_for_resync_test", REPO / "run2" / "run2.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)

    def check(data):
        _, tasks, errs = m.validate_queue(data)
        if not errs:
            m.index_queue(tasks)        # what reload_queue also asks of a new queue
        return errs
    return check


VALIDATE = _run2_validate()


def _task(tid, needs_sw=True, deps=()):
    return {"id": tid, "tier": 2, "mode": "auto", "needs_sw": needs_sw, "deps": list(deps),
            "tests": "tests/test_line_endings.py", "title": f"{tid} title", "acceptance": ["one line"]}


@pytest.fixture()
def env(tmp_path: Path):
    cad = tmp_path / "PX2"
    for rel, txt in {"Components/A.SLDPRT": "part A v1", "Components/B.SLDPRT": "part B v1",
                     "Assemblies/X.SLDASM": "asm X v1", "Components/A.SLDDRW": "drawing v1",
                     "PX2.SLDASM": "top v1"}.items():
        p = cad / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(txt, encoding="utf-8")
    bdir = cad / "_backups"
    bdir.mkdir()
    repo = tmp_path / "repo"
    repo.mkdir()
    q = repo / "QUEUE.json"
    tasks = [_task("T-SW"), _task("T-RO"), _task("T-OTHER"), _task("T-TWIN", needs_sw=False),
             _task("CAD-RESYNC-OLD", deps=["T-SW"])]
    # the coordinator's mixed formatting: the first task at 1 space, the last at 2 (as in run2/QUEUE.json)
    text = json.dumps({"_note": "test queue", "settings": {}, "tasks": tasks[:-1]}, indent=1, ensure_ascii=False)
    last = "\n".join("  " + ln for ln in json.dumps(tasks[-1], indent=1).splitlines())
    text = text[:text.rstrip().rindex("]")].rstrip() + ",\n" + last + "\n ]\n}\n"
    assert json.loads(text)["tasks"] == tasks
    q.write_bytes(text.encode("utf-8"))
    clock = [1_700_000_000.0]

    def backup(tid, rnd=0, empty=False):
        """A run2-style pre-session backup (backup_cad: the CAD folders and top-level CAD files), each one later."""
        name = f"PX2_backup_2026-12-19_{tid}_run2" + (f"_round{rnd}" if rnd else "") + ".zip"
        z = bdir / name
        with zipfile.ZipFile(z, "w", compression=zipfile.ZIP_DEFLATED) as zf:
            if not empty:
                for sub in ("Assemblies", "Components"):
                    for f in sorted((cad / sub).rglob("*")):
                        if f.is_file():
                            zf.write(f, f.relative_to(cad).as_posix())
                zf.write(cad / "PX2.SLDASM", "PX2.SLDASM")
        clock[0] += 600
        os.utime(z, (clock[0], clock[0]))
        return z

    def save(rel, txt):
        """A SolidWorks save: same length content, so only the CRC tells (the folder hash path is exercised)."""
        p = cad / rel
        old = p.read_text(encoding="utf-8")
        assert len(txt) == len(old)
        p.write_text(txt, encoding="utf-8")
        clock[0] += 60
        os.utime(p, (clock[0], clock[0]))

    def merge(tid, **kw):
        t = next(x for x in json.loads(q.read_text(encoding="utf-8"))["tasks"] if x["id"] == tid) \
            if tid != "T-GONE" else _task("T-GONE")
        return R.queue_after_merge(t, repo=repo, queue_path=q, validate=VALIDATE, cad_dir=cad, backup_dir=bdir,
                                   merged_sha="", changed=kw.get("changed", []))

    return {"cad": cad, "bdir": bdir, "repo": repo, "q": q, "text": text, "backup": backup, "save": save,
            "merge": merge}


def _ids(q: Path) -> list[str]:
    return [t["id"] for t in json.loads(q.read_text(encoding="utf-8"))["tasks"]]


def test_a_cad_writing_merge_queues_one_resync_from_the_template(env):
    env["backup"]("T-SW")
    env["save"]("Components/A.SLDPRT", "part A v2")
    env["save"]("Assemblies/X.SLDASM", "asm X v2")
    env["save"]("Components/A.SLDDRW", "drawing v2")     # a drawing does not stale a derived geometry file
    line = env["merge"]("T-SW")
    assert line.startswith("CAD-RESYNC-T-SW queued after T-SW merged (2 part(s): A, X")
    data = json.loads(env["q"].read_text(encoding="utf-8"))
    assert VALIDATE(data) == []
    t = data["tasks"][-1]
    assert t["id"] == "CAD-RESYNC-T-SW" and t["needs_sw"] is True and t["tier"] == 2 and t["deps"] == ["T-SW"]
    assert t["resync"]["parts"] == ["A", "X"]
    assert t["resync"]["cad_files"] == ["Assemblies/X.SLDASM", "Components/A.SLDPRT"]
    assert t["spec"].startswith("docs/cad/CAD-RESYNC.md")      # run2/specs/CAD-RESYNC.md wins once it exists
    acc = " ".join(t["acceptance"])
    assert "--parts A X" in acc and "reviewer's file" in acc and "needs_human" in acc and '"stale": []' in acc
    # the coordinator's text is kept byte for byte up to the new task
    new = env["q"].read_text(encoding="utf-8")
    cut = len(env["text"].rstrip().rstrip("}").rstrip().rstrip("]").rstrip())     # just after the last task's "}"
    assert new[:cut] == env["text"][:cut] and new.endswith("\n ]\n}\n")


def test_a_read_only_needs_sw_merge_queues_none(env, tmp_path):
    env["backup"]("T-RO")
    # it committed an open refusal (parts some earlier task saved): no resync for a read-only task
    pend = env["repo"] / "data/cad_sync/pending/2026-12-19_ro.pending.json"
    pend.parent.mkdir(parents=True)
    pend.write_text(json.dumps({"status": "open", "task": "T-RO", "refused": ["Sear"]}), encoding="utf-8")
    before = env["q"].read_bytes()
    line = env["merge"]("T-RO", changed=[("A", "data/cad_sync/pending/2026-12-19_ro.pending.json")])
    assert "only read the CAD; no resync queued" in line
    assert env["q"].read_bytes() == before


def test_never_two_for_one_merge(env):
    env["backup"]("T-SW")
    env["save"]("Components/B.SLDPRT", "part B v2")
    env["merge"]("T-SW")
    once = env["q"].read_bytes()
    line = env["merge"]("T-SW")         # a second call for the same merged task (train retry, reopen, restart)
    assert "already in QUEUE.json, not queued twice" in line
    assert env["q"].read_bytes() == once
    assert _ids(env["q"]).count("CAD-RESYNC-T-SW") == 1


def test_not_needs_sw_and_resync_tasks_queue_nothing(env):
    env["backup"]("T-TWIN")
    env["save"]("Components/A.SLDPRT", "part A v2")
    before = env["q"].read_bytes()
    assert env["merge"]("T-TWIN") == ""
    env["backup"]("CAD-RESYNC-OLD")
    env["save"]("Components/B.SLDPRT", "part B v2")
    assert "reads the CAD only" in env["merge"]("CAD-RESYNC-OLD")
    assert env["q"].read_bytes() == before


def test_each_session_ends_at_the_next_backup_and_empty_zips_are_no_boundary(env):
    env["backup"]("T-SW")
    env["save"]("Components/A.SLDPRT", "part A v2")
    env["backup"]("SW", empty=True)                # run2's 22-byte empty zip: not a boundary
    env["save"]("Assemblies/X.SLDASM", "asm X v2")
    env["backup"]("T-OTHER")                        # the next needs_sw session starts here: its saves are its own
    env["save"]("Components/B.SLDPRT", "part B v2")
    env["backup"]("T-SW", rnd=2)                    # T-SW's rework round
    env["save"]("PX2.SLDASM", "top v2")
    w = R.cad_written("T-SW", env["bdir"], env["cad"])
    assert w["files"] == ["Assemblies/X.SLDASM", "Components/A.SLDPRT", "PX2.SLDASM"]
    assert [s["against"] for s in w["segments"]] == ["PX2_backup_2026-12-19_T-OTHER_run2.zip", "the CAD folder at merge"]
    assert R.cad_written("T-OTHER", env["bdir"], env["cad"])["files"] == ["Components/B.SLDPRT"]


def test_no_backup_falls_back_on_the_refusal_the_merge_committed(env):
    pend = env["repo"] / "data/cad_sync/pending/2026-12-19_sw.pending.json"
    pend.parent.mkdir(parents=True)
    pend.write_text(json.dumps({"status": "open", "task": "T-SW", "refused": ["Sear", "SearSpring"]}),
                    encoding="utf-8")
    assert "no run2 backup to compare" in env["merge"]("T-SW")      # nothing committed by the merge: nothing queued
    line = env["merge"]("T-SW", changed=[("A", "data/cad_sync/pending/2026-12-19_sw.pending.json")])
    assert line.startswith("CAD-RESYNC-T-SW queued")
    t = json.loads(env["q"].read_text(encoding="utf-8"))["tasks"][-1]
    assert t["resync"]["parts"] == ["Sear", "SearSpring"] and t["resync"]["cad_files"] == []


def test_a_queue_that_does_not_validate_is_not_written(env):
    env["backup"]("T-GONE")              # merged, but no longer in QUEUE.json: its resync's dep would be unknown
    env["save"]("Components/A.SLDPRT", "part A v2")
    before = env["q"].read_bytes()
    line = env["merge"]("T-GONE")
    assert "not queued: the queue with it does not validate" in line and "unknown dep 'T-GONE'" in line
    assert env["q"].read_bytes() == before


def test_the_hook_never_raises(env):
    env["q"].write_text("{not json", encoding="utf-8")
    line = R.queue_after_merge(_task("T-SW"), repo=env["repo"], queue_path=env["q"], validate=VALIDATE,
                               cad_dir=env["cad"], backup_dir=env["bdir"], changed=[])
    assert "CAD resync check failed" in line


# ------------------------------------------------------------------ the stale list a resync (and CUT-READY) ends on
def _manifest(tmp_path: Path, cad: Path) -> tuple[Path, Path]:
    rows = [{"derived": "docs/x/trig.json", "what": "outline", "task": "T", "read_on": "2026-12-01",
             "sources": [{"cad": "Components/A.SLDPRT", "sha256": CS.sha256(cad / "Components/A.SLDPRT")}]},
            {"derived": "docs/x/plate.json", "what": "plate", "task": "T", "read_on": "2026-12-01",
             "sources": [{"cad": "Components/B.SLDPRT", "sha256": CS.sha256(cad / "Components/B.SLDPRT")}]}]
    man = tmp_path / "derived.json"
    man.write_text(json.dumps({"rows": rows}), encoding="utf-8")
    pend = tmp_path / "pending"
    pend.mkdir()
    return man, pend


def test_stale_list_for_some_parts(env, tmp_path):
    man, pend = _manifest(tmp_path, env["cad"])
    env["save"]("Components/B.SLDPRT", "part B v2")
    rep = CS.stale_report(env["cad"], man, pend)
    assert [r["derived"] for r in rep["stale"]] == ["docs/x/plate.json"] and not rep["ok"]
    assert CS.for_parts(rep, ["A"])["ok"] is True and CS.for_parts(rep, ["A"])["stale"] == []
    b = CS.for_parts(rep, ["b"])         # case does not matter (SolidWorks file names)
    assert [r["derived"] for r in b["stale"]] == ["docs/x/plate.json"] and b["ok"] is False


def test_the_stale_command_runs_with_json_as_cut_ready_calls_it(env, tmp_path):
    """CUT-READY's acceptance: `python -m px2_twin.cad_stale --json` from the repo root; exit 0 empty, 1 not."""
    man, pend = _manifest(tmp_path, env["cad"])
    cmd = [sys.executable, "-m", "px2_twin.cad_stale", "--json", "--cad", str(env["cad"]), "--manifest", str(man),
           "--pending", str(pend)]
    p = subprocess.run(cmd, cwd=REPO, capture_output=True, text=True, timeout=120)
    assert p.returncode == 0, p.stderr
    d = json.loads(p.stdout)
    assert d["ok"] is True and d["stale"] == [] and d["pending_refusals"] == []
    env["save"]("Components/A.SLDPRT", "part A v2")
    p = subprocess.run(cmd, cwd=REPO, capture_output=True, text=True, timeout=120)
    assert p.returncode == 1 and [r["derived"] for r in json.loads(p.stdout)["stale"]] == ["docs/x/trig.json"]
    p = subprocess.run(cmd + ["--parts", "B"], cwd=REPO, capture_output=True, text=True, timeout=120)
    assert p.returncode == 0 and json.loads(p.stdout)["parts"] == ["B"]


def test_a_same_size_save_with_the_old_time_is_still_seen(env):
    """Hash, not size and time: a save the zip's 2 s time resolution (or a restored mtime) would hide."""
    p = env["cad"] / "Components/A.SLDPRT"
    st = p.stat()
    env["backup"]("T-SW")
    p.write_text("part A v9", encoding="utf-8")
    os.utime(p, ns=(st.st_atime_ns, st.st_mtime_ns))
    assert R.cad_written("T-SW", env["bdir"], env["cad"])["files"] == ["Components/A.SLDPRT"]
