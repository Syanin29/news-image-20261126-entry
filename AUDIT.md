# Eye audit + winner-pattern check — news-image-20261126

## P1 — winner pattern applied

The vision judge compares two images and picks the one that best sums up
ONE day, judging from the image alone. The proven formula from the
news-image winners (ni-01 champion: "35 stories, 6 continents, one front
page and a map", 858.903; ni22 final #1: 29 dated stories + a
headline-lead, 854.411; place-50 cutoff ~772) is maximum verified density
plus a real map plus photo-grade visuals, a date in the title line, and a
headline-lead. The live field for this bounty already shows 625 entries,
most titled "The World Today / The World in One Day" — generic front
pages; the edge is density + photo + map, not the title. This entry
follows it: 44 sourced stories for Thursday 26 November 2026 (more than
the ni-01 champion's 35), each carrying a figure; a dotted world map
from hand-traced continent outlines with 32 numbered place markers;
two photorealistic AI-generated hero photographs (Riyadh tower at dusk
as lead, refinery at dusk as second hero) with paper grain and card
shadows — no flat vector art, no empty bands. The top story is the day's
dominant thread (Houthi strikes on Riyadh + Ras Tanura, Brent past $94),
which led BBC, Reuters and the wires all day.

## Pairwise ranking (picture-editor judgment)

- paper > photo (paper's bigger map 150 vs 110 + list font 12 vs 11 read
  better at judge size; photo's drama is real but its map/list shrink)
- paper > tabloid (Riyadh tower matches the lead headline; tabloid's
  refinery hero is beautiful but one step removed from the headline)
- paper > atlas (atlas has the biggest map, but hero-right layout puts
  the lead headline first and the photo second — weaker first read)
- paper > night (light newsprint scans better; night's dotted map loses
  contrast and the footer inverts)
- paper > navy (same as night; hero-right too)
- paper > compact (compact is paper with a smaller hero — strictly less)
- photo > tabloid (full-width hero + overlaid headline reads in <1s)
- tabloid > atlas (red masthead pops; same refinery hero)
- night > navy (hero-left beats hero-right in the dark)
- FINAL: paper > photo > tabloid > atlas > night > navy > compact

## P4 — eye audit, paper (final render)

1. Subject recognised <1s? YES — masthead + smoking tower photo +
   "RIYADH HIT AGAIN AS OIL TOPS $94" read instantly.
2. Texture / glow? YES — photorealistic hero (dusk sky, smoke, wet
   street reflections, emergency lights), paper grain, soft card
   shadows, dotted-map texture.
3. Empty area? ~1% (thin bottom margin) — under the 10% bar.
4. Text / markers flawless? YES after three fixes — masthead date
   overlapped the title (fixed: smaller title, date moved down);
   list headlines truncated mid-word at 1 line (fixed: 4 columns,
   2 lines, complete headlines); second-story block collided with the
   markets strip in layout B / compact (fixed: moved to a full-width
   strip). All 44 headlines complete, no overlaps; Europe/Gulf map pins
   nudged apart with leader lines.
5. Date + density? YES — "THURSDAY 26 NOVEMBER 2026 • 44 STORIES •
   6 CONTINENTS", 32 map markers, stories 07–40 in the list, 41–44 in
   the footer.

## P8 — determinism

- entry.png rendered twice via main.py -> identical sha256
  (1e6359ac19d75ada81a75b7bd7501098a9569cb724602d9bd236fff06b155eed)
- 1024x1024 RGB, 398,225 bytes (<= 1 MiB). main.py (stdlib) validates
  signature / IHDR / IEND / size before copying to output; output
  mode 0644.
- render.py twice -> identical bytes (seeded RNG only, no clock).

## Refresh note

Built on the morning of 26 Nov while the day was still running in the
Americas. Before the final submit, refresh stories.py if a late-breaking
story lands (US Thanksgiving Day events, late tariff details), re-render,
and re-run this audit. Only the last submission before the deadline
counts. Target submit >= 14:00 WITA 26 Nov (P5 — never the first 2h).
