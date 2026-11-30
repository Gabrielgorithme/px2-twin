@echo off
rem PX2: start every loop defined for this PC and keep them alive. Leave this window open.
title PX2 watchdog
set PY=%USERPROFILE%\.venvs\px2-twin\Scripts\python.exe
set PX2_ROOT=C:\PX2work
"%PY%" -B C:\PX2work\main\ops\run\ensure_loops.py run
echo.
echo The watchdog has stopped. Press a key to close.
pause >nul
