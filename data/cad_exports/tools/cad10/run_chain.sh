#!/usr/bin/env bash
# Runs the CAD-10 chain in the current (empty) folder. Usage: run_chain.sh <tools/cad10 folder> <python>
set -e
T="$1"; PY="$2"; export PYTHONPATH="$T"
for s in runsims analyse envelope posemargin main knobslot carriers anchors anchors2 search165 roomy165 fulldraw pocket limbw contact passes figure; do
  echo "== $s"; "$PY" "$T/$s.py" > "$s.log" 2>&1 || { echo "FAILED $s"; tail -5 "$s.log"; exit 1; }
done
"$PY" "$T/build_snapshot.py" . snap.json
