# Adding chronographs

Researched on 1 January 2027. Nothing here is built yet. Shops were limiting requests that day, so shop facts come from search listings and must be read from the product pages before any part is added.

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

## Parts to collect
- namokiMODS (already read daily): NMK955 39 mm case (18 mm strap, 29.5-31.5 mm dials, chapter ring, crystal and pushers included), Panda, Reverse Panda (VK63) and Skipper (VK64) dials, VK stopwatch hand, VK small-dial hands, VK baton sets, VK63 and VK64 movements.
- WR Accessories: Daytona-style 39 mm case sets, 29.5 mm dials, VK movements.
- Tandorio: 39 mm and 41 mm VK63 cases, 29.5 mm dials, six-hand sets. The 41 mm case takes 31.5-32 mm dials, so its dials do not swap with the 39 mm ones.

## App changes
1. `ST.chrono` (39 mm, strap width from the case) and `MV.vk63`, `MV.vk64`. A chronograph case offers only VK movements, and every other case only NH ones, in `fit()`, the style menu and the start screen.
2. Dial size in `fx`: compare a dial with its case, not with a fixed 28.5 mm. Draw at the true size.
3. Hands: a set may hold hour, minute, stopwatch and small-dial hands, or these may be sold apart. Add slots `chrono` (stopwatch hand) and `sub` (small-dial hands), shown only on chronographs, as `gmt` is for the NH34.
4. Drawing: small hands at the positions above; stopwatch hand parked at 12. Hide the bezel and insert slots when the case has a fixed bezel.
5. Stop NH dials, hands, chapter rings and seconds hands being offered on chronographs, and the other way round.
6. Typical parts, guide text, prices, share links and a test. Old saved builds and links must still open.
