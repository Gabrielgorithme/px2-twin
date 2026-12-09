"""Follow a Run 2 agent live, in plain text.

    python C:\\PX2work\\main\\run2\\coord\\watch_agent.py CAD-C      (a task id: its newest session)
    python C:\\PX2work\\main\\run2\\coord\\watch_agent.py            (the most recently active worker)

Reads the session transcript Claude Code writes under ~/.claude/projects/C--PX2work-wt2-w*/ .
Shows what the agent writes, its reasoning when the transcript holds it, each tool call (SolidWorks
scripts shown in full up to 40 lines) and a short piece of each result. Read-only. Ctrl-C to quit.
"""
import glob, json, os, sys, time

PROJ = os.path.expanduser(r"~\.claude\projects")
DIM, CYAN, YEL, GRN, RED, RST = "\x1b[2m", "\x1b[36m", "\x1b[33m", "\x1b[32m", "\x1b[31m", "\x1b[0m"
os.system("")  # enable colours in the Windows console
sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def sessions():
    return sorted(glob.glob(os.path.join(PROJ, "C--PX2work-wt2-*", "*.jsonl")), key=os.path.getmtime, reverse=True)


def first_prompt(path):
    try:
        with open(path, encoding="utf-8") as f:
            for line in f:
                d = json.loads(line)
                if d.get("type") == "user":
                    c = d["message"]["content"]
                    return c if isinstance(c, str) else " ".join(b.get("text", "") for b in c if isinstance(b, dict))
    except (OSError, ValueError):
        pass
    return ""


def pick(task):
    for p in sessions():
        if not task or task in first_prompt(p)[:4000]:
            return p
    return None


def short(s, n):
    s = s.strip()
    return s if len(s) <= n else s[:n] + f" {DIM}[... {len(s) - n} more chars]{RST}"


def show_tool(b):
    name, inp = b.get("name", "?").replace("mcp__solidworks__", "SW ").replace("mcp__SolidWorks_2025__", "SW "), b.get("input", {})
    if "script" in inp or "code" in inp:
        code = (inp.get("script") or inp.get("code") or "").splitlines()
        print(f"{CYAN}> {name}{RST}  ({len(code)} lines)")
        for ln in code[:40]:
            print(f"{DIM}    {ln}{RST}")
        if len(code) > 40:
            print(f"{DIM}    ... {len(code) - 40} more lines{RST}")
    elif "command" in inp:
        print(f"{CYAN}> {name}:{RST} {short(inp['command'], 300)}")
    elif "file_path" in inp:
        print(f"{CYAN}> {name}:{RST} {inp['file_path']}")
    else:
        print(f"{CYAN}> {name}:{RST} {short(json.dumps(inp, ensure_ascii=False), 300)}")


def show(d):
    t, m = d.get("type"), d.get("message") or {}
    c = m.get("content")
    if t == "assistant" and isinstance(c, list):
        for b in c:
            if b.get("type") == "text" and b.get("text", "").strip():
                print(f"\n{GRN}{b['text'].strip()}{RST}")
            elif b.get("type") == "thinking" and b.get("thinking", "").strip():
                print(f"\n{YEL}(thinking) {short(b['thinking'], 1500)}{RST}")
            elif b.get("type") == "tool_use":
                show_tool(b)
    elif t == "user" and isinstance(c, list):
        for b in c:
            if b.get("type") == "tool_result":
                r = b.get("content")
                r = r if isinstance(r, str) else " ".join(x.get("text", "") for x in (r or []) if isinstance(x, dict))
                col = RED if b.get("is_error") else DIM
                print(f"{col}  = {short(r.replace(chr(10), ' | '), 400)}{RST}")


def main():
    task = sys.argv[1] if len(sys.argv) > 1 else ""
    path = pick(task)
    while not path:
        print(f"no session for {task or 'any worker'} yet; waiting...", end="\r")
        time.sleep(10)
        path = pick(task)
    print(f"{CYAN}following {path}{RST}\n(first prompt: {short(first_prompt(path).replace(chr(10), ' '), 160)})")
    with open(path, encoding="utf-8") as f:
        while True:
            line = f.readline()
            if not line:
                time.sleep(1)
                newer = pick(task)
                if newer and newer != path and os.path.getmtime(newer) > os.path.getmtime(path) + 30:
                    print(f"\n{CYAN}--- a newer session started for {task or 'a worker'}: switching ---{RST}")
                    path = newer
                    f.close()
                    f = open(path, encoding="utf-8")
                continue
            try:
                show(json.loads(line))
            except ValueError:
                pass


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass
