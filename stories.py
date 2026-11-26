#!/usr/bin/env python3
"""Verified world news for Thursday 26 November 2026 — v2 (rank-1 formula).

Every story was cross-checked against BBC, Reuters, AP, ABC, NYT, ESA and
other outlets on 26 November 2026 (see NEWS-SOURCES.md). Stories 1-13 get
a drawn scene card each (number + headline + body + source + status label);
stories 14-50 run in the sourced list. The map carries pins 1-13 only —
the 13 scene stories — with framed zoom insets for the Gulf, Europe and
the US East Coast. Figures were re-verified line by line for v2:

- #6 is 490,334 Russian soldiers dead (leaked Rosstat data, BBC Russian),
  not "~500,000 lost".
- #11: the Hamas chief died with SIX OTHERS in separate strikes, not
  "and family"; the strike was in Gaza City.
- #15: the Hong Kong fire was 26 Nov 2025; the 26 Nov 2026 story is the
  one-year report. The 2025 fire is also item 1 of the DATE CHECK box.
- #42: 7.40% was the 8 Oct 2026 peak; by 12 Nov the rate eased to 7.11%.
- Brent settled $94.61 on Wed 25 Nov, +3.5% (not "+6%"); Taiwan fell
  1,926.92 pts, -4.80%, to 38,195.43.

    python3 render.py [variant]
"""

from land import LAND  # noqa: F401  (re-exported for render.py)

# (number, headline, figure, lon, lat, source, region, field, status,
#  short headline for the list, body for the scene card)
# region: NAm / SAm / Europe / Africa / ME / Asia / Oceania
# field: War / Markets / Politics / Disaster / Science / Culture /
#        Sport / Society / Energy
# status: OFFICIAL / CONFIRMED / REPORTED / CLAIM (cards 1-13 only)
STORIES = [
    (1, "Houthis claim Ras Tanura refinery hit as Brent tops $94",
     "$94.61", 50.2, 26.6, "Reuters", "ME", "War", "CLAIM",
     "Ras Tanura refinery hit, Brent $94.61",
     "Satellite images show smoke at Saudi Arabia's largest refinery; "
     "Brent settles $94.61, up 3.5%."),
    (2, "Houthis hit Jeddah and Jizan ports; coalition confirms minor damage",
     "2 PORTS", 39.2, 21.5, "ISW / Reuters", "ME", "War", "CONFIRMED",
     "Jeddah and Jizan ports hit",
     "Second day of strikes on Red Sea ports; coalition says damage "
     "at Jizan is minor."),
    (3, "Riyadh's tallest tower struck again — 11 hurt",
     "11 HURT", 46.7, 24.7, "Reuters / Fox", "ME", "War", "CONFIRMED",
     "Riyadh's tallest tower struck again",
     "385 m PIF Tower hit for the second time in five days; most "
     "Riyadh flights cancelled."),
    (4, "Saudi jets hit Hodeidah port, Saada and Amran in reply",
     "3 CITIES", 42.9, 14.8, "Reuters", "ME", "War", "REPORTED",
     "Saudi jets hit Hodeidah, Saada, Amran",
     "Coalition retaliatory strikes after the Ras Tanura claim; "
     "4 drones intercepted."),
    (5, "Ukraine hits Savasleyka air base; five jets knocked out",
     "5 JETS", 44.0, 56.3, "Reuters", "Europe", "War", "CONFIRMED",
     "Savasleyka air base hit, five jets out",
     "3 MiG-31 and 2 Su-34 out of action in the Nizhny Novgorod region."),
    (6, "Russia's own figures: 490,334 dead in the Ukraine war",
     "490,334", 37.6, 55.8, "BBC", "Europe", "War", "REPORTED",
     "Russia's own figures: 490,334 dead",
     "Leaked Rosstat death records analysed by BBC Russian; the "
     "confirmed count is 290,012."),
    (7, "US unveils new tariffs on China and others; Taiwan faces up to 15%",
     "15%", -77.0, 38.9, "BBC", "NAm", "Markets", "CONFIRMED",
     "US unveils new tariffs; Taiwan up to 15%",
     "Section 301 overcapacity probe; Taiwan in the lowest tier with "
     "Japan and the EU."),
    (8, "US stocks fall again as AI fears grow; Nvidia down 5%",
     "-5%", -74.0, 40.7, "BBC / Investopedia", "NAm", "Markets", "CONFIRMED",
     "US stocks fall; Nvidia down 5%",
     "Nasdaq and S&P 500 pare losses off morning lows as AI stocks slide."),
    (9, "Huawei guilty of stealing US trade secrets, cleared of racketeering",
     "GUILTY", 114.1, 22.5, "BBC", "Asia", "Science", "OFFICIAL",
     "Huawei guilty of stealing trade secrets",
     "US court convicts on trade-secret theft; the racketeering "
     "charge fails."),
    (10, "Israeli judges urge dropping gravest charges against Netanyahu",
     "CHARGES CUT", 35.2, 31.8, "BBC", "ME", "War", "REPORTED",
     "Judges urge dropping Netanyahu charges",
     "Judges press prosecutors to drop the most serious counts in "
     "the corruption trial."),
    (11, "Israeli strikes kill Hamas security chief and six others in Gaza",
     "7 DEAD", 34.5, 31.5, "BBC / Reuters", "ME", "War", "CONFIRMED",
     "Hamas security chief killed in Gaza",
     "Naeem Abu Nahel killed in Gaza City; six others die in two "
     "separate strikes."),
    (12, "North Korea expels Swiss diplomat in sanctions row",
     "EXPELLED", 125.8, 39.0, "BBC", "Asia", "Politics", "CONFIRMED",
     "North Korea expels Swiss diplomat",
     "Pyongyang orders the envoy out as sanctions tensions rise."),
    (13, "Colombia police free 76 hostages after 17-hour supermarket siege",
     "76 FREED", -74.1, 4.7, "BBC", "SAm", "Disaster", "CONFIRMED",
     "Colombia frees 76 hostages",
     "Police storm the store after 17 hours; all 76 hostages "
     "freed alive."),
    (14, "Cairo tanker fire kills 31 on the highway",
     "31 KILLED", 31.2, 30.0, "BBC / The Hindu", "Africa", "Disaster", "",
     "Cairo tanker fire kills 31", ""),
    (15, "One year on, Hong Kong fire report blames 168 deaths on shoddy renovation",
     "168 DEAD", 114.2, 22.3, "BBC", "Asia", "Disaster", "",
     "Hong Kong fire report: 168 deaths", ""),
    (16, "Macy's 100th Thanksgiving parade moved to Saturday as storm bears down",
     "100TH", -74.0, 40.7, "ABC / NY Post", "NAm", "Culture", "",
     "Macy's 100th parade moves to Sat", ""),
    (17, "Steelers cut four-time MVP Aaron Rodgers",
     "4x MVP", -80.0, 40.4, "BBC", "NAm", "Sport", "",
     "Steelers cut MVP Aaron Rodgers", ""),
    (18, "Duran Duran guitarist Andy Taylor dies aged 65",
     "65", -0.1, 51.5, "BBC / The Hindu", "Europe", "Culture", "",
     "Duran Duran's Andy Taylor dies", ""),
    (19, "BepiColombo enters Mercury orbit after an eight-year journey",
     "8 YEARS", 8.6, 49.9, "ESA / BBC", "Europe", "Science", "",
     "BepiColombo enters Mercury orbit", ""),
    (20, "Asteroid photos show huge crater from Earth's defence test",
     "CRATER", -80.6, 28.4, "BBC / NASA", "NAm", "Science", "",
     "Asteroid photos show stadium-sized crater", ""),
    (21, "First Pakistani astronaut joins China's Tiangong space station",
     "1ST", 73.1, 33.7, "BBC", "Asia", "Science", "",
     "First Pakistani joins Tiangong", ""),
    (22, "Xi graft probe hits a Shanghai rising star",
     "PROBE", 121.5, 31.2, "JagranJosh", "Asia", "Politics", "",
     "Xi graft probe hits Shanghai star", ""),
    (23, "India marks Constitution Day; IITs to add 6,000 AI and robotics seats",
     "6,000", 77.2, 28.6, "SelfStudy", "Asia", "Society", "",
     "India: IITs add 6,000 AI seats", ""),
    (24, "India gives Nepal a 15,000-crore aid package",
     "15,000 CR", 85.3, 27.7, "SelfStudy", "Asia", "Society", "",
     "India gives Nepal 15,000-cr aid", ""),
    (25, "Bangladesh raises garment workers' minimum wage by 36%",
     "+36%", 90.4, 23.8, "SelfStudy", "Asia", "Society", "",
     "Bangladesh garment wage up 36%", ""),
    (26, "Ramaphosa wins court battle over Farmgate impeachment threat",
     "WINS", 28.2, -25.7, "NYT / BBC", "Africa", "Politics", "",
     "Ramaphosa wins Farmgate battle", ""),
    (27, "Solomon Islands signs security treaty with Australia",
     "TREATY", 160.0, -9.4, "NYT", "Oceania", "Politics", "",
     "Solomons–Australia treaty signed", ""),
    (28, "Mexico probes cartel links of prosecutor who aided the CIA",
     "PROBE", -99.1, 19.4, "NYT", "NAm", "Politics", "",
     "Mexico probes cartel prosecutor", ""),
    (29, "Abrego Garcia lands in Spain, ending Trump deportation fight",
     "SPAIN", -3.7, 40.4, "BBC", "Europe", "Politics", "",
     "Abrego Garcia lands in Spain", ""),
    (30, "US Army calls Iowa explosives blast a 'huge success'",
     "SUCCESS", -93.6, 41.6, "BBC", "NAm", "War", "",
     "US Army: Iowa blast 'a success'", ""),
    (31, "Plane crash off Mississippi coast kills six, including two children",
     "6 DEAD", -89.0, 30.2, "BBC", "NAm", "Disaster", "",
     "Mississippi plane crash kills six", ""),
    (32, "Five Mexicans held in Nigeria over a $227m meth lab",
     "$227M", 3.4, 6.5, "BBC", "Africa", "Society", "",
     "Five Mexicans held in $227m lab", ""),
    (33, "Nollywood star Pete Edochie dies aged 79",
     "79", 7.5, 6.4, "BBC", "Africa", "Culture", "",
     "Nollywood star Pete Edochie dies", ""),
    (34, "Jolie and Pitt settle winery court battle",
     "SETTLED", -118.2, 34.1, "BBC", "NAm", "Culture", "",
     "Jolie, Pitt settle winery battle", ""),
    (35, "Ramsay to host Top Gear revival revival",
     "HOST", -2.6, 51.5, "BBC", "Europe", "Culture", "",
     "Gordon Ramsay to host Top Gear", ""),
    (36, "Gukesh–Sindarov world title Game 2 ends in a 20-move draw",
     "20 MOVES", 6.1, 46.2, "Chess / BBC", "Europe", "Sport", "",
     "Gukesh–Sindarov: 20-move draw", ""),
    (37, "IPL auction draws 1,220 players; Sooryavanshi smashes 204 off 53",
     "1,220", -72.9, 19.1, "SelfStudy", "Asia", "Sport", "",
     "IPL auction: 1,220 players", ""),
    (38, "Man Utd held by Sporting amid disputed calls",
     "DRAW", -2.2, 53.5, "BBC Sport", "Europe", "Sport", "",
     "Man Utd held by Sporting", ""),
    (39, "Brazil's Wolbachia mosquitoes cut viral infections by 68%",
     "-68%", -46.6, -23.5, "StudMentor", "SAm", "Science", "",
     "Brazil mosquitoes cut virus 68%", ""),
    (40, "King tides flood California's coastline",
     "FLOODS", -122.4, 37.8, "BBC", "NAm", "Disaster", "",
     "King tides flood California", ""),
    (41, "Fed Beige Book: modest growth, wage gains, prices still biting",
     "FED", -77.0, 38.9, "SimpleLife", "NAm", "Markets", "",
     "Fed Beige Book: modest growth", ""),
    (42, "US 30-year mortgage eases to 7.11% after October peak of 7.40%",
     "7.11%", -77.0, 38.9, "Freddie Mac", "NAm", "Markets", "",
     "US mortgage eases to 7.11%", ""),
    (43, "Fighting in Congo forces Ebola workers to evacuate",
     "EVACUATED", 25.2, -1.7, "Breitbart", "Africa", "War", "",
     "Congo fighting hits Ebola staff", ""),
    (44, "Venezuela signs $400m service deal with Shell",
     "$400M", -66.9, 10.5, "Breitbart", "SAm", "Energy", "",
     "Venezuela signs $400m Shell deal", ""),
    (45, "Two tankers hit mines in Hormuz as Iran claims more strikes",
     "2 TANKERS", 56.5, 26.6, "Reuters", "ME", "War", "",
     "Two tankers hit mines in Hormuz", ""),
    (46, "Taiwan shares rebound 900 pts after record plunge",
     "+900 PTS", 121.6, 25.0, "BigGo", "Asia", "Markets", "",
     "Taiwan shares rebound 900 points", ""),
    (47, "TSMC falls 3.6% to NT$2,150 as tariff fears hit tech",
     "-3.6%", 121.0, 24.8, "Yonhap", "Asia", "Markets", "",
     "TSMC falls 3.6% to NT$2,150", ""),
    (48, "US chip index plunges 7.9% as AI fears spread",
     "-7.9%", -75.2, 40.0, "BigGo", "NAm", "Markets", "",
     "US chip index plunges 7.9%", ""),
    (49, "US crude stocks rise 1.1m bbl, less than expected",
     "+1.1M", -96.8, 36.0, "Reuters", "NAm", "Markets", "",
     "US crude stocks rise 1.1m barrels", ""),
    (50, "OPEC+ to meet 29 Nov on output; UAE out of group",
     "29 NOV", 16.4, 48.2, "Reuters", "Europe", "Markets", "",
     "OPEC+ to meet 29 Nov on 2027 output", ""),
]

# Map pins: stories 1-13 only (the scene cards). lon/lat are in STORIES.
PIN_NUMBERS = list(range(1, 14))

LEAD = STORIES[0]

# Big-number strip "BY THE NUMBERS": (big, label, context).
KPI = [
    ("$94.61", "Brent crude, Wed settle", "+3.5%"),
    ("490,334", "Russian soldiers dead", "BBC / Rosstat"),
    ("76", "hostages freed, Colombia", "17-hour siege"),
    ("168", "Hong Kong fire dead", "2025 blaze toll"),
    ("−1,927 PTS", "Taiwan index, 25 Nov", "−4.8% to 38,195"),
]

# "THE DAY IN UTC": (time, event, story number). Times are BBC World
# publication times (UTC) on 26 Nov 2026. All five fall in 00:00-04:00 —
# the BBC overnight cycle; no later verified times were in the sources,
# so no times were invented.
UTC_EVENTS = [
    ("00:02", "BepiColombo enters Mercury orbit", 19),
    ("00:07", "US stocks fall; Nvidia −5%", 8),
    ("01:00", "Gukesh–Sindarov Game 2: 20-move draw", 36),
    ("02:41", "Colombia police free 76 hostages", 13),
    ("03:47", "Judges urge dropping Netanyahu charges", 10),
]

# "DATE CHECK — THESE ARE NOT 26 NOVEMBER": (excluded story, true date).
DATE_CHECK = [
    ("Hong Kong Wang Fuk Court fire, 168 dead", "26 Nov 2025"),
    ("US 30-year mortgage 7.40% peak", "8 Oct 2026"),
    ("First strike on Riyadh PIF Tower", "19 Nov 2026"),
    ("Chess World Championship Game 1, 38-move draw", "24 Nov 2026"),
    ("Taiwan record rally +3,310 pts", "24 Nov 2026"),
    ("Macy's parade balloons last grounded", "1971"),
    ("Grenfell Tower fire, 72 dead", "14 Jun 2017"),
    ("Russia's full-scale invasion of Ukraine began", "24 Feb 2022"),
]

# "THE DAY IN MARKETS" annotated chart: (label, % change, value label).
# Brent +3.5% (settle $94.61, Reuters); Taiwan -4.80% (close 38,195.43,
# Yonhap/SimpleLife); Philadelphia Semiconductor Index -7.88% (BigGo).
MARKETS_CHART = [
    ("BRENT", 3.5, "$94.61"),
    ("TAIWAN", -4.8, "−1,927 pts"),
    ("SOX", -7.9, ""),
]

# Region display order + labels for the region bar.
REGION_LABELS = [
    ("NAm", "NORTH AMERICA"),
    ("Asia", "ASIA"),
    ("Europe", "EUROPE"),
    ("ME", "MIDDLE EAST"),
    ("Africa", "AFRICA"),
    ("SAm", "SOUTH AMERICA"),
    ("Oceania", "OCEANIA"),
]

STATUS_MEANING = {
    "OFFICIAL": "court / government record or statement",
    "CONFIRMED": "reported by 2+ outlets, or confirmed by a party",
    "REPORTED": "single-outlet report, not yet confirmed",
    "CLAIM": "one side's claim, not independently verified",
    "ONGOING": "event still developing",
}
