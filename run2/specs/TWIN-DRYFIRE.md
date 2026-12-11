# Spec for TWIN-DRYFIRE: FE colours frozen at their peak in dry fire (Gabriel 12-11 bug report)

Gabriel 12-11: "When I switch to dry fire, the FEA on the cams, riser, tensioner and maybe more stay frozen and don't
scale. They stay stuck at their peak all throughout. To be fixed. Just fix it, don't create 1000 tests for including
dry fire edge cases etc"

- In the dry-fire mode, the FE stress on each part must follow that part's load frame by frame, as it does in the
  normal shot. Today the cams, riser, tensioner (and possibly others) show their peak colour for the whole cycle.
- First read `docs/handoffs/TWIN-GAB4.md`: its item 4 fixed the sear stress staying after the shot. That may be the
  same cause (a field held at its peak, or a scale channel missing for dry fire). Reuse that fix where it applies.
- Find the cause. Fix it for every FE part in dry fire, not only the three named.
- Show the fix working: one short table of the peak stress on the cam, riser and tensioner at about five frames of the
  dry-fire cycle, before and after. It must rise and fall with the load.
- **Tests: Gabriel asked for no test sprawl.** Add at most one small regression check, and only if it is cheap (e.g.
  extend an existing twin test with a dry-fire frame-scaling assert). Existing tests stay green; none is loosened.
- Look lock: nothing else changes.
- `docs/handoffs/TWIN-DRYFIRE.md`: cause, fix, the table, and `## Decisions`. Keep it short.
