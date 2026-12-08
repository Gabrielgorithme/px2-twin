# STR-MODEL-CAD: established (audit round 1 passed, 2026-12-07)

- All 6 external string/cable parts in OneDrive/PX2/Components/Strings/ are saved at STR-SIZE diameters (primaries 7 bodies 2800.816 / 2802.945 mm3; cables 3 bodies 1204.095-1212.346 mm3; all sketches fully defined, diff_mm 0.0000), A. Strings Preload parts fixed at identity, and PX2 Load rebuilt and saved with 0 errors (cad_read / nominal CAD, assumed cord diameters; docs/cad/STR-MODEL-CAD.md, data
- Sized strings and cables have 0.0000 mm3 interference against all non-cam parts in Load and Preload, including PreloadPrimaryString_ext clearing CAD-E BoltGuide-1 by +0.4672 mm nominal (+0.3812 mm upper serving tolerance); tightest non-seat clearances are NutV2-1 0.1088 mm (0.0228 mm upper band) in Load and BoltGuide-1 0.4672 mm / Tensioner-1 0.5215 mm in Preload (cad_read nominal, assumed upper b
- All remaining CAD interferences are at cam groove/post seats (0.0006-3.656 mm3 in Load, 0.377-10.254 mm3 on exact-pose MirrorLeftCam-1 in Preload) due to the (-0.050 y, +0.083 z) mm Load and -0.108 mm y Preload mirror offsets between string_paths.py's CAD-A2 poses and live PX2 cam transforms, plus known unsaved in-memory LeftCam-1 Preload drift (cad_read; docs/cad/STR-MODEL-CAD.md).

## Superseded: do not use any more

- CAD-STR Ø3.0 single-diameter string/cable parts (3 bodies per primary, Preload parts at x +231.724 mm in A. Strings) -> 7-body zoned primaries and sized-diameter cables fixed at identity in both configurations (docs/cad/STR-MODEL-CAD.md).
- CAD-A3 / CAD-STR Preload primary vs BoltGuide clash (2.022 mm3 per side at Ø3.0) -> 0.0000 mm3 interference and +0.4672 mm nominal (+0.3812 mm upper-band) clearance with CAD-E BoltGuide and Ø2.673 centre serving (docs/cad/STR-MODEL-CAD.md).
