#!/bin/sh
# One coordinator watch instead of three (each Monitor lasts at most 30 min, so fewer watches = fewer re-arms).
# Prefixes: RUN (run_watch events), LOG (run3.log signs), SW (SolidWorks hang). Usage: sh run2/coord/watch_all.sh "<milestones>"
PY=C:/Users/gabri/.venvs/px2-twin/Scripts/python.exe
MS="$1"
( $PY -I C:/PX2work/main/run2/coord/run_watch.py --milestone "$MS" 2>&1 \
    | grep --line-buffered -v -E " (STATE|IDLE_WORKER|SW_CRASH|SW_OK|DASHBOARD_DOWN|WINDER_AWAY)( |$)" \
    | sed -u 's/^/RUN /' ) &
( L=/c/PX2work/run2_state/run3.log; n=$(tr -d '\0' < $L | wc -l)
  while true; do m=$(tr -d '\0' < $L | wc -l)
    if [ "$m" -gt "$n" ]; then tr -d '\0' < $L | sed -n "$((n+1)),${m}p" \
      | grep -a -i -E "pass when run alone|memory|Traceback|error|merged into main|merged together|suite fails|merge.*fail|workers now|timeout extended|hung|Dispatching|MAIN IS RED|main is green" \
      | cut -c1-220 | sed 's/^/LOG /'; n=$m; fi; sleep 30; done ) &
( bad=0; while true; do
    r=$(powershell -NoProfile -Command "\$p=Get-Process SLDWORKS -ErrorAction SilentlyContinue; if(\$p){\$p[0].Responding}else{'none'}" | tr -d '\r')
    if [ "$r" = "False" ]; then bad=$((bad+1)); else bad=0; fi
    [ "$bad" = "20" ] && echo "SW $(date +%H:%M) SW_HUNG not responding for about 10 min"
    [ "$r" = "none" ] && echo "SW $(date +%H:%M) SW_GONE no SolidWorks process" && sleep 600
    sleep 30; done ) &
wait
