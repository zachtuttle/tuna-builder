# Seiko mod builder

A page for planning Seiko mods of the common SKX-pattern case types, and chronographs (see `docs/CHRONO.md`). The user's own build is a tuna-style dive watch. It was called tuna-builder until 1 January 2027. The `tuna-` browser-storage keys keep the old name; never rename them, because saved choices are under them. The default build is Tuna with an NH35.

## Live page
- claude.ai artifact: https://claude.ai/artifact/AxaCY3opT8rCL1fopXW1HH (slug `50a49d65-78a8-46f8-9fbe-6a42911ddaf8`), private to the user.
- To update it, get the live version id with the claude-artifacts tools, then publish only the changed files from `site/` with that `base_version`. Files you leave out are kept. At most 256 files per call, and at most 512 files on the page in all.
- The user's saved parts and builds live in the artifact's database, not in this repo. They must keep loading: never rename catalogue ids, because saved parts point to them through `sug`. That is why tuna cases have `shroud-NN` ids.
- The page's security policy blocks remote images and fetches, so every picture must be a file in `site/parts`.

## Current work
`docs/PLAN.md` lists the steps for making this more like PCPartPicker and hosting it. Start there when asked to continue. `docs/HOSTING.md` compares hosts; the owner has not chosen one.

## Layout
- `site/store.js`: saves parts, builds and photos in the browser when the page is not on claude.ai.
- `site/index.html`: the whole app. Main pieces: `ST` (styles), `MV` (movements), `fit(p)` (does a part fit), `boxOf`/`incOf` (pieces that come with a case), `pickOf` (choosing a part), `GROUPS`/`ABOUT` (case types on the start screen and style menu), `TYP`/`MVTYP` (typical parts for each), `GM`/`GS`/`WANT` (the guide: pros, cons and fit), `watch()` and `compose()` (drawing; change both together).
- `site/parts/catalog.json`: one line per part. `fx` holds fit facts; `fx.inc` is what comes in the box and `fx.box` names its pictures. Written by `tools/catalog.py`, so edit that, not the JSON.
- `site/parts/prices.json`: latest price, stock, price history, offers in other shops and exchange rates. Written by `tools/prices.py`, which asks only the shops in `tools/shops.json`. `tools/daily.sh` runs it and `tools/sources.py` every night at 00:30.
- `site/sources.json`: other shops found by `tools/sources.py`. Adding one to `tools/shops.json` is the owner's decision.
- `tools/serve.py` and `tools/systemd/`: the copy on the home server, open to the internet for now (see `docs/PLAN.md`). Only `site/` is served, so put nothing private there. It serves `site/` from this folder, so run the tests before leaving an edit in place.
- `site/gallery.json`: example builds. Check or add with `tools/gallery.py`.
- `tools/`: run from inside that folder with `../.venv/bin/python`.
  - `box.py` draws the included bezels, inserts and chapter rings; `extra.py [kit|dial|hand|strap]` draws cases and added parts, into `lay/`.
  - `hands.py` and `extra.py hand` also draw each set without its seconds hand (`hands-NN-hm`), used when a single seconds hand is chosen. `single.py` cuts 25-43 from Tokeilab's photos in `tk/`, `ct.py` cuts 44-62 from Crystaltimes' photos in `ct/`, and `seconds.py` draws 1-24 (all are `seconds-NN`, slot `seconds`, shown under the Hands tab). `gmt.py` cuts the NH34's GMT hands (`gmt-NN`, slot `gmt`, offered only on NH34 builds).
  - `more.py` cuts dials and hands for shops added later (Nomods, photos in `nm/`). Open dials are laid over the NH70's own photo.
  - `chrono.py` draws the chronograph parts.
  - `catalog.py` rebuilds the catalogue and copies layers into `site/parts`. Shop thumbnails live in `tools/thumb` and are packed into one `thumbs-<slot>.webp` sheet per part type, to stay under that file limit. It can be run again safely.
  - `draw.py` has the shared drawing code. Don't run it whole: its list has old values for shroud-08, 14 and 15.
  - `photo.py` is how the first photo layers were cut. `reference/first_catalog.py` made the first 120 rows and can't be rerun, because the raw shop data isn't kept.
  - Layers in git were drawn on a Mac. Redrawing inserts on Linux uses a different font, so compare before committing.

## Testing
- `./setup.sh` once, then `test/run.sh`. It runs the headless-Chrome tests at once; `share.mjs` covers the page away from claude.ai, and `prices.mjs` covers prices, alerts and examples with made-up data, and `chrono.mjs` covers chronographs. Read the logs and screenshots in `test/shots` too: the script only catches errors and timeouts.
- Web search and saving are faked in the tests.

## This repo is public
- It is also committed and pushed every night with `git add -A`, so anything left in this folder goes public. Never put names, emails, addresses, tokens, order details or the user's own uploaded photos here.
- Commits must use the GitHub no-reply address. It is set in this clone's own git config; set it again in any new clone.

## Rules of thumb
- Shops limit bursts, not slow readers. On 1 January 2027 several answered 429 to whole-catalogue reads, then answered normally to one slow, honestly named request for `/products/<handle>.js`. So read only our own listings, several seconds apart, and obey `Retry-After`. Stop at a 401, 403 or robot check, and never disguise the client or route around a block. Shops that do allow it: tokeilab.com, usa.crystaltimes.net, www.seikomods.com, wraccessories.com (its terms bar reusing content, so no photos), theyobokies.com, ajuicet.com, lcbistore.com, parts.meridiano.fr. Long Island Watch's terms bar reusing its photos. Check lug width (22 mm), dial (28.5 mm), insert (38 mm) and NH35 support before adding a part. Record only what the listing or its photos show, and say where the price came from.
- Currencies differ: DLW is SGD, Watch&Style is PHP, the rest are USD. A Shopify feed never says its currency, and namokiMODS and Weezmods are really in SGD, so `ask` in `tools/shops.json` requests USD and the script checks each shop's page before using it. Prices come from `tools/prices.py`.
- Say "to try" while browsing parts. Only the finished build's list is called "Parts to buy".
- Tell the user an artifact was "updated", not "published".
