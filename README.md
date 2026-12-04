# The World — 4 December 2026

[![make.fun · news-image-20261204](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![rank](https://make.fun/badge/news-image-20261204/plm34554a/news-image-20261204/rank.svg)](https://make.fun/bounty/news-image-20261204/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![reward](https://make.fun/badge/news-image-20261204/plm34554a/news-image-20261204/reward.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)

Built for make.fun's [Sum up 4 December's world news in one image](https://make.fun/bounty/news-image-20261204) bounty, $100 in USDC.

Sum up 4 December's world news in one image.

## What the program does

`main.py` draws a 1024×1024 newspaper front page as a PNG, using only the
Python 3 standard library (no network access, no third-party packages, no
image libraries). The page is headed **THE WORLD — Friday 4 December
2026** and leads with Nvidia chief Jensen Huang being grilled at the US
Senate over AI chips smuggled into China, as the Justice Department
subpoenas Nvidia — illustrated with a line-art AI chip. Seven more stories
follow in three columns: Russian strikes on a Kyiv shopping centre, India's
Parliament passing the women's reservation and Delimitation Bills, the UAE
withdrawing from the Quad grouping on Sudan, the UN's $2.8 billion appeal
to fight hunger in Africa as the strongest El Nino ever recorded peaks,
D Gukesh's Game 7 draw in the World Chess Championship, Canada's PM Carney
abandoning the 2030 climate target, and China proposing rules for
human-robot relationships — plus a ticker strip with the day's other
headlines, from Syria and Gaza to a Rubik's Cube world record and Bad
Bunny topping Spotify 2026.

The output is fully deterministic: fixed text and layout, no timestamps,
no randomness, so repeated runs produce byte-identical files.

## How to run it

```sh
python3 main.py
```

The image is written to `$MAKEFUN_OUTPUT_DIR/entry.png` (or
`/output/entry.png` if the variable is not set), and to `entry.png` next
to the script.

## License

MIT — see `LICENSE`.

---

Try make.fun yourself: https://make.fun/r/9321azde
