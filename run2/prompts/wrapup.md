# PX2 Run 2 Wrap-up — {TASK_ID} (Tier {TIER})

The run stopped your session on `{TASK_ID}` because {WHY}. Any command you had running was killed. You now have **{MINUTES} minutes**, for a handover only: start no new computation, solve or test run.

1. Run `git status`. Commit the work that is coherent (LF line endings); leave out half-written files that would mislead.
2. In `docs/handoffs/{TASK_ID}.md`, write or update a `## Next steps` section: what is done and checked, what is left in order, the exact commands to resume, the cache keys or result files to reuse, and what was running when you were stopped (relaunch it, or why not). Commit it.
3. End with the closing block. Use `"status": "continue"` and a `"next"` line of two or three sentences. Use `"ready"` only if the whole task was in fact finished and checked before you were stopped.

```run2_result
{
  "status": "continue",
  "summary": "1-2 lines: where the task stands, numbers labelled simulated / measured / assumed.",
  "tests_run": "",
  "established": [],
  "superseded": [],
  "reason": null,
  "decision_card": null,
  "next": "what is left and where the notes are",
  "ideas": []
}
```
