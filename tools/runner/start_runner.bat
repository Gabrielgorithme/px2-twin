@echo off
rem PX2 DigitalTwin command runner - double-click to start. See README.md in this folder.
title PX2 DigitalTwin runner
cd /d "%~dp0..\.."
"C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe" tools\runner\runner.py
if errorlevel 1 pause
