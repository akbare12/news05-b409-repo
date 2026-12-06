# The World in One Day — Saturday 5 December 2026

[![make.fun bounty](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/akbare12/news05-b409-repo/rank.svg)](https://make.fun/bounty/news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/akbare12/news05-b409-repo/reward.svg)](https://make.fun/bounty/news-image-20261205)

A single 1024×1024 image summing up the world's news of Saturday
5 December 2026: 29 stories, 13 pictured scenes, 7 key numbers, a
numbered world map, an ALSO column and a DATE CHECK box that keeps
4 December finals out of the day's leads.

Every story carries a status pill — CONFIRMED, REPORTED or CLAIM —
and scheduled events are labelled as set, not done.

## How it works

- `gen.py` renders `entry.png` at build time with Pillow.
- `main.py` is standard-library only: it copies `entry.png` into
  `$MAKEFUN_OUTPUT_DIR` (default `out/`).

Built for the make.fun news-image bounty of 5 December 2026.

## License

MIT — see `LICENSE`.
