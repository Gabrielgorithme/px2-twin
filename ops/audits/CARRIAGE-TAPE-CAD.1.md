# Audit CARRIAGE-TAPE-CAD #1 — PASS-WITH-NOTES
Run 2, 2026-12-29T13:18:55+01:00, branch `run2/CARRIAGE-TAPE-CAD`.

The carriage change passes: his saved CAD matches the record, and my own checks found no defect that blocks the merge. I corrected one wrong sentence in the handoff about the closer dowels.

- **CAD state:** the four changed parts, `A. Slider` and the tape's material file match the recorded SHA-256, and `NutV2` is unchanged. `PX2.SLDASM` and `HandleMiddle` differ only because HANDLE-LIP-CAD saved them later. PX2 rebuilds with 0 errors in Preload and Load.
- **Play:** I measured 0.10 mm a side between each carriage plate and its tape in the Preload pose. The other positions rest on the builder's sweep file.
- **Nut closing:** the closer bushings still sit on `MidPlateV2`, with their inner face at 2.50. The dowels moved 0.10 outward with the plates and now end at 2.60, inside the bushings, as the study expected. The handoff said they hadn't moved.
- **Strength:** the solved shapes match the CAD volumes. The drop from 286 to 264 MPa makes sense for a lane going from 1.90 to 2.25 with a smaller round.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "Tooth's foot to the MidPlateV2 folding pocket floor: only 0.026 mm is left when folded with the carriage pushed 0.10 sideways (0.123 centred), so one 0.05 machining error makes it rub. The coordinator accepted it with a bench cure. Keep the ink test (bench sheet section 9, carriage tape step 7) as a required step before the first cocking, and if the tooth or MidPlateV2 is reopened, take 0.05 to 0.10 off the tooth's outer face near its foot in the CAD."},
    {"severity": "info", "text": "Audit fix committed (528d8c8a, one handoff line): it said the closer dowels did not move. Read-back: the bushings stay on MidPlateV2 (inner face at 2.50), the dowels went 0.10 outward with the plates and end at 2.60, so 0.10 inside the bushing, as TWIST_CHECK.md expected. The bushing's position is unchanged; the 0.81 overlap on the nut is still the study's figure."},
    {"severity": "info", "text": "PX2.SLDASM and HandleMiddle no longer match this task's hashes because HANDLE-LIP-CAD saved them later (12:42 and 12:57). The carriage, spacer and tape positions in the current PX2 are still the ones recorded here."},
    {"severity": "info", "text": "On opening, before a rebuild, PlateSliderV3 shows an 'Equations' warning, and A. Slider and PX2 each show a warning on a sub-component. All clear on EditRebuild3, no errors."},
    {"severity": "info", "text": "My clearance check was in the Preload pose only; the 30 folding and 10 cocking poses rest on the builder's gaps_copy.json, measured on the copy. The lever was not swung in SolidWorks, as the handoff says."}
  ],
  "summary": "Checked his live CAD read-only: hashes, faces (lane 2.25, spacer 8.00, tape 0.30 at 10.20-10.50), 0.10 play a side, closer bushing and dowel places, 0 errors after rebuild in Preload and Load, backup contents, FE input volumes, and by hand the spacer sum, string gap and stress drop. No blocker; u 0.781 and 0.622 are under 0.85. One handoff sentence on the closer dowels corrected (audit fix 528d8c8a)."
}
```
