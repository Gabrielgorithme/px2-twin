"""How far each arm's hub reaches over the end of the trigger's stop bolt (4 mm) and of the trigger pin, over the lever's whole travel; the hub's shape at each height.
    python docs/cad/BODY-PINS/stop_cover.py -> stop_cover.json"""
import numpy as np
from block_out import cut
from cover import F0, FR, T, centre
from geo import dump, pr
from shapely.geometry import Point

rows = {}
for pin, r in (("SafetyStopBolt#1", 2.0), ("TriggerPivotPin#3", 1.5)):
    c = np.array([centre(pin)])
    for arm, s in (("PlateArm#1", 1), ("PlateArm_ M#1", -1)):
        for y in (12.8, 13.2, 13.65, 15.0):
            g = cut(T[arm], s * y)
            reach = []
            for F in FR:
                p = pr.xf(c, F["lever"], F0["lever"])[0]                      # the still pin seen from the arm, stowed frame
                reach.append(max(0.0, r - g.distance(Point(p))))              # how deep the hub's outline goes into the pin's end circle
            rows[f"{pin} {arm} |y| {y}"] = dict(least_mm=round(min(reach), 2), most_mm=round(max(reach), 2), share_covered=round(float(np.mean(np.array(reach) > 0)), 2))
            print(pin, arm, y, rows[f"{pin} {arm} |y| {y}"], flush=True)
dump("stop_cover.json", dict(label="simulated on CAD geometry of 27 December, nominal; the bolt's own broken edge (0.3) is not taken off", rows=rows))
