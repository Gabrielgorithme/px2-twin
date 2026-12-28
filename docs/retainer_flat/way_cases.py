"""POST-WAY-ROUND's cases: the looser pin hole moved from s -7.5 to -7.0. Solve or read back: python -m docs.retainer_flat.way_cases NAME ...
The model is symmetric apart from its pins, so where the moved hole is the one to read it is drawn on the +s side (pin 0, finer mesh)."""
import sys

COARSE = "db=3,py=2.0,pr=2.5,cham=0.3,dep=4.6,fr=0.5,h=2.6,ring=0.9,few=1,spots=0.8,pround=0.3"
WEB = "db=3,py=2.0,pr=2.5,cham=0.3,dep=4.3,pe=6.5,h=1.2,swap=1,ring=0.3"
CASES = {
    # worst dry fire, snug hole 5.03 on the tip's side, loose hole 5.07: before (at -7.5) and moved (at -7.0), same mesh sizes, then the pin slid 0.3 towards the other post.
    # Coarse on purpose, to compare with each other; the finer meshes of the same loaded hole are RETAINER-FLAT's 310b142c and 9ed5a07d
    "before": "new:1540:7:5000:1.4:" + COARSE + ",px=7.5,px2=7.5,slack=0.0135,slack2=0.0335,pe=6.6",
    "moved": "new:1540:7:5000:1.4:" + COARSE + ",px=7.5,px2=7.0,slack=0.0135,slack2=0.0335,pe=6.6",
    "moved_slid": "new:1540:7:5000:1.4:" + COARSE + ",px=7.5,px2=7.0,slack=0.0135,slack2=0.0335,pe=6.3",
    # after the bolt has left, hardest cushion: 1036 N in the post's middle, the most the looser pin ever gets (about 520 N by hand, a third of the loaded pin's: coarse mesh)
    "loose": "new:1040:0:5000:1.4:" + COARSE + ",px=7.0,px2=7.5,slack=0.0335,slack2=0.0135,pe=6.6",
    # the riser's web, pins loose in it: at the moved hole, and at the loaded one (2c6a0191 before)
    "web_loose": "new:1040:0:5000:1.0:" + WEB + ",px=7.0,px2=7.5",
    "web_dry": "new:1540:7:5000:1.0:" + WEB + ",px=7.5,px2=7.0",
}

if __name__ == "__main__":
    from docs.retainer_flat import run_post
    for n in sys.argv[1:]:
        run_post.one(CASES[n])
