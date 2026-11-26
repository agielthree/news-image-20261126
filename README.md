# The World in One Day — 26 November 2026

[![make.fun](https://make.fun/badge/news-image-20261126.svg)](https://make.fun/bounty/news-image-20261126)
[![rank](https://make.fun/badge/news-image-20261126/agielthree/news-image-20261126/rank.svg)](https://make.fun/bounty/news-image-20261126)
[![reward](https://make.fun/badge/news-image-20261126/agielthree/news-image-20261126/reward.svg)](https://make.fun/bounty/news-image-20261126)

Entry for the [make.fun news-image-20261126 bounty](https://make.fun/bounty/news-image-20261126):
sum up 26 November 2026's world news in one image.

## The poster

`main.py` (Python 3.13, stdlib + Pillow, no network) draws a 1024×1024
newspaper-style poster and writes it to `$MAKEFUN_OUTPUT_DIR/entry.png`
(default `./output/entry.png`). Fully deterministic: the same bytes on
every run.

Six stories from Thursday 26 November 2026:

1. **America's new tariff shock** — Washington proposes levies on 14 trading
   partners, including China, the EU, Japan and India.
2. **Houthis hit Saudi refinery** — strikes claimed on Saudi ports and the
   Ras Tanura refinery; Brent crude tops $94.
3. **31 killed in Cairo tanker fire** — a fuel tanker overturned and burst
   into flames on Cairo's ring road.
4. **Ukraine hits Russian airbase** — five jets damaged at Savasleyka
   airfield, Kyiv says.
5. **Kim: widen tactical nukes** — North Korea's leader orders tactical
   nuclear weapons deployed across more domains.
6. **First Pakistani in orbit** — Muhammad Zeeshan Ali boards China's
   Tiangong station aboard Shenzhou-24.

## Run it

```sh
python3 main.py
```

Grader-style check (from any other working directory, twice):

```sh
PYTHONHASHSEED=0 python3 -P -s main.py
```

Both runs must exit 0 and produce byte-identical 1024×1024 PNGs under 1 MiB.

## License

MIT — see [LICENSE](LICENSE).
