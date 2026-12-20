#!/bin/sh
# Token-saving watch: runs watch_all.sh and EXITS only when something actionable happens (or after MAX_M minutes),
# so the coordinator, started as a background job, is woken only by real events, never by a 30-min expiry.
# Routine lines (dispatches, reworks, merge retries, load-sensitive passes) are dropped.
# Usage: sh run2/coord/watch_once.sh "<milestones>" [max_minutes]  (default 55: a light status line when quiet)
D=$(dirname "$0"); MS="$1"; MAX_M="${2:-55}"
# Alive marker for the coordinator Stop hook (scratch/watch/stop_check.sh): Windows PID + start time, removed on exit.
# One marker per watch (watch.<winpid>.pid), so one watch exiting never hides another; last_ids.txt keeps the milestone
# list for the hook's restart hint.
MYW=$(cat /proc/$$/winpid 2>/dev/null); PIDF=/c/PX2work/scratch/watch/watch.$MYW.pid
echo "$MYW $(date '+%Y-%m-%d %H:%M:%S')" > "$PIDF"; [ -n "$MS" ] && printf '%s\n' "$MS" > /c/PX2work/scratch/watch/last_ids.txt
trap 'rm -f "$PIDF"' EXIT
OUT=$(mktemp); sh "$D/watch_all.sh" "$MS" > "$OUT" 2>&1 &
W=$!; WIN=$(cat /proc/$W/winpid 2>/dev/null)
# A stopped job must not leave run_watch.py behind: kill the whole watch tree on TERM/INT/HUP too.
trap '[ -n "$WIN" ] && taskkill //T //F //PID "$WIN" >/dev/null 2>&1; rm -f "$OUT" "$PIDF"; exit 0' TERM INT HUP
DROP=" Dispatching | REWORK | MERGE_RETRY |load-sensitive, not red|pass when run alone|QUEUE.json reloaded| WINDER_RUNNER_(STALE|OK)|merged together, one test run|waits for the next train|tested again without it|timeout extended: "
t=0; lim=$((MAX_M*60))
while [ $t -lt $lim ]; do
  if grep -a -v -E "$DROP" "$OUT" | grep -q .; then sleep 20; break; fi
  sleep 15; t=$((t+15))
done
[ -n "$WIN" ] && taskkill //T //F //PID "$WIN" >/dev/null 2>&1; kill $W 2>/dev/null
if grep -a -v -E "$DROP" "$OUT" | grep -q .; then grep -a -v -E "$DROP" "$OUT"; else echo "QUIET ${MAX_M} min ($(wc -l < "$OUT") routine lines) | $(C:/Users/gabri/.venvs/px2-twin/Scripts/python.exe -X utf8 -I "$D/status_line.py" 2>&1 | head -1)"; fi
rm -f "$OUT"
