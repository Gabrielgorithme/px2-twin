# Spec for FE-MOVE2: make the moving mid-plate field pass its slow-slide check

Added 2026-12-08 by the coordinator. Gabriel 12-08 chose option (a) for FE-MOVE (merge the moving field as it is,
tagged approximate) and option (b) for later: "Then I'll have weeks of Claude Ultra to make it all accurate."
Accuracy work comes after the animated FE. This task stays held until the coordinator releases it.

### Starting point (FE-MOVE handoff, `docs/handoffs/FE-MOVE.md`)
- Slow-slide check (three frames, samples 38 / 83 / 107) against the exported field:
  - Far field max |du|: 0.0057 / 0.099 / 0.037, limit 0.03.
  - Plate peak: +1.78 / +0.49 / +3.05 %, limit 5 %.
  - Bridge: over-reads by +1.78 / +9.27 / +12.42 %.
- Worst points:
  - Front slot's rear end at (-181, 15.3): both fields scatter 0.05–0.09 between vertices on the h 2.5 station
    mesh.
  - Above the rear hole at (-186, 16), sample 107: live 0.048 against contact 0.085, systematic.
- About 7 % of the bridge gap is the truth mesh: a1c13 notch 102.8 MPa at h 0.6 against 110.85 at h 0.15.

### Work
1. Refine the station mesh at the front slot's rear end and around the rear hole, with a two-density convergence
   check there.
2. Re-solve the stations (batched, cached solves never relaunched; on msi when Winder is away, each solve under
   about 3 GB).
3. Re-export with the reference encoder.
4. Repeat the three slow-slide frames.

### Acceptance
- The three frames pass at the unchanged limits: far field ≤ 0.03 and peak ≤ 5 %, with the table in the handoff.
  If they still fail, state it plainly with the table and stop with `needs_human`. Never retune a limit or narrow
  the check.
- On a pass, remove the `accuracy` tag from FE-MOVE's field entry. On a fail, update the tag's numbers.
- Everything FE-MOVE's acceptance requires of the export still holds (sizes, mirrored plate shared, lite prefix,
  export-all twice writes nothing).
- `docs/handoffs/FE-MOVE2.md` with the validation table and `## Decisions`.
