#!/usr/bin/env python3
"""Verified world news for Thursday 26 November 2026.

Every story was cross-checked against BBC, Reuters, AP, ABC, NYT, ESA and
other outlets on 26 November 2026 (see NEWS-SOURCES.md). Each story carries
a number, a headline, a figure, and a map position (lon, lat) where it
happened. Stories 41-44 run in the footer strip. The hero photographs are
AI-generated illustrations of the day's top story (Riyadh tower / Ras
Tanura refinery), labelled as illustrations in the image caption — they are
not presented as photographs of a specific real moment.

    python3 render.py [variant]
"""

from land import LAND  # noqa: F401  (re-exported for render.py)

# (number, headline, figure, lon, lat, source)
STORIES = [
    (1, "Houthis claim Ras Tanura refinery hit as Brent tops $94",
     "$94", 50.2, 26.6, "Reuters"),
    (2, "Houthis hit Jeddah and Jizan ports; coalition confirms minor damage",
     "2 PORTS", 39.2, 21.5, "ISW / Reuters"),
    (3, "Riyadh's tallest tower struck again — 11 hurt, two of them Indian",
     "11 HURT", 46.7, 24.7, "Reuters / Fox"),
    (4, "Saudi jets hit Hodeidah port, Saada and Amran in reply",
     "3 CITIES", 42.9, 14.8, "Reuters"),
    (5, "Ukraine hits Savasleyka air base; five jets knocked out",
     "5 JETS", 44.0, 56.3, "Reuters"),
    (6, "Russia's own figures: nearly 500,000 lost in the Ukraine war",
     "500,000", 37.6, 55.8, "BBC"),
    (7, "US unveils new tariffs on China and others; Taiwan faces up to 15%",
     "15%", -77.0, 38.9, "BBC"),
    (8, "US stocks fall again as AI fears grow; Nvidia down 5%",
     "-5%", -74.0, 40.7, "BBC / Investopedia"),
    (9, "Huawei guilty of stealing US trade secrets, cleared of racketeering",
     "GUILTY", 114.1, 22.5, "BBC"),
    (10, "Israeli judges urge dropping gravest charges against Netanyahu",
     "CHARGES CUT", 35.2, 31.8, "BBC"),
    (11, "Israeli strike kills senior Hamas security chief and family in Gaza",
     "7 DEAD", 34.5, 31.5, "BBC"),
    (12, "North Korea expels Swiss diplomat in sanctions row",
     "EXPELLED", 125.8, 39.0, "BBC"),
    (13, "Colombia police free 76 hostages after 17-hour supermarket siege",
     "76 FREED", -74.1, 4.7, "BBC"),
    (14, "Cairo tanker fire kills 31 on the highway",
     "31 KILLED", 31.2, 30.0, "BBC / The Hindu"),
    (15, "Hong Kong flat-block fire toll reaches 168 after renovation inferno",
     "168 DEAD", 114.2, 22.3, "BBC"),
    (16, "Macy's 100th Thanksgiving parade moved to Saturday as storm bears down",
     "100TH", -74.0, 40.7, "ABC / NY Post"),
    (17, "Steelers cut four-time MVP Aaron Rodgers after coach row",
     "4x MVP", -80.0, 40.4, "BBC"),
    (18, "Duran Duran guitarist Andy Taylor dies aged 65",
     "65", -0.1, 51.5, "BBC / The Hindu"),
    (19, "BepiColombo enters Mercury orbit after an eight-year journey",
     "8 YEARS", 8.6, 49.9, "ESA / BBC"),
    (20, "Asteroid photos show stadium-sized crater from Earth's defence test",
     "CRATER", -80.6, 28.4, "BBC / NASA"),
    (21, "First Pakistani astronaut joins China's Tiangong space station",
     "1ST", 73.1, 33.7, "BBC"),
    (22, "Xi graft probe hits a Shanghai rising star",
     "PROBE", 121.5, 31.2, "BBC"),
    (23, "India marks Constitution Day; IITs to add 6,000 AI and robotics seats",
     "6,000", 77.2, 28.6, "SelfStudy / BBC"),
    (24, "India gives Nepal a 15,000-crore aid package",
     "15,000 CR", 85.3, 27.7, "SelfStudy"),
    (25, "Bangladesh raises garment workers' minimum wage by 36%",
     "+36%", 90.4, 23.8, "SelfStudy"),
    (26, "Ramaphosa wins court battle over Farmgate impeachment threat",
     "WINS", 28.2, -25.7, "NYT / BBC"),
    (27, "Solomon Islands signs security treaty with Australia",
     "TREATY", 160.0, -9.4, "NYT"),
    (28, "Mexico probes cartel links of prosecutor who aided the CIA",
     "PROBE", -99.1, 19.4, "NYT"),
    (29, "Abrego Garcia lands in Spain, ending Trump deportation fight",
     "SPAIN", -3.7, 40.4, "BBC"),
    (30, "US Army calls Iowa explosives blast a 'huge success'",
     "SUCCESS", -93.6, 41.6, "BBC"),
    (31, "Plane crash off Mississippi coast kills six, including two children",
     "6 DEAD", -89.0, 30.2, "BBC"),
    (32, "Five Mexicans held in Nigeria over a $227m meth lab",
     "$227M", 3.4, 6.5, "BBC"),
    (33, "Nollywood star Pete Edochie dies aged 79",
     "79", 7.5, 6.4, "BBC"),
    (34, "Jolie and Pitt settle winery court battle",
     "SETTLED", -118.2, 34.1, "BBC"),
    (35, "Gordon Ramsay to host Top Gear revival",
     "HOST", -2.6, 51.5, "BBC"),
    (36, "Gukesh–Sindarov world title Game 2 ends in a 20-move draw",
     "20 MOVES", None, None, "Chess / BBC"),
    (37, "IPL auction draws 1,220 players; Sooryavanshi smashes 204 off 53",
     "1,220", -72.9, 19.1, "SelfStudy"),
    (38, "Man Utd held by Sporting amid disputed calls",
     "DRAW", -2.2, 53.5, "BBC"),
    (39, "Brazil's Wolbachia mosquitoes cut viral infections by 68%",
     "-68%", -46.6, -23.5, "StudMentor"),
    (40, "King tides flood California's coastline",
     "FLOODS", -122.4, 37.8, "BBC"),
]

# Footer strip stories 41-44 (no map pin: room on the map is for the 32 above).
FOOTER_STORIES = [
    (41, "Fed Beige Book: modest growth, wage gains, prices still biting", "Fed"),
    (42, "US 30-year mortgage hits 7.40%, highest since November 2023", "Fed"),
    (43, "Fighting in Congo forces Ebola workers to evacuate", "AP"),
    (44, "Venezuela signs $400m service deal with Shell", "Breitbart"),
]

# Map pins: story number -> (lon, lat, label dx, label dy).
PLACES = {}
for _n, _h, _f, _lon, _lat, _s in STORIES:
    if _lon is not None:
        PLACES[_n] = (_lon, _lat, 12, -12)

# Nudge a few labels off crowded spots (Europe / Gulf / US east coast).
PLACES[3] = (46.7, 24.7, 16, -16)
PLACES[1] = (50.2, 26.6, -42, -20)
PLACES[2] = (39.2, 21.5, -46, 14)
PLACES[4] = (42.9, 14.8, -40, 12)
PLACES[5] = (44.0, 56.3, 20, -20)
PLACES[6] = (37.6, 55.8, -46, -20)
PLACES[10] = (35.2, 31.8, 20, -22)
PLACES[11] = (34.5, 31.5, -48, 16)
PLACES[14] = (31.2, 30.0, 22, 18)
PLACES[15] = (114.2, 22.3, -36, -12)
PLACES[9] = (114.1, 22.5, 12, 12)
PLACES[22] = (121.5, 31.2, 12, -12)
PLACES[16] = (-74.0, 40.7, 20, -20)
PLACES[8] = (-74.0, 40.7, -50, 14)
PLACES[30] = (-93.6, 41.6, -46, -16)
PLACES[31] = (-89.0, 30.2, 20, 16)
PLACES[17] = (-80.0, 40.4, -46, -18)
PLACES[20] = (-80.6, 28.4, 18, 18)
PLACES[18] = (-0.1, 51.5, 16, -20)
PLACES[35] = (-2.6, 51.5, -46, 16)
PLACES[38] = (-2.2, 53.5, 18, -20)
PLACES[19] = (8.6, 49.9, -42, -18)
PLACES[29] = (-3.7, 40.4, -46, 14)
PLACES[40] = (-122.4, 37.8, 12, -14)
PLACES[34] = (-118.2, 34.1, -38, 12)
PLACES[28] = (-99.1, 19.4, 12, 12)
PLACES[13] = (-74.1, 4.7, -38, -12)
PLACES[39] = (-46.6, -23.5, 12, -14)
PLACES[32] = (3.4, 6.5, 12, 12)
PLACES[33] = (7.5, 6.4, -36, -12)
PLACES[26] = (28.2, -25.7, 12, -14)
PLACES[27] = (160.0, -9.4, -40, -12)
PLACES[12] = (125.8, 39.0, 12, -14)
PLACES[21] = (73.1, 33.7, 12, -14)
PLACES[23] = (77.2, 28.6, -38, 12)
PLACES[24] = (85.3, 27.7, 12, 12)
PLACES[25] = (90.4, 23.8, 12, -14)
PLACES[37] = (-72.9, 19.1, 12, -14)

LEAD = STORIES[0]
SECOND = STORIES[1]
THIRD = STORIES[2]

# Big-number feature cards (AT A GLANCE strip).
FEATURES = [
    ("$94", "Brent crude after the Ras Tanura claim"),
    ("5 JETS", "knocked out at Savasleyka air base"),
    ("76 FREED", "hostages in the Colombia siege"),
    ("168 DEAD", "in the Hong Kong tower fire"),
]

MARKETS = [
    ("BRENT", "$94+", "+6%"),
    ("TAIWAN", "-1,927", "pts"),
    ("NVIDIA", "-5%", "Wed"),
    ("US STOCKS", "DOWN", "AI fears"),
]
