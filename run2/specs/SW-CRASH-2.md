# SW-CRASH-2: SolidWorks opens files without a window, and is restarted after an internal fault

## Why
14 crashes from 12-21 to 12-24. The study `C:/PX2work/scratch/sw_crash/FINDINGS.md` finds no single cause, but two patterns cover 8: a visible window being drawn or loaded (5), and a process kept in use after an internal fault (5 of 6 crashed later). Both crashes since the new graphics driver died inside `open_doc` of an assembly. Gabriel 12-21: improve the agents' SolidWorks interface every run.

## Inputs to use, not re-derive
- The study, its table and its four proposed changes. `C:/Users/gabri/Documents/GitHub/GG-SolidWorks-MCP/sw2025` (`sw_nodraw.py`, `server.py`, `swmcp_core`), `run2/coord/sw_watchdog.py`, `tools/cad_sync*`.

## Steps
1. **On Winder, on copies:** 100 opens of A. Slider and PX2 with the window visible, 100 with `DocumentVisible(False, type)` around `OpenDoc*`, same CPU load, one process each. Count crashes, time per open. If the visible run never crashes, say plainly that the test proves nothing and judge the hidden mode only by "does everything still work".
2. Hidden mode through every helper the skill documents (`active_doc()`, selections, snapshots, interference, rebuild, save, mirror, configurations): what needs a window gets one just for that call.
3. After "The server threw an exception" (-2147417851) or a Windows event 1000 for SLDWORKS: the script stops, saves nothing, reports `restart_needed`; the watchdog restarts when no document is open or unsaved. A document nobody of the run opened is never closed (it may be Gabriel's).
4. A script leaves no document open: a warning in the result when it does. `cad_sync` uses the same freeze and hidden open.
5. The watchdog logs memory, handles and GDI objects once a minute, and keeps the crash records with a time stamp as today.
6. Only when 1 to 4 pass on Winder: the same on this PC, server restarted at a moment when no task holds the SolidWorks lane. A switch turns hidden mode off again in one line.
7. The two skills (solidworks-2025-mcp, solidworks-rehearse-replay): the new rules in a few lines, and the study's facts (close then activate is fine; hours since start don't matter).

## Done when
Tests in the MCP repository pass on both PCs, hidden opens work for every documented helper, and the watchdog restarts after a simulated internal fault without touching an unknown document.

## Size and budget
- Size: 3 agent-hours. Test budget: 15 min. Memory class: light. needs_sw: draft (Winder). Audit tier hint: full

## Out of scope; stop and park if
Any save in Gabriel's files. Changing SolidWorks' or Windows' settings. Personal data, host names or addresses in the public repository.
