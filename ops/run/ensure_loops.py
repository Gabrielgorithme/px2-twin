#!/usr/bin/env python3
"""ensure_loops.py: the process watchdog for one PC. No AI in here.

    python ensure_loops.py run      start every loop defined for this PC in pcs.json, keep them alive,
                                    keep Windows awake, publish machine health. Leave the window open.
    python ensure_loops.py stop     ask all loops to stop after their current session
    python ensure_loops.py stop --now   stop and kill the running sessions
    python ensure_loops.py status   print the local heartbeats

Closing the window of `run` stops everything on this PC.
"""
from __future__ import annotations

import glob
import json
import os
import shutil
import subprocess
import sys
import time

sys.dont_write_bytecode = True  # no __pycache__ inside the git clone
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import px2ops as ops  # noqa: E402

ROOT, RUN = ops.ROOT, ops.RUN
LOOP = os.path.join(HERE, "loop.py")
STALE_S = 600          # a loop writes its heartbeat every 15-20 s
HEALTH_EVERY_S = 900


def say(msg: str) -> None:
    print(f"{ops.now()} [watchdog] {msg}", flush=True)


def loops_for_me() -> list[dict]:
    with open(os.path.join(HERE, "pcs.json"), encoding="utf-8") as f:
        c = json.load(f)
    return c["pcs"].get(ops.pc_name(), {}).get("loops", [])


def read_hb(name: str) -> dict:
    try:
        with open(os.path.join(RUN, name + ".hb"), encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}


def keep_awake(on: bool) -> None:
    if os.name != "nt":
        return
    try:
        import ctypes
        ES_CONTINUOUS, ES_SYSTEM_REQUIRED = 0x80000000, 0x00000001
        ctypes.windll.kernel32.SetThreadExecutionState(ES_CONTINUOUS | (ES_SYSTEM_REQUIRED if on else 0))
    except Exception as e:
        say(f"could not set keep-awake: {e}")


def kill_tree(p: subprocess.Popen) -> None:
    try:
        if os.name == "nt":
            subprocess.run(["taskkill", "/PID", str(p.pid), "/T", "/F"], capture_output=True)
        else:
            p.kill()
    except Exception:
        pass


def start(name: str) -> subprocess.Popen:
    logdir = os.path.join(ROOT, "logs", name)
    os.makedirs(logdir, exist_ok=True)
    out = open(os.path.join(logdir, "loop.out"), "a", encoding="utf-8")
    env = dict(os.environ, PX2_ROOT=ROOT, PYTHONDONTWRITEBYTECODE="1", PYTHONUTF8="1", PYTHONUNBUFFERED="1")
    say(f"starting loop {name}")
    return subprocess.Popen([sys.executable, LOOP, "--name", name], cwd=ROOT, stdout=out, stderr=subprocess.STDOUT,
                            stdin=subprocess.DEVNULL, env=env)


def publish_health(procs: dict, note: str = "") -> None:
    free_gb = shutil.disk_usage(ROOT).free / 1e9
    loops = {}
    for name, p in procs.items():
        h = read_hb(name)
        loops[name] = {"alive": p.poll() is None, "phase": h.get("phase"), "task": h.get("task"),
                       "heartbeat_age_s": int(time.time() - h.get("epoch", 0)) if h else None}
    relp = ops.rel("health", ops.pc_name() + ".json")
    obj = {"pc": ops.pc_name(), "time": ops.now(), "epoch": time.time(), "disk_free_gb": round(free_gb, 1),
           "loops": loops, "note": note}

    def fn():
        ops.write_json(relp, obj)
        return [relp]

    try:
        ops.mutate(fn, f"health {ops.pc_name()}")
    except Exception as e:
        say(f"could not publish health: {e}")


def run() -> None:
    for f in ("STOP", "STOP_NOW"):
        try:
            os.remove(os.path.join(ROOT, f))
        except OSError:
            pass
    keep_awake(True)
    procs: dict[str, subprocess.Popen] = {}
    restarts: dict[str, int] = {}
    last_health = 0.0
    say(f"watchdog running on {ops.pc_name()}, root {ROOT}. Leave this window open. Create {os.path.join(ROOT, 'STOP')} to stop.")
    try:
        while True:
            stopping = os.path.exists(os.path.join(ROOT, "STOP")) or os.path.exists(os.path.join(ROOT, "STOP_NOW"))
            wanted = {d["name"] for d in loops_for_me()}
            for name in sorted(wanted):
                p = procs.get(name)
                if p is not None and p.poll() is None:
                    h = read_hb(name)
                    if h and time.time() - h.get("epoch", 0) > STALE_S:
                        say(f"loop {name} heartbeat is stale: killing it")
                        kill_tree(p)
                        p.wait(timeout=60)
                    else:
                        continue
                if stopping:
                    continue
                if p is not None:
                    restarts[name] = restarts.get(name, 0) + 1
                    say(f"loop {name} exited with {p.returncode}; restart #{restarts[name]}")
                    if restarts[name] in (3, 10):
                        try:
                            ops.event("blocker", f"loop {name} on {ops.pc_name()} has restarted {restarts[name]} times")
                        except Exception:
                            pass
                    time.sleep(min(60, 5 * restarts[name]))
                procs[name] = start(name)
            for name in list(procs):
                if name not in wanted and procs[name].poll() is None:
                    say(f"loop {name} no longer in pcs.json: stopping it")
                    kill_tree(procs[name])
            if stopping and all(p.poll() is not None for p in procs.values()):
                say("all loops stopped")
                publish_health(procs, "stopped")
                break
            if time.time() - last_health > HEALTH_EVERY_S:
                publish_health(procs)
                last_health = time.time()
            time.sleep(20)
    except KeyboardInterrupt:
        say("interrupted: stopping loops")
        for p in procs.values():
            kill_tree(p)
    finally:
        keep_awake(False)


def main() -> None:
    cmd = sys.argv[1] if len(sys.argv) > 1 else "status"
    if cmd == "run":
        run()
    elif cmd == "stop":
        os.makedirs(ROOT, exist_ok=True)
        open(os.path.join(ROOT, "STOP"), "w").close()
        if "--now" in sys.argv:
            open(os.path.join(ROOT, "STOP_NOW"), "w").close()
        print("stop requested")
    else:
        for f in sorted(glob.glob(os.path.join(RUN, "*.hb"))):
            h = read_hb(os.path.basename(f)[:-3])
            print(f"{h.get('name', '?'):8} {h.get('phase', ''):24} {h.get('task', ''):10} {int(time.time() - h.get('epoch', 0)):6d} s ago")


if __name__ == "__main__":
    main()
