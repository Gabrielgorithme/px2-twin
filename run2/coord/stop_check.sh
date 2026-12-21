#!/usr/bin/env bash
# Coordinator Stop hook (Gabriel OK 12-19, after a parked card waited 45 min because the watch was not restarted):
# refuse to let the coordinator go idle while the run is live and its event watch (watch_once.sh) is not running.
# Registered in .claude/settings.json (sessions opened in the repo) and in C:\PX2work\.claude\settings.local.json
# (the coordinator, which opens in C:\PX2work). Fails open: any error -> exit 0 (allow the stop).
# Who it applies to: a session in C:\PX2work or below (not wt2 or wt_coord: workers, helpers) whose transcript shows it
# has started watch_once.sh at least once. So only a coordinator is held to it; the asker, audits and other helper
# sessions opened in C:\PX2work never are.
# Bash builtins only, except stat, one grep and one tasklist (process launches are slow on this machine).
PATH=/usr/bin:/bin:$PATH
MK=${PX2_COORD_WATCH:-/c/PX2work/run2_state/coord_watch}
main() {
  local in="" cwd c tp now upd wpid rest
  IFS= read -r -d '' -t 2 in || true
  # 1. never loop: a block already happened this stop cycle
  [[ $in =~ \"stop_hook_active\"[[:space:]]*:[[:space:]]*true ]] && return 0
  # 2. the coordinator's folder only
  [[ $in =~ \"cwd\"[[:space:]]*:[[:space:]]*\"([^\"]*)\" ]] || return 0
  cwd=${BASH_REMATCH[1]}
  c=${cwd//\\\\//}; c=${c//\\//}; c=${c,,}
  while [[ $c == */ ]]; do c=${c%/}; done
  case "$c" in
    c:/px2work/wt2|c:/px2work/wt2/*|c:/px2work/wt_coord|c:/px2work/wt_coord/*) return 0 ;;
    /c/px2work/wt2|/c/px2work/wt2/*|/c/px2work/wt_coord|/c/px2work/wt_coord/*) return 0 ;;
    c:/px2work|c:/px2work/*|/c/px2work|/c/px2work/*) ;;
    *) return 0 ;;
  esac
  # 3. run live? live.json says live and was written in the last 10 min
  [[ -f /c/PX2work/run2_state/live.json ]] || return 0
  grep -q '"live": *true' /c/PX2work/run2_state/live.json 2>/dev/null || return 0
  upd=$(stat -c %Y /c/PX2work/run2_state/live.json 2>/dev/null) || return 0
  [[ $upd =~ ^[0-9]+$ ]] || return 0
  printf -v now '%(%s)T' -1
  (( now - upd <= 600 )) || return 0
  # 4. a coordinator? its transcript has a Bash call that started watch_once.sh
  #    (the verdict is cached per session once it is "coordinator", so a long transcript is scanned only until then)
  local sid=""
  [[ $in =~ \"session_id\"[[:space:]]*:[[:space:]]*\"([A-Za-z0-9_-]+)\" ]] && sid=${BASH_REMATCH[1]}
  if [[ -z $sid || ! -f $MK/coord.$sid ]]; then
    [[ $in =~ \"transcript_path\"[[:space:]]*:[[:space:]]*\"([^\"]*)\" ]] || return 0
    tp=${BASH_REMATCH[1]}; tp=${tp//\\\\//}
    [[ -f $tp ]] || return 0
    grep -q -m1 -E '"command":"[^"]*sh [^"]*watch_once\.sh' "$tp" 2>/dev/null || return 0
    [[ -n $sid ]] && mkdir -p "$MK" && : > "$MK/coord.$sid"
  fi
  # 5. watch alive? any marker whose Windows PID is a running bash/sh; one tasklist
  local pids=() f tl
  for f in "$MK"/watch.*.pid; do
    [[ -f $f ]] || continue
    read -r wpid rest < "$f"
    [[ $wpid =~ ^[0-9]+$ ]] && pids+=("$wpid")
  done
  if (( ${#pids[@]} )); then
    tl=$(MSYS2_ARG_CONV_EXCL='*' timeout 4 /c/Windows/System32/tasklist.exe /NH /FO CSV 2>/dev/null) || return 0
    tl=${tl,,}
    for wpid in "${pids[@]}"; do
      [[ $tl =~ \"(bash|sh)\.exe\",\"$wpid\" ]] && return 0
    done
  fi
  printf '%s\n' '{"decision":"block","reason":"The run is live and your event watch is not running. Start it as a background Bash job (run_in_background): sh C:/PX2work/main/run2/coord/watch_once.sh -- then finish."}'
  return 0
}
main 2>/dev/null
exit 0
