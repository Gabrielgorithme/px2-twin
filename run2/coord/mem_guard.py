"""Memory guard for Run 2 (coordinator tool, 2026-12-03).

Why: on 12-03 at 23:00 the full test suite at merge failed with numpy MemoryError. Free commit was 0.5 GB of 47.6:
SolidWorks held 18 GB private (103 documents loaded, plus a leak: 13.4 GB with no document open), and one FE
script held 9.6 GB. Every merge would have failed.

Run:  python -I C:/PX2work/main/run2/coord/mem_guard.py [--once]
It checks every 60 s and EXITS with one line as soon as an alarm holds (run it in the background; the exit is the
notification). --once prints the current numbers and exits.

Alarms: free commit < 4 GB, free RAM < 0.8 GB, or SolidWorks private memory > 10 GB.
What to do (CLAUDE.md, run notes): if no SolidWorks task is active (live.json sw.busy_by empty), save copies of dirty
documents (Extension.SaveAs with options 3 = silent + copy, to C:/PX2work/cad_scratch/unsaved_<date>/), then
CloseAllDocuments(True), and if SolidWorks still holds > 5 GB, close it (CloseMainWindow) and start it again.

--explorer: Windows Explorer piles up graphics memory shared with dwm.exe, about 1 GB an hour; no process size shows it.
On 12-27 it held 23.5 GB, commit was full and SolidWorks died. Restarting Explorer gave 26 GB back. Gabriel 12-27, asked
whether it may be restarted: "Yes and anytime you want". It restarts it only when it holds 6 GB or more; run_watch.py
calls it when free commit falls below 8 GB.
"""
import json, subprocess, sys, time
sys.stdout.reconfigure(encoding="utf-8")

PS = ("$o=Get-CimInstance Win32_OperatingSystem;"
      "$s=(Get-Process SLDWORKS -ErrorAction SilentlyContinue | Measure-Object PrivateMemorySize64 -Sum).Sum;"
      "'{0} {1} {2}' -f $o.FreePhysicalMemory,$o.FreeVirtualMemory,[double]$s")


def read():
    out = subprocess.run(["powershell", "-NoProfile", "-Command", PS], capture_output=True, text=True).stdout.split()
    ram_gb, commit_gb, sw_gb = float(out[0]) / 1048576, float(out[1]) / 1048576, float(out[2] or 0) / 1073741824
    return ram_gb, commit_gb, sw_gb


TOP = ("Get-Process | Group-Object ProcessName | ForEach-Object { '{0}|{1}|{2}' -f $_.Name,$_.Count,"
       "(($_.Group | Measure-Object PrivateMemorySize64 -Sum).Sum/1GB) }")


def top(n=4):
    """Biggest memory users by program (name xcount GB): says who to blame. Leaked headless Edge (msedge with
    --headless, user-data-dir under a worktree's scratch) and leftover pytest/python are the usual suspects besides
    SolidWorks."""
    rows = []
    for line in subprocess.run(["powershell", "-NoProfile", "-Command", TOP], capture_output=True, text=True).stdout.splitlines():
        try:
            nm, k, gb = line.split("|"); rows.append((float(gb.replace(",", ".")), nm, int(k)))
        except ValueError:
            pass
    return ", ".join(f"{nm} x{k} {gb:.1f} GB" for gb, nm, k in sorted(rows, reverse=True)[:n])


EXPLORER_GB = ("$p=@(Get-Process explorer -ErrorAction SilentlyContinue).Id; $s=0; foreach($i in $p){"
               "$s+=((Get-Counter \"\\GPU Process Memory(pid_${i}_*)\\Total Committed\" -ErrorAction SilentlyContinue).CounterSamples |"
               " Measure-Object CookedValue -Sum).Sum}; [string]::Format([cultureinfo]::InvariantCulture,'{0:F2}',$s/1GB)")
# Windows starts the shell again by itself after a kill; if it hasn't after 8 s, start it (explorer.exe alone = taskbar and desktop)
EXPLORER_RESTART = ("Stop-Process -Name explorer -Force -Confirm:$false; Start-Sleep 8;"
                    "if(-not (Get-Process explorer -ErrorAction SilentlyContinue)){ Start-Process explorer.exe; Start-Sleep 5 };"
                    "@(Get-Process explorer -ErrorAction SilentlyContinue).Count")


def _ps(cmd):
    return subprocess.run(["powershell", "-NoProfile", "-Command", cmd], capture_output=True, text=True, timeout=60).stdout.strip()


def explorer_gb():
    """Graphics memory Windows Explorer holds, GB (0.0 when it can't be read)."""
    try:
        return float(_ps(EXPLORER_GB))
    except (ValueError, subprocess.TimeoutExpired):
        return 0.0


def free_explorer(limit_gb=6.0):
    """Restart Explorer if it holds `limit_gb` or more. One line on what was done, "" = nothing."""
    gb = explorer_gb()
    if gb < limit_gb:
        return ""
    before = read()[1]
    running = _ps(EXPLORER_RESTART)
    ok = running not in ("", "0")
    return (f"EXPLORER_RESTARTED it held {gb:.1f} GB of graphics memory; free commit {before:.1f} -> {read()[1]:.1f} GB"
            + ("" if ok else "; IT IS NOT BACK: start explorer.exe"))


def sw_busy():
    try:
        live = json.load(open("C:/PX2work/run2_state/live.json", encoding="utf-8"))
        return live.get("sw", {}).get("busy_by", [])
    except Exception:
        return ["?"]


if __name__ == "__main__":
    if "--explorer" in sys.argv:
        print(free_explorer() or f"Explorer holds {explorer_gb():.2f} GB: left alone")
        sys.exit(0)
    if "--once" in sys.argv:
        r, c, s = read()
        print(f"free RAM {r:.1f} GB, free commit {c:.1f} GB, SolidWorks {s:.1f} GB, SW busy by {sw_busy()}; "
              f"Explorer graphics {explorer_gb():.1f} GB; top: {top()}")
        sys.exit(0)
    strikes = 0
    while True:
        try:
            r, c, s = read()
        except Exception:
            time.sleep(60)
            continue
        bad = c < 4 or r < 0.8 or s > 10
        strikes = strikes + 1 if bad else 0
        if strikes >= 2:   # two readings in a row, so a short peak does not wake anyone
            print(f"MEMORY ALARM {time.strftime('%H:%M')}: free RAM {r:.1f} GB, free commit {c:.1f} GB, "
                  f"SolidWorks {s:.1f} GB, SW busy by {sw_busy()}; top: {top()}")
            sys.exit(0)
        time.sleep(60)
