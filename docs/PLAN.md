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
- Where to host it if it goes public. For now it is private, on the home server
- Which shops in `site/sources.json` to add to `tools/shops.json`, and whether to scan the ones whose terms limit it
- Before going public: written permission from shops for photos and price checks
- Whether AI search and photo fitting are worth paying for off claude.ai

## Running at home
The site runs on the owner's home server. Since 1 January 2027 it is open to anyone with the address, through Tailscale Funnel, until the owner closes it. Three user units in `tools/systemd/` do it. To set it up on another machine, copy them to `~/.config/systemd/user/`, then:

```
systemctl --user daemon-reload
systemctl --user enable --now seiko-web.service seiko-daily.timer
tailscale serve --bg --https=8443 http://127.0.0.1:8780
```

That address works only inside the owner's Tailscale network. To open it to everyone, and to close it again:

```
tailscale funnel --bg --https=8443 http://127.0.0.1:8780
tailscale serve --bg --https=8443 http://127.0.0.1:8780
```

The second command makes it private again. `tailscale serve status` shows which it is: "Funnel on" or "tailnet only". Port 443 on the same server belongs to another project, so always name port 8443. While it is open, responses ask search engines not to list it.

### Letting chosen people in
Tailscale can share this one machine with someone outside the network. They need a free Tailscale account.

1. First limit what shared people can reach. A rule with `"src": ["*"]` includes them, so they would get every port on the server, not only this site. In the admin console under Access controls, change that `"*"` source to `["autogroup:member", "autogroup:tagged"]`, leave the rest of the rule alone, and add:
   `{"src": ["autogroup:shared"], "dst": ["<server's Tailscale IP>"], "ip": ["tcp:8443"]}` under `grants`.
2. Under Machines, open the server's menu, choose Share, and send each person an invite by email or link. Revoke it in the same place.
3. They open the site by its full `ts.net` address with `:8443`.

Each visitor's parts and builds stay in their own browser.

- `seiko-web.service` serves `site/` straight from this folder, so a saved edit is live at once.
- `seiko-daily.timer` runs `tools/daily.sh` at 00:30, before the 01:30 commit. Read its log with `journalctl --user -u seiko-daily`.
- Prices take about 15 minutes, because each shop gets one request every few seconds. No AI is used.
- New shops: one Claude web search a day, on the owner's plan, suggests names. The script then checks each one's robots.txt, terms and product list, and writes `site/sources.json`. A person decides what goes into `tools/shops.json`.
- The claude.ai page does not get these daily updates by itself.

## Later
- Automatic GMT case family, once parts for it are collected
- Chronographs: see `docs/CHRONO.md`
- Email or phone alerts, which need a server or the daily job
