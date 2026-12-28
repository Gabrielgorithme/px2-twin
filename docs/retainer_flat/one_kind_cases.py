"""POST-ONE-KIND's cases: both pin holes alike, at s +-7.5, final shape (4.6 deep, R0.5 floor). Solve or read back:
python -m docs.retainer_flat.one_kind_cases PUSH_HOLE_MESH[_ERROR] ...      e.g. dry_5.05_coarse, dry_5.035_coarse_-0.02
HOLE: the hole's size on the smallest pin, 5.004. Equal holes of 5.03 were already solved: RETAINER-FLAT's 310b142c and 9ed5a07d had both holes at 5.03.
ERROR: the post's holes this much further apart (minus: closer) than the riser's pins, here on the largest pin, 5.012: the far hole takes what its play allows,
the loaded one the rest. Contact is on both pins from the start, so either pin may let go or press."""
import math
import sys

SHAPE = "db=3,px=7.5,py=2.0,pr=2.5,cham=0.3,dep=4.6,fr=0.5,pround=0.3,pe=6.6"
MESH = {"coarse": ("1.4", "h=2.6,ring=0.9,few=1,spots=0.8"),                     # way_cases.py's, to compare with 371f1e14
        "end": ("1.0", "h=1.4,ring=0.4,few=1,spots=0.4,end=0.1"),                # 310b142c's: fine at the pin's end
        "mouth": ("1.0", "h=1.4,ring=0.4,few=1,spots=0.2,end=0.2")}              # 9ed5a07d's, and twice as fine at the hole's mouth
PUSH = {"dry": "1540:7", "shot": "1308:7.2"}                                       # hardest cushion, both


def spec(push, hole, mesh, error=None):
    root, m = MESH[mesh]
    a, *b = (float(v) for v in hole.split("/"))                                  # one size, or loaded/far
    b = b[0] if b else a
    if error is None:
        return f"new:{PUSH[push]}:5000:{root}:{SHAPE},{m},slack={(a - 5.004) / 2 + 0.0005:.4f}" + (f",slack2={(b - 5.004) / 2 + 0.0005:.4f}" if a != b else "")
    e, ca, cb = float(error), (a - 5.012) / 2, (b - 5.012) / 2
    near = max(0.0, abs(e) - cb)
    if near > ca + 1e-9:
        raise SystemExit(f"{hole} does not go on with {error}")
    return (f"new:{PUSH[push]}:5000:{root}:{SHAPE},{m},slack={ca:.4f},slack2={cb:.4f},off={math.copysign(near, e):.4f},off2={-math.copysign(min(abs(e), cb), e):.4f}")


if __name__ == "__main__":
    from docs.retainer_flat import run_post
    for n in sys.argv[1:]:
        run_post.one(spec(*n.split("_")))
