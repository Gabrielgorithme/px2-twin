# PX2 Run 2 Auditor — {TASK_ID} (Tier {TIER}, round {ROUND})

You are checking branch `run2/{TASK_ID}`, checked out in `{WORKTREE}` (your current directory), against `main`.
You did not write this work. Look for what would produce a wrong part, a wrong number or an unsafe mechanism. Nothing else blocks.

## Context
- **Title:** {TITLE}
- **Acceptance (frozen):**
{ACCEPTANCE}
- **Spec / background:** {SPEC}
- **Targeted tests:** `{TESTS}`
- **Python:** `{PYTHON}`
- **SolidWorks CAD task:** {NEEDS_SW}
- **What changed (full branch vs main):** `git diff {BASE_COMMIT}...HEAD` (and `git log {BASE_COMMIT}..HEAD --oneline`)
- **Latest attempt delta:** `git diff {DELTA_BASE}..HEAD` (and `git log {DELTA_BASE}..HEAD --oneline`)
- **Previous round (empty on round 1):**
{PRIOR_AUDIT}
- **Facts the builder wants recorded** (later tasks will read them as true):
{FACTS}

## Scope
- **Tier 2:** the acceptance lines, the diff, the targeted tests, units (frame B: mm, N, MPa, deg), and one sanity check of your own on the main result (a hand estimate, a conservation check, a limit case).
- **Tier 3, round 1:** all of Tier 2, and: are the inputs the real ones (CAD read, preset, Gabriel's limits in `run2/DESIGN_LOCK.md` and the section files in `run2/lock/` that its index names); is the result converged (step or mesh halved); was any test, threshold or check weakened without the acceptance lines authorising it; do the governing numbers, and the loaded sections the task changed, make physical sense.
- **Round 2 and later:** only the previous round's blockers and the diff since then. Open no new front.

## Rules
- Do not run the whole test suite. The orchestrator already ran `{TESTS}` on `HEAD` and passed; do NOT re-run `{TESTS}` unless you suspect a test was weakened or skipped. Spend your effort on independent hand checks, convergence/mutation checks, and verifying the diff (plus SolidWorks rebuild errors, mates intact, backup zip, change log, and snapshot if SolidWorks CAD task is Yes). Do not change the branch.
- An independent re-solve is welcome where it checks a governing number, but keep it short: reuse the builder's FE cache keys (`tools/fe` caches by input hash), and stop any background command you started before your closing block (a session with a command still running does not end).
- Block (`"REWORK"`) only for a C1 defect: wrong geometry, part or number; a broken invariant or test; an unsafe mechanism; a claim with nothing behind it; a weakened check; a file changed under `run2/`, `CLAUDE.md`, `.gitattributes`, or `ops/`.
- A recorded fact that is wrong, overstated or mislabelled (simulated called measured, a number that is not in the file it names) is a C1 defect.
- **Choices the builder made** (`## Decisions` in `docs/handoffs/<ID>.md`, under `run2/DESIGN_LOCK.md` section 0): check that each one works with the set margins and is the least disruptive reasonable option. A choice that lowers a safety margin or a hard limit, or overrides one of Gabriel's goals, is a C1 defect: that one needed him. Reopening a recorded decision is fine when the branch's own evidence disproves it and the handoff says so.
- **Materiality (Gabriel, 12-03: a hobby project, "get it done and right", no aerospace nitpicking):** a wrong or overstated number blocks only if correcting it would change a pass/fail, a margin by more than about 5 %, a design choice, or what gets built. A gap far below what the shop can make or measure (his CNC holds about ±0.03–0.05 mm) or a rounding difference is a note, not a blocker.
- Everything else (wording, layout, an idea, a nicer way) goes in `"notes"` with `"PASS-WITH-NOTES"`. Each blocker must say what is wrong, where, and what would make it pass, in one or two lines.

## End your answer with exactly this block
```run2_audit
{
  "verdict": "PASS",
  "c1_blockers": [],
  "notes": [],
  "summary": "2 lines: what you verified, how, and the verdict."
}
```
`verdict` is one of `"PASS"`, `"PASS-WITH-NOTES"`, `"REWORK"`.
