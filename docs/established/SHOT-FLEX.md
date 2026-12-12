# SHOT-FLEX: established (audit round 1 passed, 2026-12-12)

- p2_sized 154 gr, EA 222.5 kN, BAL-11 four losses at nominal: eta 0.7835, 11.28 J (EA 158.9: 10.70 J; 270.2: 11.57 J); 250/400 gr 12.37/13.03 J - simulated - docs/handoffs/SHOT-FLEX.md
- Limb/tip flex off the static path (tip-free modes, 321 Hz first) costs -0.0012 eta at 154 gr (converged in modes/dt/elements, rigid limit -> BAL-03) - simulated - docs/handoffs/SHOT-FLEX.md
- Best-estimate 154 gr eta on p2_sized 0.74 (10.64 J, band 0.66-0.80) with assumed unmodelled terms -0.045; floor needs 0.7642 / 46.95 m/s at 9.979 g - simulated + assumed - docs/handoffs/SHOT-FLEX.md

## Superseded: do not use any more

- BAL-11 losses on p2_sized ~0.784 / 11.28 J estimated by ratio from BAL-04 (efficiency_gap_2026-12-10.md) -> 0.7835 / 11.28 J simulated on p2_sized
- Tip leaving the static family -0.020 eta (0 to -0.05), estimated (efficiency_gap_2026-12-10.md 3c) -> -0.0012 eta simulated (tip-free modes)
- Best estimate p2_sized 154 gr eta 0.72 / 10.4 J (efficiency_gap_2026-12-10.md) -> 0.74 / 10.64 J
