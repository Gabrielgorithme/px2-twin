# Audit CAD-A3 #1 — PASS-WITH-NOTES
Run 2, 2026-12-04T13:04:50+01:00, branch `run2/CAD-A3`.

I'm passing this with notes. I checked the branch against the live SolidWorks session and against the TENS-ROOT2 and TENS-OPT handoffs, and found no blocker.

**What checks out:**
- **Knobs:** CableKnob-1 and CableKnob-2 sit at B(−190.496, +38.499 / −38.599, 18.0). That is 0.53 mm behind F on the 167.005° dial, as TENS-OPT asks. The M6 washer sits at z 11.4, under the wing bottom at 12.9.
- **Tensioner:** 15746.918 mm³ in 7075-T6, which gives 44.25 g at 2.81 g/cm³. Reading the cylindrical faces of the solid, the slot points F, C and L match TENS-ROOT2 to 0.001 mm. The wing rounds are R7.45 about F and C and R9.45 about L. Mirror1 comes after the two root fillets, so both sides carry them. The R3.0 and R2.0 root corners sit where expected. Every sketch is fully defined and the part has zero rebuild errors.
- **Assemblies:** A. Handles has no errors. PX2 Load shows only the `MirrorA. Cam-3` warning, which CAD-A2 already records. The external-references option is back on.
- **Backups and dates:** both backup zips are older than every save, and the STEP export is newer than the part's last save.
- **Cable length, by hand:** the straight run from the knob centre to the tangent point is 133.29 mm. The R11 arc from the 19.81 mm chord between the tangent point and the fixed point is 24.67 mm. Together that is 157.94 mm, which matches `string_paths.py`. The script reproduces every value in the change log's table.

**Notes (none blocking):**
1. **Wrong move distance:** the snapshot (line 1160) and `CAD-A3.md` section 4 say the knobs and their M6 hardware moved "10.8223 mm". From the before position (−188.187, 27.677) to the after position (−190.496, 38.499), the move is about 11.07 mm, and 10.82 is only the y part. The final positions are correct and nothing reads this number, so it doesn't change the result.
2. **Two cable lengths at (b):** with the knobs at (b), the CAD cable reads 157.94 mm at full draw and 155.33 mm at brace, because the limbs are still in CAD-A2's poses. The acceptance allows this and decision 2 explains it. The cable must still be cut to TENS-OPT's 157.58 mm (165.58 to the throat), never to the 155.33 brace value. Re-posing the limbs for (b) should be its own task.
3. **Primary string bend:** drawing the Load primary with an R2.0 bend instead of the twin's R1.5 adds 0.08 mm, which doesn't matter.
4. **Preload overlap:** the 2.0 mm³ overlap between the primary string and the BoltGuide walls is BAL-05's wall cut, not this task's. BAL-05 should check it.
5. **Files not re-saved:** part files other than PX2 read "modified" and were left unsaved (decision 11). That's acceptable, but the next CAD session should expect the prompt.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "Snapshot line 1160 and CAD-A3.md section 4 give the knob/M6 hardware move as 10.8223 mm; (-188.187,27.677)->(-190.496,38.499) is 11.07 mm (10.82 is only the y part). Final positions verified correct in SolidWorks; descriptive number only, fix wording when next touched.",
    "At (b) the CAD cable reads 157.94 (full draw) vs 155.33 (brace) because the limbs stay in CAD-A2's poses (acceptance wording, decision 2). The cable to build stays TENS-OPT's 157.58 / 165.58; never cut from the CAD's brace value. Re-posing the limbs for (b) is a separate task.",
    "Primary R2.0 bend vs twin R1.5: +0.08 mm on Lp, immaterial.",
    "Preload: PreloadPrimaryString vs BoltGuide walls 2.0 mm3 per side is BAL-05's wall cut, not this task's; BAL-05 should check it.",
    "Loaded part files read 'modified' and were not re-saved (decision 11); the next CAD session should expect the save prompt."
  ],
  "summary": "Read the live CAD (knob positions, Tensioner volume/material/arc centres F, C, L, root corner radii, sketch dimensions, rebuild state, mates, ext-ref option) and checked backup/STEP dates, the snapshot and string_paths.py; cable length checked by hand (133.29 straight + 24.67 R11 wrap = 157.94). All acceptance lines met and the recorded facts match the CAD; one wrong descriptive move distance (10.82 vs 11.07 mm) is a note: PASS-WITH-NOTES."
}
```
