#!/bin/bash
# Runs the browser tests at once. Logs and screenshots go to test/shots.
cd "$(dirname "$0")" || exit 1; mkdir -p shots; fail=0
names="regression cases box-contents start seconds share prices chrono"; pids=""
for n in $names; do node $n.mjs > shots/$n.log 2>&1 & pids="$pids $!"; done
set -- $names
for p in $pids; do
  if ! wait "$p" || grep -qE 'ERR|EXC|TIMEOUT' "shots/$1.log" || [ ! -s "shots/$1.log" ]; then echo "FAIL $1 (test/shots/$1.log)"; fail=1; else echo "ok   $1"; fi
  shift
done
grep -h 'missing files' shots/regression.log; exit $fail
