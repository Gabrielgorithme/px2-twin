"""The twin's default build, in one light module (no numpy) so the API can name it without importing the service.

TWIN-FIX3 (Gabriel 12-10, DESIGN_LOCK 1): the twin opens on ``p2_sized``, the BCY-sized strings (EA 222.5 kN, real
string masses, centreline cam offsets), instead of ``p2_pick`` with its 300 kN placeholder cord. ``p2_pick`` stays
selectable as the comparison row.
"""

DEFAULT_BUILD = "p2_sized"
