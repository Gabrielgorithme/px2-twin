"""One picture old against new per change, for Gabriel: the studies' drawings with a plain line that names each part.   python docs/cad/BOW-EDITS-CAD/captions.py  -> pictures/"""
import textwrap
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
import matplotlib

HERE = Path(__file__).resolve().parent
CAD = HERE.parent
FONT = str(Path(matplotlib.get_data_path()) / "fonts/ttf/DejaVuSans.ttf")
ROWS = [("1_limb_clamp", HERE / "clamp/clamp_old_new.png", "Limb clamp (holds limb tip and cam axle). Old: open end, screwed cap. New: one closed piece, no screws."),
        ("2_cam_axle", HERE / "axle_old_new.png", "Cam axle (the cam turns on it). New clamp closes both ends: the axle can't come out. Cut it to 26.3 to 26.4 mm."),
        ("3_lever_magnet", CAD / "MAGNET-DISC/old_new.png", "Block magnet (holds the folded lever up). It replaces the steel strip you had to cut. Bought as is."),
        ("4_carriage_pins", CAD / "BODY-PINS/carriage_pins.png", "Carriage pins (join the lever arms to the sliding body). Now a head on one side, a clip on the other."),
        ("5_lever_pivot", CAD / "BODY-PINS/lever_pivot.png", "Lever pivot pin (the cocking lever turns on it). Holes in both arms are now closed outside."),
        ("6_stop_bolt", CAD / "BODY-PINS/hub_cover.png", "Lever arm hub (round end at the pivot). Bigger, so it covers the head of the stop bolt (stops the safety)."),
        ("7_plate_edge", HERE / "plate_edge_old_new.png", "Outer body plate (side of the sliding body). Small round at the lever pivot's hole."),
        ("8_safety_bolt", CAD / "BODY-PINS/safety_slot.png", "Safety bolt (push it, the trigger locks). A slot at each end, to turn it."),
        ("9_trigger_and_lever", CAD / "TRIGGER-TOUCH/old_new.png", "Lever arm (pulls the string back) and trigger (your finger). They touched when you pulled hard. Now there is room.")]
if __name__ == "__main__":
    (HERE / "pictures").mkdir(exist_ok=True)
    f = ImageFont.truetype(FONT, 24)
    for name, src, text in ROWS:
        im = Image.open(src).convert("RGB")
        im = im.resize((1200, round(im.height * 1200 / im.width)))
        lines = textwrap.wrap(text, 84)
        out = Image.new("RGB", (1200, im.height + 34 * len(lines) + 24), "white")
        out.paste(im, (0, 0))
        dr = ImageDraw.Draw(out)
        for i, ln in enumerate(lines):
            dr.text((36, im.height + 6 + 34 * i), ln, fill="#1d232b", font=f)
        out.save(HERE / "pictures" / (name + ".png"))
