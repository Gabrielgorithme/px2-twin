"""the whole seam with the strip, close: left, right, front, behind, and the strip alone in its seat -> docs/cards/HANDLE-REAR-LOOK_seam.png. Links, bow and string parts left out where they hide the seam. Simulated geometry."""
import sys
sys.path.insert(0, "docs/handles/rear")
from PIL import Image, ImageDraw, ImageFont
import view
from sheet import scene_of

W, H, T = 1000, 640, 54
F = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 30)
o = {k: v for k, v in view.fine(scene_of("keep_soft")).items() if k.startswith(("Handle", "SliderBody_MidPlate", "SliderBody_OutPlate", "MirrorSliderBody", "M5x20", "M4x6 F")) and not k.startswith("HandleLink")}
low = {k: v for k, v in o.items() if k.startswith(("HandleBone", "HandleWood", "HandleSeal", "HandleLever"))}
S = (("Left", o, ((-278, 300, -14), (-280, 0, -3), (0, 0, 1), 9.5)), ("Right", o, ((-278, -300, -14), (-280, 0, -3), (0, 0, 1), 9.5)),
     ("Front left, from below", o, ((-120, 130, -60), (-264, 8, -4), (0, 0, 1), 10.5)), ("Front right, from below", o, ((-120, -130, -60), (-264, -8, -4), (0, 0, 1), 10.5)),
     ("Front", o, ((-60, 0, -32), (-262, 0, -4), (0, 0, 1), 11)), ("From behind, left", o, ((-460, 95, -40), (-298, 8, -2), (0, 0, 1), 10.5)),
     ("Upper part taken off: the strip", low, ((-150, 120, 130), (-283, 0, -5), (0, 0, 1), 16)), ("The same, from behind", low, ((-430, 110, 110), (-286, 0, -5), (0, 0, 1), 16)))
c = Image.new("RGB", (2 * W + 8, 4 * (H + T)), "white")
d = ImageDraw.Draw(c)
for i, (t, s, v) in enumerate(S):
    x, y = (i % 2) * (W + 8), (i // 2) * (H + T)
    d.text((x + 12, y + 8), t, fill="black", font=F)
    c.paste(Image.fromarray(view.shot(s, v, False, (W, H))), (x, y + T))
c.save("docs/cards/HANDLE-REAR-LOOK_seam.png")
