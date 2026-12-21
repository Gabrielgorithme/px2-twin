"""CAD-RESYNC-1220: the accept / pending --close order of the handoff replayed on an in-memory copy of
data/cad_sync/reference.json (nothing written): every close must pass and the guard on this read must PASS at the end.

    python docs/cad/CAD-RESYNC-1220/accept_order_check.py
"""
import json, sys
sys.path.insert(0, '.')
from tools import cad_sync as cs
reg = cs.load_registry()
ref = json.load(open('data/cad_sync/reference.json'))
P = 'data/cad_sync/pending/'
steps = [
  ('accept', 'BackerBar7075 StopBlock98A BackerFlatHSS2x4', '2026-12-20_searbacker.json'),
  ('accept', 'SearNeedle M4x14', '2026-12-20_searbacker.json'),
  ('close', '2026-12-20_searbacker.pending.json'),
  ('accept', 'BackerBar7075 StopBlock98A SearSpringSpacerA SearSpringSpacerB SearSpring', '2026-12-20_searbacker2.json'),
  ('accept', 'SearNeedle M4x14', '2026-12-20_searbacker2.json'),
  ('close', '2026-12-20_searbacker2.pending.json'),
  ('accept', 'BackerBar7075 StopBlock98A SearSpringSpacerA SearSpringSpacerB SearSpring', '2026-12-21_resync1220.json'),
  ('accept', 'SearNeedle M4x14', '2026-12-21_resync1220.json'),
  ('accept', 'LeftCam MirrorLeftCam Sear SliderBody_MidPlateV2 MirrorSliderBody_MidPlateV2 BackerFlatHSS2x4', '2026-12-21_resync1220.json'),
  ('close', '2026-12-20_slottbone.pending.json'),
  ('close', '2026-12-20_sync.pending.json'),
  ('close', '2026-12-21_sync.pending.json'),
  ('close', '2026-12-21_resync1220.pending.json'),
]
ok = True
for s in steps:
    if s[0] == 'accept':
        acc = cs.accept_parts(ref, json.load(open(P + s[2])), s[1].split(), 'sim', reg)
        print('accept', s[1], '<-', s[2], len(acc))
    else:
        l = json.load(open(P + s[1])); rec = json.load(open(l['record']))
        g = cs.guard(rec['parts'], ref, reg)
        still = sorted({f['part'] for f in g['findings'] if f['refuse']})
        print('close', s[1], g['verdict'], still); ok &= not still
g = cs.guard(json.load(open(P + '2026-12-21_resync1220.json'))['parts'], ref, reg)
print('final guard on this read:', g['verdict'], 'all closes pass:', ok)
