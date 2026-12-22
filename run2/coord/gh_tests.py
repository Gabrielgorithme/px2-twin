"""Run waiting slow test files on GitHub's free Windows machines (pilot, Gabriel 12-22: "Sure if it makes us faster").

The repository is public, so anything a run prints or uploads is public too. This file therefore prints and uploads
only counts, seconds and short scrubbed reasons; pytest's own output stays on GitHub's machine and goes with it.
A file counts as passed there by the rule of winder_suite.py: at least one test ran, none failed, none was skipped.

  on GitHub (.github/workflows/gh_tests.yml), standard library and psutil only:
    gh_tests.py plan     check the request (commit, tracked test files) and split the files over the machines
    gh_tests.py warm     build the twin's default builds and toy packs into PX2_TWIN_CACHE_DIR (saved for later runs)
    gh_tests.py job      run this machine's files one after the other, one result file per test file
    gh_tests.py collect  put every result into one public notice, readable without a login
The request comes in through environment variables or .github/gh_tests_request.json, never through a shell line.
"""

from __future__ import annotations

import json
import os
import re
import socket
import subprocess
import sys
import time
import xml.etree.ElementTree as ET

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from winder_suite import read_junit, verdict  # noqa: E402

REQUEST = ".github/gh_tests_request.json"
SHA_RE = re.compile(r"[0-9a-f]{40}")
FILE_RE = re.compile(r"(?:px2_twin|tests|tools)/(?:\w+/)*test_\w+\.py", re.ASCII)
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
    modes = {"plan": plan, "warm": warm, "job": job, "collect": collect}
    if len(sys.argv) != 2 or sys.argv[1] not in modes:
        print(__doc__)
        sys.exit(2)
    sys.exit(modes[sys.argv[1]]())
