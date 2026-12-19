# TWIN-FE-CACHE

The server's 10 s memo of the FE field-file signature ignored which fields folder it had read, so after a switch of `FE_FIELDS_DIR` the `/api/fe_fields/scale` (and `/api/fe_fields`) caches could serve answers built from the old folder; the signature now starts with the resolved fields and meshes folders and the memo is re-read at once when they change, so both caches are keyed on the folder.

## Decisions
- Folder-keyed memo (kept the 10 s re-read for speed) rather than dropping the memo or clearing the caches on a switch: the folder pair is part of the signature tuple, so `_FE_SCALE_CACHE` and `_FE_LIST_CACHE` keys change with it and no separate invalidation hook is needed. `_FE_SIG` keeps its two-slot `[time, signature]` form, which `tests/test_twin_api.py` resets and ages. The caches in `px2_twin/twin/fe_fields.py` (`fields_signature`, the superposition and moving-load caches) already key on the folder or resolved file paths: checked, no change.
