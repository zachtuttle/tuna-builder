#!/bin/bash
# Daily update: prices and stock, then a search for new shops. tools/systemd/ has the timer that runs it.
# It changes only site/parts/prices.json, site/sources.json and tools/refused.json.
cd "$(dirname "$0")" || exit 1
exec 9>"${XDG_RUNTIME_DIR:-/tmp}/seiko-daily.lock"; flock -n 9 || { echo "Already running"; exit 0; }
bad=0
echo "Prices"; ../.venv/bin/python prices.py 2>/dev/null || { bad=1; echo "Some shops could not be read. Their old prices stay."; }
echo "New shops"; ../.venv/bin/python sources.py || bad=1
python3 -c "import json;assert json.load(open('../site/parts/prices.json'))['parts'];json.load(open('../site/sources.json'))" || { echo "A data file is damaged"; exit 1; }
exit $bad
