# Plan: a PCPartPicker for Seiko modders

For people who build their own watch and buy parts from several shops. Seiko-style mods only. Nothing is built to order.
No hosting choice is made yet, so every feature must work as plain files on any host, and on the claude.ai page.

## How to pick this up again
1. Read this file and `CLAUDE.md`, then run `git log --oneline -5` and `test/run.sh`.
2. Do the first step below that is not ticked. Each step ends with passing tests, one commit and a push, and its box ticked in the same commit.
3. A half-done step shows up in `git status`. Finish it or undo it before starting another.

## Steps
- [x] 1. Save parts, builds and photos in the browser when the page is not on claude.ai, with a backup file to download and load
- [x] 2. Share a build: a link or code that holds the whole build, and a parts list to paste in a forum
- [ ] 3. `tools/prices.py`: refresh price and stock from shops that allow it, compare shops, keep price history, currency rates
- [ ] 4. Show it: shops compared, stock, total in one currency, sort by price, filter by shop, price alerts
- [ ] 5. Gallery of builds: `site/gallery.json`, checked and added with `tools/gallery.py`
- [ ] 6. Public copy without shop photos unless the shop agreed: `tools/public.py` and `tools/photo-rights.json`
- [ ] 7. Daily job script, `tools/daily.sh`, ready to schedule but not scheduled
- [x] 8. `docs/HOSTING.md`: options and costs, for the owner to choose from

## Waiting on the owner
- Where to host it
- Permission from shops to show their photos
- Whether AI search and photo fitting are worth paying for off claude.ai

## Later
- Automatic GMT and chronograph case families (VK63 first), once parts for them are collected
- Email or phone alerts, which need a server or the daily job
