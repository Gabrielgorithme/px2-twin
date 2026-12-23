#!/bin/sh
# The coordinator's watch (Gabriel 12-16, tokens: no 30-min Monitors). Runs watch_all.sh and EXITS only when something
# actionable happens, or after MAX_M minutes quiet with one status line, so the coordinator, which starts it as a
# background Bash job, is woken only by real events. Routine lines (dispatches, reworks, merge retries,
# load-sensitive passes) are dropped.
# Usage: sh C:/PX2work/main/run2/coord/watch_once.sh [milestones] [max_minutes]
#   milestones: optional "ID,ID,..." for one MILESTONE line when all are done; "" or nothing = none.
#   max_minutes: default 55 (a light status line when quiet).
D=$(dirname "$0"); MS="$1"; MAX_M="${2:-55}"
# Alive marker for the coordinator Stop hook (stop_check.sh next to this file): Windows PID + start time, removed on
# exit. One marker per watch (watch.<winpid>.pid), so one watch exiting never hides another.
MK=/c/PX2work/run2_state/coord_watch; mkdir -p "$MK"
MYW=$(cat /proc/$$/winpid 2>/dev/null); PIDF=$MK/watch.$MYW.pid
echo "$MYW $(date '+%Y-%m-%d %H:%M:%S')" > "$PIDF"
trap 'rm -f "$PIDF"' EXIT
OUT=$(mktemp); sh "$D/watch_all.sh" "$MS" > "$OUT" 2>&1 &
W=$!; WIN=$(cat /proc/$W/winpid 2>/dev/null)
# A stopped job must not leave run_watch.py behind: kill the whole watch tree on TERM/INT/HUP too.
trap '[ -n "$WIN" ] && taskkill //T //F //PID "$WIN" >/dev/null 2>&1; rm -f "$OUT" "$PIDF"; exit 0' TERM INT HUP
DROP=" Dispatching | REWORK | MERGE_RETRY |load-sensitive, not red|pass when run alone|QUEUE.json reloaded| WINDER_RUNNER_(STALE|OK)|merged together, one test run|waits for the next train|tested again without it|timeout extended: "
# WATCH_DROP: extra signs to drop this time (a regex), e.g. HELD_IDLE while a hold is on purpose (12-23: woke every minute).
[ -n "$WATCH_DROP" ] && DROP="$DROP|$WATCH_DROP"
t=0; lim=$((MAX_M*60))
while [ $t -lt $lim ]; do
  if grep -a -v -E "$DROP" "$OUT" | grep -q .; then sleep 20; break; fi
  sleep 15; t=$((t+15))
done
[ -n "$WIN" ] && taskkill //T //F //PID "$WIN" >/dev/null 2>&1; kill $W 2>/dev/null
if grep -a -v -E "$DROP" "$OUT" | grep -q .; then grep -a -v -E "$DROP" "$OUT" | cut -c1-300 | head -40; else echo "QUIET ${MAX_M} min ($(wc -l < "$OUT") routine lines) | $(C:/Users/gabri/.venvs/px2-twin/Scripts/python.exe -X utf8 -I "$D/status_line.py" 2>&1 | head -1)"; fi
echo "(restart: sh C:/PX2work/main/run2/coord/watch_once.sh, run_in_background)"
rm -f "$OUT"
