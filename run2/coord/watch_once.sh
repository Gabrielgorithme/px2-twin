#!/bin/sh
# Token-saving watch: runs watch_all.sh and EXITS only when something actionable happens (or after MAX_H hours),
# so the coordinator, started as a background job, is woken only by real events, never by a 30-min expiry.
# Routine lines (dispatches, reworks, merge retries, load-sensitive passes) are dropped.
# Usage: sh run2/coord/watch_once.sh "<milestones>" [max_hours]
D=$(dirname "$0"); MS="$1"; MAX_H="${2:-6}"
OUT=$(mktemp); sh "$D/watch_all.sh" "$MS" > "$OUT" 2>&1 &
W=$!; WIN=$(cat /proc/$W/winpid 2>/dev/null)
DROP=" Dispatching | REWORK | MERGE_RETRY |load-sensitive, not red|pass when run alone|QUEUE.json reloaded| WINDER_RUNNER_(STALE|OK)"
t=0; lim=$((MAX_H*3600))
while [ $t -lt $lim ]; do
  if grep -a -v -E "$DROP" "$OUT" | grep -q .; then sleep 20; break; fi
  sleep 15; t=$((t+15))
done
[ -n "$WIN" ] && taskkill //T //F //PID "$WIN" >/dev/null 2>&1; kill $W 2>/dev/null
if grep -a -v -E "$DROP" "$OUT" | grep -q .; then grep -a -v -E "$DROP" "$OUT"; else echo "QUIET for ${MAX_H} h (routine lines: $(wc -l < "$OUT"))"; fi
rm -f "$OUT"
