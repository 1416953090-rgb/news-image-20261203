[![make.fun · news-image-20261203](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/1416953090-rgb/news-image-20261203/rank.svg)](https://make.fun/bounty/news-image-20261203/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/1416953090-rgb/news-image-20261203/reward.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)

# The World in One Page — 3 December 2026

Entry for the make.fun bounty **"Sum up 3 December's world news in one image"**
(`news-image-20261203`). Prize pool $100, shared by the top 50 entries;
deadline 5 December 2026, 00:00 UTC.

## What it is

A newspaper front page in one 1024×1024 image: the seven stories that
defined Thursday 3 December 2026.

1. **Xi and Kim pledge closer ties in Beijing** — Kim Jong Un's first state
   visit to China.
2. **Russian strikes kill 17 across Ukraine** — Kharkiv bus station and Kyiv
   hit; NATO warns of spillover.
3. **Lebanon and Israel hold first direct talks in decades.**
4. **Hong Kong fire death toll hits 159.**
5. **US halts immigration applications for 19 nations.**
6. **Nvidia chief grilled over AI chips reaching China.**
7. **Search for long-missing flight MH370 to resume.**

Sources: Reuters, Associated Press, Agence France-Presse.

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
