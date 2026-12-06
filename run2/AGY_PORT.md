# Running run2 workers on Google Antigravity (Gemini) — AGY_PORT

Branch `coord/agy`, 2026-12-06. Setting `agent_backend` picks who does a builder or auditor session:

| `agent_backend` | What runs | Status |
|---|---|---|
| `"claude"` (default) | `claude -p` | unchanged |
| **`"agy"`** | the Antigravity **CLI** `agy.exe -p ... --output-format json` in the worktree, like `claude -p` | **recommended**; end to end passed twice (section 5) |
| `"antigravity"` | a conversation in the Antigravity **desktop app** through `agentapi` + the app's local HTTP API | works, end to end passed, but fragile (approval stalls); fallback only |

Everything else in run2 (worktrees, targeted tests, audit rounds, merge train, suite, push) is the same code; only
`invoke_claude` got two siblings behind `invoke_agent()`.

## 1. Facts (probed 2026-12-06; app language server 2.36.0, `agy` CLI installed by Gabriel at 09:03)

### 1a. The `agy` CLI (backend `"agy"`)
- `agy -p "<prompt>" --output-format json --model <id>` **blocks until the turn ends** and prints one JSON object:
  `{"conversation_id", "status": "SUCCESS"|"ERROR", "response": "<final reply>", "duration_seconds", "num_turns",
  "usage": {"input_tokens", "output_tokens", "thinking_tokens", "cache_read_tokens", "total_tokens"},
  "denied_actions": [{"action": "read_file", "display_name": "ReadFile"}], "error", "finished_reason"}`. Exit 0 on
  success, 1 on error. It embeds its own language server: the desktop app does not need to be running.
- Models (`agy models`, re-checked 12-06 10:19 by the Gemini coordinator): Gemini 4 Neon, Carbon and Hydrogen (each
  `-low | -medium | -high | -xhigh`), three "Orchestrator" models (`gemini-pro-orchestrator-neon`, `gemini-pro-orchestrator`
  = Carbon, `gemini-pro-orchestrator-argon`), and Claude Opus 5.5 / Sonnet 5.5 (`claude-opus-5-5-low|medium|high`,
  `claude-sonnet-5-5-...`). `gemini-pro-orchestrator-neon` and `gemini-4-hydrogen-high` both answered a print-mode probe
  (12-06 10:44). An unknown
  model is refused: `status ERROR`, `invalid model selection ... not recognized`, exit 1. `agy usage` shows two
  separate quotas, each with a weekly and a 5-hour limit: "Gemini Models" and "Claude and GPT models" (12-06 10:19:
  99 % / 95 % and 97 % / 94 % left).
- `--mode auto` is refused on this account ("not available for this account; continuing in the default mode").
  The default tool policy is `request-review` (CLI log `toolPermission=request-review`): in print mode a tool call
  that needs a review is **denied and the turn is cancelled at once** (`CancelCascadeInvocation` in the CLI log);
  the JSON still says `SUCCESS`, with `denied_actions` filled and a cut-off `response`. That is what failed the
  first three CLI attempts (section 5).
- Terminal sandbox on (global setting): commands only reach the **workspace folders**: the process cwd plus every
  `--add-dir`. Outside them: `Access is denied` for the venv's python.exe, `fatal: cannot change to ...` for git.
  The agent then retries with `BypassSandbox: true`, which needs a review → denied → turn over. With
  `--add-dir` for the venv, its base Python, the repo's shared `.git`, a temp folder (TMP/TEMP pointed there) and
  the worktree, pytest (with `tmp_path`) and `git add` / `git commit` in a worktree ran with no approval (probe 12).
- File tools inside the workspace need no approval; probe 8 even wrote outside it without one, so the file-tool
  rule is looser than the shell's.
- The agent's shell does **not** start in the process cwd when there are `--add-dir`s (it started in the last
  added temp folder): the preamble names the worktree and says to `Set-Location` there.
- **Rules: AGENTS.md is auto-loaded** from the workspace: probe 8 (AGENTS.md "end every reply with PINEAPPLE" →
  it did) and the e2e builder and auditor (a sentence found only in the worktree's stale `AGENTS.md`, never read by
  a tool call, is in the model context, `gen_metadata`). CLAUDE.md is not auto-loaded; the preamble says to read it.
- Commands run in the agy process's environment, so run2's env (`OMP_NUM_THREADS`, `PYTHONUTF8`, TMP/TEMP) reaches
  the agent's tests (unlike the app backend).
- Conversations land in `~\.gemini\antigravity-cli\conversations\<id>.db` (same SQLite layout as the app's).

### 1b. `agentapi` and the desktop app (backend `"antigravity"`)
`C:\Users\gabri\.gemini\antigravity\bin\agentapi.bat` only calls
`...\AppData\Local\Programs\antigravity\resources\bin\language_server.exe agentapi %*`, a thin client of the
language server that the **Antigravity app runs** (no app: `{"error": "ANTIGRAVITY_LS_ADDRESS is not set"}`).

| Question | Evidence |
|---|---|
| Needs | env `ANTIGRAVITY_LS_ADDRESS` (`127.0.0.1:<httpPort>`) and `ANTIGRAVITY_CSRF_TOKEN`, both in `~\.gemini\antigravity\daemon\hub_<port>.json` (`httpPort`, `csrfToken`), written when the app starts; old hub files stay: take the newest that answers. Optional `ANTIGRAVITY_PROJECT_ID`. |
| `new-conversation` | Returns **at once** (about 1 s): `{"response":{"newConversation":{"prompt":..., "conversationId":"<uuid>"}}}`. The agent runs inside the app's server. |
| `--model` | `flash_lite`, `flash`, `pro` or an id. **Unknown model = silent fallback**: `--model=no_such_model_xyz` ran on the same model as `flash` (enum 1530; the app showed "Gemini 4 Hydrogen High"). |
| `get-conversation-metadata` | Workspaces, project id, creation time, parent/root ids, tags. **No run state, no usage.** |
| Run state | The server's local HTTP+JSON API (`builtin/skills/conversations/SKILL.md`): `POST http://$ADDR/product.v1.ConversationService/GetConversation`, headers `Content-Type: application/json`, `Connect-Protocol-Version: 1`, `x-antigravity-csrf-token: $TOKEN`, body `{"conversationId"}` → `state.runState` RUNNING / IDLE / CANCELLING. |
| Stop | `POST /exa.language_server_pb.LanguageServerService/CancelCascadeInvocation` `{"cascadeId": "<id>", "killBackgroundTasks": true}` → `{}`, IDLE within ~3 s, the pending step gets status 6. |
| `send-message <id> <text>` | Idle conversation: starts a new turn (answered `PONG`). Running: queued between tool calls. **Blocked on an approval: not delivered**, and dropped when the conversation was cancelled. |
| The answer | Not printed. SQLite `~\.gemini\antigravity\conversations\<id>.db`, table `steps` (protobuf). Step types: 14 user input, 15 reply, 132 tool call, 101 message. Reply text = field `20.1` of a type-15 step; tool name/args = `5.4.2`/`5.4.3`; approval reason = `5.34.5`. Step status: 1 queued, 2 running, 3 done, 6 cancelled, 7 denied (CLI), 8 generating, **9 waiting for a human approval**. Tokens: `gen_metadata` fields `1.4.2` / `1.4.3` / `1.4.5` (input / output / cached, inferred). No cost. |
| Workspace | Only from the conversation's **project**; no per-conversation folder flag. No project = no workspace. |
| Approvals | `read_file` / `write_file` outside the workspace **wait for a human** (status 9) with and without a project (global `nonWorkspaceFileAccessPolicy: ASK`). Shell commands are auto-approved (`permissionPreset AUTO`), sandbox bypass included, **except when the safety check is unsure**: `"Security analysis was inconclusive. Please judge the safety of this action before proceeding."` → status 9, and the app lists the conversation under **Needs Input** (Gabriel saw it). Seen 4 times in the e2e on harmless read-only commands (`(Get-Content ...)[0..35] -join`, `python -c "..."` one-liners, `git log; git diff`). |
| Rules | GEMINI.md / AGENTS.md load walking up from the conversation's cwd. The cwd is never a worktree here (no project, or project PX2 = OneDrive\PX2): **AGENTS.md is not loaded** (the AGENTS.md-only marker sentence is absent from all three e2e conversations; probe 2 reported no rules). |
| Rate limit | **Not observed** on either backend. Detection strings are a guess from Google API error names: `RESOURCE_EXHAUSTED`, `quota`, `429`, `rate limit`. |

## 2. The adapters (run2.py)

`invoke_agent()` dispatches on `agent_backend`; `session()` (retries, shared rate-limit cooldown, missing block,
auditor second chance) is untouched, so both backends get the same bounded retry rules as Claude.
`is_rate_limit()` also matches `resource_exhausted`, `resource exhausted`, `quota`.

**`invoke_agy_cli` (backend `"agy"`)**: `run_proc([agy.exe, "-p", preamble + prompt, *agy_cli_args, "--model", m,
"--add-dir", ...], cwd=worktree)` with TMP/TEMP = `run2_state\agy_tmp\<task>_<role>`. Add-dirs (`agy_cli_dirs`):
`agy_cli_add_dirs`, the venv of `settings.python` and its `pyvenv.cfg` home, the worktree's
`git rev-parse --git-common-dir`, the temp folder, the worktree last. Preamble: headless, a refused tool call ends the
session (never `BypassSandbox`, short plain commands), the worktree path + `Set-Location`, read `CLAUDE.md`, LF, end
with the block. Prompts over 20 000 characters go to a file. The JSON's `response` is the text `parse_block` reads;
`status != SUCCESS` → error text (rate-limit scan); `denied_actions` → `meta.permission_denials` (so the existing
`max_denials_abort` breaker counts them) and a line `[agy] the session ended on refused tool calls: ...` in the text.
Cost 0; tokens in `metrics.jsonl`; model shown as `agy:<id>`. A timeout kills the process tree (the CLI's server dies
with it).

**`invoke_agy` (backend `"antigravity"`)**: finds the app's server (newest `hub_*.json` that answers), starts the
conversation with `agentapi new-conversation`, polls `GetConversation` + the conversation's `.db`; done when the
result file exists, or when idle **and still idle with no new step after `agy_idle_settle_s`** (a turn also goes idle
while a background command runs: e2e attempt 1 was cut there). Approval watchdog: a status-9 step older than
`agy_approval_wait_s` → cancel the turn, `send-message` a nudge (split the command / use the shell, not file tools),
up to `agy_max_nudges`, then the session fails as infra. Result: last reply (from the .db) + the result file the
preamble asks for (`run2_state\agy\<stamp>_<task>_<role>_result.md`). Timeout/stop: `CancelCascadeInvocation`.

Selftests (`run2/selftest.py`, stand-ins for agy / agentapi / the app server): **T51** app backend build, audit,
merge, model map, preamble, cwd; **T52** quota error waits like a rate limit, a session without a result goes the
missing-block way; **T53** no app server = infra failure, not a verdict; **T54** CLI backend build, audit, merge,
quota wait, model map, add-dirs (worktree last, shared .git, private TEMP), worktree named in the preamble.

## 3. Settings (`run2/QUEUE.json` → `settings`)

| Setting | Default | Meaning |
|---|---|---|
| `agent_backend` | `"claude"` | `"agy"` (recommended) or `"antigravity"`. Live reload applies it to the next session. |
| `agy_cli_exe` | `%LOCALAPPDATA%\agy\bin\agy.exe` | The CLI. |
| `agy_cli_args` | `["--output-format", "json"]` | Keep json. Do not add `--dangerously-skip-permissions` without Gabriel (section 4). |
| `agy_cli_models` | `{"default": "gemini-4-hydrogen-high"}` | run2 model name (settings `model`, a task's `model` / `audit_model`) → agy model id. Unmapped → `"default"`. |
| `agy_cli_add_dirs` | `[]` | Extra folders the sandboxed shell must reach (e.g. a data folder outside the repo). |
| `agy_cli_sw_settings` | `""` | needs_sw sessions only: passed as `--settings` (e.g. `{"permissions": {"allow": ["mcp(solidworks-2025)"]}}`). Off by default; Gabriel's OK first (gap 4). needs_sw sessions also get `--add-dir <cad_dir>`. |
| `agy_exe`, `agy_home`, `agy_project_id`, `agy_models` (`{"default": "pro"}`), `agy_shell_only` (true) | | App backend: agentapi command, `~\.gemini\antigravity`, project, model aliases, "file tools forbidden" preamble. |
| `agy_poll_s`, `agy_idle_grace_s`, `agy_idle_settle_s`, `agy_approval_wait_s`, `agy_max_nudges`, `agy_rpc_fail_max` | 10, 90, 180, 120, 3, 30 | App backend polling and watchdog. |

`claude_exe`, `claude_args`, `compact_window` are ignored on the Gemini backends; `max_cost_usd` never trips (cost 0).

## 4. Known gaps

1. **Approvals.** CLI: a tool call needing review ends the session (soft-deny). The add-dirs remove the known causes
   (venv, git, temp); anything new shows in `denied_actions` and the log line, and three sessions in a row with
   denials trip `max_denials_abort`. App: an unsure safety check stalls the turn ("Needs Input"); the watchdog
   cancels and nudges after 2 min, which works but costs minutes per stall. Settings that would avoid it, none
   changed here (Gabriel's call): (a) CLI `--dangerously-skip-permissions` (auto-approves every request; it removes
   the only guard, and `--sandbox` keeps terminal restrictions on, but Claude workers have a classifier, not a
   blanket yes); (b) `--settings '{...}'` session-only overrides (keys not researched; documented values of the app's
   tool policy: `always-proceed`, `request-review`, `strict`, `proceed-in-sandbox`); (c) app: permission grants
   `read_file(C:\PX2work)` / `write_file(C:\PX2work)` next to the existing `write_file(C:\PX2work\dashboard)`,
   or a project whose folder is `C:\PX2work`, or "Non-Workspace File Access: allow"; (d) `--mode auto`: not available
   on this account.
2. **No permission classifier like Claude's auto mode**; the guard is the sandbox (CLI: workspace folders only) and
   the prompt.
3. **AGENTS.md** is auto-loaded by the CLI backend from the worktree. `main\AGENTS.md` was a stale copy of
   CLAUDE.md (12-02) when tested; the coordinator is fixing it on main. Keep AGENTS.md and CLAUDE.md in step (or make
   AGENTS.md one line: "Read CLAUDE.md; it applies to you in full").
4. **SolidWorks / MCP** (probed 12-06 10:44): the CLI shares `~\.gemini\config\mcp_config.json` with the app, so
   `solidworks-2025` (GG-SolidWorks-MCP `sw2025\server.py`, the same file Claude used) is already configured for every
   agy session; `agy mcp add` is not needed. In print mode **every MCP call is refused** (`denied_actions: mcp`, "a tool
   required the mcp permission that headless mode cannot prompt for ... add an allow-rule under permissions.allow in
   settings.json, e.g. mcp(<target>)"). So non-CAD workers cannot drive SolidWorks (good), and CAD workers cannot
   either until an allow-rule is given. run2 passes one only to needs_sw sessions: setting `agy_cli_sw_settings`
   (a `--settings` JSON for that session, default "" = off; needs Gabriel's OK), plus `--add-dir <cad_dir>` for needs_sw
   (selftest T55). Briefs that name Claude's tool names (`mcp__solidworks__...`) need the server's own names
   (`sw_run_script`, `sw_ping`, ...).
5. **Cross-session messaging**: CLI has none for a running print-mode session (`--conversation <id>` resumes a
   finished one); app has `send-message`. No `ListAgents`; `live.json` does not list conversation ids (the session
   logs have them).
6. **Rate limits not observed**; the strings are a guess. Watch the first `ERROR` JSON and add its wording to
   `is_rate_limit`. `agy usage` shows the weekly quota.
7. **Cost** reported as 0; tokens recorded.
8. Gemini habits seen: it leaves files uncommitted (run2's auto-commit caught it twice), and on the app backend it
   ends turns while a background command runs (handled by the settle time).
9. Probe and e2e conversations stay in Antigravity's history (app: agy-probe-1..6 and "run2 AGY-E2E ..."; CLI: in
   `~\.gemini\antigravity-cli\conversations`).

## 5. End-to-end tests on throwaway copies (2026-12-06)

Isolation: `git clone C:\PX2work\main C:\PX2work\agy_test{,2}\main`, branch `coord/agy` checked out as the copy's
`main`, `origin` removed, local git identity, `PX2_ROOT=C:\PX2work\agy_test{,2}` (own `run2_state`, own `wt2`),
`PX2_NO_NOTIFY=1`, TMP/TEMP in `C:\PX2work\agy_scratch`. QUEUE.json: one task only, `push: false`, `cad_dir: ""`,
workers 1, `full_suite_every: 99` (no full suite at merge: the copy shares the PC with the live run; the targeted
tests still run in the task worktree). Task AGY-E2E: one-line docstring in `tools/__init__.py` + `tests/test_agy_e2e.py`.

**App backend (`antigravity`, model `flash`), copy `agy_test`: PASSED** build → targeted tests → audit PASS → merge
(`b7254b17`), 09:05–09:26.
- Builder attempt 1 (9 min): two "safety check inconclusive" stalls, both cancelled and nudged by the watchdog;
  then the turn went idle "waiting for the pytest run" with no block → missing block → rework. This is the bug the
  settle time (`agy_idle_settle_s`, added after this run) fixes.
- Builder attempt 2 (4 min): no stall; wrote the result file with a valid ```run2_result``` block (files left
  uncommitted; run2 auto-committed them).
- Auditor (6 min): one stall, nudged; PASS with an independent mutation check. One of the stalls also showed in
  Gabriel's app as "Needs Input"; the coordinator told him it was safe to approve (by then it had been cancelled).

**CLI backend (`agy`, model `gemini-4-hydrogen-medium`), copy `agy_test2`:**
- First run (before the add-dirs): 3 builder attempts, each ended early on a denied tool call (`read_file` of the
  worktree's `.git` file after git failed in the sandbox; `python.exe` with `BypassSandbox` after "Access is denied")
  → needs_human. Diagnosed from `denied_actions` and the CLI log (section 1a); fixed by `agy_cli_dirs`.
- Second run, after `unblock` (attempt 2 had left the files, auto-committed): builder 4 min, **0 denials**, verified
  the work, ran the test, emitted a valid block → targeted tests → auditor 1 min, PASS → merged (`523782ca`).
- Third run, fresh task AGY-E2E2 on `gemini-4-hydrogen-high`: see the result line below.

AGY-E2E2 (fresh, CLI, `gemini-4-hydrogen-high`): not run. The port agent was stopped before it (commit bbba0645).
The first real session on agy is watched as the third test (checklist below).

## 6. Switching the real run

1. Merge `coord/agy` into main at a merge gap (soft stop first). Default stays `claude`; nothing changes until step 3.
2. Fix `AGENTS.md` on main (coordinator, in progress): the CLI backend loads it into every worker.
3. In `run2/QUEUE.json` settings: `"agent_backend": "agy"` and the model map (Gabriel 12-06 10:43: Opus → Neon
   Orchestrator, Sonnet → Hydrogen; the `claude_*` settings and the tasks' Claude model names stay, so switching back
   is one line):
   `"agy_cli_models": {"default": "gemini-pro-orchestrator-neon", "claude-opus-5-5": "gemini-pro-orchestrator-neon",
   "claude-sonnet-5-5": "gemini-4-hydrogen-high"}`.
4. Hold every `needs_sw` task, or start without `--cad`, until `agy_cli_sw_settings` is approved and tested (gap 4).
5. Nothing to change in Antigravity settings for the CLI backend. (App backend only: gap 1c.)

### First real run checklist
- [ ] `agy usage` shows quota left; `agy models` lists the model in `agy_cli_models`.
- [ ] Start with `--workers 1`. After the first session, open `run2_state\logs\<stamp>_<task>_builder.json`:
      `status SUCCESS`, no `denied_actions`, a ```run2_result``` block at the end of `response`.
- [ ] `metrics.jsonl` rows read `agy:gemini-4-hydrogen-high`, `denials 0`.
- [ ] If a session has `denied_actions`: read which tool and path (CLI log `~\.gemini\antigravity-cli\log\`), add
      the missing folder to `agy_cli_add_dirs`, `unblock` the task.
- [ ] After the first merge, raise to 2-3 workers (each agy process holds its own language server: watch RAM).
- [ ] To go back: `"agent_backend": "claude"` (live reload, next session).
