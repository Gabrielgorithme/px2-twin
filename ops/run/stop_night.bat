@echo off
rem PX2: ask every loop on this PC to stop after its current session. Add --now to kill the sessions.
set PY=%USERPROFILE%\.venvs\px2-twin\Scripts\python.exe
set PX2_ROOT=C:\PX2work
"%PY%" -B C:\PX2work\main\ops\run\ensure_loops.py stop %*
"%PY%" -B C:\PX2work\main\ops\run\ensure_loops.py status
pause
