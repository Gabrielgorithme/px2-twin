# PX2: rules for every agent (Claude, Gemini or any other)

The rules for this repository are in `CLAUDE.md`, next to this file. **Read `CLAUDE.md` in full before you start,
and follow it.** It applies to you whatever model you are. This file only points to it, so it can't go stale again
(a copy made on 12-02 did).

Then read your task's spec and acceptance in `run2/QUEUE.json`, the files they name, and `run2/DESIGN_LOCK.md`
sections 0 and 6 (section 6 is `run2/lock/6_solidworks.md`; the lock's index names the other section files).

Three rules that must never be missed, even before you read further:
- Touch nothing outside `C:\PX2work` and `C:\Users\gabri\OneDrive\PX2`. Never push, post or publish.
- Never delete anything with a recursive command. Superseded files go to `_archive/`. Never build a delete command
  from text with Windows backslashes (on 12-05, a `\f` in a path became a form-feed and wiped a whole folder).
- Never commit credentials, tokens, personal data or anything from outside PX2.
