"""CORE-07, tightened by CORE-11: the ops helper refuses, in submit and in merge-audited, any commit whose author or
committer is not exactly px2-<pc> <px2-<pc>@users.noreply.github.com> for a PC listed in ops/run/pcs.json.

Everything runs on temporary repositories (a bare 'origin' plus clones). No real ops state is touched:
every helper function that reads or writes the main clone is replaced by a stub.
"""
from __future__ import annotations

import importlib.util
import json
import os
import shutil
import subprocess
import sys
import types
from pathlib import Path

import pytest

HELPER = Path(__file__).resolve().parents[1] / "ops" / "run" / "px2ops.py"
GOOD = ("px2-test", "px2-test@users.noreply.github.com")
BAD = ("Some Person", "someone@example.org")  # a made-up address, not anyone's
OTHER = ("px2-other", "px2-other@users.noreply.github.com")  # the second PC listed in the test pcs.json


@pytest.fixture()
def ops(tmp_path, monkeypatch):
    spec = importlib.util.spec_from_file_location("px2ops_under_test", HELPER)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    for name in ("ROOT", "MAIN", "OPS", "LOCKS", "RUN"):
        monkeypatch.setattr(mod, name, str(tmp_path / ("ops_" + name.lower())))
    monkeypatch.setattr(mod, "local_cfg", lambda: {"pc": "TEST", "test_cmd": [sys.executable, "-c", "pass"]})
    (Path(mod.OPS) / "run").mkdir(parents=True)
    (Path(mod.OPS) / "run" / "pcs.json").write_text(json.dumps({"pcs": {"TEST": {}, "OTHER": {}}}), encoding="utf-8")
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


def in_origin(args, origin):
    """git on the bare origin, named with --git-dir: under safe.bareRepository=explicit (set by some launchers through
    GIT_CONFIG_PARAMETERS) git refuses a bare repository it only finds from the working directory."""
    return run([f"--git-dir={origin}"] + args, origin)


def remote_has(origin, ref):
    r = subprocess.run(["git", f"--git-dir={origin}", "rev-parse", "--verify", "--quiet", ref], cwd=origin,
                       capture_output=True, text=True)
    assert r.returncode in (0, 1) and not r.stderr, r.stderr  # 1 = no such ref; anything else is git refusing
    return r.returncode == 0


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
    assert sum(b.endswith("(author name, author e-mail, committer name, committer e-mail)") for b in bad) == 1
    assert sum(b.endswith("(committer e-mail)") for b in bad) == 1
    assert not any(BAD[1] in b or "example" in b or "Person" in b for b in bad)


def refused_fields(ops, repos, ident):
    """Make one commit with ident (author and committer) and return what the check says about it."""
    commit(repos.lane, f"f{len(os.listdir(repos.lane))}.txt", ident)
    return ops.foreign_identities(str(repos.lane), "HEAD~1..HEAD")


@pytest.mark.parametrize("ident, fields", [
    (("Some Person", GOOD[1]), "author name, committer name"),  # personal name, px2 noreply address (audit O1)
    ((GOOD[0], "12345+someone@users.noreply.github.com"), "author e-mail, committer e-mail"),  # account noreply (O1)
    ((GOOD[0], "px2-test@example.org@users.noreply.github.com"), "author e-mail, committer e-mail"),  # O2
    ((GOOD[0], "PX2-Test@Users.NoReply.GitHub.com"), "author e-mail, committer e-mail"),  # exact, not case-folded
    (("PX2-TEST", GOOD[1]), "author name, committer name"),
    ((GOOD[0], ""), "author e-mail, committer e-mail"),
    (("px2-nowhere", "px2-nowhere@users.noreply.github.com"),
     "author name, author e-mail, committer name, committer e-mail"),  # a PC not in pcs.json
])
def test_name_and_address_must_be_exactly_a_listed_pc(ops, repos, ident, fields):
    bad = refused_fields(ops, repos, ident)
    assert len(bad) == 1 and bad[0].endswith(f"({fields})"), bad
    assert not any(w in bad[0] for w in ("Person", "12345", "example", "nowhere", "NoReply"))


def test_every_pc_listed_in_pcs_json_is_accepted(ops, repos):
    assert refused_fields(ops, repos, GOOD) == []
    assert refused_fields(ops, repos, OTHER) == []
    run(["-c", f"user.name={OTHER[0]}", "-c", f"user.email={OTHER[1]}", "commit", "-q", "--allow-empty", "-m", "x",
         f"--author={GOOD[0]} <{GOOD[1]}>"], repos.lane)  # author on one PC, committer on the other
    assert ops.foreign_identities(str(repos.lane), "HEAD~1..HEAD") == []


def test_unreadable_pcs_json_accepts_only_this_pc(ops, repos):
    (Path(ops.OPS) / "run" / "pcs.json").write_text("{not json", encoding="utf-8")
    assert refused_fields(ops, repos, GOOD) == []
    assert len(refused_fields(ops, repos, OTHER)) == 1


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
    assert "nothing pushed" in msg and "git filter-branch" in msg and "origin/main..HEAD" in msg
    assert "git config user.email px2-test@users.noreply.github.com" in msg
    assert BAD[1] not in msg and BAD[0] not in msg


def test_submit_refuses_a_personal_name_with_a_px2_address(ops, repos, monkeypatch):
    commit(repos.lane, "work.txt", ("Some Person", GOOD[1]))
    with pytest.raises(ops.OpsError) as e:
        submit(ops, repos.lane, monkeypatch)
    assert "(author name, committer name)" in str(e.value) and "Person" not in str(e.value)
    assert not remote_has(repos.origin, "refs/heads/task/T-1")
    assert ops._calls["set_state"] == []


def test_submit_refuses_a_bad_commit_hidden_behind_a_good_one(ops, repos, monkeypatch):
    commit(repos.lane, "old.txt", BAD)
    commit(repos.lane, "new.txt", GOOD)
    with pytest.raises(ops.OpsError):
        submit(ops, repos.lane, monkeypatch)
    assert not remote_has(repos.origin, "refs/heads/task/T-1")


def git_bash():
    """Git for Windows' bash (not WSL's), or bash on other systems."""
    if os.name != "nt":
        return shutil.which("bash")
    exe = Path(subprocess.run(["git", "--exec-path"], capture_output=True, text=True).stdout.strip())
    for up in (2, 1):  # <git>/mingw64/libexec/git-core -> <git>/bin/bash.exe
        cand = exe.parents[up] / "bin" / "bash.exe"
        if cand.exists():
            return str(cand)
    return None


SHELLS = {
    "bash": lambda line: [git_bash(), "-c", line],
    "powershell": lambda line: ["powershell.exe", "-NoProfile", "-NonInteractive", "-Command", line + "; exit $LASTEXITCODE"],
}


def branch_with_hand_resolved_merge(repos):
    """A lane branch with personal-identity commits around a merge of main whose conflict was resolved by hand:
    the case where CORE-07's printed 'git rebase -r' stopped mid-rebase (audit CORE-07.1 N1)."""
    (Path(repos.lane) / "shared.txt").write_text("lane side\n", encoding="utf-8")
    run(["add", "shared.txt"], repos.lane, BAD)
    run(["commit", "-q", "-m", "w1"], repos.lane, BAD)
    seed2 = repos.tmp / "seed2"  # main moves on and touches the same file
    run(["clone", "-q", str(repos.origin), str(seed2)], repos.tmp)
    (seed2 / "shared.txt").write_text("main side\n", encoding="utf-8")
    run(["add", "shared.txt"], seed2)
    run(["commit", "-q", "-m", "main2"], seed2)
    run(["push", "-q", "origin", "main"], seed2)
    run(["fetch", "-q", "origin"], repos.lane)
    m = subprocess.run(["git", "-c", f"user.name={BAD[0]}", "-c", f"user.email={BAD[1]}", "merge", "--no-edit", "origin/main"],
                       cwd=repos.lane, capture_output=True, text=True)
    assert m.returncode != 0 and "CONFLICT" in m.stdout  # a real conflict
    (Path(repos.lane) / "shared.txt").write_text("resolved by hand\n", encoding="utf-8")
    run(["add", "shared.txt"], repos.lane, BAD)
    run(["commit", "-q", "--no-edit"], repos.lane, BAD)
    commit(repos.lane, "w2.txt", BAD)


def shape(repo):
    """Tree, author date, subject and parent count of every commit in origin/main..HEAD, in order."""
    out = run(["log", "--topo-order", "--format=%T|%at|%s|%P", "origin/main..HEAD"], repo)
    return [x.split("|")[:3] + [len(x.split("|")[3].split())] for x in out.splitlines()]


@pytest.mark.parametrize("shell", ["bash", "powershell"])
def test_printed_fix_as_printed_keeps_a_hand_resolved_merge(ops, repos, monkeypatch, shell):
    """Run the refusal's command lines verbatim in the shell; every tree, date and message is kept, submit then passes."""
    if shell == "powershell" and os.name != "nt":
        pytest.skip("PowerShell 5.1 exists on Windows only")
    if shell == "bash" and not git_bash():
        pytest.skip("no bash")
    branch_with_hand_resolved_merge(repos)
    tree_before = run(["rev-parse", "HEAD^{tree}"], repos.lane)
    shape_before = shape(repos.lane)
    assert len(shape_before) == 4 and [c[3] for c in shape_before].count(2) == 1
    head_before = run(["rev-parse", "HEAD"], repos.lane)
    run(["push", "-q", "origin", "HEAD:refs/heads/task/T-1"], repos.lane)  # a backup push, as lanes do
    with pytest.raises(ops.OpsError) as e:
        submit(ops, repos.lane, monkeypatch)
    cmds = [x.strip() for x in str(e.value).splitlines() if x.startswith("  git ")]  # every command line, as printed
    assert len(cmds) == 6 and "filter-branch" in cmds[2] and "push" in cmds[4] and "reset" in cmds[5], cmds

    def sh(line):
        r = subprocess.run(SHELLS[shell](line), cwd=repos.lane, capture_output=True, text=True)
        assert r.returncode == 0, (line, r.stdout, r.stderr)
        return r.stdout

    for line in cmds[:3]:  # git config, git config, the rewrite
        sh(line)
    assert run(["rev-parse", "HEAD^{tree}"], repos.lane) == tree_before
    assert shape(repos.lane) == shape_before
    assert run(["config", "user.name"], repos.lane) == "px2-test"
    assert ops.foreign_identities(str(repos.lane), "origin/main..HEAD") == []
    assert run(["status", "--porcelain"], repos.lane) == ""
    check = sh(cmds[3]).split()  # the printed check line
    assert len(check) == 4 and set(check) == {"px2-test/px2-test@users.noreply.github.com/px2-test/px2-test@users.noreply.github.com"}
    sh(cmds[4])  # the printed force push replaces the backup
    assert in_origin(["rev-parse", "refs/heads/task/T-1"], repos.origin) == run(["rev-parse", "HEAD"], repos.lane)
    submit(ops, repos.lane, monkeypatch)
    assert ops._calls["set_state"][-1][:2] == ("T-1", "needs_audit")
    sh(cmds[5])  # the printed undo goes back to the commits before the rewrite
    assert run(["rev-parse", "HEAD"], repos.lane) == head_before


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
    return in_origin(["rev-parse", "refs/heads/main"], repos.origin)


def test_merge_audited_merges_a_clean_branch(ops, repos, monkeypatch):
    commit(repos.lane, "work.txt", GOOD)
    sha = push_branch(repos)
    task, state, note, _ = merge_audited(ops, repos, monkeypatch, sha)
    assert (task, state) == ("T-1", "done"), note
    assert in_origin(["merge-base", "--is-ancestor", sha, "main"], repos.origin) == ""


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


def test_merge_audited_sends_back_a_personal_name(ops, repos, monkeypatch):
    commit(repos.lane, "work.txt", ("Some Person", GOOD[1]))
    sha = push_branch(repos)
    before = main_head(repos)
    task, state, note, _ = merge_audited(ops, repos, monkeypatch, sha, skip_tests=True)
    assert (task, state) == ("T-1", "rework") and "author name" in note and "Person" not in note
    assert main_head(repos) == before


def test_merge_audited_unknown_commit_is_sent_back_not_crashed(ops, repos, monkeypatch):
    before = main_head(repos)
    task, state, note, _ = merge_audited(ops, repos, monkeypatch, "0" * 40)
    assert (task, state) == ("T-1", "rework")
    assert main_head(repos) == before
