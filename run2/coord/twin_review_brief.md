# Brief: a fresh look at the PX2 digital twin (review agent)

Gabriel (12-13): "spawn a fable 5.2 agent to take a look and tell us its thought on the twin."

You are a reviewer with fresh eyes. PX2 is Gabriel's pistol-scale reverse-draw compound crossbow (hobby project). The
twin is a web app (`px2_twin/`, three.js front end in `px2_twin/web/3d/`, FastAPI in `px2_twin/api/`) that shows the
bow from the CAD, moves it through the cocking and shooting cycle with simulated loads, and colours parts by FE stress.
Gabriel looks at it from his phone and PC. It was built over many agent tasks; nobody has looked at it as a whole for a
while.

Keep its purpose in mind when you judge it. It is a showpiece: a good-looking, enjoyable interface for one person's
hobby bow, which has to hold its weight scientifically (honest numbers, clear about what is simulated and what is
assumed, physics that agrees with itself). It is not certification software. Weigh your suggestions by what makes it
better to use and more convincing, and leave out process or rigour that would only make sense for a product many people
depend on.

## What to look at
- Read `ops/NORTH_STAR.md` (what he wants), `run2/DESIGN_LOCK.md` (his decisions), `AGENT_GUIDE.md`, and skim
  `docs/established/` (one short file per finished task).
- Use the twin: it is served at http://127.0.0.1:8791 when the twin server runs (if not, start it from `C:\PX2work\main`
  with `C:/Users/gabri/.venvs/px2-twin/Scripts/python.exe -m px2_twin.cli serve --port 8791`, only if free RAM is at least 4 GB:
  `python -I run2/coord/mem_guard.py --once`; stop only the server you started, by its pid). Read the API answers and the
  page text; take at most a few screenshots, only where nothing else can tell you.
- Read the code where something looks off.

## What to tell us (plain language, short, numbers where they help)
1. What works well and should stay.
2. What is confusing or hard to use for Gabriel (menus, labels, what the colours mean, what is simulated vs assumed).
3. What looks wrong or inconsistent: physics, numbers that don't agree, parts that move oddly, stale data. Say how you
   checked each one.
4. What is slow, heavy or fragile (load time, memory, tests).
5. Your top 5 suggestions, ranked by value for effort.
6. Cool improvements or new features that fit the spirit (a showpiece that holds its weight scientifically), if you
   can come up with any: things that would make the twin more fun to explore, more convincing, or show the bow's physics
   in a way nobody has thought of yet. For each one: what it is, why it fits, and roughly how big a job it is. Only ideas
   you'd actually want to see built; none is fine too.

## Rules
- Read-only: no edits to the repo, CAD, tests, the run's state or any file outside your report. No commits, no pushes.
  Never touch anything outside `C:\PX2work` and Gabriel's PX2 folder in OneDrive.
- The twin's look is locked (Gabriel 12-09): visual changes are suggestions only, as options he can turn on.
- Don't delete anything. Close any browser you start.
- Write your report to `C:/Users/gabri/OneDrive/PX2/TWIN_REVIEW_2026-12-13.md`, with the short summary first. Then
  answer with the same summary.
