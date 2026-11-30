"""CORE-07: the ops helper refuses commits that carry a non-noreply identity, in submit and in merge-audited.

Everything runs on temporary repositories (a bare 'origin' plus clones). No real ops state is touched:
every helper function that reads or writes the main clone is replaced by a stub.
"""
from __future__ import annotations

import importlib.util
import os
import subprocess
import sys
import types
from pathlib import Path

import pytest

HELPER = Path(__file__).resolve().parents[1] / "ops" / "run" / "px2ops.py"
GOOD = ("px2-test", "px2-test@users.noreply.github.com")
BAD = ("Some Person", "someone@example.org")  # a made-up address, not anyone's


@pytest.fixture()
def ops(tmp_path, monkeypatch):
    spec = importlib.util.spec_from_file_location("px2ops_under_test", HELPER)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    for name in ("ROOT", "MAIN", "OPS", "LOCKS", "RUN"):
        monkeypatch.setattr(mod, name, str(tmp_path / ("ops_" + name.lower())))
    monkeypatch.setattr(mod, "local_cfg", lambda: {"pc": "TEST", "test_cmd": [sys.executable, "-c", "pass"]})
    calls = {"set_state": [], "events": []}
    monkeypatch.setattr(mod, "set_state", lambda task, new, by, note="", **kw: calls["set_state"].append((task, new, note, kw)))
    monkeypatch.setattr(mod, "event", lambda kind, text: calls["events"].append((kind, text)))
    monkeypatch.setattr(mod, "task_def", lambda task: {"id": task, "lane": "CORE", "title": "t", "needs_audit": True, "deps": []})
    mod._calls = calls
    return mod


def run(args, cwd, ident=GOOD):
    cmd = ["git", "-c", f"user.name={ident[0]}", "-c", f"user.email={ident[1]}"] + args
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr
    return r.stdout.strip()


def commit(repo, name, ident):
    (Path(repo) / name).write_text(name + "\n", encoding="utf-8")
    run(["add", name], repo, ident)
    run(["commit", "-q", "-m", name], repo, ident)


@pytest.fixture()
def repos(tmp_path):
    """origin (bare, with main) and a lane clone on task/T-1 with a report."""
    origin = tmp_path / "origin.git"
    seed = tmp_path / "seed"
    lane = tmp_path / "lane"
    run(["init", "-q", "--bare", "-b", "main", str(origin)], tmp_path)
    run(["init", "-q", "-b", "main", str(seed)], tmp_path)
    commit(seed, "base.txt", GOOD)
    run(["push", "-q", str(origin), "main"], seed)
    run(["clone", "-q", str(origin), str(lane)], tmp_path)
    run(["checkout", "-q", "-b", "task/T-1"], lane)
    (lane / "ops" / "reports").mkdir(parents=True)
    (lane / "ops" / "reports" / "T-1.md").write_text("# T-1\n" + "x" * 300 + "\n", encoding="utf-8")
    run(["add", "ops"], lane)
    run(["commit", "-q", "-m", "report"], lane)
    return types.SimpleNamespace(origin=origin, lane=lane, tmp=tmp_path)


def remote_has(origin, ref):
    return subprocess.run(["git", "rev-parse", "--verify", "--quiet", ref], cwd=origin, capture_output=True).returncode == 0


def submit(ops, lane, monkeypatch):
    monkeypatch.chdir(lane)
    ops.c_submit(types.SimpleNamespace(task="T-1", by="CORE", note=""))


# ---------------------------------------------------------------- the check itself

def test_check_names_commit_and_field_never_the_address(ops, repos):
    commit(repos.lane, "a.txt", BAD)
    commit(repos.lane, "b.txt", (GOOD[0], GOOD[1]))
    run(["-c", f"user.email={BAD[1]}", "commit", "-q", "--allow-empty", "-m", "c", f"--author={GOOD[0]} <{GOOD[1]}>"], repos.lane)
    bad = ops.foreign_identities(str(repos.lane), "origin/main..HEAD")
    assert len(bad) == 2
    assert sum("author and committer" in b for b in bad) == 1
    assert sum(b.endswith("(committer)") for b in bad) == 1
    assert not any(BAD[1] in b or "example" in b for b in bad)


def test_noreply_is_case_insensitive_and_empty_mail_is_refused(ops, repos):
    commit(repos.lane, "a.txt", ("x", "PX2-Test@Users.NoReply.GitHub.com"))
    assert ops.foreign_identities(str(repos.lane), "origin/main..HEAD") == []
    commit(repos.lane, "b.txt", ("x", ""))
    assert len(ops.foreign_identities(str(repos.lane), "origin/main..HEAD")) == 1


# ---------------------------------------------------------------- submit

def test_submit_accepts_clean_branch_and_pushes(ops, repos, monkeypatch):
    submit(ops, repos.lane, monkeypatch)
    assert remote_has(repos.origin, "refs/heads/task/T-1")
    assert ops._calls["set_state"][0][:2] == ("T-1", "needs_audit")


def test_submit_refuses_pushes_nothing_and_says_how(ops, repos, monkeypatch, capsys):
    commit(repos.lane, "work.txt", BAD)
    with pytest.raises(ops.OpsError) as e:
        submit(ops, repos.lane, monkeypatch)
    msg = str(e.value)
    assert not remote_has(repos.origin, "refs/heads/task/T-1")
    assert ops._calls["set_state"] == []
    assert "nothing pushed" in msg and "rebase -r" in msg and "--reset-author" in msg
    assert "git config user.email px2-test@users.noreply.github.com" in msg
    assert BAD[1] not in msg and BAD[0] not in msg


def test_submit_refuses_a_bad_commit_hidden_behind_a_good_one(ops, repos, monkeypatch):
    commit(repos.lane, "old.txt", BAD)
    commit(repos.lane, "new.txt", GOOD)
    with pytest.raises(ops.OpsError):
        submit(ops, repos.lane, monkeypatch)
    assert not remote_has(repos.origin, "refs/heads/task/T-1")


def test_printed_fix_works_with_a_merge_of_main_in_the_branch(ops, repos, monkeypatch):
    """Apply the rewrite the refusal prints; submit then passes and keeps the content."""
    commit(repos.lane, "w1.txt", BAD)
    seed2 = repos.tmp / "seed2"  # main moves on and the lane merges it, as lanes do
    run(["clone", "-q", str(repos.origin), str(seed2)], repos.tmp)
    commit(seed2, "main2.txt", GOOD)
    run(["push", "-q", "origin", "main"], seed2)
    run(["fetch", "-q", "origin"], repos.lane)
    run(["merge", "-q", "--no-edit", "origin/main"], repos.lane, BAD)
    commit(repos.lane, "w2.txt", BAD)
    tree_before = run(["rev-parse", "HEAD^{tree}"], repos.lane)
    with pytest.raises(ops.OpsError):
        submit(ops, repos.lane, monkeypatch)
    base = run(["merge-base", "origin/main", "HEAD"], repos.lane)
    r = subprocess.run(ops.identity_fix_args(base), cwd=repos.lane, capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr
    assert run(["rev-parse", "HEAD^{tree}"], repos.lane) == tree_before
    assert ops.foreign_identities(str(repos.lane), "origin/main..HEAD") == []
    submit(ops, repos.lane, monkeypatch)
    assert remote_has(repos.origin, "refs/heads/task/T-1")


# ---------------------------------------------------------------- merge-audited

def merge_audited(ops, repos, monkeypatch, sha, skip_tests=False):
    merge_dir = repos.tmp / "merge"
    if not merge_dir.exists():
        run(["clone", "-q", str(repos.origin), str(merge_dir)], repos.tmp)
    monkeypatch.setattr(ops, "_merge_clone", lambda: str(merge_dir))
    monkeypatch.setattr(ops, "board", lambda: {"tasks": [{"id": "T-1", "title": "t", "lane": "CORE"}]})
    monkeypatch.setattr(ops, "state_of", lambda t: {"task": t, "state": "audited", "commit": sha})
    ops.c_merge_audited(types.SimpleNamespace(skip_tests=skip_tests))
    return ops._calls["set_state"][-1]


def push_branch(repos):
    run(["push", "-q", "origin", "HEAD:refs/heads/task/T-1"], repos.lane)
    return run(["rev-parse", "HEAD"], repos.lane)


def main_head(repos):
    return run(["rev-parse", "refs/heads/main"], repos.origin)


def test_merge_audited_merges_a_clean_branch(ops, repos, monkeypatch):
    commit(repos.lane, "work.txt", GOOD)
    sha = push_branch(repos)
    task, state, note, _ = merge_audited(ops, repos, monkeypatch, sha)
    assert (task, state) == ("T-1", "done"), note
    assert run(["merge-base", "--is-ancestor", sha, "main"], repos.origin) == ""


@pytest.mark.parametrize("skip_tests", [False, True])
def test_merge_audited_sends_back_instead_of_merging(ops, repos, monkeypatch, skip_tests):
    commit(repos.lane, "work.txt", BAD)
    commit(repos.lane, "work2.txt", GOOD)
    sha = push_branch(repos)
    before = main_head(repos)
    task, state, note, _ = merge_audited(ops, repos, monkeypatch, sha, skip_tests)
    assert (task, state) == ("T-1", "rework")
    assert "not merged" in note and BAD[1] not in note and BAD[0] not in note
    assert main_head(repos) == before
    assert ops._calls["events"] == []


def test_merge_audited_unknown_commit_is_sent_back_not_crashed(ops, repos, monkeypatch):
    before = main_head(repos)
    task, state, note, _ = merge_audited(ops, repos, monkeypatch, "0" * 40)
    assert (task, state) == ("T-1", "rework")
    assert main_head(repos) == before
