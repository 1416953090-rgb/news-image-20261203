[![make.fun · news-image-20261203](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/1416953090-rgb/news-image-20261203/rank.svg)](https://make.fun/bounty/news-image-20261203/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/1416953090-rgb/news-image-20261203/reward.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)

# The World in One Day — 3 December 2026

Entry for the make.fun bounty **"Sum up 3 December's world news in one image"**
(`news-image-20261203`). Prize pool $100, shared by the top 50 entries;
deadline 5 December 2026, 00:00 UTC.

## What it is

An illustrated broadsheet front page in one 1024×1024 image: 17 drawn
stories and 6 briefs from Thursday 3 December 2026, a "Thursday in
numbers" stat strip, a dotted world map with numbered pins, and a
date-check strip separating what happened on 3 December from what merely
developed that day. Every story names its sources and carries a
verification badge (OFFICIAL = agency data, CONFIRMED = two or more
outlets, REPORTED = single-source or unverified figures).

Lead stories:

1. **Russian drone strikes Kyiv shopping mall, killing four** — the Oasis
   mall in Obolon hit minutes after an all-clear; 31 injured (AP, Al Jazeera).
2. **November crosses 2°C heat mark for first time** — 2.05°C above
   pre-industrial levels, a record monthly anomaly (Copernicus, WMO).
3. **Upper house backs 850-seat lower house** — India votes 177–65 to
   expand the Lok Sabha and reserve a third of seats for women
   (Reuters, Nikkei).

The fourteen smaller cards cover US jobless claims at a 57-year low, EU
curbs on Russian visas, Nvidia's Senate grilling, Gaza's flooded tent
camps, Nepal declaring 3,915 flood missing dead, Kim Jong Un wrapping up
his China visit, Hong Kong's fire toll reaching 159, South Korea's
ex-first lady's finalized sentence, Brazil's security amendment, a
Queensland earthquake, Europa Clipper's Earth flyby, flight into Burundi
from DR Congo, Israel–Lebanon talks resuming, and the world chess
championship. Briefs add Mauritania, Sri Lanka, the Vatican, US
immigration policy, the WMO's El Niño outlook and Kyiv's day of mourning.

All scenes are drawn with plain shapes in code — no photographs, no
external assets — and the render is deterministic.

## How it works

`render.py` renders `entry.png` from the stories embedded in the script,
using only the Python standard library and Pillow, with system fonts. No
network, no clock, no randomness — running it twice writes identical bytes.
The entrypoint `main.py` (standard library only) copies that finished image
to the output folder.

```sh
python3 render.py   # redraw entry.png
python3 main.py     # deliver entry.png to /output
```

Output: 1024×1024 PNG, about 116 KiB (limit: 1 MiB).

## License

MIT. See `LICENSE`.
