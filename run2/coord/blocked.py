"""Windows that block an agent in Fusion or SolidWorks (Gabriel 2027-01-01, after Fusion's recovery window held every agent until he closed it: "we need to
make it so agents don't get stuck on these things so I can leave with peace of mind"; "Yes for Solidworks too").
    python -I run2/coord/blocked.py Fusion360.exe [SLDWORKS.exe]    look, close what is harmless, print what is left (exit 3: still blocked)
    ... --dry       look only
    ... --watch     every 30 s, one line per new window: the coordinator's watch runs it
Closed by itself: the "recover documents" window (closing it deletes nothing, the backups stay on disk) and a notice whose only button is OK or Close.
A question listed in KNOWN gets its harmless answer. Never touched, only reported: any other choice, a field or a progress bar, and anything about money, licence, terms, sign-in, saving or deleting.
Nothing is closed while somebody uses the mouse or keyboard (IDLE_S) or before the window has stood for STOOD_S."""
import ctypes
import os
import re
import sys
import time
from ctypes import wintypes as W

IDLE_S, STOOD_S, EVERY_S, TELL_S = 20, 3, 30, 60
RECOVER = re.compile(r"\brecover|récupér", re.I)
HANDS_OFF = re.compile(r"licen[cs]e|subscri|purchas|\bbuy|token|credit|payment|price|\bcost|trial|extension|terms|agree|privacy|consent|sign[ -]?in|log[ -]?in|password"
                       r"|abonnement|achat|acheter|jeton|paiement|prix|essai|conditions|accept|connexion|mot de passe"
                       r"|sav(e|ing)\b|unsaved|discard|delet|overwrit|enregistr|supprim|[ée]cras", re.I)
PLAIN = {"ok", "close", "fermer"}
# questions met in real work whose answer changes nothing: (title, words in the text, the button to press). Add one only after reading what each answer does.
KNOWN = [("FeatureWorks", re.compile(r"recogni|reconnaissance", re.I), {"no", "non"})]      # an imported part opened: it stays as imported (2027-01-01, 17:33)
# Fusion draws its own boxes: no readable text, no button handles. (title, the open document must start with): Enter presses the marked button, here OK.
KNOWN_ENTER = [("Convert to configured design", ("PX2_ARM_", "PX2_BOW_"))]      # an agent's own test copy gets a configuration table; free, no file of Gabriel's (2027-01-01, 23:01)
# Fusion's list of recovered documents is only titled "Fusion360". (title, the open document must start with, minutes since the program started): the cross closes it, which opens
# and deletes nothing (2027-01-01, 23:25). Later than that, or with a file open, the same title may be any question: it is told.
KNOWN_START = [("Fusion360", "Untitled", 10)]
LOG = os.path.join(os.environ.get("PX2_RUN2_STATE") or "C:/PX2work/run2_state", "blocked_windows.log")

u, k = ctypes.windll.user32, ctypes.windll.kernel32
k.OpenProcess.restype = W.HANDLE
u.GetWindow.restype = W.HWND
PROC = ctypes.WINFUNCTYPE(W.BOOL, W.HWND, W.LPARAM)


# ---------------------------------------------------------------------------------------------- pure decision
def judge(win: dict) -> str:
    """'close', 'enter', 'tell' or ('press', button) for a window that stands before its program. win: title, text, cls, buttons (names), fields, progress."""
    said = f"{win['title']} {win['text']}"
    for title, words, answer in KNOWN:
        hit = [b for b in win["buttons"] if b.replace("&", "").strip().lower() in answer]
        if win["title"].strip() == title and words.search(win["text"]) and len(hit) == 1:
            return "press", hit[0]
    if RECOVER.search(win["title"]):
        return "close"
    if any(win["title"].strip() == t and win.get("main", "").startswith(own) for t, own in KNOWN_ENTER):
        return "enter"
    if any(win["title"].strip() == t and win["cls"].startswith("Qt") and win.get("main", "").startswith(own) and win.get("age_min", 1e9) < m for t, own, m in KNOWN_START):
        return "close"
    if HANDS_OFF.search(said) or win["fields"] or win["progress"]:
        return "tell"
    names = [b.replace("&", "").strip().lower() for b in win["buttons"]]
    return "close" if win["cls"] == "#32770" and len(names) == 1 and names[0] in PLAIN and win["text"].strip() else "tell"


# ---------------------------------------------------------------------------------------------- reading the windows
def _str(fn, h, n=512):
    b = ctypes.create_unicode_buffer(n)
    fn(h, b, n)
    return b.value


def pids(names):
    want, out = {n.lower() for n in names}, {}

    def one(h, _l):
        p = W.DWORD()
        u.GetWindowThreadProcessId(h, ctypes.byref(p))
        if p.value not in out:
            q = k.OpenProcess(0x1000, False, p.value)
            b, n = ctypes.create_unicode_buffer(1024), W.DWORD(1024)
            ok = q and k.QueryFullProcessImageNameW(W.HANDLE(q), 0, b, ctypes.byref(n))
            out[p.value] = os.path.basename(b.value).lower() if ok else ""
            if q:
                k.CloseHandle(W.HANDLE(q))
        return True
    u.EnumWindows(PROC(one), 0)
    return {p: n for p, n in out.items() if n in want}


def age_min(pid):
    """minutes since the program started; very old when it cannot be read"""
    q = k.OpenProcess(0x1000, False, pid)
    if not q:
        return 1e9
    t, now = [W.FILETIME() for _ in range(4)], W.FILETIME()
    ok = k.GetProcessTimes(W.HANDLE(q), *(ctypes.byref(x) for x in t))
    k.CloseHandle(W.HANDLE(q))
    k.GetSystemTimeAsFileTime(ctypes.byref(now))
    n = lambda f: (f.dwHighDateTime << 32) + f.dwLowDateTime
    return (n(now) - n(t[0])) / 6e8 if ok else 1e9


def describe(h):
    """texts are read with GetWindowText for the window and, for a real dialog, InternalGetWindowText for its parts: neither waits for a hung program"""
    d = dict(hwnd=h, title=_str(u.GetWindowTextW, h), cls=_str(u.GetClassNameW, h), text="", buttons=[], handles=[], fields=0, progress=False)

    def part(c, _l):
        if not u.IsWindowVisible(c):
            return True
        cls, t = _str(u.GetClassNameW, c).lower(), _str(u.InternalGetWindowText, c)
        if cls == "button":
            d["buttons"].append(t)
            d["handles"].append(c)
        elif cls == "static":
            d["text"] += t + " "
        elif "progress" in cls:
            d["progress"] = True
        elif cls.startswith(("edit", "combobox", "richedit", "listbox", "syslistview", "systreeview")):
            d["fields"] += 1
        return True
    u.EnumChildWindows(h, PROC(part), 0)
    return d


def blocking(pid):
    """the visible windows standing before a main window that takes no clicks (modal), and any recovery window"""
    tops = []

    def one(h, _l):
        p = W.DWORD()
        u.GetWindowThreadProcessId(h, ctypes.byref(p))
        r = W.RECT()
        u.GetWindowRect(h, ctypes.byref(r))
        if p.value == pid and u.IsWindowVisible(h) and r.right - r.left > 60 and r.bottom - r.top > 40:
            tops.append(h)
        return True
    u.EnumWindows(PROC(one), 0)
    held = {h for h in tops if not u.IsWindowEnabled(h)}
    main = max((_str(u.GetWindowTextW, h) for h in held), key=len, default="")          # the open document leads Fusion's title
    out = []
    for h in tops:
        if h in held:
            continue
        owner = u.GetWindow(h, 4)
        d = dict(describe(h), main=main, age_min=age_min(pid))
        if owner in held or (held and d["cls"] == "#32770") or RECOVER.search(d["title"]) or (d["cls"] == "#32770" and len(tops) == 1):
            out.append(d)
    return out


def idle_s():
    class Last(ctypes.Structure):
        _fields_ = [("cbSize", W.UINT), ("dwTime", W.DWORD)]
    i = Last(ctypes.sizeof(Last), 0)
    u.GetLastInputInfo(ctypes.byref(i))
    return ((k.GetTickCount() - i.dwTime) & 0xFFFFFFFF) / 1000


def say(line):
    try:
        with open(LOG, "a", encoding="utf-8", newline="\n") as f:
            f.write(time.strftime("%Y-%m-%d %H:%M:%S ") + line + "\n")
    except OSError:
        pass
    return line


def name(exe, d):
    t = " ".join(f"{d['title']}: {d['text']}".split())[:160].strip(": ")
    return f"{exe} '{t or d['cls']}'" + (f" [{' | '.join(b.replace('&', '') for b in d['buttons'] if b)[:60]}]" if any(d["buttons"]) else "")


def clear(names, dry=False, idle=None):
    """-> (closed, left): lines"""
    found = [(p, e, d) for p, e in pids(names).items() for d in blocking(p)]
    if not found:
        return [], []
    time.sleep(STOOD_S)
    closed, left = [], []
    for p, e, d in found:
        if d["hwnd"] not in {x["hwnd"] for x in blocking(p)}:
            continue                                          # gone by itself
        line = name(e, d)
        does = judge(d)
        if does == "tell":
            left.append(line)
        elif dry or (idle_s() if idle is None else idle) < IDLE_S:
            left.append(line + (" (would be closed)" if dry else " (somebody is at the PC: not closed yet)"))
        else:
            if does == "close":
                u.PostMessageW(d["hwnd"], 0x0010, 0, 0)       # WM_CLOSE: as a click on the cross
            elif does == "enter":
                for msg in (0x0100, 0x0101):                 # key down, key up
                    u.PostMessageW(d["hwnd"], msg, 0x0D, 0)
                line += " answered with Enter"
            else:
                u.PostMessageW(d["handles"][d["buttons"].index(does[1])], 0x00F5, 0, 0)      # BM_CLICK
                line += f" answered {does[1].replace('&', '')}"
            time.sleep(1.5)
            gone = not u.IsWindow(d["hwnd"]) or not u.IsWindowVisible(d["hwnd"])
            (closed if gone else left).append(say(("closed " if gone else "did not close: ") + line))
    return closed, left


def watch(names):
    since, told = {}, set()
    while True:
        closed, left = clear(names)
        for c in closed:
            print(f"SW {time.strftime('%H:%M')} WINDOW_CLOSED {c}", flush=True)
        now = time.time()
        since = {x: since.get(x, now) for x in left}
        told &= set(left)
        for x in left:
            if now - since[x] >= TELL_S and x not in told:
                told.add(x)
                print(f"SW {time.strftime('%H:%M')} WINDOW_BLOCKS {say(x)}", flush=True)
        time.sleep(EVERY_S)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    exes = [a for a in sys.argv[1:] if not a.startswith("--")] or ["Fusion360.exe", "SLDWORKS.exe"]
    if "--watch" in sys.argv:
        watch(exes)
    done, stays = clear(exes, dry="--dry" in sys.argv)
    for x in done:
        print(x)
    for x in stays:
        print("BLOCKS " + x)
    sys.exit(3 if stays else 0)
