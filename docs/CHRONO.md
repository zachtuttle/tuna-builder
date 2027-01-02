# Chronographs

Researched and first built on 1 January 2027, with the VK63 and VK64. Shops were limiting requests that day, so the parts use details from search listings and drawn pictures.

## Movements
From Seiko's movement maker (TMI): [VK63 drawing](https://www.timemodule.com/upload/category/33/spec_sheet/VK63_SS.pdf), [VK63/67 guide](https://www.timemodule.com/upload/category/33/technical_guide/VK63_TG.pdf), [VK61/64 guide](https://www.timemodule.com/upload/category/34/technical_guide/VK64_TG.pdf).

| | 3 o'clock | 6 o'clock | 9 o'clock | 12 o'clock |
|---|---|---|---|---|
| VK63 | 24 hour | running seconds | 60 minutes | |
| VK64 | 24 hour | | 60 minutes | |
| VK67 | | running seconds | 12 hours | 60 minutes |
| VK61 | | running seconds | | 60 minutes |

All four: battery (SR936SW, about 3 years), within 20 seconds a month, 30.8 mm wide (29.1 mm from 3 to 9), 5.1 mm high, centre stopwatch hand.
VK63 drawing: small dials 7.5 mm from the centre; pushers 30 degrees either side of the crown; date at 4:30 or 6; dial feet unlike an NH's; hands also do not swap with NH hands. TMI says not to reuse chronograph hands once removed.

Not worth a build type yet:
- Seagull ST1901: hand-wound, 31.3 mm, 5.85 mm high, 51 hours. Cases, dials and hands turned up only on eBay and AliExpress.
- Seiko NE88: automatic, about $550, not on TMI's product pages, and no case kit found.
- Miyota 0S and 6S: battery chronographs with their own dials and cases.

## Parts known
- namokiMODS (already read daily): NMK955 39 mm case (18 mm strap, 29.5-31.5 mm dials, chapter ring, crystal and pushers included), Panda, Reverse Panda (VK63) and Skipper (VK64) dials, VK stopwatch hand, VK small-dial hands, VK baton sets, VK63 and VK64 movements.
- WR Accessories: Daytona-style 39 mm case sets, 29.5 mm dials, VK movements.
- Tandorio: 39 mm and 41 mm VK63 cases, 29.5 mm dials, six-hand sets. The 41 mm case takes 31.5-32 mm dials, so its dials do not swap with the 39 mm ones.

## How it works in the app
- `ST.chrono` and `MV.vk63`/`MV.vk64` carry `vk:1`. `pair()` keeps a chronograph case with a VK movement, and `hasSlot()` hides the shroud, bezel, insert and chapter ring.
- Parts carry `fx.vk`. Cases add `dmm` (smallest and largest dial) and `lug` if the listing gives it; dials add `mm`. `fit()` compares them.
- The `seconds` slot is the stopwatch hand on a chronograph. Each VK hand set has four pictures: whole, `-hm` (no stopwatch hand), `-vk64` (no small hand at 6) and `-vk64-hm`.
- `tools/chrono.py` draws the parts; `vk()` in `tools/catalog.py` lists them. `test/chrono.mjs` tests it.

## Still to do
1. Read the product pages: confirm prices, stock, strap widths and the Skipper dial's size.
2. Swap the drawings for the shops' photos, with `tools/more.py`.
3. Add more cases, dials and hands from namokiMODS, WR Accessories and Tandorio, including 41 mm cases with their own 32 mm dials.
4. Small-dial hands sold on their own, and the VK61 and VK67 if dials for them turn up.
