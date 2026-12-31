"""Test settings that follow the PC (12-30: the run moves to a PC with 24 cores; today's has 6).

QUEUE.json's suite_* values were chosen on a PC with 6 cores / 12 threads. With `suite_follow_machine` true:
  * a PC with at most SMALL_THREADS logical processors keeps every QUEUE.json value: nothing changes there;
  * a larger one gets `larger_pc()`, computed from its cores and memory;
  * values measured by `python run2/coord/bench_tests.py --save` (run2_state/machine_tuning.json, never in git) go over
    both, only on the PC they were measured on (`signature`).
Only the settings named in TUNABLE can change, all of them about how the same tests are spread. pick_shards still lowers
the number of shards when memory is short.

    python run2/machine.py        what this PC is and the settings it gets
"""

from __future__ import annotations

import functools
import json
import os
import shutil

SMALL_THREADS = 12
TUNING_FILE = "machine_tuning.json"
TUNABLE = {"suite_shards", "suite_shards_max", "suite_shard_threads", "suite_shard_commit_gb", "suite_commit_reserve_gb",
           "suite_browser_shards", "suite_browser_commit_gb", "suite_toy_jobs", "full_bg_chunk_s", "nightly_spread"}


# SolidWorks 2027: beside 2025 on the first PC, in the plain folder on one that never had 2025
SW_2027 = r"C:\Program Files\SOLIDWORKS Corp\SOLIDWORKS (2)\SLDWORKS.exe"
LOCAL_FILE = r"C:\PX2work\local.json"        # this PC's own settings, not in git


def solidworks_exe(default: str = SW_2027, local: str = LOCAL_FILE) -> str:
    """The SolidWorks to start here: `default` where it is installed, else "solidworks_exe" of local.json."""
    if os.path.isfile(default):
        return default
    try:
        with open(local, encoding="utf-8-sig") as f:
            p = json.load(f).get("solidworks_exe")
    except (OSError, ValueError, AttributeError):
        p = None
    return p if isinstance(p, str) and os.path.isfile(p) else default


def find_claude(name: str = "claude", home: str = "") -> str | None:
    """The claude command: `name` on the PATH, else where Anthropic's installer puts it (its folder is not on the PATH of
    every PC: WINDESK, 12-31). None when there is none."""
    found = shutil.which(name)
    if found or name != "claude":
        return found
    p = os.path.join(home or os.path.expanduser("~"), ".local", "bin", "claude.exe" if os.name == "nt" else "claude")
    return p if os.path.isfile(p) else None


def _core_classes() -> list[tuple[int, int]]:
    """(efficiency class, logical processors) of every core; [] when Windows does not say."""
    if os.name != "nt":
        return []
    import ctypes
    import struct

    k32 = ctypes.WinDLL("kernel32", use_last_error=True)
    size = ctypes.c_ulong(0)
    k32.GetLogicalProcessorInformationEx(0, None, ctypes.byref(size))       # 0: RelationProcessorCore
    buf = ctypes.create_string_buffer(size.value)
    if not size.value or not k32.GetLogicalProcessorInformationEx(0, buf, ctypes.byref(size)):
        return []
    out, at = [], 0
    while at < size.value:      # Relationship, Size, Flags, EfficiencyClass, Reserved[20], GroupCount, then GROUP_AFFINITY
        _, n, _, cls = struct.unpack_from("<IIBB", buf.raw, at)
        groups = struct.unpack_from("<H", buf.raw, at + 30)[0]
        masks = [struct.unpack_from("<Q", buf.raw, at + 32 + 16 * g)[0] for g in range(groups)]
        out.append((cls, sum(bin(m).count("1") for m in masks)))
        at += n
    return out


@functools.lru_cache(maxsize=1)
def probe() -> dict:
    """{"logical", "fast", "small", "ram_gb"}: logical processors, cores of the fastest class and the others, memory."""
    logical = os.cpu_count() or 1
    try:
        cores = _core_classes()
    except Exception:
        cores = []
    top = max((c for c, _ in cores), default=0)
    fast = sum(c == top for c, _ in cores) or logical
    ram = 0.0
    if os.name == "nt":
        try:
            import ctypes
            kb = ctypes.c_ulonglong(0)
            if ctypes.windll.kernel32.GetPhysicallyInstalledSystemMemory(ctypes.byref(kb)):
                ram = kb.value / 2**20
        except Exception:
            pass
    return {"logical": logical, "fast": fast, "small": len(cores) - fast if cores else 0, "ram_gb": round(ram)}


def signature(m: dict) -> str:
    return f"{m['logical']} threads, {m['fast']}+{m['small']} cores, {m['ram_gb']} GB"


def larger_pc(m: dict) -> dict:
    """The settings of a PC with more than SMALL_THREADS logical processors, before anything is measured on it; {} for
    a smaller one. Half the logical processors at most (the workers, SolidWorks and the browsers' own processes need
    the rest), and what the memory holds. One BLAS thread a shard: with this many shards more only slows them."""
    if m["logical"] <= SMALL_THREADS or m["ram_gb"] < 24:
        return {}
    reserve, shard = 8.0, 1.2
    top = max(4, min(16, m["logical"] // 2, int((m["ram_gb"] - reserve) / 2.0)))
    return {"suite_shards": max(3, top // 2), "suite_shards_max": top, "suite_shard_threads": 1,
            "suite_shard_commit_gb": shard, "suite_commit_reserve_gb": reserve,
            "suite_browser_shards": min(4, top // 3), "suite_toy_jobs": 3,
            # serial seconds of one background chunk: with 480 s, each long file is a chunk of its own on one shard
            "full_bg_chunk_s": 400 * top, "nightly_spread": True}


def measured(state_dir: str, m: dict) -> dict:
    """The settings the bench saved on this very PC, else {}."""
    try:
        with open(os.path.join(state_dir, TUNING_FILE), encoding="utf-8") as f:
            data = json.load(f)
        if data.get("machine") != signature(m):
            return {}
        return {k: v for k, v in data["settings"].items() if k in TUNABLE and isinstance(v, (int, float)) and v >= 0}
    except (OSError, ValueError, KeyError, AttributeError, TypeError):
        return {}


def follow(settings: dict, state_dir: str, m: dict | None = None) -> dict:
    """`settings` for this PC (unchanged without `suite_follow_machine`)."""
    if not settings.get("suite_follow_machine"):
        return settings
    m = m or probe()
    return {**settings, **larger_pc(m), **measured(state_dir, m)}


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    from run2 import DEFAULTS, STATE, load_queue
    with open(os.path.join(here, "QUEUE.json"), encoding="utf-8") as fh:
        own = {**DEFAULTS, **json.load(fh)["settings"]}
    now = load_queue()[0]
    print(f"This PC: {signature(probe())}. Measured settings: {measured(STATE, probe()) or 'none'}")
    for key in sorted(TUNABLE):
        print(f"  {key:26s} {now.get(key)}" + ("" if own.get(key) == now.get(key) else f"   (QUEUE.json: {own.get(key)})"))
