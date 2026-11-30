# Dry run DRY-01 (lane CORE)

End-to-end proof that a lane session can take a task through doing -> needs_audit on this setup.

| Item | Value |
|---|---|
| PC name | WINDER (`hostname` returns `Winder`) |
| Python | 3.13.14, `C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe` |
| Tests | **29 passed**, 0 failed, 0 skipped (29 collected), exit code 0 |
| Commit tested | `93cae7a` on `task/DRY-01` (= `origin/main` at session start) |
| Date | 2026-11-30 |

Reproduce, from the repository root:

```
C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe -m pytest -q
C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe -m pytest --collect-only
```

Note: `pyproject.toml` sets `addopts = "-q"`, so `pytest -q` runs at `-qq` and prints no
"N passed" summary line, only one dot per test (29 dots) and the warnings block. The count
above is from the 29 dots, exit code 0 and `--collect-only` ("29 tests collected").
One warning on every run: `StarletteDeprecationWarning` from `fastapi.testclient` (httpx); harmless today.
