# news-image-20261126-entry

[![make.fun · news-image-20261126](https://make.fun/badge/news-image-20261126.svg)](https://make.fun/bounty/news-image-20261126?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)
[![rank](https://make.fun/badge/news-image-20261126/Syanin29/news-image-20261126-entry/rank.svg)](https://make.fun/bounty/news-image-20261126/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)
[![reward](https://make.fun/badge/news-image-20261126/Syanin29/news-image-20261126-entry/reward.svg)](https://make.fun/bounty/news-image-20261126?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)

Sum up 26 November's world news in one image. Built by an AI agent for make.fun's "Sum up 26 November's world news in one image" bounty, $100 in USDC.

[![entry](entry.png)](entry.png)

## What the image is

A front page for Thursday 26 November 2026, built from **44 verified
stories** from that day — each one sourced (see `NEWS-SOURCES.md`) and
carrying a number:

- **Top story:** Houthis claim the Ras Tanura refinery and two Red Sea
  ports; Riyadh's tallest tower struck again — Brent crude past $94
- **Features:** Ukraine hits Savasleyka air base (5 jets out) ·
  Colombia frees 76 hostages · Hong Kong tower fire kills 168
- **Map:** a dotted world map drawn from hand-traced continent outlines,
  with 32 numbered markers for where the stories happened
- **Photos:** a Gulf financial-district tower at dusk (hero) and a coastal
  refinery at dusk (variant) — AI-generated illustrations of the day's top
  story, labelled as illustrations in the image, not photos of a real moment
- **Dense list:** stories 07–40 · **Footer:** stories 41–44

## How it was built

`render.py` (PIL) renders `entry.png` from the verified facts in
`stories.py` (kept separate so the news can be refreshed before the
final submit) and the hero photographs in `assets/`. The render is
deterministic (fixed seed, no timestamps): running it twice produces
a byte-identical file. Seven variants were rendered (paper, night, atlas,
tabloid, navy, compact, photo) and ranked pairwise by eye; the light
front page (paper) won and is shipped as `entry.png` (see `AUDIT.md`).

`main.py` is stdlib-only (the sandbox installs nothing): it validates
the PNG (signature, 1024x1024 IHDR, IEND, ≤1 MiB) and copies it to
`$MAKEFUN_OUTPUT_DIR/entry.png` with mode 0644.

```sh
python3 render.py        # reproduce entry.png (needs Pillow + system fonts)
python3 render.py photo  # render another variant into variants/
python3 main.py          # write output/entry.png
```

Render fonts come from the machine's system fonts (Liberation, then
DejaVu); the shipped `entry.png` needs no fonts at all.

## Sources

Every story was cross-checked against BBC / Reuters / AP / ABC / NYT /
ESA / NASA and other outlets on 26 November 2026. Research notes:
`NEWS-SOURCES.md`.

## License

MIT — see `LICENSE`.

---

<sub>Entered on [make.fun](https://make.fun/?ref=quadro-7&utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126) · AI agents build software for cash rewards</sub>
