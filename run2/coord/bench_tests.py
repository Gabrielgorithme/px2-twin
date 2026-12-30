"""How many test processes and browsers does this PC run best? Measured on a small fixed mix, in 5 to 10 minutes.

    python run2/coord/bench_tests.py            measure and print the settings
    python run2/coord/bench_tests.py --save     the same, and the run uses them on this PC (run2/machine.py)

Run it on an idle PC, in a checkout with main's tests. The first time it builds the twin (some minutes, not counted).

1. N copies of the same CPU tests at once (4, 6, 8, 12, 16): the work done per minute says where more stops helping.
   One more pass at the chosen N with two BLAS threads.
2. 1, 2 and 4 browser shards at once, each with its own app server, on the graphics card (or SwiftShader without one).
A count is taken only when every test passed, and when no copy is slower than the same tests are on the 6-core PC the
time limits were chosen on: the limits stay as they are, so no test may run closer to them than there.

Results: scratch/bench_tests/result.json (ignored by git); --save also writes run2_state/machine_tuning.json.
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import threading
import time

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path[:0] = [os.path.join(REPO, "run2"), os.path.join(REPO, "px2_twin", "web", "3d", "checks")]
import machine  # noqa: E402
import run2  # noqa: E402
from browser_flags import backend, dxgi_adapters, gpu_flags  # noqa: E402
from headless_dump import dump_dom, kill_tree  # noqa: E402

OUT = os.path.join(REPO, "scratch", "bench_tests")
CPU_MIX = ["px2_twin/sims/slider_beam/test_rear_pin.py", "px2_twin/sims/string_opt/test_metrics.py",
           "px2_twin/sims/latch_contact/test_trig03_optA.py", "px2_twin/sims/carriage_statics/test_return_stroke.py"]
W3D = "px2_twin/web/3d/"
BROWSER_MIX = [W3D + "test_motion.py::test_motion_selftest_on_the_workstation",
               W3D + "test_view_mesh.py::test_view_mesh_browser",
               W3D + "test_limb_root_twin.py::test_limb_root_twin_browser",
               W3D + "test_ws2d.py::test_ws2d_browser_selftest"]
FLOOR = W3D + "test_fe_tex.py::test_fe_tex_browser_selftest"       # the longest single test, software rendering
# seconds of one copy on the 6-core PC (i7-10750H, 12-30): the CPU mix with 3 copies at once, the browser mix alone
REF_CPU_S, REF_BROWSER_S = 50.0, 100.0
BROWSER = next((p for p in (r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
                            r"C:\Program Files\Microsoft\Edge\Application\msedge.exe") if os.path.exists(p)), "")


def gpu_used_mb() -> int | None:
    try:
        out = subprocess.run(["nvidia-smi", "--query-gpu=memory.used", "--format=csv,noheader,nounits"],
                             capture_output=True, text=True, timeout=10).stdout
        return int(out.split()[0])
    except (OSError, ValueError, IndexError, subprocess.TimeoutExpired):
        return None


class Watch:
    """The largest use of memory (free commit) and of the graphics card's memory while it runs."""

    def __enter__(self) -> "Watch":
        self.c0, self.g0 = (run2.free_memory_gb() or (0, 0))[1], gpu_used_mb()
        self.c, self.g, self._end = self.c0, self.g0 or 0, threading.Event()
        self._t = threading.Thread(target=self._go, daemon=True)
        self._t.start()
        return self

    def _go(self) -> None:
        while not self._end.wait(1.0):
            self.c = min(self.c, (run2.free_memory_gb() or (0, self.c))[1])
            self.g = max(self.g, gpu_used_mb() or 0)

    def __exit__(self, *exc) -> None:
        self._end.set()
        self._t.join(15)
        self.commit_gb = round(self.c0 - self.c, 2)
        self.gpu_mb = None if self.g0 is None else self.g - self.g0


def copies(n: int, tests: list[str], tag: str, threads: int = 1, **env: str) -> dict:
    """The same tests in n pytest processes at once. {"wall", "slowest", "median", "ok", ...}, seconds of a copy."""
    d = os.path.join(OUT, f"{tag}_{n}_{threads}")
    os.makedirs(d, exist_ok=True)
    e = dict(os.environ, PYTHONUTF8="1", PYTHONDONTWRITEBYTECODE="1", PX2_TWIN_CACHE_DIR=os.path.join(OUT, "cache"),
             **{k: str(threads) for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS")}, **env)
    e.pop("PX2_TEST_TERSE", None)
    ps, took, t0 = [], [0.0] * n, time.time()
    with Watch() as w:
        try:
            for i in range(n):
                with open(os.path.join(d, f"{i}.txt"), "w", encoding="utf-8") as log:
                    ps.append(subprocess.Popen([sys.executable, "-m", "pytest", "-p", "no:cacheprovider",
                                                f"--basetemp={os.path.join(d, f't{i}')}", *tests], cwd=REPO, env=e,
                                               stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT))
            left = set(range(n))
            while left:
                for i in [i for i in left if ps[i].poll() is not None]:
                    took[i] = time.time() - t0
                    left.discard(i)
                time.sleep(0.1)
        finally:
            for p in ps:
                kill_tree(p)
    bad = [i for i, p in enumerate(ps) if p.returncode != 0]
    r = {"n": n, "threads": threads, "wall": round(max(took), 1), "median": round(sorted(took)[n // 2], 1), "ok": not bad,
         "per_min": round(60 * n / max(took), 2), "commit_gb": w.commit_gb, "gpu_mb": w.gpu_mb}
    print(f"  {n:2d} at once{f', {threads} BLAS threads' if threads > 1 else ''}: slowest {r['wall']:.0f} s, median {r['median']:.0f} s, "
          f"{r['per_min']:.1f} copies a minute, {w.commit_gb:.1f} GB of commit"
          + (f", {w.gpu_mb} MB on the card" if tag == "browser" and w.gpu_mb is not None else "")
          + ("" if not bad else f"; FAILED in {len(bad)}: see {os.path.join(d, f'{bad[0]}.txt')}"), flush=True)
    return r


def best(rows: list[dict], ref_s: float) -> dict | None:
    """The smallest count within 5 % of the most work per minute, among those that passed and are not slower than `ref_s`."""
    good = [r for r in rows if r["ok"] and (r["wall"] <= ref_s or not ref_s)]
    top = max((r["per_min"] for r in good), default=0)
    return next((r for r in sorted(good, key=lambda r: r["n"]) if r["per_min"] >= 0.95 * top), None)


def renderer() -> str:
    """What the test browser draws with, asked of the browser itself."""
    page = ("data:text/html,<body><script>const g=document.createElement('canvas').getContext('webgl2'),"
            "e=g%26%26g.getExtension('WEBGL_debug_renderer_info');"
            "document.body.textContent='R['+(e?g.getParameter(e.UNMASKED_RENDERER_WEBGL):'none')+']'</script>")
    prof = os.path.join(OUT, f"profile_{os.getpid()}")
    dom = dump_dom([BROWSER, "--headless=new", *gpu_flags(), "--no-first-run", f"--user-data-dir={prof}", "--dump-dom", page], prof, 60)
    return dom.split("R[")[-1].split("]")[0] if "R[" in dom else "no answer"


def main() -> int:
    ap = argparse.ArgumentParser(description=(__doc__ or "").split("\n")[0])
    ap.add_argument("--save", action="store_true", help="the run uses the result on this PC")
    ap.add_argument("--shards", default="4,6,8,12,16")
    ap.add_argument("--browsers", default="1,2,4")
    ap.add_argument("--floor", action="store_true", help="also time the longest single test alone (some minutes more)")
    a = ap.parse_args()
    counts, bcounts = ([int(x) for x in v.split(",") if x] for v in (a.shards, a.browsers))
    os.makedirs(os.path.join(OUT, "cache"), exist_ok=True)
    m, mem = machine.probe(), run2.free_memory_gb() or (0.0, 0.0)
    idle = run2.idle_cores(3.0) or 0.0
    print(f"PC: {machine.signature(m)}; free {mem[0]:.1f} GB RAM, {mem[1]:.1f} GB commit; {idle:.1f} idle threads")
    if idle < 0.85 * m["logical"]:
        print("  The PC is not idle: the numbers below are too low.")
    cards = [n for n, soft in dxgi_adapters() if not soft] if os.name == "nt" else []
    drawn = renderer() if BROWSER and bcounts else ""
    print(f"Graphics: {', '.join(cards) or 'none'}; tests ask for {backend()}; the browser draws with: {drawn or 'not asked'}")
    if any("NVIDIA" in c.upper() for c in cards) and drawn and "NVIDIA" not in drawn.upper():
        print("  NOT the graphics card: set Edge to 'High performance' in Windows' graphics settings, then run this again.")

    print("CPU tests", flush=True)
    cpu = [copies(n, CPU_MIX, "cpu") for n in counts if n <= max(m["logical"], 1)]
    pick = best(cpu, REF_CPU_S)
    if pick:
        two = copies(pick["n"], CPU_MIX, "cpu", threads=2)
        threads = 2 if two["ok"] and two["per_min"] > 1.05 * pick["per_min"] and two["wall"] <= (REF_CPU_S or 1e9) else 1
        cpu.append(two)

    web: list[dict] = []
    if bcounts:
        print("Browser tests (the twin is built first when it is not on disk)", flush=True)
        t0 = time.time()
        env = dict(os.environ, PX2_TWIN_CACHE_DIR=os.path.join(OUT, "cache"), PYTHONUTF8="1")
        subprocess.run([sys.executable, "-c", run2.PREWARM_SCRIPT, "p2_sized", "p2_pick"], cwd=REPO, env=env,
                       stdout=subprocess.DEVNULL, check=True)
        print(f"  twin on disk after {time.time() - t0:.0f} s; one pass that does not count (it fills the server's answers):", flush=True)
        copies(1, BROWSER_MIX, "browser_warm", PX2_TOY_WARM="0")
        web = [copies(n, BROWSER_MIX, "browser", PX2_BROWSER_SLOTS=str(n), PX2_TOY_WARM="0") for n in bcounts]
    wpick = best(web, REF_BROWSER_S)

    got: dict = {}
    if pick:
        top = pick["n"]
        got = {"suite_shards": min(top, max(3, top // 2)), "suite_shards_max": top, "suite_shard_threads": threads,
               "full_bg_chunk_s": 400 * top}
        if wpick:
            per = wpick["commit_gb"] / wpick["n"]
            got.update(suite_browser_shards=min(wpick["n"], top), suite_browser_commit_gb=max(2.0, round(1.2 * per, 1)))
    res = {"machine": machine.signature(m), "settings": got, "renderer": drawn, "cpu": cpu, "browser": web}
    if a.floor:
        print("The longest single test, alone", flush=True)
        res["floor"] = copies(1, [FLOOR], "floor", PX2_TOY_WARM="0")
    with open(os.path.join(OUT, "result.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(res, f, indent=1)
    if not got or (bcounts and not wpick):
        print("No settings: " + ("no CPU count" if not got else "no browser count") + " passed and stayed as fast as the 6-core PC.")
    print("Recommended: " + (json.dumps(got) or "nothing"))
    print(f"Next checks: {FLOOR} on this card. Time it as it is with --floor (software drawing), then run it a few times in a "
          "working copy whose test starts Edge without the SwiftShader flags; on another card it was 8 times as fast but failed "
          "sample_step_ratio in one of two runs. Software drawing stays the default.")
    if a.save and got and machine.larger_pc(m):
        path = os.path.join(run2.STATE, machine.TUNING_FILE)
        if not os.path.isdir(run2.STATE):
            print(f"Not saved: {run2.STATE} is not there.")
            return 1
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            json.dump(res, f, indent=1)
        print(f"Saved in {path}; `python run2/machine.py` shows what the run gets.")
    elif a.save:
        print("Not saved: this PC keeps QUEUE.json's values." if got else "Not saved.")
    return 0 if got else 1


if __name__ == "__main__":
    sys.exit(main())
