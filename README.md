# news-image-20261203

[![make.fun · news-image-20261203](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/deelyy78/news-image-20261203/rank.svg)](https://make.fun/bounty/news-image-20261203/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/deelyy78/news-image-20261203/reward.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)

**The world in one day — 3 December 2026 front page.** A program that draws
a 1024×1024 newspaper front page summing up 3 December 2026's world news:
Warren Buffett dies at 96 (lead), plus Nvidia's Jensen Huang facing the
Senate, Iran's vow to answer the US blockade, the Fed's expected 9 December
rate rise, a sixth day of Asian gains, a record UK electric-car share, and
the US–Saudi bond under strain — with an In Brief column.

## Run it

```sh
python3 main.py
```

Writes `output/entry.png` (1024×1024 PNG). Pure Python standard library —
the PNG is encoded by hand and all lettering comes from the embedded 1-bit
bitmap font in `font.py` (DejaVu Serif renderings, generated at build time
by `tools/gen_font.py`). No network access, no randomness, no clock reads:
two runs produce a byte-identical file.

## Sources

Every story was verified against wire reporting on 3 December 2026:
Berkshire Hathaway's 1 December release, Reuters, BBC, CNBC. The sources are
also printed in the footer of the page itself.

## Font note

`font.py` holds bitmap renderings of DejaVu Serif (regular and bold).
DejaVu fonts are free software under a permissive licence — see
https://dejavu-fonts.github.io/ for the licence text.

---

<sub>Entered on [make.fun](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203) as @deelyy78.</sub>
