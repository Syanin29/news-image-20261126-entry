# Eye audit + verification — news-image-20261126 v2

## v2 — rank-1 formula trait checklist (T1–T10)

Built on the 10-trait rank-1 formula (see `~/workspace/makefun/
rank1-observation-2026-11-26.md` §1). v1 had 0 of 10 fully; v2:

- **T1 — 13 drawn scene cards (3 large + 10 small):** stories 1–13, each
  with number + headline + 1–2 lines body + `SOURCE: <name>` + status
  label. Vector-drawn in code (deterministic, consistent dusk gradient,
  Okabe-Ito accents). ✓
- **T2 — title = date + counts + headline-lead:** "THURSDAY 26 NOVEMBER
  2026 • 50 STORIES • 7 REGIONS • 6 CONTINENTS" + headline-lead
  (Riyadh hit again, Brent tops $94, Russia's 490,334 dead). ✓
- **T3 — KPI strip "BY THE NUMBERS":** 5 big labelled numbers ($94.61 /
  490,334 / 76 / 168 / −1,927 PTS) with units + context. ✓
- **T4 — region bar WITH counts + fields line:** NORTH AMERICA 14 ·
  ASIA 11 · EUROPE 9 · MIDDLE EAST 7 · AFRICA 5 · SOUTH AMERICA 3 ·
  OCEANIA 1; "9 FIELDS: War 11 · Markets 9 · …". Sums asserted in code
  (50 = 50). ✓
- **T5 — UTC timeline strip:** 5 timed events 00:02 / 00:07 / 01:00 /
  02:41 / 03:47 (BBC publication times UTC). All five fall 00:00–04:00 —
  honestly noted: no times were invented; the strip is the day's
  verifiable early-hours cluster. ✓
- **T6 — map with pins 1–13 + sourced list "ALSO — STORIES 14–50":**
  13 pins only (scene-card numbers = pin numbers), 37-item sourced list
  (0 of 37 truncated — measured with PIL textlength). ✓
- **T7 — DATE CHECK box:** 8 stories deliberately excluded with their
  true dates (Hong Kong fire 26 Nov 2025; US mortgage peak 8 Oct 2026;
  first PIF Tower strike 19 Nov 2026; Chess Game 1 24 Nov 2026; Taiwan
  rally 24 Nov 2026; Macy's balloons grounded 1971; Grenfell 14 Jun
  2017; Russia invasion 24 Feb 2022). ✓
- **T8 — HOW SURE legend + per-card status + footer:** legend defines
  OFFICIAL / CONFIRMED / REPORTED / CLAIM / ONGOING; every card carries
  a status; footer "Sources are named on each story. Scenes are drawn
  illustrations, not photographs." ✓
- **T9 — zero empty space, NO photo banner:** hero photo removed;
  every band carries content; empty area ~1% (thin margins). ✓
- **T10 — submit in the final half of the window:** coordinator's job,
  not the builder's. (v1 submitted 16:33 WITA 26 Nov.)

## v2 — structural change 1: framed zoom insets (MANDATORY)

Three framed zoom insets on the map, each with a leader line to its
region anchor on the main map, same pin numbers in both views:

- EUROPE ×3 (top-left, over the empty North Atlantic): pins 5, 6 —
  window lon 28–50, lat 48–62 (western Russia; v1's window lon −12–32
  EXCLUDED both pins — caught in the first eye audit and fixed).
- GULF ×2 (bottom-right, over the empty South Pacific/Indian Ocean):
  pins 1, 2, 3, 4, 10, 11 — window lon 30–60, lat 12–35. Pins 10/11
  (0.7° apart) are nudged apart inside the inset.
- US EAST ×3 (bottom-left, over the empty South Pacific): pins 7, 8 —
  window lon −85–−65, lat 30–45.
- Leaders: Europe (inset bottom edge → anchor 10°E/48°N), Gulf (inset
  top edge → anchor 45°E/24°N), US East (inset top edge → anchor
  75°W/38°N). Verified by eye: no two leaders cross, no leader crosses
  a pin, no inset covers a main-map pin. (First draft put the Gulf inset
  top-centre, where it covered the Europe anchor — caught and moved.)
- Lesson applied (ni25 v4): machine "0 crossing lines" is NOT enough —
  the insets are structural, not conditional on an eye-audit failure.

## v2 — structural change 2: annotated markets chart (NEW visual-data)

"THE DAY IN MARKETS" — a real diverging bar chart (not KPI boxes, not
the v1 cryptic market strip): linear % scale domain −8…+4 with gridlines
+ tick labels + zero line, one bar per market, category label above each
bar, value label right-aligned to the bar end (positive) or the zero
line (negative) so it can never collide with the row label or run off
the card. Brent +3.5% ($94.61), Taiwan −4.8% (−1,927 pts), SOX −7.9%.
Data verified vs NEWS-SOURCES.md (Brent +3.5% replaces v1's wrong
"+6% area"). Eye-audited at 512px: title, bars, values all legible.

## v2 — machine asserts (browser-visual-qa discipline, in render.py)

- Every number 01–50 appears as drawn text (scene cards 01–13 +
  list 14–50), asserted at render time.
- 13 map pins asserted; 5 KPI cards asserted (big + label + context);
  5 UTC events; 8 date-check items; 3 chart bars.
- Region sum = 50, field sum = 50, asserted at render time.
- No list item truncates: all 37 list lines measured with PIL
  `textlength` at 9px against the 227px column — 0 of 37 over.
- Contrast (WCAG AA 4.5:1, computed): LIGHT all text pairs ≥ 6.08:1;
  DARK all text pairs ≥ 5.51:1 after fixing the dark pin colour
  (was 2.75:1 white-on-salmon, now 5.51:1). Chart bar fills are
  graphics, not text (≥ 3:1 non-text bar met).
- Pixel-diff vs v1 entry.png: 66.0% of pixels changed (full redesign —
  expected; v1 had a photo banner, v2 is all-new layout).

## v2 — determinism + grader

- `render.py paper2` run 3× → byte-identical sha256
  `426a5343803063378079aafc0875d1c31286c4ac0443e7b50155d72894388f63`
  (224,338 bytes, 1024×1024 RGB, ≤ 1 MiB).
- Grader test 2× as user `nobody`, `/output` owned by root mode 777:
  exit 0 + byte-identical (see report to coordinator). No chmod on the
  output directory — main.py only does `makedirs(exist_ok=True)` +
  chmod 0644 on the output FILE.
- Baselines: 1024px + 512px thumbnails saved in `variants/`
  (`paper2-512.png`, `night2-512.png`, `atlas2-512.png`).

## P4 — eye audit per variant (5 lines each)

### paper2 (LIGHT, layout A) — WINNER, shipped as entry.png

1. Subject recognised <1s? YES — masthead + "THE WORLD TODAY" + 3 large
   scene cards (refinery smoke, Jeddah ports, PIF Tower) read instantly.
2. Texture / depth? YES — dusk-gradient scenes with grain, soft card
   shadows, dotted-map texture; not flat vector.
3. Empty area? ~1% (thin margins only) — under the 10% bar.
4. Text / markers flawless? YES after fixes — masthead title/date
   overlap (fixed: 36px title), KPI context line overflowing its card
   (fixed: 62px strip), chart value labels colliding with row labels
   (fixed: labels above bars), Europe inset excluding pins 5/6 (fixed:
   window lon 28–50), Gulf inset covering the Europe anchor (fixed:
   moved bottom-right), list truncations (fixed: 9px + shorter shorts,
   0/37 truncate), layout-B band-height overlap (fixed: max of columns).
5. Date + density? YES — "THURSDAY 26 NOVEMBER 2026 • 50 STORIES •
   7 REGIONS • 6 CONTINENTS", 13 pins + 3 insets, 50 numbered stories.

### night2 (DARK, layout A) — runner-up

1. Subject <1s? YES — same structure, dark newsprint.
2. Texture? YES — dark dusk scenes, glow accents, dotted map.
3. Empty area? ~1%.
4. Text flawless? YES after the pin-colour fix (white-on-pin 2.75:1 →
   5.51:1); all text pairs ≥ 5.51:1. Scene strips are darker than paper2
   — silhouettes less distinct at 512px.
5. Date + density? YES — identical content to paper2.
   Loses to paper2: light newsprint scans better; night's scene strips
   lose detail.

### atlas2 (LIGHT, layout B) — third

1. Subject <1s? YES — 3 large cards stacked left, 10 small side-cards
   right (scene left, text right).
2. Texture? YES — same scenes, same grain/shadows.
3. Empty area? ~1%.
4. Text flawless? YES after fixes — small side-cards show 1 body line
   with "…" ellipsis (by design: adaptive body lines); layout-B band
   height bug fixed (UTC strip no longer overlaps the last small row).
5. Date + density? YES — identical content.
   Loses to paper2: layout A reads top-to-bottom as one front page;
   layout B's two-column scene grid is busier and small cards carry
   less body text.

## v2 — numbers corrected vs v1 (verified 26 Nov, see NEWS-SOURCES.md)

- #6: 490,334 dead (BBC Russian / leaked Rosstat) — NOT "~500,000 lost".
- #11: "and six others", Gaza City — NOT "and family", NOT Khan Younis.
- #15: Hong Kong fire was 26 Nov 2025; the 26 Nov 2026 story is the
  one-year report (also DATE CHECK item #1).
- #42: mortgage 7.11% (12 Nov, Freddie Mac) — 7.40% was the 8 Oct peak.
- Brent: +3.5% (+$3.21), settled $94.61 — NOT "+6% area".
- #3: "two of them Indian" deleted (count unverified).
- #17: "after coach row" deleted (not in source).
- New stories 45–50 all verified 25–26 Nov (Reuters / BigGo / Yonhap /
  EIA): Hormuz tankers mined, Taiwan rebound +900 pts, TSMC −3.6%,
  SOX −7.88%, US crude +1.1m bbl, OPEC+ 29 Nov.
- UTC times are BBC publication times (all 00:00–04:00 UTC); no event
  time was invented.

## v2 — 512px thumbnail audit (eye, the final decider)

- paper2 @512: masthead, region, KPI, large-card headlines, map pins,
  inset frames + titles, chart title/bars/values, date check, legend all
  legible. Small-card body text (9px → 4.5px) is not individually
  readable at 512 — inherent to 50-story density; structure, headlines
  and numbers survive, which is what the thumbnail test decides.
- night2 @512: same structure; scene strips darker, still legible.
- atlas2 @512: same structure; side-card headlines legible.
- Inset pin numbers are not readable at 512 (3.5px) — the inset TITLES
  and the main-map pins are; inset numbers are a full-size reading layer.

---

# v1 audit (superseded — kept for the record)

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
