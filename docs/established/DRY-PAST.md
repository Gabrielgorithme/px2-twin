# DRY-PAST: established (audit round 1 passed, 2026-12-05)

- Dry fire past brace on solved poses, EA 300 kN, knob (b): peak Tp 1757 N / Ts 3443 N / axle 4505 N / tip-on-limb 3789 N at 6.70 ms, bow first stop at beta -6.32 mm; no groove, cable, limb or part stop reached (simulated; docs/twin/DRY-PAST/dry_past.json, docs/handoffs/DRY-PAST.md)
- Dry-fire no-yield capability on the solved geometry: cam post root R0.2 yields at every EA 75-1200 kN (Tp 890-3616 N vs 834 N first yield); H1 boss root to EA 79 kN at (b), below 75 at C (simulated; docs/handoffs/DRY-PAST.md section 3)
- Past-brace bow: static Tp 26.0 N at beta -6.06 mm, zero at -26.8 mm; cable wrap 8.26 mm at brace, zero at -37.7 mm (simulated; px2_twin/sims/shot_dynamics/past_brace.py, dry_past.json poses)

## Superseded: do not use any more

- TWIN-RING dry fire EA 300 at (a) Tp 1676 / Ts 3302 N on extrapolated geometry, valid end 6.588 ms -> 1791 / 3208 N on solved poses, full first stop (a); 1757 / 3443 N at Gabriel's knob (b)
- TENS-OPT dry-fire no-yield EA 271 kN (b) / 266 kN (c), judged at the brace crossing -> post root yields at every EA in the band; H1 boss root to 79 kN (b)
- BAL-03 linear past-brace Tp (negative from beta -4.3 mm) and held k/ratio/mu -> solved columns from past_brace.fields_past_brace
