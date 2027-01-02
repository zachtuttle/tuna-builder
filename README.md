# Seiko mod builder

Plan a custom Seiko watch before you buy anything. Pick a case, bezel, dial, hands and the rest, see them layered together as one watch, and keep track of price and fit.

It covers the common case types that share SKX007-pattern parts:

- **Most common:** SKX007, Sub, Tuna
- **Other dive cases:** Samurai, Seamaster, 62MAS
- **Sold with their own bezel:** Fifty-Eight, MM300

You can build around an NH35 (date), NH36 (day and date), NH34 (GMT) or NH70 (skeleton) movement.

There is also a Chronograph case type, built around the battery-powered VK63 (three small dials) or VK64 (two). Its parts don't swap with the others. The pictures for it are drawings for now, and prices still need confirming with the shops.

## Open it

The page runs on claude.ai or as plain files on any web server. To run it on your own computer:

```
python3 -m http.server -d site 8080
```

Then open http://localhost:8080. Your parts and builds are saved in that browser, and **Save a backup** makes a file you can load on another device. Claude's shop search and photo fitting only work on claude.ai.

## Use it

1. **Start a build.** Choose **Start a new build**, then pick a case type or a movement first. **Start with these parts** gives you the watch in the picture. **Start empty** lets you choose everything yourself.
2. **Not sure what to pick?** **Compare movements and cases** lists pros, cons and fit for each one, with a checklist to read before you buy.
3. **Swap parts.** Choose a part type, such as Dial or Bezel. Select a picture under "to try" to see it on the watch, then **Add** to keep it. **Previous** and **Next** flip through the parts you have added.
4. **Choose hands.** Under Hands, **Full set** applies all the hands in a set. **Seconds hand only** replaces just that one. You still buy both, and the set's own seconds hand is left over. NH34 builds also get **GMT hand only**, for the fourth hand.
5. **Check the fit.** Parts that don't fit your case and movement are hidden, and the page says why. Tick **Show parts that don't fit** to see them anyway.
6. **Add your own parts.** Copy a product photo and paste it into the page, drop in a file, or use **Choose photo**. Then trim and line it up.
7. **Check the cost.** **Parts to buy for this build** lists every part with its price, stock and shop link, and the same part in other shops where known. Choose the currency for the total. To watch a price, select a saved part and fill in **Alert me when it costs this much or less**; the page checks it each time you open it.
8. **Save it.** Name the build and choose **Save build**, so you can compare whole watches.

9. **Share it.** **Share build** gives a link that holds the whole build, or a code if the page is on claude.ai. **Copy parts list** makes a table to paste into Reddit or a forum.

## Good to know

- Prices and stock were checked on 1 January 2027, except for the single seconds hands from namokiMODS and Watch&Style, whose details come from search listings. Check the shop before you buy.
- The Tokeilab and Crystaltimes hands are cut from real photos. Tokeilab's pages don't say which movements its single hands fit, so ask before you buy.
- Many other previews are drawn to match shop photos or listings, so the real part may look a little different.
- Fit notes are a guide. Confirm them against the listing for the exact part.
- This is a hobby project with no connection to Seiko or the shops it links to.

## Work on the code

- `site/` is the page: `index.html`, plus `parts/` with the catalogue, preview layers and shop photos.
- `tools/` has the scripts that draw the layers and build the catalogue.
- `test/` has the browser tests.

Run `./setup.sh` once, then `test/run.sh` to test. `CLAUDE.md` has more detail on how the code fits together.
