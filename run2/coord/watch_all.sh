#!/bin/sh
# One coordinator watch instead of three. Prefixes: RUN (run_watch events), LOG (run log signs), SW (SolidWorks).
# Usage: sh run2/coord/watch_all.sh ["<milestones>"]   (normally through watch_once.sh)
PY=C:/Users/gabri/.venvs/px2-twin/Scripts/python.exe
D=$(dirname "$0"); MS="$1"; S=/c/PX2work/run2_state
( $PY -I "$D/run_watch.py" --milestone "$MS" 2>&1 \
    | grep --line-buffered -v -E " (STATE|IDLE_WORKER|SW_CRASH|SW_OK|WINDER_AWAY)( |$)" \
    | sed -u 's/^/RUN /' ) &
( L=$S/$(grep -o '"log": *"[^"]*"' $S/live.json 2>/dev/null | sed 's/.*"\([^"]*\)"$/\1/'); [ -f "$L" ] || L=$S/run3.log
  n=$(tr -d '\0' < $L | wc -l)
  while true; do m=$(tr -d '\0' < $L | wc -l)
    if [ "$m" -gt "$n" ]; then tr -d '\0' < $L | sed -n "$((n+1)),${m}p" \
      | grep -a -i -E "pass when run alone|memory|Traceback|error|merged into main|merged together|suite fails|merge.*fail|workers now|timeout extended|hung|Dispatching|MAIN IS RED|main is green|QUESTION_ANSWERED" \
      | cut -c1-220 | sed 's/^/LOG /'; n=$m; fi; sleep 30; done ) &
# The tunnel to Winder's SolidWorks (README "SolidWorks on Winder"): without it the read tasks take this PC's CAD lane,
# silently (12-22). Said once per outage: the marker file outlives this watch, which restarts at every wake.
( miss=0; M=$S/coord_watch/tunnel_down.said; while true; do
    if netstat -ano | grep -q "127.0.0.1:8793 .*LISTENING"; then miss=0; rm -f "$M"; else miss=$((miss+1)); fi
    if [ "$miss" -ge 2 ] && [ ! -f "$M" ]; then date > "$M"
      echo "SW $(date +%H:%M) TUNNEL_DOWN nothing listens on 127.0.0.1:8793: reopen it (README, SolidWorks on Winder)"; fi
    sleep 60; done ) &
# Windows that hold agents up in Fusion or SolidWorks (Gabriel 2027-01-01): harmless ones are closed, the rest is said once.
( $PY -I "$D/blocked.py" --watch Fusion360.exe SLDWORKS.exe 2>&1 ) &
if [ -f "$D/sw_watchdog.py" ]; then
  # The SolidWorks watchdog restarts a hard-crashed SolidWorks itself (Gabriel 12-14) and logs what it did; follow its
  # log. After SW_RESTARTED: relay the new line of run2_state/sw_restarts.md to Gabriel and message the holder task.
  ( W=$S/sw_watchdog.log; touch "$W"; n=$(wc -l < "$W")
    while true; do m=$(wc -l < "$W")
      if [ "$m" -gt "$n" ]; then sed -n "$((n+1)),${m}p" "$W" \
        | grep -a -E "SW_RESTARTED|SW_RESTART_FAILED|SW_DIALOG|SW_HUNG_NOT_TOUCHED|SW_MULTI" | cut -c1-220 | sed 's/^/SW /'
      fi; [ "$m" -lt "$n" ] && m=0; n=$m; sleep 30; done ) &
else
  # No watchdog in this checkout: the old hang/gone loop.
  ( bad=0; while true; do
      r=$(powershell -NoProfile -Command "\$p=Get-Process SLDWORKS -ErrorAction SilentlyContinue; if(\$p){\$p[0].Responding}else{'none'}" | tr -d '\r')
      if [ "$r" = "False" ]; then bad=$((bad+1)); else bad=0; fi
      [ "$bad" = "20" ] && echo "SW $(date +%H:%M) SW_HUNG not responding for about 10 min"
      [ "$r" = "none" ] && echo "SW $(date +%H:%M) SW_GONE no SolidWorks process" && sleep 600
      sleep 30; done ) &
fi
wait
