"""TWIN-CHK item 4: the validation register credits Run 2 audits (merge ``run2(<TASK>): ...`` + PASS report), each
for the files its own branch changed only, and says why a file without an audit is open. Tiny git repository."""

from __future__ import annotations

import subprocess
from pathlib import Path

import pytest

from px2_twin.core import validation as V
from px2_twin.core.paths import PROJECT_DIR

SNAP = f"data/cad_snapshots/{V.ENGINE_CAD_ID}.json"


def _g(root: Path, *args: str) -> str:
    return subprocess.run(["git", "-c", "user.name=test", "-c", "user.email=test@invalid", "-c", "core.autocrlf=false",
                           *args], cwd=root, capture_output=True, text=True, check=True).stdout.strip()


def _write(root: Path, files: dict[str, str]) -> None:
    for k, v in files.items():
        p = root / k
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(v.encode("utf-8"))


def _commit(root: Path, files: dict[str, str], msg: str) -> str:
    _write(root, files)
    _g(root, "add", "-A")
    _g(root, "commit", "-q", "-m", msg)
    return _g(root, "rev-parse", "HEAD")


def _run2_task(root: Path, task: str, files: dict[str, str], audited: bool = True) -> str:
    base = _g(root, "rev-parse", "HEAD")
    _g(root, "checkout", "-q", "-b", f"run2/{task}", base)
    c = _commit(root, files, f"{task} work")
    _g(root, "checkout", "-q", "main")
    _g(root, "merge", "-q", "--no-ff", "-m", f"run2({task}): title", c)
    if audited:
        _commit(root, {f"ops/audits/{task}.1.md": f"# Audit {task} #1 — PASS-WITH-NOTES\n"}, f"run2({task}): audit #1 PASS")
    return c


@pytest.fixture()
def repo(tmp_path: Path):
    root = tmp_path / "r"
    root.mkdir()
    _g(root, "init", "-q", "-b", "main")
    _commit(root, {"px2_twin/__init__.py": "", "px2_twin/sims/__init__.py": "",
                   "px2_twin/sims/s/__init__.py": "", "px2_twin/sims/s/a.py": "A = 1\n",
                   "px2_twin/sims/s/b.py": "B = 1\n", "ops/BOARD.json": '{"lanes": {}, "tasks": []}',
                   ".gitattributes": "* -text\n", SNAP: (PROJECT_DIR / SNAP).read_text(encoding="utf-8")}, "bootstrap")
    return root


def test_run2_audit_credits_only_its_own_files(repo, monkeypatch):
    monkeypatch.setattr(V, "_sim_upstreams", lambda: {"s": set()})
    t1 = _run2_task(repo, "TWIN-A", {"px2_twin/sims/s/a.py": "A = 2\n"})
    _run2_task(repo, "TWIN-B", {"px2_twin/sims/s/b.py": "B = 2\n"}, audited=False)  # merged, no PASS report
    tasks = V._run2_tasks(repo, "HEAD")
    assert [t["task"] for t in tasks] == ["TWIN-A"] and tasks[0]["commit"] == t1
    assert tasks[0]["own_code_changes"] == ["px2_twin/sims/s/a.py"]
    reg = V.seed(root=repo, sims=["s"])
    f = reg["sims"]["s"]["files"]
    assert f["px2_twin/sims/s/a.py"]["task"] == "TWIN-A" and f["px2_twin/sims/s/a.py"]["sha256"]
    assert [a["credited_by"] for a in reg["sims"]["s"]["audits"]] == [V.RUN2_CREDIT]
    # files TWIN-A did not change are not vouched for by it; the reason names the last commit
    for p in ("px2_twin/sims/s/b.py", "px2_twin/sims/s/__init__.py"):
        assert f[p]["sha256"] is None and "not an audited commit" in f[p]["open"]
    assert "TWIN-B work" in f["px2_twin/sims/s/b.py"]["open"]
    rep = V.evaluate({"s": []}, registry=reg, root=repo)
    assert rep.sims["s"].status == "changed"
    assert {n.split(":")[0] for n in rep.sims["s"].open_notes} == {p for p, v in f.items() if v["sha256"] is None}
