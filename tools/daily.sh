#!/bin/bash
# Daily price refresh. It is not scheduled; docs/PLAN.md has the cron line.
# It only changes site/parts/prices.json (and tools/refused.json when a shop says no). Set AFTER to a command that copies site/ to a host.
cd "$(dirname "$0")" || exit 1
exec 9>/tmp/seiko-prices.lock; flock -n 9 || { echo "Already running"; exit 0; }
echo "== $(date -Is)"
../.venv/bin/python prices.py 2>/dev/null; bad=$?
../.venv/bin/python -c "import json;j=json.load(open('../site/parts/prices.json'));assert j['parts'] and j['rates']" || { echo "prices.json is damaged, so nothing was sent"; exit 1; }
[ -z "$AFTER" ] || (cd .. && bash -c "$AFTER") || bad=1
exit $bad
