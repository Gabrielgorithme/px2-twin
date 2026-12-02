"""CAD-16 SolidWorks reads, as run through the MCP tool sw_run_script on MSI, 2026-12-02 (SolidWorks 33.5.0).

Record of the calls, not a runnable module: each block below is one sw_run_script call. Read-only throughout:
every document was opened with OpenDoc6 options Silent|ReadOnly (1|2) and closed without saving
(CloseDoc on the dowel parts, CloseAllDocuments(True) on the assembly). Output files went to
C:\\PX2work\\run\\CAD.scratch\\cad16 and were copied (re-dumped with LF) to data/cad_exports/2026-12-02_CAD-16_raw/.

Proof of no save: `find <PX2> -iname "*.sld*" ! -name '~$*' -printf '%T@ %p\\n' | sort` before the first call and
after the last call (raw/mtimes_before.txt, raw/mtimes_after.txt) are identical, 159 files.

Call 1, dowels (-> dowels_raw.json):
    for n in ["3x33 Dowel","3x27 Dowel","3x22 Dowel","3x7.5 Dowel"]:
        doc = swApp.OpenDoc6(<Fasteners\\3mm\\n.SLDPRT>, 1, 1|2, "", 0, 0)[0]
        IPartDoc.GetMaterialPropertyName2(cfg) for every configuration
        IModelDocExtension.CustomPropertyManager("" and each cfg).GetNames / Get6
        IModelDoc2.SummaryInfo(0..9)
        IModelDocExtension.CreateMassProperty(): Mass, Density, Volume
        every feature: name, type, display dimensions (FullName, GetSystemValue3, Tolerance.Type)
        GetSaveFlag()
Call 2: IPartDoc.GetBodies2 -> GetBodyBox, cylinder diameters per dowel; then CloseDoc each (all GetSaveFlag False).
    (A FeatureByName call on ISketch failed for 3x7.5 Sketch2, which does not exist; read-only, no effect.)

Call 3, assembly (-> positions at open):
    swApp.OpenDoc6(Assemblies\\PX2.SLDASM, 2, 1|2, "", 0, 0) -> err 0, warn 32, configuration Load, read-only, not dirty
    snapshot_positions() (211 components), whats_wrong() -> []
Call 4 (-> cyl_raw.json): for the slider/arm plates, dowels, sliders and spacers: Transform2.ArrayData and every
    cylindrical face of comp.GetBodies3(0) (CylinderParams, part frame, m -> mm).
Call 5 (-> plates_feats.json): for PlateSliderV3(-_M), PlateMidarmV2(-_M), the four slotted plates and two sliders:
    material (GetMaterialPropertyName2), every feature, hole-wizard data (IWizardHoleFeatureData2), every display
    dimension with its tolerance type.
Call 6: planar y faces, point-sampled (superseded by call 8; not committed).
Call 7 (-> boxes_B.json): comp.GetBox(False, False) for the pins, sliders, spacers and plates; GetSaveFlag False;
    compare_positions(open, now) -> no component moved. Then CloseAllDocuments(True).
Lock released, re-acquired for call 8.
Call 8 (-> plate_edges_B.json): assembly reopened the same way (Load, read-only, What's Wrong empty). For the four
    slotted plates, both carriage plates and both midarm plates: every planar face whose normal is along B y,
    its loops and edges in B (x, z): lines as end points, circles as centre + radius + tessellation
    (ICurve.GetTessPts(1e-6, 1e-5)), other curves tessellated. GetSaveFlag False. CloseAllDocuments(True).
Material library values: read from the SolidWorks file
    C:\\Program Files\\SOLIDWORKS Corp\\SOLIDWORKS\\lang\\english\\sldmaterials\\solidworks materials.sldmat
    (UTF-16 XML; SIGYLD, SIGXT, EX, DENS) by a plain Python read, no SolidWorks call.
"""
