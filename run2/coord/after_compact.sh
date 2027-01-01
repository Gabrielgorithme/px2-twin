#!/usr/bin/env bash
# SessionStart hook, matcher "compact" (Gabriel OK 2027-01-01): after a compaction the coordinator's chat gets its rules
# and the run's state again. Registered in C:\PX2work\.claude\settings.local.json. Prints only; fails open.
PATH=/usr/bin:/bin:$PATH
ST=${PX2_STATE:-/c/PX2work/run2_state}
[[ -f $ST/AFTER_COMPACT.md ]] && cat "$ST/AFTER_COMPACT.md"
echo
echo "State of the run now:"
timeout 20 python -I C:/PX2work/main/run2/coord/coord.py state 2>/dev/null | head -c 3000
exit 0
