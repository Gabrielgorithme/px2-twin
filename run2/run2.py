#!/usr/bin/env python3
"""run2.py v2: lean single-PC orchestrator for PX2 Run 2 (stdlib only).

One process, N builder worktrees plus one merge worktree, state outside git.
    run [--workers N] [--cad] [--stay] [--dry-run] [--skip-preflight]
    status | stop [--now] | done <ID> | unblock <ID> [--note TEXT] | reopen <ID> [--note TEXT]
    hand <ID> [--note WHO]  worktree + branch for a task built outside the run (Gabriel, or an agent the coordinator
                   briefed); the task shows as `hand` and is never dispatched while it is built there
    submit <ID>    the work on that branch is finished: audit it and merge it like any other task
    hold <ID> [--note WHY] | release <ID>   keep a task from being dispatched, without stopping the run
    escalate <ID> --note QUESTION   hand a parked task's card to Gabriel (until then a card is the coordinator's)

The live run re-reads QUEUE.json when it changes (new tasks, edited tasks that are not running); an invalid file is
logged and ignored. Commands for a task the run does not know yet, or for a running task, wait in the inbox.

Rules this file enforces (audit RUN2_KIT_AUDIT.md, B1-B8):
  * a task branch is cut from `main` (or from its `seed` ref), never from a worktree's HEAD;
  * a worktree never keeps a branch: it is detached when the task leaves it, leftovers are committed or stashed;
  * `main` only ever fast-forwards to a commit that was merged and tested in the merge worktree;
  * every loop is bounded (attempts, audit rounds, infra retries, merge retries);
  * sessions and test runs are killed as a process tree on timeout;
  * `done` / `unblock` go through an inbox, so they are safe while `run` is alive; one `run` at a time;
  * a running session is never changed: a queue reload or an inbox command touches it only after it ends.
"""
from __future__ import annotations

import argparse
import ast
from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, wait
import datetime as dt
import glob
import hashlib
import json
import os
import re
import shutil
import signal
import sqlite3
import subprocess
import sys
import tempfile
import threading
import time
import urllib.request
import uuid
import zipfile

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))     # mergegate.py: the merge gate's pure parts
import machine  # noqa: E402
from mergegate import (CAD_STALE_SCRIPT, PREWARM_SCRIPT, budget_chunk,  # noqa: E402
                       failed_ids, full_output, main_delta_reaches, merge_quick_expr, merge_smoke_ids, nightly_due,
                       prewarm_needed, pytest_queue_error)
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.environ.get("PX2_ROOT", r"C:\PX2work")
MAIN = os.path.join(ROOT, "main")
STATE = os.path.join(ROOT, "run2_state")
WT_DIR = os.path.join(ROOT, "wt2")
MERGE_WT = os.path.join(WT_DIR, "merge")
FULL_WT = os.path.join(WT_DIR, "full")      # the background full suite's worktree, detached at main
PREWARM_WT = os.path.join(WT_DIR, "prewarm")    # the post-merge twin pre-warm's worktree, detached at main's new tip
STOP, STOP_NOW = os.path.join(STATE, "STOP"), os.path.join(STATE, "STOP_NOW")
INBOX = os.path.join(STATE, "inbox")
QUEUE_PATH = os.path.join(HERE, "QUEUE.json")
LIVE_JSON = os.path.join(STATE, "live.json")
QUEUE_ARCHIVE = os.path.join(HERE, "queue_archive")     # earlier runs' tasks (new-run): {"run": {...}, "tasks": [...]}
HAND = "hand"           # status of a task built outside the run, in wt2\hand_<ID>: never dispatched, `submit` ends it
RUNNING = ("doing", "testing", "auditing")
# a needs_sw task uses SolidWorks only to build and audit; "testing" (the run's targeted tests after a build) is left out:
# the next SolidWorks task may build while they run (a01 F4a, sw_free_during_tests)
SW_PHASES = ("todo", "rework", "doing", "needs_audit", "auditing")
# needs_sw: true (edits Gabriel's CAD: this PC's SolidWorks only) or "read" (reads it, never saves: Winder's SolidWorks
# through run2/coord/winder_sw.py job-copy / fetch when Winder is reachable and not away, else this PC's, Gabriel 12-21)
SW_READ = "read"
# "draft" (Gabriel 12-22): edits COPIES of his parts on Winder's SolidWorks and nowhere else (it waits while Winder is not
# reachable); a later "edit" task puts the proved change into his CAD on this PC
SW_DRAFT = "draft"
# QUEUE.json `mem_class` (l / m / h are read as light / medium / heavy). "heavy" = a peak over 3 GB (FE solve, twin
# build, browser campaign): at most one heavy task at a time, dispatched only with enough free commit (mem_gate)
MEM_CLASSES = ("light", "medium", "browser", "sw", "heavy")
MEM_ALIASES = {"l": "light", "m": "medium", "h": "heavy"}
RANK: dict[str, tuple[float, int]] = {}     # {task id: (priority, downstream count)} of the queue in use, for pick_train
IMMEDIATE = ("hold", "release")     # inbox commands that never touch a session, so they apply to a running task too
TASK_CMDS = ("done", "unblock", "hand", "submit", "reopen", "hold", "release", "escalate")
# A needs_human card is the coordinator's until `escalate` marks it for Gabriel (12-17: "If it's not relevant I
# shouldn't see it"). Only the coordinator sets these keys: a card a builder or a test failure writes has them removed.
ESCALATION_KEYS = ("for", "gabriel_question", "escalated_at")

STATE_LOCK = threading.Lock()
MERGE_LOCK = threading.Lock()
MERGE_WAIT: dict[str, dict] = {}    # audited tasks whose thread waits for the merge worktree, oldest first (merge train)
MERGE_WAIT_LOCK = threading.Lock()
MERGE_NOW: dict = {}                # the train in the merge worktree right now, for live.json
MERGE_ARRIVED: dict = {}            # {task id: when it began to wait for the merge worktree}, for gather_left
MERGE_FRONT: list[str] = []         # tasks put off by a train ("waits for the next train"): first in the next one
TARGETED_SKIPPED: set[str] = set()  # tasks of the train in progress whose targeted run at merge was skipped (same base)
PREWARM: dict = {}                  # post-merge twin pre-warm: {"running": sha, "next": main's newest sha after it}
PREWARM_LOCK = threading.Lock()
PREWARM_STOP = threading.Event()    # set at the end of the run: a pre-warm under way is stopped
TEST_LOCK = threading.Lock()
TEST_WANT = [0]                     # test runs waiting for TEST_LOCK or TARGETED_LOCK: the background full suite yields to them
TEST_WANT_LOCK = threading.Lock()
TEST_LOCK_WANT = [0]                # of those, the ones waiting for TEST_LOCK itself: a background chunk gives way to them
PREWARM_MEMO: dict = {}             # (cache dir, tree, builds) -> the build files a pre-warm found or made for them
BG_FULL: dict = {}                  # the background full suite's chunk right now, for live.json
BG_PAUSE: dict = {}                 # {"by": [heavy task ids], "since": iso} while the background tests wait for them
TEST_TIMES = os.path.join(STATE, "test_durations.json")     # {node id: {"f": s in a full run, "q": s in a quick run, ...}}, note_test_times
SLOW_EXTRA = os.path.join(STATE, "slow_tests_auto.txt")     # slow tests picked from them (conftest.py: PX2_SLOW_EXTRA)
TEST_TIMES_LOCK = threading.Lock()
TARGETED_LOCK = threading.Lock()
RATE_LIMIT_LOCK = threading.Lock()
RATE_LIMIT_UNTIL = 0.0
READY = ("todo", "rework", "needs_audit", "merge_queue", "merge_retry")
REQUIRED = ("id", "tier", "mode", "deps", "tests", "title", "acceptance")
DEFAULTS = {"max_workers": 2, "omp_threads": 4, "task_timeout_s": 5400, "audit_timeout_s": 2700,
            "targeted_timeout_s": 900, "suite_timeout_s": 2400, "suite_shards": 4, "suite_shard_threads": 0,
            "suite_shards_max": 0, "suite_shard_commit_gb": 2.0, "suite_commit_reserve_gb": 6.0,
            "suite_shard_ram_gb": 1.0, "suite_ram_reserve_gb": 1.0, "merge_train_max": 4,
            # before a train leaves, wait until the oldest waiting task has waited this long, so tasks that become ready
            # within a couple of minutes share one test run; never when one is urgent (RANK) or the train is full; 0 = off
            "merge_gather_s": 120,
            "suite_twin_cache": True, "suite_fresh_builds": True, "targeted_shared_builds": False,
            "full_suite_every": 1, "max_pre_audit_fails": 3,
            "max_audit_rounds": 2, "infra_retries": 6, "infra_retry_wait_s": 120, "rate_limit_max_wait_s": 18000,
            "merge_retries": 4, "merge_retry_wait_s": 600, "max_cost_usd": 0.0, "max_denials_abort": 3,
            "push": False, "audit_dir": "", "facts_dir": "", "handoff_dir": "docs/handoffs",
            "cad_dir": r"C:\Users\gabri\OneDrive\PX2", "cad_backup_dir": r"C:\Users\gabri\OneDrive\PX2\_backups",
            "cad_backup_folders": ["Assemblies", "Bearings", "Components", "Fasteners", "Materials"],
            "protected_paths": ["run2/", "CLAUDE.md", ".gitattributes", "ops/"],
            # Light merge (see light_merge_plan): a train whose branches change only paths matching these globs runs
            # LIGHT_MERGE_* tests instead of the full suite. "**" crosses folders, "*" does not; "new:" matches only a
            # file the branch adds. Existing snapshots are not light: the sims read them by name (2026-12-01_asbuilt.json
            # ...), so editing one can change any result. [] turns light merges off.
            "light_merge_paths": ["docs/**/*.md", "data/cad_snapshots/classification.json", "new:data/cad_snapshots/**"],
            # FASTMERGE 2 (all default to legacy behaviour so existing configs and tests stay unchanged; enabled in QUEUE.json)
            "tier3_always_full": True,
            "merge_affected_only": False,
            "browser_gate": False,
            # RUN 3: a pytest -m expression (e.g. "not slow") for the train's quick runs: affected merges and the
            # non-periodic full suite. The task's own targeted tests, Tier 3 trains and the periodic full suite
            # (full_suite_every) always run everything. "" runs everything every time.
            "merge_quick_marker": "",
            # RUN 3 (12-09): the full suite leaves the merge path. Every merge is a quick one (the periodic full suite
            # no longer gates a merge); a background thread runs the whole suite on main in chunks of about
            # `full_bg_chunk_s` serial seconds, each started only when no merge and no test run is waiting. A file red
            # there (and red again alone) marks main red (MAIN_RED.md); a cycle with nothing red sets green_sha.
            "full_suite_background": False,
            "full_bg_chunk_s": 480,
            # RUN 3 (12-15), from the measured week 12-09..12-15 (docs in run2/README.md, "Faster passes"):
            # A targeted test that fails (pre-audit or at merge) is run once more with nothing else testing; only a
            # second failure sends the task back. Two load-timed browser tests caused 44 of 232 builder passes.
            "targeted_retry_alone": False,
            # A task waiting to merge holds no worker: the loop sends it to a merge pool and the slot builds on.
            "merge_frees_worker": False,
            # The quick runs (-m merge_quick_marker) are kept near this many measured serial seconds: per-test times
            # from every sharded run go to run2_state/test_durations.json and the slowest tests not in
            # tests/slow_tests.txt are listed in run2_state/slow_tests_auto.txt, which the root conftest.py also
            # marks slow (PX2_SLOW_EXTRA). They still run in the background full suite and as a task's own targeted
            # tests. 0 = off. Refreshed at most every slow_refresh_s; never a test under slow_min_test_s.
            "merge_quick_budget_s": 0,
            # Progress-aware test deadlines (coord/progress-timeout, 12-15). At a deadline the run sets on a test run
            # (targeted, retry alone, affected / quick / full suite shards, collection, pre-warm), the process tree
            # is not killed at once: if its CPU time grows by progress_timeout_cpu_s or its output grows within
            # progress_timeout_idle_s, the deadline moves by progress_timeout_slice_s, up to
            # progress_timeout_max_factor x the original budget; otherwise it is killed as a real (hung) timeout.
            # Sessions are not concerned (they have task_ceiling_s / stall_s). False = killed at the deadline.
            "progress_timeout": False, "progress_timeout_slice_s": 300, "progress_timeout_max_factor": 2.0,
            "progress_timeout_idle_s": 180, "progress_timeout_cpu_s": 5.0,
            "slow_refresh_s": 1800,
            "slow_min_test_s": 15,
            "slow_measure_here_s": 3600,    # serial seconds of files a full pass keeps here to time their tests (measure_here)
            "slow_never": [],       # node ids or test files the extra list never takes: they stay in the quick runs
            # A train of one task: its own targeted test files (whole files, just run in full on that commit) are
            # not run again in the affected run. LIGHT_MERGE_ALWAYS files always run (they read the audit files).
            "merge_skip_rerun_targeted": False,
            # A task's targeted tests are not run again at merge when its builder's own run of them passed on the very
            # tree the merge makes: branch tip unchanged since that run, main unchanged (the merge base then), the
            # task alone on main in the train (Gabriel 12-20 ~12:35). The affected run still runs.
            "merge_skip_same_base_targeted": True,
            # Audit 12-21, FASTMERGE2.md has what each does and when its skip is safe. Unset = as before.
            "merge_skip_closure_targeted": False,       # skip also when main moved, if nothing it changed reaches the tests
            "merge_smoke_marker": "",                   # "smoke_browser": the capped browser smoke step at merge
            "merge_smoke_list": "tests/smoke_browser_tests.txt",
            "merge_smoke_cap_s": 600,
            "smoke_trigger_paths": ["px2_twin/toy/**"],     # with merge_smoke_marker: also count as browser paths
            "nightly_marker": "",                       # "nightly": those tests only in the nightly run, PC idle
            "post_merge_slow": False,                   # a merge's slow affected tests right after it, on its commit
            "post_merge_max_jobs": 8,
            "full_bg_nightly_at": "",                   # "HH:MM": one background cycle a day (else it loops)
            "full_bg_low_priority": True,               # background chunks at BELOW_NORMAL
            # The waiting slow tests also run on Winder (coord/winder_suite.py; Gabriel 12-22), beside the workers and
            # through a heavy task's pause. Only passes count there; this PC judges the rest.
            "winder_suite": False, "winder_suite_shards": 3, "winder_suite_batch": 24,
            # The same lists on GitHub's machines (coord/gh_tests.py; Gabriel 12-22), pushed commits only, from
            # gh_suite_min_files waiting files on: a batch takes about 9 min however small it is.
            "gh_suite": False, "gh_suite_min_files": 5,
            # a file that did not pass there is run here within this wait, even past a merge or (memory free) a heavy task
            "winder_settle_max_wait_s": 5400, "winder_settle_min_free_gb": 4,
            "winder_ssh_config": os.path.join(ROOT, "run2_state", "winder", "ssh_config"),
            "bg_yield_to_tests": True,                  # background chunks give way to a merge or a TEST_LOCK waiter
            "prewarm_fixture": "twin_server",           # pre-warm only when a selected test needs it ("": any browser file)
            "prewarm_toy_builds": ["p2_sized"],         # toy packs baked after the post-merge pre-warm
            # A branch that adds a CAD snapshot or export pack also gets these tests before audit (they failed at
            # merge three times in the week, after an audit and a merge wait).
            "cad_snapshot_tests": ["tests/test_drift.py", "tests/test_drift_classification.py"],
            "browser_test_paths": ["px2_twin/web/3d/**"],
            "browser_trigger_paths": ["px2_twin/web/**", "px2_twin/api/**", "px2_twin/twin/**", "px2_twin/effort/**",
                                      "px2_twin/core/cycle*", "data/twin/**"],
            "browser_flake_retries": 0,
            "targeted_allow_parallel": False,
            "targeted_parallel_max_files": 5,
            "targeted_parallel_commit_gb": 5.0,
            "suite_persist_builds": False,
            "suite_build_cache_max": 20,
            "suite_browser_one_shard": True,
            # The PC decides (machine.py, README "Shards by free memory"): with suite_follow_machine a PC with more than
            # 12 threads replaces the suite_* values by its own; a smaller one keeps them all.
            "suite_follow_machine": False,
            # shards that hold the browser files (one app server and one browser each); the browser lock lets as many
            # browsers in. 1: one browser at a time. Each one above the first needs suite_browser_commit_gb of commit
            # (one shard with its server and browser took 3.2 GB on 12-30, 1.2 of it counted as a shard).
            "suite_browser_shards": 1, "suite_browser_commit_gb": 2.0,
            # processes baking the toy packs side by side, before the shards start when a selected file reads them and
            # after a merge; 0: after a merge only, one process
            "suite_toy_jobs": 0,
            # the nightly-only tests: those of nightly_alone alone in one process as always, the others in shards before
            "nightly_spread": False, "nightly_alone": ["px2_twin/web/3d/test_perf.py", "px2_twin/web/3d/test_toy_perf.py"],
            # Before the shards start, a sharded run with browser test files and a build cache (suite_fresh_builds /
            # suite_persist_builds) warms these twin builds once into that cache (prewarm_builds), so the browser
            # tests' 600 s warm-up wait (headless_dump.WARM_TIMEOUT_S) finds them on disk. A cold p2_sized takes about
            # 1100 s on this PC. The conftest twin_server waits on p2_sized (the default build) and p2_pick. [] = off.
            "suite_prewarm_builds": ["p2_sized", "p2_pick"],
            "suite_prewarm_timeout_s": 2400,
            # Worker backend (run2/AGY_PORT.md): "claude" runs `claude -p`; "antigravity" starts a Gemini agent with
            # Antigravity's `agentapi new-conversation` and polls the language server until the agent is idle.
            "agent_backend": "claude",
            "agy_exe": [r"C:\Users\gabri\AppData\Local\Programs\antigravity\resources\bin\language_server.exe", "agentapi"],
            "agy_home": "",                 # "" = ~/.gemini/antigravity (daemon/hub_*.json, conversations/*.db)
            "agy_project_id": "",           # Antigravity project for the conversations ("" = none: no workspace)
            "agy_models": {"default": "pro"},   # run2 model name (or "default") -> flash_lite | flash | pro | model id
            "agy_shell_only": True,         # worktree outside the agent's workspace: every read and edit by run_command
            "agy_poll_s": 10, "agy_idle_grace_s": 90, "agy_idle_settle_s": 180, "agy_approval_wait_s": 120,
            "agy_max_nudges": 3,
            "agy_rpc_fail_max": 30,
            # "agy": the Antigravity CLI in print mode, like `claude -p` (recommended over "antigravity", AGY_PORT.md)
            "agy_cli_exe": r"%LOCALAPPDATA%\agy\bin\agy.exe",
            "agy_cli_args": ["--output-format", "json"],
            "agy_cli_models": {"default": "gemini-4-hydrogen-high"},
            # needs_sw sessions only: `--settings` for that session (JSON object or string), e.g. an allow-rule for the
            # SolidWorks MCP server, which headless agy otherwise refuses ({"permissions": {"allow": ["mcp(...)"]}}).
            # "" = none: CAD tasks then end on the refused MCP call. Needs Gabriel's OK (AGY_PORT.md section 4).
            "agy_cli_sw_settings": "",
            "sw_auto_restart": False,
            "sw_exe": machine.solidworks_exe(),
            "sw_python": r"C:\Users\gabri\Documents\GitHub\GG-SolidWorks-MCP\sw2025\.venv\Scripts\python.exe",
            "sw_start_timeout_s": 240,
            # SolidWorks not answering within sw_start_timeout_s gets one more wait of this length before the task is
            # parked (12-23 18:05: it answered just after the limit); 0 = park at once
            "sw_start_again_s": 240,
            "sw_max_mem_gb": 6.0,
            # Run 3 time limits (coordinator 12-08). Run 2 killed 30 % of worker hours at a hard 90 min, mostly while
            # the agent waited on a solve it would have used. Now: task_timeout_s / audit_timeout_s are the budgets
            # told to the agent; the session is killed only at task_ceiling_s / audit_ceiling_s (0 = the budget is
            # the hard limit, the old behaviour) or after stall_s with no sign of life (transcript, worktree files,
            # the agent's background-command output, progress_dirs; 0 = off). A killed builder is resumed once for
            # wrapup_timeout_s to commit and hand over; a handover ("continue") is not a failed attempt, at most
            # max_continues in a row.
            # busy_globs: while a file matches (e.g. a solve request waiting in the Winder runner's queue), every
            # session counts as alive: a solve in the serial Winder queue writes nothing locally until it ends.
            "task_ceiling_s": 0, "audit_ceiling_s": 0, "stall_s": 0, "progress_dirs": [], "busy_globs": [],
            "wrapup_timeout_s": 900, "max_continues": 3,
            # Scheduling (audit 12-21, run2/README.md "Scheduling"). A needs_sw task frees the SolidWorks lane while
            # the run tests it (status "testing"); its audit is dispatched again once the lane is free.
            "sw_free_during_tests": True,
            # needs_sw "read" tasks on Winder's SolidWorks: the tunnel's local address (winder_sw.py) and the runner's
            # away file (winder_runner.py). False: every SolidWorks task uses this PC's.
            "winder_read_lane": True, "winder_sw_addr": "127.0.0.1:8793",
            "winder_away_file": os.path.join(ROOT, "fe_cache", "_winder_queue", "winder_away.json"),
            # a task with mem_class "heavy" is dispatched only when no other heavy task runs and free commit is at least this
            "mem_heavy_commit_gb": 6.0,
            # when a task leaves its worker slot, what still runs with its working folder in the slot is killed
            # (sweep_slot; SolidWorks, the coordinator's toolkit and the showcase twin server are spared)
            "sweep_slots": True}
# `workers_live` in QUEUE.json's settings (absent = the --workers / max_workers count of the start, fixed): the number
# of builder slots, re-read at every queue reload, clamped to 1..WORKERS_LIVE_MAX. Raising takes the next wt2\w<i>;
# lowering never stops a session, it only dispatches nothing to a slot until fewer run than the new count.
WORKERS_LIVE_MAX = 6


def live_workers(value: object, start: int) -> int:
    return start if value is None else max(1, min(WORKERS_LIVE_MAX, int(value)))


def now_iso() -> str:
    return dt.datetime.now().astimezone().isoformat(timespec="seconds")


def say(msg: str) -> None:
    print(f"[{now_iso()}] {msg}", flush=True)


# ---------------------------------------------------------------- queue, prompts
def find_cycle(deps: dict[str, list[str]]) -> list[str]:
    """One dependency cycle as a path (A, B, A), or [] when there is none."""
    mark: dict[str, int] = {}
    path: list[str] = []

    def visit(n: str) -> list[str]:
        mark[n] = 1
        path.append(n)
        for d in deps.get(n, []):
            if d not in deps:
                continue
            if mark.get(d) == 1:
                return path[path.index(d):] + [d]
            if d not in mark:
                found = visit(d)
                if found:
                    return found
        mark[n] = 2
        path.pop()
        return []

    for n in deps:
        if n not in mark:
            found = visit(n)
            if found:
                return found
    return []


SW_NAMES = {"none": False, "edit": True, SW_READ: SW_READ, SW_DRAFT: SW_DRAFT}     # needs_sw as the spec template writes it


def check_schedule_fields(t: dict) -> list[str]:
    """The optional scheduling fields of one task (run2/README.md "QUEUE.json"), with their errors: priority (hours of
    critical path behind it, a number >= 0), needs_sw (none / read / draft / edit, or the older false / true; "none" and
    "edit" are turned into false / true here, so the rest of run2 reads one form), mem_class (one of MEM_CLASSES),
    test_budget_min (minutes of pytest a session may spend, a number > 0), stop_above_u (the spec's stop line: a
    utilisation > 0; the builder reports its worst u and the run parks above it), dep_reason ({dep id: why}), est_h
    (agent-hours expected, >= 0: gives the critical-path hours when priority is not set), tests_new (test files the
    task or one of its deps creates: missing_tests does not ask for them in main)."""
    tid, errs = t.get("id", "?"), []
    if isinstance(t.get("needs_sw"), str) and t["needs_sw"] in SW_NAMES:
        t["needs_sw"] = SW_NAMES[t["needs_sw"]]
    if isinstance(t.get("mem_class"), str) and t["mem_class"] in MEM_ALIASES:
        t["mem_class"] = MEM_ALIASES[t["mem_class"]]
    p = t.get("priority", 0)
    if isinstance(p, bool) or not isinstance(p, (int, float)) or p < 0:
        errs.append(f"{tid}: priority must be a number of hours >= 0, not {p!r}")
    if t.get("needs_sw", False) not in (True, False, SW_READ, SW_DRAFT):
        errs.append(f"{tid}: needs_sw must be none, read, draft or edit (or false / true), not {t.get('needs_sw')!r}")
    if "mem_class" in t and t["mem_class"] not in MEM_CLASSES:
        errs.append(f"{tid}: mem_class must be one of {', '.join(MEM_CLASSES)}, not {t['mem_class']!r}")
    e = t.get("est_h", 0)
    if isinstance(e, bool) or not isinstance(e, (int, float)) or e < 0:
        errs.append(f"{tid}: est_h must be a number of agent-hours >= 0, not {e!r}")
    tn = t.get("tests_new", [])
    if not isinstance(tn, list) or not all(isinstance(x, str) for x in tn):
        errs.append(f"{tid}: tests_new must be a list of test file paths, not {tn!r}")
    b = t.get("test_budget_min", 1)
    if isinstance(b, bool) or not isinstance(b, (int, float)) or b <= 0:
        errs.append(f"{tid}: test_budget_min must be a number of minutes > 0, not {b!r}")
    su = t.get("stop_above_u", 1)
    if isinstance(su, bool) or not isinstance(su, (int, float)) or su <= 0:
        errs.append(f"{tid}: stop_above_u must be a utilisation > 0 (e.g. 0.85), not {su!r}")
    dr = t.get("dep_reason", {})
    if not isinstance(dr, dict) or not all(isinstance(k, str) and isinstance(v, str) for k, v in dr.items()):
        errs.append(f"{tid}: dep_reason must be an object {{dep id: why}}, not {dr!r}")
    return errs


def missing_tests(t: dict, root: str) -> list[str]:
    """The paths of a task's `tests` (the file or folder part, before "::"; pytest options such as --deselect are
    skipped) that do not exist under `root` and are not in its `tests_new`. TRIG-INSERT 12-21: two named test files
    were functions in other files, found only at the pre-audit tests, 4 h 40 after it was queued."""
    new = {x.replace("\\", "/") for x in t.get("tests_new") or []}
    out: list[str] = []
    for tok in str(t.get("tests") or "").split():
        if tok.startswith("-"):
            continue
        p = tok.split("::", 1)[0].replace("\\", "/")
        if p and p not in new and p not in out and not os.path.exists(os.path.join(root, *p.split("/"))):
            out.append(p)
    return out


def archived_ids() -> set[str]:
    """The ids of every task archived by `new-run` (run2/queue_archive/*.json). A dep on one of them counts as done."""
    out: set[str] = set()
    for path in sorted(glob.glob(os.path.join(QUEUE_ARCHIVE, "*.json"))):
        try:
            with open(path, encoding="utf-8") as f:
                out |= {t["id"] for t in json.load(f).get("tasks") or [] if isinstance(t, dict) and isinstance(t.get("id"), str)}
        except (OSError, ValueError, AttributeError):
            continue
    return out


def run_header() -> dict:
    """QUEUE.json's "run" ({"name", "started"}), {} when it has none (a queue from before new-run)."""
    try:
        h = read_queue_file().get("run")
        return dict(h) if isinstance(h, dict) else {}
    except (OSError, ValueError, AttributeError):
        return {}


def slug(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "", name.lower()) or "run"


def cmd_new_run(name: str, old_name: str, apply: bool) -> int:
    """Start a new run on a stopped one (Gabriel 12-21: the finished tasks are history, not this run's count).
    Moves every task of QUEUE.json to run2/queue_archive/<old>.json, leaves QUEUE.json with its settings, a "run"
    header (name, started) and no task, and moves the per-task run state (state.json's tasks, questions, cards,
    STATUS.md, NEEDS_GABRIEL.md, FOLLOW_UPS.md, MAIN_RED.md, pending inbox orders) under run2_state/_archive/<old>/.
    Nothing is deleted; metrics.jsonl and the logs keep going (this run's rows: `t` >= run.started). Dry run unless
    `apply`. Contract for the dashboard: scratch note pa_to_pf (run2/README.md "New run")."""
    lock = try_lock()
    if lock is None:
        print("A run is alive (run.lock is held): stop it first (`run2.py stop`), then start the new run.")
        return 2
    try:
        data = read_queue_file()
        old = run_header().get("name") or old_name
        if not old:
            print("The queue has no run name: say which run it was with --old-name \"Run 3\".")
            return 2
        dest = os.path.join(QUEUE_ARCHIVE, slug(old) + ".json")
        sdir = os.path.join(STATE, "_archive", slug(old))
        if os.path.exists(dest) or os.path.exists(sdir):
            print(f"{dest} or {sdir} already exists: that run is archived already (pick another --old-name).")
            return 2
        tasks = list(data.get("tasks") or [])
        moves = [p for p in ("questions", "cards", "STATUS.md", "NEEDS_GABRIEL.md", "FOLLOW_UPS.md", "MAIN_RED.md")
                 if os.path.exists(os.path.join(STATE, p))]
        orders = pending_inbox()
        st = read_state()
        print(f"New run {name!r}: {len(tasks)} tasks of {old!r} -> {dest}; {len(st.get('tasks') or {})} task states, "
              f"{', '.join(moves) or 'nothing else'} and {len(orders)} pending inbox order(s) -> {sdir}")
        if not apply:
            print("Dry run: nothing changed. Add --apply to do it.")
            return 0
        os.makedirs(QUEUE_ARCHIVE, exist_ok=True)
        os.makedirs(os.path.join(sdir, "inbox"), exist_ok=True)
        hdr = dict(run_header(), name=old, archived=now_iso())
        write_json_atomic(dest, {"run": hdr, "tasks": tasks})
        write_json_atomic(os.path.join(sdir, "state.json"), st)
        for p in moves:
            os.replace(os.path.join(STATE, p), os.path.join(sdir, p))
        for n in orders:
            os.replace(os.path.join(INBOX, n), os.path.join(sdir, "inbox", n))
        with STATE_LOCK:
            save_state_unlocked(dict(st, tasks={}))
        new = {k: v for k, v in data.items() if k not in ("tasks", "run")}
        new.update(run={"name": name, "started": now_iso()}, tasks=[])
        write_json_atomic(QUEUE_PATH, new)
        print(f"Done: QUEUE.json now holds {name!r} with no task; commit run2/QUEUE.json and {os.path.relpath(dest, MAIN)}.")
        return 0
    finally:
        lock.close()


def validate_queue(data: object) -> tuple[dict, list[dict], list[str]]:
    """(settings, tasks, errors). The same checks at startup and at every hot reload."""
    if not isinstance(data, dict) or not isinstance(data.get("settings"), dict) or not isinstance(data.get("tasks"), list):
        return {}, [], ["the file must hold an object with \"settings\" (an object) and \"tasks\" (a list)"]
    settings = machine.follow(dict(DEFAULTS, **data["settings"]), STATE)
    wl = settings.get("workers_live")
    if wl is not None and (isinstance(wl, bool) or not isinstance(wl, int)):
        return settings, [], [f"settings.workers_live must be a whole number (1 to {WORKERS_LIVE_MAX}), not {wl!r}"]
    tasks, ids, errs = data["tasks"], set(), []
    if not all(isinstance(t, dict) for t in tasks):
        return settings, [], ["every task must be an object"]
    bad_id = [t.get("id") for t in tasks if not isinstance(t.get("id"), str) or not t.get("id")]
    if bad_id:
        return settings, [], [f"every task id must be a non-empty text (found {x!r})" for x in bad_id[:20]]
    for t in tasks:
        errs += [f"{t.get('id', '?')}: missing field '{k}'" for k in REQUIRED if k not in t]
        if t.get("id") in ids:
            errs.append(f"{t['id']}: duplicate id")
        ids.add(t.get("id"))
        if not isinstance(t.get("deps", []), list) or not isinstance(t.get("acceptance", []), list):
            errs.append(f"{t.get('id', '?')}: deps and acceptance must be lists")
        elif not all(isinstance(d, str) for d in t.get("deps", [])):
            errs.append(f"{t['id']}: deps must be a list of task ids (texts), not {t['deps']!r}")
        errs += check_schedule_fields(t)
    archived = archived_ids()
    errs += [f"{k}: this id belongs to an archived task (run2/queue_archive): pick another" for k in sorted(ids & archived)]
    for t in tasks:
        if isinstance(t.get("deps", []), list) and all(isinstance(d, str) for d in t.get("deps", [])):
            old = [d for d in t["deps"] if d not in ids and d in archived]
            if old:     # an earlier run's task: done; the rest of run2 sees only this run's deps
                t["deps"] = [d for d in t["deps"] if d not in old]
                t["deps_archived"] = sorted(set(t.get("deps_archived") or []) | set(old))
            errs += [f"{t.get('id')}: unknown dep '{d}'" for d in t.get("deps", []) if d not in ids]
    if not errs:
        cyc = find_cycle({t["id"]: list(t["deps"]) for t in tasks})
        if cyc:
            errs.append("dependency cycle: " + " -> ".join(cyc))
    return settings, tasks, errs


def read_queue_file() -> object:
    with open(QUEUE_PATH, encoding="utf-8") as f:
        return json.load(f)


def load_queue() -> tuple[dict, list[dict]]:
    try:
        data = read_queue_file()
    except (OSError, ValueError) as exc:
        sys.exit(f"QUEUE.json cannot be read: {exc}")
    try:
        settings, tasks, errs = validate_queue(data)
    except Exception as exc:        # a shape the checks did not foresee: refuse it with a message, never a traceback
        sys.exit(f"QUEUE.json is not valid: {exc!r}")
    if errs:
        sys.exit("QUEUE.json is not valid:\n  " + "\n  ".join(errs))
    return settings, tasks


def render_prompt(name: str, **fields: object) -> str:
    with open(os.path.join(HERE, "prompts", name), encoding="utf-8") as f:
        text = f.read()
    for k, v in fields.items():
        text = text.replace("{" + k + "}", str(v))
    return text


# ---------------------------------------------------------------- processes
def kill_tree(p: subprocess.Popen) -> None:
    try:
        if os.name == "nt":
            subprocess.run(["taskkill", "/PID", str(p.pid), "/T", "/F"], capture_output=True)
        else:
            os.killpg(p.pid, signal.SIGKILL)
    except Exception:
        pass
    try:
        p.wait(timeout=15)
    except Exception:
        pass


SWEEP_SPARE = ("sldworks.exe", "sldworks_fs.exe", "swshellfilelauncher.exe")   # SolidWorks outlives any session
# never a session's leftover, whatever the parent links say (12-18: a PID-reuse match killed the coordinator's watch):
# the coordinator's watch and toolkit, the dashboard, the Winder keeper / runner, SolidWorks, run2 itself
SWEEP_SPARE_CMD = ("watch_once", "watch_all", "run2/coord/", "run2\\coord\\", "dashboard", "winder", "sldworks",
                   "run2.py")
SAME_S = 0.05       # one process read twice gives the same creation time (FILETIME); another one at that pid does not


def _ppid_map(psutil) -> dict[int, int]:
    """{pid: parent pid} of every live process in one snapshot (what psutil's children() uses)."""
    if hasattr(psutil, "_ppid_map"):
        return psutil._ppid_map()
    return {q.pid: q.ppid() for q in psutil.process_iter()}


def tree_seen(pid: int, seen: dict[int, float], last: dict[int, float] | None = None) -> None:
    """Add the live descendants of `pid` to `seen` ({pid: creation time}) and, in `last`, the time each was last seen
    alive (psutil; nothing when it is missing). run_proc calls it while the tree runs (0.5 s and 3 s after the start,
    then every 15 s: one snapshot costs up to 2 s of CPU on a busy PC), so what is left once the root has exited can
    still be found (README gap 2, 12-17). Each parent link is checked on its own: a child is never older than its
    parent, so a process older than the one now holding its parent's pid is an orphan of an earlier holder of that pid
    (Windows reuses pids at once) and is not in the tree. psutil's children(recursive=True) only compares each
    descendant with the root, which let an unrelated orphan born after the root in (12-18). The venv's python.exe is
    a launcher whose child, the real interpreter, lives as long as it: any snapshot sees that child."""
    try:
        import psutil
        t = time.time()         # before the snapshot: whatever it lists was alive at t
        pmap = _ppid_map(psutil)
        root_t = psutil.Process(pid).create_time()
    except Exception:
        return
    kids: dict[int, list[int]] = {}
    for c, q in pmap.items():
        if c != q:
            kids.setdefault(q, []).append(c)
    todo, done = [(pid, root_t)], {pid}
    while todo:
        q, qt = todo.pop()
        for c in kids.get(q, ()):
            if c in done:
                continue
            try:
                ctc = psutil.Process(c).create_time()
            except Exception:
                continue
            if ctc < qt:
                continue        # older than its parent: the parent's pid was reused, this one is not ours
            done.add(c)
            seen[c] = ctc       # a pid reused by a newer process of the tree replaces the one that died
            if last is not None:
                last[c] = t
            todo.append((c, ctc))


def leftover_pids(root: int, root_t: float, seen: dict[int, float], last: dict[int, float], pmap: dict[int, int],
                  ct, in_cwd) -> set[int]:
    """The live processes left of a tree whose root has exited (pure: `pmap` {pid: ppid} of the live processes,
    `ct(pid)` creation time or 0.0, `in_cwd(pid)` its working folder is under the session's). One is in it when
      - it was seen in the tree while it ran and is that very process (same creation time), or
      - its parent is the root (dead, but the Popen handle keeps its pid from being reused) and it is younger, or
      - its parent is in the tree and alive and it is younger (the parent held that pid since it was born), or
      - its parent was seen in the tree and is gone, it was born after that parent and either while that parent was
        still seen alive or in the session's working folder. A child of a dead pid that is not known is never taken:
        the pid may have been reused any number of times (12-18)."""
    tree = {k for k in seen if k != root and k in pmap and abs(ct(k) - seen[k]) < SAME_S}
    born = {k: seen[k] for k in tree}
    if root_t:
        born[root] = root_t
    grew = True
    while grew:
        grew = False
        for pid, ppid in pmap.items():
            if pid in tree or pid == root or pid == ppid:
                continue
            # parent first: ct() is one call per process, and only this tree's candidates may pay it (12-17)
            if ppid in born and (ppid == root or ppid in tree):
                ok = ct(pid) >= born[ppid] > 0
            elif ppid in seen and ppid not in pmap:
                t = ct(pid)
                ok = t >= seen[ppid] > 0 and (t <= last.get(ppid, 0.0) or in_cwd(pid))
            else:
                ok = False      # unknown, or the parent's pid now holds another process
            if ok:
                t = ct(pid)
                tree.add(pid)
                born[pid] = t
                grew = True
    return tree


def sweep_spared(tree: set[int], pmap: dict[int, int], name, cmd, own: int) -> set[int]:
    """The processes of `tree` never killed: SolidWorks (SWEEP_SPARE), any command line in SWEEP_SPARE_CMD or that
    cannot be read (`cmd` returns None), run2 itself (`own`) and its ancestors, and everything below one of them."""
    anc, p = set(), own
    while p and p not in anc and len(anc) < 64:
        anc.add(p)
        p = pmap.get(p, 0)
    keep = set()
    for pid in tree:
        c = cmd(pid)
        if pid in anc or name(pid) in SWEEP_SPARE or c is None or any(k in c for k in SWEEP_SPARE_CMD):
            keep.add(pid)
    grew = True
    while grew:
        grew = False
        for pid in tree - keep:
            if pmap.get(pid) in keep:
                keep.add(pid)
                grew = True
    return keep


def sweep_leftovers(root: int, root_t: float, seen: dict[int, float], last: dict[int, float] | None = None,
                    cwd: str = "") -> list[str]:
    """After the root of a tree has exited: kill what is left of its tree (leftover_pids), as
    `taskkill /PID <x> /T /F` would have found it with the root alive, never a process that only shares a reused pid
    with it, nor what sweep_spared keeps. `cwd`: the session's working folder. Returns "name pid" of each killed."""
    try:
        import psutil
        # one snapshot of parent links; per-process calls only for this tree's candidates:
        # process_iter with create_time and name took 45 s to minutes on this PC (12-17)
        pmap = _ppid_map(psutil)
    except Exception:
        return []
    cts: dict[int, float] = {}

    def ct(pid: int) -> float:
        if pid not in cts:
            try:
                cts[pid] = psutil.Process(pid).create_time()
            except Exception:
                cts[pid] = 0.0
        return cts[pid]

    def name(pid: int) -> str:
        try:
            return psutil.Process(pid).name().lower()
        except Exception:
            return ""

    def cmd(pid: int) -> str | None:
        try:
            return " ".join(psutil.Process(pid).cmdline()).lower()
        except psutil.NoSuchProcess:
            return ""
        except Exception:       # access denied: not one of the session's own
            return None
    base = os.path.normcase(os.path.abspath(cwd)) if cwd else ""

    def in_cwd(pid: int) -> bool:
        if not base:
            return False
        try:
            here = os.path.normcase(os.path.abspath(psutil.Process(pid).cwd()))
        except Exception:
            return False
        return here == base or here.startswith(base.rstrip("\\/") + os.sep)
    tree = leftover_pids(root, root_t, seen, last or {}, pmap, ct, in_cwd)
    keep = sweep_spared(tree, pmap, name, cmd, os.getpid())
    names = {pid: name(pid) for pid in tree - keep}
    killed = []
    # each process alone, by pid and start time (psutil: TerminateProcess / SIGKILL): `taskkill /T` took 37 s a call
    # on the busy PC (12-17), and SolidWorks below a leftover must not be reached
    for pid in sorted(tree - keep, key=lambda k: ct(k)):
        try:
            pr = psutil.Process(pid)
            if abs(pr.create_time() - ct(pid)) < SAME_S:
                pr.kill()
                killed.append(f"{names[pid] or '?'} {pid}")
        except Exception:       # gone already
            pass
    return killed


# the showcase twin server stays (it runs from main, never from a slot); a Claude process (the coordinator or one of
# its agents looking into a slot) is never a task's leftover: run_proc ends the task's own sessions
SLOT_SPARE_CMD = ("--port 8791", "claude")


def slot_leftovers(procs: list[tuple[int, str, str, str | None]], slot: str, own_anc: set[int]) -> list[int]:
    """The pids to kill in a worker slot that has just been freed (pure): `procs` is (pid, cwd, name, command line or
    None when unreadable). A process whose working folder is the slot or under it belongs to no task any more: the
    task's session and test runs have ended (a09 F2: 3 hung toy_bake in w4 for 14 h, parent dead, missed by
    sweep_leftovers, which follows parent links). Spared: SolidWorks, the coordinator's toolkit and the other
    SWEEP_SPARE_CMD / SLOT_SPARE_CMD lines, an unreadable command line, run2 and its ancestors (`own_anc`)."""
    base = os.path.normcase(os.path.abspath(slot)).rstrip("\\/")
    out = []
    for pid, cwd, name, cmd in procs:
        here = os.path.normcase(os.path.abspath(cwd)) if cwd else ""
        if not here or not (here == base or here.startswith(base + os.sep)):
            continue
        if pid in own_anc or name in SWEEP_SPARE or cmd is None or any(k in cmd for k in SWEEP_SPARE_CMD + SLOT_SPARE_CMD):
            continue
        out.append(pid)
    return out


def sweep_slot(wt: str) -> list[str]:
    """Kill what is left running in worker slot `wt` once its task has left it (slot_leftovers); "name pid" of each.
    Called before the slot is handed back to the loop, so nothing of the next task can be there yet. One process
    scan (a few seconds on the busy PC); nothing when psutil is missing."""
    try:
        import psutil
        pmap = _ppid_map(psutil)
    except Exception:
        return []
    anc, p = set(), os.getpid()
    while p and p not in anc and len(anc) < 64:
        anc.add(p)
        p = pmap.get(p, 0)
    procs, made = [], {}
    base = os.path.normcase(os.path.abspath(wt)).rstrip("\\/")
    for pr in psutil.process_iter():
        try:
            cwd = pr.cwd()
        except Exception:
            continue        # gone, or not ours to read
        here = os.path.normcase(os.path.abspath(cwd)) if cwd else ""
        if not (here == base or here.startswith(base + os.sep)):
            continue        # name and command line only for the few in the slot (process_iter with them took 45 s+)
        try:
            cmd = " ".join(pr.cmdline()).lower()
        except Exception:
            cmd = None
        try:
            name, made[pr.pid] = pr.name().lower(), pr.create_time()
        except Exception:
            continue
        procs.append((pr.pid, cwd, name, cmd))
    names = {pid: name for pid, _, name, _ in procs}
    killed = []
    for pid in slot_leftovers(procs, wt, anc):
        try:
            pr = psutil.Process(pid)
            if abs(pr.create_time() - made[pid]) < SAME_S:
                pr.kill()
                killed.append(f"{names[pid] or '?'} {pid}")
        except Exception:
            pass
    return killed


def tree_cpu(pid: int) -> dict[int, float] | None:
    """CPU seconds (user + system) of process `pid` and of each of its descendants, by pid (a venv python.exe and
    headless browsers are children of the test process). psutil when the run's Python has it (the px2-twin venv
    does), else Win32_Process through PowerShell; None when it cannot be read."""
    try:
        import psutil
    except ImportError:
        psutil = None
    if psutil is not None:
        try:
            root = psutil.Process(pid)
            procs = [root, *root.children(recursive=True)]
        except psutil.Error:
            return None
        cpu: dict[int, float] = {}
        for pr in procs:
            try:
                t = pr.cpu_times()
                cpu[pr.pid] = float(t.user) + float(t.system)
            except psutil.Error:
                pass
        return cpu
    if os.name != "nt":
        return None
    try:
        q = subprocess.run(["powershell", "-NoProfile", "-Command",
                            "Get-CimInstance Win32_Process | ForEach-Object { \"$($_.ProcessId) $($_.ParentProcessId) "
                            "$($_.KernelModeTime + $_.UserModeTime)\" }"],
                           stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=30)
        rows = [ln.split() for ln in q.stdout.splitlines()]
        info = {int(r[0]): (int(r[1]), int(r[2]) / 1e7) for r in rows if len(r) == 3 and r[2].isdigit()}
    except (OSError, ValueError, subprocess.SubprocessError):
        return None
    if pid not in info:
        return None
    cpu, todo = {}, [pid]
    while todo:
        cur = todo.pop()
        if cur in cpu:
            continue
        cpu[cur] = info[cur][1]
        todo.extend(k for k, v in info.items() if v[0] == cur and k not in cpu)
    return cpu


def progress_watch(settings: dict, what: str, cwd: str, tests: list[str] | None = None, record: bool = True) -> dict | None:
    """The `extend` argument of run_proc for a test run the run puts a deadline on: None when `progress_timeout` is
    off or its max factor leaves no room (killed at the deadline, as before). `record`: a run finished thanks to an extension goes to
    run2_state/load_sensitive.jsonl (test runs; not the pre-warm)."""
    if not settings.get("progress_timeout") or float(settings.get("progress_timeout_max_factor") or 2.0) <= 1.0:
        return None
    return {"what": what, "where": os.path.basename(os.path.normpath(cwd)), "tests": list(tests or []), "record": record,
            "slice": float(settings.get("progress_timeout_slice_s") or 300),
            "factor": float(settings.get("progress_timeout_max_factor") or 2.0),
            "idle": float(settings.get("progress_timeout_idle_s") or 180),
            "cpu": float(settings.get("progress_timeout_cpu_s") or 5.0)}


def run_proc(cmd: list[str], cwd: str, timeout_s: float, env: dict | None = None,
             progress=None, stall_s: float = 0, extend: dict | None = None, low_priority: bool = False,
             abort: threading.Event | None = None) -> tuple[int, str, str, str]:
    """Run to the end, to the time limit, to a stall or to STOP_NOW. Output goes to files, never to pipes, and the
    whole process tree is killed on the way out, so a grandchild can neither block us nor outlive the session.
    `progress()` returns the time of the last sign of life; with `stall_s`, a process silent that long is killed.
    `extend` (progress_watch): at the time limit the tree is watched instead of killed; CPU time up by extend["cpu"]
    s or more output moves the limit by extend["slice"] s (at most extend["factor"] x timeout_s in all); nothing
    for extend["idle"] s is a real timeout (hung). Returns (rc, stdout, stderr, flag) with flag in ok / timeout /
    stalled / stopped. `low_priority`: the tree runs at BELOW_NORMAL priority (nice 10 elsewhere). `abort`: an
    event that stops it like STOP_NOW."""
    kw = {"creationflags": subprocess.CREATE_NEW_PROCESS_GROUP} if os.name == "nt" else {"start_new_session": True}
    if low_priority:
        if os.name == "nt":
            kw["creationflags"] |= subprocess.BELOW_NORMAL_PRIORITY_CLASS
        else:
            kw["preexec_fn"] = lambda: os.nice(10)
    with tempfile.TemporaryFile() as fo, tempfile.TemporaryFile() as fe:
        p = subprocess.Popen(cmd, cwd=cwd, stdin=subprocess.DEVNULL, stdout=fo, stderr=fe, env=env, **kw)
        t0, flag, last, checked = time.time(), "ok", time.time(), 0.0
        seen: dict[int, float] = {}     # the tree's processes while it runs: what is left at the end is killed
        alive_at: dict[int, float] = {}     # when each of them was last seen alive (not `last`: the stall clock)
        snap_at = t0 + 0.5
        try:
            import psutil
            root_t = psutil.Process(p.pid).create_time()
        except Exception:
            root_t = 0.0
        check_every = min(60.0, max(stall_s / 4, 1.0)) if stall_s else 0.0
        limit, cap, watch, note = timeout_s, timeout_s * (extend["factor"] if extend else 1.0), None, ""
        spared = False      # the tree outlived its limit because it was watched or extended

        def out_size() -> int:
            return os.fstat(fo.fileno()).st_size + os.fstat(fe.fileno()).st_size

        def keep_going(now: float) -> bool:
            """At or past the limit: True while the tree is being watched or was given more time."""
            nonlocal limit, watch, note, spared
            el = now - t0
            cpu = tree_cpu(p.pid) or {}
            if watch is None and el < cap:      # the deadline: a baseline, then watch
                watch = {"t": now, "prev": cpu, "gain": 0.0, "out": out_size()}
                spared = True
                return True
            grew = 0
            if watch is not None:
                watch["gain"] += sum(max(0.0, v - watch["prev"].get(k, 0.0)) for k, v in cpu.items())
                watch["prev"] = {**watch["prev"], **cpu}
                grew = out_size() - watch["out"]
            moving = watch is None or watch["gain"] >= extend["cpu"] or grew > 0
            if el >= cap:
                how = ("still progressing" if moving else
                       f"watched {now - watch['t']:.0f} s with no progress yet")
                note = (f"timeout at the cap: {extend['what']} {how} at {el:.0f} s of {cap:.0f} s "
                        f"({extend['factor']:g} x {timeout_s:.0f} s), killed")
                return False
            if moving:
                limit = min(el + extend["slice"], cap)
                say(f"timeout extended: {extend['what']} still progressing (cpu +{watch['gain']:.1f} s, output "
                    f"+{grew} B), now {limit:.0f} s of {cap:.0f}")
                watch = None
                return True
            if now - watch["t"] >= extend["idle"]:
                note = (f"timeout: {extend['what']} hung: no CPU or output for {now - watch['t']:.0f} s "
                        f"(cpu +{watch['gain']:.1f} s), killed at {el:.0f} s")
                return False
            return True

        while True:
            try:
                p.wait(timeout=max(min(2.0, snap_at - time.time()), 0.05))
                break
            except subprocess.TimeoutExpired:
                if time.time() >= snap_at:
                    tree_seen(p.pid, seen, alive_at)
                    snap_at = time.time() + (2.5 if time.time() - t0 < 3 else 15.0)
                now = time.time()
                if stall_s and progress and now - checked >= check_every:
                    checked = now
                    try:
                        last = max(last, float(progress() or 0.0))
                    except Exception:
                        last = now          # a broken probe never kills a session
                if now - t0 > limit and not (extend and keep_going(now)):
                    flag = "timeout"
                elif stall_s and progress and now - last > stall_s:
                    flag = "stalled"
                elif os.path.exists(STOP_NOW) or (abort is not None and abort.is_set()):
                    flag = "stopped"
                else:
                    continue
                kill_tree(p)
                break
        try:
            left = sweep_leftovers(p.pid, root_t, seen, alive_at, cwd)
        except Exception:      # best effort: never fails a run
            left = []
        if left:
            say(f"{os.path.basename(str(cmd[0]))} in {os.path.basename(os.path.normpath(cwd))} ended ({flag}); "
                f"killed what was left of its tree: {', '.join(left[:8])}{' ...' if len(left) > 8 else ''}")
        fo.seek(0)
        fe.seek(0)
        out, err = fo.read().decode("utf-8", "replace"), fe.read().decode("utf-8", "replace")
    over = time.time() - t0 - timeout_s
    if note:
        say(note)
        err += f"\n[run2] {note}\n"
    elif extend and flag == "ok" and spared:
        say(f"{extend['what']}: finished {over:.0f} s past its {timeout_s:.0f} s limit thanks to the extension "
            f"(rc {p.returncode})")
        if extend.get("record"):
            try:
                with open(os.path.join(STATE, "load_sensitive.jsonl"), "a", encoding="utf-8", newline="\n") as f:
                    f.write(json.dumps({"t": now_iso(), "where": extend["where"], "first": "timeout",
                                        "tests": extend["tests"], "extended_s": round(over, 1),
                                        "rc": p.returncode}) + "\n")
            except OSError:
                pass
    rc = p.returncode if flag == "ok" else (125 if flag == "stopped" else 124)
    return (rc if rc is not None else 1), out, err, flag


PROGRESS_SKIP = {".git", "node_modules", "__pycache__", ".pytest_cache"}


def newest_mtime(root: str, budget: int = 40000) -> float:
    """Newest file or folder change under `root` (skipping git internals and caches), at most `budget` entries."""
    best, seen, stack = 0.0, 0, [root]
    while stack and seen < budget:
        d = stack.pop()
        try:
            with os.scandir(d) as it:
                for e in it:
                    seen += 1
                    try:
                        if e.is_dir(follow_symlinks=False):
                            if e.name not in PROGRESS_SKIP:
                                stack.append(e.path)
                                best = max(best, e.stat(follow_symlinks=False).st_mtime)
                        else:
                            best = max(best, e.stat(follow_symlinks=False).st_mtime)
                    except OSError:
                        pass
        except OSError:
            pass
    return best


def claude_transcript(sid: str) -> str:
    """Claude Code's transcript of session `sid` (~/.claude/projects/<cwd slug>/<sid>.jsonl), or ""."""
    if not sid:
        return ""
    import glob
    hits = glob.glob(os.path.join(os.path.expanduser("~"), ".claude", "projects", "*", sid + ".jsonl"))
    return hits[0] if hits else ""


def claude_progress(sid: str, cwd: str, extra_dirs: list[str], busy_globs: list[str] | None = None):
    """Signs of life of a `claude -p` session: its transcript, files in its worktree, the output files of its
    background commands (%TEMP%/claude/*/<sid>/), any `progress_dirs`, and "now" while a `busy_globs` file exists."""
    import glob
    state = {"t": ""}

    def probe() -> float:
        if any(glob.glob(g) for g in (busy_globs or [])):
            return time.time()
        if not state["t"]:
            state["t"] = claude_transcript(sid)
        stamps = [newest_mtime(cwd)]
        if state["t"]:
            try:
                stamps.append(os.path.getmtime(state["t"]))
            except OSError:
                pass
        for d in glob.glob(os.path.join(tempfile.gettempdir(), "claude", "*", sid)):
            stamps.append(newest_mtime(d, 5000))
        for d in extra_dirs:
            if d and os.path.isdir(d):
                stamps.append(newest_mtime(d, 20000))
        return max(stamps)
    return probe


def transcript_reply(sid: str, max_msgs: int = 60) -> str:
    """The text the agent wrote in session `sid` (its last `max_msgs` replies), read from the transcript. A result
    block given before a background command woke the session again is found here, not in the final reply."""
    path = claude_transcript(sid)
    if not path:
        return ""
    texts: list[str] = []
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            for line in f:
                if '"assistant"' not in line:
                    continue
                try:
                    rec = json.loads(line)
                except ValueError:
                    continue
                if rec.get("type") != "assistant":
                    continue
                for c in (rec.get("message") or {}).get("content") or []:
                    if isinstance(c, dict) and c.get("type") == "text" and c.get("text"):
                        texts.append(c["text"])
    except OSError:
        return ""
    return "\n".join(texts[-max_msgs:])


def git_out(cwd: str, *args: str) -> tuple[int, str]:
    p = subprocess.run(["git", *args], cwd=cwd, stdin=subprocess.DEVNULL, capture_output=True, text=True,
                       encoding="utf-8", errors="replace", timeout=300)
    return p.returncode, (p.stdout + p.stderr).strip()


def compute_env(settings: dict) -> dict:
    omp = str(settings["omp_threads"])
    env = dict(os.environ, PYTHONUTF8="1", PYTHONDONTWRITEBYTECODE="1", OMP_NUM_THREADS=omp,
               OPENBLAS_NUM_THREADS=omp, MKL_NUM_THREADS=omp, NUMEXPR_NUM_THREADS=omp)
    if float(settings.get("merge_quick_budget_s") or 0) > 0 and os.path.isfile(SLOW_EXTRA):
        env["PX2_SLOW_EXTRA"] = SLOW_EXTRA
    # The run's own test runs: never the agents' terse output, and the nightly-only tests only in the nightly step,
    # which asks for them (settings "_run_nightly", set by bg_full_step's night run alone; tests/conftest: PX2_RUN_NIGHTLY=1).
    env.pop("PX2_TEST_TERSE", None)
    env.pop("PX2_RUN_NIGHTLY", None)
    env.pop("PX2_BROWSER_PRIORITY", None)
    for key, name in (("suite_browser_shards", "PX2_BROWSER_SLOTS"), ("suite_toy_jobs", "PX2_TOY_BAKE_JOBS")):
        env.pop(name, None)
        if int(settings.get(key) or 0) > 1:     # browsers at once (browser_lock.py), toy packs at once (toy_bake.py)
            env[name] = str(int(settings[key]))
    if settings.get("_run_nightly"):
        env["PX2_RUN_NIGHTLY"] = "1"
    if settings.get("_browser_priority"):     # the merge train's runs go first at the browser lock (browser_lock.py)
        env["PX2_BROWSER_PRIORITY"] = "1"
    env.update(settings.get("session_env") or {})       # set by run2 for one task (lane_settings), never in QUEUE.json
    return env


def shared_build_cache(settings: dict, env: dict) -> dict:
    """With `targeted_shared_builds` and the post-merge pre-warm on (merge_prewarm_on), an unsharded pytest run
    (a task's targeted tests, their retry alone, an unsharded merge suite) reads and fills run2_state/twin_build_cache,
    the folder the pre-warm fills and the sharded merge suite already reads, instead of its worktree's own
    scratch/twin_cache (often cold in wt2/merge). A branch that leaves build.py's key unchanged then finds main's
    builds warm. Safe with readers at once: the key hashes the twin's code and inputs; build.py writes through a
    per-process temp file and os.replace, and a claim file makes one process compute a key while the others wait.
    Off by default: with PX2_TWIN_CACHE_DIR set, two timing asserts (tests/test_golden.py, tests/test_twin_api.py)
    are skipped, as they already are in the merge suite."""
    if settings.get("targeted_shared_builds") and merge_prewarm_on(settings):
        bdir = os.path.join(STATE, "twin_build_cache")
        os.makedirs(bdir, exist_ok=True)
        env["PX2_TWIN_CACHE_DIR"] = bdir
    return env


def nap(seconds: float) -> bool:
    """Sleep in 1 s slices. False as soon as a stop is asked."""
    end = time.time() + seconds
    while time.time() < end:
        if os.path.exists(STOP) or os.path.exists(STOP_NOW):
            return False
        time.sleep(min(1.0, max(0.0, end - time.time())))
    return True


# ---------------------------------------------------------------- state, inbox, lock
def ensure_dirs() -> None:
    for d in (STATE, os.path.join(STATE, "logs"), INBOX, os.path.join(INBOX, "applied"), WT_DIR):
        os.makedirs(d, exist_ok=True)


def state_path() -> str:
    return os.path.join(STATE, "state.json")


def read_state() -> dict:
    if os.path.exists(state_path()):
        with open(state_path(), encoding="utf-8") as f:
            return json.load(f)
    return {"merges_since_full": 0, "green_sha": "", "tasks": {}}


def blank_task(t: dict) -> dict:
    return {"status": "todo", "branch": f"run2/{t['id']}", "audits": 0, "audited": False, "attempts": 0,
            "pre_audit_fails": 0, "conflicts": 0, "merge_fails": 0, "merge_tries": 0, "retry_after": 0, "rework_notes": "",
            "prior_audit": "", "decision_card": None, "base_commit": "", "before_tip": "", "park_from": "",
            "summary": "", "audit_text": "", "audit_verdict": "", "cad_backup": "", "held": False, "hold_note": "",
            "hand_note": "", "hand_wt": "", "hand_since": "", "continues": 0, "last_session": "", "updated": now_iso()}


def with_tasks(st: dict, tasks: list[dict]) -> dict:
    for t in tasks:
        cur = st.setdefault("tasks", {}).setdefault(t["id"], blank_task(t))
        for k, v in blank_task(t).items():
            cur.setdefault(k, v)
    return st


def save_state_unlocked(st: dict) -> None:
    tmp = state_path() + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        json.dump(st, f, indent=2)
    for i in range(20):         # Windows: a `status` reading the file at this instant makes replace fail; wait and retry
        try:
            os.replace(tmp, state_path())
            return
        except PermissionError:
            time.sleep(0.1)
    os.replace(tmp, state_path())


def update_task(st: dict, tid: str, **fields) -> None:
    """Every status or hold change is one log line ("ID: old -> new"), so each wait in a task's life has a name (the
    12-21 audit could not tell what half of each task's wall time was spent on). A task that turns done is no longer
    held: a hold left over (land.py killed before its release, HSS-FATIGUE 12-20) no longer shows for hours."""
    with STATE_LOCK:
        cur = st["tasks"][tid]
        if fields.get("status") == "done":
            fields.setdefault("held", False)
            fields.setdefault("hold_note", "")
        old = (cur.get("status"), bool(cur.get("held")))
        cur.update(fields, updated=now_iso())
        save_state_unlocked(st)
        new = (cur.get("status"), bool(cur.get("held")))
    if new != old:
        say(f"{tid}: {old[0]}{' (held)' if old[1] else ''} -> {new[0]}{' (held)' if new[1] else ''}")


TEST_OUTPUT_RX = re.compile(r"^(?:FAILED|ERROR) \S|^Full output: |^E  +\S|\b\d+ (?:passed|failed|errors?)\b|"
                            r"parallel shards|^\[run2\] timeout|^(?:light|affected) merge of ", re.M)
TEST_SUMMARY_RX = re.compile(r"^((?:full suite|affected suite|light merge of|affected merge of)\b.*)$", re.M)


def test_card(tid: str, question: str, detail: str, options: list[str] | None, park_from: str) -> dict:
    """A card for a park caused by tests (12-17: the raw 900-character tail was unreadable): the failing test ids
    (pytest's FAILED / ERROR lines), a one-line cause when one is known, the run's summary line, and the path of the
    whole output in "log". The raw output stays out of the recommendation."""
    m = re.search(r"^Full output: (.+)$", detail, re.M)
    log, full = (m.group(1).strip() if m else ""), detail
    if log and os.path.isfile(log):
        try:
            with open(log, encoding="utf-8", errors="replace") as f:
                full = f.read() + "\n" + detail
        except OSError:
            pass
    else:
        try:
            log = os.path.join(STATE, "logs", f"card_{tid}_{time.strftime('%Y%m%d_%H%M%S')}.txt")
            with open(log, "w", encoding="utf-8", newline="\n") as f:
                f.write(detail)
        except OSError:
            log = "(could not be written)"
    ids: list[str] = []
    for nid in re.findall(r"^(?:FAILED|ERROR) (\S+)", full, re.M):
        if nid not in ids:
            ids.append(nid)
    note = re.search(r"^\[run2\] (.+)$", full, re.M)
    err = re.search(r"^E +(\S.*)$", full, re.M)
    why = re.search(r"^(?:FAILED|ERROR) \S+ - (.+)$", full, re.M)
    cause = (note.group(1) if note else err.group(1) if err else why.group(1) if why else
             "timed out" if re.search(r"\btime(?:d)? ?out\b", detail) else "")
    if detail.startswith("(Failed twice"):
        cause = "failed twice, the second time run alone" + (f": {cause}" if cause else "")
    runs = [x[:300] for x in TEST_SUMMARY_RX.findall(detail)][-2:]
    rec = (f"Failing tests ({len(ids)}): {', '.join(ids[:8])}{' ...' if len(ids) > 8 else ''}." if ids
           else "No failing test named in the output.")
    rec += (f" Cause: {cause[:240]}." if cause else "") + (f" Run: {' | '.join(runs)}" if runs else "")
    unblock = "unblock (send back to merge)" if park_from == "merge_queue" else "unblock (another builder attempt)"
    return {"question": question, "options": options or [unblock, "rework", "done as is"],
            "recommendation": rec[:900], "failing_tests": ids[:40], "cause": cause[:300], "log": log}


def park(st: dict, tid: str, question: str, detail: str = "", options: list[str] | None = None,
         card: dict | None = None, park_from: str = "") -> None:
    if card is None and TEST_OUTPUT_RX.search(detail or ""):
        card = test_card(tid, question, detail, options, park_from or st["tasks"][tid]["status"])
    card = card or {"question": question, "options": options or [], "recommendation": detail[-900:]}
    card = {k: v for k, v in card.items() if k not in ESCALATION_KEYS}     # the coordinator's until it escalates it
    cur_status = st["tasks"][tid]["status"]
    update_task(st, tid, status="needs_human", decision_card=card, park_from=park_from or cur_status)
    # no notification here: Gabriel is told when the coordinator escalates the card (`escalate`)


def for_gabriel(ts: dict) -> bool:
    """A parked task whose card the coordinator has escalated to Gabriel."""
    return ts.get("status") == "needs_human" and (ts.get("decision_card") or {}).get("for") == "gabriel"


def stop_line_note(task: dict) -> str:
    """The builder prompt's lines for a task with a stop line (QUEUE.json `stop_above_u`), else ""."""
    if task.get("stop_above_u") is None:
        return ""
    u = task["stop_above_u"]
    return (f"\n**Stop line: u {u:g}.** Add `\"worst_u\": <number>` to this block: the highest utilisation you report "
            f"anywhere in this task, the top of a range when you give one (1.02 for \"0.85-1.02\"), singular spots "
            f"included. Above {u:g}, or without `worst_u`, the run does not send the task to audit: it parks it for the "
            "coordinator, so put the card's `\"picture\"` (docs/cards/...) next to `worst_u` and say in the summary "
            "which row it is and why.\n")


def stop_line_breach(task: dict, res: dict) -> str:
    """Why a task with a stop line (`stop_above_u`) must park instead of going to audit, or "" when it may go on.
    Pilot 12-21: TENSIONER-RESOLVE's spec said park above u 0.85; it ended ready with a row at 0.85-1.02."""
    lim = task.get("stop_above_u")
    if lim is None:
        return ""
    raw = res.get("worst_u")
    try:
        u = float(raw)
    except (TypeError, ValueError):
        return f"its result block has no number in worst_u ({raw!r}), and the task stops above u {lim:g}"
    return f"it reports worst u {u:g}, above the task's stop line u {lim:g}" if u > float(lim) else ""


def card_picture(card: dict, wt: str, tid: str, src: dict | None = None) -> dict:
    """A builder's question to Gabriel comes with one picture (Gabriel 12-17), `docs/cards/<ID>_<short>.png` committed on
    its branch, or says why not in "picture_missing". The PNG is copied to run2_state/cards/ and "picture" becomes that
    copy's path, so it can still be opened after the worktree moves on to another task. `src` holds the builder's
    fields when they are not in the card (`not_needed`). Cards made by the orchestrator itself never come here."""
    card, src = dict(card), src if src is not None else card
    pic = str(src.get("picture") or "").strip().replace("\\", "/")
    why = str(src.get("picture_missing") or "").strip()
    card.pop("picture", None)
    card.pop("picture_missing", None)
    path = os.path.join(wt, *pic.split("/")) if pic else ""
    if not pic:
        card["picture_missing"] = why or "the builder gave no picture and no reason"
    elif not re.fullmatch(r"docs/cards/[A-Za-z0-9][A-Za-z0-9_.-]*\.png", pic, re.I):
        card["picture_missing"] = f"picture refused: {pic[:200]} is not docs/cards/<ID>_<short>.png"
    elif not os.path.isfile(path) or os.path.getsize(path) > 8 << 20:
        card["picture_missing"] = f"picture {pic} not found in the worktree (or over 8 MB)"
    else:
        name = os.path.basename(pic)
        name = name if name.upper().startswith(tid.upper() + "_") else f"{tid}_{name}"
        os.makedirs(os.path.join(STATE, "cards"), exist_ok=True)
        dest = os.path.join(STATE, "cards", name)
        shutil.copyfile(path, dest)
        card["picture"] = dest
    return card


def try_lock():
    """Exclusive OS lock held by the one live `run`. Returns the open file, or None when a run is alive."""
    f = open(os.path.join(STATE, "run.lock"), "a+")
    try:
        if os.name == "nt":
            import msvcrt
            f.seek(0)
            msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl
            fcntl.flock(f.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        return f
    except OSError:
        f.close()
        return None


def post_cmd(kind: str, tid: str, note: str = "", **extra: str) -> None:
    name = f"{dt.datetime.now().strftime('%Y%m%d_%H%M%S_%f')}_{kind}_{tid}.json"
    tmp = os.path.join(INBOX, name + ".tmp")     # written whole, then renamed: the run never reads half a file
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        json.dump(dict({"cmd": kind, "task": tid, "note": note, "t": now_iso()}, **extra), f)
    os.replace(tmp, os.path.join(INBOX, name))


def pending_inbox() -> list[str]:
    try:
        return sorted(n for n in os.listdir(INBOX) if n.endswith(".json"))
    except OSError:
        return []


INBOX_MAX_AGE_S = 24 * 3600
EARLY_HOLD_MAX_AGE_S = 7 * 24 * 3600     # a hold for a task that never came (a typing error) is not kept for ever


def drop_order(path: str, name: str, why: str) -> str:
    os.makedirs(os.path.join(INBOX, "dropped"), exist_ok=True)
    try:
        os.replace(path, os.path.join(INBOX, "dropped", name))
    except OSError:
        return ""
    append_line("inbox_dropped.log", f"{now_iso()} {name}: {why}")
    return f"dropped: {name} ({why})"


def apply_inbox(st: dict, known: set | None = None, loaded_ts: float = 0.0) -> list[str]:
    """Apply the orders typed on the command line. Only the process that holds the run lock calls this.
    An order for a task this run does not know yet (added to QUEUE.json since) waits for the reload that brings it;
    an order for a running task waits until its session ends (hold / release apply at once: they touch no session).
    A waiting order is dropped (moved to inbox/dropped, logged) after 24 h, or when its task is still not in the queue
    read after the order was given (`known`: the queue's ids, `loaded_ts`: when that queue was read)."""
    seen = []
    for name in pending_inbox():
        path = os.path.join(INBOX, name)
        try:
            with open(path, encoding="utf-8") as f:
                c = json.load(f)
            given = os.path.getmtime(path)
        except (OSError, ValueError):
            continue
        if not isinstance(c, dict):
            seen.append(drop_order(path, name, "not an order"))
            continue
        cur = st["tasks"].get(c.get("task"))
        early = c.get("cmd") in IMMEDIATE and c.get("task") not in (known if known is not None else st["tasks"])
        if early:       # a hold (or its release) given before the task is in the queue: kept until it arrives
            if time.time() - given > EARLY_HOLD_MAX_AGE_S:
                seen.append(drop_order(path, name, "its task did not arrive within 7 days"))
            continue
        if known is not None and c.get("task") not in known and given < loaded_ts:
            seen.append(drop_order(path, name, f"task {c.get('task')} is not in QUEUE.json"))
            continue
        if cur is None or (cur["status"] in RUNNING and c.get("cmd") not in IMMEDIATE):
            if time.time() - given > INBOX_MAX_AGE_S:
                seen.append(drop_order(path, name, "waited more than 24 h"))
            continue
        tid, cmd, note = c["task"], c.get("cmd", ""), str(c.get("note") or "")
        if cmd == "done":
            update_task(st, tid, status="done", decision_card=None, park_from="")
        elif cmd == "submit":
            base = cur["base_commit"] or git_out(MAIN, "merge-base", "main", cur["branch"])[1]
            update_task(st, tid, status="needs_audit", audited=False, base_commit=base, decision_card=None,
                        park_from="", audits=min(cur["audits"], 1), pre_audit_fails=0, conflicts=0, merge_fails=0, merge_tries=0)
        elif cmd == "unblock":
            if cur.get("audited"):
                nxt = "merge_queue"
            elif cur.get("park_from") == "needs_audit":
                nxt = "needs_audit"
            elif cur.get("prior_audit") or cur["attempts"]:
                nxt = "rework"
            else:
                nxt = "todo"
            note = (cur.get("rework_notes", "") + "\nGabriel decision: " + note).strip()[-3000:]
            update_task(st, tid, status=nxt, rework_notes=note, decision_card=None, park_from="", pre_audit_fails=0,
                        conflicts=0, merge_fails=0, merge_tries=0, retry_after=0, audits=min(cur["audits"], 1))
        elif cmd == "reopen":
            nxt = "rework" if cur["attempts"] else "todo"
            note = (cur.get("rework_notes", "") + "\nReopened by Gabriel: " + note).strip()[-3000:]
            update_task(st, tid, status=nxt, audited=False, audits=0, pre_audit_fails=0, conflicts=0,
                        merge_fails=0, merge_tries=0, retry_after=0, decision_card=None, park_from="",
                        audit_text="", audit_verdict="", rework_notes=note)
        elif cmd == "hold":
            update_task(st, tid, held=True, hold_note=note or "held", held_at=now_iso())
        elif cmd == "release":
            update_task(st, tid, held=False, hold_note="")
        elif cmd == "escalate":
            if cur["status"] != "needs_human":
                seen.append(drop_order(path, name, f"{tid} is {cur['status']}, not parked: nothing to escalate"))
                continue
            card = dict(cur.get("decision_card") or {}, **{"for": "gabriel", "escalated_at": now_iso()})
            card["gabriel_question"] = note or str(card.get("question") or tid)
            update_task(st, tid, decision_card=card)
            notify_user(f"PX2: {tid} needs you", card["gabriel_question"])
        elif cmd == "hand" and cur["status"] != "done":
            update_task(st, tid, status=HAND, hand_note=note or "by hand", decision_card=None, park_from="",
                        hand_wt=str(c.get("wt") or os.path.join(WT_DIR, f"hand_{tid}")), hand_since=now_iso())
        seen.append(f"applied: {cmd} {tid}")
        os.replace(path, os.path.join(INBOX, "applied", name))
    return [x for x in seen if x]


# ---------------------------------------------------------------- small outputs
def append_line(name: str, line: str) -> None:
    with STATE_LOCK:
        with open(os.path.join(STATE, name), "a", encoding="utf-8", newline="\n") as f:
            f.write(line + "\n")


def notify_user(title: str, body: str) -> None:
    if os.name != "nt" or os.environ.get("PX2_NO_NOTIFY"):
        return
    try:
        import winsound
        winsound.Beep(880, 350)
    except Exception:
        pass
    msg, t = body.replace("'", "''")[:220], title.replace("'", "''")[:60]
    ps = ("Add-Type -AssemblyName System.Windows.Forms; $n = New-Object System.Windows.Forms.NotifyIcon; "
          "$n.Icon = [System.Drawing.SystemIcons]::Information; "
          f"$n.Visible = $true; $n.ShowBalloonTip(8000, '{t}', '{msg}', 'Info'); Start-Sleep -Seconds 2; $n.Dispose()")
    try:
        subprocess.Popen(["powershell", "-NoProfile", "-Command", ps], stdin=subprocess.DEVNULL,
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except Exception:
        pass


def parse_block(text: str, tag: str) -> dict:
    m = re.findall(rf"```{re.escape(tag)}\s*(.*?)```", text or "", flags=re.S)
    if not m:
        return {}
    try:
        d = json.loads(m[-1].strip())
        return d if isinstance(d, dict) else {}
    except json.JSONDecodeError:
        return {}


def parse_claude_json(raw: str) -> tuple[dict, str]:
    try:
        data = json.loads(raw)
    except json.JSONDecodeError:
        return {}, raw
    if isinstance(data, list):
        res = [x for x in data if isinstance(x, dict) and x.get("type") == "result"]
        data = res[-1] if res else (data[-1] if data else {})
    if not isinstance(data, dict):
        return {}, ""
    return data, str(data.get("result") or data.get("text") or "")


# ---------------------------------------------------------------- sessions and tests
def pick_model(settings: dict, task: dict, role: str, first: bool) -> str:
    """A task may name a cheaper model for its first build ("model") or first audit ("audit_model"). Anything
    after a failure (a rework, a second audit round) runs on the default model: cheap first, never cheap twice."""
    key = "model" if role == "builder" else "audit_model"
    return (task.get(key) if first else "") or settings.get("model") or ""


def is_rate_limit(text: str) -> bool:
    low = (text or "").lower()
    return any(k in low for k in ("usage limit", "rate limit", "hit your limit", "limit reached", "429", "overloaded_error",
                                  "resource_exhausted", "resource exhausted", "quota"))


def invoke_claude(settings: dict, role: str, tid: str, prompt: str, cwd: str, timeout_s: int,
                  model: str = "", needs_sw: bool = False, resume: str = "", stall_s: float = 0,
                  info: dict | None = None, effort: str = "") -> tuple[int, dict, str, str]:
    exe = settings.get("claude_exe") or "claude"
    if isinstance(exe, str):
        found = machine.find_claude(exe)
        if not found:
            return 127, {}, "claude executable not found", "ok"
        exe = [found]
    # A session id chosen here, not by claude: a killed session prints nothing, and the run still needs its
    # transcript (signs of life, a result block given earlier) and must be able to resume it for a handover.
    sid = resume or str(uuid.uuid4())
    if info is not None:
        info["session_id"] = sid
    stamp = dt.datetime.now().strftime("%Y%m%d_%H%M%S")
    if len(prompt) > 24000:
        pfile = os.path.join(STATE, "logs", f"{stamp}_{tid}_{role}_prompt.md")
        with open(pfile, "w", encoding="utf-8", newline="\n") as pf:
            pf.write(prompt)
        p_arg = f"Read and follow every instruction in {pfile}"
    else:
        p_arg = prompt
    cmd = list(exe) + ["-p", p_arg] + list(settings.get("claude_args", []))
    cmd += ["--resume", sid] if resume else ["--session-id", sid]
    model = model or settings.get("model") or ""
    if model:
        cmd += ["--model", model]
    if effort:      # a task's own effort level (QUEUE "effort"), after claude_args so it wins over their --effort
        cmd += ["--effort", effort]
    cad_dir = settings.get("cad_dir") or ""
    if needs_sw and cad_dir and os.path.isdir(cad_dir):
        cmd += ["--add-dir", cad_dir]
    hk = (info or {}).get("hook") or {}
    if settings.get("worker_hooks") and hk:
        cmd += ["--settings", worker_settings_file(settings)]
    if (settings.get("session_env") or {}).get("WINDER_SW_READ_ONLY") == "1" and settings.get("local_sw_mcp"):
        cmd += ["--disallowed-tools", str(settings["local_sw_mcp"])]      # Winder's read lane: never this PC's SolidWorks
    logf = os.path.join(STATE, "logs", f"{stamp}_{tid}_{role}{'_resume' if resume else ''}.json")
    t0 = time.time()
    # Gabriel 12-05: no agent session goes past ~400k context; compact as if the window were 400k.
    env = dict(compute_env(settings), CLAUDE_CODE_AUTO_COMPACT_WINDOW=str(settings.get("compact_window") or 400000))
    if settings.get("prompt_cache_ttl"):     # builders wait on tests longer than 5 min: keep the 1 h cache explicit
        env["CLAUDE_CODE_PROMPT_CACHE_TTL"] = str(settings["prompt_cache_ttl"])
    env["PX2_TEST_TERSE"] = "1"                 # short pytest output in worker sessions (tests' conftest plugin)
    if needs_sw:
        env["SWMCP_SESSION_TAG"] = tid          # the SolidWorks MCP's call log names the task
        for k, v in {"SWMCP_DEFAULT_WAIT_S": "290", "MCP_TOOL_TIMEOUT": "300000",      # the MCP's waits, its scratch:
                     "SWMCP_SCRATCH_DIR": os.path.join(ROOT, "cad_scratch")}.items():   # the environment's own first,
            env.setdefault(k, v)
        env.update({k: str(v) for k, v in (settings.get("sw_mcp_env") or {}).items()})  # QUEUE.json sw_mcp_env last
        os.makedirs(env["SWMCP_SCRATCH_DIR"], exist_ok=True)
    if settings.get("worker_hooks") and hk:
        env.update(hook_env(settings, hk, sid, time.time() + timeout_s))
    tpath = claude_transcript(sid) if resume else ""
    t_off = os.path.getsize(tpath) if tpath and os.path.isfile(tpath) else 0      # a resume: count only its own part
    test_before = float(hook_tally(sid).get("test_s") or 0)
    probe = (claude_progress(sid, cwd, list(settings.get("progress_dirs") or []), list(settings.get("busy_globs") or []))
             if stall_s else None)
    rc, out, err, flag = run_proc(cmd, cwd, timeout_s, env, progress=probe, stall_s=stall_s)
    with open(logf, "w", encoding="utf-8", newline="\n") as f:
        f.write(out if out.strip() else json.dumps({"rc": rc, "flag": flag, "session_id": sid, "stderr": err[-4000:]}))
    meta, text = parse_claude_json(out)
    meta["session_id"] = sid
    append_line("metrics.jsonl", json.dumps(metrics_row(meta, role, tid, model, sid, resume, t0, rc, flag, t_off,
                                                        test_before, (info or {}).get("purpose", ""))))
    return rc, meta, (text or err), flag


def metrics_row(meta: dict, role: str, tid: str, model: str, sid: str, resume: str, t0: float, rc: int, flag: str,
                t_off: int, test_before: float, purpose: str) -> dict:
    """One metrics.jsonl row with whole-session numbers: tokens from `modelUsage` (all models, the whole run of the
    process; `usage` is only the last API call), else summed from the transcript (a killed session prints nothing);
    "turns" = API replies in the transcript (num_turns counts only the last process turn: "turns_cli"); test_s =
    pytest seconds the budget hook timed in this process."""
    mu = meta.get("modelUsage") if isinstance(meta.get("modelUsage"), dict) else {}
    tot = lambda k: sum(int((v or {}).get(k) or 0) for v in mu.values() if isinstance(v, dict))
    ts_ = transcript_stats(claude_transcript(sid), t_off) if claude_transcript(sid) else {}
    u = meta.get("usage") or {}
    if mu:
        tok = {"in": tot("inputTokens"), "out": tot("outputTokens"), "cache_r": tot("cacheReadInputTokens"),
               "cache_w": tot("cacheCreationInputTokens")}
    elif ts_:
        tok = {k: ts_.get(k, 0) for k in ("in", "out", "cache_r", "cache_w")}
    else:
        tok = {"in": u.get("input_tokens") or 0, "out": u.get("output_tokens") or 0,
               "cache_r": u.get("cache_read_input_tokens") or 0, "cache_w": u.get("cache_creation_input_tokens") or 0}
    sa = meta.get("subagent_stats") if isinstance(meta.get("subagent_stats"), dict) else {}
    return {
        "t": now_iso(), "role": role + ("+resume" if resume else ""), "task": tid, "model": model, "session": sid,
        "purpose": purpose, "wall_s": round(time.time() - t0, 1),
        "api_s": round((meta.get("duration_api_ms") or 0) / 1000.0, 1),
        "cost_usd": round(float(meta.get("total_cost_usd") or 0.0), 4),
        "turns": ts_.get("turns") or meta.get("num_turns") or 0, "turns_cli": meta.get("num_turns") or 0,
        "tool_calls": ts_.get("tool_calls", 0), "subagents": int(sa.get("spawned") or 0),
        "tok_in": tok["in"], "tok_cache_r": tok["cache_r"], "tok_cache_w": tok["cache_w"], "tok_out": tok["out"],
        "test_s": round(max(float(hook_tally(sid).get("test_s") or 0) - test_before, 0.0), 1),
        "denials": len(meta.get("permission_denials") or []), "rc": rc, "flag": flag, "is_error": bool(meta.get("is_error"))}


# ---------------------------------------------------------------- Antigravity backend (run2/AGY_PORT.md)
# A worker is a Gemini conversation in the Antigravity language server (the desktop app must be running). Start:
# `agentapi new-conversation` (returns at once with a conversation id). Progress: ConversationService/GetConversation
# over the server's local HTTP+JSON API (runState RUNNING / IDLE). Answer: the result file the preamble asks for,
# else the agent's last reply read from conversations/<id>.db. Stop: LanguageServerService/CancelCascadeInvocation.
AGY_STEP_WAITING, AGY_STEP_TOOL, AGY_STEP_REPLY = 9, 132, 15     # observed in conversations/<id>.db (AGY_PORT.md)


def agy_home(settings: dict) -> str:
    return settings.get("agy_home") or os.path.join(os.path.expanduser("~"), ".gemini", "antigravity")


def agy_rpc(addr: str, token: str, method: str, body: dict, timeout: float = 20) -> dict:
    req = urllib.request.Request(f"http://{addr}/{method}", data=json.dumps(body).encode("utf-8"), method="POST",
                                 headers={"Content-Type": "application/json", "Connect-Protocol-Version": "1",
                                          "x-antigravity-csrf-token": token})
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))      # 127.0.0.1: never through a proxy
    with opener.open(req, timeout=timeout) as r:
        raw = r.read()
    return json.loads(raw.decode("utf-8") or "{}") if raw else {}


def agy_daemon(settings: dict) -> tuple[str, str]:
    """(address, csrf token) of the running language server: the newest daemon/hub_*.json that answers, else the
    ANTIGRAVITY_LS_ADDRESS / ANTIGRAVITY_CSRF_TOKEN of the environment. ("", "") when none answers."""
    d = os.path.join(agy_home(settings), "daemon")
    hubs = []
    if os.path.isdir(d):
        hubs = sorted((os.path.join(d, f) for f in os.listdir(d) if f.startswith("hub_") and f.endswith(".json")),
                      key=os.path.getmtime, reverse=True)
    cands = []
    for h in hubs[:8]:
        try:
            j = json.load(open(h, encoding="utf-8"))
            cands.append((f"127.0.0.1:{int(j['httpPort'])}", str(j["csrfToken"])))
        except (OSError, ValueError, KeyError, TypeError):
            continue
    if os.environ.get("ANTIGRAVITY_LS_ADDRESS") and os.environ.get("ANTIGRAVITY_CSRF_TOKEN"):
        cands.append((os.environ["ANTIGRAVITY_LS_ADDRESS"], os.environ["ANTIGRAVITY_CSRF_TOKEN"]))
    for addr, tok in cands:
        try:
            agy_rpc(addr, tok, "product.v1.ConversationService/ListConversations", {"pageSize": 1}, timeout=5)
            return addr, tok
        except Exception:
            continue
    return "", ""


def pb_fields(b: bytes, path: str = "", depth: int = 0) -> list[tuple[str, object]]:
    """Every field of a protobuf message without its schema: [(path such as '/20/1', int or str)]. A length-delimited
    field is read as a sub-message when it parses as one, else as UTF-8 text (bytes that are neither are skipped)."""
    out: list[tuple[str, object]] = []
    i, n = 0, len(b)

    def varint(j: int) -> tuple[int, int]:
        r = sh = 0
        while True:
            c = b[j]
            j += 1
            r |= (c & 0x7F) << sh
            sh += 7
            if c < 0x80:
                return r, j
    while i < n:
        key, i = varint(i)
        f, wt = key >> 3, key & 7
        if f == 0:
            raise ValueError("field 0")
        p = f"{path}/{f}"
        if wt == 0:
            v, i = varint(i)
            out.append((p, v))
        elif wt == 1:
            i += 8
        elif wt == 5:
            i += 4
        elif wt == 2:
            ln, i = varint(i)
            if i + ln > n:
                raise ValueError("length")
            sub = b[i:i + ln]
            i += ln
            try:
                if depth >= 14 or ln < 2:
                    raise ValueError("leaf")
                out.extend(pb_fields(sub, p, depth + 1))
            except (ValueError, IndexError):
                try:
                    out.append((p, sub.decode("utf-8")))
                except UnicodeDecodeError:
                    pass
        else:
            raise ValueError("wire type")
    if i != n:
        raise ValueError("overrun")
    return out


def pb_get(fields: list[tuple[str, object]], path: str) -> list:
    return [v for p, v in fields if p == path]


def agy_read(settings: dict, cid: str) -> dict:
    """What the conversation's database shows: steps [{idx, type, status, tool, args, text}], error strings, token
    sums. Read-only; {} when the file is missing or busy (the next poll reads it again)."""
    db = os.path.join(agy_home(settings), "conversations", f"{cid}.db")
    if not os.path.exists(db):
        return {}
    out: dict = {"steps": [], "errors": [], "tok_in": 0, "tok_out": 0, "tok_cache_r": 0}
    try:
        con = sqlite3.connect("file:" + db.replace("\\", "/") + "?mode=ro", uri=True, timeout=5)
        try:
            for idx, typ, status, payload, err in con.execute(
                    "select idx, step_type, status, step_payload, error_details from steps order by idx"):
                try:
                    f = pb_fields(payload or b"")
                except (ValueError, IndexError):
                    f = []
                tool = (pb_get(f, "/5/4/2") or [""])[0]
                text = (pb_get(f, "/20/1") or [""])[0] if typ == AGY_STEP_REPLY else ""
                out["steps"].append({"idx": idx, "type": typ, "status": status, "tool": str(tool),
                                     "args": str((pb_get(f, "/5/4/3") or [""])[0])[:300], "text": str(text),
                                     "why": str((pb_get(f, "/5/34/5") or [""])[0])[:200]})
                if err:
                    try:
                        es = [str(v) for _, v in pb_fields(err) if isinstance(v, str) and len(v) > 3]
                    except (ValueError, IndexError):
                        es = [err.decode("utf-8", "replace")]
                    out["errors"].append(f"step {idx}: " + " | ".join(es)[:1500])
            for (data,) in con.execute("select data from gen_metadata order by idx"):
                try:
                    f = pb_fields(data or b"")
                except (ValueError, IndexError):
                    continue
                for key, path in (("tok_in", "/1/4/2"), ("tok_out", "/1/4/3"), ("tok_cache_r", "/1/4/5")):
                    out[key] += sum(v for v in pb_get(f, path) if isinstance(v, int))
        finally:
            con.close()
    except sqlite3.Error:
        return {}
    return out


def agy_model(settings: dict, model: str) -> str:
    m = settings.get("agy_models") or {}
    return m.get(model) or m.get("default") or "flash"


def agy_preamble(settings: dict, cwd: str, resf: str, tag: str) -> str:
    lines = [
        "# Rules for this Antigravity worker session (run2 orchestrator; they come before the task below)",
        "- You are a headless worker. No human watches this conversation: nobody will answer a question or approve "
        "anything. Never ask, never wait for a confirmation; decide as the task's rules say and carry on.",
        f"- Your working directory for the whole task is `{cwd}` (a git worktree, Windows, PowerShell). Begin every "
        f"shell command with `Set-Location '{cwd}';` or use absolute paths. \"Your current directory\" below means it.",
        "- Project rules: read `CLAUDE.md` in that folder before anything else. It was written for Claude workers and "
        "applies to you in full; skip only what names tools you do not have (SendMessage, ListAgents, subagents, MCP).",
    ]
    if settings.get("agy_shell_only", True):
        lines.append(
            "- That folder is outside your Antigravity workspace, so your file tools (view_file, read_file, write_file, "
            "replace_file_content, multi_replace_file_content, list_dir, grep_search, find_by_name) would hang forever "
            "waiting for an approval nobody will give. Do every read, search and edit with run_command and "
            "BypassSandbox set to true: `Get-Content -Raw -Encoding utf8`, `git grep`, `git diff`, and small Python "
            f"scripts run with `{settings.get('python') or 'python'}` for edits (write files as UTF-8 with LF line "
            "endings: open(path, 'w', encoding='utf-8', newline='\\n')). Never write outside the worktree except the "
            "result file below.")
    lines.append(
        "- Keep each shell command short and plain: one or two actions, no `||`, no long `;` chains, no pipes into "
        "formatting cmdlets. A command Antigravity's safety check cannot judge waits for a human approval, and here "
        "that means it is cancelled after two minutes. Put anything longer in a small Python script and run that.")
    lines += [
        f"- Last step, mandatory: write your final answer, including the fenced ```{tag}``` JSON block the task asks "
        f"for, to the result file below (UTF-8; a short Python script is the safest way), then end your turn with "
        f"the same block in your reply. Without that file the orchestrator records the session as having no result.",
        f"RESULT_FILE: {resf}",
    ]
    return "\n".join(lines) + "\n\n---\n\n"


def agy_cancel(addr: str, token: str, cid: str) -> None:
    try:
        agy_rpc(addr, token, "exa.language_server_pb.LanguageServerService/CancelCascadeInvocation",
                {"cascadeId": cid, "killBackgroundTasks": True}, timeout=20)
    except Exception:
        pass


def agy_state(addr: str, token: str, cid: str) -> str:
    c = agy_rpc(addr, token, "product.v1.ConversationService/GetConversation", {"conversationId": cid})
    return str((c.get("state") or {}).get("runState") or "")


def invoke_agy(settings: dict, role: str, tid: str, prompt: str, cwd: str, timeout_s: int,
               model: str = "", needs_sw: bool = False, tag: str = "run2_result") -> tuple[int, dict, str, str]:
    """Same contract as invoke_claude: (rc, meta, text, flag), flag in ok / timeout / stopped."""
    stamp = dt.datetime.now().strftime("%Y%m%d_%H%M%S")
    adir = os.path.join(STATE, "agy")
    os.makedirs(adir, exist_ok=True)
    resf = os.path.join(adir, f"{stamp}_{tid}_{role}_result.md")
    logf = os.path.join(STATE, "logs", f"{stamp}_{tid}_{role}.json")
    alias = agy_model(settings, model or settings.get("model") or "")
    t0 = time.time()
    rec: dict = {"backend": "antigravity", "model": alias, "result_file": resf, "nudges": 0}

    def finish(rc: int, meta: dict, text: str, flag: str) -> tuple[int, dict, str, str]:
        rec.update(rc=rc, flag=flag, wall_s=round(time.time() - t0, 1), text_tail=(text or "")[-4000:])
        with open(logf, "w", encoding="utf-8", newline="\n") as f:
            f.write(json.dumps(rec, indent=1))
        append_line("metrics.jsonl", json.dumps({
            "t": now_iso(), "role": role, "task": tid, "model": "agy:" + alias, "wall_s": rec["wall_s"], "api_s": 0.0,
            "cost_usd": 0.0, "turns": meta.get("num_turns") or 0, "tok_cache_r": meta.get("tok_cache_r") or 0,
            "tok_out": meta.get("tok_out") or 0, "denials": 0, "rc": rc, "flag": flag, "is_error": bool(meta.get("is_error"))}))
        return rc, meta, text, flag

    addr, token = agy_daemon(settings)
    if not addr:
        return finish(127, {"is_error": True}, "antigravity: no language server answers (is the Antigravity app running?)", "ok")
    exe = settings.get("agy_exe") or ["agentapi"]
    exe = [exe] if isinstance(exe, str) else list(exe)
    env = dict(compute_env(settings), ANTIGRAVITY_LS_ADDRESS=addr, ANTIGRAVITY_CSRF_TOKEN=token)
    if settings.get("agy_project_id"):
        env["ANTIGRAVITY_PROJECT_ID"] = str(settings["agy_project_id"])
    body = prompt
    if len(prompt) > 20000:          # the whole command line must stay under Windows' 32k characters
        pfile = os.path.join(STATE, "logs", f"{stamp}_{tid}_{role}_prompt.md")
        with open(pfile, "w", encoding="utf-8", newline="\n") as pf:
            pf.write(prompt)
        body = f"Read and follow every instruction in {pfile} (read it whole: Get-Content -Raw -Encoding utf8)."
    full = agy_preamble(settings, cwd, resf, tag) + body
    rc, out, err, flag = run_proc(exe + ["new-conversation", f"--model={alias}", f"--title=run2 {tid} {role}", full],
                                  cwd, 120, env)
    try:
        cid = json.loads(out)["response"]["newConversation"]["conversationId"]
    except (ValueError, KeyError, TypeError):
        return finish(rc or 1, {"is_error": True}, f"antigravity: new-conversation failed (rc={rc}): {(out + err)[-1500:]}", flag)
    rec["conversation_id"] = cid
    say(f"{tid} {role}: antigravity conversation {cid} ({alias})")
    poll = max(float(settings.get("agy_poll_s") or 10), 0.2)
    seen_running, t_sent, rpc_fail, waits, flag, blocked = False, time.time(), 0, {}, "ok", ""
    idle_since, idle_steps = None, -1
    while True:
        if time.time() - t0 > timeout_s:
            flag = "timeout"
            break
        if os.path.exists(STOP_NOW):
            flag = "stopped"
            break
        try:
            state = agy_state(addr, token, cid)
            rpc_fail = 0
        except Exception as e:
            rpc_fail += 1
            if rpc_fail >= int(settings.get("agy_rpc_fail_max") or 30):
                return finish(1, {"is_error": True, "conversation_id": cid}, f"antigravity: language server lost: {e}", "ok")
            state = ""
        info = agy_read(settings, cid)
        if state == "RUN_STATE_RUNNING":
            seen_running, idle_since = True, None
        elif state == "RUN_STATE_IDLE" and os.path.exists(resf):
            break
        elif state == "RUN_STATE_IDLE" and (seen_running or time.time() - t_sent > float(settings.get("agy_idle_grace_s") or 90)):
            # An idle turn without the result file is not the end yet: a turn also goes idle while it waits for a
            # background command (e2e 12-06: "Waiting for the pytest run (task-29)"), and the command's completion
            # starts a new turn. Done when it stays idle, with no new step, for agy_idle_settle_s.
            n_steps = len(info.get("steps", []))
            if idle_since is None or n_steps != idle_steps:
                idle_since, idle_steps = time.time(), n_steps
            elif time.time() - idle_since >= float(settings.get("agy_idle_settle_s") or 0):
                break
        for s in info.get("steps", []):
            if s["status"] == AGY_STEP_WAITING:
                waits.setdefault(s["idx"], (time.time(), s["tool"], s["args"], s.get("why", "")))
        stuck = [v for k, v in waits.items() if time.time() - v[0] > float(settings.get("agy_approval_wait_s") or 120)]
        if stuck:
            blocked = f"{stuck[0][1]} {stuck[0][2]}"
            agy_cancel(addr, token, cid)
            if rec["nudges"] >= int(settings.get("agy_max_nudges") or 0):
                flag = "blocked"
                break
            rec["nudges"] += 1
            rec.setdefault("approvals", []).append(f"{blocked[:300]} -- {stuck[0][3]}")
            say(f"{tid} {role}: antigravity tool call waits for an approval ({blocked[:120]}); cancelled, nudge {rec['nudges']}")
            if stuck[0][1] == "run_command":
                how = ("Antigravity's safety check could not judge that command, so it waited for a human. Split it into "
                       "short plain commands, one action each (no `||`, no long `;` chains, no pipes into formatting "
                       "cmdlets); for anything longer write a small Python script and run it")
            else:
                how = ("Redo that step with run_command and BypassSandbox set to true (Get-Content, git grep, a Python "
                       "script for edits), never with the file tools")
            msg = (f"Your tool call `{blocked[:200]}` was waiting for a human approval that will never come, so it was "
                   f"cancelled. {how}. Then carry on with the task from where you were.")
            time.sleep(3)
            run_proc(exe + ["send-message", cid, msg], cwd, 120, env)
            seen_running, t_sent, waits, idle_since = False, time.time(), {}, None
        end = time.time() + poll
        while time.time() < end and not os.path.exists(STOP_NOW):
            time.sleep(min(1.0, max(0.0, end - time.time())))
    if flag != "ok":
        agy_cancel(addr, token, cid)
    info = agy_read(settings, cid)
    steps = info.get("steps", [])
    replies = [s["text"] for s in steps if s["type"] == AGY_STEP_REPLY and s["text"]]
    filetext = ""
    if os.path.exists(resf):
        try:
            filetext = open(resf, encoding="utf-8-sig", errors="replace").read()
        except OSError:
            filetext = ""
    text = "\n\n".join(x for x in ((replies[-1] if replies else ""), filetext) if x)
    if filetext and not parse_block(text, tag):         # a bare JSON object in the file: fence it
        try:
            if isinstance(json.loads(filetext), dict):
                text += f"\n```{tag}\n{filetext.strip()}\n```"
        except ValueError:
            pass
    meta = {"conversation_id": cid, "num_turns": len(replies), "tok_in": info.get("tok_in", 0),
            "tok_out": info.get("tok_out", 0), "tok_cache_r": info.get("tok_cache_r", 0), "total_cost_usd": 0.0}
    rec.update(steps=len(steps), errors=info.get("errors", [])[-5:], blocked=blocked)
    if flag == "blocked":
        meta["is_error"] = True
        return finish(1, meta, f"antigravity: blocked waiting for a human approval on {blocked}\n{text}"[-3000:], "ok")
    if flag == "ok" and not text and info.get("errors"):
        meta["is_error"] = True
        return finish(1, meta, "antigravity error: " + " || ".join(info["errors"][-3:]), "ok")
    return finish(0 if flag == "ok" else (124 if flag == "timeout" else 125), meta, text, flag)


AGY_CLI_PREAMBLE = (
    "# Rules for this headless worker session (run2 orchestrator; they come before the task below)\n"
    "- No human watches this session: nobody will answer a question or approve anything. Never ask, never wait for a "
    "confirmation; decide as the task's rules say and carry on. A tool call that needs an approval is refused and "
    "ENDS your session at once, with the work unfinished: never set BypassSandbox, and keep each shell command short "
    "and plain (one or two actions; put anything longer in a small Python script and run it).\n"
    "- The task's git worktree is `{cwd}` (Windows, PowerShell); \"your current directory\" below means it. Your "
    "shell may start elsewhere: begin every command with `Set-Location '{cwd}';` or use absolute paths. Commands "
    "run in a sandbox that reaches the worktree, its git folder, the project's Python and a temp folder: that is "
    "all the task needs.\n"
    "- Read `CLAUDE.md` in the worktree before anything else: it was written for Claude workers and applies to you in "
    "full; skip only what names tools you do not have (SendMessage, ListAgents, subagents, MCP servers).\n"
    "- Write files as UTF-8 with LF line endings. End your final reply with the fenced JSON block the task asks for.\n"
    "\n---\n\n")


def agy_cli_dirs(settings: dict, cwd: str, tmp: str, needs_sw: bool = False) -> list[str]:
    """Folders the agent's sandboxed shell must reach besides the worktree: the venv and its base Python, the git
    folder shared by the worktrees (commits), a private temp folder, any `agy_cli_add_dirs`, and the CAD folder for a
    needs_sw task only (as `--add-dir` for claude). The worktree goes last."""
    out = [os.path.expandvars(d) for d in settings.get("agy_cli_add_dirs") or []]
    if needs_sw and settings.get("cad_dir"):
        out.append(settings["cad_dir"])
    py = settings.get("python") or ""
    if py and os.path.isfile(py):
        venv = os.path.dirname(os.path.dirname(py))
        out.append(venv)
        try:
            for line in open(os.path.join(venv, "pyvenv.cfg"), encoding="utf-8"):
                k, _, v = line.partition("=")
                if k.strip() == "home" and v.strip():
                    out.append(v.strip())
        except OSError:
            pass
    rc, gd = git_out(cwd, "rev-parse", "--path-format=absolute", "--git-common-dir")
    if rc == 0 and gd:
        out.append(os.path.normpath(gd.splitlines()[-1]))
    out += [tmp, cwd]
    seen, res = set(), []
    for d in out:
        k = os.path.normcase(os.path.normpath(d))
        if d and k not in seen and os.path.isdir(d):
            seen.add(k)
            res.append(os.path.normpath(d))
    return res


def invoke_agy_cli(settings: dict, role: str, tid: str, prompt: str, cwd: str, timeout_s: int,
                   model: str = "", needs_sw: bool = False) -> tuple[int, dict, str, str]:
    """`agy -p <prompt> --output-format json` in the worktree: same contract as invoke_claude."""
    exe = settings.get("agy_cli_exe") or "agy"
    if isinstance(exe, str):
        found = shutil.which(os.path.expandvars(exe))
        if not found:
            return 127, {}, f"agy executable not found ({exe})", "ok"
        exe = [found]
    stamp = dt.datetime.now().strftime("%Y%m%d_%H%M%S")
    body = prompt
    if len(prompt) > 20000:
        pfile = os.path.join(STATE, "logs", f"{stamp}_{tid}_{role}_prompt.md")
        with open(pfile, "w", encoding="utf-8", newline="\n") as pf:
            pf.write(prompt)
        body = f"Read and follow every instruction in {pfile}"
    m = settings.get("agy_cli_models") or {}
    alias = m.get(model or settings.get("model") or "") or m.get("default") or ""
    tmp = os.path.join(STATE, "agy_tmp", f"{tid}_{role}")
    os.makedirs(tmp, exist_ok=True)
    cmd = list(exe) + ["-p", AGY_CLI_PREAMBLE.replace("{cwd}", cwd) + body] + list(settings.get("agy_cli_args", []))
    if alias:
        cmd += ["--model", alias]
    for d in agy_cli_dirs(settings, cwd, tmp, needs_sw):
        cmd += ["--add-dir", d]
    sws = settings.get("agy_cli_sw_settings") or ""
    if needs_sw and sws:
        cmd += ["--settings", sws if isinstance(sws, str) else json.dumps(sws)]
    logf = os.path.join(STATE, "logs", f"{stamp}_{tid}_{role}.json")
    t0 = time.time()
    rc, out, err, flag = run_proc(cmd, cwd, timeout_s, dict(compute_env(settings), TMP=tmp, TEMP=tmp))
    with open(logf, "w", encoding="utf-8", newline="\n") as f:
        f.write(out if out.strip() else json.dumps({"rc": rc, "flag": flag, "stderr": err[-4000:]}))
    try:
        data = json.loads(out)
        data = data if isinstance(data, dict) else {}
    except ValueError:
        data = {}
    ok = str(data.get("status") or "") == "SUCCESS"
    text = str(data.get("response") or "") if ok else (str(data.get("error") or "") + "\n" + err).strip()
    u = data.get("usage") or {}
    denied = [str(d.get("action") or d) if isinstance(d, dict) else str(d) for d in (data.get("denied_actions") or [])]
    meta = {"is_error": bool(data) and not ok, "num_turns": data.get("num_turns") or 0, "total_cost_usd": 0.0,
            "conversation_id": data.get("conversation_id") or "", "usage": u, "permission_denials": denied}
    if denied:      # a refused approval ends the agy turn: say so, the rework or the coordinator needs it
        text += "\n\n[agy] the session ended on refused tool calls: " + ", ".join(denied)
    append_line("metrics.jsonl", json.dumps({
        "t": now_iso(), "role": role, "task": tid, "model": "agy:" + alias, "wall_s": round(time.time() - t0, 1),
        "api_s": round(float(data.get("duration_seconds") or 0.0), 1), "cost_usd": 0.0, "turns": meta["num_turns"],
        "tok_cache_r": u.get("cache_read_tokens") or 0, "tok_out": u.get("output_tokens") or 0, "denials": len(denied),
        "rc": rc, "flag": flag, "is_error": meta["is_error"]}))
    if flag == "ok" and rc == 0 and not data:
        meta["is_error"] = True
        text = f"agy printed no JSON: {(out + err)[-1500:]}"
    return rc, meta, (text or err), flag


def invoke_agent(settings: dict, role: str, tid: str, prompt: str, cwd: str, timeout_s: int,
                 model: str = "", needs_sw: bool = False, tag: str = "run2_result", resume: str = "",
                 stall_s: float = 0, info: dict | None = None, effort: str = "") -> tuple[int, dict, str, str]:
    backend = settings.get("agent_backend") or "claude"
    if backend == "antigravity":
        return invoke_agy(settings, role, tid, prompt, cwd, timeout_s, model, needs_sw=needs_sw, tag=tag)
    if backend == "agy":
        return invoke_agy_cli(settings, role, tid, prompt, cwd, timeout_s, model, needs_sw=needs_sw)
    return invoke_claude(settings, role, tid, prompt, cwd, timeout_s, model, needs_sw=needs_sw, resume=resume,
                         stall_s=stall_s, info=info, effort=effort)


def session(settings: dict, role: str, tid: str, prompt: str, cwd: str, timeout_s: int, tag: str,
            model: str = "", needs_sw: bool = False, resume: str = "", stall_s: float = 0,
            info: dict | None = None, effort: str = "", max_tries: int = -1) -> tuple[str, dict, str]:
    """One piece of agent work. A session that dies (usage limit, crash, network) is not a verdict: it is retried
    with a growing wait, and never counted as a failed build or a failed audit. Returns (kind, block, text) with
    kind in ok / timeout / stalled / stopped / infra. `info["session_id"]` names the last Claude session.
    A result block missing from the final reply is looked for in the session's transcript: an agent that gave its
    block and was then woken by a background command (or killed while waiting on one) has still answered."""
    global RATE_LIMIT_UNTIL
    info = info if info is not None else {}
    tries, noblock, rl_tries, rl_start = 0, 0, 0, None
    while True:
        with RATE_LIMIT_LOCK:
            wait_rl = RATE_LIMIT_UNTIL - time.time()
        if wait_rl > 0:
            say(f"{tid} {role}: waiting {int(wait_rl)} s for shared rate-limit cooldown")
            if not nap(wait_rl):
                return "stopped", {}, ""
        rc, meta, text, flag = invoke_agent(settings, role, tid, prompt, cwd, timeout_s, model, needs_sw=needs_sw, tag=tag,
                                            resume=resume, stall_s=stall_s, info=info, effort=effort)
        blk = parse_block(text, tag)
        if not blk and info.get("session_id") and flag != "stopped":
            blk = parse_block(transcript_reply(info["session_id"]), tag)
        if flag != "ok":
            return flag, blk, text
        if rc == 0 and not meta.get("is_error"):
            if blk:
                return "ok", blk, text
            noblock += 1
            if role == "builder":
                return "ok", {"status": "missing_block", "summary": "(no result block)"}, text
            if noblock > 1:
                return "infra", {}, text or "auditor gave no verdict block twice"
            w = min(settings["infra_retry_wait_s"], 1800)
            say(f"{tid} {role}: no verdict block; retry in {int(w)} s")
        elif is_rate_limit(text):
            if rl_start is None:
                rl_start = time.time()
            if time.time() - rl_start >= settings["rate_limit_max_wait_s"]:
                return "infra", {}, text
            w = min(settings["infra_retry_wait_s"] * 2 ** min(rl_tries, 4), 900)
            rl_tries += 1
            with RATE_LIMIT_LOCK:
                RATE_LIMIT_UNTIL = max(RATE_LIMIT_UNTIL, time.time() + w)
            say(f"{tid} {role}: rate/usage limit hit; shared cooldown {int(w)} s (elapsed {int(time.time() - rl_start)}/{settings['rate_limit_max_wait_s']} s)")
        else:
            tries += 1
            if tries > (settings["infra_retries"] if max_tries < 0 else max_tries):     # max_tries 0: a resume tried once
                return "infra", {}, text
            w = min(settings["infra_retry_wait_s"] * 2 ** max(tries - 1, 0), 1800)
            say(f"{tid} {role}: session failed (rc={rc}); retry {tries}/{settings['infra_retries']} in {int(w)} s: {text.strip()[-160:]!r}")
        if not nap(w):
            return "stopped", {}, text


BROWSER_FLAKE_MARKERS = ("did not run", "viewer failed to load", "TimeoutExpired", "timed out")


def pattern_list(val: object) -> list[str]:
    return [val] if isinstance(val, str) and val.strip() else [p for p in (val or []) if isinstance(p, str) and p.strip()]


def matches_any(patterns: list[str], path: str) -> bool:
    norm = path.replace("\\", "/")
    return any(glob_regex(p).match(norm) for p in patterns)


def can_run_targeted_parallel(settings: dict, tlist: list[str]) -> bool:
    """Allow small non-browser targeted test runs to bypass TEST_LOCK when enough commit memory is free."""
    if not settings.get("targeted_allow_parallel"):
        return False
    max_files = int(settings.get("targeted_parallel_max_files") or 5)
    if not tlist or len(tlist) > max_files:
        return False
    bpats = pattern_list(settings.get("browser_test_paths"))
    for f in tlist:
        norm = f.replace("\\", "/")
        if not norm.endswith(".py") or (bpats and matches_any(bpats, norm)):
            return False
    mem = free_memory_gb()
    if mem is not None and mem[1] < float(settings.get("targeted_parallel_commit_gb") or 5.0):
        return False
    return True


class _Wanted:
    """Take a test lock, counted in TEST_WANT while waiting for it (the background full suite looks at that).
    lock=None: the caller already holds TEST_LOCK (the background full suite itself)."""

    def __init__(self, lock):
        self.lock = lock

    def __enter__(self):
        if self.lock is None:
            return self
        main_lock = self.lock is TEST_LOCK
        with TEST_WANT_LOCK:
            TEST_WANT[0] += 1
            TEST_LOCK_WANT[0] += main_lock
        try:
            self.lock.acquire()
        finally:
            with TEST_WANT_LOCK:
                TEST_WANT[0] -= 1
                TEST_LOCK_WANT[0] -= main_lock
        return self

    def __exit__(self, *exc):
        if self.lock is not None:
            self.lock.release()
        return False


def _failed_tests_tail(text: str) -> str:
    """The last 1500 characters of a failed targeted run, with its assertion lines in front and the full output in a
    file (12-13: a test_perf failure's number was lost because the harness prints a long report after it)."""
    asserts = "\n".join(ln[:300] for ln in text.splitlines() if re.match(r"E  +\S", ln))[:1500]
    path = ""
    try:
        path = os.path.join(STATE, "logs", f"tests_failed_{time.strftime('%Y%m%d_%H%M%S')}.txt")
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
    except OSError:
        path = "(could not be written)"
    return f"Full output: {path}\n{asserts}\n...\n{text[-1500:]}"


def run_tests(settings: dict, cwd: str, tests: str | None, timeout_s: int,
              failed_files: list[str] | None = None, only_files: list[str] | None = None,
              exclude_pats: list[str] | None = None, marker: str = "", lock_held: bool = False,
              abort: threading.Event | None = None, low_priority: bool = False) -> tuple[str, float, str]:
    """`marker` is a pytest -m expression (the merge train's quick runs); pytest's "nothing selected" is a pass.
    `abort` (an event) stops the run like STOP_NOW ("stopped"); `low_priority` runs it at BELOW_NORMAL (both: the
    background suite).
    tests=None runs the full suite (or `only_files` / minus `exclude_pats`). Returns (pass / fail / timeout / stopped,
    seconds, tail of the output). `failed_files`, when given, receives the test files with a failing test (sharded
    suite only: it is what the merge train reruns to find which task broke the suite)."""
    tlist = tests.split() if tests else []
    if tests is not None and only_files is None and not tlist:
        return "pass", 0.0, "no targeted tests"
    if only_files is not None and not only_files:
        return "pass", 0.0, "no affected tests"
    t0 = time.time()
    use_targeted_lock = (tests is not None and only_files is None and not exclude_pats
                         and can_run_targeted_parallel(settings, tlist))
    lock = None if lock_held else (TARGETED_LOCK if use_targeted_lock else TEST_LOCK)
    with _Wanted(lock):
        t1 = time.time()
        sharded = (int(settings.get("suite_shards") or 1) > 1 or int(settings.get("suite_shards_max") or 0) > 1
                   or only_files is not None or bool(exclude_pats) or bool(marker))
        if tests is None and sharded:
            done = run_suite_sharded(settings, cwd, timeout_s, failed_files,
                                     only_files=only_files, exclude_pats=exclude_pats, marker=marker,
                                     abort=abort, low_priority=low_priority)
            if done is not None:
                return done[0], round(time.time() - t0, 1), done[1]
        cmd_files = only_files if only_files is not None else tlist
        mk = ["-m", marker] if marker else []
        what = (f"targeted tests in {os.path.basename(os.path.normpath(cwd))}" if only_files is None and tests
                else f"test run in {os.path.basename(os.path.normpath(cwd))}")
        rc, out, err, flag = run_proc([settings["python"], "-m", "pytest", "-q", *mk, *cmd_files], cwd,
                                      max(t1 + timeout_s - time.time(), 1), shared_build_cache(settings, compute_env(settings)),
                                      extend=progress_watch(settings, what, cwd, cmd_files),
                                      low_priority=low_priority, abort=abort)
    res = flag if flag != "ok" else ("pass" if rc == 0 or (marker and rc == 5) else "fail")
    qerr = pytest_queue_error(rc, out + err) if res == "fail" and only_files is None else ""
    if qerr:        # a path not in the tree, no test collected: the queue's error, a second run cannot fix it
        return "queue_error", round(time.time() - t0, 1), qerr
    return res, round(time.time() - t0, 1), (out + err)[-1500:] if res == "pass" else _failed_tests_tail(out + err)


def run_targeted(settings: dict, cwd: str, tests: str, timeout_s: int, marker: str = "") -> tuple[str, float, str]:
    """A task's targeted tests. With `targeted_retry_alone`, a failure or a timeout is not believed at once: the
    failing tests are run again holding both test locks (no merge suite, no background chunk, no other targeted run),
    and only a second failure counts. A pass on the second run is logged (run2_state/load_sensitive.jsonl)."""
    res, secs, tail = run_tests(settings, cwd, tests, timeout_s, marker=marker)
    if res not in ("fail", "timeout") or not settings.get("targeted_retry_alone"):
        return res, secs, tail
    ids: list[str] = []
    if res == "fail":
        text = tail
        m = re.match(r"Full output: (.+)", tail)
        if m and os.path.isfile(m.group(1).strip()):
            try:
                with open(m.group(1).strip(), encoding="utf-8", errors="replace") as f:
                    text = f.read()
            except OSError:
                pass
        for nid in re.findall(r"^(?:FAILED|ERROR) (\S+)", text, re.M):
            if nid not in ids and os.path.isfile(os.path.join(cwd, *nid.split("::", 1)[0].split("/"))):
                ids.append(nid)
    again = ids[:40] or tests.split()
    t0 = time.time()
    with _Wanted(TEST_LOCK):
        with TARGETED_LOCK:
            rc, out, err, flag = run_proc([settings["python"], "-m", "pytest", "-q", "-p", "no:cacheprovider",
                                           *(["-m", marker] if marker else []), *again],
                                          cwd, timeout_s, shared_build_cache(settings, compute_env(settings)), extend=progress_watch(
                                              settings, f"targeted retry alone in {os.path.basename(os.path.normpath(cwd))}",
                                              cwd, again))
    res2 = flag if flag != "ok" else ("pass" if rc == 0 or (marker and rc == 5) else "fail")
    secs = round(secs + time.time() - t0, 1)
    where = os.path.basename(cwd)
    if res2 == "pass":
        say(f"targeted tests in {where}: {res} with the PC busy, pass when run alone ({', '.join(again[:4])}"
            f"{' ...' if len(again) > 4 else ''}): load-sensitive, not sent back")
        try:
            with open(os.path.join(STATE, "load_sensitive.jsonl"), "a", encoding="utf-8", newline="\n") as f:
                f.write(json.dumps({"t": now_iso(), "where": where, "first": res, "tests": again}) + "\n")
        except OSError:
            pass
        return "pass", secs, (out + err)[-1500:]
    if res2 == "stopped":
        return res2, secs, tail
    return res2, secs, "(Failed twice: with the PC busy, then run alone with nothing else testing.)\n" + (
        _failed_tests_tail(out + err) if res2 == "fail" else tail)


def slow_list_ids(path: str) -> set[str]:
    """Node ids or file paths of a slow list (tests/slow_tests.txt format: one per line, # starts a comment)."""
    try:
        with open(path, encoding="utf-8") as fh:
            return {r.replace("\\", "/") for r in (ln.split("#", 1)[0].strip() for ln in fh) if r}
    except OSError:
        return set()


def run_kind(settings: dict, marker: str) -> str:
    """What a sharded run with this pytest marker measured: "quick" (merge_quick_marker, slow tests left out), "full"
    (every test, or all but the nightly ones: the background cycle) or "part" (only the slow or the nightly tests: a
    file's seconds there say nothing about the whole file)."""
    quick, night = str(settings.get("merge_quick_marker") or ""), str(settings.get("nightly_marker") or "")
    if not marker or (night and marker == f"not {night}"):
        return "full"
    if (night and marker == night) or (quick and marker.startswith(f"not ({quick})")):
        return "part"
    return "quick"


def note_test_times(per: dict[str, float], kind: str, own: dict[str, float] | None = None, files: dict[str, float] | None = None) -> None:
    """Per-test seconds of one sharded run into run2_state/test_durations.json. Of each test: "q" (a quick run) or "f"
    (any other) is all of its JUnit time, which holds the set-up of the file's shared fixtures when it ran first there;
    "qo" / "fo" is its own time without that (`own`, from the root conftest.py). Of each file (key: its path), "qs" /
    "fs" is what the file took beyond its tests' own times: the shared set-up, whichever test paid it; "cold" is its last
    20 such set-ups, the longest of them the one with nothing cached (cold_setup). Best effort."""
    if not per:
        return
    with TEST_TIMES_LOCK:
        try:
            with open(TEST_TIMES, encoding="utf-8") as f:
                data = json.load(f)
        except (OSError, ValueError):
            data = {}
        k = "q" if kind == "quick" else "f"

        def put(key: str, name: str, secs: float) -> None:
            if not isinstance(data.get(key), dict):
                data[key] = {}
            data[key][name] = round(secs, 2)
        base: dict[str, float] = {}
        seed = {f: [cold_setup(f, data, [n for n in data if n.startswith(f + "::")])] for f in {n.split("::", 1)[0] for n in per}}
        for nid, secs in per.items():
            put(nid, k, secs)
            if nid in (own or {}):
                put(nid, k + "o", own[nid])
                f = nid.split("::", 1)[0]
                base[f] = base.get(f, 0.0) + own_seconds(data[nid])
        for f, s in base.items():
            if f in (files or {}):
                row, took = data.get(f) if isinstance(data.get(f), dict) else {}, max(files[f] - s, 0.0)
                past = row.get("cold") or seed[f]
                put(f, k + "s", took)
                data[f]["cold"] = [round(x, 2) for x in [*past, took][-20:]]
        try:
            tmp = TEST_TIMES + ".tmp"
            with open(tmp, "w", encoding="utf-8", newline="\n") as f:
                json.dump(dict(sorted(data.items())), f, indent=0)
                f.write("\n")
            os.replace(tmp, TEST_TIMES)
        except OSError:
            pass


def own_seconds(row: dict) -> float:
    """A test's own seconds: the smallest of its latest measurements. A shared fixture or a build that
    the test's own code makes is booked on the test that ran first, and that is another one in a run with another choice
    of tests. A solve taken from the suite's shared nodes (node_cache.py) makes a test look faster than it is alone
    (test_golden.py); what it costs a quick run is then in the file's set-up (file_setup)."""
    got = [float(row[k]) for k in ("qo", "fo", "q", "f") if isinstance(row.get(k), (int, float))]
    return min(got) if got else 0.0


def file_setup(f: str, data: dict, names: list[str], listed: set[str]) -> float:
    """Seconds a quick run spends on file `f` beyond the own times of its tests, however many of them run. From the
    file's own row; for times older than that row, the excess on its tests that quick runs still took, or, when all of
    them were listed, what the whole file took beyond them."""
    row = data.get(f) if isinstance(data.get(f), dict) else {}
    for k in ("qs", "fs"):
        if isinstance(row.get(k), (int, float)):
            return float(row[k])
    ran = [n for n in names if n not in listed and f not in listed]
    if ran:
        return sum(max(float(data[n].get("q") or 0) - own_seconds(data[n]), 0.0) for n in ran)
    return max(load_suite_times().get(f, 0.0) - sum(own_seconds(data[n]) for n in names), 0.0)


def not_timed(row) -> bool:
    """A test that no run but quick ones measured: its time may be another test's set-up."""
    return not isinstance(row, dict) or not ("fo" in row or "f" in row)


def cold_setup(f: str, data: dict, names: list[str]) -> float:
    """The longest set-up measured for file `f`: with nothing cached, as in a merge that changes what a build reads. For
    times older than the file's own row, the most that one of its tests `names` took beyond its own time."""
    row = data.get(f) if isinstance(data.get(f), dict) else {}
    old = [max(float(data[n].get(k) or 0) - own_seconds(data[n]), 0.0) for n in names for k in ("q", "f")]
    return max(row.get("cold") or old or [0.0])


def measure_here(settings: dict) -> set[str]:
    """Test files a full pass (not a merge's own slow tests) keeps on this PC, so that the extra slow list is judged on own times: those with a
    listed test never timed here without its file's shared set-up. Winder and GitHub report files, not tests, so a file
    that always goes there would keep its old times, right or wrong, for good. About `slow_measure_here_s` serial
    seconds of files at a time, those with no full-run time at all first; 0 = off."""
    room = float(settings.get("slow_measure_here_s") or 0)
    if room <= 0 or float(settings.get("merge_quick_budget_s") or 0) <= 0:
        return set()
    with TEST_TIMES_LOCK:
        try:
            with open(TEST_TIMES, encoding="utf-8") as fh:
                data = json.load(fh)
        except (OSError, ValueError):
            return set()
    todo: dict[str, bool] = {}
    for nid in slow_list_ids(SLOW_EXTRA):
        f = nid.split("::", 1)[0]
        whole, mine = data.get(f), [nid] if nid != f else [n for n in data if n.startswith(f + "::")]
        never = any(not_timed(data.get(n)) for n in mine)
        if never or not (isinstance(whole, dict) and "fs" in whole):
            todo[f] = todo.get(f, False) or never
    times, out = load_suite_times(), set()
    for f in sorted(todo, key=lambda f: (not todo[f], times.get(f, 60.0), f)):
        if out and times.get(f, 60.0) > room:
            break
        out.add(f)
        room -= times.get(f, 60.0)
    return out


def refresh_slow_extra(settings: dict, force: bool = False) -> str:
    """Rewrite run2_state/slow_tests_auto.txt so the quick runs stay near `merge_quick_budget_s` measured serial
    seconds: of the tests not in tests/slow_tests.txt, the slowest by their own time (own_seconds) are listed until the
    rest fits, never one under `slow_min_test_s`. What a file's shared set-up takes (file_setup) counts for the budget
    as long as one of its tests runs, and never for a test. A file that is out of the quick runs as a whole comes back
    only when its longest measured set-up (cold_setup) fits what the other files leave of the budget; until then it is
    listed by its path. A listed test never timed outside quick runs stays listed. Returns a line for the log when the
    list changed, else ''. Recomputed from the times and the last list each time; delete the file to start over."""
    budget = float(settings.get("merge_quick_budget_s") or 0)
    if budget <= 0:
        return ""
    try:
        if not force and time.time() - os.path.getmtime(SLOW_EXTRA) < float(settings.get("slow_refresh_s") or 1800):
            return ""
    except OSError:
        pass
    with TEST_TIMES_LOCK:
        try:
            with open(TEST_TIMES, encoding="utf-8") as f:
                data = json.load(f)
        except (OSError, ValueError):
            return ""
    base = slow_list_ids(os.path.join(MAIN, "tests", "slow_tests.txt"))
    keep = {str(x).replace("\\", "/") for x in (settings.get("slow_never") or [])}      # always in the quick runs
    rows, names, old = [], {}, slow_list_ids(SLOW_EXTRA)
    for nid, row in data.items():
        f = nid.split("::", 1)[0]
        if (not isinstance(row, dict) or f == nid or nid in base or f in base or nid in keep or f in keep
                or not os.path.isfile(os.path.join(MAIN, *f.split("/")))):
            continue
        rows.append((own_seconds(row), nid))
        names.setdefault(f, []).append(nid)
    setup = {f: file_setup(f, data, ns, old) for f, ns in names.items()}
    runs = {f: len(ns) for f, ns in names.items()}
    total, floor = sum(own for own, _ in rows) + sum(setup.values()), float(settings.get("slow_min_test_s") or 15)
    wait = {nid for own, nid in rows if nid in old and own >= floor and not_timed(data[nid])}

    def choose(files: set[str]) -> tuple[list[tuple[str, float]], float]:
        """The tests of `files` to list, and the seconds of the rest."""
        mine = [(own, nid) for own, nid in rows if nid.split("::", 1)[0] in files]
        todo, out = {f: runs[f] for f in files}, []
        rest = sum(own for own, _ in mine) + sum(setup[f] for f in files)
        for own, nid in sorted(mine, key=lambda r: (r[1] in wait, r), reverse=True):
            if own < floor or (rest <= budget and nid not in wait):
                break
            out.append((nid, own))
            f = nid.split("::", 1)[0]
            todo[f] -= 1
            rest -= own + (0.0 if todo[f] else setup[f])
        return out, rest
    cold = {f: cold_setup(f, data, ns) for f, ns in names.items()}
    away = sorted((f for f, ns in names.items() if f in old or all(n in old for n in ns)), key=lambda f: (cold[f], f))
    here = set(names) - set(away)
    picked, left = choose(here)
    whole = []
    for f in away:
        if cold[f] > max(budget - left, 0.0):
            whole.append((f, cold[f]))
            continue
        here.add(f)
        picked, left = choose(here)
    try:
        tmp = SLOW_EXTRA + ".tmp"
        with open(tmp, "w", encoding="utf-8", newline="\n") as fh:
            fh.write("# Extra slow tests, picked by run2.py from run2_state/test_durations.json (merge_quick_budget_s).\n"
                     "# Skipped by the merge train's quick runs like tests/slow_tests.txt; run by the background full\n"
                     "# suite and by a task's own targeted tests. Rewritten by the run: edit tests/slow_tests.txt instead.\n"
                     f"# Measured quick run {total:.0f} s serial before, about {left:.0f} s with this list ({now_iso()}).\n")
            for nid, secs in picked:
                fh.write(f"{nid}  # {secs:.0f} s\n")
            for f, secs in whole:
                fh.write(f"{f}  # the whole file: its set-up took up to {secs:.0f} s\n")
        os.replace(tmp, SLOW_EXTRA)
    except OSError:
        return ""
    new = {nid for nid, _ in picked} | {f for f, _ in whole}
    if new == old:
        return ""

    def tests(ids: set[str]) -> set[str]:
        return {n for i in ids for n in names.get(i, [i])}
    was, now = tests(old), tests(new)
    return (f"slow list refreshed: {len(now)} extra slow test(s) ({len(now - was)} added, {len(was - now)} dropped), "
            f"{len(whole)} file(s) out as a whole for their set-up; "
            f"quick runs about {left:.0f} s of measured test time instead of {total:.0f} s")


def suite_times_path(quick: bool = False) -> str:
    return os.path.join(STATE, "suite_durations_quick.json" if quick else "suite_durations.json")


def load_suite_times(quick: bool = False) -> dict[str, float]:
    """Seconds per test file, measured by the last sharded full suite (the seed in run2/ until there is one).
    quick=True: the times of runs with merge_quick_marker (slow tests left out), falling back to the full ones."""
    paths = [suite_times_path(), os.path.join(HERE, "suite_durations_seed.json")]
    if quick:
        paths[:0] = [suite_times_path(True), os.path.join(HERE, "suite_durations_quick_seed.json")]
    for p in paths:
        try:
            with open(p, encoding="utf-8") as f:
                data = json.load(f)
            return {k: float(v) for k, v in data.items() if isinstance(v, (int, float))}
        except (OSError, ValueError, AttributeError):
            continue
    return {}


def plan_shards(counts: dict[str, int], times: dict[str, float], n: int,
                group_pats: list[str] | None = None, group_shards: int = 1) -> list[list[str]]:
    """Longest file first onto the least loaded shard. A file never measured weighs its test count times the mean
    seconds per test of the measured ones. Each shard keeps pytest's own file order. When `group_pats` matches
    multiple files alongside other files, keep those files together on one shard (e.g. one browser uvicorn server), or
    on `group_shards` of them."""
    known = [f for f in counts if f in times]
    per_test = sum(times[f] for f in known) / max(sum(counts[f] for f in known), 1) if known else 1.0
    weight = {f: max(times.get(f, counts[f] * per_test), 0.05) for f in counts}     # 0.05 s: a file is never free
    order = {f: i for i, f in enumerate(counts)}
    grouped = [f for f in counts if group_pats and matches_any(group_pats, f)]
    others = [f for f in counts if f not in grouped]
    if len(grouped) >= 2 and others and n >= 2:
        parts: list[list[str]] = [[] for _ in range(max(1, min(group_shards, n, len(grouped))))]
        for f in sorted(grouped, key=lambda f: (-weight[f], order[f])):
            min(parts, key=lambda p: sum(weight[x] for x in p)).append(f)
        items: list[tuple[float, int, list[str]]] = [
            (sum(weight[f] for f in p), min(order[f] for f in p), p) for p in parts
        ] + [(weight[f], order[f], [f]) for f in others]
    else:
        eff_n = min(n, max(2, group_shards)) if (len(grouped) >= 2 and not others) else n
        items = [(weight[f], order[f], [f]) for f in counts]
        n = eff_n
    shards: list[list[str]] = [[] for _ in range(min(n, len(items)))]
    load = [0.0] * len(shards)
    for w, _, files in sorted(items, key=lambda x: (-x[0], x[1])):
        i = load.index(min(load))
        shards[i].extend(files)
        load[i] += w
    return [sorted(s, key=order.get) for s in shards if s]


def free_memory_gb() -> tuple[float, float] | None:
    """(free physical RAM, free commit) in GB. Windows only; None when it cannot be read (the caller then keeps
    the fixed `suite_shards`). Free commit is what run2_state\\mem_guard.py watches: when it runs out, numpy raises
    MemoryError in the middle of a suite."""
    if os.name != "nt":
        return None
    try:
        import ctypes

        class MemStatus(ctypes.Structure):
            _fields_ = [("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong)] + [
                (k, ctypes.c_ulonglong) for k in ("ullTotalPhys", "ullAvailPhys", "ullTotalPageFile", "ullAvailPageFile",
                                                  "ullTotalVirtual", "ullAvailVirtual", "ullAvailExtendedVirtual")]
        m = MemStatus()
        m.dwLength = ctypes.sizeof(MemStatus)
        if not ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m)):
            return None
        return m.ullAvailPhys / 2**30, m.ullAvailPageFile / 2**30
    except Exception:
        return None


def idle_cores(sample_s: float = 1.0) -> float | None:
    """Logical cores doing nothing over a short sample. Windows only; None when it cannot be read."""
    if os.name != "nt":
        return None
    try:
        import ctypes

        def read() -> tuple[int, int]:
            ft = [ctypes.c_ulonglong() for _ in range(3)]      # idle, kernel (idle included), user: FILETIMEs
            if not ctypes.windll.kernel32.GetSystemTimes(*(ctypes.byref(x) for x in ft)):
                raise OSError("GetSystemTimes")
            return ft[0].value, ft[1].value + ft[2].value
        i0, t0 = read()
        time.sleep(sample_s)
        i1, t1 = read()
        return (os.cpu_count() or 1) * (i1 - i0) / max(t1 - t0, 1)
    except Exception:
        return None


def pick_shards(settings: dict, mem: tuple[float, float] | None, idle: float | None) -> tuple[int, str]:
    """How many pytest processes the full suite gets now, and why (one line for the log).
    `suite_shards_max` 0 (default): always `suite_shards`, as before. Otherwise:
      * free commit is the hard limit (a MemoryError in the middle of a suite comes from commit): one shard per
        `suite_shard_commit_gb` above `suite_commit_reserve_gb` (kept for SolidWorks, FE runs and the agents).
        It is the only thing that takes the number below `suite_shards`;
      * free RAM (`suite_shard_ram_gb` a shard above `suite_ram_reserve_gb`) and idle cores are soft: short of
        them the suite is slower, it does not fail. They only limit going above `suite_shards`.
    So n = max(min(suite_shards, commit), min(suite_shards_max, commit, RAM, idle cores)), at least 1.
    Unreadable memory: `suite_shards`."""
    base, top = max(int(settings.get("suite_shards") or 1), 1), int(settings.get("suite_shards_max") or 0)
    if top <= 0:
        return base, ""
    if mem is None:
        return base, "memory not readable: fixed number"
    ram, commit = mem
    caps = {"free commit": int((commit - float(settings["suite_commit_reserve_gb"])) / max(float(settings["suite_shard_commit_gb"]), 0.1)),
            "free RAM": int((ram - float(settings["suite_ram_reserve_gb"])) / max(float(settings["suite_shard_ram_gb"]), 0.1))}
    if idle is not None:
        caps["idle cores"] = int(idle)
    floor = min(base, caps["free commit"])
    above = min(top, *caps.values())
    n = max(floor, above, 1)
    if n < base:
        by = "free commit" if caps["free commit"] >= 1 else "free commit (never less than 1)"
    elif n == above and above >= top:
        by = "the maximum"
    elif n == above and above > floor:
        by = min(caps, key=caps.get)
    else:       # RAM or cores would give fewer, but they never take it below suite_shards
        by = f"suite_shards kept ({min((k for k in caps if k != 'free commit'), key=caps.get, default='free commit')} is low, which only slows)" \
            if above < base else "suite_shards"
    return n, (f"free commit {commit:.1f} GB, free RAM {ram:.1f} GB"
               + (f", {idle:.1f} idle cores" if idle is not None else "") + f": {n} of at most {max(top, base)}, decided by {by}")


def pick_browser_shards(settings: dict, n: int, mem: tuple[float, float] | None) -> int:
    """Browser shards of a suite of `n` shards: `suite_browser_shards`, as far as free commit holds each one above the
    first (`suite_browser_commit_gb`: its app server and its browser) beside the shards and the reserve."""
    want = min(int(settings.get("suite_browser_shards") or 1), n)
    if want <= 1 or mem is None:
        return 1
    left = mem[1] - float(settings["suite_commit_reserve_gb"]) - n * float(settings["suite_shard_commit_gb"])
    return max(1, min(want, 1 + int(left / max(float(settings["suite_browser_commit_gb"]), 0.1))))


def reads_toy_packs(cwd: str, files: list[str]) -> bool:
    """A test file of `files` reads the toy packs: a test_toy_* file, or one that names toy_pack or the sims' own."""
    for f in files:
        if os.path.basename(f).startswith("test_toy_"):
            return True
        try:
            with open(os.path.join(cwd, *f.split("/")), encoding="utf-8", errors="replace") as fh:
                if re.search(r"toy_pack|USES_TOY_PACKS", fh.read()):
                    return True
        except OSError:
            pass
    return False


def toy_builds(settings: dict, cwd: str) -> list[str]:
    """The builds whose toy packs the pre-warms bake; [] when the twin package of `cwd` has no `toy_bake --all`."""
    tb = os.path.join(cwd, "px2_twin", "api", "toy_bake.py")
    try:
        with open(tb, encoding="utf-8", errors="replace") as f:
            return [str(b) for b in (settings.get("prewarm_toy_builds") or ["p2_sized"])] if '"--all"' in f.read() else []
    except OSError:
        return []


BUILD_GROUP = re.compile(r"^(.+?)_([0-9a-f]{24})")  # <build>_<key[:24]>: the build JSON and everything baked for it
BUSY_SUFFIXES = (".claim", ".tmp", ".baking")
MAIN_KEYS_SCRIPT = ("import json\n"
                    "from px2_twin.core.engine import TwinEngine\n"
                    "from px2_twin.twin.build import cache_key, list_builds, load_definition\n"
                    "e = TwinEngine()\n"
                    "print('KEYS ' + json.dumps({n: cache_key(n, load_definition(n), e)[:24] for n in list_builds()}))\n")
_main_keys_memo: dict[str, set[str]] = {}


def main_build_keys() -> set[str] | None:
    """The 24-hex build keys of every build at main's tip (by build.cache_key, in a subprocess in MAIN), remembered
    per main commit. None when they cannot be computed (prune_build_cache then keeps the newest keys only)."""
    rc, sha = git_out(MAIN, "rev-parse", "HEAD")
    sha = sha.strip()
    if rc != 0 or not sha:
        return None
    if sha not in _main_keys_memo:
        try:
            py = load_queue()[0].get("python") or sys.executable
        except SystemExit:
            py = sys.executable
        try:
            r = subprocess.run([py, "-c", MAIN_KEYS_SCRIPT], cwd=MAIN, capture_output=True, text=True, timeout=180)
            line = next((ln for ln in r.stdout.splitlines() if ln.startswith("KEYS ")), "")
            _main_keys_memo[sha] = set(json.loads(line[5:]).values()) if line else set()
        except (OSError, subprocess.TimeoutExpired, ValueError):
            return None
        if not _main_keys_memo[sha]:
            _main_keys_memo.pop(sha)
            return None
    return _main_keys_memo[sha]


def _prune_folder(d: str, max_age_s: float, max_bytes: float) -> None:
    """Drop files in folder ``d`` (recursively) older than ``max_age_s`` by last write or use, then the oldest until
    the folder holds at most ``max_bytes``."""
    if not os.path.isdir(d):
        return
    now, files = time.time(), []
    for base, _dirs, names in os.walk(d):
        for fn in names:
            fp = os.path.join(base, fn)
            try:
                st = os.stat(fp)
            except OSError:
                continue
            if fn.endswith(BUSY_SUFFIXES) and now - st.st_mtime < 3600:
                continue
            files.append((st.st_mtime, st.st_size, fp))
    files.sort(reverse=True)
    total = 0.0
    for mt, size, fp in files:
        total += size
        if now - mt > max_age_s or total > max_bytes:
            try:
                os.remove(fp)
            except OSError:
                pass


def prune_build_cache(bdir: str, keep: int, protect: set[str] | None = None) -> None:
    """Keep the `keep` most recently used build keys in the persistent build cache, each WITH every file of its key
    (build JSON, toy packs, ring tables, shot family: all named <build>_<key[:24]>...), so a build is never dropped
    while its packs stay (audit P-D, 12-21: keeping the 20 newest *.json evicted main's p2_sized build and kept its six
    packs). Never dropped either: main's current keys (``protect``, else main_build_keys()) and a key with a live
    claim, temp or bake-lock file. Stale temp and claim files (over 1 h) go. ``answers/`` keeps 2 days and at most
    1 GB, ``stages/`` (build.py stage caches) 7 days and at most 2 GB, oldest first."""
    if not os.path.isdir(bdir):
        return
    now = time.time()
    if protect is None:
        protect = main_build_keys() or set()
    groups: dict[tuple[str, str], dict] = {}
    for fn in os.listdir(bdir):
        fp = os.path.join(bdir, fn)
        if not os.path.isfile(fp):
            continue
        try:
            mt = os.path.getmtime(fp)
            if (fn.endswith(".tmp") or fn.endswith(".claim")) and now - mt > 3600:
                os.remove(fp)
                continue
        except OSError:
            continue
        m = BUILD_GROUP.match(fn)
        if not m:
            continue
        g = groups.setdefault((m.group(1), m.group(2)), {"files": [], "mt": 0.0, "busy": False})
        g["files"].append(fp)
        if fn.endswith(BUSY_SUFFIXES):     # being written or baked: kept, but not counted as a use
            g["busy"] = g["busy"] or now - mt < (3 * 3600 if fn.endswith(".baking") else 3600)
        else:
            g["mt"] = max(g["mt"], mt)
    if keep >= 0:
        order = sorted(groups.items(), key=lambda kv: kv[1]["mt"], reverse=True)
        for i, ((_name, key), g) in enumerate(order):
            if i < keep or key in protect or g["busy"]:
                continue
            for fp in g["files"]:
                try:
                    os.remove(fp)
                except OSError:
                    pass
    _prune_folder(os.path.join(bdir, "answers"), 2 * 86400.0, 1e9)
    _prune_folder(os.path.join(bdir, "stages"), 7 * 86400.0, 2e9)


def prewarm_builds(settings: dict, cwd: str, env: dict, deadline: float, low_priority: bool = False,
                   abort: threading.Event | None = None) -> tuple[str, float, str]:
    """Warm `suite_prewarm_builds` once, in order, into env's PX2_TWIN_CACHE_DIR (TwinService().warm in a subprocess
    in `cwd` with the shards' env), so the browser tests' app server finds them on disk instead of building them
    under its 600 s warm-up limit. At most `suite_prewarm_timeout_s` and never past `deadline` (the caller gives it
    its own budget and moves the suite deadline by the time it took). Advisory only: the
    caller logs the result and runs the shards either way, so the tests stay the judge.
    Returns (ok / failed / timeout / stopped / skipped, seconds, the builds warmed with their seconds)."""
    builds = [str(b) for b in (settings.get("suite_prewarm_builds") or [])]
    limit = min(float(settings.get("suite_prewarm_timeout_s") or 2400), deadline - time.time())
    if not builds or limit <= 5:
        return "skipped", 0.0, ""
    # Memo (audit 12-21): a pre-warm already found these builds' files for this very tree (git tree of `cwd`'s HEAD:
    # code, data and docs the key reads) in this cache, and they are all still there (prune_build_cache may have
    # dropped one): nothing to do, not even the subprocess. Safe because build.py's key is a function of the
    # checked-out files; a worktree with uncommitted changes is never memoised.
    try:
        rc_t, tree = git_out(cwd, "rev-parse", "HEAD^{tree}")
        clean = rc_t == 0 and bool(tree.strip()) and not git_out(cwd, "status", "--porcelain", "--untracked-files=no")[1].strip()
    except Exception:       # not a git checkout, git missing: no memo
        tree, clean = "", False
    memo_key = (os.path.normcase(str(env.get("PX2_TWIN_CACHE_DIR") or os.path.join(cwd, "scratch", "twin_cache"))),
                tree.strip(), tuple(builds))
    known = PREWARM_MEMO.get(memo_key) if clean else None
    if known and all(os.path.isfile(f) for f in known):
        return "ok", 0.0, "already warm (same tree, files on disk)"
    t0 = time.time()
    rc, out, err, flag = run_proc([settings["python"], "-c", PREWARM_SCRIPT, *builds], cwd, limit, env,
                                  extend=progress_watch(settings, f"twin pre-warm ({', '.join(builds)})", cwd, record=False),
                                  low_priority=low_priority, abort=abort)
    done = re.findall(r"^PREWARM (\S+) ([\d.]+)\r?$", out, re.M)
    already = set(re.findall(r"^PREWARM_WARM (\S+)\r?$", out, re.M))
    files = {b: f.split("|") for b, f in re.findall(r"^PREWARM_FILES (\S+) (.+?)\r?$", out, re.M)}
    warmed = ", ".join(f"{b} {s} s{' (already warm)' if b in already else ''}" for b, s in done) or "none"
    res = flag if flag != "ok" else ("ok" if rc == 0 and len(done) == len(builds) else "failed")
    if res == "ok" and clean and set(files) == set(builds):
        PREWARM_MEMO[memo_key] = [f for b in builds for f in files[b]]
    if res != "ok":
        tail = (err or out).strip().splitlines()[-1:] or [f"rc={rc}"]
        warmed += f"; {tail[0][:200]}"
        # A pre-warm killed mid-build leaves the ".claim" files of what it was computing (node_cache.claim_or_wait);
        # the shards would wait WAIT_S (300 s) on each. Only claims made since t0: no shard has started yet.
        for d in (env.get("PX2_TWIN_CACHE_DIR"), env.get("PX2_TWIN_NODE_CACHE")):
            for c in (glob.glob(os.path.join(d, "*.claim")) if d else []):
                try:
                    if os.path.getmtime(c) >= t0 - 1:
                        os.remove(c)
                except OSError:
                    pass
    return res, round(time.time() - t0, 1), warmed


def merge_prewarm_on(settings: dict) -> bool:
    """The post-merge pre-warm runs when the suites read a persistent build cache (suite_persist_builds with
    suite_fresh_builds: run2_state/twin_build_cache) and there are builds to warm. `merge_prewarm` false turns it off."""
    return (bool(settings.get("merge_prewarm", True)) and bool(settings.get("suite_persist_builds"))
            and bool(settings.get("suite_fresh_builds")) and bool(settings.get("suite_prewarm_builds")))


def start_merge_prewarm(settings: dict, sha: str) -> None:
    """After a merge to main: warm `suite_prewarm_builds` for main's new tip into run2_state/twin_build_cache, in the
    background, at BELOW_NORMAL priority, so the next merges and the browser tests find main's builds on disk.
    Returns at once (never holds the merge pool); at most one pre-warm at a time: a merge during one leaves only
    main's newest tip to warm after it. Advisory only: the result is logged, nothing waits for it. build.py's key
    (hash of the code and the build) decides what is reused; this only computes it ahead of time."""
    if not merge_prewarm_on(settings) or PREWARM_STOP.is_set():
        return
    with PREWARM_LOCK:
        if PREWARM.get("running"):
            PREWARM["next"] = sha
            return
        PREWARM["running"] = sha
    threading.Thread(target=merge_prewarm_loop, args=(settings, sha), daemon=True, name="merge-prewarm").start()


def merge_prewarm_loop(settings: dict, sha: str) -> None:
    while True:
        try:
            merge_prewarm_one(settings, sha)
        except Exception as exc:        # advisory: never takes the run down
            say(f"twin pre-warm of main {sha[:10]}: error {exc!r}")
        with PREWARM_LOCK:
            nxt = PREWARM.pop("next", "")
            if not nxt or PREWARM_STOP.is_set():
                PREWARM.pop("running", None)
                return
            PREWARM["running"] = sha = nxt


def merge_prewarm_one(settings: dict, sha: str) -> None:
    if not os.path.isdir(PREWARM_WT):
        rc, out = git_out(MAIN, "worktree", "add", "--detach", PREWARM_WT, sha)
        if rc != 0:
            say(f"twin pre-warm: cannot make {PREWARM_WT}: {out[-300:]}")
            return
    rc, out = git_out(PREWARM_WT, "checkout", "-f", "--detach", sha)
    if rc != 0:
        say(f"twin pre-warm: cannot check out {sha[:10]}: {out[-300:]}")
        return
    env = compute_env(settings)
    bdir = os.path.join(STATE, "twin_build_cache")
    os.makedirs(bdir, exist_ok=True)
    env["PX2_TWIN_CACHE_DIR"] = bdir
    ndir = tempfile.mkdtemp(prefix="run2_prewarm_")     # engine nodes: its own, thrown away, like a suite's
    env["PX2_TWIN_NODE_CACHE"] = ndir
    say(f"twin pre-warm of main {sha[:10]} started (background, below normal priority)")
    try:
        res, secs, what = prewarm_builds(settings, PREWARM_WT, env,
                                         time.time() + float(settings.get("suite_prewarm_timeout_s") or 2400),
                                         low_priority=True, abort=PREWARM_STOP)
        # The toy packs of main's new builds too (audit 12-21, P-D), so the first Play test after a merge finds them:
        # `python -m px2_twin.api.toy_bake --all <builds>` takes the servers' own bake lock. Only once the twin
        # package has it (an older main has no --all).
        toy = toy_builds(settings, PREWARM_WT)
        if res == "ok" and toy:
            t_toy = time.time()
            rc_t, out_t, err_t, fl_t = run_proc([settings["python"], "-m", "px2_twin.api.toy_bake", "--all", *toy],
                                                PREWARM_WT, float(settings.get("suite_prewarm_timeout_s") or 2400), env,
                                                low_priority=True, abort=PREWARM_STOP)
            what += f"; toy packs {fl_t if fl_t != 'ok' else ('ok' if rc_t == 0 else f'rc {rc_t}')} in {time.time() - t_toy:.0f} s"
    finally:
        shutil.rmtree(ndir, ignore_errors=True)     # a temp folder this function made: nothing of the project
    prune_build_cache(bdir, int(settings.get("suite_build_cache_max") or 20))
    say(f"twin pre-warm of main {sha[:10]}: {res} in {secs:.0f} s ({what})")


def run_suite_sharded(settings: dict, cwd: str, timeout_s: float, failed_files: list[str] | None = None,
                      only_files: list[str] | None = None,
                      exclude_pats: list[str] | None = None, marker: str = "",
                      abort: threading.Event | None = None, low_priority: bool = False) -> tuple[str, str] | None:
    """The full suite (or `only_files` / minus `exclude_pats`) split by test file over `suite_shards` pytest processes
    running at once, so it uses idle cores. Same verdict as one process: any shard failing fails the suite, any
    shard timing out times it out (a real failure wins over a timeout: it is the more useful verdict). None means
    "run it the old way": the collection was not clean (pytest then reports the error itself, exactly as before) or
    there is nothing to split.
    Each shard gets omp_threads / shards BLAS threads (`suite_shard_threads` overrides), so N shards do not
    oversubscribe the cores, and no pytest cache, so shards never write the same file.
    With `suite_shards_max` the number of shards follows free memory and idle cores (pick_shards); `timeout_s` is
    for `suite_shards` processes and is stretched when there are fewer. `failed_files` receives the failing files."""
    py, base = settings["python"], max(int(settings.get("suite_shards") or 1), 1)
    adaptive = int(settings.get("suite_shards_max") or 0) > 0
    mem = free_memory_gb()
    n, why = pick_shards(settings, mem, idle_cores()) if adaptive else (base, "")
    if n < base:        # fewer processes than planned: the same work takes longer, it is not a hang
        timeout_s = timeout_s * base / n
    deadline = time.time() + timeout_s
    mk = ["-m", marker] if marker else []
    # -q (node ids, one per line) rather than -qq (counts per file): the pre-warm needs to know which tests are
    # selected (prewarm_needed). Both formats are read.
    collect_cmd = [py, "-m", "pytest", "--collect-only", "-q", "-p", "no:cacheprovider", *mk, *(only_files or [])]
    rc, out, err, flag = run_proc(collect_cmd, cwd, max(deadline - time.time(), 1), compute_env(settings),
                                  extend=progress_watch(settings, f"test collection in {os.path.basename(os.path.normpath(cwd))}",
                                                        cwd, only_files, record=False), low_priority=low_priority, abort=abort)
    if flag != "ok":
        return flag, f"full suite: test collection {flag}\n" + (out + err)[-1200:]
    if marker and rc == 5:      # everything deselected by the marker: nothing to run is a pass
        return "pass", f"0 test(s) selected by -m {marker!r}"
    counts: dict[str, int] = {}
    node_ids: list[str] = []
    for line in out.splitlines():
        m = re.match(r"^(\S.*?\.py): (\d+)$", line.strip())
        n_id = re.match(r"^(\S.*?\.py)::\S", line.strip())
        if m:
            f = m.group(1).replace("\\", "/")
            counts[f] = counts.get(f, 0) + int(m.group(2))
        elif n_id:
            f = n_id.group(1).replace("\\", "/")
            counts[f] = counts.get(f, 0) + 1
            node_ids.append(line.strip().replace("\\", "/"))
    if rc != 0 or not counts:
        return None
    if exclude_pats:
        counts = {f: c for f, c in counts.items() if not matches_any(exclude_pats, f)}
        if not counts:
            return "pass", "0 test file(s) after exclusions"
    if only_files is None and not exclude_pats and len(counts) < 2 and not adaptive:
        return None
    bpats = pattern_list(settings.get("browser_test_paths"))
    group_pats = bpats if settings.get("suite_browser_one_shard", True) else None
    shards = plan_shards(counts, load_suite_times(run_kind(settings, marker) == "quick"), n, group_pats=group_pats,
                         group_shards=pick_browser_shards(settings, n, mem))
    threads = int(settings.get("suite_shard_threads") or max(1, int(settings["omp_threads"]) // len(shards)))
    env = compute_env(dict(settings, omp_threads=threads))
    xdir = tempfile.mkdtemp(prefix="run2_suite_")
    # Engine node sharing (node_cache.py) is per-suite and discarded afterwards; build cache can persist in
    # run2_state/twin_build_cache because build.py's cache_key hashes all core/twin/sims/effort Python files.
    persist_builds = bool(settings.get("suite_persist_builds")) and bool(settings.get("suite_fresh_builds"))
    twin_node_on = bool(settings.get("suite_twin_cache"))
    temp_builds = bool(settings.get("suite_fresh_builds")) and not persist_builds
    cdir = tempfile.mkdtemp(prefix="run2_twin_") if (twin_node_on or temp_builds) else ""
    bdir = ""
    if twin_node_on:
        env["PX2_TWIN_NODE_CACHE"] = os.path.join(cdir, "nodes")
        os.makedirs(env["PX2_TWIN_NODE_CACHE"])
    if persist_builds:
        bdir = os.path.join(STATE, "twin_build_cache")
        os.makedirs(bdir, exist_ok=True)
        env["PX2_TWIN_CACHE_DIR"] = bdir
    elif temp_builds:
        env["PX2_TWIN_CACHE_DIR"] = os.path.join(cdir, "builds")
        os.makedirs(env["PX2_TWIN_CACHE_DIR"])
    t_claims = time.time()
    need_pw, pw_why = (prewarm_needed(settings, cwd, [f for f in counts if matches_any(bpats, f)], node_ids)
                       if env.get("PX2_TWIN_CACHE_DIR") and bpats and any(matches_any(bpats, f) for f in counts)
                       else (False, ""))
    if need_pw:
        # The pre-warm has its own budget (suite_prewarm_timeout_s) and does not eat the suite's: the deadline moves
        # by the time it took, so a cold build (about 1100 s per build at full load) cannot time the suite out.
        pw, pw_s, pw_what = prewarm_builds(settings, cwd, env, time.time() + float(settings.get("suite_prewarm_timeout_s") or 2400),
                                           low_priority=low_priority, abort=abort)
        deadline += pw_s
        if pw != "skipped":
            say(f"twin pre-warm {pw} in {pw_s:.0f} s ({pw_what}); running the shards")
    elif pw_why:
        say(f"twin pre-warm skipped: {pw_why}")
    toy = toy_builds(settings, cwd) if int(settings.get("suite_toy_jobs") or 0) > 0 and env.get("PX2_TWIN_CACHE_DIR") else []
    if toy and reads_toy_packs(cwd, list(counts)):
        # cold packs: baked once, side by side, before the shards; otherwise each shard that reads one bakes it for
        # itself. Advisory and with its own time, like the pre-warm above.
        t_toy = time.time()
        rc_t, _, _, fl_t = run_proc([py, "-m", "px2_twin.api.toy_bake", "--all", *toy], cwd,
                                    float(settings.get("suite_prewarm_timeout_s") or 2400), env,
                                    low_priority=low_priority, abort=abort)
        deadline += time.time() - t_toy
        if time.time() - t_toy > 60 or fl_t != "ok" or rc_t != 0:
            say(f"toy packs {fl_t if fl_t != 'ok' else ('ok' if rc_t == 0 else f'rc {rc_t}')} in "
                f"{time.time() - t_toy:.0f} s; running the shards")
    results: list[tuple[str, float, str]] = [("stopped", 0.0, "")] * len(shards)

    def one(i: int) -> None:
        ts = time.time()
        rc_i, o, e, fl = run_proc([py, "-m", "pytest", "-q", "-p", "no:cacheprovider", "-o", "junit_family=xunit1", *mk,
                                   f"--junitxml={os.path.join(xdir, f'shard{i}.xml')}",
                                   # its own temp folder: another pytest session on this PC removed a shard's mid-test (12-24)
                                   f"--basetemp={os.path.join(xdir, f't{i}')}", *shards[i]], cwd,
                                  max(deadline - time.time(), 1), env, extend=progress_watch(
                                      settings, f"suite shard {i + 1}/{len(shards)} in {os.path.basename(os.path.normpath(cwd))}",
                                      cwd, shards[i]), low_priority=low_priority, abort=abort)
        results[i] =(fl if fl != "ok" else ("pass" if rc_i == 0 or (marker and rc_i == 5) else "fail"),
                      time.time() - ts, o + e)

    workers = [threading.Thread(target=one, args=(i,), daemon=True) for i in range(len(shards))]
    for w in workers:
        w.start()
    for w in workers:
        w.join()
    verdicts = [r[0] for r in results]
    res = next((v for v in ("stopped", "fail", "timeout") if v in verdicts), "pass")
    is_partial = only_files is not None or bool(exclude_pats)
    bad_files = record_suite_times(xdir, len(shards), counts, prune=not is_partial, kind=run_kind(settings, marker))
    line = refresh_slow_extra(settings)
    if line:
        say(line)
    retry_note, retry_tail = "", ""
    retries = int(settings.get("browser_flake_retries") or 0)
    if res == "fail" and retries > 0 and bad_files and bpats and all(matches_any(bpats, f) for f in bad_files):
        fail_text = "\n".join(results[i][2] for i, r in enumerate(results) if r[0] == "fail")
        if any(m in fail_text for m in BROWSER_FLAKE_MARKERS):
            orig_bad = list(bad_files)
            for att in range(retries):
                rem = deadline - time.time()
                if rem <= 5:
                    break
                rc_r, o_r, e_r, fl_r = run_proc([py, "-m", "pytest", "-q", "-p", "no:cacheprovider", *mk, *orig_bad],
                                                cwd, rem, env, extend=progress_watch(
                                                    settings, f"browser flake retry in {os.path.basename(os.path.normpath(cwd))}",
                                                    cwd, orig_bad), low_priority=low_priority, abort=abort)
                if fl_r == "ok" and rc_r == 0:
                    res = "pass"
                    bad_files = []
                    retry_note = f"; retried {len(orig_bad)} browser flake file(s) -> pass"
                    say(f"browser flake retry ({att + 1}/{retries}) passed for {', '.join(orig_bad)}")
                    break
                retry_tail = f"--- browser flake retry {att + 1}/{retries} ({fl_r}, rc={rc_r}; {', '.join(orig_bad)}) ---\n" \
                             + (o_r + e_r)[-800:].rstrip()
                if fl_r == "stopped":
                    res = "stopped"
                    break
    if cdir:
        shutil.rmtree(cdir, ignore_errors=True)     # a temp folder this function made: nothing of the project
    if bdir and res == "stopped" and abort is not None and abort.is_set():
        # Given way to a merge (background chunk): its killed shards may leave the ".claim" files of builds they were
        # computing in the shared cache, which the next reader would wait 300 s on. Only claims made since this run's
        # shards started; another process's claim of that time is only recomputed (atomic writes), never corrupted.
        for c in glob.glob(os.path.join(bdir, "*.claim")):
            try:
                if os.path.getmtime(c) >= t_claims - 1:
                    os.remove(c)
            except OSError:
                pass
    if bdir:
        prune_build_cache(bdir, int(settings.get("suite_build_cache_max") or 20))
    if failed_files is not None:
        failed_files.extend(bad_files)
    label = "affected suite" if only_files is not None else ("full suite (browser gated)" if exclude_pats else "full suite")
    if marker:
        label += f" -m {marker!r}"
    head = f"{label} in {len(shards)} parallel shards ({threads} BLAS thread(s) each{'; ' + why if why else ''}{retry_note}): " + ", ".join(
        f"#{i + 1} {r[0]} {r[1]:.0f} s" for i, r in enumerate(results))
    bad = [i for i, r in enumerate(results) if r[0] != "pass"] or [len(shards) - 1]
    room = max(1500 // len(bad), 500)
    parts = []
    for i in bad:
        files = ", ".join(shards[i][:6]) + (" ..." if len(shards[i]) > 6 else "")
        parts.append(f"--- shard #{i + 1} ({results[i][0]}; {files}) ---\n" + results[i][2][-room:].rstrip())
    if retry_tail:
        parts.append(retry_tail)
    if res not in ("pass", "stopped"):     # the whole output of the shards that did not pass, for the card's "log"
        try:
            path = os.path.join(STATE, "logs", f"suite_failed_{time.strftime('%Y%m%d_%H%M%S')}_{threading.get_ident()}.txt")
            with open(path, "w", encoding="utf-8", newline="\n") as f:
                f.write("\n".join(f"--- shard #{i + 1} ({results[i][0]}) ---\n{results[i][2]}" for i in bad) + f"\n{head}\n")
            parts.insert(0, f"Full output: {path}")
        except OSError:
            pass
    return res, "\n".join(parts + [head])      # the summary goes last: readers keep the end of this text


def record_suite_times(xdir: str, n: int, counts: dict[str, int], prune: bool = True, kind: str = "full") -> list[str]:
    """Seconds per test file from the shards' JUnit reports, kept for the next split (`kind`, run_kind: a quick run
    leaves tests out, so its times go to their own file, and a "part" run gives none). Best effort: never fails a run.
    Returns the test files with a failed or errored test (pytest's order), for the merge train."""
    import xml.etree.ElementTree as ET
    secs: dict[str, float] = {}
    per: dict[str, float] = {}
    own: dict[str, float] = {}
    bad: list[str] = []
    for i in range(n):
        p = os.path.join(xdir, f"shard{i}.xml")
        try:
            for tc in ET.parse(p).getroot().iter("testcase"):
                f = (tc.get("file") or "").replace("\\", "/")
                if f:
                    secs[f] = secs.get(f, 0.0) + float(tc.get("time") or 0.0)
                    if f in counts and tc.find("skipped") is None:
                        cls, mod = tc.get("classname") or "", f[:-3].replace("/", ".")
                        inner = cls[len(mod):].lstrip(".") if cls.startswith(mod) else ""
                        nid = "::".join([f, *([inner.replace(".", "::")] if inner else []), (tc.get("name") or "").split("[", 1)[0]])
                        per[nid] = per.get(nid, 0.0) + float(tc.get("time") or 0.0)     # parametrized cases add up
                        mine = next((p.get("value") for p in tc.iter("property") if p.get("name") == "own_s"), None)
                        if mine is not None:
                            own[nid] = own.get(nid, 0.0) + float(mine)
                    if f in counts and f not in bad and (tc.find("failure") is not None or tc.find("error") is not None):
                        bad.append(f)
        except (OSError, ET.ParseError, ValueError):
            pass
        try:
            os.remove(p)
        except OSError:
            pass
    try:
        for i in range(n):            # the shards' own temp folders, made by run_suite_sharded in this fresh folder
            shutil.rmtree(os.path.join(xdir, f"t{i}"), ignore_errors=True)
        os.rmdir(xdir)
    except OSError:
        pass
    if not secs:
        return bad
    note_test_times(per, kind, own, secs)
    if kind == "part":
        return bad
    quick = kind == "quick"
    times = {k: v for k, v in load_suite_times(quick).items() if (not prune or k in counts)}
    times.update({k: round(v, 2) for k, v in secs.items() if k in counts})
    try:
        tmp = suite_times_path(quick) + ".tmp"
        with open(tmp, "w", encoding="utf-8", newline="\n") as f:
            json.dump(dict(sorted(times.items())), f, indent=1)
            f.write("\n")
        os.replace(tmp, suite_times_path(quick))
    except OSError:
        pass
    return bad


# ---------------------------------------------------------------- worktrees
def dirty(wt: str) -> str:
    return git_out(wt, "status", "--porcelain")[1]


def set_aside(wt: str, label: str) -> None:
    """Never discard: whatever is uncommitted in a worktree is stashed under a name."""
    git_out(wt, "rebase", "--abort")
    git_out(wt, "merge", "--abort")
    if dirty(wt):
        git_out(wt, "stash", "push", "-u", "-m", f"run2 leftover: {label} {now_iso()}")
        append_line("IDEAS.md", f"- leftover files stashed ({label}, {now_iso()}): see `git stash list` in main")


def commit_leftovers(wt: str, tid: str) -> bool:
    """Files a builder left uncommitted are part of its work: commit them on its branch."""
    if not dirty(wt):
        return False
    git_out(wt, "add", "-A")
    rc, out = git_out(wt, "commit", "-m", f"run2({tid}): files left uncommitted by the session (auto-commit)")
    return rc == 0


def save_interrupted(wt: str, label: str) -> None:
    """Uncommitted files found in a worktree. On a branch they are that branch's work in progress (a killed
    session): commit them there. On a detached HEAD they belong to nobody: stash them under a name."""
    git_out(wt, "rebase", "--abort")
    git_out(wt, "merge", "--abort")
    if not dirty(wt):
        return
    cur = git_out(wt, "rev-parse", "--abbrev-ref", "HEAD")[1]
    if cur.startswith("run2/"):
        git_out(wt, "add", "-A")
        git_out(wt, "commit", "-m", f"run2({cur[5:]}): work in progress saved after an interrupted session (auto-commit)")
    else:
        set_aside(wt, label)


def prepare_worktree(wt: str, branch: str, seed: str = "") -> tuple[bool, str]:
    git_out(MAIN, "worktree", "prune")
    if not os.path.isdir(wt):
        rc, out = git_out(MAIN, "worktree", "add", "--detach", wt, "main")
        if rc != 0:
            return False, out
    else:
        save_interrupted(wt, f"before {branch}")
    if git_out(MAIN, "rev-parse", "--verify", "--quiet", f"refs/heads/{branch}")[0] != 0:
        rc, out = git_out(MAIN, "branch", branch, seed or "main")     # from main or from the seed, never from HEAD
        if rc != 0:
            return False, f"cannot create {branch} from {seed or 'main'}: {out}"
    rc, out = git_out(wt, "checkout", branch)
    return rc == 0, out


def free_old_slots(sweep: bool) -> list[str]:
    """At the start of a run: every worker slot still on a task's branch (the last run was killed) lets go of it, its
    uncommitted files committed there first. Otherwise git refuses that branch to any other slot and the task parks as
    "Worktree error" (12-23, w1, w3 and w4). What the dead run left running in the slot is stopped first. Two slots
    are left as they are, and said: one whose agent session outlived the run (freeing its branch would let a second
    session build the same task next to it), and one whose files could not be committed."""
    out = []
    alive = slot_sessions()
    for wt in sorted(glob.glob(os.path.join(WT_DIR, "w*"))):
        if not re.fullmatch(r"w\d+", os.path.basename(wt)) or not os.path.isdir(wt):
            continue
        branch = git_out(wt, "rev-parse", "--abbrev-ref", "HEAD")[1].strip()
        if not branch.startswith("run2/"):
            continue
        name = os.path.basename(wt)
        if alive.get(name):
            out.append(f"{name} keeps {branch}: a session of the last run is still alive in it (pid "
                       f"{', '.join(map(str, alive[name]))}); look at it before that task is built again")
            continue
        if sweep:
            sweep_slot(wt)
        save_interrupted(wt, "after a restart")
        if [ln for ln in dirty(wt).splitlines() if not ln.startswith(("warning:", "hint:"))]:
            out.append(f"{name} keeps {branch}: its uncommitted files could not be committed (a git lock, an open file?)")
            continue
        rc, why = git_out(wt, "checkout", "--detach")
        out.append(f"{name} let go of {branch}" if rc == 0 else f"{name} could not let go of {branch}: {why[-200:]}")
    return out


def slot_sessions() -> dict[str, list[int]]:
    """{"w3": [pids]} of the live agent sessions (claude) whose working folder is a worker slot or under it, from one
    process scan; {} when psutil is missing."""
    out: dict[str, list[int]] = {}
    try:
        import psutil
        base = os.path.normcase(os.path.abspath(WT_DIR)) + os.sep
        for pr in psutil.process_iter():
            try:
                here = os.path.normcase(os.path.abspath(pr.cwd() or os.sep))
                slot = here[len(base):].split(os.sep)[0] if here.startswith(base) else ""
                # the program itself, not a shell that only names a path under .claude (every shell of a session does)
                if re.fullmatch(r"w\d+", slot) and any("claude" in os.path.basename(a).lower() for a in pr.cmdline()[:2]):
                    out.setdefault(slot, []).append(pr.pid)
            except Exception:
                continue        # gone, or not ours to read
    except Exception:
        return {}
    return out


def release_worktree(wt: str, label: str) -> None:
    if os.path.isdir(wt):
        save_interrupted(wt, f"after {label}")
        git_out(wt, "checkout", "--detach")


def backup_cad(settings: dict, tid: str) -> tuple[bool, str]:
    """Zip SolidWorks CAD folders and top-level CAD files before any needs_sw builder runs."""
    cad_dir = settings.get("cad_dir") or ""
    if not cad_dir or not os.path.isdir(cad_dir):
        return True, ""
    bdir = settings.get("cad_backup_dir") or os.path.join(cad_dir, "_backups")
    os.makedirs(bdir, exist_ok=True)
    zpath = os.path.join(bdir, f"PX2_backup_{dt.date.today().isoformat()}_{tid}_run2.zip")
    n = 2
    while os.path.exists(zpath):  # never overwrite: a rework round's backup must not replace the pre-task one
        zpath = os.path.join(bdir, f"PX2_backup_{dt.date.today().isoformat()}_{tid}_run2_round{n}.zip")
        n += 1
    folders = settings.get("cad_backup_folders") or []
    try:
        with zipfile.ZipFile(zpath, "w", compression=zipfile.ZIP_DEFLATED) as zf:
            for sub in folders:
                sp = os.path.join(cad_dir, sub)
                if os.path.isdir(sp):
                    for root, _, files in os.walk(sp):
                        for fn in files:
                            fp = os.path.join(root, fn)
                            zf.write(fp, os.path.relpath(fp, cad_dir))
                elif os.path.isfile(sp):
                    zf.write(sp, sub)
            for fn in os.listdir(cad_dir):
                fp = os.path.join(cad_dir, fn)
                if os.path.isfile(fp) and fn.lower().endswith((".sldasm", ".sldprt", ".slddrw")):
                    zf.write(fp, fn)
        return True, zpath
    except Exception as exc:
        return False, repr(exc)


def sw_private_mem_gb() -> float:
    """Total private memory (GB) of SLDWORKS processes on Windows, or 0.0 when stopped/unreadable."""
    if os.name != "nt":
        return 0.0
    cmd = (
        "$s=(Get-Process SLDWORKS -ErrorAction SilentlyContinue "
        "| Measure-Object PrivateMemorySize64 -Sum).Sum; [double]$s"
    )
    try:
        p = subprocess.run(["powershell", "-NoProfile", "-Command", cmd], capture_output=True, text=True, timeout=10)
        raw = (p.stdout or "").strip().replace(",", ".")
        return float(raw) / (1024**3) if raw else 0.0
    except Exception:
        return 0.0


def cad_lock_files(cad_dir: str) -> list[str]:
    """Return up to 20 SolidWorks ~$* lock file paths under cad_dir, skipping anything under an `_archive` folder
    (any folder whose name starts with `_archive`, any case): archived lock files are not a session's open file."""
    locks: list[str] = []
    if not cad_dir or not os.path.isdir(cad_dir):
        return locks
    for root, dirs, files in os.walk(cad_dir):
        dirs[:] = [d for d in dirs if not d.lower().startswith("_archive")]
        for fn in files:
            if fn.startswith("~$"):
                locks.append(os.path.join(root, fn))
                if len(locks) >= 20:
                    return locks
    return locks


# RevisionNumber is a method with pywin32's generated wrappers and a plain string without them (its cache index in
# %TEMP%\gen_py was emptied 12-23 16:34): the call then failed and a healthy SolidWorks was killed twice.
# 2025 (33) and 2027 (35) can be installed side by side; the plain name then means the newest one only, and a running
# 2025 is not found under it. PX2 is on 2027 since 31 December (Gabriel), so that one comes first.
SW_FIND = ("import win32com.client\n"
           "sw = None\n"
           "for n in ('SldWorks.Application.35', 'SldWorks.Application.33', 'SldWorks.Application'):\n"
           "    try:\n"
           "        sw = win32com.client.GetActiveObject(n); break\n"
           "    except Exception: pass\n"
           "if sw is None: raise SystemExit('no running SolidWorks answers')\n")
SW_PROBE = SW_FIND + "r = sw.RevisionNumber; print(r() if callable(r) else r)"


def sw_gone() -> bool:
    """No SLDWORKS.exe on this PC. False when that cannot be told: a second SolidWorks is never started on a doubt."""
    try:
        p = subprocess.run(["tasklist", "/FI", "IMAGENAME eq SLDWORKS.exe", "/NH"], capture_output=True, text=True, timeout=15)
    except Exception:
        return False
    return p.returncode == 0 and bool((p.stdout or "").strip()) and "sldworks" not in p.stdout.lower()


def ensure_solidworks(settings: dict) -> tuple[bool, str]:
    """Ensure SolidWorks is open, answering COM, and within sw_max_mem_gb before a needs_sw build or audit.

    Never force-kills SolidWorks when a dialog (#32770) or unsaved dirty document is open.
    """
    sw_py = settings.get("sw_python") or r"C:\Users\gabri\Documents\GitHub\GG-SolidWorks-MCP\sw2025\.venv\Scripts\python.exe"
    sw_exe = settings.get("sw_exe") or machine.solidworks_exe()
    max_gb = float(settings.get("sw_max_mem_gb") or 0)
    probe = [sw_py, "-c", SW_PROBE]
    com_rev = ""
    try:
        p = subprocess.run(probe, capture_output=True, text=True, timeout=15)
        if p.returncode == 0 and p.stdout.strip():
            com_rev = p.stdout.strip()
    except Exception:
        pass

    sw_win = os.path.join(STATE, "sw_windows.ps1")

    def has_dialog() -> str:
        if os.path.isfile(sw_win):
            try:
                w = subprocess.run(["powershell", "-ExecutionPolicy", "Bypass", "-File", sw_win],
                                   capture_output=True, text=True, timeout=15)
                if "[#32770]" in (w.stdout or ""):
                    return (w.stdout or "").strip()
            except Exception:
                pass
        return ""

    if com_rev:
        mem_gb = sw_private_mem_gb() if max_gb > 0 else 0.0
        if max_gb <= 0 or mem_gb <= max_gb:
            return True, com_rev
        dlg = has_dialog()
        if dlg:
            return False, "SolidWorks has a dialog open:\n" + dlg
        clean_code = (
            SW_FIND + "import sys\n"
            "docs = sw.GetDocuments() or []\n"
            "dirty = []\n"
            "for d in docs:\n"
            "    try:\n"
            "        if d.GetSaveFlag(): dirty.append(d.GetPathName() or d.GetTitle())\n"
            "    except Exception:\n"
            "        dirty.append('<unknown>')\n"
            "if dirty:\n"
            "    print('DIRTY:' + '; '.join(dirty)); sys.exit(2)\n"
            "sw.CloseAllDocuments(True); sw.ExitApp(); print('EXITED_CLEAN')\n"
        )
        try:
            cp = subprocess.run([sw_py, "-c", clean_code], capture_output=True, text=True, timeout=15)
            out_cp = ((cp.stdout or "") + (cp.stderr or "")).strip()
        except Exception as exc:
            cp = None
            out_cp = repr(exc)
        if cp is not None and (cp.returncode == 2 or "DIRTY:" in out_cp):
            return False, f"SolidWorks at {mem_gb:.1f} GB (> {max_gb:.1f} GB) with unsaved dirty doc(s): {out_cp[:300]}"
        if not os.path.isfile(sw_exe):
            return False, f"SolidWorks executable not found: {sw_exe}"
        say(f"SolidWorks private memory {mem_gb:.1f} GB > {max_gb:.1f} GB limit: restarting SLDWORKS.exe...")
        for _ in range(8):
            if sw_private_mem_gb() == 0.0:
                break
            time.sleep(1)
    else:
        dlg = has_dialog()
        if dlg:
            return False, "SolidWorks has a dialog open:\n" + dlg
        if not os.path.isfile(sw_exe):
            return False, f"SolidWorks executable not found: {sw_exe}"
        locks = cad_lock_files(settings.get("cad_dir") or "")
        if locks:
            say(f"Warning: stale CAD lock file(s) present while COM is dead: {locks[:5]}")
        say("SolidWorks not answering COM: restarting SLDWORKS.exe...")

    subprocess.run(["taskkill", "/IM", "SLDWORKS.exe", "/F"], capture_output=True)
    time.sleep(3)
    flags = getattr(subprocess, "DETACHED_PROCESS", 0) | getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0)
    subprocess.Popen([sw_exe], creationflags=flags)
    first, again = float(settings.get("sw_start_timeout_s", 240)), float(settings.get("sw_start_again_s") or 0)
    for n, wait_s in enumerate((first, again)):
        deadline = time.time() + wait_s
        while time.time() < deadline:
            if os.path.exists(STOP_NOW):
                return False, "Interrupted by STOP_NOW while waiting for SolidWorks"
            try:
                p = subprocess.run(probe, capture_output=True, text=True, timeout=15)
                if p.returncode == 0 and p.stdout.strip():
                    say(f"SolidWorks COM ready (rev {p.stdout.strip()})")
                    return True, p.stdout.strip()
            except Exception:
                pass
            time.sleep(5)
        if n == 0 and again > 0:       # never a kill here: it may be seconds from ready
            gone = sw_gone()
            say(f"SolidWorks did not answer within {first:.0f} s: " + ("it is gone, started once more" if gone else "it still runs")
                + f", waiting up to {again:.0f} s more before the task is parked")
            if gone:
                subprocess.Popen([sw_exe], creationflags=flags)
    return False, f"SolidWorks did not register COM within {first + again:.0f} s"


def drop_stray_facts(settings: dict, wt: str, tid: str, branch: str) -> list[str]:
    """Files a builder wrote under `facts_dir` (docs/established): put back as on main, in one commit on its branch.
    Only the orchestrator writes them, after a passed audit; a hand-written one fails tests/test_twin_ui.py at
    merge (four times 12-10..12-14, each one a pass sent back after its audit and merge wait)."""
    fdir = str(settings.get("facts_dir") or "").strip("/")
    if not fdir:
        return []
    stray = [(stt, pth) for stt, pth in branch_changes(branch) if pth.startswith(fdir + "/")]
    done = []
    for stt, pth in stray:
        if stt == "A":
            rc, _ = git_out(wt, "rm", "-q", "-f", "--", pth)
        else:
            rc, _ = git_out(wt, "checkout", "main", "--", pth)
        if rc == 0:
            done.append(pth)
    if done:
        git_out(wt, "commit", "-m", f"run2({tid}): {fdir} is written by the orchestrator (builder's copy put back)")
    return done


def with_cad_tests(settings: dict, wt: str, branch: str, tests: str) -> str:
    """The task's targeted tests, plus `cad_snapshot_tests` when its branch adds or changes a CAD snapshot or export
    pack: those tests read the folders as a whole and failed only at merge."""
    extra = [x for x in (settings.get("cad_snapshot_tests") or []) if isinstance(x, str)]
    if not extra or not any(pth.startswith(("data/cad_snapshots/", "data/cad_exports/")) for _, pth in branch_changes(branch)):
        return tests
    have = set((tests or "").split())
    add = [x for x in extra if x not in have and os.path.isfile(os.path.join(wt, *x.split("::", 1)[0].split("/")))]
    return " ".join([*(tests or "").split(), *add])


def cad_fingerprint(settings: dict) -> str:
    """SHA-256 of (path, size, mtime_ns) of every SolidWorks file in Gabriel's CAD folder (`cad_dir`, outside git;
    lock files, `_backups` and `_archive` left out). About 0.05 s for ~200 files. "" when there is no CAD folder."""
    root = settings.get("cad_dir") or ""
    if not root or not os.path.isdir(root):
        return ""
    h = hashlib.sha256()
    for dp, ds, fs in os.walk(root):
        ds[:] = sorted(x for x in ds if not x.lower().startswith(("_backups", "_archive")) and not x.startswith("."))
        for fn in sorted(fs):
            if fn.lower().rsplit(".", 1)[-1].startswith("sld") and not fn.startswith("~$"):
                fp = os.path.join(dp, fn)
                try:
                    stt = os.stat(fp)
                except OSError:
                    continue
                h.update(f"{os.path.relpath(fp, root)}|{stt.st_size}|{stt.st_mtime_ns}\n".encode("utf-8"))
    return h.hexdigest()


def targeted_pass_record(wt: str, tests: str, cad: str = "") -> dict:
    """What a builder's passing targeted run was run on, for merge_skip_same_base_targeted: the worktree's commit,
    its merge base with main, the test list and the CAD fingerprint (`cad_fingerprint`: Gabriel's CAD is outside
    git, a CAD-editing task can change it while main stays put). {} when the worktree has uncommitted files (not
    what is on the branch)."""
    if dirty(wt):
        return {}
    tip = git_out(wt, "rev-parse", "HEAD")[1].strip()
    rc, base = git_out(wt, "merge-base", "main", "HEAD")
    if rc != 0 or not tip or not base.strip():
        return {}
    return {"tip": tip, "base": base.strip(), "tests": tests or "", "wt": os.path.basename(os.path.normpath(wt)),
            "cad": cad, "t": now_iso()}


LINE_ENDINGS_TEST = "tests/test_line_endings.py"


def same_base_targeted(settings: dict, ts: dict, tests: str, before: str, cwd: str = "") -> str:
    """The log line when a task's targeted tests need not run again at merge, else "". Only when the builder's last
    targeted run passed (load-sensitive retries included: run_targeted calls those a pass) on the branch's present
    tip, with every test of `tests` in it, its merge base with main was main's present HEAD, and the merge worktree
    sits on that same HEAD (no task under this one), and Gabriel's CAD folder is as it was at that run (same
    `cad_fingerprint`; a record without one never skips): the merge commit's tree is then the tree that passed.
    With `merge_skip_closure_targeted` (audit 12-21: the rule above fired 0 times in the run, main always moves),
    main may have moved since that merge base when every other condition holds, the old base is an ancestor of
    main, and main_delta_reaches finds nothing main changed since then that can reach those tests: the merged tree
    then differs from the tree that passed only in files those tests cannot run or read. `cwd`: the merged tree
    (the merge worktree, after the merge commit)."""
    rec = ts.get("targeted_pass") or {}
    if not settings.get("merge_skip_same_base_targeted") or not rec.get("tip") or not rec.get("base"):
        return ""
    main_head = git_out(MAIN, "rev-parse", "main")[1].strip()
    tip = git_out(MAIN, "rev-parse", ts["branch"])[1].strip()
    if not (main_head == before.strip() and tip == rec["tip"]):
        return ""
    if not set((tests or "").split()) <= set(str(rec.get("tests") or "").split()):
        return ""
    if rec.get("cad") is None or rec["cad"] != cad_fingerprint(settings):
        return ""
    if rec["base"] == main_head:
        return f"targeted tests in merge: skipped, passed in {rec.get('wt') or '?'} on main {main_head[:8]} (unchanged)"
    if not settings.get("merge_skip_closure_targeted"):
        return ""
    if git_out(MAIN, "merge-base", "--is-ancestor", rec["base"], main_head)[0] != 0:
        return ""
    rc, out = git_out(MAIN, "diff", "--name-status", "--no-renames", rec["base"], main_head)
    if rc != 0:
        return ""
    rows = [(b[0][:1], b[-1]) for b in (ln.split("\t") for ln in out.splitlines()) if len(b) >= 2]
    # the line-endings check is in every task's list and every changed doc selects it: the merge runs it again on its
    # own (seconds, merge_one), so it must not decide for the other, slow tests
    judged = " ".join(t for t in tests.split() if t != LINE_ENDINGS_TEST)
    try:
        reach = main_delta_reaches(cwd or MERGE_WT, rows, judged, settings, affected_merge_tests, _resolve_import_targets)
    except Exception as exc:        # anything unforeseen: the tests run, as before
        reach = f"the check failed ({exc!r})"
    if reach:
        say(f"targeted tests in merge: run again, main moved since the pass in {rec.get('wt') or '?'} "
            f"({len(rows)} file(s) since {rec['base'][:8]}): {reach}")
        return ""
    return (f"targeted tests in merge: skipped, passed in {rec.get('wt') or '?'} on main {rec['base'][:8]}; "
            f"main's {len(rows)} changed file(s) since (main {main_head[:8]}) reach none of its tests' code or reads")


def protected_touched(settings: dict, branch: str) -> list[str]:
    _, out = git_out(MAIN, "diff", "--name-only", f"main...{branch}")
    prot = tuple(p for p in settings["protected_paths"] if "*" not in p and "?" not in p)
    globs = [p for p in settings["protected_paths"] if "*" in p or "?" in p] + pattern_list(settings.get("frozen_paths"))
    return [p for p in out.splitlines() if p.startswith(prot) or (globs and matches_any(globs, p))]


def push(settings: dict, *refs: str) -> None:
    if settings.get("push"):
        rc, out = git_out(MAIN, "push", "origin", *refs)
        if rc != 0:
            say(f"push {' '.join(refs)} failed (work is safe locally): {out[-200:]}")


# ---------------------------------------------------------------- light merge
# A SolidWorks task only adds paperwork to git (a new snapshot, its line in classification.json, a CAD note and a
# handoff), yet the full suite (about an hour and 10 GB on the loaded PC) ran on each of them. When every branch of a
# train changes only `light_merge_paths`, the merge runs instead: the tasks' own `tests`, LIGHT_MERGE_ALWAYS, the
# LIGHT_MERGE_READERS of the folders changed, and every test file that names a changed file (its file name appears in
# the test's text: docs/handoffs/AS-SIZE.md is parsed by test_effort.py and test_twin_consistency.py, TWIN-9.md by
# test_shot.py ...). The lists below are the tests that read those folders as a whole (glob, listing, every file),
# which the name search cannot find. Add a test here when it starts reading one of these folders that way.
LIGHT_MERGE_ALWAYS = [
    "tests/test_line_endings.py",       # LF endings of every committed file, the paperwork included
    "tests/test_twin_ui.py",            # /api/twin/audits parses every docs/established/*.md, and the merge itself
                                        # writes docs/established/<task>.md (facts_dir) for each task of the train
]
LIGHT_MERGE_READERS = {
    "data/cad_snapshots/**": [
        "tests/test_drift.py",                              # read_cad() over the folder; unknown snapshot files fail it
        "tests/test_drift_classification.py",               # every snapshot needs its classification.json entry
        "px2_twin/sims/latch_contact/test_twin_fixes.py",   # globs every snapshot, regenerates any latch profile spec
        "tests/test_validation.py",                         # CAD_INPUTS globs (trigger_v3_*.json) fingerprint the sims
    ],
    "data/cad_exports/**": [
        "tests/test_validation.py",
        "px2_twin/sims/shot_energy/test_masses.py",
        "px2_twin/sims/string_opt/test_cam_variants.py",
    ],
    "docs/core/*.md": ["tests/test_core_line_endings.py"],  # globs docs/core/*.md
}
LIGHT_MERGE_TEST_ROOTS = ("px2_twin", "tests")      # pyproject.toml testpaths: where test files naming a file are found


def glob_regex(pattern: str) -> re.Pattern:
    """A path glob as a regex: "**" is any number of folders (none included), "*" and "?" stay inside one folder."""
    parts, rx = pattern.strip("/").split("/"), ""
    for k, part in enumerate(parts):
        last = k == len(parts) - 1
        if part == "**":
            rx += ".*" if last else "(?:[^/]+/)*"
        else:
            rx += "".join("[^/]*" if c == "*" else "[^/]" if c == "?" else re.escape(c) for c in part) + ("" if last else "/")
    return re.compile(rx + r"\Z")


def light_paths_setting(settings: dict) -> list[str]:
    pats = settings.get("light_merge_paths") or []
    return [pats] if isinstance(pats, str) else [p for p in pats if isinstance(p, str) and p.strip()]


def light_path_ok(patterns: list[str], status: str, path: str) -> bool:
    """Does one changed file (git --name-status letter, path) match a light pattern? "new:" patterns want an add."""
    for p in patterns:
        new_only = p.startswith("new:")
        if (not new_only or status == "A") and glob_regex(p[4:] if new_only else p).match(path):
            return True
    return False


def branch_changes(branch: str) -> list[tuple[str, str]]:
    """(status letter, path) of every file the branch changes since its merge base with main. --no-renames: a
    rename is a delete plus an add, so a file moved out of a heavy path is seen as leaving it."""
    rc, out = git_out(MAIN, "diff", "--name-status", "--no-renames", f"main...{branch}")
    if rc != 0:
        return [("?", f"(git diff failed: {out[-200:]})")]
    rows = []
    for line in out.splitlines():
        bits = line.split("\t")
        if len(bits) >= 2:
            rows.append((bits[0][:1], bits[-1]))
    return rows


def docs_only_paths(paths: list[str]) -> bool:
    """True when every path is documentation: under docs/, or a .md file outside run2/ and tests/ (12-17: such a
    task merges in its own train with only the tests its files trigger)."""
    return bool(paths) and all(
        p.startswith("docs/") or (p.lower().endswith(".md") and not p.startswith(("run2/", "tests/")))
        for p in paths)


def task_docs_only(st: dict, task: dict) -> bool:
    return docs_only_paths([p for _, p in branch_changes(st["tasks"][task["id"]]["branch"])])


def pick_train(waiting: list[dict], front: list[str], n: int, docs_only) -> list[dict]:
    """The next train from the tasks waiting for the merge worktree (oldest first): the tasks a train put off go
    first, in the order they were put off; a docs-only task (`docs_only(task)`) goes alone, and never rides in a
    train of code tasks (it gets its own train when it is first); the rest fill up to `n`."""
    if not waiting:
        return []
    ids = [t["id"] for t in waiting]
    order = [waiting[ids.index(k)] for k in front if k in ids] + [t for t in waiting if t["id"] not in front]
    # Critical first (a01 F1: the merge queue cost 21 h of the 152 h critical path): a task with a priority or with
    # tasks depending on it goes ahead of the others, highest priority then most dependents, and merges alone, so a
    # heavy car can neither slow it nor throw it out ("does not merge on top of the tasks ahead of it").
    crit = sorted((t for t in order if RANK.get(t["id"], (0, 0)) > (0, 0)), key=lambda t: RANK[t["id"]], reverse=True)
    if crit:
        return [crit[0]]
    if docs_only(order[0]):
        return [order[0]]
    return [order[0]] + [t for t in order[1:] if not docs_only(t)][:max(n, 1) - 1]


def gather_left(waiting: list[dict], arrived: dict[str, float], settings: dict, now: float, docs_only) -> float:
    """Seconds a train should still wait for others to join (pure; 0 = go). Only when pick_train would group what
    comes: an urgent task or a docs-only one at the front goes alone, so it never waits."""
    gather, n = float(settings.get("merge_gather_s") or 0), int(settings.get("merge_train_max") or 1)
    if gather <= 0 or n <= 1 or not waiting or len(waiting) >= n:
        return 0.0
    left = gather - (now - min(arrived.get(t["id"], 0.0) for t in waiting))
    if left <= 0 or any(RANK.get(t["id"], (0, 0)) > (0, 0) for t in waiting) or docs_only(waiting[0]):
        return 0.0
    return left


def may_join(st: dict, waiting: list[dict], now: float, gather: float) -> list[str]:
    """The tasks that could still join a train within the gathering time: being tested or audited now, or already in
    the merge queue. None of them: a train that waits would only lose the time (pure)."""
    here = {t["id"] for t in waiting}
    return [k for k, ts in list(st["tasks"].items()) if k not in here and not ts.get("held")
            and (ts.get("status") in ("testing", "auditing", "merge_queue")
                 or ts.get("status") == "merge_retry" and float(ts.get("retry_after") or 0) <= now + gather)]


def light_merge_decision(patterns: list[str], changes: dict[str, list[tuple[str, str]]]) -> tuple[bool, str]:
    """(light, why) for a train: {task id: its (status, path) changes}. Light only when the setting is on and every
    file of every task matches it; `why` names the first file that does not, for the log."""
    if not patterns:
        return False, "light merge off (light_merge_paths is empty)"
    for tid, rows in changes.items():
        if not rows:
            return False, f"{tid} changes no file"
        for status, path in rows:
            if not light_path_ok(patterns, status, path):
                kind = {"A": "adds", "D": "deletes"}.get(status, "changes")
                return False, f"{tid} {kind} {path}, not a light path"
    n = sum(len(r) for r in changes.values())
    return True, f"only light paths changed ({n} file(s): {', '.join(sorted({p for r in changes.values() for _, p in r})[:4])}" \
                 + (" ..." if n > 4 else "") + ")"


def find_test_files_naming(cwd: str, names: list[str], skip: set[str] | None = None) -> list[str]:
    """Return test_*.py files under LIGHT_MERGE_TEST_ROOTS whose text mentions any basename in `names`."""
    out: list[str] = []
    if not names:
        return out
    seen = skip or set()
    for root in LIGHT_MERGE_TEST_ROOTS:
        rpath = os.path.join(cwd, root)
        if not os.path.isdir(rpath):
            continue
        for d, subs, files in os.walk(rpath):
            subs[:] = sorted(s for s in subs if s not in ("__pycache__", "node_modules") and not s.startswith("."))
            for fn in sorted(files):
                if not (fn.startswith("test_") and fn.endswith(".py")):
                    continue
                fp = os.path.join(d, fn)
                rel = os.path.relpath(fp, cwd).replace("\\", "/")
                if rel in seen or rel in out:
                    continue
                try:
                    with open(fp, encoding="utf-8", errors="replace") as f:
                        text = f.read()
                except OSError:
                    continue
                if any(n in text for n in names):
                    out.append(rel)
    return out


def light_merge_tests(cwd: str, tasks: list[dict], paths: list[str]) -> list[str]:
    """The test list of a light merge, in `cwd` (the merge worktree): the tasks' own tests, LIGHT_MERGE_ALWAYS, the
    folder readers of the changed paths, then every test file whose text names a changed file. Fixed entries that
    do not exist in `cwd` are left out (pytest would fail on a missing file); the tasks' own entries are kept as
    written, as their targeted run already used them."""
    out: list[str] = []

    def add(f: str, must_exist: bool = True) -> None:
        if f not in out and (not must_exist or os.path.exists(os.path.join(cwd, *f.split("/")))):
            out.append(f)
    for t in tasks:
        for f in (t.get("tests") or "").split():
            add(f, must_exist=False)
    for f in LIGHT_MERGE_ALWAYS:
        add(f)
    for pat, readers in LIGHT_MERGE_READERS.items():
        if any(glob_regex(pat).match(p) for p in paths):
            for f in readers:
                add(f)
    names = sorted({p.rsplit("/", 1)[-1] for p in paths if p})
    out.extend(find_test_files_naming(cwd, names, set(out)))
    return out


def browser_needed(settings: dict, paths: list[str]) -> bool:
    """True when any changed path can affect the 3D viewer / browser self-tests (smoke_trigger_paths included: the
    toy, px2_twin/toy/**, feeds the Play tests; before 12-21 a toy-only branch had its browser files gated out)."""
    pats = (pattern_list(settings.get("browser_trigger_paths")) + pattern_list(settings.get("browser_test_paths"))
            + (pattern_list(settings.get("smoke_trigger_paths")) if settings.get("merge_smoke_marker") else []))
    return bool(pats) and any(matches_any(pats, p) for p in paths)


def _py_imports(path: str) -> list[tuple[int, str, list[str]]]:
    """Return (level, module, imported_names) for imports in a Python file."""
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            tree = ast.parse(f.read())
    except (OSError, SyntaxError):
        return []
    out: list[tuple[int, str, list[str]]] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for a in node.names:
                out.append((0, a.name, []))
        elif isinstance(node, ast.ImportFrom):
            out.append((node.level or 0, node.module or "", [a.name for a in node.names]))
    return out


def _resolve_import_targets(rel: str, level: int, mod: str, names: list[str], mod_to_file: dict[str, str]) -> set[str]:
    targets: set[str] = set()
    if level > 0:
        parts = rel.split("/")[:-1]
        if level - 1 <= len(parts):
            base_parts = parts[:len(parts) - (level - 1)]
            base = ".".join(base_parts)
            full = f"{base}.{mod}" if (base and mod) else (base or mod)
        else:
            full = mod
    else:
        full = mod
    candidates = [full] + [f"{full}.{n}" for n in names if full and n != "*"]
    for c in candidates:
        cur = c
        while cur:
            if cur in mod_to_file:
                targets.add(mod_to_file[cur])
                break
            if "." not in cur:
                break
            cur = cur.rsplit(".", 1)[0]
    return targets


AFFECTED_FULL_CORE = ("px2_twin/core/engine.py", "px2_twin/core/registry.py",
                      "px2_twin/core/schema.py", "px2_twin/core/paths.py")
AFFECTED_DYNAMIC_RULES = [
    ("px2_twin/web/3d/**", ["px2_twin/web/3d/**/test_*.py"]),
    ("px2_twin/api/**", ["tests/test_api.py", "tests/test_twin_api.py", "tests/test_twin_ui.py",
                          "tests/test_cycle_contract.py", "px2_twin/web/3d/**/test_*.py"]),
    ("px2_twin/twin/**", ["px2_twin/twin/**/test_*.py", "tests/test_twin_*.py",
                           "tests/test_cycle_contract.py", "tests/test_api.py", "px2_twin/web/3d/**/test_*.py"]),
    ("px2_twin/effort/**", ["px2_twin/effort/**/test_*.py", "tests/test_twin_consistency.py",
                             "px2_twin/web/3d/test_effort.py"]),
    ("px2_twin/core/cycle*", ["tests/test_cycle_contract.py", "tests/test_twin_*.py", "px2_twin/web/3d/**/test_*.py"]),
    ("px2_twin/core/validation.py", ["tests/test_validation*.py"]),
    ("data/twin/**", ["px2_twin/twin/**/test_*.py", "tests/test_twin_*.py",
                       "tests/test_cycle_contract.py", "px2_twin/web/3d/**/test_*.py"]),
]


def affected_merge_tests(cwd: str, tasks: list[dict], changes: dict[str, list[tuple[str, str]]],
                         settings: dict) -> tuple[list[str] | None, str]:
    """Select only test files affected by `changes` (AST reverse-imports + folder rules + filename scan).
    Returns (None, reason) when a global/core file changed and the full suite should run instead."""
    all_rows = [(st_l, p.replace("\\", "/")) for rows in changes.values() for st_l, p in rows]
    if not all_rows:
        return None, "no changed files detected"
    for st_l, p in all_rows:
        if p in ("conftest.py", "pyproject.toml"):
            return None, f"{p} affects all tests"
        if p.startswith(AFFECTED_FULL_CORE):
            return None, f"{p} is core twin infrastructure"
        if p.startswith("data/presets/"):
            return None, f"{p} changes a preset"
        if p.startswith("data/cad_snapshots/") and p != "data/cad_snapshots/classification.json" and st_l != "A":
            return None, f"{p} modifies/deletes a CAD snapshot"
        if p.split("/")[0] not in ("docs", "data", "px2_twin", "tests", "tools"):
            return None, f"{p} is outside mapped folders"

    changed_paths = sorted({p for _, p in all_rows})
    task_own: list[str] = []
    out: list[str] = []

    def add(f: str, must_exist: bool = True) -> None:
        if f not in out and (not must_exist or os.path.exists(os.path.join(cwd, *f.split("/")))):
            out.append(f)

    for t in tasks:
        for f in (t.get("tests") or "").split():
            if f not in task_own:
                task_own.append(f)
            add(f, must_exist=False)
    for f in LIGHT_MERGE_ALWAYS:
        add(f)
    for pat, readers in LIGHT_MERGE_READERS.items():
        if any(glob_regex(pat).match(p) for p in changed_paths):
            for f in readers:
                add(f)
    for st_l, p in all_rows:
        fn = p.rsplit("/", 1)[-1]
        if st_l != "D" and p.startswith(("px2_twin/", "tests/")) and fn.startswith("test_") and fn.endswith(".py"):
            add(p)

    data_docs_names = sorted({p.rsplit("/", 1)[-1] for p in changed_paths if p.startswith(("docs/", "data/", "tools/"))})
    for f in find_test_files_naming(cwd, data_docs_names, set(out)):
        add(f)

    mod_to_file: dict[str, str] = {}
    all_py: list[str] = []
    all_tests: list[str] = []
    for root in ("px2_twin", "tools", "tests"):
        rpath = os.path.join(cwd, root)
        if not os.path.isdir(rpath):
            continue
        for d, subs, files in os.walk(rpath):
            subs[:] = sorted(s for s in subs if s not in ("__pycache__", "node_modules") and not s.startswith("."))
            for fn in sorted(files):
                if not fn.endswith(".py"):
                    continue
                rel = os.path.relpath(os.path.join(d, fn), cwd).replace("\\", "/")
                if root in ("px2_twin", "tools"):
                    all_py.append(rel)
                    parts = rel[:-3].split("/")
                    if parts[-1] == "__init__":
                        parts = parts[:-1]
                    if parts:
                        mod_to_file[".".join(parts)] = rel
                if root in ("px2_twin", "tests") and fn.startswith("test_"):
                    all_tests.append(rel)

    reverse_deps: dict[str, set[str]] = {}
    for rel in all_py + [t for t in all_tests if t.startswith("tests/")]:
        for lvl, mod, names in _py_imports(os.path.join(cwd, *rel.split("/"))):
            for tgt in _resolve_import_targets(rel, lvl, mod, names, mod_to_file):
                reverse_deps.setdefault(tgt, set()).add(rel)

    impacted_py = {p for p in changed_paths if p.endswith(".py") and p.startswith(("px2_twin/", "tools/"))}
    seen_py: set[str] = set()
    stack = list(impacted_py)
    while stack:
        cur = stack.pop()
        if cur in seen_py:
            continue
        seen_py.add(cur)
        for imp in reverse_deps.get(cur, ()):
            if imp not in seen_py:
                stack.append(imp)
    changed_py_dirs = {p.rsplit("/", 1)[0] for p in impacted_py if "/" in p}
    for tf in all_tests:
        tdir = tf.rsplit("/", 1)[0] if "/" in tf else ""
        if tf in seen_py or any(tdir == d or tdir.startswith(d + "/") for d in changed_py_dirs if d.startswith("px2_twin/")):
            add(tf)

    for src_pat, test_pats in AFFECTED_DYNAMIC_RULES:
        if any(glob_regex(src_pat).match(p) for p in changed_paths):
            for tp in test_pats:
                rx = glob_regex(tp)
                for tf in all_tests:
                    if rx.match(tf):
                        add(tf)

    bpats = pattern_list(settings.get("browser_test_paths"))
    if settings.get("browser_gate") and bpats and not browser_needed(settings, changed_paths):
        out = [f for f in out if f in task_own or not matches_any(bpats, f)]
    return out, f"affected tests ({len(out)} file(s) for {len(changed_paths)} changed file(s))"


def light_merge_plan(settings: dict, st: dict, tasks: list[dict]) -> tuple[bool, str, list[str]]:
    """(light, why, changed paths) for the tasks of a train, from each branch's own diff against main."""
    changes = {t["id"]: branch_changes(st["tasks"][t["id"]]["branch"]) for t in tasks}
    light, why = light_merge_decision(light_paths_setting(settings), changes)
    return light, why, sorted({p for rows in changes.values() for _, p in rows})


# ---------------------------------------------------------------- merge
def leave_held(st: dict) -> None:
    """Take the tasks held since they began to wait out of MERGE_WAIT (caller holds MERGE_LOCK and MERGE_WAIT_LOCK). Their status
    stays as it was, so a release sends them to merge again. Before 12-22 a hold stopped only a task not yet waiting:
    land.py --drain held two tasks at 20:09 and both merged at 21:04 all the same."""
    for k in [k for k in MERGE_WAIT if st["tasks"][k].get("held")]:
        MERGE_WAIT.pop(k)
        say(f"{k}: held while it waited to merge: left the merge queue until it is released")


def merge_task(settings: dict, st: dict, task: dict) -> None:
    """Merge and test in the merge worktree; `main` then fast-forwards to the tested commit or does not move.
    Merge train: the audited tasks waiting for the merge worktree (up to `merge_train_max`) are merged onto main
    together, each with its own merge commit, and the full suite runs once on the result. The thread that holds the
    merge worktree drives the train; the threads of the other tasks in it find their task settled when their turn
    comes. `merge_train_max` 1 is one task at a time, as before; a train of one task is exactly that too."""
    tid = task["id"]
    with MERGE_WAIT_LOCK:
        MERGE_WAIT[tid] = task
        MERGE_ARRIVED[tid] = time.time()
    t_wait = time.time()
    gathering = False
    try:
        while not MERGE_LOCK.acquire(timeout=1):
            # Settled by a train of the thread that holds the lock, or held: leave now. Until 12-22 the thread stayed
            # for the lock, so a task sent back to rework could not be rebuilt before the next train was over. Only the
            # lock holder takes tasks out, between two trains: a task held while its train is tested stays in it.
            with MERGE_WAIT_LOCK:
                if tid not in MERGE_WAIT:
                    return
        try:
            say(f"{tid}: merge lock taken after {time.time() - t_wait:.0f} s")     # the merge-lock wait, measured
            while True:
                with MERGE_WAIT_LOCK:
                    leave_held(st)
                    if tid not in MERGE_WAIT:       # settled by the thread that drove its train, or held meanwhile
                        return
                    waiting, front = list(MERGE_WAIT.values()), list(MERGE_FRONT)
                left, now = 0.0, time.time()
                if not front and may_join(st, waiting, now, float(settings.get("merge_gather_s") or 0)):
                    left = gather_left(waiting, MERGE_ARRIVED, settings, now, lambda t: task_docs_only(st, t))
                if left > 0 and not (os.path.exists(STOP) or os.path.exists(STOP_NOW)):
                    if not gathering:
                        say(f"{tid}: waiting up to {left:.0f} s for others to share its merge")
                    gathering = True
                    time.sleep(min(left, 1.0))
                    continue        # a hold, an urgent task or a full train ends the wait within a second
                gathering = False
                train = pick_train(waiting, front, int(settings.get("merge_train_max") or 1),
                                   lambda t: task_docs_only(st, t))
                try:
                    settled = merge_train(settings, st, train) or merge_train(settings, st, [task])
                finally:
                    MERGE_NOW.clear()
                with MERGE_WAIT_LOCK:
                    for k in settled:
                        MERGE_WAIT.pop(k, None)
                        if k in MERGE_FRONT:
                            MERGE_FRONT.remove(k)
                if not settled:     # cannot happen (a task alone always gets a verdict); never spin on it
                    return
        finally:
            MERGE_LOCK.release()
    finally:
        with MERGE_WAIT_LOCK:
            MERGE_WAIT.pop(tid, None)
            MERGE_ARRIVED.pop(tid, None)
            if tid in MERGE_FRONT:
                MERGE_FRONT.remove(tid)


def last_red(st: dict, ids: list[str]) -> list[str]:
    """The test files that failed the last merge run of these tasks and are in the merge worktree, sorted."""
    return sorted({f for k in ids for f in st["tasks"][k].get("merge_red") or []
                   if os.path.isfile(os.path.join(MERGE_WT, *f.split("/")))})


def merge_failed(st: dict, tid: str, what: str, tail: str, train_note: str = "") -> None:
    """Tests fail with the branch merged: back to its builder, or to Gabriel the second time."""
    ts = st["tasks"][tid]
    if ts["merge_fails"] + 1 >= 2:
        return park(st, tid, f"{tid}: tests fail after merging with main, twice (main was not changed)", tail, park_from="merge_queue")
    update_task(st, tid, status="rework", audited=False, audits=max(ts["audits"] - 1, 0),
                audit_text="", audit_verdict="", merge_fails=ts["merge_fails"] + 1,
                rework_notes=f"Tests fail once your branch is merged with main ({what}); main was not changed:\n{train_note}{tail}")


def merge_not_judged(settings: dict, st: dict, tid: str, res: str, tail: str) -> None:
    """Timeout or stop: nothing is wrong with the work, try the merge again later."""
    ts = st["tasks"][tid]
    tries = ts["merge_tries"] + 1
    if res == "stopped":
        return update_task(st, tid, status="merge_queue")
    if tries > settings["merge_retries"]:
        return park(st, tid, f"{tid}: tests timed out {tries} times at merge (audit pass kept)", tail, park_from="merge_queue")
    update_task(st, tid, status="merge_retry", merge_tries=tries,
                retry_after=time.time() + settings["merge_retry_wait_s"], rework_notes=f"test {res} at merge")


def cad_stale_problems(settings: dict, cwd: str, paths: list[str]) -> list[str]:
    """Why a branch changing `paths` must not merge because of its CAD sources (audit 12-21, P-H:
    px2_twin.cad_stale.merge_problems run in the merged tree `cwd`), or []. Nothing when the tree has no
    merge_problems yet, or the check itself fails (logged: a broken check never blocks a merge on its own). A
    "CAD folder not found" line alone is logged, not a refusal: the work is not at fault, sending it back would loop."""
    mod = os.path.join(cwd, "px2_twin", "cad_stale.py")
    try:
        if not paths or "def merge_problems" not in open(mod, encoding="utf-8", errors="replace").read():
            return []
    except OSError:
        return []
    lst = os.path.join(STATE, "cad_stale_paths.json")      # not on the command line: 585 files broke Windows' limit (12-28)
    with open(lst, "w", encoding="utf-8", newline="\n") as f:
        json.dump(paths, f)
    rc, out, err, flag = run_proc([settings["python"], "-c", CAD_STALE_SCRIPT, "@" + lst,
                                   str(settings.get("cad_dir") or "")], cwd, 300, compute_env(settings))
    m = re.search(r"^CADSTALE (.+)$", out, re.M)
    try:
        lines = [str(x) for x in json.loads(m.group(1))] if (m and flag == "ok") else None
    except ValueError:
        lines = None
    if lines is None:
        say(f"cad_stale check at merge did not answer ({flag}, rc {rc}): not applied. {(err or out).strip()[-300:]}")
        return []
    if lines and all(ln.startswith("cad_stale: CAD folder") for ln in lines):
        say(lines[0])
        return []
    return lines


def train_join(settings: dict, st: dict, task: dict, alone: bool) -> str:
    """Add one task's branch to what is in the merge worktree: merge commit, its targeted tests, its audit and
    facts files. Returns "in" (its commits are on HEAD), "settled" (it got its verdict and is out) or "later"
    (HEAD is as before and the task keeps waiting). `alone` means nothing but main is under it: then every
    verdict is today's verdict against main. With other tasks under it, a conflict or a failing targeted test may
    be their doing, so the task is not judged: it waits for the next train, where they are on main or gone."""
    tid = task["id"]
    ts = st["tasks"][tid]
    branch = ts["branch"]
    if git_out(MAIN, "rev-list", "--count", f"main..{branch}")[1].strip() == "0":
        park(st, tid, f"{tid} passed its audit but its branch has no commit ahead of main", "Nothing was merged.", park_from="merge_queue")
        return "settled"
    bad = protected_touched(settings, branch)
    if bad:
        update_task(st, tid, status="rework", audited=False, audits=max(ts["audits"] - 1, 0),
                    audit_text="", audit_verdict="",
                    rework_notes="Not merged: the branch changes protected files. Revert them: " + ", ".join(bad[:8]))
        return "settled"
    _, before = git_out(MERGE_WT, "rev-parse", "HEAD")

    def back() -> str:
        git_out(MERGE_WT, "checkout", "-f", "--detach", before)
        return "settled" if alone else "later"

    rc, out = git_out(MERGE_WT, "merge", "--no-ff", "-m", f"run2({tid}): {task['title']}", branch)
    if rc != 0:
        _, files = git_out(MERGE_WT, "diff", "--name-only", "--diff-filter=U")
        git_out(MERGE_WT, "merge", "--abort")
        if not alone:
            say(f"merge train: {tid} does not merge on top of the tasks ahead of it; it waits for the next train")
            return "later"
        if not files.strip():      # not a conflict (identity, hook, disk): the work is fine, a human looks at git
            park(st, tid, f"{tid}: git refused the merge, and it is not a conflict (audit pass kept)", out, park_from="merge_queue")
        elif ts["conflicts"] + 1 > 2:
            park(st, tid, f"{tid}: merge conflict with main, twice", files, park_from="merge_queue")
        else:
            update_task(st, tid, status="rework", audited=False, audits=max(ts["audits"] - 1, 0),
                        audit_text="", audit_verdict="", conflicts=ts["conflicts"] + 1,
                        rework_notes="Merge conflict with main in:\n" + files + "\nRun `git merge main` on your branch, "
                        "resolve keeping both sides' intent, rerun the targeted tests, commit.")
        return "settled"
    stale = cad_stale_problems(settings, MERGE_WT, [p for _, p in branch_changes(branch)])
    if stale:       # the branch's own files: judged whatever is under it in the train
        git_out(MERGE_WT, "checkout", "-f", "--detach", before)
        why_s = "CAD sources of files this branch changes are not current (px2_twin/cad_stale.py merge_problems):\n" \
                + "\n".join(stale[:20])
        if int(ts.get("cad_stale_fails") or 0) + 1 > 2:     # bounded, like conflicts: the third time it is a human's
            park(st, tid, f"{tid}: not merged, CAD sources not current, three times (audit pass kept)", why_s,
                 park_from="merge_queue")
        else:
            update_task(st, tid, status="rework", audited=False, audits=max(ts["audits"] - 1, 0),
                        audit_text="", audit_verdict="", cad_stale_fails=int(ts.get("cad_stale_fails") or 0) + 1,
                        rework_notes="Not merged: " + why_s)
        return "settled"
    skip_line = same_base_targeted(settings, ts, task.get("tests", ""), before, MERGE_WT) if alone else ""
    if skip_line:
        say(skip_line)
        TARGETED_SKIPPED.add(tid)
        res, tail = "pass", skip_line
        if LINE_ENDINGS_TEST in task.get("tests", "").split():
            res, _, tail = run_targeted(settings, MERGE_WT, LINE_ENDINGS_TEST, settings["targeted_timeout_s"])
    else:
        night = str(settings.get("nightly_marker") or "")
        res, _, tail = run_targeted(settings, MERGE_WT, task.get("tests", ""), settings["targeted_timeout_s"],
                                    marker=f"not {night}" if night else "")
    if res != "pass":
        if not alone:
            say(f"merge train: {tid}'s targeted tests ({res}) on top of the tasks ahead of it; it waits for the next train")
        elif res == "fail":
            merge_failed(st, tid, "targeted", tail)
        else:
            merge_not_judged(settings, st, tid, res, tail)
        return back()
    if settings.get("audit_dir") and ts.get("audit_text"):
        ok_a, msg_a = write_audit_file(settings, MERGE_WT, tid, ts.get("audit_verdict") or "PASS", ts["audit_text"])
        if not ok_a:
            park(st, tid, f"{tid}: failed to commit audit file at merge", msg_a, park_from="merge_queue")
            git_out(MERGE_WT, "checkout", "-f", "--detach", before)
            return "settled"
    # Only after a passed audit: an unaudited task (Tier 1, audits == 0) would file "audit round 0 passed", a false
    # claim that tests/test_twin_ui.py rejects (TOY-PLAY-FIX, LIMB-PATH, 12-17).
    if settings.get("facts_dir") and ts.get("audits", 0) >= 1 and facts_text(ts.get("facts")) != "None.":
        ok_f, msg_f = write_facts_file(settings, MERGE_WT, tid, ts["audits"], ts["facts"])
        if not ok_f:
            park(st, tid, f"{tid}: failed to commit established facts at merge", msg_f, park_from="merge_queue")
            git_out(MERGE_WT, "checkout", "-f", "--detach", before)
            return "settled"
    return "in"


def red_on_main(settings: dict, failed_files: list[str]) -> list[str]:
    """The failing test files that also fail on main as it is (merge worktree left on main). [] when none, or
    when that cannot be told (a timeout, nothing to run)."""
    git_out(MERGE_WT, "checkout", "-f", "--detach", "main")
    here = [f for f in failed_files if os.path.isfile(os.path.join(MERGE_WT, *f.split("/")))][:40]
    if not here:
        return []
    still: list[str] = []
    res, _, _ = run_tests(settings, MERGE_WT, None, settings["suite_timeout_s"], still, only_files=here)
    return [f for f in here if f in still] if res == "fail" else []


def note_main_red(st: dict, files: list[str], ids: list[str], sha: str = "") -> None:
    """Main fails these test files on its own (a slow test an earlier quick merge did not run). Said in the log and
    kept in run2_state/MAIN_RED.md for the coordinator; the run goes on, and merges are judged without them.
    ids: the train that found it; none when the background full suite did (at main commit `sha`)."""
    if ids:
        say(f"MAIN IS RED: {', '.join(files)} fail on main itself; the train {', '.join(ids)} is judged without them. "
            "See run2_state/MAIN_RED.md")
    else:
        say(f"MAIN IS RED: {', '.join(files)} fail on main {sha[:10]} (background full suite, also when run alone); "
            "merges are judged without them. See run2_state/MAIN_RED.md")
    at = sha or main_sha()
    with STATE_LOCK:
        st["main_red"] = sorted(set(st.get("main_red") or []) | set(files))
        st["main_red_at"] = dict(st.get("main_red_at") or {}, **{f: at for f in files})   # main last judged on, per file
        if sha:
            st["main_red_sha"] = sha
        save_state_unlocked(st)
    write_main_red(st)


def write_main_red(st: dict) -> None:
    """run2_state/MAIN_RED.md from state (`main_red`), or no file when main is not red."""
    path = os.path.join(STATE, "MAIN_RED.md")
    red = list(st.get("main_red") or [])
    try:
        if not red:
            if os.path.exists(path):
                os.remove(path)
            return
        green, sha = st.get("green_sha") or "", st.get("main_red_sha") or ""
        since = (f"\nCommits to look at (since the last green full suite): `git log --oneline {green[:10]}..{sha[:10] or 'main'}`\n"
                 if green else "")
        with open(path, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(f"# Main is red ({now_iso()})\n\nThese test files fail on main on their own, most likely a slow test "
                     "that the quick merge runs (merge_quick_marker) left out:\n\n"
                     + "".join(f"- {f}" + (f" (red right after the merge of {(st.get('main_red_by') or {})[f]})"
                                           if f in (st.get("main_red_by") or {}) else "") + "\n" for f in red) + since
                     + "\nFind the merge that broke it (`git log` on main, the run log) and fix it on a task branch. The "
                     "background full suite clears a file from this list once it passes on main again (or delete this "
                     "file and `main_red` in state.json by hand).\n")
    except OSError:
        pass


def clear_main_red(st: dict, files: list[str], sha: str) -> None:
    """These files passed on main `sha` again (background full suite): off the red list."""
    with STATE_LOCK:
        st["main_red"] = [f for f in (st.get("main_red") or []) if f not in files]
        st["main_red_at"] = {f: s for f, s in (st.get("main_red_at") or {}).items() if f in st["main_red"]}
        st["main_red_by"] = {f: s for f, s in (st.get("main_red_by") or {}).items() if f in st["main_red"]}
        if not st["main_red"]:
            st.pop("main_red", None)
            st.pop("main_red_sha", None)
            st.pop("main_red_at", None)
            st.pop("main_red_by", None)
        save_state_unlocked(st)
    say(f"background full suite: {', '.join(files)} green again on main {sha[:10]}"
        + ("" if st.get("main_red") else "; MAIN_RED.md removed"))
    write_main_red(st)


def nightly_files(settings: dict) -> set[str]:
    """Test files with a nightly-only test (tests/nightly_tests.txt), when the run leaves those out by day: a pass
    without them does not clear such a file (12-25: test_perf went green 2 min after its red, its test skipped)."""
    if not settings.get("nightly_marker"):
        return set()
    try:
        with open(os.path.join(FULL_WT, "tests", "nightly_tests.txt"), encoding="utf-8") as fh:
            return {ln.split("::")[0].split("#")[0].strip() for ln in fh if ln.strip() and not ln.startswith("#")}
    except OSError:
        return set()


def bg_red_recheck(settings: dict, st: dict, sha: str, due: list[str], abort: threading.Event | None = None) -> str:
    """Main moved since these red files were judged: they alone run on it (FULL_WT, TEST_LOCK held) before the cycle
    goes on. A file that passes is off the red list; one that fails (or a run that ends otherwise) stays red, judged
    at `sha`, and is not run again until main moves again. `abort` (a merge or a test run waits): the re-check stops and
    judges nothing, so the files stay due (12-23: a slow red file held every merge up for 28 min)."""
    here = [f for f in due if os.path.isfile(os.path.join(FULL_WT, *f.split("/")))]
    cyc = st.get("full_bg") or {}
    BG_FULL.update(sha=sha[:10], files=len(here), left=len(cyc.get("todo") or []), of=cyc.get("n", 0), since=now_iso(),
                   recheck=True)
    failed: list[str] = []
    res, _, _ = ("pass", 0.0, "") if not here else run_tests(
        dict(settings, _run_nightly=bool(nightly_files(settings) & set(here))), FULL_WT, None, settings["suite_timeout_s"], failed, only_files=here, lock_held=True, abort=abort)
    if res == "stopped":
        return "busy" if abort is not None and abort.is_set() and not os.path.exists(STOP_NOW) else "stopped"
    still = [] if res == "pass" else [f for f in (failed or here) if f in here] if res == "fail" else here
    if still:
        with STATE_LOCK:
            st["main_red_at"] = dict(st.get("main_red_at") or {}, **{f: sha for f in still})
            save_state_unlocked(st)
        say(f"background full suite: {', '.join(still)} still red on main {sha[:10]}"
            + ("" if res == "fail" else f" (the re-check ended '{res}')"))
    back = [f for f in due if f not in still]
    if back:
        clear_main_red(st, back, sha)
    return "ran"


# ---------------------------------------------------------------- background full suite
def main_sha() -> str:
    return git_out(MAIN, "rev-parse", "main")[1].strip()


def tests_busy() -> bool:
    """Someone needs the test machinery: a train in the merge worktree, a task waiting to merge, a suite holding
    TEST_LOCK or a test run waiting for a lock. The background full suite starts no chunk then."""
    with TEST_WANT_LOCK:
        want = TEST_WANT[0]
    with MERGE_WAIT_LOCK:
        waiting = bool(MERGE_WAIT)
    return bool(want or waiting or MERGE_NOW or TEST_LOCK.locked())


def bg_should_yield() -> bool:
    """A background chunk holding TEST_LOCK gives way now: a merge waits or runs (it needs TEST_LOCK for its runs),
    or a test run waits for TEST_LOCK itself. A small targeted run that waits only for TARGETED_LOCK does not count."""
    with TEST_WANT_LOCK:
        want = TEST_LOCK_WANT[0]
    with MERGE_WAIT_LOCK:
        waiting = bool(MERGE_WAIT)
    return bool(want or waiting or MERGE_NOW)


def bg_watch(pred) -> tuple[threading.Event, threading.Event]:
    """(abort, done): `abort` is set as soon as pred() turns true (checked every second) until `done` is set. The
    background suite passes `abort` to run_tests: the run stops to give way."""
    abort, done = threading.Event(), threading.Event()

    def watch() -> None:
        while not done.wait(1.0):
            if pred():
                return abort.set()
    threading.Thread(target=watch, daemon=True, name="bg-yield").start()
    return abort, done


def pc_idle(st: dict) -> bool:
    """Nothing else is working on the PC as far as the run knows: no builder or auditor session, no merge, no test
    run holding or waiting for a test lock. Where the nightly-only tests (timing, perf) may run."""
    with STATE_LOCK:
        busy = any(t.get("status") in RUNNING for t in (st.get("tasks") or {}).values())
    return not (busy or bg_should_yield() or TARGETED_LOCK.locked())


def queue_post_merge(settings: dict, st: dict, sha: str, ids: list[str], files: list[str], smoke_on: bool) -> None:
    """After a merge whose quick run left tests out: those tests of its affected files go on the background queue
    (st["post_merge"]), to run on that very commit before any full-suite chunk, so a red is tied to this merge
    (audit 12-21, a02 F3). The nightly-only tests wait for the night; the smoke tests that ran at merge run again here
    (a few hundred seconds, in the background: simpler than deselecting node ids)."""
    quick = str(settings.get("merge_quick_marker") or "")
    if not quick or not files:
        return
    marker = f"not ({quick})"
    night = str(settings.get("nightly_marker") or "")
    if night:
        marker += f" and not {night}"
    cap = max(int(settings.get("post_merge_max_jobs") or 8), 1)
    with STATE_LOCK:
        jobs = list(st.get("post_merge") or []) + [{"sha": sha, "ids": list(ids), "files": list(files),
                                                     "marker": marker, "t": now_iso()}]
        dropped = jobs[:-cap] if len(jobs) > cap else []
        st["post_merge"] = jobs[-cap:]
        save_state_unlocked(st)
    say(f"post-merge slow tests of {', '.join(ids)} queued: {len(files)} file(s) on {sha[:10]}, -m {marker!r}")
    for j in dropped:
        say(f"post-merge slow tests of {', '.join(j['ids'])} dropped (more than {cap} waiting): left to the full cycle")


def bg_night_spread(settings: dict, alone: dict, marker: str, abort: threading.Event) -> tuple[str, list[str], list[str]]:
    """The nightly-only tests on a PC with many cores (`nightly_spread`; the PC is idle): first the listed files but
    those of `nightly_alone`, in shards, then everything else the marker selects in the whole suite, alone in one
    process (settings `alone`): the frame-time tests, and any nightly test the list does not name. Together exactly
    the tests of the one run it replaces. Returns what bg_run_recheck does, of both."""
    keep = {str(f) for f in settings.get("nightly_alone") or []}
    first = sorted(f for f in nightly_files(settings) - keep if os.path.isfile(os.path.join(FULL_WT, *f.split("/"))))
    out = bg_run_recheck(dict(settings, _run_nightly=True), first, marker, abort, False) if first else ("pass", [], [])
    if out[0] not in ("pass", "fail"):
        return out
    last = bg_run_recheck(alone, None, marker, abort, False, exclude=first)
    # a run that failed without naming a file is red too, whatever the other one found
    still = [f for r, s, k in (out, last) for f in (s or (["(nightly-only tests)"] if r == "fail" and not k else []))]
    return (last[0] if last[0] != "pass" else out[0]), still, out[2] + last[2]


def bg_run_recheck(settings: dict, only: list[str] | None, marker: str, abort: threading.Event,
                   low: bool, exclude: list[str] | None = None) -> tuple[str, list[str], list[str]]:
    """A background run in FULL_WT (TEST_LOCK held) of the files `only` (None: every test the marker selects); the
    failing files run once more alone (a test timed out by load passes there). Returns (result, files failing twice,
    files that passed alone); result "yield" when it stopped to give way (`abort` set, no STOP_NOW)."""
    to, failed, again = settings.get("suite_timeout_s", 2400), [], []
    more = {"exclude_pats": exclude} if exclude else {}
    res, _, _ = run_tests(settings, FULL_WT, None, to, failed, only_files=only, marker=marker, lock_held=True,
                          abort=abort, low_priority=low, **more)
    bad = [f for f in failed if only is None or f in only] or list(only or [])
    if res == "fail" and bad:
        r2, _, _ = run_tests(settings, FULL_WT, None, to, again, only_files=bad, marker=marker, lock_held=True,
                             abort=abort, low_priority=low)
        if r2 != "stopped":
            still = [f for f in bad if f in again] if r2 == "fail" else []
            return res, still, [f for f in bad if f not in still]
        res = r2
    return ("yield" if res == "stopped" and abort.is_set() and not os.path.exists(STOP_NOW) else res), [], []


def heavy_ids(st: dict) -> list[str]:
    """The tasks of mem_class heavy (QUEUE.json; mem_gate) that have a session running, sorted."""
    with STATE_LOCK:
        ids = {k for k, t in (st.get("tasks") or {}).items() if t.get("status") in RUNNING}
    try:
        with open(QUEUE_PATH, encoding="utf-8") as fh:
            tasks = json.load(fh).get("tasks") or [] if ids else []
    except (OSError, ValueError, AttributeError):
        return []
    return sorted({str(t.get("id")) for t in tasks if t.get("id") in ids and str(t.get("mem_class") or "") in ("heavy", "h")})


def heavy_running(st: dict) -> bool:
    """A task of mem_class heavy has a session running: the background suite pauses. Where its heavy work runs
    (Winder or this PC) is not in the run's state (a session may run a pyjob here, a local solve or a plain script),
    so the pause covers the whole session (pilot 12-21)."""
    return bool(heavy_ids(st))


WINDER_NOW: dict = {}               # {"key", "files": set} of the batch on Winder: this PC leaves those files alone
GH_NOW: dict = {}                   # the same for the batch on GitHub
GH_BRANCH = "gh-tests/slow"         # its request commits; .github/workflows/gh_tests.yml starts on a push there


def away_now(key: str, but: dict | None = None) -> set[str]:
    """The files of a waiting list running on Winder or GitHub now (`but`: not counting this one of the two)."""
    return {f for now in (WINDER_NOW, GH_NOW) if now is not but and now.get("key") == key for f in now.get("files") or ()}


def winder_key(st: dict, job: dict | None) -> str:
    """The name of one waiting list: a post-merge job, or (None) the full cycle under way."""
    return f"{job['sha']}|{','.join(job['ids'])}" if job else f"cycle|{(st.get('full_bg') or {}).get('started') or ''}"


def winder_note(st: dict, key: str, what: str) -> set[str]:
    """The files of a waiting list that passed on Winder or GitHub (what "ok"), or that one of them ran at all
    ("tried"), or that GitHub gave no answer for ("gh_none": it does not get them again)."""
    return set((((st.get("winder_suite") or {}).get(key)) or {}).get(what) or [])


def winder_left(st: dict, key: str, files: list[str]) -> list[str]:
    """`files` without those that passed on Winder or GitHub; the ones tried there that did not pass come first."""
    ok, tried = winder_note(st, key, "ok"), winder_note(st, key, "tried")
    return sorted((f for f in files if f not in ok), key=lambda f: f not in tried)


def winder_free(key: str, files: list[str]) -> list[str]:
    """`files` without those running on Winder or GitHub now."""
    busy = away_now(key)
    return [f for f in files if f not in busy]


def waiting_lists(settings: dict, st: dict) -> list[tuple[str, str, list[str], str]]:
    """(list key, commit, files, marker) of every list of waiting tests: the post-merge jobs, oldest first, then the
    cycle."""
    night = str(settings.get("nightly_marker") or "")
    lists = [(winder_key(st, j), j["sha"], j["files"], j["marker"]) for j in (st.get("post_merge") or [])]
    if (st.get("full_bg") or {}).get("todo"):
        lists.append((winder_key(st, None), main_sha(), st["full_bg"]["todo"], f"not {night}" if night else ""))
    return lists


def winder_pick(settings: dict, st: dict) -> tuple[str, str, list[str], str] | None:
    """(list key, commit, files, marker) of the next batch for Winder: the oldest post-merge job, then the cycle.
    Files already red on main stay here, and of the cycle those whose tests are to be timed here (measure_here). With
    GitHub on, the files it cannot run go to Winder first."""
    red, here, cycle = set(st.get("main_red") or []), gh_not_there(settings), winder_key(st, None)
    for key, sha, files, marker in waiting_lists(settings, st):
        tried, busy = winder_note(st, key, "tried"), set(BG_FULL.get("names") or []) | away_now(key, but=WINDER_NOW)
        busy |= measure_here(settings) if key == cycle else set()
        todo = [f for f in files if f not in tried and f not in red and f not in busy]
        todo.sort(key=lambda f: bool(here) and f not in here)
        if todo and sha:
            return key, sha, todo[:max(int(settings.get("winder_suite_batch") or 24), 1)], marker
    return None


def winder_is_away(settings: dict) -> bool:
    """Gabriel marked Winder as his for now (the FE runner's away file); no or an unreadable file means it is free."""
    try:
        with open(settings.get("winder_away_file") or "", encoding="utf-8") as f:
            return time.time() >= dt.datetime.fromisoformat(json.load(f)["from"]).timestamp()
    except (OSError, ValueError, KeyError, TypeError):
        return False


def suite_note(st: dict, key: str, sha: str, row: dict, now: dict, log: str, good: tuple[str, ...]) -> None:
    """One file's result from Winder or GitHub: a verdict in `good` takes it off its waiting list, any other one
    leaves it for this PC to judge."""
    try:        # what failed there and why: Winder's own logs are overwritten by the next batch
        with open(os.path.join(STATE, log), "a", encoding="utf-8", newline="\n") as fh:
            fh.write(json.dumps({"t": now_iso(), "sha": sha[:10], **row}) + "\n")
    except OSError:
        pass
    with STATE_LOCK:
        suite_mark(st, key, ["tried"] + (["ok"] if row["v"] in good else []), [row["file"]])
        now["files"] = set(now.get("files") or ()) - {row["file"]}
        if row["v"] not in good:
            w = dict(st.get("winder_unsettled") or {})
            w[row["file"]] = {"t": (w.get(row["file"]) or {}).get("t") or now_iso(), "v": row["v"], "sha": sha[:10]}
            st["winder_unsettled"] = w
        save_state_unlocked(st)


def suite_mark(st: dict, key: str, what: list[str], files: list[str]) -> None:
    """Add `files` to the notes `what` of a waiting list; the notes of lists that are gone are dropped (caller holds
    STATE_LOCK and saves)."""
    live = {winder_key(st, j) for j in (st.get("post_merge") or [])} | {winder_key(st, None), key}
    w = {k: v for k, v in (st.get("winder_suite") or {}).items() if k in live}
    d = {k: list(v) for k, v in (w.get(key) or {}).items()}
    for k in what:
        d[k] = sorted(set(d.get(k) or []) | set(files))
    w[key] = d
    st["winder_suite"] = w


def winder_suite_step(settings: dict, st: dict, stop: threading.Event) -> str:
    """One batch of waiting slow tests on Winder. Passes are written to st["winder_suite"][list]["ok"] as they come;
    this thread never edits the lists themselves nor marks main red. Returns idle / ran / error."""
    if winder_is_away(settings):
        return "idle"
    with STATE_LOCK:
        got = winder_pick(settings, st)
        if got:
            WINDER_NOW.update(key=got[0], files=set(got[2]))
    if not got:
        return "idle"
    key, sha, files, marker = got
    t0, seen, looked = time.time(), [], [0.0, False]

    def note(row: dict) -> None:
        seen.append(row)
        suite_note(st, key, sha, row, WINDER_NOW, "winder_suite.jsonl", ("pass", "none"))

    def stopping() -> bool:
        if time.time() - looked[0] > 10:
            looked[:] = [time.time(), winder_is_away(settings)]
        return looked[1] or stop.is_set() or os.path.exists(STOP) or os.path.exists(STOP_NOW)
    try:
        times = load_suite_times()
        extra = ""
        if float(settings.get("merge_quick_budget_s") or 0) > 0 and os.path.isfile(SLOW_EXTRA):
            with open(SLOW_EXTRA, encoding="utf-8") as f:
                extra = f.read()
        _, err = coord_module("winder_suite").run_batch(
            settings["winder_ssh_config"], sha, files, marker, extra, {f: 900 + 4 * times.get(f, 0.0) for f in files},
            int(settings.get("winder_suite_shards") or 3), stopping, note)
    finally:
        WINDER_NOW.clear()
    ok = [r for r in seen if r["v"] in ("pass", "none")]
    rest = [f"{r['file']} ({r['v']})" for r in seen if r not in ok]
    if seen or err:
        say(f"slow tests on Winder: {len(ok)} of {len(files)} file(s) of {sha[:10]} passed in {(time.time() - t0) / 60:.0f} min"
            + (f"; this PC judges {', '.join(rest)}" if rest else "") + (f"; {err}" if err else ""))
    return "error" if err and err != "stopped" else "ran"


def winder_suite_loop(settings: dict, st: dict, stop: threading.Event) -> None:
    """Winder's thread: a batch whenever slow tests wait, until the run stops."""
    while not (stop.is_set() or os.path.exists(STOP) or os.path.exists(STOP_NOW)):
        try:
            r = winder_suite_step(settings, st, stop)
        except Exception:
            import traceback
            say("slow tests on Winder: error (it pauses 10 min):\n" + traceback.format_exc()[-1500:])
            r = "error"
        stop.wait({"ran": 3, "idle": 30}.get(r, 600))


GH_NOT_THERE: dict = {}             # {"files": set}, read once from coord/gh_tests.py


def gh_not_there(settings: dict) -> set[str]:
    """The test files GitHub's machines cannot run in full (coord/gh_tests.py NOT_THERE); empty with gh_suite off."""
    if not settings.get("gh_suite"):
        return set()
    if "files" not in GH_NOT_THERE:
        GH_NOT_THERE["files"] = set(getattr(coord_module("gh_tests"), "NOT_THERE", None) or ())
    return GH_NOT_THERE["files"]


def gh_pick(settings: dict, st: dict) -> tuple[str, str, list[str]] | None:
    """(list key, commit, files) of the next batch for GitHub: the oldest waiting list with enough files it can run,
    on a commit already on origin/main (nothing else is ever sent there)."""
    red, here, cycle = set(st.get("main_red") or []), gh_not_there(settings), winder_key(st, None)
    for key, sha, files, _ in waiting_lists(settings, st):
        skip = (winder_note(st, key, "tried") | winder_note(st, key, "gh_none") | set(BG_FULL.get("names") or [])
                | away_now(key, but=GH_NOW) | red | here | (measure_here(settings) if key == cycle else set()))
        todo = [f for f in files if f not in skip]
        if sha and len(todo) >= max(int(settings.get("gh_suite_min_files") or 1), 1) \
                and git_out(MAIN, "merge-base", "--is-ancestor", sha, "origin/main")[0] == 0:
            return key, sha, todo[:200]
    return None


def gh_suite_step(settings: dict, st: dict, stop: threading.Event) -> str:
    """One batch of waiting slow tests on GitHub, as winder_suite_step: a pass there takes the file off its list,
    anything else is judged on this PC, and this thread never marks main red. A file without an answer goes to Winder
    or this PC. Returns idle / ran / error."""
    with STATE_LOCK:
        got = gh_pick(settings, st)
        if got:
            GH_NOW.update(key=got[0], files=set(got[2]))
    if not got:
        return "idle"
    key, sha, files = got
    t0 = time.time()

    def stopping() -> bool:
        return stop.is_set() or os.path.exists(STOP) or os.path.exists(STOP_NOW)
    try:
        times = load_suite_times()
        rows, err = coord_module("gh_tests").run_batch(MAIN, sha, files, GH_BRANCH, tool="origin/main",
                                                       seconds={f: times[f] for f in files if f in times}, stop=stopping)
        rows = [r for r in rows if r.get("file") in files]
        for r in rows:
            suite_note(st, key, sha, r, GH_NOW, "gh_suite.jsonl", ("pass",))
        if rows:        # it answered: what it left out does not go there again
            with STATE_LOCK:
                suite_mark(st, key, ["gh_none"], [f for f in files if f not in {r["file"] for r in rows}])
                save_state_unlocked(st)
    finally:
        GH_NOW.clear()
    rest = [f"{r['file']} ({r['v']})" for r in rows if r["v"] != "pass"]
    if rows or err != "stopped":
        say(f"slow tests on GitHub: {len(rows) - len(rest)} of {len(files)} file(s) of {sha[:10]} passed in "
            f"{(time.time() - t0) / 60:.0f} min" + (f"; this PC judges {', '.join(rest)}" if rest else "")
            + (f"; {err}" if err else ""))
    return "error" if err and err != "stopped" and not rows else "ran"


def gh_suite_loop(settings: dict, st: dict, stop: threading.Event) -> None:
    """GitHub's thread: a batch whenever enough slow tests wait, until the run stops."""
    while not (stop.is_set() or os.path.exists(STOP) or os.path.exists(STOP_NOW)):
        try:
            r = gh_suite_step(settings, st, stop)
        except Exception:
            import traceback
            say("slow tests on GitHub: error (it pauses 30 min):\n" + traceback.format_exc()[-1500:])
            r = "error"
        stop.wait({"ran": 3, "idle": 30}.get(r, 1800))


def slow_pending(st: dict) -> dict:
    """What the background tests have not run yet on main: {"files": test files waiting (post-merge jobs and the
    full cycle's chunks), "since": the oldest commit they wait on (10 chars), "nightly": the nightly-only tests wait}.
    Pilot 12-21: "main green" hid a slow test failing for three hours."""
    jobs = list(st.get("post_merge") or [])
    cyc = dict(st.get("full_bg") or {})
    files: set = set()
    olds = []       # (iso time, sha)
    for j in jobs:
        left = winder_left(st, winder_key(st, j), j.get("files") or [])
        if not left:
            continue
        files |= set(left)
        olds.append((str(j.get("t") or ""), str(j.get("sha") or "")))
    left = winder_left(st, winder_key(st, None), cyc.get("todo") or [])
    if left or cyc.get("night_todo"):
        files |= set(left)
        olds.append((str(cyc.get("started") or ""), str(cyc.get("sha0") or "")))
    olds = [o for o in olds if o[1]]
    return {"files": len(files), "since": min(olds)[1][:10] if olds else "", "nightly": bool(cyc.get("night_todo"))}


def main_words(st: dict) -> str:
    """main's test state in words, for the log, STATUS.md and live.json: red, green, or green on the quick tests only."""
    red = list(st.get("main_red") or [])
    if red:
        return f"RED ({len(red)} test file(s), MAIN_RED.md)"
    p = slow_pending(st)
    bad = len(st.get("winder_unsettled") or {})
    doubt = f"; {bad} file(s) did not pass on Winder or GitHub and wait for this PC's verdict" if bad else ""
    if not p["files"] and not p["nightly"]:
        return "green" + doubt
    what = f"{p['files']} files" + (" and the nightly-only tests" if p["nightly"] else "") if p["files"] else "the nightly-only tests"
    by = BG_PAUSE.get("by") or []
    return (f"green on the quick tests; slow tests pending since {p['since'] or '?'} ({what})"
            + (f", paused by {', '.join(by)} (heavy)" if by else "") + doubt)


def note_bg_pause(st: dict, heavy: list[str]) -> None:
    """One log line when the background tests start waiting for a heavy task (and have work), one when they go on."""
    by = BG_PAUSE.get("by") or []
    if heavy and heavy != by:
        if bg_full_pending(st):
            p = slow_pending(st)
            say(f"background tests paused by {', '.join(heavy)} (heavy)"
                + (f": {p['files']} slow test file(s) wait, since {p['since']}" if p["files"] else ""))
            BG_PAUSE.update(by=list(heavy), since=now_iso())
    elif not heavy and by:
        say(f"background tests go on ({', '.join(by)} no longer running)")
        BG_PAUSE.clear()


def post_merge_step(settings: dict, st: dict, abort: threading.Event, low: bool) -> str:
    """One chunk of the oldest post-merge job, on its own commit, in FULL_WT (TEST_LOCK held by the caller). A file
    that fails, and fails again alone, marks main red with the merge named (st["main_red_by"]). Returns ran / yield /
    stopped."""
    with STATE_LOCK:
        jobs = [dict(j) for j in (st.get("post_merge") or [])]
    job, who, sha = jobs[0], ", ".join(jobs[0]["ids"]), jobs[0]["sha"]
    git_out(FULL_WT, "checkout", "-f", "--detach", sha)
    red = set(st.get("main_red") or [])     # already red: an older merge's doing, the cycle re-checks those
    todo = [f for f in job["files"] if f not in red and os.path.isfile(os.path.join(FULL_WT, *f.split("/")))]
    key = winder_key(st, job)
    with STATE_LOCK:
        todo = winder_left(st, key, todo)
        free = winder_free(key, todo)
        if todo and not free:       # what is left runs on Winder now
            return "winder"
        chunk = budget_chunk(free, load_suite_times(), float(settings.get("full_bg_chunk_s") or 480))
        BG_FULL.update(names=chunk)
    res = "pass"
    if chunk:
        BG_FULL.update(sha=sha[:10], files=len(chunk), left=len(todo), of=len(job["files"]), since=now_iso(),
                       post_merge=job["ids"])
        res, still, flaky = bg_run_recheck(settings, chunk, job["marker"], abort, low)
        if res in ("yield", "stopped"):
            return res
        if flaky:
            say(f"post-merge slow tests of {who}: {', '.join(flaky)} failed in a chunk and passed alone (load-sensitive)")
        if still:
            with STATE_LOCK:
                st["main_red_by"] = dict(st.get("main_red_by") or {}, **{f: f"{who} ({sha[:10]})" for f in still})
            say(f"MAIN IS RED right after the merge of {who}: slow tests of {', '.join(still)} fail on {sha[:10]} "
                "(and again alone); they did not run in its quick merge")
            note_main_red(st, still, [], sha)
        if res not in ("pass", "fail"):
            job["tries"] = int(job.get("tries") or 0) + 1
            if job["tries"] < 2:
                say(f"post-merge slow tests of {who}: a chunk ended '{res}'; tried again later")
                with STATE_LOCK:
                    st["post_merge"] = [job] + jobs[1:]
                    save_state_unlocked(st)
                return "ran"
            say(f"post-merge slow tests of {who}: a chunk ended '{res}' twice; left to the full cycle: {', '.join(chunk)}")
    job.pop("tries", None)
    job["files"] = [f for f in todo if f not in chunk]
    with STATE_LOCK:
        st["post_merge"] = ([job] if job["files"] else []) + jobs[1:]
        save_state_unlocked(st)
    if not job["files"]:
        say(f"post-merge slow tests of {who} on {sha[:10]}: done" + ("" if res in ("pass", "fail") else f" ({res})"))
    return "ran"


def settle_due(settings: dict, st: dict) -> str:
    """The file that did not pass on Winder and has waited longest for this PC's verdict, or ''. Files already red on
    main are bg_red_recheck's."""
    red = set(st.get("main_red") or [])
    w = {f: d for f, d in dict(st.get("winder_unsettled") or {}).items() if f not in red}
    return min(w, key=lambda f: (w[f].get("t") or "", f)) if w else ""


def settle_late(settings: dict, st: dict, f: str) -> bool:
    """`f` has waited over winder_settle_max_wait_s: it no longer gives way to merges or a heavy task."""
    try:
        t = dt.datetime.fromisoformat(st["winder_unsettled"][f]["t"]).timestamp()
    except (KeyError, TypeError, ValueError):
        return False
    return time.time() - t > float(settings.get("winder_settle_max_wait_s") or 5400)


def settle_step(settings: dict, st: dict, f: str, sha: str, abort: threading.Event, low: bool) -> str:
    """One file that did not pass on Winder, judged here on main as it is now (FULL_WT, TEST_LOCK held): the waiting lists
    it came from can be dropped or give way for hours, and its failure went unseen (12-22: three red files under a
    "green" main). Fails twice: main is red. Passes: settled, and off every waiting list."""
    night = str(settings.get("nightly_marker") or "")
    res, still, flaky = "pass", [], []
    if os.path.isfile(os.path.join(FULL_WT, *f.split("/"))):
        BG_FULL.update(sha=sha[:10], files=1, left=len(st.get("winder_unsettled") or {}), of=1, since=now_iso(), names=[f])
        res, still, flaky = bg_run_recheck(settings, [f], f"not {night}" if night else "", abort, low)
    if res in ("yield", "stopped"):
        return res
    if res not in ("pass", "fail"):
        still = [f]         # no verdict (a timeout) is not a pass
    if still:
        note_main_red(st, still, [], sha)
    with STATE_LOCK:
        w = dict(st.get("winder_unsettled") or {})
        w.pop(f, None)
        st["winder_unsettled"] = w
        if not still:
            for k, d in (st.get("winder_suite") or {}).items():
                if f in (d.get("tried") or []):
                    d["ok"] = sorted(set(d.get("ok") or []) | {f})
        save_state_unlocked(st)
    say(f"{f} did not pass on Winder or GitHub; here on main {sha[:10]} it " + (f"FAILS ({res})" if still else
        "passes" + (" when run alone" if flaky else "")) + f"; {len(w)} more to settle")
    return "ran"


def bg_full_pending(st: dict) -> bool:
    """The background full suite has work: a cycle under way, or main moved since the last cycle (or green full run)."""
    cyc = st.get("full_bg") or {}
    if cyc.get("todo") or cyc.get("night_todo") or st.get("post_merge") or st.get("winder_unsettled"):
        return True
    sha = main_sha()
    return bool(sha) and sha not in (cyc.get("last_sha"), st.get("green_sha"))


def collect_test_files(settings: dict, cwd: str) -> list[str] | None:
    """Every test file pytest collects in `cwd`, or None when the collection is not clean."""
    rc, out, err, flag = run_proc([settings["python"], "-m", "pytest", "--collect-only", "-qq", "-p", "no:cacheprovider"],
                                  cwd, 900, compute_env(settings),
                                  extend=progress_watch(settings, "background full suite collection", cwd, record=False))
    files: list[str] = []
    for line in out.splitlines():
        m = re.match(r"^(\S.*?\.py): (\d+)$", line.strip())
        if m and m.group(1).replace("\\", "/") not in files:
            files.append(m.group(1).replace("\\", "/"))
    return files if flag == "ok" and rc == 0 and files else None


BG_WT_FAILS = [0]       # times in a row FULL_WT could not be made: tried again after 20 s, from the fifth every 10 min


def bg_full_step(settings: dict, st: dict) -> str:
    """One chunk of the background full suite on main, in FULL_WT, holding TEST_LOCK (taken only when nobody waits
    for tests). A cycle collects every test file at the main of its start, longest first (the slow files quick merges
    skip come early), and runs them a chunk at a time on the main of the moment; a failing file is run again alone
    (a test timed out by load passes there) and, red again, marks main red. Returns busy / idle / ran / stopped.
    Audit 12-21: post-merge jobs (queue_post_merge) come first; a new cycle starts once a day with
    `full_bg_nightly_at`; with `nightly_marker` the chunks leave the nightly-only tests out and the cycle ends with
    them in one process at normal priority with PX2_RUN_NIGHTLY=1, only while pc_idle (Gabriel 12-21: test_perf and
    test_toy_perf on an idle PC or at night; the 1.15 limit unchanged); chunks run at BELOW_NORMAL
    (`full_bg_low_priority`), pause while a heavy task runs, and give way at once to a merge or a TEST_LOCK waiter
    (`bg_yield_to_tests`): the run is killed and its files stay on the queue ("busy")."""
    heavy = heavy_ids(st)
    note_bg_pause(st, heavy)
    settle = settle_due(settings, st)
    late = bool(settle) and settle_late(settings, st, settle)
    if late and heavy:      # one test file beside a heavy task, only with memory to spare
        m = free_memory_gb()
        late = bool(m) and min(m) >= float(settings.get("winder_settle_min_free_gb") or 4)
    if (tests_busy() or heavy) and not late or not TEST_LOCK.acquire(blocking=False):
        return "busy"
    yield_on = bool(settings.get("bg_yield_to_tests", True))
    cond = [(lambda: False) if late else (lambda: (yield_on and bg_should_yield()) or heavy_running(st))]
    abort, done = bg_watch(lambda: cond[0]())
    low = bool(settings.get("full_bg_low_priority", True))
    night = str(settings.get("nightly_marker") or "")
    try:
        if not os.path.isdir(FULL_WT):
            rc, out = git_out(MAIN, "worktree", "add", "--detach", FULL_WT, "main")
            if rc != 0:     # one git hiccup must not end the background tests for the whole run (seen in T70, 12-22)
                BG_WT_FAILS[0] += 1
                say(f"background full suite: cannot make {FULL_WT} (try {BG_WT_FAILS[0]}): {out[-300:]}")
                return "busy" if BG_WT_FAILS[0] < 5 else "error"
            BG_WT_FAILS[0] = 0
        sha = main_sha()
        with STATE_LOCK:
            cyc = dict(st.get("full_bg") or {})
        git_out(FULL_WT, "checkout", "-f", "--detach", sha)
        times = load_suite_times()
        at = st.get("main_red_at") or {}
        due = [f for f in (st.get("main_red") or []) if at.get(f) != sha]
        if due and not pc_idle(st):     # a file with nightly-only tests is judged with them, on an idle PC
            due = [f for f in due if f not in nightly_files(settings)]
        starts = not cyc.get("todo") and sha not in (cyc.get("last_sha"), st.get("green_sha")) and nightly_due(settings, cyc)
        if due and not starts:          # main moved since they were judged: the red files first, also with no cycle open
            # (01-01: a false red stood all day, because only an open cycle re-checked it); a new cycle starts with them
            return bg_red_recheck(settings, st, sha, due, abort)
        if settle:
            r = settle_step(settings, st, settle, sha, abort, low)
            return "busy" if r == "yield" else r
        if st.get("post_merge"):        # the newest merges' slow tests, each on its own commit, before any cycle chunk
            r = post_merge_step(settings, st, abort, low)
            if r == "yield":
                say("post-merge slow tests: gave way to a merge or a test run; the chunk goes back on the queue")
                return "busy"
            return "busy" if r == "winder" else r
        if not cyc.get("todo") and not cyc.get("night_todo"):
            if sha in (cyc.get("last_sha"), st.get("green_sha")):
                return "idle"
            if not nightly_due(settings, cyc):      # one cycle a day (full_bg_nightly_at)
                return "idle"
            files = collect_test_files(settings, FULL_WT)
            if files is None:
                say(f"background full suite: the tests of main {sha[:10]} do not collect cleanly; skipped until main moves")
                cyc.update(last_sha=sha, todo=[])
                with STATE_LOCK:
                    st["full_bg"] = cyc
                    save_state_unlocked(st)
                return "ran"
            red = set(st.get("main_red") or [])
            files.sort(key=lambda f: (f not in red, -times.get(f, 0.0)))     # the red files first, then longest first
            cyc = {"sha0": sha, "started": now_iso(), "t0": time.time(), "n": len(files), "todo": files, "red": [],
                   "flaky": [], "last_sha": cyc.get("last_sha", ""), "chunks": 0}
            say(f"background full suite: {len(files)} test files of main {sha[:10]}, a chunk at a time between merges")
        rs, mk = settings, (f"not {night}" if night else "")
        if cyc.get("night_todo"):       # the nightly-only tests, the cycle's last run
            if not pc_idle(st):
                return "busy"
            cond[0] = lambda: not pc_idle(st)
            chunk, here, mk = [], None, night
            rs, low = dict(settings, suite_shards=1, suite_shards_max=0, _run_nightly=True), False
        else:
            key = winder_key(st, None)
            with STATE_LOCK:
                cyc["todo"] = winder_left(st, key, cyc["todo"])
                free = winder_free(key, cyc["todo"])
                if cyc["todo"] and not free:        # what is left runs on Winder now
                    return "busy"
                chunk = budget_chunk(free, times, float(settings.get("full_bg_chunk_s") or 480))
                BG_FULL.update(names=chunk)
            here = [f for f in chunk if os.path.isfile(os.path.join(FULL_WT, *f.split("/")))]
        what = f"nightly-only tests (-m {night})" if here is None else "a chunk"
        BG_FULL.update(sha=sha[:10], files=len(here or []), left=len(cyc["todo"]), of=cyc["n"], since=now_iso())
        t_run = time.time()
        res, still, flaky = (("pass", [], []) if here == [] else bg_night_spread(settings, rs, mk, abort)
                             if here is None and settings.get("nightly_spread") else bg_run_recheck(rs, here, mk, abort, low))
        if res == "yield":
            say(f"background full suite: {what} gave way to a merge, a test run or a session after "
                f"{time.time() - t_run:.0f} s; it stays on the queue")
            return "busy"
        if res == "stopped":
            return "stopped"
        if flaky:
            say(f"background full suite: {', '.join(flaky)} failed in {what} and passed alone (load-sensitive, not red)")
            cyc["flaky"] = sorted(set(cyc["flaky"]) | set(flaky))
        still = still or (["(nightly-only tests)"] if res == "fail" and not flaky else [])
        if still:
            cyc["red"] = sorted(set(cyc["red"]) | set(still))
            if [f for f in still if not f.startswith("(")]:
                note_main_red(st, [f for f in still if not f.startswith("(")], [], sha)
        if res not in ("pass", "fail"):
            cyc["tries"] = cyc.get("tries", 0) + 1
            if cyc["tries"] < 2:
                say(f"background full suite: {what} ended '{res}' ({', '.join(chunk[:3])}{' ...' if len(chunk) > 3 else ''}); tried again later")
                with STATE_LOCK:
                    st["full_bg"] = cyc
                    save_state_unlocked(st)
                return "ran"
            say(f"background full suite: {what} ended '{res}' twice; left out of this cycle: {', '.join(chunk) or what}")
            cyc["red"] = sorted(set(cyc["red"]) | ({f"{f} ({res})" for f in chunk} or {f"{what} ({res})"}))
        cyc.pop("tries", None)
        nf = nightly_files(settings)        # judged by the run that runs their nightly-only tests, not by a day's chunk
        judged = (nf if not any(f.startswith("(") for f in still) else set()) if here is None else set(here) - nf
        back = [f for f in (st.get("main_red") or []) if f in judged and f not in still and res in ("pass", "fail")]
        if back:
            clear_main_red(st, back, sha)
        cyc["todo"] = [f for f in cyc["todo"] if f not in chunk]
        cyc["chunks"] = cyc.get("chunks", 0) + 1
        cyc["night_todo"] = bool(night) and not cyc["todo"] and here is not None
        if cyc["night_todo"]:
            say(f"background full suite: every chunk of main {cyc['sha0'][:10]} ran; the nightly-only tests (-m {night}) "
                "run next, alone, once the PC is idle")
        elif not cyc["todo"]:
            mins = (time.time() - float(cyc.get("t0") or time.time())) / 60
            cyc["last_sha"] = cyc["sha0"]
            with STATE_LOCK:
                if not cyc["red"] and not st.get("main_red"):
                    st["green_sha"] = cyc["sha0"]
                    st["merges_since_full"] = 0
            if not cyc["red"]:
                say(f"background full suite: green, {cyc['n']} test files from main {cyc['sha0'][:10]} in {cyc['chunks']} "
                    f"chunk(s), {mins:.0f} min" + (f" (load-sensitive: {', '.join(cyc['flaky'])})" if cyc["flaky"] else ""))
            else:
                say(f"background full suite: done with main {cyc['sha0'][:10]} in {mins:.0f} min; red: {', '.join(cyc['red'])}")
        with STATE_LOCK:
            st["full_bg"] = cyc
            save_state_unlocked(st)
        return "ran"
    finally:
        done.set()
        BG_FULL.clear()
        TEST_LOCK.release()


def bg_full_loop(settings: dict, st: dict, stop: threading.Event) -> None:
    """The background full suite's thread: a chunk whenever the tests are free, until the run stops."""
    while not (stop.is_set() or os.path.exists(STOP) or os.path.exists(STOP_NOW)):
        try:
            r = bg_full_step(settings, st)
        except Exception:
            import traceback
            say("background full suite error (it pauses 10 min):\n" + traceback.format_exc()[-1500:])
            r = "error"
        if r == "stopped":
            return
        stop.wait({"ran": 3, "busy": 20, "idle": 30}.get(r, 600))


def train_culprit(settings: dict, cars: list[tuple[dict, str]], failed_files: list[str]) -> dict | None:
    """The suite failed on a train of several tasks: which one? The failing test files are run again on main plus
    the first task, then plus the second, and so on: the first step where they fail names the task. None when that
    does not answer (no failing file known, they pass at every step, a timeout): the caller then tests the tasks one
    at a time, as before the train.
    A step that fails is run again alone (run_targeted's retry: both test locks held, only the failing tests), and
    only a second failure names the task. A step that passes the second time was load-sensitive: it is logged in
    run2_state/load_sensitive.jsonl like a targeted retry and the search goes on to the next task."""
    for task, sha in cars:
        git_out(MERGE_WT, "checkout", "-f", "--detach", sha)
        here = [f for f in failed_files if os.path.isfile(os.path.join(MERGE_WT, *f.split("/")))][:40]
        if not here:        # the failing files came with a later task
            continue
        res, _, _ = run_targeted(dict(settings, targeted_retry_alone=True), MERGE_WT, " ".join(here),
                                 settings["targeted_timeout_s"])
        if res == "fail":
            return task
        if res != "pass":
            return None
    return None


def merge_smoke(settings: dict, st: dict, ids: list[str], sha: str, affected: list[str]) -> tuple[str, str, list[str]]:
    """The browser smoke step of a merge whose quick run passed (audit 12-21, a02 F3: 15 of 21 red files of Run 3
    were browser files no merge ran): the tests merge_smoke_ids picks, serially in the merge worktree, as targeted
    tests (a failure is believed only after a run alone, targeted_retry_alone). A test that still fails is run on
    main: failing there too, main is red (noted) and this train is not blamed for it. Returns (pass / fail / timeout /
    stopped, the text for the card, the failing test files for the culprit search)."""
    smoke, cap = merge_smoke_ids(settings, MERGE_WT, affected, TEST_TIMES)
    if not smoke:
        return "pass", "", []
    mk = f"not {settings['nightly_marker']}" if settings.get("nightly_marker") else ""
    head = f"browser smoke for {', '.join(ids)}: {len(smoke)} test(s), about {cap:.0f} s expected"
    say(head + ": " + " ".join(smoke))
    MERGE_NOW["phase"] = "browser smoke tests"
    res, secs, tail = run_targeted(settings, MERGE_WT, " ".join(smoke), settings["suite_timeout_s"], marker=mk)
    if res != "fail":
        return res, f"{tail}\n{head}: {res} in {secs:.0f} s", []
    bad = failed_ids(full_output(tail), smoke)
    MERGE_NOW["phase"] = "checking whether main is already red (smoke)"
    git_out(MERGE_WT, "checkout", "-f", "--detach", "main")
    here = [n for n in bad if os.path.isfile(os.path.join(MERGE_WT, *n.split("::", 1)[0].split("/")))]
    r_main, _, t_main = run_tests(settings, MERGE_WT, " ".join(here), settings["suite_timeout_s"], marker=mk) \
        if here else ("pass", 0.0, "")
    git_out(MERGE_WT, "checkout", "-f", "--detach", sha)
    on_main = failed_ids(full_output(t_main), here) if r_main == "fail" else []
    if on_main:         # failing on main too: not this train's doing
        note_main_red(st, sorted({n.split("::", 1)[0] for n in on_main}), ids)
        bad = [n for n in bad if n not in on_main]
        if not bad:
            return "pass", "", []
    return "fail", f"{tail}\nfailing with this train (not on main): {', '.join(bad)}\n{head}: fail in {secs:.0f} s", \
        sorted({n.split("::", 1)[0] for n in bad})


def merge_train(settings: dict, st: dict, tasks: list[dict]) -> list[str]:
    """One pass in the merge worktree for these waiting tasks (caller holds MERGE_LOCK). Returns the ids that got a
    verdict (done, rework, merge_retry, needs_human ...); the others keep waiting. The first task always gets one."""
    settings = dict(settings, _browser_priority=True)
    if not os.path.isdir(MERGE_WT):
        rc, out = git_out(MAIN, "worktree", "add", "--detach", MERGE_WT, "main")
        if rc != 0:
            park(st, tasks[0]["id"], "Cannot create the merge worktree", out)
            return [tasks[0]["id"]]
    git_out(MERGE_WT, "merge", "--abort")
    git_out(MERGE_WT, "checkout", "-f", "--detach", "main")
    settled: list[str] = []
    cars: list[tuple[dict, str]] = []       # (task, the commit with main and every task up to this one)
    TARGETED_SKIPPED.clear()
    MERGE_NOW.update(train=[], waiting=[t["id"] for t in tasks], since=now_iso(), phase="merging")
    for task in tasks:
        how = train_join(settings, st, task, alone=not cars)
        if how == "settled":
            settled.append(task["id"])
        elif how == "in":
            cars.append((task, git_out(MERGE_WT, "rev-parse", "HEAD")[1]))
            MERGE_NOW["train"] = [t["id"] for t, _ in cars]
        else:           # put off: it goes first in the next train (pick_train), judged against main
            with MERGE_WAIT_LOCK:
                if task["id"] not in MERGE_FRONT:
                    MERGE_FRONT.append(task["id"])
        if os.path.exists(STOP_NOW):
            break
    if not cars:
        return settled
    ids = [t["id"] for t, _ in cars]
    sha = cars[-1][1]
    if len(cars) > 1:
        say(f"merge train: {', '.join(ids)} merged together, one test run for all")
    bg_full = bool(settings.get("full_suite_background"))       # the full suite runs on main in the background
    periodic_full = not bg_full and st["merges_since_full"] + len(cars) >= settings["full_suite_every"]
    tier3_full = bool(settings.get("tier3_always_full", True)) and any(t["tier"] == 3 for t, _ in cars)
    need_full = tier3_full or periodic_full
    affected_on = bool(settings.get("merge_affected_only"))
    quick = "" if need_full else str(settings.get("merge_quick_marker") or "")
    res, suite_s, tail, failed_files = "pass", 0.0, "", []
    light, affected_ran, browser_skipped, complete_full = False, False, False, False
    smoke_on, post_files = False, []      # post_files: the affected files whose slow tests run right after the merge
    # The files that failed these tasks' last merge run go first, alone: still red, the whole set is not run to learn it
    # again. A pass (or a file red on main too) only lets the whole set start: a merge still has to pass all of it.
    first, first_red = last_red(st, ids) if need_full or affected_on else [], False
    if first:
        say(f"{', '.join(ids)}: the {len(first)} test file(s) that failed last time run first: {' '.join(first[:8])}")
        MERGE_NOW["phase"] = "the tests that failed last time"
        res, suite_s, tail = run_tests(settings, MERGE_WT, None, settings["suite_timeout_s"], failed_files, only_files=first,
                                       marker=merge_quick_expr(settings, False)[0] if quick else "")    # as the whole set
        if res == "fail" and failed_files and settings.get("merge_quick_marker"):
            on_main = red_on_main(settings, failed_files)
            git_out(MERGE_WT, "checkout", "-f", "--detach", sha)
            if on_main:
                note_main_red(st, on_main, ids)
                failed_files[:] = [f for f in failed_files if f not in on_main]
                res = "fail" if failed_files else "pass"
        first_red = res == "fail"
        if res == "pass":
            failed_files.clear()
            tail = ""
    if res == "pass" and (need_full or affected_on):
        # Light merge: the train only adds docs and CAD paperwork, so the tests that read those replace the full suite.
        # Same verdicts as the full suite: a failure goes to rework (or, in a train, to the search for the culprit,
        # which with no failing file list falls back to the first task alone), a timeout is not judged.
        changes = {t["id"]: branch_changes(st["tasks"][t["id"]]["branch"]) for t, _ in cars}
        light, why = light_merge_decision(light_paths_setting(settings), changes)
        paths = sorted({p for rows in changes.values() for _, p in rows})
        if quick:       # - the nightly-only tests; the browser smoke tests after it for UI/twin/toy paths
            quick, smoke_on = merge_quick_expr(settings, browser_needed(settings, paths))
        if not light and len(cars) == 1 and light_paths_setting(settings) and docs_only_paths(paths):     # [] = off
            light, why = True, f"docs only ({len(paths)} file(s): {', '.join(paths[:4])}{' ...' if len(paths) > 4 else ''})"
        if light:
            tl = light_merge_tests(MERGE_WT, [t for t, _ in cars], paths)
            head = f"light merge of {', '.join(ids)}: {why}; {len(tl)} test file(s) instead of the full suite"
            say(head + ": " + " ".join(tl))
            MERGE_NOW["phase"] = "light merge tests"
            res, suite_s, tail = run_tests(settings, MERGE_WT, " ".join(tl), settings["suite_timeout_s"])
            tail = f"{tail}\n{head}: {res} in {suite_s:.0f} s"     # the summary goes last, as in the full suite's text
        else:
            tl_aff, aff_why = (None, "")
            if affected_on and not need_full:
                tl_aff, aff_why = affected_merge_tests(MERGE_WT, [t for t, _ in cars], changes, settings)
            if (tl_aff is not None and len(cars) == 1 and settings.get("merge_skip_rerun_targeted")
                    and cars[0][0]["id"] not in TARGETED_SKIPPED):     # not run at merge: they stay in this run
                own = {x for x in str(cars[0][0].get("tests") or "").split() if "::" not in x} - set(LIGHT_MERGE_ALWAYS)
                skip = [f for f in tl_aff if f in own]
                if skip:        # just run in full on this very merge (train_join), minus the audit and facts files
                    tl_aff = [f for f in tl_aff if f not in own]
                    aff_why += f", {len(skip)} of them the task's own targeted files, already run in full"
            if tl_aff is not None:
                affected_ran = True
                post_files = list(tl_aff) if quick else []
                if smoke_on:
                    aff_why += ", then the browser smoke tests"
                rem_full = max(int(settings["full_suite_every"]) - (st["merges_since_full"] + len(cars)), 0)
                head = (f"affected merge of {', '.join(ids)}{f' (-m {quick!r})' if quick else ''}: {aff_why}; "
                        + ("full suite in the background" if bg_full else f"full suite in {rem_full} merge(s)"))
                say(head + ": " + " ".join(tl_aff[:12]) + (" ..." if len(tl_aff) > 12 else ""))
                MERGE_NOW["phase"] = "affected tests"
                res, suite_s, tail = run_tests(settings, MERGE_WT, None, settings["suite_timeout_s"],
                                               failed_files, only_files=tl_aff, marker=quick)
                tail = f"{tail}\n{head}: {res} in {suite_s:.0f} s"
            else:
                bpats = pattern_list(settings.get("browser_test_paths"))
                skip_browser = (bool(settings.get("browser_gate")) and not periodic_full
                                and bool(bpats) and not browser_needed(settings, paths))
                exclude_pats = bpats if skip_browser else None
                browser_skipped = skip_browser
                complete_full = not skip_browser and not quick
                reason = aff_why if (affected_on and not need_full and aff_why) else why
                gate_note = (" (browser tests gated)" if skip_browser else "") + (f" (-m {quick!r})" if quick else "")
                say(f"full suite for {', '.join(ids)}{gate_note}: {reason}")
                MERGE_NOW["phase"] = "full suite"
                res, suite_s, tail = run_tests(settings, MERGE_WT, None, settings["suite_timeout_s"],
                                               failed_files, exclude_pats=exclude_pats, marker=quick)
    what = "the tests that failed last time" if first_red else "light merge tests" if light else ("affected tests" if affected_ran else "full suite")
    red: list[str] = []
    if res == "fail" and failed_files and settings.get("merge_quick_marker") and not first_red:
        # Quick runs leave slow tests out, so main can turn red unseen and the next full run would blame whoever is
        # in that train. The failing files are run on main alone first: those red there are not this train's fault.
        MERGE_NOW["phase"] = "checking whether main is already red"
        red = red_on_main(settings, failed_files)
        git_out(MERGE_WT, "checkout", "-f", "--detach", sha)
        if red:
            note_main_red(st, red, ids)
            failed_files[:] = [f for f in failed_files if f not in red]
            if not failed_files:
                res, tail = "pass", f"{tail}\nevery failing file fails on main too ({', '.join(red)}): not this train's doing"
    if res == "pass" and affected_ran and smoke_on:
        s_res, s_tail, s_files = merge_smoke(settings, st, ids, sha, post_files)
        if s_res != "pass":
            res, what, tail = s_res, "browser smoke tests", f"{tail}\n{s_tail}"
            failed_files[:] = s_files
    if res == "fail":
        # the whole run's own summary line is kept, and said again when only its red files ran: they are not all it tested
        whole = [st["tasks"][k].get("merge_red_run") or "" for k in ids] if first_red else (TEST_SUMMARY_RX.findall(tail) or [""])[-1:]
        whole = next((x for x in whole if x), "")
        if first_red and whole:
            tail += f"\nThe last whole run, before this one of its red files:\n{whole}"
        # only on the task that is sent back: an innocent car would run the culprit's red files once more for nothing
        red_note = dict(merge_red=list(failed_files)[:40], merge_red_run=whole[:300])
    if res == "fail" and len(cars) == 1:
        update_task(st, ids[0], **red_note)
        merge_failed(st, ids[0], what, tail)
        return settled + ids
    if res == "fail":
        MERGE_NOW["phase"] = "finding the task that broke the suite"
        bad = train_culprit(settings, cars, failed_files)
        if bad is None:     # no clear answer: the first task alone, exactly as before the train; the others wait
            say(f"merge train: the suite fails with {', '.join(ids)} together and no single task explains it; testing {ids[0]} alone")
            return settled + merge_train(settings, st, [cars[0][0]])
        ahead = ids[:ids.index(bad["id"])]
        rest = [t for t, _ in cars if t["id"] != bad["id"]]
        say(f"merge train: the suite fails because of {bad['id']}; it goes back to rework, the others are tested again without it"
            + (f" ({', '.join(t['id'] for t in rest)}, no new arrival)" if rest else ""))
        update_task(st, bad["id"], **red_note)
        merge_failed(st, bad["id"], what, tail,
                     (f"(Merge train: the failing test files pass on main with {', '.join(ahead)} and fail once your branch "
                      f"is added. {', '.join(ahead)} went ahead of you and may be on main by now: run `git merge main` on "
                      "your branch first.)\n" if ahead else
                      "(Merge train: the failing test files were run again with only your branch on main, and fail there.)\n"))
        # Only the remaining cars of this train are tested again, now: a task that arrived meanwhile waits for the
        # next train, so the innocent cars are not delayed again by a newcomer (12-17).
        return settled + [bad["id"]] + (merge_train(settings, st, rest) if rest else [])
    if res != "pass":
        for k in ids:
            merge_not_judged(settings, st, k, res, tail)
        return settled + ids
    rc, out = git_out(MAIN, "merge", "--ff-only", sha)
    if rc != 0:            # main moved, or Gabriel has uncommitted edits in the same files: his work wins, we wait
        for k in ids:
            tries = st["tasks"][k]["merge_tries"] + 1
            if tries > settings["merge_retries"]:
                park(st, k, f"{k}: main would not fast-forward {tries} times (audit pass kept)", out, park_from="merge_queue")
            else:
                update_task(st, k, status="merge_retry", merge_tries=tries,
                            retry_after=time.time() + settings["merge_retry_wait_s"], rework_notes=f"main not fast-forwarded: {out[-400:]}")
        return settled + ids
    complete_full = complete_full and not red     # main is red: this was not a green full run
    with STATE_LOCK:
        st["merges_since_full"] = 0 if complete_full else st["merges_since_full"] + len(cars)
        if complete_full:
            st["green_sha"] = sha
            if st.pop("main_red", None):        # a full run passed: main is green again
                st.pop("main_red_sha", None)
                st.pop("main_red_at", None)
                st.pop("main_red_by", None)
                try:
                    os.remove(os.path.join(STATE, "MAIN_RED.md"))
                except OSError:
                    pass
        for k in ids:
            st["tasks"][k].update(status="done", suite_s=suite_s, rework_notes="", audit_text="", park_from="", merge_red=[], updated=now_iso())
        save_state_unlocked(st)
    git_out(MERGE_WT, "checkout", "-f", "--detach", "main")
    if post_files and bg_full and settings.get("post_merge_slow"):
        queue_post_merge(settings, st, sha, ids, post_files, smoke_on)
    start_merge_prewarm(settings, sha)      # background, low priority, one at a time: never waits here
    push(settings, "main", *(st["tasks"][k]["branch"] for k in ids))
    words = main_words(st)
    for (t, car_sha) in cars:
        say(f"{t['id']} merged into main ({car_sha[:10]})" + ("" if words == "green" else f"; main {words}"))
    return settled + ids


def preflight(settings: dict, st: dict) -> bool:
    """The full suite must be green on `main` before the first merge is judged against it."""
    _, head = git_out(MAIN, "rev-parse", "main")
    if st.get("green_sha") == head:
        return True
    if not os.path.isdir(MERGE_WT):
        git_out(MAIN, "worktree", "add", "--detach", MERGE_WT, "main")
    git_out(MERGE_WT, "merge", "--abort")
    git_out(MERGE_WT, "checkout", "-f", "--detach", "main")
    say("preflight: full suite on main ...")
    res, secs, tail = run_tests(settings, MERGE_WT, None, settings["suite_timeout_s"])
    say(f"preflight: {res} in {secs} s")
    if res != "pass":
        print(tail)
        return False
    with STATE_LOCK:
        st["green_sha"] = head
        save_state_unlocked(st)
    return True


# ---------------------------------------------------------------- one task
# ---------------------------------------------------------------- sessions: hooks, resume, audit tiers, guards (audit 12-21, P-C)
SESSION_DEFAULTS = {
    # Worker hooks (run2/hooks/, passed with --settings): a pytest budget per session and no full targeted list from
    # a builder (pytest_budget.py), no edit of a protected or frozen path (protect_paths.py). A task's
    # "test_budget_min" raises or lowers its budget; 0 = no budget. "hook_python" = "" runs them with run2's Python.
    "worker_hooks": True, "test_budget_min": 20, "hook_python": "",
    # Frozen files (DESIGN_LOCK: "Frozen files stay frozen"), refused like protected_paths but kept apart so a
    # QUEUE.json that sets its own protected_paths keeps them. Globs as light_merge_paths.
    "frozen_paths": ["**/frozen_*", "**/cad_baseline*", "**/2026-11-29_baseline.json",
                     "docs/ballistics/**/*_frozen_2026_11_29*"],
    # CAD files that must never change (needs_sw tasks are checked after their session), path under cad_dir: SHA-256.
    # {} = the live list in run2/frozen_cad.json, read at every check (1 January: a re-saved nut needs no restart).
    "frozen_cad_sha256": {},
    # A REWORK verdict, failed targeted tests, a missing result block, a protected-file revert or a hidden CAD
    # refusal resume the builder's own session (same worktree) instead of a cold start (median 13 min to the first
    # edit). Fresh when the session is gone, ran elsewhere, or its context is above resume_max_context tokens.
    "builder_resume": True, "resume_max_context": 240000,
    # The main conversation's prompt-cache lifetime ("5m" or "1h"; "" leaves Claude Code's default).
    "prompt_cache_ttl": "1h",
    # Sessions on Winder's read-only SolidWorks lane (session_env WINDER_SW_READ_ONLY=1) may not call this PC's
    # SolidWorks MCP server: its tools are disallowed ("" = not blocked).
    "local_sw_mcp": "mcp__solidworks",
    # The pytest hook refuses a new test run when less than this many minutes are left before the session ceiling
    # (TRIG-INSERT 12-21: the 180 min ceiling killed a browser test that takes 14 min alone). 0 = off.
    "long_test_guard_min": 15,
    # A targeted run before audit leaves out these tests (pytest -m; "" = none).
    "pre_audit_marker": "not nightly",
    # An auditor's own commit that only fixes text (docs, handoff, comments, a test file renamed to the task's list)
    # in at most this many added and this many removed lines is a PASS with a minor fix (Gabriel 12-21); 0 = off.
    "audit_text_fix_lines": 10,
    # Audit tiers (lead's decision 12-21, a measured trial; False = every Tier 2/3 task is audited as before).
    # A Tier 2 task whose changes all match audit_auto_paths, that records no facts, adds no number with a unit to a
    # .md file, is not needs_sw and has no guard flag, merges on tests alone. Every skip is logged (audit_skips.jsonl).
    "audit_tiers": False,
    "audit_auto_paths": ["px2_twin/web/**/*.js", "px2_twin/web/**/*.css", "px2_twin/web/**/*.html", "docs/**/*.md",
                         "tests/**/*.py", "**/test_*.py", "run2/coord/**"],
    # No second audit after a PASS when the branch only merged main (clean merges) or changed these paths since.
    "reaudit_skip": True,
    "reaudit_skip_paths": ["tests/**", "**/test_*.py", "**/conftest.py", "tools/**"],
    "reaudit_never_paths": ["tools/fe/**", "tools/cad_*", "tools/sw/**", "tools/drift.py", "tools/mesh_pipeline.py",
                            "tools/step_gmsh.py"],
}
DEFAULTS.update(SESSION_DEFAULTS)
HOOKS_DIR = os.path.join(HERE, "hooks")
WORKER_SETTINGS_LOCK = threading.Lock()
NUMBER_UNIT_RX = re.compile(r"\d[\d.,]*\s?(?:mm|um|µm|kN|N|MPa|GPa|J|kg|gr|g|%|°|deg|m/s|Nm|N·m|Hz)(?![A-Za-z])")
SKIP_RX = re.compile(r"pytest\.mark\.(?:skip|skipif|xfail)\b|pytest\.(?:skip|xfail|importorskip)\(|--deselect\b|\bdeselect")
TOL_RX = re.compile(r"\b(?:approx|rel|abs|atol|rtol|tol\w*|tolerance|margin|limit)\b|\bassert\b.*(?:[<>]=?|==)")
NUM_RX = re.compile(r"(?<![\w.])[-+]?\d+(?:\.\d+)?(?:[eE][-+]?\d+)?")


def protect_rules(settings: dict) -> list[list[str]]:
    """[pattern, rule] pairs for the protect_paths hook, each rule in words a worker can act on."""
    rules = [[p, "read-only for workers (CLAUDE.md, 'How Run 2 works': run2/, CLAUDE.md, .gitattributes and ops/ are "
                 "enforced read-only); a branch that changes it goes back to rework."]
             for p in settings.get("protected_paths") or []]
    if settings.get("facts_dir"):
        rules.append([settings["facts_dir"].rstrip("/") + "/", "the orchestrator writes this file itself after a passed "
                      "audit; a hand-written one breaks tests/test_twin_ui.py at merge (CLAUDE.md)."])
    rules += [[p, "a frozen file (run2/DESIGN_LOCK.md: 'Frozen files stay frozen'; new values go in new presets)."]
              for p in pattern_list(settings.get("frozen_paths"))]
    return rules


def worker_settings_file(settings: dict) -> str:
    """The --settings file of worker sessions (run2_state/worker_settings.json), rewritten only when it changes."""
    py = (settings.get("hook_python") or sys.executable).replace("\\", "/")
    hd = HOOKS_DIR.replace("\\", "/")

    def hook(script: str, *args: str) -> list[dict]:
        return [{"type": "command", "command": " ".join([f'"{py}"', "-I", f'"{hd}/{script}"', *args]), "timeout": 30}]
    # post also hands over Gabriel's dashboard messages (12-27), so it follows the long SolidWorks calls and edits too
    post = [{"matcher": "Bash|PowerShell|Edit|Write|MultiEdit|NotebookEdit|mcp__.*", "hooks": hook("pytest_budget.py", "post")}]
    data = {"disableClaudeAiConnectors": True,        # no mail, drive or other account connector for agents (Gabriel 01-01)
            "hooks": {"PreToolUse": [{"matcher": "Bash|PowerShell", "hooks": hook("pytest_budget.py", "pre")},
                                     {"matcher": "Edit|Write|MultiEdit|NotebookEdit", "hooks": hook("protect_paths.py")}],
                      "PostToolUse": post, "PostToolUseFailure": post,
                      "Stop": [{"hooks": hook("pytest_budget.py", "stop")}]}}
    path, text = os.path.join(STATE, "worker_settings.json"), json.dumps(data, indent=1) + "\n"
    with WORKER_SETTINGS_LOCK:          # workers start sessions at the same time: one writer, and only on a change
        try:
            with open(path, encoding="utf-8") as f:
                if f.read() == text:
                    return path
        except OSError:
            pass
        tmp = path + f".{os.getpid()}.{threading.get_ident()}.tmp"
        with open(tmp, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
        for _ in range(50):
            try:
                os.replace(tmp, path)
                break
            except PermissionError:     # a session's claude is reading the file this instant (Windows)
                time.sleep(0.1)
    return path


def hook_tally(sid: str) -> dict:
    """The pytest_budget hook's tally of session `sid` ({"test_s", "runs"}), or {}."""
    p = os.path.join(STATE, "hooks", re.sub(r"[^A-Za-z0-9_.-]", "_", sid or "nosession") + ".json")
    try:
        with open(p, encoding="utf-8") as f:
            d = json.load(f)
        return d if isinstance(d, dict) else {}
    except (OSError, ValueError):
        return {}


def hook_env(settings: dict, hk: dict, sid: str, end_t: float = 0.0) -> dict:
    """The environment the worker hooks read. The budget counts from what the session (when resumed) already used."""
    budget_s = 60.0 * float(hk.get("budget_min") if hk.get("budget_min") is not None else settings.get("test_budget_min") or 0)
    used = float(hook_tally(sid).get("test_s") or 0)
    return {"PX2_HOOK_DIR": os.path.join(STATE, "hooks"), "PX2_HOOK_ROLE": str(hk.get("role") or ""),
            "PX2_TEST_BUDGET_S": str(round(used + budget_s, 1) if budget_s > 0 else 0),
            "PX2_TARGETED": str(hk.get("tests") or ""), "PX2_WT": str(hk.get("wt") or ""),
            "PX2_PROTECT": json.dumps(protect_rules(settings)),
            "PX2_SESSION_END": str(round(end_t)) if end_t and settings.get("long_test_guard_min") else "0",
            "PX2_LONG_TEST_S": str(60 * int(settings.get("long_test_guard_min") or 0))}


def transcript_stats(path: str, offset: int = 0) -> dict:
    """Whole-session numbers from a transcript, read from byte `offset` (a resumed session's earlier part is not
    counted again): API replies ("turns", one per message id), tool calls, and token totals of those replies."""
    usage: dict[str, dict] = {}
    tools: set[str] = set()
    try:
        with open(path, "rb") as f:
            f.seek(offset)
            for raw in f:
                if b'"assistant"' not in raw:
                    continue
                try:
                    rec = json.loads(raw.decode("utf-8", errors="replace"))
                except ValueError:
                    continue
                msg = rec.get("message") if isinstance(rec, dict) and rec.get("type") == "assistant" else None
                if not isinstance(msg, dict):
                    continue
                mid = str(msg.get("id") or rec.get("uuid") or len(usage))
                usage[mid] = msg.get("usage") or usage.get(mid) or {}
                for c in msg.get("content") or []:
                    if isinstance(c, dict) and c.get("type") == "tool_use":
                        tools.add(str(c.get("id") or len(tools)))
    except OSError:
        return {}
    tot = lambda k: sum(int((u or {}).get(k) or 0) for u in usage.values())
    return {"turns": len(usage), "tool_calls": len(tools), "in": tot("input_tokens"), "out": tot("output_tokens"),
            "cache_r": tot("cache_read_input_tokens"), "cache_w": tot("cache_creation_input_tokens")}


def session_context_tokens(sid: str) -> int:
    """Context size of a session's last API call (input + cache read + cache write), 0 if unknown."""
    path = claude_transcript(sid)
    last = 0
    try:
        with open(path, "rb") as f:
            for raw in f:
                if b'"usage"' not in raw or b'"assistant"' not in raw:
                    continue
                try:
                    u = (json.loads(raw.decode("utf-8", errors="replace")).get("message") or {}).get("usage") or {}
                except (ValueError, AttributeError):
                    continue
                last = sum(int(u.get(k) or 0) for k in ("input_tokens", "cache_read_input_tokens", "cache_creation_input_tokens")) or last
    except OSError:
        return 0
    return last


def resume_fields(ts: dict, wt: str, note: str, why: str, passed: list[str] | None = None) -> dict:
    """State fields that let the next builder pass resume this builder's session: valid only while the task's
    rework note is still exactly this note (a handover, an unblock or a reopen writes another note)."""
    return {"resume_sid": ts.get("last_session") or "", "resume_wt": ts.get("last_wt") or wt, "resume_note": note,
            "resume_why": why, "resume_passed": list(passed or [])}


def pick_worktree(usable: list[str], ts: dict) -> str:
    """The free worktree for a task: the one that holds its last builder session when it is free (a rework then
    resumes that session; pilot 12-21, 2 reworks of 2 went cold to another slot), else the first free one. A task
    never waits for its old slot."""
    norm = lambda p: os.path.normcase(os.path.normpath(p or ""))
    own = norm(ts.get("resume_wt"))
    if own and ts.get("status") == "rework":
        for w in usable:
            if norm(w) == own:
                return w
    return usable[0]


def resume_choice(settings: dict, ts: dict, wt: str) -> tuple[str, str]:
    """(session id to resume, "") or ("", why a fresh session is started instead)."""
    sid = str(ts.get("resume_sid") or "")
    if not settings.get("builder_resume") or not sid or (settings.get("agent_backend") or "claude") != "claude":
        return "", ""
    if ts.get("status") != "rework" or (ts.get("rework_notes") or "") != (ts.get("resume_note") or ""):
        return "", ""
    if os.path.normcase(os.path.normpath(ts.get("resume_wt") or "")) != os.path.normcase(os.path.normpath(wt)):
        return "", f"its session ran in {ts.get('resume_wt')}, not {wt}"
    if not claude_transcript(sid):
        return "", "its session transcript is gone"
    ctx = session_context_tokens(sid)
    if ctx > int(settings.get("resume_max_context") or 0) > 0:
        return "", f"its context is {ctx // 1000}k tokens"
    return sid, ""


def resume_prompt(task: dict, why: str, notes: str, budget_s: int, started: dt.datetime, passed: list[str] | None = None,
                  ceiling_s: int = 0, long_min: int = 0) -> str:
    """The message a resumed builder gets (it already has its brief, spec and work in context): why, the notes, the
    tests already passed on this commit (TRIG-INSERT 12-21 re-ran them), and when the session ends."""
    done = (f"\n\nAlready passed on this commit, do not run them again: {', '.join(passed)}." if passed else "")
    end = started + dt.timedelta(seconds=max(ceiling_s, budget_s))
    late = (f" Start no test file after {(end - dt.timedelta(minutes=long_min)).strftime('%H:%M')}: a browser test file "
            f"can take {long_min} min alone; commit and answer instead (run2 runs the targeted list)." if long_min else "")
    return (f"Rework — {task['id']} (Tier {task['tier']}): your work came back to you, in this same session and "
            f"worktree.\n\nWhy: {why}.\n\n{notes}{done}\n\nFix exactly this. Run only the single tests that cover what "
            "you change (run2 runs the full targeted list again after you report \"ready\"), commit, and end with the "
            "```run2_result``` block exactly as before, as the very last thing you write. Time: "
            f"{budget_s // 60} min from {started.strftime('%H:%M')}; the session is stopped at {end.strftime('%H:%M')}.{late}")


def auditor_fix_check(settings: dict, task: dict, tip: str, after: str) -> tuple[bool, str, bool]:
    """(a minor text fix?, what it is, targeted tests to run again?) for the auditor's commits tip..after. Minor:
    at most audit_text_fix_lines added and removed lines, only in .md/.txt/.rst files (a fact's wording, a handoff or
    doc line, a doc number copied from a test), comment lines of code files, or a test file of the task's list
    renamed as is (then the targeted tests run again). Never a protected, frozen or facts_dir path, an added or
    deleted file, or a code line."""
    cap = int(settings.get("audit_text_fix_lines") or 0)
    if cap <= 0:
        return False, "auditor fixes are off", False
    if git_out(MAIN, "merge-base", "--is-ancestor", tip, after)[0] != 0:
        return False, "the auditor rewrote the branch", False
    _, ns = git_out(MAIN, "diff", "--name-status", "-M100%", tip, after)
    tests = {t.split("::", 1)[0] for t in str(task.get("tests") or "").split()}
    prot = list(settings.get("protected_paths") or []) + [str(settings.get("facts_dir") or "").rstrip("/") + "/"]
    globs = pattern_list(settings.get("frozen_paths"))
    files, retest, added, removed = [], False, 0, 0
    for line in ns.splitlines():
        bits = line.split("\t")
        st_, paths = bits[0][:1], bits[1:]
        if any(p.startswith(tuple(x for x in prot if x and x != "/")) or matches_any(globs, p) for p in paths):
            return False, f"it changes a protected or frozen path ({paths[-1]})", False
        if st_ == "R" and bits[0] == "R100" and (paths[0] in tests or paths[-1] in tests):
            retest = True
            files.append(paths[-1])
            continue
        if st_ != "M":
            return False, f"it adds, deletes or moves {paths[-1]}", False
        path = paths[-1]
        _, diff = git_out(MAIN, "diff", "-U0", "--no-color", tip, after, "--", path)
        body = [ln for ln in diff.splitlines() if ln[:1] in "+-" and not ln.startswith(("+++", "---"))]
        added += sum(1 for ln in body if ln.startswith("+"))
        removed += sum(1 for ln in body if ln.startswith("-"))
        if not path.lower().endswith((".md", ".txt", ".rst")):
            comment = lambda t: not t.strip() or t.strip().startswith(("#", "//", "/*", "*", "<!--"))
            if not all(comment(ln[1:]) for ln in body):
                return False, f"it changes code in {path}", False
        files.append(path)
    if not files:
        return False, "no file changed", False
    if added > cap or removed > cap:
        return False, f"{added} added / {removed} removed lines, over {cap}", False
    return True, f"{', '.join(files[:4])}: {added} added / {removed} removed lines", retest


def passed_files(tests: str, tail: str) -> list[str]:
    """The targeted test files with no FAILED / ERROR line in a failing run's output ([] when none is named)."""
    bad = {nid.split("::", 1)[0] for nid in re.findall(r"^(?:FAILED|ERROR) (\S+)", tail or "", re.M)}
    return [t for t in tests.split() if t.split("::", 1)[0] not in bad] if bad else []


def test_weakening_flags(branch: str) -> list[str]:
    """Changes in test files that weaken a check: a skip / xfail / deselect added, a tolerance or assert bound whose
    number changed, an assert removed. Flags for the auditor or the coordinator; they never block a merge."""
    rc, out = git_out(MAIN, "diff", "-U0", "--no-color", f"main...{branch}", "--", "*test_*.py", "*_test.py",
                      "*conftest.py", "tests/*")
    if rc != 0:
        return []
    flags: list[str] = []
    fname, rem, add = "", [], []

    def close_hunk() -> None:
        added_text = [a.strip() for a in add]
        for a in add:
            if SKIP_RX.search(a) and a.strip() not in [r.strip() for r in rem]:
                flags.append(f"{fname}: adds a skip/xfail/deselect: {a.strip()[:140]}")
        r_tol = [r for r in rem if TOL_RX.search(r)]
        a_tol = [a for a in add if TOL_RX.search(a)]
        for r in r_tol:
            if r.strip() in added_text:
                continue
            if not a_tol and re.search(r"\bassert\b", r):
                flags.append(f"{fname}: removes an assert: {r.strip()[:140]}")
            elif a_tol and all(NUM_RX.findall(r) != NUM_RX.findall(a) for a in a_tol) and NUM_RX.findall(r):
                flags.append(f"{fname}: changes a tolerance or bound: - {r.strip()[:100]} / + {a_tol[0].strip()[:100]}")
        rem.clear()
        add.clear()
    for line in out.splitlines():
        if line.startswith("+++ "):
            close_hunk()
            fname = line[6:] if line.startswith("+++ b/") else line[4:]
        elif line.startswith("--- ") or line.startswith("diff --git"):
            close_hunk()
        elif line.startswith("@@"):
            close_hunk()
        elif line.startswith("-"):
            rem.append(line[1:])
        elif line.startswith("+"):
            add.append(line[1:])
    close_hunk()
    return flags[:20]


def hidden_cad_refusal(settings: dict, branch: str, wt: str, since: float) -> list[str]:
    """A cad_sync refusal the branch hides instead of committing (docs/cad/CAD_SYNC.md): a pending refusal deleted
    or renamed, one closed by hand (no closed_by), or a refusing record left in the git-ignored audit_out/ or scratch/
    during this session. Any of them blocks the merge: the builder commits data/cad_sync/pending/ as it is."""
    found = []
    _, out = git_out(MAIN, "diff", "--name-status", f"main...{branch}", "--", "data/cad_sync/pending/")
    for line in out.splitlines():
        bits = line.split("\t")
        if len(bits) >= 2 and bits[0][:1] in ("D", "R"):
            found.append(f"{bits[1]} deleted or moved")
        elif len(bits) >= 2 and bits[-1].endswith(".pending.json"):
            rc, txt = git_out(MAIN, "show", f"{branch}:{bits[-1]}")
            try:
                d = json.loads(txt) if rc == 0 else {}
            except ValueError:
                d = {}
            if isinstance(d, dict) and d.get("status") == "closed" and not d.get("closed_by"):
                found.append(f"{bits[-1]} marked closed by hand (no closed_by: close it with tools.cad_sync pending --close)")
    for top in ("audit_out", "scratch"):
        root = os.path.join(wt, top)
        for dirpath, _dirs, files in os.walk(root):
            if len(found) > 10:
                break
            for n in files:
                p = os.path.join(dirpath, n)
                if not n.endswith(".json") or "cad_sync" not in p.replace("\\", "/"):
                    continue
                try:
                    if os.path.getmtime(p) < since or os.path.getsize(p) > 20 << 20:
                        continue
                    with open(p, encoding="utf-8", errors="replace") as f:
                        if re.search(r'"refuse"\s*:\s*true', f.read()):
                            found.append(os.path.relpath(p, wt).replace("\\", "/") + " (a refusing read left out of git)")
                except OSError:
                    continue
    return found


def frozen_cad_changed(settings: dict) -> list[str]:
    """Frozen CAD files (run2/frozen_cad.json, or the setting frozen_cad_sha256) whose SHA-256 is no longer the frozen
    one. A missing CAD file is not checked; a list that cannot be read counts as a change."""
    import hashlib
    bad, cad = [], settings.get("cad_dir") or ""
    frozen = settings.get("frozen_cad_sha256")
    if not frozen and cad and os.path.isdir(cad):
        try:
            with open(os.path.join(HERE, "frozen_cad.json"), encoding="utf-8") as f:
                frozen = json.load(f)
            if not isinstance(frozen, dict) or not frozen:
                raise ValueError("no file in it")
        except (OSError, ValueError) as exc:
            return [f"run2/frozen_cad.json could not be read ({exc})"]
    for rel, want in (frozen or {}).items():
        p = os.path.join(cad, *str(rel).split("/"))
        if not cad or not os.path.isfile(p):
            continue
        h = hashlib.sha256()
        try:
            with open(p, "rb") as f:
                for chunk in iter(lambda: f.read(1 << 20), b""):
                    h.update(chunk)
        except OSError as exc:
            bad.append(f"{rel}: could not be read ({exc})")
            continue
        if h.hexdigest().lower() != str(want).lower():
            bad.append(f"{rel}: SHA-256 {h.hexdigest()[:12]}..., frozen {str(want)[:12]}...")
    return bad


def added_md_numbers(branch: str) -> list[str]:
    """Lines with a number and a unit that the branch adds to .md files (a task that records numbers is audited)."""
    _, out = git_out(MAIN, "diff", "-U0", "--no-color", f"main...{branch}", "--", "*.md")
    return [ln[1:].strip()[:120] for ln in out.splitlines()
            if ln.startswith("+") and not ln.startswith("+++") and NUMBER_UNIT_RX.search(ln)][:5]


def audit_tier(settings: dict, task: dict, ts: dict) -> tuple[str, str]:
    """("full" | "auto", why). Conservative: anything not clearly UI, docs wording or tests gets the full audit."""
    if not settings.get("audit_tiers"):
        return "full", "audit tiers off"
    if task["tier"] != 2:
        return "full", f"Tier {task['tier']}"
    if task.get("needs_sw") or task.get("audit") == "full":
        return "full", "CAD task" if task.get("needs_sw") else "the spec asks for a full audit"
    if facts_text(ts.get("facts")) != "None.":
        return "full", "it records established facts"
    if ts.get("guard_flags"):
        return "full", "a test-weakening flag"
    changes = branch_changes(ts["branch"])
    pats = pattern_list(settings.get("audit_auto_paths"))
    off = [p for s, p in changes if s == "?" or not matches_any(pats, p)]
    if not changes or off:
        return "full", f"it changes {off[0] if off else 'nothing visible'}"
    nums = added_md_numbers(ts["branch"])
    if nums:
        return "full", f"it records numbers ({nums[0]})"
    return "auto", f"{len(changes)} file(s), all twin UI / docs / tests, no facts, no numbers"


def reaudit_skip_reason(settings: dict, ts: dict, tip: str) -> str:
    """Why the passed audit still holds for `tip` ("" = audit again): the branch descends from the passed tip and
    since then only merged main cleanly or changed reaudit_skip_paths, with the same facts. Never after a reopen."""
    old = ts.get("audit_pass_tip") or ""
    if not settings.get("reaudit_skip") or not old or not tip or old == tip:
        return ""
    if "Reopened by Gabriel" in (ts.get("rework_notes") or "") or ts.get("facts") != ts.get("audit_pass_facts"):
        return ""
    if git_out(MAIN, "merge-base", "--is-ancestor", old, tip)[0] != 0:
        return ""
    _, merges = git_out(MAIN, "rev-list", "--merges", f"{old}..{tip}")
    for m in merges.split():
        if git_out(MAIN, "diff-tree", "--cc", "--no-commit-id", m)[1].strip():
            return ""       # a merge with a conflict resolution: content neither side had
    _, files = git_out(MAIN, "log", "--no-merges", "--format=", "--name-only", f"{old}..{tip}", "^main")
    paths = sorted({p for p in files.splitlines() if p.strip()})
    allow, never = pattern_list(settings.get("reaudit_skip_paths")), pattern_list(settings.get("reaudit_never_paths"))
    if any(not matches_any(allow, p) or matches_any(never, p) for p in paths):
        return ""
    return ("only merges of main since the passed audit" if not paths else
            f"since the passed audit only merges of main and {len(paths)} test/tool file(s): {', '.join(paths[:4])}")


LOCK_DEFAULT = "None beyond the standing rules in `run2/DESIGN_LOCK.md`."


def lock_lines(task: dict, wt: str, cap: int = 6000) -> str:
    """{LOCK_LINES} for the builder and auditor prompts: the spec's "## Lock lines" section, each entry naming
    `run2/lock/<file>.md` and a search term (in backticks or quotes) replaced by the matching decision-log lines."""
    spec = next((x.strip() for x in str(task.get("spec") or "").split(";") if x.strip().lower().endswith(".md")), "")
    text = ""
    for root in (wt, MAIN):
        try:
            with open(os.path.join(root, *spec.replace("\\", "/").split("/")), encoding="utf-8") as f:
                text = f.read()
            break
        except (OSError, ValueError):
            continue
    m = re.search(r"^## Lock lines[ \t]*\n(.*?)(?=^## |\Z)", text, re.M | re.S)
    sec = re.sub(r"<!--.*?-->", "", m.group(1), flags=re.S).strip() if m else ""
    if not sec or re.fullmatch(r"(?i)[\s<>*_-]*none\b.*", sec):
        return LOCK_DEFAULT
    out: list[str] = []
    for entry in sec.splitlines():
        fm = re.search(r"run2/lock/[\w.-]+\.md", entry)
        terms = [x for pair in re.findall(r"`([^`]+)`|\"([^\"]+)\"", entry) for x in pair if x and "run2/lock/" not in x]
        if not fm or not terms:
            if entry.strip():
                out.append(entry.rstrip())
            continue
        try:
            with open(os.path.join(wt if os.path.isdir(os.path.join(wt, "run2", "lock")) else MAIN,
                                   *fm.group(0).split("/")), encoding="utf-8") as f:
                lines = f.read().splitlines()
        except OSError:
            out.append(entry.rstrip() + " (file not found)")
            continue
        for term in terms:
            hits = [ln.strip()[:1200] for ln in lines if term.lower() in ln.lower() and ln.strip()][:12]
            out.append(f"From `{fm.group(0)}`, lines with \"{term}\":" if hits else
                       f"`{fm.group(0)}`: no line with \"{term}\" (search it yourself).")
            out += [f"> {h}" for h in hits]
    res = "\n".join(out).strip() or LOCK_DEFAULT
    return res if len(res) <= cap else res[:cap] + "\n(cut here: search the decision log for the rest)"


def test_budget_min(settings: dict, task: dict) -> object:
    return task.get("test_budget_min") if task.get("test_budget_min") is not None else settings.get("test_budget_min", 20)


def log_audit_skip(tid: str, kind: str, why: str, tip: str) -> None:
    say(f"{tid}: audit skipped ({kind}: {why})")
    append_line("audit_skips.jsonl", json.dumps({"t": now_iso(), "task": tid, "kind": kind, "why": why, "tip": tip}))


def follow_up(tid: str, text: str, source: str) -> None:
    """One line in run2_state/FOLLOW_UPS.md, which the coordinator's watch reports (queue candidates)."""
    append_line("FOLLOW_UPS.md", f"- [ ] `{tid}` ({now_iso()[:16]}, {source}): {' '.join(str(text).split())[:600]}")


def split_notes(notes: object) -> tuple[list[str], list[str]]:
    """(follow_up, info) texts of an audit's notes. A note is {"text", "severity"} or a plain string; a plain string
    or an unknown severity counts as follow_up, so nothing real is lost while prompts catch up."""
    fu, info = [], []
    for n in notes if isinstance(notes, list) else []:
        if isinstance(n, dict):
            text = str(n.get("text") or n.get("note") or "").strip()
            (info if str(n.get("severity") or "").lower() == "info" else fu).append(text)
        elif str(n).strip():
            fu.append(str(n).strip())
    return [x for x in fu if x], [x for x in info if x]


BUILDER_STATUSES = ("ready", "needs_human", "not_needed", "continue")


def time_limits(settings: dict, kind: str) -> tuple[int, int, int]:
    """(budget told to the agent, hard ceiling, stall limit) in seconds, for kind "task" or "audit"."""
    budget = int(settings["task_timeout_s" if kind == "task" else "audit_timeout_s"])
    ceiling = max(int(settings.get("task_ceiling_s" if kind == "task" else "audit_ceiling_s") or 0), budget)
    return budget, ceiling, int(settings.get("stall_s") or 0)


def coord_module(name: str):
    """run2/coord/<name>.py loaded by path, or None when it is not there (a copy of run2.py alone, an older checkout)."""
    path = os.path.join(HERE, "coord", name + ".py")
    if not os.path.isfile(path):
        return None
    try:
        import importlib.util
        spec = importlib.util.spec_from_file_location(f"run2_coord_{name}", path)
        mod = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = mod             # before exec: @dataclass looks its module up there (12-21 pilot)
        spec.loader.exec_module(mod)
        return mod
    except Exception as exc:
        sys.modules.pop(f"run2_coord_{name}", None)
        say(f"run2/coord/{name}.py cannot be loaded ({exc!r}); going on without it")
        return None


def task_backup_cad(settings: dict, tid: str) -> tuple[bool, str]:
    """The CAD backup before a SolidWorks build: run2/coord/cad_backup.py when it is there (it reuses the last zip
    when the CAD fingerprint has not changed), else backup_cad."""
    cb = coord_module("cad_backup")
    if cb is None:
        return backup_cad(settings, tid)
    ok, path, reused = cb.backup_cad(settings, tid, cad_fingerprint(settings))
    if ok and reused:
        say(f"{tid}: CAD unchanged since the last backup, {os.path.basename(path)} reused")
    return ok, path


def lane_settings(settings: dict, task: dict, ts: dict) -> dict:
    """The settings a task's sessions and test runs get: on Winder's lane, WINDER_SW_READ_ONLY=1 in their environment
    (winder_sw.py then refuses any save), or WINDER_SW_DRAFT=<ID> for a draft (saves only in its own sw_jobs folder)."""
    if on_winder_lane(task, ts) and task.get("needs_sw") == SW_DRAFT:
        return dict(settings, session_env={"WINDER_SW_DRAFT": task["id"]})
    return dict(settings, session_env={"WINDER_SW_READ_ONLY": "1"}) if on_winder_lane(task, ts) else settings


def on_winder_lane(task: dict, ts: dict) -> bool:
    """The dispatch gave this needs_sw "read" or "draft" task Winder's SolidWorks (ready_now / assign_sw_lanes). A draft
    is never on this PC's."""
    return task.get("needs_sw") == SW_DRAFT or (task.get("needs_sw") == SW_READ and ts.get("sw_lane") == "winder")


def sw_lane_note(task: dict, ts: dict, role: str = "builder") -> str:
    """Appended to a needs_sw "read" task's builder and auditor prompts: which SolidWorks it has, and that it saves nothing."""
    if task.get("needs_sw") not in (SW_READ, SW_DRAFT):
        return ""
    if not on_winder_lane(task, ts):
        return ("\n\n## SolidWorks for this session\nThis PC's SolidWorks, for reading only (needs_sw \"read\"): measure, "
                "read back, export what you need into the worktree; never save, rebuild-and-save or move a CAD file.\n")
    tool = os.path.join(HERE, "coord", "winder_sw.py").replace("\\", "/")
    if task["needs_sw"] == SW_DRAFT:
        return ("\n\n## SolidWorks for this session: Winder's, on copies only\n"
                "This task drafts and proves a change on COPIES (Gabriel 12-22); his real CAD is changed later, on this PC, by "
                "an \"edit\" task that replays what you hand over. Never call this PC's SolidWorks MCP tools (sw_*).\n"
                f"- Use `{tool}` with the GG-SolidWorks-MCP venv python (its docstring, DRAFT): `job-copy {task['id']} "
                f"<rel paths>` first, edit and save only in C:/PX2work/sw_jobs/{task['id']}/ on Winder (write full paths in "
                "the script; anything else is refused), then `fetch` the results into the worktree.\n"
                "- Single parts only: no assembly, mate or cross-part reference is changed in a draft.\n"
                "- Hand over, committed: the source part's SHA-256, a script that makes the same change on the part it is "
                "given (dimensions by name, zero rebuild errors, volume and key faces checked before and after), the STEP "
                "before and after, and the margins on the new shape.\n"
                "- If the tunnel, Winder's SolidWorks or job-copy fails, do not fall back to this PC's SolidWorks: "
                + ("commit what you have and end with status \"continue\", saying what failed in `next`.\n" if role == "builder"
                   else "give no verdict and say what failed; the coordinator sends the audit back.\n"))
    return ("\n\n## SolidWorks for this session: Winder's, read-only\n"
            "This task only reads the CAD, so the run gave it Winder's SolidWorks; this PC's SolidWorks may be editing "
            "the CAD for another task right now. Do not call this PC's SolidWorks MCP tools (sw_*) in this session.\n"
            f"- Use `{tool}` with the GG-SolidWorks-MCP venv python (its docstring and run2/coord/README.md, "
            "\"SolidWorks on Winder\"): `job-copy " + task["id"] + " <rel paths>` first (it refuses when Winder's OneDrive "
            "copy differs from this PC's), `sw_run_script` on those copies only, then `fetch` the results into the worktree.\n"
            "- Never open or save a file inside Winder's OneDrive; no save of any kind; no delete except your own files "
            f"in sw_jobs/{task['id']}/ on Winder.\n"
            "- If the tunnel, Winder's SolidWorks or job-copy fails, do not fall back to this PC's SolidWorks: "
            + ("commit what you have and end with status \"continue\", saying what failed in `next`; the next session "
               "gets a lane again (this PC's when Winder cannot be reached).\n" if role == "builder" else
               "give no verdict and say what failed; the coordinator sends the audit back.\n"))


def builder_step(settings: dict, st: dict, task: dict, wt: str) -> None:
    tid, ts = task["id"], st["tasks"][task["id"]]
    if ts["pre_audit_fails"] >= settings["max_pre_audit_fails"]:
        return park(st, tid, f"{tid}: {ts['pre_audit_fails']} builder attempts in a row did not reach the audit", ts["rework_notes"],
                    ["Narrow the task", "Fix the cause named below", "Do it interactively"], park_from=ts["status"])
    prev = ts["status"]
    cad_zip = ""
    on_winder = on_winder_lane(task, ts)
    settings = lane_settings(settings, task, ts)
    if task.get("needs_sw") and not on_winder:      # on Winder it only reads copies: nothing here can change
        ok_b, b_msg = task_backup_cad(settings, tid)
        if not ok_b:
            return park(st, tid, f"{tid}: CAD backup failed before starting", b_msg, park_from=prev)
        cad_zip = b_msg
        update_task(st, tid, cad_before=cad_fingerprint(settings), cad_clean=None)      # sw_halters: did its session change the CAD?
        if settings.get("sw_auto_restart"):
            ok_sw, sw_msg = ensure_solidworks(settings)
            if not ok_sw:
                return park(st, tid, f"{tid}: SolidWorks unavailable", sw_msg, park_from=prev)
    ok, msg = prepare_worktree(wt, ts["branch"], task.get("seed", ""))
    if not ok:
        return park(st, tid, "Worktree error", msg, park_from=prev)
    rsid, fresh_why = resume_choice(settings, ts, wt)     # read before the status moves to "doing"
    resume_why = ts.get("resume_why") or "it came back"
    if fresh_why:
        say(f"{tid}: fresh builder session, not a resume ({fresh_why})")
    before_tip = git_out(wt, "rev-parse", "HEAD")[1]
    update_task(st, tid, status="doing", attempts=ts["attempts"] + 1, base_commit="main", before_tip=before_tip, cad_backup=cad_zip)
    seed_note = (f"This branch starts from Run 1's `{task['seed']}`: the earlier work is already here. Read it before changing "
                 "anything, then run `git merge main` and resolve conflicts before you start.") if task.get("seed") and ts["attempts"] == 1 else "None."
    budget_s, ceiling_s, stall_s = time_limits(settings, "task")
    started = dt.datetime.now()
    prompt = render_prompt("builder.md", TASK_ID=tid, TIER=task["tier"], TITLE=task["title"],
                           ACCEPTANCE="\n".join(f"- {a}" for a in task["acceptance"]), SPEC=task.get("spec") or "None.",
                           TESTS=task["tests"], WORKTREE=wt, SEED_NOTE=seed_note, CAD_BACKUP=cad_zip or "None.",
                           REWORK_NOTES=ts["rework_notes"] or "None.", PYTHON=settings["python"],
                           START=started.strftime("%H:%M"), BUDGET_MIN=budget_s // 60,
                           BUDGET_END=(started + dt.timedelta(seconds=budget_s)).strftime("%H:%M"),
                           CEILING_MIN=ceiling_s // 60, STALL_MIN=(stall_s // 60) or "-",
                           LOCK_LINES=lock_lines(task, wt), TEST_BUDGET_MIN=test_budget_min(settings, task),
                           STOP_LINE=stop_line_note(task)) + sw_lane_note(task, ts)
    model = pick_model(settings, task, "builder", ts["attempts"] == 1 and not ts["rework_notes"])
    hk = {"role": "builder", "tests": task["tests"], "wt": wt, "budget_min": test_budget_min(settings, task)}
    kind = ""
    if rsid:
        say(f"{tid}: resuming its builder session {rsid[:8]} ({resume_why})")
        info: dict = {"hook": hk, "purpose": "rework"}
        rp = resume_prompt(task, resume_why, ts["rework_notes"], budget_s, started, ts.get("resume_passed"), ceiling_s,
                           int(settings.get("long_test_guard_min") or 0)) + sw_lane_note(task, ts)
        kind, res, text = session(settings, "builder", tid, rp,
                                  wt, ceiling_s, "run2_result", model, needs_sw=bool(task.get("needs_sw")), resume=rsid,
                                  stall_s=stall_s, info=info, effort=task.get("effort", ""), max_tries=0)
        if kind == "infra":
            say(f"{tid}: the resume failed ({text.strip()[-160:]!r}); starting a fresh builder session")
    if not rsid or kind == "infra":
        info = {"hook": hk, "purpose": "build"}
        kind, res, text = session(settings, "builder", tid, prompt, wt, ceiling_s, "run2_result", model,
                                  needs_sw=bool(task.get("needs_sw")), stall_s=stall_s, info=info, effort=task.get("effort", ""))
    sid = info.get("session_id", "")
    if kind in ("timeout", "stalled"):
        if res.get("status") in BUILDER_STATUSES:
            kind = "ok"     # it had answered (a block in its transcript) and only a leftover background command ran on
        elif sid and settings.get("wrapup_timeout_s"):
            # Resume the killed session itself: it still knows what it was doing, so the handover is real.
            why = (f"it was silent for {stall_s // 60} min" if kind == "stalled" else f"it reached the {ceiling_s // 60} min ceiling")
            wprompt = render_prompt("wrapup.md", TASK_ID=tid, TIER=task["tier"], WHY=why,
                                    MINUTES=int(settings["wrapup_timeout_s"]) // 60)
            k2, r2, _t2 = session(settings, "builder", tid, wprompt, wt, int(settings["wrapup_timeout_s"]), "run2_result",
                                  model, needs_sw=bool(task.get("needs_sw")), resume=sid,
                                  info={"hook": hk, "purpose": "wrapup"})
            if k2 == "ok" and r2.get("status") in BUILDER_STATUSES:
                kind, res = "ok", r2
            elif r2.get("next"):
                res = r2
    commit_leftovers(wt, tid)
    after_tip = git_out(wt, "rev-parse", "HEAD")[1]
    push(settings, ts["branch"])
    for idea in res.get("ideas") or []:
        append_line("IDEAS.md", f"- `{tid}` ({now_iso()}): {str(idea).strip()}")
    summary = str(res.get("summary") or "")[:1000]
    reported = {k: res.get(k) for k in ("test_minutes", "subagents") if isinstance(res.get(k), (int, float))}
    if reported:        # optional result-block fields: kept for the scorecard, never required
        update_task(st, tid, reported=reported)
    if kind == "stopped":
        return update_task(st, tid, status=prev, attempts=max(ts["attempts"] - 1, 0))
    if kind == "infra":
        return park(st, tid, f"{tid}: builder sessions keep failing (not a verdict on the work)", text, ["unblock to retry"], park_from=prev)
    update_task(st, tid, last_session=sid, last_wt=wt)
    fails = ts["pre_audit_fails"] + 1
    if kind in ("timeout", "stalled") or res.get("status") == "continue":
        # A handover is not a failed attempt: the work goes on from the committed files and the agent's own notes.
        conts = int(ts.get("continues") or 0) + 1
        how = ("handed over" if res.get("status") == "continue" else
               "was stopped (silent too long)" if kind == "stalled" else "was stopped at the time ceiling")
        nxt = str(res.get("next") or "").strip()
        note = (f"Continuation {conts}: the previous session {how}. Its files are committed on this branch; read "
                f"`docs/handoffs/{tid}.md` (section `## Next steps`) and `git log main..HEAD` first, then go on from there. "
                + (f"Its own note: {nxt[:1500]}" if nxt else "It left no note: check what is committed before redoing anything."))
        if conts > int(settings.get("max_continues") or 0):
            update_task(st, tid, summary=summary, continues=conts, rework_notes=note)
            return park(st, tid, f"{tid}: still not finished after {conts} sessions in a row", note,
                        ["Split the task", "Narrow the acceptance", "unblock to give it more sessions"], park_from="rework")
        return update_task(st, tid, status="rework", summary=summary, continues=conts, rework_notes=note)
    if res.get("status") == "missing_block":
        note = "Your session ended without the required ```run2_result``` JSON block. Emit the exact closing JSON block after verifying your work."
        return update_task(st, tid, status="rework", pre_audit_fails=fails, summary=summary, rework_notes=note,
                           **resume_fields(ts, wt, note, "your session ended without its result block"))
    if res.get("status") == "needs_human":
        update_task(st, tid, summary=summary)
        card = res.get("decision_card") or {}
        if not isinstance(card, dict) or not card:
            card = {"question": f"{tid}: builder asked for you", "options": [], "recommendation": str(card or text[-600:])[-900:]}
        return park(st, tid, "", card=card_picture(card, wt, tid), park_from=prev)
    if res.get("status") == "not_needed":     # only Gabriel drops a task: the builder says why, he closes it or sends it back
        update_task(st, tid, summary=summary)
        card = {"question": f"{tid}: the builder says this task is no longer needed",
                "options": [f"Agree: run2.py done {tid}", f'Disagree: run2.py unblock {tid} --note "why it is still needed"'],
                "recommendation": str(res.get("reason") or res.get("summary") or text[-600:])[-900:]}
        return park(st, tid, "", card=card_picture(card, wt, tid, res), park_from=prev)
    if git_out(MAIN, "rev-list", "--count", f"main..{ts['branch']}")[1].strip() == "0":
        return update_task(st, tid, status="rework", pre_audit_fails=fails, summary=summary, rework_notes="The session ended with no commit ahead of main. Do the task and commit it.")
    if task.get("seed") and ts["attempts"] == 1 and after_tip == before_tip:
        return update_task(st, tid, status="rework", pre_audit_fails=fails, summary=summary,
                           rework_notes="No new commit was added on this seeded branch. Merge main, check/finish the acceptance lines, and commit your work.")
    bad = protected_touched(settings, ts["branch"])
    if bad:
        note = "Your branch changes protected files; revert those changes: " + ", ".join(bad[:8])
        return update_task(st, tid, status="rework", pre_audit_fails=fails, summary=summary, rework_notes=note,
                           **resume_fields(ts, wt, note, "your branch changes protected files"))
    hidden = hidden_cad_refusal(settings, ts["branch"], wt, started.timestamp())
    if hidden:
        note = ("Not merged: your branch hides a CAD refusal (" + "; ".join(hidden[:5]) + "). Commit "
                "data/cad_sync/pending/ as tools.cad_sync wrote it (docs/cad/CAD_SYNC.md); do not delete, move or hand-close it.")
        say(f"{tid}: hidden CAD refusal blocks the merge: {'; '.join(hidden[:3])}")
        return update_task(st, tid, status="rework", pre_audit_fails=fails, summary=summary, rework_notes=note,
                           **resume_fields(ts, wt, note, "your branch hides a CAD refusal"))
    if task.get("needs_sw"):
        nut = frozen_cad_changed(settings)
        if nut:
            update_task(st, tid, summary=summary)
            return park(st, tid, f"{tid}: a frozen CAD file changed during its session", "; ".join(nut) +
                        f". Restore it from the backup taken before the session ({cad_zip or 'none'}); nothing is merged.",
                        ["Restore the frozen file from the backup, then unblock", "Take it interactively"], park_from=prev)
    stray = drop_stray_facts(settings, wt, tid, ts["branch"])
    if stray:
        say(f"{tid}: {', '.join(stray)} written by the builder; put back as on main (the orchestrator writes "
            f"{settings['facts_dir']}/<ID>.md after a passed audit)")
    ttests = with_cad_tests(settings, wt, ts["branch"], task["tests"])
    trec = targeted_pass_record(wt, ttests, cad_fingerprint(settings))
    if settings.get("sw_free_during_tests") or not task.get("needs_sw"):
        update_task(st, tid, status="testing")      # outside SW_PHASES: the SolidWorks lane is free while they run
    tres, _, tail = run_targeted(settings, wt, ttests, settings["targeted_timeout_s"], settings.get("pre_audit_marker") or "")
    if (tres == "pass" and trec and git_out(wt, "rev-parse", "HEAD")[1].strip() == trec["tip"]
            and cad_fingerprint(settings) == trec["cad"]):         # the CAD did not change during the run either
        update_task(st, tid, targeted_pass=trec)
    else:
        update_task(st, tid, targeted_pass={})
    if tres == "stopped":
        return update_task(st, tid, status="rework")
    if tres == "queue_error":       # not the builder's to fix (TRIG-INSERT 12-21): a card for the coordinator
        return park(st, tid, f"{tid}: its test list in QUEUE.json cannot run", tail,
                    [f"Fix the tests of {tid} in QUEUE.json, then: run2.py unblock {tid}"], park_from=prev)
    if tres != "pass":
        note = f"Targeted tests {tres} before audit:\n{tail}"
        return update_task(st, tid, status="rework", pre_audit_fails=fails, summary=summary, rework_notes=note,
                           **(resume_fields(ts, wt, note, f"the targeted tests {tres}ed after you reported ready",
                                            passed_files(ttests, tail)) if tres == "fail" else {}))
    facts = {k: [str(x).strip()[:400] for x in (res.get(k) or []) if str(x).strip()][:3] for k in ("established", "superseded")}
    flags = test_weakening_flags(ts["branch"])
    if flags:
        say(f"{tid}: test guard flags {len(flags)} change(s): {flags[0]}")
        if task["tier"] == 1:       # no auditor will see them: the coordinator does
            for fl in flags:
                follow_up(tid, f"test guard (Tier 1, not audited): {fl}", "test guard")
    stop = stop_line_breach(task, res)
    if stop:        # the spec's stop line: a card for the coordinator, not the audit (unblock sends it on to the audit)
        say(f"{tid}: parked at its stop line: {stop}")
        update_task(st, tid, pre_audit_fails=0, continues=0, rework_notes="", summary=summary, facts=facts, guard_flags=flags)
        card = {"question": f"{tid}: {stop}. Its spec says to stop there.",
                "options": [f'Accept it: run2.py unblock {tid} --note "why" (it goes on to the audit)',
                            f'More work first: run2.py reopen {tid} --note "what"',
                            f'Ask Gabriel: run2.py escalate {tid} --note "..." --picture <png>'],
                "recommendation": summary[-900:] or text[-600:]}
        return park(st, tid, "", card=card_picture(card, wt, tid, res), park_from="needs_audit")
    update_task(st, tid, status="merge_queue" if task["tier"] == 1 else "needs_audit", audited=(task["tier"] == 1),
                pre_audit_fails=0, continues=0, rework_notes="", summary=summary, facts=facts, guard_flags=flags)
    if task["tier"] == 2:
        tier, why = audit_tier(settings, task, st["tasks"][tid])
        if tier == "auto":
            log_audit_skip(tid, "auto tier", why, git_out(wt, "rev-parse", "HEAD")[1])
            update_task(st, tid, status="merge_queue", audited=True, audit_verdict="SKIPPED-AUTO")


def audit_step(settings: dict, st: dict, task: dict, wt: str) -> None:
    tid, ts = task["id"], st["tasks"][task["id"]]
    ok, msg = prepare_worktree(wt, ts["branch"], task.get("seed", ""))     # always: never audit whatever happens to be there
    if not ok:
        return park(st, tid, "Worktree error", msg, park_from="needs_audit")
    settings = lane_settings(settings, task, ts)
    if task.get("needs_sw") and settings.get("sw_auto_restart") and not on_winder_lane(task, ts):
        ok_sw, sw_msg = ensure_solidworks(settings)
        if not ok_sw:
            return park(st, tid, f"{tid}: SolidWorks unavailable before audit", sw_msg, park_from="needs_audit")
    rnd = ts["audits"] + 1
    tip = git_out(wt, "rev-parse", "HEAD")[1]
    skip_why = reaudit_skip_reason(settings, ts, tip)
    if skip_why and set(ts.get("guard_flags") or []) <= set(ts.get("audit_pass_flags") or []):
        log_audit_skip(tid, "re-audit", skip_why, tip)
        return update_task(st, tid, status="merge_queue", audited=True,
                           audits=max(ts["audits"], int(ts.get("audit_pass_round") or 1)),
                           audit_text=ts.get("audit_pass_text") or "", audit_verdict=ts.get("audit_pass_verdict") or "PASS")
    update_task(st, tid, status="auditing")
    sw_note = "Yes (verify SolidWorks zero rebuild errors, mates intact, backup zip, change log, snapshot)" if task.get("needs_sw") else "No."
    prompt = render_prompt("auditor.md", TASK_ID=tid, TIER=task["tier"], ROUND=rnd, TITLE=task["title"],
                           ACCEPTANCE="\n".join(f"- {a}" for a in task["acceptance"]), SPEC=task.get("spec") or "None.",
                           TESTS=task["tests"], WORKTREE=wt, BASE_COMMIT="main",
                           DELTA_BASE=ts.get("before_tip") or ts.get("base_commit") or "main",
                           NEEDS_SW=sw_note, FACTS=facts_text(ts.get("facts")),
                           PRIOR_AUDIT=ts["prior_audit"] or "None.", PYTHON=settings["python"],
                           GUARD_FLAGS="\n".join(f"- {x}" for x in ts.get("guard_flags") or []) or "None.",
                           LOCK_LINES=lock_lines(task, wt), TEST_BUDGET_MIN=test_budget_min(settings, task))
    if ts.get("guard_flags") and ts["guard_flags"][0] not in prompt:     # a template without {GUARD_FLAGS}
        prompt += ("\n\n## Test guard flags (run2's diff check of the test files)\n"
                   + "\n".join(f"- {x}" for x in ts["guard_flags"])
                   + "\nCheck each one: a weakened check is a C1 defect unless the branch shows why the change is right.\n")
    prompt += sw_lane_note(task, ts, "auditor")
    _budget, ceiling_s, stall_s = time_limits(settings, "audit")
    ainfo: dict = {"hook": {"role": "auditor", "tests": task["tests"], "wt": wt, "budget_min": test_budget_min(settings, task)},
                   "purpose": "audit"}
    kind, aud, text = session(settings, "auditor", tid, prompt, wt, ceiling_s, "run2_audit",
                              pick_model(settings, task, "auditor", rnd == 1), needs_sw=bool(task.get("needs_sw")),
                              stall_s=stall_s, info=ainfo, effort=task.get("audit_effort", ""))
    if kind in ("timeout", "stalled") and str(aud.get("verdict", "")).upper() in ("PASS", "PASS-WITH-NOTES", "REWORK"):
        kind = "ok"         # the verdict was given; only a leftover background command kept the session open
    set_aside(wt, f"auditor of {tid}")
    after = git_out(wt, "rev-parse", "HEAD")[1]
    verdict = str(aud.get("verdict", "")).upper()
    if after != tip:
        # An auditor judges; it may only make a minor text fix and pass (Gabriel 12-21). Anything else it committed is
        # set aside (never merged) and the work goes back to the builder, who makes the change itself.
        fix_ok, fix_why, retest = auditor_fix_check(settings, task, tip, after)
        if fix_ok and kind == "ok" and verdict in ("PASS", "PASS-WITH-NOTES"):
            say(f"{tid}: audit round {rnd} passes with a minor fix by the auditor ({fix_why})")
            append_line("metrics.jsonl", json.dumps({"t": now_iso(), "role": "audit_text_fix", "task": tid,
                                                     "session": ainfo.get("session_id", ""), "why": fix_why,
                                                     "retest": retest, "wall_s": 0, "cost_usd": 0}))
            tip = after
            if retest:      # a test file name changed: the targeted tests run once more on the fixed tip
                ttests = with_cad_tests(settings, wt, ts["branch"], task["tests"])
                tres, _, tail = run_targeted(settings, wt, ttests, settings["targeted_timeout_s"],
                                             settings.get("pre_audit_marker") or "")
                update_task(st, tid, targeted_pass=targeted_pass_record(wt, ttests, cad_fingerprint(settings))
                            if tres == "pass" else {})
                if tres == "stopped":
                    return update_task(st, tid, status="needs_audit")
                if tres != "pass":
                    verdict, aud = "REWORK", dict(aud, c1_blockers=[f"After the auditor's test-file fix the targeted "
                                                                    f"tests {tres}:\n{tail}"])
        else:
            git_out(MAIN, "update-ref", f"refs/run2-kept/{tid}-audit{rnd}", after)       # kept, never merged
            git_out(wt, "checkout", ts["branch"])
            git_out(wt, "reset", "--hard", tip)
            say(f"{tid}: audit round {rnd}: the auditor's commits were set aside as refs/run2-kept/{tid}-audit{rnd} ({fix_why})")
            if kind == "ok" and verdict in ("PASS", "PASS-WITH-NOTES"):
                verdict, aud = "REWORK", dict(aud, c1_blockers=list(aud.get("c1_blockers") or []) + [
                    f"The auditor had to change the branch ({fix_why}); its change is kept as refs/run2-kept/{tid}-audit{rnd}"
                    f" (`git show refs/run2-kept/{tid}-audit{rnd}`). Make that change yourself, or show why it is wrong."])
    if kind != "ok" or verdict not in ("PASS", "PASS-WITH-NOTES", "REWORK"):
        if kind == "stopped":
            return update_task(st, tid, status="needs_audit")
        return park(st, tid, f"{tid}: the audit could not be completed ({kind}); the work is not judged", text, ["unblock to retry the audit"], park_from="needs_audit")
    fu_notes, _info_notes = split_notes(aud.get("notes"))     # info notes stay in the audit text (ops/audits/<ID>.N.md)
    for n in fu_notes:
        follow_up(tid, n, f"audit round {rnd} note")
    if verdict != "REWORK":
        return update_task(st, tid, status="merge_queue", audits=rnd, audited=True, audit_text=text, audit_verdict=verdict,
                           prior_audit=text[-1500:], audit_pass_tip=tip, audit_pass_text=text, audit_pass_verdict=verdict,
                           audit_pass_round=rnd, audit_pass_facts=ts.get("facts"), audit_pass_flags=ts.get("guard_flags") or [])
    blockers = "\n".join(f"- {b}" for b in (aud.get("c1_blockers") or [text[-600:]]))
    if rnd >= settings["max_audit_rounds"]:
        update_task(st, tid, audits=rnd, prior_audit=blockers)
        return park(st, tid, f"{tid} failed its Tier {task['tier']} audit {rnd} times", blockers, ["Review the branch", "Adjust the spec", "Take it interactively"], park_from="rework")
    rec = ts.get("targeted_pass") or {}
    update_task(st, tid, status="rework", audits=rnd, rework_notes=blockers, prior_audit=blockers, audit_pass_tip="",
                **resume_fields(ts, wt, blockers, "the audit verdict was REWORK",
                                task["tests"].split() if rec.get("tip") and rec.get("tip") == tip else []))


def write_audit_file(settings: dict, wt: str, tid: str, verdict: str, text: str) -> tuple[bool, str]:
    """Keep the passed audit in git, where the twin's validation registry looks for it."""
    d = os.path.join(wt, *settings["audit_dir"].split("/"))
    os.makedirs(d, exist_ok=True)
    nums = [int(m.group(1)) for n in os.listdir(d) if (m := re.fullmatch(rf"{re.escape(tid)}\.(\d+)\.md", n))]
    n = max(nums, default=0) + 1
    with open(os.path.join(d, f"{tid}.{n}.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write(f"# Audit {tid} #{n} — {verdict}\nRun 2, {now_iso()}, branch `run2/{tid}`.\n\n{text.strip()}\n")
    rc1, out1 = git_out(wt, "add", "--", settings["audit_dir"])
    if rc1 != 0:
        return False, out1
    rc2, out2 = git_out(wt, "commit", "-m", f"run2({tid}): audit #{n} {verdict}")
    return rc2 == 0, out2


def facts_text(facts: dict | None) -> str:
    facts = facts or {}
    lines = [f"- established: {x}" for x in facts.get("established", [])] + [f"- superseded: {x}" for x in facts.get("superseded", [])]
    return "\n".join(lines) or "None."


def write_facts_file(settings: dict, wt: str, tid: str, rnd: int, facts: dict) -> tuple[bool, str]:
    """What a task established, in git, one small file per task (no shared file, so no merge conflict). Only after
    a passed audit, and the auditor saw these lines: later tasks may read them as true."""
    d = os.path.join(wt, *settings["facts_dir"].split("/"))
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, f"{tid}.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write(f"# {tid}: established (audit round {rnd} passed, {now_iso()[:10]})\n\n")
        f.write("\n".join(f"- {x}" for x in facts.get("established", [])) + "\n")
        if facts.get("superseded"):
            f.write("\n## Superseded: do not use any more\n\n" + "\n".join(f"- {x}" for x in facts["superseded"]) + "\n")
    rc1, out1 = git_out(wt, "add", "--", settings["facts_dir"])
    if rc1 != 0:
        return False, out1
    rc2, out2 = git_out(wt, "commit", "-m", f"run2({tid}): established facts")
    return rc2 == 0, out2


def process_task(settings: dict, st: dict, task: dict, wt: str) -> None:
    tid = task["id"]
    try:
        built = st["tasks"][tid]["status"] in ("todo", "rework")
        if built:
            builder_step(settings, st, task, wt)
        # a needs_sw task let SolidWorks go during its tests (status "testing"): another may hold it now, so its audit
        # waits for the loop to give it a lane again
        relane = built and bool(task.get("needs_sw")) and bool(settings.get("sw_free_during_tests"))
        if st["tasks"][tid]["status"] == "needs_audit" and not relane:
            audit_step(settings, st, task, wt)
    finally:
        release_worktree(wt, tid)       # the branch is free for any worktree, and for the merge
        killed = sweep_slot(wt) if settings.get("sweep_slots") else []
        if killed:
            say(f"{os.path.basename(wt)}: {len(killed)} process(es) left in the slot after {tid} killed: {', '.join(killed[:8])}")
    if settings.get("merge_frees_worker"):      # the loop merges it from its merge pool: this worker builds on
        return
    if st["tasks"][tid]["status"] in ("merge_queue", "merge_retry") and st["tasks"][tid]["audited"]:
        merge_task(settings, st, task)


def merge_only(settings: dict, st: dict, task: dict) -> None:
    """A task waiting to merge, run from the merge pool (`merge_frees_worker`): no worktree, no worker slot."""
    ts = st["tasks"][task["id"]]
    if ts["status"] in ("merge_queue", "merge_retry") and ts["audited"]:
        merge_task(settings, st, task)


# ---------------------------------------------------------------- reports
def metrics_rows() -> list[dict]:
    rows, mpath = [], os.path.join(STATE, "metrics.jsonl")
    if os.path.exists(mpath):
        with open(mpath, encoding="utf-8") as f:
            for line in f:
                try:
                    rows.append(json.loads(line))
                except ValueError:       # blank, or a line being appended right now
                    pass
    return [r for r in rows if isinstance(r, dict)]


def write_reports(tasks: list[dict], st: dict, live: bool, cad: bool = True, notes: list[str] | None = None) -> None:
    rows, passes, audits = [], 0, 0
    total_cost = sum(float(r.get("cost_usd") or 0.0) for r in metrics_rows())
    for t in tasks:
        ts = st["tasks"][t["id"]]
        if ts["status"] == "done":
            audits += ts["audits"]
            passes += 1 if (t["tier"] == 1 or ts["audits"] <= 1) else 0
        shown = ts["status"] + (" (held)" if ts.get("held") else "")
        rows.append(f"| {t['id']} | T{t['tier']} | {t['mode']} | {shown} | {ts['audits']} | {t['title']} |")
    done_n = sum(1 for t in tasks if st["tasks"][t["id"]]["status"] == "done")
    fp = f"{(100 * passes / done_n):.0f}%" if done_n else "n/a"
    extra = []
    held = [t["id"] for t in tasks if st["tasks"][t["id"]].get("held")]
    if held:
        extra.append("## Held (not dispatched until `run2.py release <ID>`)\n" + "\n".join(
            f"- {k} ({st['tasks'][k]['status']}): {st['tasks'][k].get('hold_note') or 'held'}" for k in held))
    hand = [t["id"] for t in tasks if st["tasks"][t["id"]]["status"] == HAND]
    if hand:
        extra.append("## Built outside the run (`run2.py submit <ID>` sends it to audit and merge)\n" + "\n".join(
            f"- {k}: {st['tasks'][k].get('hand_note') or 'by hand'}, in {st['tasks'][k].get('hand_wt') or '?'}"
            f" since {st['tasks'][k].get('hand_since') or '?'}" for k in hand))
    waiting = pending_inbox()
    if waiting:
        extra.append("## Inbox commands waiting (a task this run does not know yet, or a running task)\n"
                     + "\n".join(f"- {n}" for n in waiting))
    extra += notes or []
    with open(os.path.join(STATE, "STATUS.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write(f"# PX2 Run 2 status ({now_iso()}) — run is {'LIVE' if live else 'not running'}\n\n"
                f"**Done:** {done_n}/{len(tasks)} | **First-pass:** {fp} | **Audits:** {audits} | **List USD:** ${total_cost:.2f}\n\n"
                f"**Main:** {main_words(st)}\n\n"
                "| ID | Tier | Mode | Status | Audits | Title |\n|---|---|---|---|---|---|\n" + "\n".join(rows) + "\n"
                + "".join(f"\n{x}\n" for x in extra))
    needs = []
    if sw_halters(tasks, st["tasks"]):
        needs.append("# WARNING: All remaining SolidWorks tasks are halted until the parked CAD task below is resolved and CAD state is verified/restored.\n")
    for t in tasks:
        ts = st["tasks"][t["id"]]
        deps_done = all(st["tasks"][d]["status"] == "done" for d in t["deps"])
        if ts["status"] == "needs_human":
            whose = ("needs you (escalated by the coordinator)" if for_gabriel(ts) else
                     f"with the coordinator (not escalated: `run2.py escalate {t['id']} --note \"question\"`)")
            needs.append(f"## {t['id']} — {whose}\n{json.dumps(ts.get('decision_card') or {}, indent=2)}\n")
        elif ts.get("held"):        # held by the coordinator: not an ask (STATUS.md lists it)
            continue
        elif t["mode"] != "auto" and ts["status"] in ("todo", "rework") and deps_done:
            how = (f"yours, by hand; when it is done: `run2.py done {t['id']}`" if t["mode"] == "manual" else
                   f"yours, with one agent: `run2.py hand {t['id']}`, work there, commit, then `run2.py submit {t['id']}`")
            needs.append(f"## {t['id']} — {how}\n"
                         + "\n".join(f"- {a}" for a in t["acceptance"])
                         + (f"\n\nFrom the last audit or merge:\n{ts['rework_notes']}" if ts["rework_notes"] else "") + "\n")
        elif t.get("needs_sw") and ts["status"] in READY and deps_done and not cad:
            needs.append(f"## {t['id']} — SolidWorks task, waits for `run --cad` (close your own SolidWorks work first)\n")
    with open(os.path.join(STATE, "NEEDS_GABRIEL.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(needs) if needs else "Nothing waiting on Gabriel.\n")


def check_circuit_breaker(settings: dict, run_start_iso: str) -> str:
    mpath = os.path.join(STATE, "metrics.jsonl")
    if not os.path.exists(mpath):
        return ""
    rows = []
    with open(mpath, encoding="utf-8") as f:
        for line in f:
            if line.strip():
                try:
                    rows.append(json.loads(line))
                except json.JSONDecodeError:
                    pass
    total_cost = sum(r.get("cost_usd", 0.0) for r in rows)
    cap = float(settings.get("max_cost_usd") or 0.0)
    if cap > 0 and total_cost >= cap:
        return f"Cost circuit breaker tripped (${total_cost:.2f} >= ${cap:.2f})"
    d_lim = int(settings.get("max_denials_abort") or 0)
    run_rows = [r for r in rows if (r.get("t") or "") >= run_start_iso]
    if d_lim > 0 and len(run_rows) >= d_lim and all((r.get("denials") or 0) > 0 for r in run_rows[-d_lim:]):
        return f"Permission-denials circuit breaker tripped ({d_lim} consecutive sessions with denials)"
    return ""


# ---------------------------------------------------------------- the queue a live run works from
def index_queue(tasks: list[dict]) -> dict:
    """The task list with what ready_now needs: id map, downstream fan-out (critical path first), file order."""
    rev: dict[str, set[str]] = {t["id"]: set() for t in tasks}
    for t in tasks:
        for d in t["deps"]:
            if d in rev:
                rev[d].add(t["id"])
    downstream = {}
    for k in rev:
        seen_d, stack = set(), list(rev[k])
        while stack:
            x = stack.pop()
            if x not in seen_d:
                seen_d.add(x)
                stack.extend(rev[x])
        downstream[k] = len(seen_d)
    chain: dict[str, float] = {}        # est_h along the longest path from the task through what waits on it
    est = {t["id"]: float(t.get("est_h") or 0) for t in tasks}
    for k in reversed(topo_order(rev)):
        chain[k] = est[k] + max((chain[x] for x in rev[k]), default=0.0)
    crit = {t["id"]: float(t["priority"]) if "priority" in t else chain[t["id"]] for t in tasks}
    return {"tasks": tasks, "tmap": {t["id"]: t for t in tasks}, "downstream": downstream,
            "q_idx": {t["id"]: i for i, t in enumerate(tasks)}, "crit": crit}


def topo_order(rev: dict[str, set[str]]) -> list[str]:
    """Ids with every task before the tasks that wait on it (rev: {id: ids waiting on it}); acyclic (validate_queue)."""
    indeg = {k: 0 for k in rev}
    for k in rev:
        for x in rev[k]:
            indeg[x] = indeg.get(x, 0) + 1
    todo, out = [k for k, n in indeg.items() if n == 0], []
    while todo:
        k = todo.pop()
        out.append(k)
        for x in rev.get(k, ()):
            indeg[x] -= 1
            if indeg[x] == 0:
                todo.append(x)
    return out


def set_rank(Q: dict) -> None:
    """RANK from the queue now in use (pick_train reads it from the merge threads)."""
    rank = {t["id"]: (float(Q.get("crit", {}).get(t["id"], t.get("priority") or 0)), int(Q["downstream"].get(t["id"], 0)))
            for t in Q["tasks"]}
    RANK.clear()
    RANK.update(rank)


STAGE_RANK = {"merge_queue": 0, "merge_retry": 0, "needs_audit": 1, "rework": 2, "todo": 3}


def ready_key(t: dict, status: str, downstream: int, q_idx: int, crit: float | None = None) -> tuple:
    """Dispatch order (a01 F3): hours of critical path behind the task first (`crit`: its `priority`, else the est_h
    of the longest chain through it, index_queue), so order is set by data and `hold` is left for real conflicts;
    then the stage (merge, audit, rework, new), then the number of tasks downstream, then the file order."""
    return (-float(crit if crit is not None else t.get("priority") or 0), STAGE_RANK.get(status, 9), -downstream, q_idx)


def sw_halters(tasks: list[dict], states: dict, fingerprint=None) -> list[str]:
    """Ids of the parked needs_sw "edit" tasks that hold the other SolidWorks tasks back: the CAD may be half-changed.
    Not one whose last session left the CAD as it found it, e.g. a picture shown to Gabriel before the edit (2027-01-02).
    `cad_before` is written at its backup; the first look after it parked that finds the CAD still the same sets
    `cad_clean`, which stays while a later task changes the CAD. No record or no CAD folder: it halts.
    `fingerprint` (None: only read what is known) is called at most once, and only when a parked task needs it."""
    parked = [t["id"] for t in tasks if t.get("needs_sw") is True and states[t["id"]]["status"] == "needs_human"]
    ask = [k for k in parked if states[k].get("cad_before") and states[k].get("cad_clean") is None]
    if ask and fingerprint:
        now = fingerprint()
        for k in ask:
            states[k]["cad_clean"] = bool(now) and states[k]["cad_before"] == now
    return [k for k in parked if not states[k].get("cad_clean")]


def assign_sw_lanes(cands: list[dict], status, local_busy: bool, winder_ok: bool, winder_busy: bool) -> tuple[list[dict], dict, dict]:
    """(kept, {task id: "local" | "winder"}, {task id: why left out}) for ready tasks in dispatch order (pure).
    A needs_sw task about to build or be audited takes a SolidWorks lane: this PC's (one task at a time) or, for
    needs_sw "read", Winder's (one at a time, only when `winder_ok`), Winder first so this PC's stays free for edits.
    A "draft" takes Winder's or waits. A task that only merges takes none."""
    kept, lanes, why = [], {}, {}
    local_free, winder_free = not local_busy, winder_ok and not winder_busy
    for t in cands:
        if not (t.get("needs_sw") and status(t["id"]) in SW_PHASES):
            kept.append(t)
            continue
        if t.get("needs_sw") in (SW_READ, SW_DRAFT) and winder_free:
            lanes[t["id"]], winder_free = "winder", False
        elif t.get("needs_sw") == SW_DRAFT:
            why[t["id"]] = "sw_busy" if winder_busy or "winder" in lanes.values() else "winder_down"
            continue
        elif local_free:
            lanes[t["id"]], local_free = "local", False
        else:
            why[t["id"]] = "sw_busy"
            continue
        kept.append(t)
    return kept, lanes, why


def winder_lane_ok(settings: dict) -> bool:
    """Winder's SolidWorks can take a needs_sw "read" task: the lane is on, the FE runner's away file does not say
    Winder is away, and the SSH tunnel to its SolidWorks MCP answers (winder_sw.py's address; a 1 s connect)."""
    if not settings.get("winder_read_lane"):
        return False
    try:
        with open(settings.get("winder_away_file") or "", encoding="utf-8") as f:
            d = json.load(f)
        if time.time() >= dt.datetime.fromisoformat(d["from"]).timestamp():
            return False
    except (OSError, ValueError, KeyError, TypeError):
        pass        # no file, or one that cannot be read: Winder is not marked away (as winder_runner.away_state)
    host, _, port = str(settings.get("winder_sw_addr") or "").rpartition(":")
    try:
        import socket
        with socket.create_connection((host, int(port)), timeout=1):
            return True
    except (OSError, ValueError):
        return False


def idle_groups(why: dict) -> dict:
    """{reason: [task ids]} from ready_now's {task id: reason}, the biggest group first (the idle line, live.json)."""
    groups: dict[str, list[str]] = {}
    for k, r in why.items():
        groups.setdefault(r, []).append(k)
    return {r: sorted(v) for r, v in sorted(groups.items(), key=lambda kv: (-len(kv[1]), kv[0]))}


IDLE_CAUSE = {"memory": "memory", "sw_busy": "solidworks", "sw_halted": "solidworks", "no_cad": "solidworks", "winder_down": "solidworks",
              "retry_after": "merge", "dep_merge": "merge", "held": "held", "deps": "dependency"}
IDLE_ORDER = ("memory", "solidworks", "merge", "held", "dependency")    # nearest to starting first


def idle_workers(free: list[str], why: dict, stopping: bool = False) -> list[dict]:
    """live.json `idle_workers` for the dashboard: one {wt, why} per free slot, why in nothing-ready, dependency,
    solidworks, memory, merge, held, stopped. The slots take the causes of the waiting tasks nearest to starting, one
    task each (two free slots, one task waiting for SolidWorks and ten for dependencies: solidworks, dependency)."""
    if stopping:
        return [{"wt": w, "why": "stopped"} for w in free]
    causes = sorted((IDLE_CAUSE[r] for r in why.values() if r in IDLE_CAUSE), key=IDLE_ORDER.index)
    return [{"wt": w, "why": causes[i] if i < len(causes) else "nothing-ready"} for i, w in enumerate(free)]


def mem_gate(t: dict, heavy_running: bool, free_commit_gb: float | None, settings: dict) -> str:
    """Why a task may not start now for memory, or "" (a09 F5/F6: one policy instead of four thresholds). Only a task
    with mem_class "heavy" is gated: never two at once, and free commit (where MemoryError comes from) at least
    mem_heavy_commit_gb. Unreadable memory does not block."""
    if t.get("mem_class") != "heavy":
        return ""
    # a second one when much more is free (mem_second_heavy_commit_gb; 0 or unreadable memory: never two). The rule came
    # from a 16 GB PC and held a CAD resync for an hour with 16 GB free (Gabriel's PC has 32, 2027-01-01)
    second = float(settings.get("mem_second_heavy_commit_gb") or 0)
    if heavy_running and not (second and free_commit_gb is not None and free_commit_gb >= second):
        return "memory: another heavy task runs"
    need = float(settings.get("mem_heavy_commit_gb") or 0)
    if free_commit_gb is not None and free_commit_gb < need:
        return f"memory: free commit {free_commit_gb:.1f} GB < {need:g} GB"
    return ""


def queue_mtime() -> float:
    try:
        return os.path.getmtime(QUEUE_PATH)
    except OSError:
        return 0.0


def adopt_queue(st: dict, Q: dict, active: dict) -> None:
    """Work from the newest valid QUEUE.json. A running task keeps the definition its session started with; its new
    definition is taken when the session ends. A task taken out of the file while it runs stays until it ends.
    One field counts at once: needs_sw changed to "none" lets go of the SolidWorks lane (12-23: CAM-FLOW kept it 20
    minutes). The session keeps its own definition, so the CAD checks after it still run."""
    cur = Q["tmap"]

    def running(t: dict) -> dict:
        old = cur[t["id"]]
        return dict(old, needs_sw=False) if old.get("needs_sw") and not t.get("needs_sw") else old
    tasks = [running(t) if t["id"] in active and t["id"] in cur else t for t in Q["latest"]]
    ids = {t["id"] for t in tasks}
    tasks += [cur[k] for k in active if k not in ids and k in cur]
    with STATE_LOCK:
        with_tasks(st, tasks)
        save_state_unlocked(st)
    Q.update(index_queue(tasks))
    set_rank(Q)


def reload_queue(st: dict, Q: dict, active: dict) -> str:
    """QUEUE.json changed on disk (and has been still for 2 s): validate it like at startup, then adopt it. An invalid
    file is reported and ignored, the run keeps the queue it has. Returns a line for the log, or ''."""
    mtime = queue_mtime()
    if not mtime or mtime == Q["mtime"] or time.time() - mtime < 2:
        return ""
    Q["mtime"] = mtime
    read_at = time.time()
    try:
        settings, new, errs = validate_queue(read_queue_file())
        if not errs:
            errs = [f"{t['id']}: seed ref {t['seed']} does not exist in {MAIN}" for t in new
                    if t.get("seed") and t["id"] not in Q["tmap"]
                    and git_out(MAIN, "rev-parse", "--verify", "--quiet", t["seed"])[0] != 0]
            index_queue(new)        # the shape the loop needs: anything it cannot use is refused here, not in the loop
    except (OSError, ValueError) as exc:
        settings, new, errs = {}, [], [f"cannot read it: {exc}"]
    except Exception as exc:        # never let a malformed file stop the live run: it is a refused change like any other
        settings, new, errs = {}, [], [f"cannot use it: {exc!r}"]
    if errs:
        Q["error"], Q["error_at"] = "; ".join(errs)[:2000], now_iso()
        return "QUEUE.json changed but is not valid; the run keeps the queue it has:\n  " + "\n  ".join(errs[:20])
    old, new_ids = Q["tmap"], {t["id"] for t in new}
    added = [t["id"] for t in new if t["id"] not in old]
    changed = [t["id"] for t in new if t["id"] in old and t != old[t["id"]]]
    removed = [k for k in old if k not in new_ids]
    Q.update(latest=new, error="", error_at="", loaded=now_iso(), loaded_ts=read_at, workers_live=settings.get("workers_live"),
             run=run_header())
    adopt_queue(st, Q, active)
    msg = (f"QUEUE.json reloaded ({len(new)} tasks): added {', '.join(added) or 'none'}; "
           f"changed {', '.join(changed) or 'none'}; removed {', '.join(removed) or 'none'}")
    freed = [t["id"] for t in new if t["id"] in active and old.get(t["id"], {}).get("needs_sw") and not t.get("needs_sw")]
    if freed:
        msg += f"; SolidWorks lane let go at once by {', '.join(freed)}"
    later = [k for k in changed + removed if k in active]
    if later:
        msg += f"; running now, so updated when their session ends: {', '.join(later)}"
    if {k: v for k, v in settings.items() if k != "workers_live"} != {k: v for k, v in Q["settings"].items() if k != "workers_live"}:
        msg += "; settings changes take effect at the next restart (workers_live at once)"
    return msg


def queue_notes(Q: dict) -> list[str]:
    line = f"## Queue\nQUEUE.json in use since {Q['loaded']} ({len(Q['tasks'])} tasks); the run re-reads it when it changes."
    if Q["error"]:
        line += f"\n**The last change was refused ({Q['error_at']}), the queue above is still in use:** {Q['error']}"
    return [line]


def hand_holder(tid: str) -> str:
    """wt2\\hand_<ID> when it has the task's branch checked out (someone builds it there), else ''."""
    wt = os.path.join(WT_DIR, f"hand_{tid}")
    if not os.path.isdir(wt):
        return ""
    holder = holder_of(f"run2/{tid}")
    return wt if holder and os.path.normcase(os.path.normpath(holder)) == os.path.normcase(os.path.normpath(wt)) else ""


def write_json_atomic(path: str, data: dict) -> None:
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, indent=1)
    for _ in range(20):
        try:
            os.replace(tmp, path)
            return
        except PermissionError:
            time.sleep(0.1)


def sw_users(tasks: list[dict], st: dict, active: dict) -> list[str]:
    """Who holds SolidWorks: a running needs_sw task while it is built or audited (the auditor checks the CAD), and a
    needs_sw task built by hand while it can really be built: its deps are done and its branch is checked out somewhere.
    A task that only merges (tests, no SolidWorks) does not: the next SolidWorks task may start. If its merge fails, it
    goes back to rework and takes SolidWorks again only when it is dispatched again.
    No deadlock: a hand task whose deps are not all done holds nothing, so what it waits for can always be built and
    audited; one whose deps are done waits for nothing in the run (only for `submit`)."""
    tmap = {t["id"]: t for t in tasks}
    status = lambda k: st["tasks"][k]["status"]
    return ([k for k in active if tmap.get(k, {}).get("needs_sw") and status(k) in SW_PHASES
             and st["tasks"][k].get("sw_lane") != "winder"]     # Winder's SolidWorks is another lane (winder_users)
            + [t["id"] for t in tasks if t.get("needs_sw") and status(t["id"]) == HAND and t["id"] not in active
               and all(status(d) == "done" for d in t["deps"]) and holder_of(f"run2/{t['id']}")])


def winder_users(tasks: list[dict], st: dict, active: dict) -> list[str]:
    """The running needs_sw "read" task that uses Winder's SolidWorks while it is built or audited (one at a time)."""
    tmap = {t["id"]: t for t in tasks}
    return [k for k in active if tmap.get(k, {}).get("needs_sw") and st["tasks"][k]["status"] in SW_PHASES
            and st["tasks"][k].get("sw_lane") == "winder"]


def write_live(Q: dict, st: dict, active: dict, since: dict, args: argparse.Namespace, workers: int, started: str,
               live: bool = True, idle: dict | None = None) -> None:
    """run2_state\\live.json: what this run is doing right now, for the dashboard (read-only for everyone else)."""
    tasks, tmap = Q["tasks"], Q["tmap"]
    sw = lambda k: bool(tmap.get(k, {}).get("needs_sw"))
    users = sw_users(tasks, st, active)
    try:
        write_json_atomic(LIVE_JSON, {
            "live": live, "pid": os.getpid(), "started": started, "updated": now_iso(), "workers": workers,
            "cad": bool(args.cad), "stay": bool(getattr(args, "stay", False)),
            "active": {k: {"wt": os.path.basename(v[1]), "since": since.get(k, ""), "status": st["tasks"][k]["status"],
                           "needs_sw": sw(k), "sw_lane": st["tasks"][k].get("sw_lane", "") if sw(k) else "",
                           # waiting rather than working: a merge waiting for the merge worktree (another train in it)
                           "waiting_for": "merge" if (st["tasks"][k]["status"] in ("merge_queue", "merge_retry")
                                                      and k not in MERGE_NOW.get("train", []) + MERGE_NOW.get("waiting", [])) else ""}
                       for k, v in active.items()},
            # the dashboard's causes (idle_workers: one {wt, why} per free slot; gate: memory / stopped) and, for the
            # audit tools, why each waiting task is not started ({code: [ids]}, codes in run2/README.md "Scheduling")
            "idle_workers": (idle or {}).get("workers", []),
            "gate": (idle or {}).get("gate", {"reason": "", "since": ""}),
            "idle": (idle or {}).get("idle", {"free": [], "why": {}}),
            "settings": {"run_number": Q["settings"].get("run_number")},
            "run": Q.get("run") or {},      # QUEUE.json's run header: this run's name and start (new-run)
            "sw": {"busy_by": users, "winder_by": winder_users(tasks, st, active),
                   "merging": [k for k in active if sw(k) and st["tasks"][k]["status"] in ("merge_queue", "merge_retry")],
                   "testing": [k for k in active if sw(k) and st["tasks"][k]["status"] == "testing"],
                   "halted_by": sw_halters(tasks, st["tasks"])},
            "merge": dict(MERGE_NOW),
            "full_bg": dict(BG_FULL, todo=len((st.get("full_bg") or {}).get("todo") or []),
                            green_sha=(st.get("green_sha") or "")[:10], main_red=list(st.get("main_red") or []),
                            # added 12-21 (pilot): what "green" does not cover yet, and who holds the slow tests back
                            slow_pending=slow_pending(st), paused_by=list(BG_PAUSE.get("by") or []),
                            main=main_words(st)),
            "queue": {"loaded": Q["loaded"], "tasks": len(tasks), "error": Q["error"], "error_at": Q["error_at"]},
            "pending_inbox": pending_inbox()})
    except OSError:
        pass


# ---------------------------------------------------------------- the loop
def run_loop(args: argparse.Namespace) -> int:
    global RATE_LIMIT_UNTIL
    RATE_LIMIT_UNTIL = 0.0
    lock = try_lock()
    if lock is None:
        print("A run is already alive on this PC (run.lock is held). Use `status`, `done`, `unblock` or `stop`.")
        return 2
    for f in (STOP, STOP_NOW):
        if os.path.exists(f):
            os.remove(f)
    q_mtime, q_read = queue_mtime(), time.time()
    settings, tasks = load_queue()
    if git_out(MAIN, "rev-parse", "--abbrev-ref", "HEAD")[1] != "main":
        print(f"{MAIN} is not on branch main. Check it out and start again.")
        return 3
    if not git_out(MAIN, "config", "user.email")[1]:
        print(f"No git identity in {MAIN}: set user.name and user.email there (git -C ... config), then start again.")
        return 3
    for t in tasks:
        if t.get("seed") and git_out(MAIN, "rev-parse", "--verify", "--quiet", t["seed"])[0] != 0:
            print(f"{t['id']}: seed ref {t['seed']} does not exist in {MAIN} (git fetch origin?).")
            return 3
    st = with_tasks(read_state(), tasks)
    with STATE_LOCK:
        for cur in st["tasks"].values():      # a previous run was killed: nothing is half-done on disk that we rely on
            if cur["status"] == "doing":
                cur["attempts"] = max(cur["attempts"] - 1, 0)
                cur["status"] = "rework" if cur["attempts"] > 0 or cur["audits"] else "todo"
            elif cur["status"] == "auditing":
                cur["status"] = "needs_audit"
            elif cur["status"] == "testing":        # its session had ended; the run's targeted tests were cut short
                cur["status"] = "rework"
                cur["rework_notes"] = ("The run stopped while it ran your targeted tests; your commits are on the branch. "
                                       "Check them, run the targeted tests once, and finish as ready if they pass.\n"
                                       + (cur.get("rework_notes") or "")).strip()[-3000:]
        for t in tasks:     # built by hand before `hand` told the run (older run2.py): its branch is in wt2\hand_<ID>
            cur = st["tasks"][t["id"]]      # only a task waiting to be built: a done one stays done, a needs_human one
            if cur["status"] in ("todo", "rework") and hand_holder(t["id"]):     # keeps its card (and its SolidWorks halt)
                cur.update(status=HAND, hand_note=cur.get("hand_note") or "by hand (its branch was found checked out in its hand worktree)",
                           hand_wt=hand_holder(t["id"]), hand_since=cur.get("hand_since") or now_iso(), updated=now_iso())
        save_state_unlocked(st)
    for what in apply_inbox(st, {t["id"] for t in tasks}, q_read):
        say(what)
    if not args.dry_run:
        for what in free_old_slots(bool(settings.get("sweep_slots"))):
            say("restart: " + what)
    start_workers = args.workers or settings["max_workers"]
    workers = live_workers(settings.get("workers_live"), start_workers)
    wts = [os.path.join(WT_DIR, f"w{i + 1}") for i in range(workers)]
    active: dict = {}
    since: dict = {}
    free_wts = list(wts)
    Q = dict(index_queue(tasks), latest=None, mtime=q_mtime, settings=settings, loaded=now_iso(), loaded_ts=q_read, run=run_header(),
             error="", error_at="", workers_live=settings.get("workers_live"))
    set_rank(Q)
    lanes: dict = {}        # {task id: "local" | "winder"}: the SolidWorks lane the last ready_now gave each task
    why_not: dict = {}      # {task id: why it is not started} from the last ready_now: the idle line and live.json
    gate = {"reason": "", "since": ""}      # the memory gate holding a task back now, for live.json

    def ready_now() -> tuple[list[dict], bool]:
        out, waiting, why = [], False, {}
        tasks, tmap = Q["tasks"], Q["tmap"]
        status = lambda k: st["tasks"][k]["status"]
        local_busy = bool(sw_users(tasks, st, active))     # one SolidWorks task at a time (builder or auditor, by hand too)
        winder_busy = bool(winder_users(tasks, st, active))
        # a parked task that edits the CAD halts the SolidWorks tasks (the CAD may be half-changed); a "read" one saves nothing
        # one whose CAD is still as it was before its session (a question asked before the edit) halts nobody
        sw_halted = bool(sw_halters(tasks, st["tasks"], lambda: cad_fingerprint(Q["settings"])))
        for t in tasks:
            ts = st["tasks"][t["id"]]
            if t["id"] in active:
                continue
            if ts["status"] not in READY:
                if ts["status"] in ("needs_human", HAND):
                    why[t["id"]] = "parked" if ts["status"] == "needs_human" else "hand"
                continue
            if ts.get("held"):
                why[t["id"]] = "held"
                continue
            if t["mode"] != "auto" and ts["status"] in ("todo", "rework"):     # the building is Gabriel's; audit and merge are ours
                why[t["id"]] = "manual"
                continue
            undone = [d for d in t["deps"] if st["tasks"][d]["status"] != "done"]
            if undone:      # "dep_merge": every dep it waits for is only waiting to merge
                why[t["id"]] = "dep_merge" if all(status(d) in ("merge_queue", "merge_retry") for d in undone) else "deps"
                continue
            if t.get("needs_sw") and (not args.cad or (sw_halted and t["needs_sw"] != SW_DRAFT)):    # a draft works on copies
                why[t["id"]] = "no_cad" if not args.cad else "sw_halted"
                continue
            if ts["status"] == "merge_retry" and time.time() < ts["retry_after"]:
                waiting = True
                why[t["id"]] = "retry_after"
                continue
            if hand_holder(t["id"]):      # its branch is checked out in wt2\hand_<ID>: whoever works there has it
                why[t["id"]] = "hand"
                continue
            miss = missing_tests(t, MAIN) if ts["status"] == "todo" else []
            if miss:        # a wrong test path is found before a build, not at the tests after it
                why[t["id"]] = "parked"
                if not args.dry_run:
                    park(st, t["id"], f"{t['id']}: its tests name paths that are not in main: {', '.join(miss)}",
                         "Fix `tests` in QUEUE.json (the file part before ::), or list the files the task or a dep "
                         "creates in `tests_new`; then `run2.py unblock " + t["id"] + "`.",
                         ["Fix tests in QUEUE.json, then unblock", "Add them to tests_new, then unblock"], park_from="todo")
                continue
            out.append(t)
        out.sort(key=lambda t: ready_key(t, status(t["id"]), Q["downstream"][t["id"]], Q["q_idx"][t["id"]],
                                         Q["crit"][t["id"]]))
        wants_winder = not winder_busy and any(t.get("needs_sw") in (SW_READ, SW_DRAFT) and status(t["id"]) in SW_PHASES for t in out)
        filtered, ln, why_sw = assign_sw_lanes(out, status, local_busy, wants_winder and winder_lane_ok(settings), winder_busy)
        why.update(why_sw)
        heavy = any(tmap.get(k, {}).get("mem_class") == "heavy" and status(k) in RUNNING for k in active)
        commit, kept, held_back = None, [], ""
        for t in filtered:
            if t.get("mem_class") == "heavy" and status(t["id"]) in ("todo", "rework", "needs_audit"):
                if commit is None:
                    m = free_memory_gb()
                    commit = m[1] if m else -1.0
                g = mem_gate(t, heavy, commit if commit >= 0 else None, settings)
                if g:
                    why[t["id"]], held_back = "memory", held_back or f"{t['id']} waits, {g}"
                    continue
                heavy = True
            kept.append(t)
        if held_back.split(" waits")[0] != gate["reason"].split(" waits")[0]:      # once per task held back
            if held_back:
                say(f"memory wait: {held_back}")
            gate["since"] = now_iso() if held_back else ""
        gate["reason"] = held_back
        lanes.clear()
        lanes.update(ln)
        why_not.clear()
        why_not.update(why)
        return kept, waiting

    def someone_will_submit() -> bool:
        return any(st["tasks"][t["id"]]["status"] == HAND for t in Q["tasks"])

    if args.dry_run:
        print("Ready tasks:", [t["id"] for t in ready_now()[0]])
        write_reports(Q["tasks"], st, False, args.cad)
        return 0
    if not args.skip_preflight and not preflight(settings, st):
        print("The full suite is red on main. Nothing was started: fix main first (or --skip-preflight, knowingly).")
        return 4
    run_start_iso = now_iso()
    say(f"Run 2 started (workers={workers}, cad={args.cad}, stay={bool(args.stay)}"
        + (f", run={run_header()['name']}" if run_header().get("name") else "") + ")")
    wd = coord_module("sw_watchdog") if args.cad else None
    if wd is not None:      # restarts a hard-crashed or hung SolidWorks (Gabriel 12-14); one copy, by its heartbeat
        try:
            if wd.ensure_running():
                say("SolidWorks watchdog started (run2/coord/sw_watchdog.py)")
        except Exception as exc:
            say(f"SolidWorks watchdog not started: {exc!r}")
    bg_on = bool(settings.get("full_suite_background"))
    bg_stop = threading.Event()
    bg_thread = threading.Thread(target=bg_full_loop, args=(settings, st, bg_stop), daemon=True) if bg_on else None
    if bg_thread:
        bg_thread.start()
    if bg_on and settings.get("winder_suite"):
        threading.Thread(target=winder_suite_loop, args=(settings, st, bg_stop), daemon=True).start()
        say("slow tests also run on Winder (run2/coord/winder_suite.py)")
    if bg_on and settings.get("gh_suite"):
        threading.Thread(target=gh_suite_loop, args=(settings, st, bg_stop), daemon=True).start()
        say("slow tests also run on GitHub (run2/coord/gh_tests.py)")
    mpool = ThreadPoolExecutor(max_workers=8) if settings.get("merge_frees_worker") else None
    idle_said: tuple | None = None
    idle_line_said: list = [None]       # (free slots, idle_groups) last logged

    def idle_picture() -> tuple:
        return tuple(sorted((t["id"], st["tasks"][t["id"]]["status"], bool(st["tasks"][t["id"]].get("held"))) for t in Q["tasks"]))

    with ThreadPoolExecutor(max_workers=max(workers, WORKERS_LIVE_MAX)) as pool:     # room for workers_live to rise
      try:
        while not (os.path.exists(STOP) or os.path.exists(STOP_NOW)):
            msg = reload_queue(st, Q, active)
            if msg:
                say(msg)
            n = live_workers(Q["workers_live"], start_workers)
            if n != workers:
                say(f"workers now {n} (was {workers})")
                for i in range(len(wts), n):    # a new slot: wt2\w<i>, made by prepare_worktree at its first task like the others
                    wts.append(os.path.join(WT_DIR, f"w{i + 1}"))
                    free_wts.append(wts[-1])
                workers = n
            answers = globals().get("apply_answers")       # Gabriel's answered questions (escalate --option), when present
            try:
                for what in (answers() if answers else []):
                    if what:
                        say(what)
            except Exception as exc:        # never stop the run on an answer file
                say(f"answers not applied: {exc!r}")
            for what in apply_inbox(st, set(Q["tmap"]), Q["loaded_ts"]):
                say(what)
            ready, waiting = ready_now()
            cb = check_circuit_breaker(settings, run_start_iso)
            if cb:
                say(cb)
                notify_user("PX2 Run 2 paused", cb)
                if not active:
                    break
            else:
                if mpool is not None:       # merges need no worktree: they never take a worker slot
                    for t in [x for x in ready if st["tasks"][x["id"]]["status"] in ("merge_queue", "merge_retry")
                              and st["tasks"][x["id"]]["audited"]]:
                        ready.remove(t)
                        say(f"Merging {t['id']} ({st['tasks'][t['id']]['status']}), no worker held")
                        active[t["id"]] = (mpool.submit(merge_only, settings, st, t), "")
                        since[t["id"]] = now_iso()
                        idle_said = None
                busy = sum(1 for v in active.values() if v[1])      # merges from the merge pool hold no slot
                while busy < workers and ready:     # after lowering, slots above the count stay empty, nothing is stopped
                    usable = [w for w in free_wts if wts.index(w) < workers]
                    if not usable:
                        break
                    t = ready.pop(0)
                    wt = pick_worktree(usable, st["tasks"][t["id"]])
                    free_wts.remove(wt)
                    busy += 1
                    lane = lanes.get(t["id"], "")
                    if lane:        # read by sw_users / winder_users and by the builder and auditor steps
                        update_task(st, t["id"], sw_lane=lane)
                    say(f"Dispatching {t['id']} ({st['tasks'][t['id']]['status']}) -> {os.path.basename(wt)}"
                        + ((" (SolidWorks on Winder, on copies)" if t.get("needs_sw") == SW_DRAFT else " (SolidWorks on Winder, read-only)")
                           if lane == "winder" else ""))
                    active[t["id"]] = (pool.submit(process_task, settings, st, t, wt), wt)
                    since[t["id"]] = now_iso()
                    idle_said = None
            free_now = [os.path.basename(w) for w in wts[:workers] if w in free_wts]
            idle_now = idle_groups(why_not) if free_now else {}
            if free_now and (free_now, idle_now) != idle_line_said[0]:     # one line per change: why slots sit idle
                say(f"idle {', '.join(free_now)}: " + ("; ".join(f"{k} {len(v)} ({', '.join(v[:6])}{' ...' if len(v) > 6 else ''})"
                                                                 for k, v in idle_now.items()) or "nothing left to start"))
            idle_line_said[0] = (free_now, idle_now) if free_now else None
            write_reports(Q["tasks"], st, True, args.cad, queue_notes(Q))
            stopping = os.path.exists(STOP) or os.path.exists(STOP_NOW)
            write_live(Q, st, active, since, args, workers, run_start_iso,
                       idle={"idle": {"free": free_now, "why": idle_now},
                             "workers": idle_workers(free_now, why_not, stopping),
                             "gate": ({"reason": "stopped", "since": now_iso()} if stopping else
                                      {"reason": "memory", "since": gate["since"], "detail": gate["reason"]} if gate["reason"]
                                      else {"reason": "", "since": ""})})
            if not active:
                if (not waiting and not args.stay and not someone_will_submit()
                        and not (bg_thread and bg_thread.is_alive() and bg_full_pending(st))):
                    break
                if not waiting and idle_said != idle_picture():
                    hands = [t["id"] for t in Q["tasks"] if st["tasks"][t["id"]]["status"] == HAND]
                    say("Nothing to run now: waiting for commands, queue changes" + (" and hand-built tasks" if hands else "")
                        + " (`run2.py stop` ends the run)")
                    notify_user("PX2 Run 2 is idle", "Nothing more can run without you" + (f" (built by hand: {', '.join(hands)})" if hands else "")
                                + ". STATUS.md / NEEDS_GABRIEL.md")
                    idle_said = idle_picture()
                if not nap(15):
                    break
                continue
            done_futs, _ = wait([v[0] for v in active.values()], timeout=15, return_when=FIRST_COMPLETED)
            finished = [k for k, v in active.items() if v[0] in done_futs]
            for tid in finished:
                fut, wt = active.pop(tid)
                since.pop(tid, None)
                if wt:      # a merge from the merge pool held no worktree
                    free_wts.append(wt)
                    say(f"{os.path.basename(wt)} free after {tid} ({st['tasks'][tid]['status']})")
                try:
                    fut.result()
                except Exception as exc:
                    park(st, tid, f"{tid}: orchestrator error", repr(exc))
            if finished and Q["latest"] is not None:      # a task that ended may have a newer definition waiting
                adopt_queue(st, Q, active)
      except KeyboardInterrupt:      # Ctrl+C: sessions run in their own process group, so stop them ourselves
        say("Ctrl+C: stopping the running sessions now; their tasks go back in the queue.")
        open(STOP_NOW, "w").close()
      except Exception as exc:        # a bug in the loop: let the running sessions end, then stop and say so
        import traceback
        say("Run 2 loop error, stopping after the running sessions end:\n" + traceback.format_exc())
        notify_user("PX2 Run 2 stopped on an error", repr(exc))
      finally:
        for tid, (fut, wt) in active.items():       # stop was asked: let the sessions end (or be killed by STOP_NOW)
          try:
            fut.result()
          except Exception as exc:
            park(st, tid, f"{tid}: orchestrator error", repr(exc))
    if mpool is not None:
        mpool.shutdown(wait=True)
    bg_stop.set()
    if bg_thread:       # a chunk under way ends first (STOP_NOW kills it)
        bg_thread.join(timeout=float(settings["suite_timeout_s"]) * 2)
    PREWARM_STOP.set()      # a post-merge pre-warm under way is advisory: stopped, not waited for
    for th in threading.enumerate():
        if th.name == "merge-prewarm":
            th.join(timeout=60)
    for what in apply_inbox(st, set(Q["tmap"]), Q["loaded_ts"]):
        say(what)
    write_reports(Q["tasks"], st, False, args.cad, queue_notes(Q))
    write_live(Q, st, {}, {}, args, workers, run_start_iso, live=False)
    notify_user("PX2 Run 2 stopped", "Nothing more can run without you (STATUS.md / NEEDS_GABRIEL.md).")
    say("Run 2 stopped cleanly.")
    lock.close()
    return 0


def holder_of(branch: str) -> str:
    """Path of the worktree that has this branch checked out, or ''."""
    path = ""
    for line in git_out(MAIN, "worktree", "list", "--porcelain")[1].splitlines():
        if line.startswith("worktree "):
            path = line[9:]
        elif line == f"branch refs/heads/{branch}":
            return path
    return ""


def task_row(tid: str) -> dict:
    """The task's entry in state.json (read-only; a live run may be replacing the file this instant)."""
    for _ in range(20):
        try:
            return dict(read_state().get("tasks", {}).get(tid) or {})
        except (OSError, ValueError):
            time.sleep(0.1)
    return {}


def task_status(tid: str) -> str:
    return str(task_row(tid).get("status") or "todo")


def cmd_hand(task: dict) -> int:
    branch, wt = f"run2/{task['id']}", os.path.join(WT_DIR, f"hand_{task['id']}")
    status = task_status(task["id"])
    if status in RUNNING:
        print(f"{task['id']} is {status} in the live run. Wait until its session ends (`run2.py hold {task['id']}` "
              "keeps the run from starting it again), then hand it.")
        return 1
    if status == "done":
        print(f"{task['id']} is done. If it must change, `run2.py reopen {task['id']} --note ...` first.")
        return 1
    if holder_of(branch) not in ("", wt) and os.path.normcase(holder_of(branch)) != os.path.normcase(wt):
        print(f"{branch} is in use in {holder_of(branch)} (a session is working on it). Try again when it is free.")
        return 1
    if not holder_of(branch):
        ok, msg = prepare_worktree(wt, branch, task.get("seed", ""))
        if not ok:
            print("Could not prepare the worktree:", msg)
            return 1
    print(f"Worktree: {wt}\nBranch:   {branch}" + (f"  (starts from {task['seed']})" if task.get("seed") else "")
          + f"\nWork there with one agent, commit, then:  run2.py submit {task['id']}"
          + "\nThe run shows the task as `hand` and never dispatches it while it is built there.")
    return 0


def cmd_submit(task: dict) -> int:
    """Checks everything first and detaches the hand worktree last: a refused submit changes nothing."""
    tid, branch = task["id"], f"run2/{task['id']}"
    status = task_status(tid)
    if status in RUNNING:
        print(f"{tid} is {status} in the live run: a session works on {branch}. Nothing to submit.")
        return 1
    if status == "done":
        print(f"{tid} is done. If it must change, `run2.py reopen {tid} --note ...` first.")
        return 1
    if git_out(MAIN, "rev-parse", "--verify", "--quiet", f"refs/heads/{branch}")[0] != 0:
        print(f"{branch} does not exist. Start with: run2.py hand {tid}")
        return 1
    if git_out(MAIN, "rev-list", "--count", f"main..{branch}")[1].strip() == "0":
        print(f"{branch} has no commit ahead of main: nothing to submit.")
        return 1
    wt = holder_of(branch)
    if wt:
        name = os.path.basename(os.path.normpath(wt))
        if os.path.normcase(os.path.dirname(os.path.normpath(wt))) == os.path.normcase(os.path.normpath(WT_DIR)) \
                and (name == "merge" or re.fullmatch(r"w\d+", name)):
            print(f"{branch} is checked out in the run's worktree {wt}: the run is using it. Try again when it is free.")
            return 1
        if dirty(wt):
            print(f"Uncommitted files in {wt}. Commit them, then submit again:\n{dirty(wt)}")
            return 1
        if git_out(wt, "checkout", "--detach")[0] != 0:
            print(f"Could not free {branch} in {wt}. Nothing was submitted.")
            return 1
    ts = task_row(tid)
    if ts.get("held"):      # 12-30: two submitted tasks sat 48 min under their old hold and nothing said so
        print(f"{tid}: still HELD ({ts.get('hold_note') or 'held'}): release it too: run2.py release {tid}")
    return 0


# ---------------------------------------------------------------- questions to Gabriel (escalate --option --picture)
QUESTIONS = os.path.join(STATE, "questions")


def write_question(tid: str, question: str, options: list[str], picture: str, free: bool = False) -> tuple[str, str]:
    """run2_state/questions/<ID>.json for the asker (shape in run2/README.md, "Questions to Gabriel"). Returns
    (path, "") or ("", why not). Options: 2 to 4, the recommended one first. The picture is copied beside it."""
    if options and not 2 <= len(options) <= 4:
        return "", "give 2 to 4 --option values, the recommended one first"
    os.makedirs(QUESTIONS, exist_ok=True)
    pic = ""
    if picture:
        if not os.path.isfile(picture) or os.path.getsize(picture) > 8 << 20:
            return "", f"picture {picture} not found (or over 8 MB)"
        pic = os.path.join(QUESTIONS, tid + (os.path.splitext(picture)[1].lower() or ".png"))
        if os.path.normcase(os.path.abspath(picture)) != os.path.normcase(os.path.abspath(pic)):
            shutil.copyfile(picture, pic)
    card = {}
    for _ in range(20):
        try:
            card = dict(read_state().get("tasks", {}).get(tid, {}).get("decision_card") or {})
            break
        except (OSError, ValueError):
            time.sleep(0.1)
    card = {k: v for k, v in card.items() if k not in ESCALATION_KEYS}
    path = os.path.join(QUESTIONS, f"{tid}.json")
    old_answer = os.path.join(QUESTIONS, f"{tid}.answer.json")
    if os.path.exists(old_answer):          # escalated again: the earlier answer must not apply to the new question
        os.makedirs(os.path.join(QUESTIONS, "archive"), exist_ok=True)
        os.replace(old_answer, os.path.join(QUESTIONS, "archive", f"{tid}.{time.strftime('%Y%m%d_%H%M%S')}.answer.json"))
    q = {"id": tid, "status": "open", "asked_at": now_iso(), "question": question, "options": list(options),
         "kind": "ask" if free else "task",
         "recommended": 0 if options else None, "picture": pic or str(card.get("picture") or ""), "card": card,
         "answer_file": os.path.join(QUESTIONS, f"{tid}.answer.json")}
    write_json_atomic(path, q)
    append_line("questions.jsonl", json.dumps({"t": now_iso(), "event": "asked", "task": tid, "question": question,
                                               "options": options}))
    return path, ""


def apply_answer(tid: str) -> str:
    """Apply run2_state/questions/<ID>.answer.json. The recommended option (index 0) becomes the unblock note,
    verbatim; any other answer is left to the coordinator (status needs_coordinator, a log line it watches)."""
    qp, ap_ = os.path.join(QUESTIONS, f"{tid}.json"), os.path.join(QUESTIONS, f"{tid}.answer.json")
    try:
        with open(qp, encoding="utf-8") as f:
            q = json.load(f)
        with open(ap_, encoding="utf-8") as f:
            a = json.load(f)
    except (OSError, ValueError) as exc:
        return f"{tid}: no question and answer to apply ({exc})"
    if not isinstance(q, dict) or not isinstance(a, dict) or q.get("status") != "open":
        return f"{tid}: the question is not open ({q.get('status') if isinstance(q, dict) else '?'}): nothing applied"
    opts, opt, text = list(q.get("options") or []), a.get("option"), " ".join(str(a.get("text") or "").split())
    label = opts[opt] if isinstance(opt, int) and 0 <= opt < len(opts) else ""
    append_line("questions.jsonl", json.dumps({"t": now_iso(), "event": "answered", "task": tid, "option": opt,
                                               "text": text, "answered_at": a.get("answered_at") or ""}))
    if q.get("kind") == "ask":            # `run2.py ask`: no parked task to unblock, the coordinator applies it
        q.update(status="needs_coordinator", answer=a)
        write_json_atomic(qp, q)
        say(f"QUESTION_ANSWERED {tid}: {label or text[:120]!r} (asked with `ask`; the coordinator applies it)")
        return f"{tid}: answered; left for the coordinator"
    if opts and opt == q.get("recommended", 0):
        note = label + (f" ({text})" if text and text != label else "")
        post_cmd("unblock", tid, note)
        q.update(status="applied", answer=a, applied_at=now_iso())
        write_json_atomic(qp, q)
        return f"{tid}: answer applied as the unblock note: {note[:200]}"
    q.update(status="needs_coordinator", answer=a)
    write_json_atomic(qp, q)
    say(f"QUESTION_ANSWERED {tid}: not the recommended option ({label or text[:120]!r}); the coordinator applies it")
    return f"{tid}: answered with another option; left for the coordinator"


def apply_answers() -> list[str]:
    """Every open question with an answer file (for the run loop, or `run2.py answer --all`)."""
    try:
        names = sorted(n for n in os.listdir(QUESTIONS) if n.endswith(".answer.json"))
    except OSError:
        return []
    return [apply_answer(n[:-len(".answer.json")]) for n in names]


def scorecard(last: int) -> str:
    """The baseline's headline numbers for the last `last` finished tasks (run2_state: state.json, metrics.jsonl,
    audit_skips.jsonl, questions.jsonl). Compare with scratch/audit_next_run/baseline/baseline.md."""
    import statistics
    tasks = read_state().get("tasks", {})
    done = sorted((v.get("updated") or "", k) for k, v in tasks.items() if v.get("status") == "done")
    ids = [k for _, k in done[-last:]]
    rows = metrics_rows()
    by = {k: [r for r in rows if r.get("task") == k] for k in ids}
    med = lambda xs: f"{statistics.median(xs):.0f}" if xs else "-"
    mins = lambda rs, role: sum(float(r.get("wall_s") or 0) for r in rs if str(r.get("role", "")).startswith(role)) / 60
    builders = {k: [r for r in rs if str(r.get("role", "")).startswith("builder")] for k, rs in by.items()}
    first_pass = sum(1 for k in ids if len(builders[k]) <= 1 and int(tasks[k].get("audits") or 0) <= 1
                     and not int(tasks[k].get("merge_fails") or 0))
    walls = []
    for k in ids:
        if by[k]:
            try:
                t0 = dt.datetime.fromisoformat(min(r["t"] for r in by[k])[:19])
                walls.append((dt.datetime.fromisoformat((tasks[k].get("updated") or "")[:19]) - t0).total_seconds() / 3600)
            except (ValueError, KeyError):
                pass
    skips = []
    for name in ("audit_skips.jsonl", "questions.jsonl"):
        try:
            with open(os.path.join(STATE, name), encoding="utf-8") as f:
                skips.append([json.loads(x) for x in f if x.strip()])
        except (OSError, ValueError):
            skips.append([])
    sk = [x for x in skips[0] if x.get("task") in ids]
    qs = [x for x in skips[1] if x.get("task") in ids and x.get("event") == "asked"]
    bs = [r for k in ids for r in builders[k]]
    n = len(ids) or 1
    lines = [f"Scorecard: last {len(ids)} finished tasks ({ids[0] if ids else '-'} .. {ids[-1] if ids else '-'})",
             f"task wall, first session -> done (h, median): {statistics.median(walls):.1f}" if walls else "task wall: -",
             f"build min per task (median): {med([mins(by[k], 'builder') for k in ids])}",
             f"audit min per task (median): {med([mins(by[k], 'auditor') for k in ids])}",
             f"first pass (1 builder session, <=1 audit, no merge failure): {100 * first_pass / n:.0f}%",
             f"tasks with >1 builder session: {100 * sum(1 for k in ids if len(builders[k]) > 1) / n:.0f}%",
             f"builder sessions resumed for rework: {sum(1 for r in bs if r.get('purpose') == 'rework')}",
             f"pytest min per builder session (median): {med([float(r.get('test_s') or 0) / 60 for r in bs])}",
             f"cost per task, USD (median): {med([sum(float(r.get('cost_usd') or 0) for r in by[k]) for k in ids])}",
             f"cache reads per builder session, M tokens (median): "
             f"{statistics.median([float(r.get('tok_cache_r') or 0) / 1e6 for r in bs]):.1f}" if bs else "cache reads: -",
             f"audits skipped: {len(sk)} ({sum(1 for x in sk if x.get('kind') == 'auto tier')} auto tier, "
             f"{sum(1 for x in sk if x.get('kind') == 're-audit')} re-audit)",
             f"questions escalated to Gabriel: {len(qs)}",
             f"merge failures: {sum(1 for k in ids if int(tasks[k].get('merge_fails') or 0))} tasks"]
    return "\n".join(lines)


def main() -> int:
    for stream in (sys.stdout, sys.stderr):     # a cp1252 console cannot print every title or log line (status crashed)
        try:
            stream.reconfigure(errors="replace")
        except (AttributeError, ValueError):
            pass
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    p_run = sub.add_parser("run")
    p_run.add_argument("--workers", type=int, default=0)
    p_run.add_argument("--cad", action="store_true", help="also run the SolidWorks tasks (one at a time)")
    p_run.add_argument("--stay", action="store_true",
                       help="keep running when nothing is ready, waiting for commands and queue changes, until `stop`")
    p_run.add_argument("--dry-run", action="store_true")
    p_run.add_argument("--skip-preflight", action="store_true")
    sub.add_parser("status")
    p_stop = sub.add_parser("stop")
    p_stop.add_argument("--now", action="store_true", help="kill the running sessions instead of letting them end")
    for name in TASK_CMDS:
        p = sub.add_parser(name)
        p.add_argument("task_id")
        p.add_argument("--note", default="")
        if name == "escalate":
            p.add_argument("--option", action="append", default=[], help="2 to 4 answers, the recommended one first")
            p.add_argument("--picture", default="", help="one picture of the issue, copied to run2_state/questions/")
    p_ask = sub.add_parser("ask", help="a question for Gabriel that no parked task carries (through the asker)")
    p_ask.add_argument("question_id", help="an id that is no task's, e.g. PULL-VALUE")
    p_ask.add_argument("--note", required=True, help="the question, in his template")
    p_ask.add_argument("--option", action="append", default=[], help="2 to 4 answers, the recommended one first")
    p_ask.add_argument("--picture", default="", help="one picture, copied to run2_state/questions/")
    p_ans = sub.add_parser("answer", help="apply run2_state/questions/<ID>.answer.json")
    p_ans.add_argument("task_id", nargs="?", default="")
    p_ans.add_argument("--all", action="store_true")
    p_nr = sub.add_parser("new-run", help="archive this run's tasks and state, start a new run (stopped run only)")
    p_nr.add_argument("--name", required=True, help='the new run, e.g. "Run 4"')
    p_nr.add_argument("--old-name", default="", help="the run being archived, when QUEUE.json has no run header")
    p_nr.add_argument("--apply", action="store_true", help="do it (without: dry run)")
    p_sc = sub.add_parser("scorecard", help="headline numbers of the last N finished tasks")
    p_sc.add_argument("--last", type=int, default=20)
    args = ap.parse_args()
    if args.cmd == "escalate" and not args.note.strip():
        print('escalate needs the plain question for Gabriel: run2.py escalate <ID> --note "..."')
        return 2
    if not os.path.isdir(os.path.join(MAIN, ".git")) and not os.path.isfile(os.path.join(MAIN, ".git")):
        print(f"{MAIN} is not a git clone. Set PX2_ROOT, or check the folder.")
        return 3
    ensure_dirs()
    if args.cmd == "run":
        return run_loop(args)
    if args.cmd == "new-run":
        return cmd_new_run(args.name.strip(), args.old_name.strip(), args.apply)
    if args.cmd == "scorecard":
        print(scorecard(max(args.last, 1)))
        return 0
    if args.cmd == "ask":
        qid = args.question_id.strip()
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{1,60}", qid) or qid in {t["id"] for t in load_queue()[1]}:
            print(f"ask: {qid!r} must be a short id that is no task's (a parked task is asked with escalate).")
            return 2
        qpath, why = write_question(qid, args.note.strip(), [o.strip() for o in args.option if o.strip()],
                                    args.picture.strip(), free=True)
        print(f"Question for the asker: {qpath}" if qpath else f"ask {qid}: {why}. Nothing was asked.")
        return 0 if qpath else 2
    if args.cmd == "answer":
        for line in (apply_answers() if args.all or not args.task_id else [apply_answer(args.task_id)]):
            print(line)
        return 0
    _, tasks = load_queue()
    if args.cmd == "stop":
        open(STOP_NOW if args.now else STOP, "w").close()
        print("Stop asked:", "sessions are killed now, their tasks go back in the queue." if args.now else "running sessions finish first.")
        return 0
    if args.cmd in TASK_CMDS:
        tmap = {t["id"]: t for t in tasks}
        if args.task_id not in tmap and args.cmd in IMMEDIATE and re.fullmatch(r"[A-Z0-9][A-Z0-9_.-]{0,63}", args.task_id):
            post_cmd(args.cmd, args.task_id, args.note)
            print(f"{args.task_id} is not in QUEUE.json yet: the {args.cmd} is kept and applies when it arrives (7 days at most).")
            return 0
        if args.task_id not in tmap:
            print("Unknown task:", args.task_id)
            return 1
        if args.cmd == "hand":
            if cmd_hand(tmap[args.task_id]) != 0:
                return 1
            post_cmd("hand", args.task_id, args.note, wt=os.path.join(WT_DIR, f"hand_{args.task_id}"))
        else:
            if args.cmd == "submit" and cmd_submit(tmap[args.task_id]) != 0:
                return 1
            if args.cmd == "escalate" and task_status(args.task_id) == "needs_human":
                qpath, why = write_question(args.task_id, args.note.strip(), [o.strip() for o in args.option if o.strip()],
                                            args.picture.strip())
                if not qpath:
                    print(f"escalate {args.task_id}: {why}. Nothing was escalated.")
                    return 2
                print(f"Question for the asker: {qpath}")
            post_cmd(args.cmd, args.task_id, args.note)
    lock = try_lock()           # status / done / unblock: apply the inbox ourselves only when no run is alive
    st = with_tasks(read_state(), tasks)
    if lock is not None:
        for what in apply_inbox(st, {t["id"] for t in tasks}, time.time()):
            print(what)
        write_reports(tasks, st, False)
        lock.close()
    elif args.cmd != "status":
        print(f"{args.cmd} {args.task_id}: queued; the live run applies it within 15 s (for a task it is running: when "
              "its session ends; for a task added to QUEUE.json after it started: once it has re-read the file).")
    if args.cmd == "status":
        sp = os.path.join(STATE, "STATUS.md")
        print(open(sp, encoding="utf-8").read() if os.path.exists(sp) else "No status yet.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
