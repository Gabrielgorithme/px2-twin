# Audit CAD-SYNC #1 — PASS
Run 2, 2026-12-06T12:38:38+01:00, branch `run2/CAD-SYNC`.

Checked the diff since the previous round (`c3c665ba..HEAD`, single commit `bb4e58f5`), touching only [sync_fe.py](file:///C:/PX2work/wt2/w2/docs/tens_root/sync_fe.py) and [test_cad_sync.py](file:///C:/PX2work/wt2/w2/tests/test_cad_sync.py).

- **Scope & read-only paths:** `git diff --name-only main...HEAD -- run2/ CLAUDE.md .gitattributes ops/` is empty; no CAD files changed; both modified files have LF line endings (0 CRLF).
- **Environment restoration ([sync_fe.py](file:///C:/PX2work/wt2/w2/docs/tens_root/sync_fe.py#L70-L150)):** `_restore_process_env` matches the established Win32 workaround (`a5bcb6b9`), using `kernel32.SetEnvironmentVariableW` + `os.putenv`/`os.unsetenv` to restore saved variables and clear `PYTHONPATH`/`PYTHONHOME` when absent before `gmsh.initialize()`. Both `placed_half` and `mesh_step` wrap the body in `try/finally`, guard `gmsh.finalize()` with `gmsh.isInitialized()` (avoiding double-finalize when `root_fe._field_generate` already finalized), and always restore the environment.
- **Independent verification:**
  - Read the live Win32 environment block via `GetEnvironmentStringsW` before and after `gmsh.initialize()` and `sync_fe.placed_half('data/cad_exports/2026-12-05_CAD-SYNC_raw/Tensioner_2026-12-04_CAD-A3.step')`: `gmsh.initialize()` mutated only `['PATH', 'PYTHONPATH']`, and after `placed_half` the Win32 environment diff was `[]` with `git --version` succeeding in the same process (box `[-250.6876, -0.0506, 12.8994, -182.5294, 47.4402, 23.0006]`, half-volume `7877.15` mm³).
  - Exercised `sync_fe.mesh_step` on both normal (where `_field_generate` finalizes once) and exception paths with a mocked `gmsh`/`root_fe`: confirmed single finalize, environment restored, and `git --version` succeeds afterwards.
- **Tests ([test_cad_sync.py](file:///C:/PX2work/wt2/w2/tests/test_cad_sync.py#L225-L302)):** No existing assertions weakened; `test_step_part_lands_in_frame_b` adds child-process `PATH`/`PYTHONPATH` checks, and `test_placed_half_restores_process_env_after_gmsh` covers both normal and exception exit paths.

```run2_audit
{
  "verdict": "PASS",
  "c1_blockers": [],
  "notes": [],
  "summary": "Verified commit bb4e58f5 (docs/tens_root/sync_fe.py and tests/test_cad_sync.py): _restore_process_env restores the full Win32 environment block after gmsh in placed_half and mesh_step (normal and error paths) and keeps subprocess git working, checked live via GetEnvironmentStringsW and mock path tests. No read-only paths touched and no tests weakened; PASS."
}
```
