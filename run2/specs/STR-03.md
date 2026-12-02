# Spec for STR-03: Distilled Live Constraints (from Run 1)

Distilled on 2026-12-02 from Run 1's board (`_archive_kit_v2_raw_specs/STR-03.md`). Contradictory/superseded entries and Run 1 process boilerplate have been stripped. Where anything differs, your prompt and `run2/DESIGN_LOCK.md` win.

## Outputs
- New presets (frozen presets and baselines untouched), string-length table, draw curve JSON, and CAD change list (cam, anchors, strings, limb stack) in frame B committed to `docs/handoffs/STR-03.md`.
- Recommended build (on STR-14's optimised cam) + frozen-cam comparison row + 25 mm and 30 mm full-width builds side by side + one fallback.

## Governing Limits & Targets (`run2/DESIGN_LOCK.md` §2)
- **Limb strain:** `<= 0.77 %` at full draw (1e5 cycles, factor 10 on life; never relaxed). Evaluated with bending + membrane term on compression face, on the `-y` side, on both limb roots (rigid clamp and STR-10 two-support root), and on the real CAD string path (`STR-11`). Also report rear-stop strain and the stored energy if `0.77 %` were held at the rear stop instead (no separate search).
- **Peak string force at the nut:** `<= 600 N` at `E = 40 GPa`, `517 N` nominal (`E = 35 GPa`), judged at full draw **and** at the rear stop (1.8 mm over-travel).
- **Carriage loads > 600 N allowed:** Hooks, pins, and sliders are NOT capped at 600 N — resize them if the chosen build needs it, and list each part to resize with its load (today's build: `628.6 N` on hooks at rear stop, E 35, `simulated`).
- **Energy floor:** `> 11 J` at the bolt for `154 / 250 / 400 gr` bolts (`BAL` mass model; frozen-cam ref at `0.77 %`: `15.89 J` stored, `10.33 J` at bolt, `eta = 0.65` `assumed`). If no build reaches `11 J` at `0.77 %`, do NOT relax strain — stop with `needs_human` and the best numbers.
- **Hand force:** `<= 120 N` at the `ArmSpacer` grip, **hook-held value** (`y = 10.0 mm` string kink on hook plates, NOT the `y = 5.352` points curve) on the as-built lever (`crank 86.4 / midarm 125.4`, crank `140 deg`).
- **Limb width & stack:** Widest full-width strip that holds `0.77 %` and `600 N` (prefer no rip; compare `25 mm` and `30 mm` side by side; use stadium/real section, never `scaled_25mm`). Widening the limb stack (~4.5 mm outward only: `LimbClamp x4`, `LimbClampSpacer x4`, `M4x12 x8`) is allowed; inner faces stay at `z 16.80 / 30.00` (limb-to-cam gaps `2.3 / 2.6 mm`).

## Geometry, Anchors, & String Constraints
- **Cam & groove:** Built on STR-14's optimised cam (`docs/strings/cam_proposal.md`), keeping `STR-15` cam groove end limits (`132.079 deg` primary wrap check).
- **Anchors (`CAD-10` envelope):** Anchors must sit inside `data/cad_snapshots/2026-12-01_anchor_envelope.json` (`docs/cad/anchor_envelope.md`, `docs/strings/buildable.md`) with full post flange (`R 7.5 + 3.0 mm` pose offset) clear of limb/cam sweep and rear-stop hardware (rear pin `-183.52`). Own-side anchor preferred when within 1% energy.
  - Existing Tensioner slot: `5.1 mm` travel from `B(-188.16, 27.70)` to `B(-193.00, 26.20)` (today's screw at forward end). Any moved post has groove at `z 21.18` (vs `20.0` today). Any bracketed anchor (`B(-115, 45)`, `B(-102.5, 60.2)`, `B(-100.5, 75.4)`) must list changed parts/bracket sizing.
- **Brace & catch:** Brace sits behind frozen catch `x -38.01` with stated margin (`> 0` by construction); check return path if brace moves far back.
- **String lengths:** Use handoff 3.1 convention (`164.81 mm` CAD Load primary half) — report simulation path lengths (with segments) AND cut lengths to make (loops, cam/post wraps). Load and Preload are separate strings.
- **Provenance:** Label every number `assumed`, `simulated`, or `measured`. Check margins on strain, brace-to-catch, and limb-to-cam (none zero by construction).

## Superseded / Do Not Use
- Frozen-cam-only rule, `1.0 %` / `0.80 %` strain targets, `100 N` hand-force cap, `y 5.352` points-curve hand force, `scaled_25mm`, and withdrawn anchors `B(-165, -15)`, `B(-171.5, +-21.0)`, `B(-174.0, +-21.0)`, `B(-176.5, +-21.0)`, `B(-95, 67.5)`.
- Run 1 process rules (lanes, requests, full-suite-before-submit, Run 1 Winder commit-identity boilerplate).
