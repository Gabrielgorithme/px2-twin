# FE-1212: Gabriel's LeftCam edited to trial 13 (2026-12-13)

Gabriel 12-13 16:25 ("b, An agent"): the 14 steps of `docs/fe/fe1212/GABRIEL_CAM_EDIT.md` applied to his
`C:/Users/gabri/OneDrive/PX2/Components/LeftCam.SLDPRT` after `Fillet_PostRoots`.

- **Backup before anything was opened:** `C:/PX2work/_archive/cad_backup_2026-12-13_LeftCam.zip`, 17 759 277 bytes,
  sha256 `a55a62bacd4b5a0949d442a66b8180ba2211a422241a77b12f6a5bbf04821c8f`. Holds LeftCam, MirrorLeftCam,
  `SDSliderTest/SliderPlatesAssembly.SLDASM` and every `Assemblies/*.SLDASM` (A. Arm, A. Cam, A. Handles, A. Riser,
  A. Slider, A. Strings, MirrorA. Cam, PX2). `testzip` clean, every entry byte-identical to its source. The files
  that reference LeftCam directly (SolidWorks `GetDocumentDependencies2` over all 195 PX2 files): A. Cam,
  MirrorLeftCam, SliderPlatesAssembly.
- **Method:** the base was checked first. The trial 13 copy and his part have the same 52 features up to
  `Fillet_PostRoots`, and the copy rolled back there reads his volume, 6227.2814 mm³. Each sketch was copied from
  the copy and pasted on the same plane (segments and points compared: identical to 0.0001 mm); planes, axis,
  extrudes, cuts, revolve and loft were created with the copy's parameters (plane transforms compared: identical);
  fillet edges were picked by their end points from the sheet (one match each).
- **Volume after each feature** (his part = the copy, 0.0001 mm³): 6237.6863, 6237.6549, 6238.1940, 6238.1952,
  6238.2914, 6240.2133, 6240.2131, 6240.2560, 6240.2630, 6240.2690, **6240.3788 mm³**. One body, 0 feature errors,
  What's Wrong empty. 17.5355 g at 2810 kg/m³; COM (−6.902, 1.716, 0.801) mm; Izz about the part z axis
  6568.55 g·mm² (the copy: the same to 0.001; the sheet's "about 6568.7" is run_cam1212's figure from the STEP).
- **Sketches:** `sketch_define` on the six pasted sketches (the paste drops the relation to the origin): all fully
  defined, 0.0 m moved, volume unchanged. `sketch_audit`: nothing under-defined in the part.
- **Saved:** `LeftCam.SLDPRT` once, at the end (16:36). `MirrorLeftCam.SLDPRT` (its derived mirror) after its
  rebuild (16:37): one body, 6240.3717 mm³ (it sat 0.0069 mm³ under LeftCam before the edit too: 6227.2745),
  COM z −0.801, no errors.
- **Not saved:** A. Cam, MirrorA. Cam and PX2 were opened, rebuilt (`EditRebuild3`) and closed without saving. They
  only hold the path to the cam. A. Cam and MirrorA. Cam: nothing moved, What's Wrong empty, cams read 6240.3788 /
  6240.3717. PX2 (Load): What's Wrong empty; the nine SearNeedle instances in A. Slider shifted 0.58 mm on the
  rebuild (the flexible slider re-solving, not the cam); discarded with the close. SliderPlatesAssembly (legacy,
  `SDSliderTest`) opens with missing-file status 2 and 25 broken mates; not saved.
- **Close and reopen:** LeftCam 6240.3788 and MirrorLeftCam 6240.3717 mm³ on reopen and after `ForceRebuild3`, 74
  and 18 features, no errors, every sketch fully defined.
- Snapshot: `data/cad_snapshots/2026-12-13_FE-1212_LeftCam.json`.
