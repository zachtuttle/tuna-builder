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
- [x] 3. `tools/prices.py`: refresh price and stock from shops that allow it, compare shops, keep price history, currency rates
- [x] 4. Show it: shops compared, stock, total in one currency, sort by price, filter by shop, price alerts
- [x] 5. Gallery of builds: `site/gallery.json`, checked and added with `tools/gallery.py`
- [ ] 6. On hold: a public copy without shop photos unless the shop agreed. The site is for personal use, and the owner said to assume permission until it goes public
- [x] 7. Daily job script, `tools/daily.sh`, ready to schedule but not scheduled
- [x] 8. `docs/HOSTING.md`: options and costs, for the owner to choose from

## Waiting on the owner
- Where to host it
- Whether to schedule the daily price check, which is not running yet
- Before going public: written permission from shops for photos and price checks
- Whether AI search and photo fitting are worth paying for off claude.ai

## Daily price check
`tools/daily.sh` takes about a minute and uses no AI. To run it every day at 06:15, add this line with `crontab -e`:

```
15 6 * * * $HOME/projects/seiko-mod-builder/tools/daily.sh >> $HOME/.seiko-prices.log 2>&1
```

The nightly commit then carries the new prices. The claude.ai page needs a separate update. A shop that refuses is written to `tools/refused.json` and is not asked again until its line is removed.

## Later
- Automatic GMT and chronograph case families (VK63 first), once parts for them are collected
- Email or phone alerts, which need a server or the daily job
