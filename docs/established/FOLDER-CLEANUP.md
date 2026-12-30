# FOLDER-CLEANUP: established (audit round 1 passed, 2026-12-30)

- The 198 older CAD backups (95 doubles, 103 different, 12.9 GB, measured) are in D:/PX2_archive/2026-12_cleanup/PX2/_backups, on that one disk only until the new PC has its copy (docs/handoffs/FOLDER-CLEANUP.md)
- A program copy cannot go from C: to D: with git worktree move ('Improper link', measured on a dummy repository); copy it, then git worktree repair (docs/folders/RUN_STOPPED_STEPS.md)

## Superseded: do not use any more

- docs/folders/PLAN.md: 'Move with git worktree move' for rows A41, A42 and the two copies in scratch
