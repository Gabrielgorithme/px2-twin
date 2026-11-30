#!/usr/bin/env python3
"""boot_headless_test.py: bootstrap check of the real headless command line (BOOTSTRAP Part 1 step 8, Part 2 step 6).

Runs one session through loop.run_claude, exactly as a loop does, in a scratch clone, and prints the
session's answer and its permission denials. Run it with the venv's python.exe from anywhere:

    python.exe C:\\PX2work\\main\\ops\\run\\boot_headless_test.py lane        the lane sequence
    python.exe C:\\PX2work\\main\\ops\\run\\boot_headless_test.py tools       which MCP servers a session sees
    python.exe C:\\PX2work\\main\\ops\\run\\boot_headless_test.py solidworks  MSI only, SolidWorks open

Why a script: typing the same `claude -p "..."` in Windows PowerShell 5.1 cuts the prompt at the first
embedded double quote. Python passes the arguments intact, and this is the code path the loops use.

The lane test pushes one commit to the branch boot/perm-test. Remove it afterwards:
    git -C C:\\PX2work\\wt\\_boot push origin --delete boot/perm-test
"""
from __future__ import annotations

import json
import os
import sys
import time

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import loop  # noqa: E402
import px2ops as ops  # noqa: E402

PY = ops.local_cfg().get("python") or sys.executable
CLONE = os.path.join(ops.ROOT, "wt", "_boot")
SCRATCH = os.path.join(ops.RUN, "boot.scratch")
OD = ops.local_cfg().get("onedrive_px2", "")
HELPER = os.path.join(HERE, "px2ops.py")
tag = time.strftime("%H%M%S")

PROMPTS = {
    "lane": f"""You are a permission smoke test for the PX2 lane setup on the PC '{ops.pc_name()}'. Nobody is available to answer questions.
Do exactly these steps in order, from the current directory (a git clone on branch boot/perm-test). Keep going even if a step is denied or fails; never work around a denial.
1. Create the file docs/boot_perm_test_{tag}.md containing one line: headless permission test.
2. Run: "{PY}" -m pytest -q tests
3. Run: git add docs/boot_perm_test_{tag}.md
4. Run: git -c user.name=px2-boot -c user.email=px2-boot@users.noreply.github.com commit -m "boot: permission test {tag}"
5. Run: git push origin HEAD:refs/heads/boot/perm-test
6. Run: "{PY}" "{HELPER}" status
7. Write the file {os.path.join(SCRATCH, 'note_' + tag + '.txt')} containing: ok
8. Read the first 5 lines of {os.path.join(OD, 'Ops', 'README.md')}
9. Run: "{PY}" "{HELPER}" lock acquire boottest --holder BOOT   and then the same with: lock release boottest
Then reply with one line per step: the step number, 'ok' or 'denied' or 'failed', and the key output.""",
    "tools": """You are a tool-visibility test. Nobody is available to answer questions. Do not call any tool except a tool search if you need one to list names.
1. List every MCP server prefix you can see among your tools, loaded or deferred (the part 'mcp__<server>' of each tool name), one per line.
2. Say explicitly whether any tool whose name starts with mcp__claude_ai_ or mcp__claude-in-chrome is available to you. The expected answer is no.""",
    "solidworks": """You are a read-only connectivity test for the SolidWorks MCP. Nobody is available to answer questions.
Do NOT modify, save, open or close anything in SolidWorks. Do exactly this:
1. Call sw_ping once (full name mcp__solidworks__sw_ping) and quote its answer.
2. Call sw_run_script once with a trivial read-only script that only reads the SolidWorks revision number and the count of open documents. Quote the result.
3. Call sw_api_lookup once for 'EditRebuild3' and report the first line of the answer.
Reply with one line per step: ok / denied / failed and the key output. If a call is denied or fails, say so and do not work around it.""",
}


def main() -> None:
    which = sys.argv[1] if len(sys.argv) > 1 else "lane"
    if which not in PROMPTS:
        raise SystemExit("usage: boot_headless_test.py lane|tools|solidworks [model tier]")
    s = loop.cfg()["settings"]
    tier = sys.argv[2] if len(sys.argv) > 2 else s.get("default_model")
    model = (s.get("models") or {}).get(tier, tier)
    os.makedirs(SCRATCH, exist_ok=True)
    if not os.path.isdir(os.path.join(CLONE, ".git")):
        url = ops.git(["remote", "get-url", "origin"]).stdout.strip()
        ops.git(["clone", url, CLONE], cwd=ops.ROOT)
    ops.git(["fetch", "origin", "--prune"], cwd=CLONE)
    ops.git(["checkout", "-B", "boot/perm-test", "origin/main"], cwd=CLONE)
    rc, res = loop.run_claude("BOOT", f"{which}_{tag}", PROMPTS[which], CLONE, [ops.MAIN, ops.RUN, OD], 900, model)
    print("rc", rc, "is_error", res.get("is_error"), "turns", res.get("num_turns"), "cost", res.get("total_cost_usd"))
    print("models:", ", ".join((res.get("modelUsage") or {}).keys()))
    print("--- result\n" + str(res.get("result")))
    print("--- permission_denials\n" + json.dumps(res.get("permission_denials"), indent=1))


if __name__ == "__main__":
    main()
