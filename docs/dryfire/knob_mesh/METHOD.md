# KNOB-B-MESH: how each place is judged (written and committed before the first finer solve, 2027-01-01)

Places: the knob at its first loaded thread (z 15.0) and last (z 18.25); the upper edge of the bar's knob hole (z 18.4); the screw's core at its first thread.

1. **Settling test.** The place is cut out of the finished contact solve and meshed at three sizes, each half the one before. The last two within 5 %: settled, the peak is used.
   If the peak still climbs by more than 5 %, it is an endless peak of the model (glued thread: a sharp inside corner between two metals; hole edge: a sharp edge pressed on a flat wall), and rule 2 applies. The raw peak stays beside the result.
2. **7075, endless peak: stress at a distance** (theory of critical distances, point method: Taylor 2007; Susmel and Taylor 2007, Fatigue Fract. Engng Mater. Struct. 30, 567-581; for contact edges, Araujo, Susmel and others). Stress read at L/2 into the metal from the edge, the highest all round it.
   - Dry fire: L = (1/pi)(KIc / strength)^2 with 29 MPa.m^0.5 and 572 MPa (handbook, assumed) = 0.82 mm, so 0.41 mm deep. Held against yield, 460 MPa, not the strength: stricter than the method. The depth over 460 MPa is given too.
   - Fatigue: L falls from 0.82 mm at 10^3 cycles to 0.032 mm at 10^7 (published a0 for 7075-T6, 31.8 um) on a power law: 0.26 mm at 25 000, so 0.13 mm deep. Goodman on swing and mean there, limit 338 MPa. Also read at half that distance.
   - The glued thread is only a stand-in. A slice with the real M6 profile, in contact on its flanks, is compared with the same slice glued, both read at these distances from their own corner. If the real thread reads higher, the glued result is raised by that ratio.
3. **Screw:** VDI 2230. Fatigue on the nominal stress of the stress area (pull and bending of the section at the first thread), against its +-256 MPa, which is a nominal-stress limit already. Yield on the nominal stress too, with the twist left by tightening added.
4. **Ringing:** the glued ringing model's stresses at the thread and hole edge over 30 ordinary shots. All swings of a shot are counted (rainflow, Miner, slope 0.143) into one equal swing; over the swing of the same cable pull following at once, this is the factor. Worst of two dampings, two cable directions and frequencies 3 % off.
   The contact joint is then solved at the cable load times that factor, since its stress does not grow in proportion.

## Changed after the first results (2027-01-01)
Said here because the rules above were written first.
- **Slice's hold.** First held rigidly on its outside, which shielded the upper threads; now the whole knob stands on its foot, as on the arm. The ratios went from 1.38 to 1.15 (first thread, dry fire) and from 1.65 to 1.47 (last thread, shots).
- **Read-out in the slice.** Points nearer to another face than to the thread root are left out: at 0.41 mm they fell on the free bore's own corner. That corner has its own line.
- **Screw's end.** The slice's screw stopped dead after its last full tooth. A bought screw has a bevelled end (ISO 4753) whose partly formed tooth shares the load. Both are in `judge.json`: `verdict` (dead stop, upper bound) and `verdict, screw's end bevelled` (the part as bought, used).
- **Ringing.** The place's own factor is put on the swing of the finer whole solves (clamp and 1520 N): that gives more swing than the whole solves at 2070 N on the coarse mesh. The largest knob is taken by the coarse pair's ratio, 1.055.
- **Mesh floor.** `tools/fe` meshes no finer than a tenth of `h` unless a `refine` ball asks: the first 0.075 and 0.04 mm runs were really 0.1 mm, and were thrown away.
