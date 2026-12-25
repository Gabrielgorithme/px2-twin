"""Run waiting slow test files on GitHub's free Windows machines (pilot, Gabriel 12-22: "Sure if it makes us faster").

The repository is public, so anything a run prints or uploads is public too. This file therefore prints and uploads
only counts, seconds and short scrubbed reasons; pytest's own output stays on GitHub's machine and goes with it.
A file counts as passed there by the rule of winder_suite.py: at least one test ran, none failed, none was skipped.

  on GitHub (.github/workflows/gh_tests.yml), standard library and psutil only:
    gh_tests.py plan     check the request (commit, tracked test files) and split the files over the machines
    gh_tests.py warm     build the twin's default builds and toy packs into PX2_TWIN_CACHE_DIR (saved for later runs)
    gh_tests.py job      run this machine's files one after the other, one result file per test file
    gh_tests.py collect  put every result into one public notice, readable without a login
  on the run PC: run_batch(...) sends one request and returns the rows, like winder_suite.run_batch. The request is a
    small commit on a branch of its own (git push, the login the run already uses); progress is read without a login
    (60 calls an hour for this address), so it asks rarely. No answer, a lost run or a used-up hour gives no rows:
    those files stay with the PC.
    By hand: gh_tests.py try <branch> <commit> <file> [<file> ...]
The request comes in through environment variables or .github/gh_tests_request.json, never through a shell line.
"""

from __future__ import annotations

import json
import os
import re
import socket
import subprocess
import sys
import tempfile
import time
import urllib.request
import xml.etree.ElementTree as ET

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from winder_suite import read_junit, verdict  # noqa: E402

REQUEST = ".github/gh_tests_request.json"
SHA_RE = re.compile(r"[0-9a-f]{40}")
FILE_RE = re.compile(r"(?:px2_twin|tests|tools)/(?:\w+/)*test_\w+\.py", re.ASCII)
NOWIN = getattr(subprocess, "CREATE_NO_WINDOW", 0)
SETUP_S = 100.0         # measured 12-22: from the push to the first test on a machine
# Files that cannot give the full answer there (measured 12-22): why. They stay on the PC.
_FE, _OLD = "needs this PC's FE result cache", "has tests that skip on every machine: not a full answer"
_CARD = "draws with the graphics card here (seconds); GitHub's machines have none and draw on the processor"
_HEAVY = "a heavy page: as slow or slower there than here"
_LAST = "compares numbers to the last digits, which differ between processors: fails there now and then"
NOT_THERE = {
    "tools/fe/test_fe.py": "needs CalculiX", "tests/test_validation.py": "needs the whole git history",
    "px2_twin/web/3d/test_twin11.py": "needs the main branch beside the checkout",
    "px2_twin/web/3d/test_viewer3d.py": "needs PX2.STEP from the CAD folder",
    "px2_twin/web/3d/checks/test_browser_lock.py": "file locking of the machine's temp folder",
    **{f"tests/test_fe_{n}.py": _FE for n in ("dmesh", "export", "handle", "limb", "bow", "cock", "move", "superposition")},
    "px2_twin/web/3d/test_fe_tex.py": _FE,
    "px2_twin/web/3d/test_string_wrap.py": "its only test is nightly, so nothing would run",
    **{f: _OLD for f in ("tests/test_cycle_contract.py", "px2_twin/twin/test_twinchk.py", "px2_twin/sims/slider_beam/test_per_slider.py",
                         "px2_twin/sims/latch_contact/test_trig03_rework4.py", "px2_twin/twin/test_build.py")},
    **{f"px2_twin/web/3d/test_{n}.py": _CARD for n in ("toy_lever", "toy_latch", "toy_2d", "toy_polish", "toy_accuracy",
                                                       "toy_shot", "toy_shell", "perf", "toy_perf")},
    **{f"px2_twin/web/3d/test_{n}.py": _HEAVY for n in ("toy_loads", "toy_fe", "limb_root_twin", "view_mesh", "shot", "toy_trigger")},
    **{f: _LAST for f in ("tests/test_twin_api.py", "px2_twin/sims/toy_dynamics/test_lever_model.py",
                           "px2_twin/twin/test_toy_shot_pack.py", "px2_twin/sims/slider_beam/test_pin_options.py")},
}
TWIN = ("px2_twin/web/", "px2_twin/twin/", "tests/test_twin_")      # files that ask for a whole twin build
MAX_JOBS, MAX_FILES = 14, 200         # with the warm-up 15 machines
WARM = ("from px2_twin.twin.service import TwinService\nimport sys, time\ns = TwinService()\n"
        "for b in sys.argv[1:]:\n    t = time.time(); s.warm(b); print('PREWARM', b, round(time.time() - t, 1), flush=True)\n")


def check_request(req: dict, tracked: set[str]) -> str:
    """"" when the request names a full commit id and tracked test files only, else what is wrong with it."""
    sha, files = req.get("sha"), req.get("files")
    if not isinstance(sha, str) or not SHA_RE.fullmatch(sha):
        return "the commit is not a full 40-digit id"
    if not isinstance(files, list) or not 0 < len(files) <= MAX_FILES or len(set(map(str, files))) != len(files):
        return f"the files must be 1 to {MAX_FILES} different names"
    for f in files:
        if not isinstance(f, str) or not FILE_RE.fullmatch(f) or f not in tracked:
            return "a name is not a tracked test file of that commit"
    return ""


def split(files: list[str], seconds: dict, jobs: int) -> list[list[str]]:
    """`files` over at most `jobs` machines, the longest first onto the least loaded; twin files stay together, since
    a machine builds the twin once for all of them."""
    def cost(f: str) -> float:
        try:
            return min(max(float(seconds.get(f, 60)), 1.0), 3600.0)
        except (TypeError, ValueError):
            return 60.0
    jobs = max(1, min(int(jobs), MAX_JOBS, len(files)))
    twin = [f for f in files if f.startswith(TWIN)]
    rest = [f for f in files if f not in twin]
    nt = 0 if not twin else jobs if not rest else min(max(round(jobs * sum(map(cost, twin)) / sum(map(cost, files))), 1), jobs - 1)
    if twin and rest and jobs == 1:
        twin, rest, nt = files, [], 1
    out: list[list[str]] = []
    for group, n in ((twin, nt), (rest, jobs - nt)):
        bins: list[tuple[float, list[str]]] = [(0.0, []) for _ in range(n)]
        for f in sorted(group, key=lambda f: (-cost(f), f)):
            i = min(range(n), key=lambda i: bins[i][0])
            bins[i] = (bins[i][0] + cost(f), bins[i][1] + [f])
        out += [b for _, b in bins if b]
    return out


def scrub(text: str, limit: int = 600) -> str:
    """A reason fit for a public log: no user or host name, home or work path, address or key-like string."""
    for name, to in ((os.environ.get("GITHUB_WORKSPACE"), "."), (os.environ.get("RUNNER_TEMP"), "tmp")):
        if name:
            for v in (name.replace("\\", "\\\\"), name, name.replace("\\", "/")):
                text = text.replace(v, to)
    text = re.sub(r"(?i)\b[a-z]:(?:\\\\|[\\/])+users(?:\\\\|[\\/])+[^\\/\s'\":]+", "<home>", text)
    text = re.sub(r"(?i)/(?:home|users)/[^/\s'\":]+", "<home>", text)
    text = re.sub(r"[\w.+-]+@[\w-]+\.[\w.-]+", "<address>", text)
    text = re.sub(r"\b(?:gh[a-z]_|github_pat_|sk-|AKIA|eyJ)[\w.-]{8,}", "<key>", text)
    text = re.sub(r"-----BEGIN [\s\S]*", "<key>", text)
    for name in (socket.gethostname(), os.environ.get("COMPUTERNAME"), os.environ.get("USERNAME")):
        if name and len(name) > 2:
            text = re.sub(re.escape(name), "<name>", text, flags=re.I)
    return "".join(c if c.isprintable() or c == "\n" else " " for c in text)[-limit:]


def skip_reasons(path: str) -> list[str]:
    return [f"{c.get('name')}: {s.get('message')}" for c in ET.parse(path).getroot().iter("testcase") for s in c.iter("skipped")]


def notice(text: str, title: str = "px2-tests") -> None:
    text = text.replace("%", "%25").replace("\r", "%0D").replace("\n", "%0A")
    print(f"::notice title={title}::{text}", flush=True)


def expected_s(files: list[str], seconds: dict, jobs: int) -> float:
    """From the push to all results, by the seconds each file took there."""
    return SETUP_S + max(sum(float(seconds.get(f, 60)) for f in g) for g in split(files, seconds, jobs))


def request_commit(repo: str, tool: str, branch: str, sha: str, req: dict) -> str:
    """The commit that carries `req`: the tree of `tool` (a pushed commit with the workflow) plus the request file.
    Its parents are the branch's last request and `sha`, so one plain push also brings the commit under test."""
    def git(*a: str, env: dict | None = None, text: str | None = None) -> str:
        r = subprocess.run(["git", "-C", repo, *a], input=text, capture_output=True, text=True, env=env, timeout=120, creationflags=NOWIN)
        if r.returncode:
            raise RuntimeError(f"git {a[0]}: {r.stderr.strip()[-160:]}")
        return r.stdout.strip()
    old = git("ls-remote", "origin", f"refs/heads/{branch}").split()
    if old:
        git("fetch", "-q", "--no-tags", "origin", old[0])
    with tempfile.TemporaryDirectory(prefix="px2gh_") as d:
        env = dict(os.environ, GIT_INDEX_FILE=os.path.join(d, "index"))
        git("read-tree", tool, env=env)
        blob = git("hash-object", "-w", "--stdin", text=json.dumps(req, indent=1) + "\n")
        git("update-index", "--add", "--cacheinfo", f"100644,{blob},{REQUEST}", env=env)
        tree = git("write-tree", env=env)
    parents = [x for p in ([old[0]] if old else []) + [sha] for x in ("-p", p)]
    return git("commit-tree", tree, *parents, "-m", f"test request: {len(req['files'])} file(s) of {sha[:10]}")


def _api(slug: str, path: str):
    q = urllib.request.Request(f"https://api.github.com/repos/{slug}{path}",
                               headers={"User-Agent": "test-poll", "Accept": "application/vnd.github+json"})
    with urllib.request.urlopen(q, timeout=30) as r:
        return json.load(r)


def read_rows(notes: list[dict], files: list[str]) -> list[dict]:
    """The rows in the notices of the `collect` job, only for files that were asked for; a broken notice counts for nothing."""
    rows = []
    for a in notes:
        if a.get("title") != "px2-tests":
            continue
        try:
            rows += [r for r in json.loads(a.get("message") or "") if isinstance(r, dict) and r.get("file") in files and r.get("v")]
        except (ValueError, TypeError):
            continue
    return rows


def run_batch(repo: str, sha: str, files: list[str], branch: str, tool: str = "origin/main", seconds: dict | None = None,
              jobs: int = 14, nightly: bool = False, stop=lambda: False, api=_api, wait=time.sleep) -> tuple[list[dict], str]:
    """Run `files` at commit `sha` on GitHub. Returns (rows as winder_suite's, an error text or "")."""
    files, seconds = [f for f in files if f not in NOT_THERE], seconds or {}
    # a folder in a task's `tests` is no test file: the plan job refuses the whole request for one such name (12-23:
    # `px2_twin/effort` cost 110 files). It goes to this PC as a file without a result.
    odd = [{"file": f, "v": "none", "s": 0.0, "n": 0} for f in files if not FILE_RE.fullmatch(f)]
    files = [f for f in files if FILE_RE.fullmatch(f)]
    if not files:
        return odd, ""
    req = {"sha": sha, "jobs": jobs, "nightly": nightly, "files": files, "seconds": {f: round(float(seconds.get(f, 60))) for f in files}}
    try:
        url = subprocess.run(["git", "-C", repo, "remote", "get-url", "origin"], capture_output=True, text=True, creationflags=NOWIN).stdout
        slug = re.search(r"github\.com[:/]([\w.-]+/[\w.-]+?)(?:\.git)?\s*$", url)[1]
        c = request_commit(repo, tool, branch, sha, req)
        p = subprocess.run(["git", "-C", repo, "push", "-q", "origin", f"{c}:refs/heads/{branch}"], capture_output=True, text=True,
                           timeout=300, creationflags=NOWIN)
        if p.returncode:
            return [], "push refused: " + p.stderr.strip()[-160:]
    except (RuntimeError, OSError, subprocess.TimeoutExpired, TypeError) as e:
        return [], f"cannot send the request ({e})"[:200]
    want = expected_s(files, seconds, jobs)
    t0, nxt, run, misses = time.time(), 0.8 * want, None, 0
    while time.time() - t0 < 2.5 * want + 1200:
        if stop():
            return [], "stopped"
        if time.time() - t0 < nxt:
            wait(0.5)
            continue
        nxt = time.time() - t0 + 60
        try:
            runs = api(slug, f"/actions/runs?head_sha={c}&per_page=1")["workflow_runs"]
            run = runs[0] if runs else None
            if run and run["status"] == "completed":
                js = api(slug, f"/actions/runs/{run['id']}/jobs?per_page=100")["jobs"]
                col = next((j for j in js if j["name"] == "collect"), None)
                notes = api(slug, f"/check-runs/{col['id']}/annotations?per_page=50") if col else []
                rows = read_rows(notes, files)
                return rows + odd, "" if len(rows) == len(files) else f"{len(files) - len(rows)} file(s) without an answer"
        except (OSError, ValueError, KeyError, TypeError) as e:     # URLError and HTTPError are OSErrors
            misses += 1
            if getattr(e, "code", 0) in (403, 429) or misses > 5:
                return [], f"GitHub does not answer ({getattr(e, 'code', '') or type(e).__name__})"
    return [], "no result in time"


def pack(rows: list[dict], size: int = 3900, most: int = 10) -> list[str]:
    """The rows as at most `most` JSON texts of at most `size` characters (GitHub cuts a notice at 4096 and shows ten
    per step), the passes first; reasons are shortened until everything fits, never a verdict."""
    rows = sorted(rows, key=lambda r: (r["v"] != "pass", r["file"]))
    for keep in (500, 300, 150, 60, 0):
        out, cur = [], []
        for r in rows:
            row = {k: v for k, v in r.items() if k in ("file", "v", "s", "n") or v}
            if "why" in row:
                row["why"] = row["why"][-keep:] if keep else ""
            if not keep:
                row.pop("bad", None)
            if cur and len(json.dumps(cur + [row], separators=(",", ":"))) > size:
                out.append(cur)
                cur = []
            cur.append(row)
        out += [cur] if cur else []
        if len(out) <= most:
            break
    return [json.dumps(c, separators=(",", ":")) for c in out[:most]]


def output(**kv: str) -> None:
    with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8", newline="\n") as fh:
        for k, v in kv.items():
            fh.write(f"{k}={v}\n")


def kill_tree(p: subprocess.Popen) -> None:
    import psutil
    try:
        tree = psutil.Process(p.pid)
        for q in tree.children(recursive=True) + [tree]:
            try:
                q.kill()
            except psutil.Error:
                pass
    except psutil.Error:
        pass


def plan() -> int:
    """In the checkout of the workflow's own branch: outputs sha and the matrix."""
    if os.environ.get("IN_SHA"):
        req = {"sha": os.environ["IN_SHA"].strip(), "files": (os.environ.get("IN_FILES") or "").split(),
               "jobs": os.environ.get("IN_JOBS") or 12}
    else:
        with open(REQUEST, encoding="utf-8") as fh:
            req = json.load(fh)
    sha = str(req.get("sha"))
    if not SHA_RE.fullmatch(sha):
        print("refused: the commit is not a full 40-digit id")
        return 2
    url = f"https://github.com/{os.environ['GITHUB_REPOSITORY']}"
    subprocess.run(["git", "fetch", "-q", "--depth=1", "--filter=blob:none", url, sha], check=True)
    ls = subprocess.run(["git", "ls-tree", "-r", "--name-only", "FETCH_HEAD"], check=True, capture_output=True, text=True).stdout
    bad = check_request(req, set(ls.splitlines()))
    if bad:
        print("refused:", bad)
        return 2
    groups = split(req["files"], req.get("seconds") or {}, int(req.get("jobs") or 12))
    tree = [subprocess.run(["git", "rev-parse", f"FETCH_HEAD:{d}"], check=True, capture_output=True, text=True).stdout.strip()[:12]
            for d in ("px2_twin", "data")]
    rows = [{"id": 0, "mode": "warm", "files": ""}] if req.get("warm", True) else []
    rows += [{"id": i + 1, "mode": "job", "files": " ".join(g)} for i, g in enumerate(groups)]
    output(sha=sha, nightly="1" if req.get("nightly") is True else "", cache="-".join(tree), matrix=json.dumps({"include": rows}))
    print(f"{len(req['files'])} files of {sha[:10]} on {len(groups)} machines")
    return 0


def warm() -> int:
    out, t0 = {}, time.time()
    for name, cmd in (("builds", ["-c", WARM, "p2_sized", "p2_pick"]), ("toy", ["-m", "px2_twin.api.toy_bake", "--all", "p2_sized"])):
        t = time.time()
        r = subprocess.run([sys.executable, *cmd], cwd=os.environ["PX2_CHECKOUT"], capture_output=True, text=True, timeout=3000)
        out[name] = {"rc": r.returncode, "s": round(time.time() - t), "tail": scrub((r.stdout + r.stderr)[-300:]) if r.returncode else ""}
    notice(json.dumps({"warm": out, "s": round(time.time() - t0)}), "px2-warm")
    return 0


def job() -> int:
    files = os.environ["FILES"].split()
    if not files or any(not FILE_RE.fullmatch(f) for f in files):
        return 2
    repo, res, tmp = os.environ["PX2_CHECKOUT"], os.environ["RESULTS"], os.environ["RUNNER_TEMP"]
    os.makedirs(res, exist_ok=True)
    limit, night = 3000.0, os.environ.get("NIGHTLY") == "1"
    env = dict(os.environ, **({"PX2_RUN_NIGHTLY": "1"} if night else {}))
    mark = [] if night else ["-m", "not nightly"]
    for i, f in enumerate(files):
        x, log = os.path.join(tmp, f"r{i}.xml"), os.path.join(tmp, f"r{i}.log")
        t0, late = time.time(), False
        with open(log, "w", encoding="utf-8") as fh:
            p = subprocess.Popen([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", *mark,
                                  f"--junitxml={x}", f], cwd=repo, env=env, stdout=fh, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL)
            try:
                p.wait(limit)
            except subprocess.TimeoutExpired:
                late = True
                kill_tree(p)
        try:
            j, skips = read_junit(x), skip_reasons(x)
        except (OSError, ET.ParseError):
            j, skips = None, []
        v = "timeout" if late else verdict(p.returncode, j)
        why = ""
        if v in ("fail", "error"):
            with open(log, encoding="utf-8", errors="replace") as fh:
                why = "\n".join(ln.rstrip()[:240] for ln in fh if ln.startswith(("E  ", "FAILED", "ERROR")))
        elif v == "skip":
            why = "\n".join(s[:200] for s in skips[:6])
        j = j or {"run": 0, "failed": 0, "skipped": 0, "bad": []}
        row = {"file": f, "v": v, "s": round(time.time() - t0, 1), "n": j["run"], "failed": j["failed"],
               "skipped": j["skipped"], "bad": [scrub(b, 160) for b in j["bad"][:6]], "why": scrub(why)}
        with open(os.path.join(res, f.replace("/", "__") + ".json"), "w", encoding="utf-8", newline="\n") as fh:
            json.dump(row, fh)
        print(f"{v:8} {row['s']:7.1f} s  {j['run']:4} tests  {f}", flush=True)
    return 0


def collect() -> int:
    rows = []
    for d, _, names in os.walk(os.environ["RESULTS"]):
        for n in sorted(names):
            if n.endswith(".json"):
                with open(os.path.join(d, n), encoding="utf-8") as fh:
                    rows.append(json.load(fh))
    for part in pack(rows):
        notice(part)
    print(f"{sum(r['v'] == 'pass' for r in rows)} of {len(rows)} files passed")
    return 0


if __name__ == "__main__":
    if sys.argv[1:2] == ["try"] and len(sys.argv) > 4:
        here = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        t_ = time.time()
        got, why_ = run_batch(here, sys.argv[3], sys.argv[4:], sys.argv[2], tool="HEAD")
        for g_ in got:
            print(json.dumps(g_))
        print(f"{sum(g_['v'] == 'pass' for g_ in got)} of {len(sys.argv) - 4} passed in {(time.time() - t_) / 60:.1f} min. {why_}")
        sys.exit(0 if not why_ else 1)
    modes = {"plan": plan, "warm": warm, "job": job, "collect": collect}
    if len(sys.argv) != 2 or sys.argv[1] not in modes:
        print(__doc__)
        sys.exit(2)
    sys.exit(modes[sys.argv[1]]())
