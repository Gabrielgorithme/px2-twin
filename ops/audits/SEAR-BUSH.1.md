# Audit SEAR-BUSH #1 — PASS-WITH-NOTES
Run 2, 2026-12-16T20:56:57+01:00, branch `run2/SEAR-BUSH`.

**Verdict: PASS-WITH-NOTES.** Nothing I found would give a wrong part, a wrong number or an unsafe mechanism. The one real gap is that the Monte Carlo ran 12 draws where the gate asks for 20. I ran the other 8: the margin drops from 0.205° to 0.194°, which still passes the 0.15° rule.

**What I checked**
- **Monte Carlo:** SEAR-BEARING §4.3 defines the gate as 20 draws; the branch ran 12. I ran draws 12–19 with the builder's own `bush_twin.py` (as-built design, rest −0.80°) and combined them with the builder's first 12.
  - Worst creep is draw 12: 3.699° + 0.107° for the nut face = **3.806°**, margin 0.194°.
  - Worst pull floor is unchanged at 15.21 N.
  - R3 stays 0.848–0.938 mm and no rule fails on any draw.
- **Hand checks (all match the handoff):**
  - Needle load rating C0 = 44 × (1 − 1/3) × 9 × 5.4 × 1 = 1426 N, so static safety is 3.33 at 600 N.
  - Axle bending is 824 MPa.
  - Hertz pressure on the 7075 block is 833 MPa (E* 59.7 GPa, effective radius 2.21, contact 5.3 mm).
  - The trigger-neck stress scaled by load gives 225–240 MPa.
- **CAD:**
  - All five backup zips pass testzip. The first two hold the parts as they were before the edit, and round 5 holds the eccentric bush before the notch.
  - The builder's second re-read shows What's Wrong empty and the 175 files identical before and after. No CAD file is newer than that re-read, so it covers the current CAD.
- **Branch hygiene:** nothing changed under `run2/`, `ops/`, `CLAUDE.md`, `.gitattributes` or `docs/established`, and no test was touched.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "Monte Carlo n: SEAR-BEARING §4.3 defines the gate as 20 draws, the branch ran 12. Auditor ran draws 12-19 with bush_twin.py (l2cad design, rest -0.80). Over 20 draws the worst creep is draw 12, 3.699 + 0.107 nut face = 3.806 deg, margin 0.194 >= 0.15: still passes. Floor worst 15.21 N unchanged; R3 0.848-0.938; no rule fails. The recorded fact '3.795 deg, margin 0.205' should read 3.806 / 0.194 (n=20), here and in the handoff, bench sheet and mc_summary.json.",
    "The worst-case creep is a sample maximum, not a bound. At the bench cap (rest -1.0 deg) the worst build is about 4.00 deg, at the limit with no margin. Bench test 5 (break <= 4 deg at 517 N) is the real backstop and should stay mandatory.",
    "Lock-pin wall at the lobe step thins from 0.22 to 0.12 mm because the close-stop trim sweeps 2.8 deg further (Decision 16). Per SEAR-CHK the pin carries about 812 N (TRIG-CHK2) and that wall is unchecked. It is handed to the queued SEAR-CHK, whose coordinator note covers the sear after SEAR-BUSH. SEAR-CHK must check the 0.12 version before the sear is machined.",
    "The bush is cut to 6.0 although the acceptance says hardened parts are used as bought. Spec §1 and the DESIGN_LOCK garage list allow the cut, L1 (uncut 8.0 bush, edge load on the 7.0 block) is fully checked, and Decision 1 records the choice and how to reverse it.",
    "S9 was repurposed as the bush-cut step rather than removed; the needle grinding is gone as asked.",
    "The twin build's latch spec (data/twin/builds/p2_pick_latch_spec.json, last changed 12-04) still has tail_dowel_d_mm 6.0. This was already true before this task: TRIG-HOLD and STOPS-CAD did not update it either. This task's new latch inputs are searbush_asbuilt_spec.json and bush_twin rows, registered in cad_sim_deps.json. A later twin task should move the build onto the as-built latch.",
    "Needle end play is now 0.45-0.93 mm (was 0.4). Worth a look at assembly for needle skew; the washers cover the needle ends.",
    "The backup went to OneDrive/PX2/_backups instead of the spec's C:/PX2work/_archive path. Every zip is checked and holds the pre-edit files."
  ],
  "summary": "Checked the diff, acceptance lines, backups (testzip, pre-edit contents) and the builder's CAD re-read (What's Wrong empty, no CAD file newer than it); hand-checked needle C0/s0, axle bending, block Hertz and trigger-neck scaling (all match); extended the Monte Carlo from 12 to the 20 draws the gate defines: worst creep 3.806 deg, margin 0.194 >= 0.15, floor 15.21 N. PASS-WITH-NOTES."
}
```
