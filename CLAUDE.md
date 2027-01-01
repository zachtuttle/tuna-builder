# Tuna mod builder

The user is building a custom Seiko tuna-style dive watch. The default build is Tuna with an NH35.

## Live page
- claude.ai artifact: https://claude.ai/artifact/AxaCY3opT8rCL1fopXW1HH (slug `50a49d65-78a8-46f8-9fbe-6a42911ddaf8`), private to the user.
- To update it, get the live version id with the claude-artifacts tools, then publish only the changed files from `site/` with that `base_version`. Files you leave out are kept. At most 256 files per call.
- The user's saved parts and builds live in the artifact's database, not in this repo. They must keep loading: never rename catalogue ids, because saved parts point to them through `sug`. That is why tuna cases have `shroud-NN` ids.
- The page's security policy blocks remote images and fetches, so every picture must be a file in `site/parts`.

## Layout
- `site/index.html`: the whole app. Main pieces: `ST` (styles), `MV` (movements), `fit(p)` (does a part fit), `boxOf`/`incOf` (pieces that come with a case), `pickOf` (choosing a part), `watch()` and `compose()` (drawing; change both together).
- `site/parts/catalog.json`: one line per part. `fx` holds fit facts; `fx.inc` is what comes in the box and `fx.box` names its pictures. Written by `tools/catalog.py`, so edit that, not the JSON.
- `tools/`: run from inside that folder with `../.venv/bin/python`.
  - `box.py` draws the included bezels, inserts and chapter rings; `extra.py [kit|dial|hand|strap]` draws cases and added parts, into `lay/`.
  - `catalog.py` rebuilds the catalogue and thumbnails and copies layers into `site/parts`. It can be run again safely.
  - `draw.py` has the shared drawing code. Don't run it whole: its list has old values for shroud-08, 14 and 15.
  - `photo.py` is how the first photo layers were cut. `reference/first_catalog.py` made the first 120 rows and can't be rerun, because the raw shop data isn't kept.
  - Layers in git were drawn on a Mac. Redrawing inserts on Linux uses a different font, so compare before committing.

## Testing
- `./setup.sh` once, then `test/run.sh`. It runs three headless-Chrome tests at once. Read the logs and screenshots in `test/shots` too: the script only catches errors and timeouts.
- Web search and saving are faked in the tests.

## This repo is public
- It is also committed and pushed every night with `git add -A`, so anything left in this folder goes public. Never put names, emails, addresses, tokens, order details or the user's own uploaded photos here.
- Commits must use the GitHub no-reply address. It is set in this clone's own git config; set it again in any new clone.

## Rules of thumb
- Shopify shops: `/products.json?limit=250&page=N` and `/products/<handle>.js` work. Check lug width (22 mm), dial (28.5 mm), insert (38 mm) and NH35 support before adding a part. Record only what the listing or its photos show, and say where the price came from.
- Currencies differ: DLW is SGD, Watch&Style is PHP, the rest are USD. Prices and stock were last checked 1 January 2027.
- Tell the user an artifact was "updated", not "published".
