"""PLATE-BAR-FIT: redraws the upper edge under the cable bar in Gabriel's own Sketch13 of SliderBody_MidPlateV2 (run inside sw_run_script; nothing is saved here).
redraw(d): the bar's underside as construction lines, the plate's edge Gap (0.3) under it: flat, round, ramp, crown, flat. One size drives the gap: the rounds
share their centres with the bar's, the ramps are parallel. Fillet7 (the old inside round) goes: that round is now in the sketch.
Part -> frame B: Bx = y - 235.887, Bz = -x."""
Z = 4.0                                                           # Sketch13's plane, part z
P = lambda bx, bz: (-bz, bx + 235.886735, Z)  # noqa: E731


def redraw(d):
    activate(d)  # noqa: F821
    with quiet():  # noqa: F821
        # the later round first: its edge goes with the redraw
        d.ClearSelection2(True)
        feature(d, "Fillet7").Select2(False, 0)  # noqa: F821
        assert d.Extension.DeleteSelection2(0), "Fillet7"
        # the old height of the rear flat, measured from the plate's top edge: the bar drives it now
        feature(d, "Sketch13").Select2(False, 0)  # noqa: F821
        d.EditSketch()
        d.ClearSelection2(True)
        assert d.Extension.SelectByID2("D12@Sketch13@" + d.GetTitle().replace(".SLDPRT", "") + ".SLDPRT", "DIMENSION", 0, 0, 0, False, 0, None, 0), "D12"
        assert d.Extension.DeleteSelection2(0), "D12"
        d.SketchManager.InsertSketch(False)
        r = sketch_edit(  # noqa: F821
            d, "Sketch13", remove=["Arc1", "Arc3", "Ligne1", "Ligne3", "Ligne5", "Ligne7", "Ligne10", "Ligne16"],
            points={"RoundC": P(-226.787, 17.0), "CrownC": P(-218.577, 13.4), "RampLow": P(-224.370, 14.068), "RampHigh": P(-221.249, 16.641),
                    "BarRear": P(-252.587, 13.5), "BarRoundA": P(-226.787, 13.5), "BarRampLow": P(-224.561, 14.299), "BarRampHigh": P(-221.439, 16.872),
                    "BarCrownB": P(-218.577, 17.9), "BarFront": P(-198.537, 17.9), "Ligne19.end": P(-226.787, 13.2), "Ligne12.end": P(-218.577, 17.6)},
            entities={"BarFlat": ("c-line", "BarRear", "BarRoundA"), "BarRound": ("c-arc", "RoundC", "BarRoundA", "BarRampLow", "ccw"),
                      "BarRamp": ("c-line", "BarRampLow", "BarRampHigh"), "BarCrown": ("c-arc", "CrownC", "BarRampHigh", "BarCrownB", "cw"),
                      "BarTop": ("c-line", "BarCrownB", "BarFront"),
                      "Round": ("arc", "RoundC", "Ligne19.end", "RampLow", "ccw"), "Ramp": ("line", "RampLow", "RampHigh"),
                      "Crown": ("arc", "CrownC", "RampHigh", "Ligne12.end", "cw"), "Top": ("line", "Ligne15.end", "Ligne11.start")},
            relations=[("along_y", "BarFlat"), ("along_y", "BarTop"), ("along_y", "Ligne19"), ("along_y", "Ligne12"), ("along_y", "Top"), ("along_x", "Ligne11"),
                       ("coincident", "BarRear", "Ligne15"), ("coincident", "BarFront", "Ligne11"),
                       ("tangent", "BarFlat", "BarRound"), ("tangent", "BarRound", "BarRamp"), ("tangent", "BarRamp", "BarCrown"), ("tangent", "BarCrown", "BarTop"),
                       ("tangent", "Ligne19", "Round"), ("tangent", "Round", "Ramp"), ("tangent", "Ramp", "Crown"), ("tangent", "Crown", "Ligne12"),
                       ("parallel", "Ramp", "BarRamp")],
            dims={"Gap": ("dist", "BarFlat", "Ligne19", 0.3), "Bar_Flat_H": ("x", "O", "BarRoundA", 13.5), "Bar_Top_H": ("x", "O", "BarCrownB", 17.9),
                  "Bar_Round_R": ("rad", "BarRound", 3.5), "Bar_Round_Y": ("y", "O", "RoundC", 9.1), "Bar_Ramp_A": ("angle", "BarRamp", "BarFlat", 140.5),
                  "Bar_Crown_R": ("rad", "BarCrown", 4.5), "Front_Wall_Y": ("dist", "Ligne11", "O", 37.35), "Over_Top_H": ("dist", "Top", "O", 23.2)})
    cast(d.Parameter("D4@Sketch13"), "IDimension").Name = "Rear_Wall_Y"  # noqa: F821
    return r
