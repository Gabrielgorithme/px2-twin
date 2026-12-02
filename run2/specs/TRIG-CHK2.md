# Spec for TRIG-CHK2: Distilled Live Constraints (from Run 1)

Distilled on 2026-12-02 from Run 1's board (`_archive_kit_v2_raw_specs/TRIG-CHK2.md`). Combines Run 1 verification scope of `TRIG-05` (nut closing), `TRIG-21` (bond peel), and `TRIG-09` (part sanity under `ops/AUDIT_STANDARD.md` §E).

## Outputs
- Read-only verification table (closing, bond peel, thin sections `< 2.0 mm`) committed to `docs/handoffs/TRIG-CHK2.md`. **Verify only — do not redesign and do not edit any rule or threshold.**
- Any failure becomes a `needs_human` decision card with `>= 2` fixes and their numbers.

## 1. Nut Closing & Stops (`TRIG-05`)
- **Real Midarm Geometry:** Use `CAD-03`-updated geometry (`MidPlateV2` inner faces `|y| 5.5` for `x <= -189.5`; `TriggerSpringSupport-1` at `T(-213.9848, 5.5, 13.05)`; centred midarm pair `|y| <= 2.5` with `0.7 mm` per-side `y` gap to `4.3x0` rear-pin slider — note closer bushings do NOT overlap midarm in x-z; check `CAD-03` rear-stop interference `PlateMidarmV2 x TriggerLeft/Right` via `data/cad_exports/tools/cad03_pose_interference.py`).
- **R12 Check:** Capture at `mu = 0.05, 0.15, 0.30` in the nut band; `interference = 0` and `push >= 12 deg`. If failing, give fixes: relieve eye (`<= R3.3`), relieve nut, or make eye the closer by design.
- **Closer Bushing & Physical Nut Stop:** State closer bushing orientation along slot vs `Parallel14` (`5.9 mm` tall in `4.2 mm` slot), and verify whether a `dia 3` dowel in the empty `MidPlate2` hole `B(-184.79, 19.82)` works as physical open/closed stop (stress at `600 N`).

## 2. Bonded Insert Peel (`TRIG-21` / `AUDIT_STANDARD` §E)
- Check **every bonded latch insert** (nut catch insert from `TRIG-03`, plus any sear/trigger inserts in the spec) in the normal direction across all phases (latched, creep both directions, release slide, pull-away), `517 N` & `600 N`, `mu = 0.05 / 0.15 / 0.30`, using `TRIG-12` envelope `N_ns` / `N_st` and `2–5.6 mrad` tilt sensitivity.
- **Replace Run 1's `37–57 MPa` Winkler upper bound** with a converged 2D plane-strain continuum model (insert + `0.05 +- 0.03 mm` bond `E_a 2–3 GPa, nu 0.38` assumed + `7075` pocket, 3 mesh refinements, Winkler recovered as limit). Report peak tension, compression (vs `70–100 MPa` epoxy allowable, `assumed`), shear, and tension length. Any peel tension fails `AUDIT_STANDARD` §E and must propose `>= 2` fixes.

## 3. Part Sanity (`TRIG-09` / `AUDIT_STANDARD` §E)
- Use `DESIGN_LOCK.md` §3 materials (`nut 7075-T6`, `sear 4140`, triggers per twin — NEVER CAD's `6061-T6`).
- List every loaded section `< 2.0 mm` with stress and reason (including sear tail `0.201 mm` mouth / `1.167 mm` floor at `dia 1.6` blind hole, trigger rear tab `4.2 mm` spot face, `TRIG-03` insert tip ~`838 MPa` class and bond-lost tipping over `s 0.94..1.345`), plus `R9c` margin on `TRIG-03`'s final width at `N_ns = 983.8 / 847.7 N`.

## Superseded / Do Not Use
- Withdrawn `MidPlateV2` / closer-bushing coplanar `0.0 gap` claim, pre-`CAD-03` `TriggerSpringSupport-1` height, `6061-T6` latch material properties, Winkler peel as final verdict, and Run 1 boilerplate.
