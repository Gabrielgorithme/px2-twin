"""run2/coord/gh_tests.py (Gabriel 12-22): what may be sent to GitHub's public machines, what comes back, what counts."""

import importlib.util
import json
import re
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
WORKFLOW = ROOT / ".github" / "workflows" / "gh_tests.yml"
SHA = "a" * 40


@pytest.fixture(scope="module")
def gh():
    spec = importlib.util.spec_from_file_location("_gh_tests", ROOT / "run2" / "coord" / "gh_tests.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_only_tracked_test_files_of_a_full_commit_id_are_accepted(gh):
    ok = "tests/test_a.py"
    names = [ok, "tests/test_a.py; echo x", "tests/$(x)/test_a.py", "../tests/test_a.py", "tests/helper.py", "tests/test_a.py\n"]
    tracked = set(names)        # even a tracked file with such a name is refused
    assert gh.check_request({"sha": SHA, "files": [ok]}, tracked) == ""
    for bad in names[1:]:
        assert gh.check_request({"sha": SHA, "files": [bad]}, tracked)
    assert gh.check_request({"sha": SHA, "files": ["tests/test_not_tracked.py"]}, tracked)
    assert gh.check_request({"sha": SHA, "files": []}, tracked) and gh.check_request({"sha": SHA, "files": [ok, ok]}, tracked)
    for sha in ("main", "a" * 39, SHA + "\n", None):
        assert gh.check_request({"sha": sha, "files": [ok]}, tracked)


def test_the_split_keeps_every_file_once_and_the_job_limit(gh):
    files = [f"px2_twin/web/3d/test_p{i}.py" for i in range(9)] + [f"tests/test_s{i}.py" for i in range(30)]
    secs = {f: 30.0 * (i + 1) for i, f in enumerate(files)}
    for jobs in (1, 2, 5, 14, 99):
        groups = gh.split(files, secs, jobs)
        assert sorted(f for g in groups for f in g) == sorted(files) and len(groups) <= min(jobs, gh.MAX_JOBS)
        if jobs > 1:
            assert not any({f.startswith(gh.TWIN) for f in g} == {True, False} for g in groups)


def test_public_text_carries_no_names_paths_or_keys(gh, monkeypatch):
    monkeypatch.setenv("USERNAME", "somebody")
    monkeypatch.setenv("COMPUTERNAME", "THATPC")
    key = "gh" + "p_" + "x" * 20
    t = gh.scrub("C:\\Users\\jane\\x C:\\\\Users\\\\jane\\\\y C:/Users/jane/z /home/jane/w jane@example.org " + key + " somebody on thatpc")
    for word in ("jane", key, "somebody", "thatpc"):
        assert word not in t.lower()


def test_results_fit_githubs_notices_and_no_verdict_is_lost(gh):
    rows = [{"file": f"tests/test_{i:03}.py", "v": "fail" if i % 3 else "pass", "s": 1.0, "n": 3, "failed": 1, "skipped": 0,
             "bad": ["b" * 150] * 6, "why": "w" * 600} for i in range(150)]
    parts = gh.pack(rows)
    assert len(parts) <= 10 and max(map(len, parts)) <= 4000
    back = gh.read_rows([{"title": "px2-tests", "message": p} for p in parts], [r["file"] for r in rows])
    assert {r["file"]: r["v"] for r in back} == {r["file"]: r["v"] for r in rows}
    cut = gh.read_rows([{"title": "px2-tests", "message": parts[0][:-9]}, {"title": "other", "message": parts[1]}], [r["file"] for r in rows])
    assert cut == []            # a cut or foreign notice is no answer, never a pass
    assert gh.read_rows([{"title": "px2-tests", "message": parts[0]}], ["tests/test_else.py"]) == []


def _repo(tmp_path):
    def git(*a, cwd=tmp_path / "w"):
        return subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", *a], cwd=cwd, check=True, capture_output=True, text=True).stdout.strip()
    (tmp_path / "w").mkdir()
    git("init", "-q", "-b", "main")
    git("config", "user.name", "t")
    git("config", "user.email", "t@t")
    (tmp_path / "w" / "a.txt").write_text("1")
    git("add", ".")
    git("commit", "-q", "-m", "one")
    return tmp_path / "w", git


def test_a_request_commit_carries_the_commit_under_test_and_never_needs_force(gh, tmp_path):
    w, git = _repo(tmp_path)
    git("init", "-q", "--bare", str(tmp_path / "o.git"))
    git("remote", "add", "origin", str(tmp_path / "o.git"))
    git("push", "-q", "origin", "main")
    tool = git("rev-parse", "HEAD")
    git("commit", "-q", "--allow-empty", "-m", "a merge not pushed yet")
    sha = git("rev-parse", "HEAD")
    for n in (1, 2):
        req = {"sha": sha, "files": ["tests/test_a.py"], "n": n}
        c = gh.request_commit(str(w), tool, "gh-tests/x", sha, req)
        git("push", "-q", "origin", f"{c}:refs/heads/gh-tests/x")       # plain push: refused if not a fast-forward
        assert json.loads(git("show", f"{c}:{gh.REQUEST}")) == req and git("show", f"{c}:a.txt") == "1"
        assert sha in git("rev-list", c).split()
    assert git("status", "--porcelain") == ""       # the run's own checkout and index are untouched


def test_no_answer_never_counts_as_a_pass(gh, monkeypatch):
    monkeypatch.setattr(gh, "request_commit", lambda *a: "c" * 40)
    monkeypatch.setattr(gh.subprocess, "run", lambda cmd, **k: subprocess.CompletedProcess(cmd, 0, "https://github.com/o/r\n", ""))
    clock = [0.0]
    monkeypatch.setattr(gh.time, "time", lambda: clock[0])

    def wait(s):
        clock[0] += 30
    files = ["tests/test_a.py", "tests/test_b.py"]

    def go(api, **k):
        clock[0] = 0.0
        return gh.run_batch("x", SHA, files, "gh-tests/x", api=api, wait=wait, **k)

    def answer(slug, path):
        if "/runs?" in path:
            return {"workflow_runs": [{"id": 1, "status": "completed"}]}
        if path.endswith("/jobs?per_page=100"):
            return {"jobs": [{"id": 2, "name": "collect"}]}
        return [{"title": "px2-tests", "message": json.dumps([{"file": files[0], "v": "pass", "s": 1, "n": 2}])}]
    rows, why = go(answer)
    assert [r["file"] for r in rows] == files[:1] and "1 file(s) without an answer" in why

    def down(slug, path):
        raise OSError("no network")
    assert go(down)[0] == [] and go(down)[1]
    assert go(lambda s, p: {"workflow_runs": []}) == ([], "no result in time")
    assert go(answer, stop=lambda: True) == ([], "stopped")


def test_the_workflow_stays_read_only_and_pinned():
    text = "\n".join(ln.split(" #", 1)[0] for ln in WORKFLOW.read_text(encoding="utf-8").splitlines() if not ln.startswith("#"))
    assert re.search(r"^permissions:\n  contents: read$", text, re.M) and text.count("permissions:") == 1
    assert "secrets" not in text and "pull_request" not in text and "workflow_run" not in text and "write" not in text
    uses = re.findall(r"uses: (\S+)", text)
    assert uses and all(re.fullmatch(r"actions/[\w./-]+@[0-9a-f]{40}", u) for u in uses)
    assert text.count("persist-credentials: false") == sum(u.startswith("actions/checkout@") for u in uses)
    for ln in text.splitlines():        # no expression inside a shell line
        assert not (re.search(r"\brun:", ln) and "${{" in ln)
