# Seiko mod builder

A page for planning a Seiko mod: start from a common case type or a movement, compare the choices in a guide, then pick a bezel, insert, chapter ring, dial, hands and strap, see them together, and track price and fit.

- `site/` is the page: `index.html`, plus `parts/` with the catalogue, preview layers and shop photos.
- `tools/` holds the scripts that draw the layers and build the catalogue, with the shop photos they use.
- `test/` holds the browser tests.

To set up, run `./setup.sh`. To test, run `test/run.sh`.

To look at the page, run `python3 -m http.server -d site 8080`. Saved parts and Claude's web search only work in the claude.ai artifact.
