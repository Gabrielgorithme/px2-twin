# Reviewer agent: independent audit of trigger & latch v3, plus visuals

You have two jobs, done in parallel:
- **A. Audit:** reproduce and challenge the trigger & latch v3 design (Gates 3–4) independently. Don't trust the designer's numbers; regenerate them.
- **B. Visuals:** while the long runs go, build a set of LinkedIn-grade visuals from the trajectories those runs save.

Gabriel (owner) is often away from the PC. Work autonomously. Report progress to him in one short line every 15 minutes: runs done / total, worst case so far per rule, what you're on.

## 0. Setup and limits
**Folder and Python.** Work only inside `C:\Users\gabri\OneDrive\PX2\DigitalTwin\`. Use the venv `C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe`, always as `python.exe -m ...`: pip `.exe` shims are blocked by Windows Application Control. To add a package, use `python.exe -m pip install --no-warn-script-location <pkg>`. Install only what you need: `imageio-ffmpeg` for video, `pyarrow` if you choose Parquet.

**Shell.** The runner is `tools\runner` (see `TOOLING_AGENT_PROMPT.md`). It is **currently stopped**: start `tools\runner\start_runner.bat` first, taking control of the PC if you have no other shell. Then check `scratch\runner\heartbeat.json` updates. One job is queued (`trig_unzip_web.json`); it will run by itself.

**PC speed.** If anything on the PC is abnormally slow, tell Gabriel at once instead of waiting.

**Hard limits:**
- No SolidWorks.
- Don't touch `Assemblies/`, `Components/`, `Bearings/`, `Fasteners/` or `Handoff_2026-11-29/`.
- Don't modify any preset, CAD snapshot, generator or sim (`px2_twin/`), or the designer's docs.
- You may write only to:
  - `scratch/`
  - `audit_out/` (gitignored)
  - `docs/trigger_v2/viz/` (your scripts and the final picks)
  - `docs/trigger_v2/05_review.md`
- Never lower a threshold or redefine a check. Report FAILs with numbers.

**Read first:**
- `TRIGGER_AGENT_BRIEF.md` (rules R1–R14)
- `docs/trigger_v2/00_constraints.md` (decisions D1–D18)
- `02_profiles.md`, `03_tolerances.md`, `04_handoff.md`, `04_handoff_parts.png`

## A. Audit: re-run everything, the fast way, keeping every trajectory
The driver is `docs/trigger_v2/gate3_tolerance.py`.
- It runs one worker per CPU core, each with its own TwinEngine and temp spec files.
- Monte Carlo runs only at the preset's converged step (`trigger_v3_candidate` uses a 0.125° trigger step, D17). R14 is then proven by re-running the worst cases at half step (mode `r14`), not by doubling every sample.
- Each run is saved as one gzip JSON: perturbation, solver steps, latch spec, resolved pivots, part polygons in Frame B, **every frame** (t, phase, angles, string, contacts, normals, N_ns, N_st, F_trigger), the trigger curve and the summary.
- It skips cases already in the output `.jsonl`, so it can resume after an interruption.
- It writes `<out>.progress.json` after every run; read it for your 15-minute lines.

Run everything into your own folder so nothing mixes with the designer's runs:
```bat
cd /d C:\Users\gabri\OneDrive\PX2\DigitalTwin
set PY=C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe
set GATE3_RUNS_DIR=C:\Users\gabri\OneDrive\PX2\DigitalTwin\audit_out\review_runs
%PY% -m pytest -q
%PY% docs\trigger_v2\gate3_tolerance.py corners audit_out\review_runs\corners.jsonl
%PY% docs\trigger_v2\gate3_tolerance.py mc 300 777 audit_out\review_runs\mc.jsonl 0.05,0.15,0.30
%PY% docs\trigger_v2\gate3_tolerance.py r14 20 audit_out\review_runs\r14.jsonl audit_out\review_runs\mc.jsonl audit_out\review_runs\corners.jsonl
%PY% docs\trigger_v2\gate3_summary.py audit_out\review_runs\mc.jsonl audit_out\review_runs\corners.jsonl
```
Through the runner, each line becomes a job (`"argv": ["python", "docs\\trigger_v2\\gate3_tolerance.py", ...]`). Give the Monte Carlo a long `timeout_s`. Set `GATE3_RUNS_DIR` inside a small wrapper script under `scratch\` if the runner doesn't pass the environment.

Then the remaining checks:
1. `%PY% -m tools.latch_audit --preset trigger_v3_candidate --tool-r 1.0`, and the same with `--tol`. Look at the contact renders yourself.
2. Full twin at μ 0.05, 0.15 and 0.30 (`px2_twin.cli run --preset trigger_v3_candidate --set latch.mu=...`). Record every latch check.
3. `docs\trigger_v2\envelope_delta.py`, `envelope_check.py` and `gate3_handcalc.py`.
4. Regenerate `data/cad_snapshots/trigger_v3_spec_B.json` from its generator and parameters in a scratch copy, and compare the profiles to the committed ones.

**Challenge** (write the answers in the review):
- **R4 / R6 window (D10/D11):** is "up to 50 % of the break" defensible? What do R4 and R6 read at 60 % and at 75 %? Compute it from the saved trajectories, not by editing the check.
- **Window-edge interpolation (D10):** check it against your half-step runs.
- **Tolerance bands (D12):** realistic for a Genmitsu 3030 + Ø2 end mill with engraved and filed pockets? If you would widen any, rerun with your bands (copy the driver into `scratch\`).
- **Not modelled:** insert thickness, dowel diameter, plate parallelism / y-play, spring torque ±20 %, string force 600 N.
- **IF-1 (what closes the nut):** if the midarm eye (R 3.97) does the closing instead of the closer bushing, does any conclusion change?
- **Start-up artifact:** one run (mc11_93 at μ 0.30) stalls in the sim's start-up step. Confirm it's an artifact (the same instance fires normally), or show it isn't.
- **R14 failures:** seven runs fail R14 in the conservative direction (D17). Agree or not?
- **Hand calcs:** Hertz lengths, 600 N scaling, lock-pin shear, bond with the pocket end wall, the D18 web.
- **Buildability:** can every `04_handoff.md` feature be drawn with lines and arcs and made as stated?

**Report:** `docs/trigger_v2/05_review.md`, one page.
- Per rule R1–R14: your number, theirs, agree / disagree.
- Anything you would block the release on, with reproduction commands.

## B. Visuals for LinkedIn
Use the trajectories saved in A. Nothing gets simulated just for looks. If a shot needs a frame density the runs don't have, run that one case again through `run_case(..., save_dir=...)` at a finer step.

**1. Make the data reusable first.** Write `docs/trigger_v2/viz/README.md` with the run-file schema. Build `audit_out/review_runs/index.parquet` (or `.csv`): one row per run with the case, μ, the perturbation, the summary metrics and the file path. Write a loader `docs/trigger_v2/viz/load.py` that returns frames as numpy arrays and places each part polygon at any frame's angles. Pivots and polygons are in the files; parts rotate by −angle about their pivot in B. Anything you or Gabriel make later should start from this.

**2. Shots.** You choose; you'll know what looks good. Suggested set:
- **Hero loop (10–15 s, seamless):** the nominal design through the whole cycle. Cocking: carriage arrives, closer shuts the nut, the sear drops in behind the catch. Latch. Slow trigger pull. Release. Show the hardened inserts and dowels in a different finish from the 7075, the contact points, and force arrows scaled by N_ns / N_st with live newton readouts. Show the midarm moving past.
- **"300 as-built crossbows"**: all Monte Carlo instances overlaid as faint ghosts at the latched pose, then through the release, with the nominal part drawn crisp on top. It shows the tolerance spread and that every one still captures and releases.
- **Rule-margin dashboard:** distributions of R3 / R4 / R7 / pull at the three friction values, with their limits. Static image plus a short animated build.
- **Before / after:** today's NutV2 / Sear / Trigger against v3 at the same cycle point. Use the `frozen_cad_nut_z16` preset trajectories, from a run you do.
- **Optional:** an interactive self-contained HTML to scrub the cycle frame by frame. Gabriel can link it or screen-record it.

**3. Format.** MP4 (H.264, yuv420p).
- **Size:** 1080×1350 (4:5) and 1080×1080, 30 fps, ≤ 30 s each. Also a GIF of the hero loop under 8 MB.
- **Style:** dark background, high contrast, one accent colour per part, thin outlines, no chart junk.
- **Text:** a small consistent caption line (part names, μ, force), legible on a phone.
- **Accuracy:** frame B to scale, with a mm scale bar. No invented geometry: everything drawn comes from the files.

**Output:** renders go to `audit_out/viz/`. Copy the final picks into `docs/trigger_v2/viz/`, keeping that folder under about 30 MB. List them at the end of `05_review.md`, one line each, with what it shows and the exact command that rebuilds it.

**Cleanup:** delete your `scratch/` files when done. Keep `audit_out/review_runs/`: it is the reusable dataset.
