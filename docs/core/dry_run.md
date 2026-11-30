# Dry run DRY-01 (lane CORE)

End-to-end proof that a lane session can take a task through doing -> needs_audit -> rework -> needs_audit on this setup.

All values below are observations of this PC (measured on 2026-11-30), not physics.

| Item | Value |
|---|---|
| PC name | WINDER (`hostname` returns `Winder`) |
| Python | 3.13.14, `C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe` |
| Tests | **29 passed**, 0 failed, 0 skipped (29 collected), 1 warning, exit code 0 |
| Commit tested | `cff8b42` (`origin/main`, the base of `task/DRY-01`) plus this document and the report |
| Suite duration | 667 s with four other lanes running on the PC (CPU at 100 %); the MSI auditor measured 191 s |
| Date | 2026-11-30 |

The first submission measured the same count (29 passed) at `93cae7a`.

Reproduce, from the repository root:

```
C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe -m pytest -q
C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe -m pytest --collect-only
C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe -m pytest -o addopts=""
```

The third command prints the summary line: `29 passed, 1 warning in 667.17s`.

Note: `pyproject.toml` sets `addopts = "-q"`, so the prescribed `pytest -q` runs at `-qq` and prints no
"N passed" summary line, only one dot per test (29 dots) and the warnings block. Use `--collect-only`
("29 tests collected") or `-o addopts=""` to read a count. The test configuration was not changed.
One warning on every run: `StarletteDeprecationWarning` from `fastapi.testclient` (httpx); harmless today.
