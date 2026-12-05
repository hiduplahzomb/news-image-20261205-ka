#!/usr/bin/env python3
"""Draw entry.png (1024x1024) from scratch with Pillow. Build-time only.

Layout (1024x1024):
  header (dark) -> KPI strip -> 3 hero columns + big world map
  -> 14 illustrated scene panels (stories 4-17) in a 7x2 grid
  -> ALSO ON: 30 briefs (stories 18-47) in 3 columns
  -> DATE CHECK box (stories that are NOT 5 Dec)
  -> UTC timeline strip -> footer.
Every story carries a source and a status label (OFFICIAL / CONFIRMED /
REPORTED / CLAIM). No result numbers are shown for Gambia, the Women's World
Cup play-offs, Beaver Creek Super-G, NROL-132 or the Hasan execution: those
are labelled not-final / LIVE / scheduled.
Deterministic: fixed palette, fixed fonts, no timestamps, no randomness.
"""

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = "entry.png"

SERIF_B = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
SANS_B = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"

INK = (18, 18, 20)
PAPER = (250, 247, 238)
NAVY = (13, 27, 52)
NAVY2 = (24, 48, 88)
RED = (176, 32, 32)
GREEN = (27, 94, 48)
BLUE = (23, 80, 150)
AMBER = (146, 96, 0)
GREY = (90, 90, 92)
LIGHT = (233, 228, 214)
CARD = (255, 255, 255)
GOLD = (201, 162, 39)

_fcache = {}


def font(size, bold=False, serif=False):
    key = (size, bold, serif)
    if key not in _fcache:
        path = SERIF_B if serif else (SANS_B if bold else SANS)
        _fcache[key] = ImageFont.truetype(path, size)
    return _fcache[key]


def wrap(draw, text, fnt, max_w):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=fnt) <= max_w:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def text_block(draw, x, y, text, fnt, color, max_w, lh=None):
    lh = lh or int(fnt.size * 1.22)
    for ln in wrap(draw, text, fnt, max_w):
        draw.text((x, y), ln, font=fnt, fill=color)
        y += lh
    return y


def chip(draw, x, y, label, bg, fg=(255, 255, 255), size=8):
    f = font(size, bold=True)
    w = int(draw.textlength(label, font=f)) + 8
    draw.rounded_rectangle([x, y, x + w, y + size + 5], radius=3, fill=bg)
    draw.text((x + 4, y + 2), label, font=f, fill=fg)
    return w


STATUS_BG = {
    "OFFICIAL": GREEN,
    "CONFIRMED": BLUE,
    "REPORTED": AMBER,
    "CLAIM": RED,
    "LIVE": RED,
    "SCHEDULED": (96, 96, 100),
}


def status_chip(draw, x, y, status, size=8):
    return chip(draw, x, y, status, STATUS_BG.get(status, GREY), size=size)


# ---------------------------------------------------------------- data
HEROES = [
    {
        "num": "1", "scene": "stadium", "kick": "PREMIER LEAGUE",
        "title": "Chelsea 3-0 Liverpool",
        "score": "3 - 0",
        "body": ("Caicedo 17' (header, Neto corner); Barcola sent off ~60' "
                 "(2 yellows); Emegha 82', Estevao 87'. Biggest Chelsea league "
                 "win over Liverpool since 4-1 at Anfield, Oct 2005. Chelsea 6th "
                 "(22 pts); Liverpool 3rd (25 pts). Alonso beat his old club."),
        "time": "Stamford Bridge", "status": "OFFICIAL", "src": "Reuters",
    },
    {
        "num": "2", "scene": "tanker", "kick": "GULF OF OMAN",
        "title": "Tanker hit, crew safe",
        "score": "04:56 UTC",
        "body": ("Indian-flagged MT Desh Viraat, 33 Indian crew, all safe. Hit by "
                 "an unknown projectile 18 nm east of Fujairah; fire out. UKMTO "
                 "reported a 4th incident ~12:13 UTC; 3 crew taken to hospital. "
                 "No one claimed the attack."),
        "time": "18 nm E of Fujairah", "status": "CONFIRMED", "src": "Reuters + UKMTO",
    },
    {
        "num": "3", "scene": "forum", "kick": "DOHA FORUM — DAY 1",
        "title": "Doha Forum opens",
        "score": "6,750 people",
        "body": ("Sheraton Grand Doha, 'Redefining Global Trust', ~6,750 people, "
                 "126 countries. Guterres (farewell): condemned collective "
                 "punishment in Gaza, West Bank violations; US-Iran top issue; "
                 "Hormuz must stay open; got the Doha Forum Award from Emir "
                 "Tamim. Al-Sharaa: ready to sign a security deal with a new "
                 "Israeli govt if it corrects Netanyahu's errors, holding to "
                 "the 1974 deal; Israel must quit land taken since Dec 2024."),
        "time": "Sheraton Grand Doha", "status": "CONFIRMED", "src": "AP + QNA",
    },
]

PANELS = [
    {"num": 4, "scene": "cricket", "title": "Sixers win WBBL final",
     "body": ("Sydney Sixers 124/9 beat Perth Scorchers 123/9 by 1 wicket, "
              "1 ball left at North Sydney Oval. Gardner 40 & 3-15: Player of "
              "the Match and of the Tournament. Sixers' 3rd WBBL title, first "
              "in 9 years."),
     "time": "North Sydney Oval", "status": "OFFICIAL", "src": "cricket.com.au"},
    {"num": 5, "scene": "f1", "title": "Hadjar takes first F1 pole",
     "body": ("Isack Hadjar (Red Bull) took his first pole, 1:23.956, fastest "
              "in Q1, Q2 and Q3 at Abu Dhabi. Antonelli (Mercedes, 2026 world "
              "champion) +0.117; Russell +0.204; Verstappen 4th. Race Sunday "
              "6 Dec."),
     "time": "Qualifying, Abu Dhabi", "status": "OFFICIAL", "src": "Formula1.com + FIA"},
    {"num": 6, "scene": "mine", "title": "Siege at Reko Diq mine",
     "body": ("BLF militants hit the copper-gold mine camp before dawn in "
              "Balochistan. 5 dead (4 civilians, 1 security; 3 militants "
              "killed). 950 camp people were rescued, but ~30 hostages "
              "incl. 2 Australians are still held; rescue operation still "
              "running."),
     "time": "Before dawn, Balochistan", "status": "CONFIRMED", "src": "AP + Reuters"},
    {"num": 7, "scene": "convoy", "title": "Machado convoy attacked",
     "body": ("On a pilgrimage to Guanare, the convoy was pelted with stones, "
              "bottles and sticks by a pro-government group at the "
              "Lara-Portuguesa border; mirrors and windows smashed, no one "
              "hurt. ~400 government supporters blocked a park gate. Arrival "
              "at the basilica not confirmed."),
     "time": "Lara-Portuguesa border", "status": "CONFIRMED", "src": "Reuters"},
    {"num": 8, "scene": "kyiv", "title": "Russia hits Kyiv, Kaniv",
     "body": ("Overnight into the morning: 123 drones and 25 cruise missiles, "
              "all shot down, plus ballistic missiles. 7 killed, 57 hurt "
              "across Ukraine; the Dnipro dam at Kaniv was targeted. Zelensky "
              "announced it in the morning on Telegram."),
     "time": "Overnight to morning", "status": "CONFIRMED", "src": "Reuters"},
    {"num": 9, "scene": "court", "title": "Hasan execution scheduled",
     "body": ("US District Judge Mattivi denied the second emergency plea "
              "(habeas, stay, extension to 1 Jun 2027) at 15:17 UTC; lawyers "
              "appealed to the 10th Circuit; the case returned to the Supreme "
              "Court 17:40 UTC. Firing squad scheduled 19:00 UTC, after the "
              "cut-off. First US military execution since 1961."),
     "time": "Ruling 15:17 UTC", "status": "CONFIRMED", "src": "USA Today"},
    {"num": 10, "scene": "vote", "title": "Gambia votes — no result yet",
     "body": ("Polls open 08:00-17:00 GMT, then closed. ~1.15m voters, 1,773 "
              "stations, 7 candidates; incumbent Barrow seeks a third term; "
              "marble-into-drum voting. Early results expected 21:00 GMT; IEC "
              "announcement Sunday. NO OFFICIAL RESULT before the cut-off — "
              "no result figures shown."),
     "time": "08:00-17:00 GMT", "status": "CONFIRMED", "src": "Reuters"},
    {"num": 11, "scene": "bitcoin", "title": "Bitcoin crashes 11.3%",
     "body": ("Bitcoin ~$44,585 at 17:55 UTC, down 11.3% on the day; ETH "
              "$1,369, down 11.8%; SOL ~$57; XRP $0.72. Total crypto market "
              "~$1.69tn; liquidations ~$4.06bn. Fear & Greed 8-9, Extreme Fear."),
     "time": "17:55 UTC", "status": "CONFIRMED", "src": "Market data"},
    {"num": 12, "scene": "quake", "title": "M6.1 quake, East Pacific",
     "body": ("M6.1 on the East Pacific Rise at 05:49 UTC, 56.1S 124.4W, "
              "10 km deep. PAGER green; no tsunami, no casualties, no damage. "
              "The biggest quake of the day."),
     "time": "05:49 UTC", "status": "OFFICIAL", "src": "USGS"},
    {"num": 13, "scene": "hospital", "title": "Measles toll in Bangladesh",
     "body": ("DGHS update 5 Dec: 5 children died with measles symptoms in "
              "24 hours to 08:00; total deaths 1,414; 867 new suspected cases. "
              "272,108 suspected and 27,128 confirmed since 15 March."),
     "time": "Update 5 Dec, 08:00", "status": "OFFICIAL", "src": "DGHS via TBS News"},
    {"num": 14, "scene": "forest", "title": "Trump renames forest 'John Wayne'",
     "body": ("Trump signed the 'John Wayne' executive order at 01:40 UTC: "
              "San Bernardino National Forest becomes John Wayne National "
              "Forest; Santiago Peak becomes John Wayne Peak. Signed at the "
              "Reagan National Defense Forum, Simi Valley."),
     "time": "01:40 UTC", "status": "OFFICIAL", "src": "White House"},
    {"num": 15, "scene": "zcash", "title": "Zcash fades after rally",
     "body": ("Zcash $829.15 at 17:49 UTC, down 8.03% on the day (open "
              "$901.56, high $984.18). The ~27% surge to $900-984 happened "
              "3-4 Dec on the Bonsai proposal; 5 Dec was a correction down, "
              "not a rally continuation."),
     "time": "17:49 UTC", "status": "CONFIRMED", "src": "Finnhub"},
    {"num": 16, "scene": "lyon", "title": "Lyon lights up, metro strikes",
     "body": ("Fete des Lumieres opened at 18:00 UTC sharp, 27th edition, 27 "
              "installations, 5-8 Dec. Lyon metro strike on opening day: Line "
              "B closed all day, Line A from 14:30, Line D from 17:15, ~30 bus "
              "routes stopped. The festival was not cancelled."),
     "time": "18:00 UTC", "status": "CONFIRMED", "src": "Visit Lyon + TCL"},
    {"num": 17, "scene": "rugby", "title": "SVNS Cape Town, day 1",
     "body": ("Men: USA 22-17 FRA, FIJ 12-7 NZL, ARG 26-0 ESP, RSA 19-12 AUS, "
              "NZL 38-12 USA, FRA 26-19 FIJ, ESP 0-12 AUS, RSA 33-7 ARG, FIJ "
              "19-10 USA. Women: USA 26-12 CAN, FRA 26-12 JPN, AUS 42-5 FIJ, "
              "NZL 14-5 ESP, FRA 35-24 CAN, USA 38-15 JPN, FIJ 26-10 ESP, NZL "
              "32-12 USA, JPN 26-19 CAN."),
     "time": "Day 1, Cape Town", "status": "OFFICIAL", "src": "SuperSport"},
]

ALSO = [
    (18, "NBA Cup QF: Spurs beat Mavericks 129-122.", "CONFIRMED"),
    (19, "NBA Cup QF: Hawks beat 76ers 107-98.", "CONFIRMED"),
    (20, "Quake M4.7 off Timor-Leste 03:36 UTC, no tsunami.", "OFFICIAL", "USGS"),
    (21, "Quake M4.9 off Tonga 04:15 UTC, 77 km ESE Pangai.", "OFFICIAL", "USGS"),
    (22, "Quake M4.1 Catanduanes, Philippines 04:00 UTC.", "OFFICIAL", "PHIVOLCS"),
    (23, "Quake M4.7 S Sandwich Is. 09:17 UTC, 116 km deep.", "OFFICIAL", "USGS"),
    (24, "Quake M4.9 Kamchatka, Russia 13:56 UTC.", "OFFICIAL", "USGS"),
    (25, "Quake M3.3 Manhattan Beach CA ~15:15 UTC.", "CONFIRMED", "USGS"),
    (26, "Heavy-rain warning S Thailand, flash-flood risk.", "OFFICIAL", "Thai Met Dept"),
    (27, "TSMC denies extra $100B Arizona claim; part of $265B.", "CONFIRMED", "Reuters"),
    (28, "Thailand National Day & Father's Day; 10 yrs since Bhumibol.", "OFFICIAL"),
    (29, "Cricket WCQ: UAE beat Jersey by 8 wkts (105; 106/2).", "OFFICIAL", "ICC"),
    (30, "Kuwait's first-ever ODI win: beat Canada by 3 wkts.", "OFFICIAL", "ICC"),
    (31, "Sheffield Shield: Victoria beat Queensland, inns & 118.", "OFFICIAL", "ESPNcricinfo"),
    (32, "PL: Villa 3-3 Palace; Hull 2-0 B'mouth; Leeds 2-1 Ipswich.", "OFFICIAL"),
    (33, "La Liga: Rayo Vallecano 2-1 Levante.", "REPORTED"),
    (34, "World Bank targets $100B package for poorest nations.", "OFFICIAL", "Reuters"),
    (35, "Shkreli P = BQP proof claim rebutted by OpenAI researchers.", "CLAIM", "The Decoder"),
    (36, "Musk & CZ backed Bitcoin on X: 'will stay', 'future is good'.", "CONFIRMED", "X posts"),
    (37, "Gold $3,795/oz +1.88% safe haven; silver $46.35.", "CONFIRMED"),
    (38, "Int'l Volunteer Day & World Soil Day (UN); Walt Disney born 125 yrs ago.", "OFFICIAL"),
    (39, "US storms: Colorado Winter Storm Warning; Dallas tornado risk L3.", "OFFICIAL", "NWS + SPC"),
    (40, "Florida: record Dec heat ~85F Orlando; dense fog in the morning.", "OFFICIAL", "NWS"),
    (41, "Science: 'unbreakable' bubbles stable 72h+; new fuel-cell rule.", "REPORTED", "PNAS"),
    (42, "Women's WC play-offs LIVE: Ireland 1-0 Poland HT; England 1-0 Ukraine.", "LIVE", "Sportradar"),
    (43, "Men's Super-G Beaver Creek from 17:30 UTC — RUNNING, no winner yet.", "OFFICIAL", "FIS schedule"),
    (44, "SpaceX Falcon 9 NROL-132 SCHEDULED 19:48 UTC, Vandenberg.", "CONFIRMED", "Schedule"),
    (45, "Iconic Summit III in Miami aboard Icon of the Seas — outcome not yet reported.", "SCHEDULED"),
    (46, "Iran claims F-16 friendly fire (IRIB); Trump: pilot 'in great shape'.", "CLAIM", "IRIB + Military.com"),
    (47, "Econ: German construction PMI 42.6; Eurozone 42.6; UK 43.0; EZ retail +0.4%.", "REPORTED"),
]

DECOYS = [
    "Buffett died 1 Dec, age 96",
    "Caine died 1 Dec, age 93",
    "Mauritania boat sank 1 Dec: 395 aboard, 224 dead",
    "Trump 63 pardons: 3 Dec",
    "Corum quake M5.5: 3 Dec",
    "F-16 jet downed: 4 Dec (5 Dec: only Trump words + Iran claim)",
    "US nonfarm payrolls -6,000: 4 Dec",
    "Bolton sentenced 6 months: 4 Dec",
    "F1 Abu Dhabi GP race: 6 Dec, not 5 Dec",
]

TIMELINE = [
    ("00:00", "Thailand National Day"),
    ("01:40", "'John Wayne' EO signed"),
    ("03:36", "Quake M4.7 Timor-Leste"),
    ("04:56", "Tanker hit, Gulf of Oman"),
    ("05:49", "Quake M6.1 E Pacific"),
    ("08:00", "Gambia polls open"),
    ("12:13", "UKMTO 4th incident"),
    ("15:17", "Hasan plea denied"),
    ("17:49", "Zcash $829.15"),
    ("17:55", "Bitcoin ~$44,585"),
    ("18:00", "Lyon lights open"),
    ("19:00", "Firing squad SCHED."),
    ("19:48", "NROL-132 SCHED."),
    ("21:00", "Gambia results expected"),
]


# ---------------------------------------------------------------- scenes
def _sky(draw, x, y, w, h, top, bot):
    for i in range(h):
        t = i / max(h - 1, 1)
        c = tuple(int(top[k] + (bot[k] - top[k]) * t) for k in range(3))
        draw.line([(x, y + i), (x + w, y + i)], fill=c)


def _ground(draw, x, y, w, h, color):
    draw.rectangle([x, y, x + w, y + h], fill=color)


def _crowd(draw, x, y, n, color, r=2):
    import math
    for i in range(n):
        cx = x + (i * 13) % 120 + 6
        cy = y + (i // 9) * 7
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=color)


def scene(draw, key, x, y, w, h):
    """Draw a recognisable illustrated scene filling the box (x,y,w,h)."""
    gx = x + w
    gy = y + h
    if key == "stadium":
        _sky(draw, x, y, w, h, (28, 52, 96), (90, 140, 190))
        draw.ellipse([x + w * 0.18, y + 4, x + w * 0.82, y + 26], outline=(255, 255, 255), width=2)
        for i in range(9):
            draw.line([(x + 6 + i * 15, y + 26), (x + 6 + i * 15, y + 34)], fill=(255, 255, 255))
        _ground(draw, x, y + 34, w, h - 34, (34, 128, 62))
        draw.line([(x + 8, y + h - 14), (gx - 8, y + h - 14)], fill=(255, 255, 255), width=2)
        draw.ellipse([x + w // 2 - 14, y + h - 26, x + w // 2 + 14, y + h - 2], outline=(255, 255, 255), width=2)
        draw.ellipse([x + 20, y + h - 22, x + 28, y + h - 14], fill=(255, 255, 255))
        draw.ellipse([gx - 28, y + h - 22, gx - 20, y + h - 14], fill=(220, 40, 40))
    elif key == "tanker":
        _sky(draw, x, y, w, h, (240, 150, 60), (120, 60, 40))
        _ground(draw, x, y + h - 16, w, 16, (16, 60, 110))
        draw.rectangle([x + 18, y + h - 34, gx - 18, y + h - 18], fill=(40, 40, 46))
        draw.rectangle([x + w // 2 - 6, y + h - 52, x + w // 2 + 6, y + h - 34], fill=(200, 200, 205))
        for cx, cy, r, c in [(x + 34, y + 12, 9, (255, 200, 40)), (x + 48, y + 6, 12, (255, 120, 20)),
                             (x + 62, y + 14, 7, (255, 220, 90)), (gx - 40, y + 10, 8, (255, 140, 30))]:
            draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=c)
        draw.polygon([(x + 30, y + h - 34), (x + 44, y + 2), (x + 58, y + h - 34)], fill=(255, 170, 30))
    elif key == "forum":
        _sky(draw, x, y, w, h, (60, 40, 90), (150, 110, 160))
        draw.rectangle([x + 10, y + 22, gx - 10, gy - 6], fill=(70, 50, 95))
        for i in range(5):
            draw.rectangle([x + 16 + i * 24, y + 28, x + 30 + i * 24, y + 44], fill=(255, 214, 90))
        draw.polygon([(x + w // 2 - 26, y + h - 22), (x + w // 2 + 26, y + h - 22),
                      (x + w // 2 + 18, y + h - 8), (x + w // 2 - 18, y + h - 8)], fill=(200, 170, 90))
        draw.rectangle([x + w // 2 - 3, y + h - 44, x + w // 2 + 3, y + h - 22], fill=(220, 220, 220))
        draw.ellipse([x + w // 2 - 6, y + h - 52, x + w // 2 + 6, y + h - 42], fill=(240, 200, 160))
        _crowd(draw, x + 8, gy - 16, 9, (255, 255, 255))
    elif key == "cricket":
        _sky(draw, x, y, w, h, (120, 190, 235), (210, 235, 250))
        draw.ellipse([x + w - 26, y + 4, x + w - 8, y + 22], fill=(255, 230, 120))
        _ground(draw, x, y + 26, w, h - 26, (52, 150, 70))
        draw.ellipse([x + 8, y + 30, gx - 8, gy - 6], outline=(255, 255, 255), width=2)
        draw.rectangle([x + w // 2 - 7, y + 30, x + w // 2 + 7, gy - 8], fill=(214, 190, 140))
        for sx in (x + w // 2 - 12, x + w // 2 + 12):
            for k in range(3):
                draw.line([(sx + k * 3, y + 32), (sx + k * 3, y + 40)], fill=(255, 230, 90), width=1)
        draw.ellipse([x + 24, y + h - 20, x + 32, y + h - 12], fill=(255, 255, 255))
        draw.ellipse([gx - 32, y + h - 20, gx - 24, y + h - 12], fill=(30, 30, 30))
    elif key == "f1":
        _sky(draw, x, y, w, h, (30, 30, 44), (80, 80, 110))
        draw.rectangle([x, y + h - 22, gx, gy], fill=(60, 60, 66))
        draw.line([(x, y + h - 22), (gx, y + h - 22)], fill=(255, 255, 255), width=2)
        for i in range(6):
            draw.rectangle([x + 8 + i * 22, y + h - 34, x + 19 + i * 22, y + h - 24],
                           fill=(255, 255, 255) if i % 2 == 0 else (20, 20, 20))
        draw.rectangle([x + 30, y + 12, x + 78, y + 24], fill=(220, 30, 30))
        draw.ellipse([x + 38, y + 22, x + 46, y + 30], fill=(20, 20, 20))
        draw.ellipse([x + 62, y + 22, x + 70, y + 30], fill=(20, 20, 20))
        draw.rectangle([x + 92, y + 18, x + 128, y + 28], fill=(20, 120, 220))
        draw.ellipse([x + 98, y + 26, x + 106, y + 34], fill=(20, 20, 20))
        draw.ellipse([x + 116, y + 26, x + 124, y + 34], fill=(20, 20, 20))
    elif key == "mine":
        _sky(draw, x, y, w, h, (210, 170, 110), (150, 100, 60))
        draw.polygon([(x, gy), (x + 30, y + 10), (x + 60, gy)], fill=(120, 85, 50))
        draw.polygon([(x + 45, gy), (x + 85, y + 4), (x + 125, gy)], fill=(100, 70, 40))
        _ground(draw, x, gy - 12, w, 12, (90, 64, 36))
        draw.rectangle([x + w // 2 - 16, gy - 30, x + w // 2 + 16, gy - 12], fill=(30, 30, 32))
        draw.polygon([(x + w // 2 - 16, gy - 30), (x + w // 2, gy - 40), (x + w // 2 + 16, gy - 30)], fill=(50, 50, 54))
        draw.rectangle([x + 12, gy - 24, x + 34, gy - 14], fill=(230, 180, 40))
        draw.ellipse([x + 16, gy - 15, x + 21, gy - 10], fill=(20, 20, 20))
        draw.ellipse([x + 27, gy - 15, x + 32, gy - 10], fill=(20, 20, 20))
    elif key == "convoy":
        _sky(draw, x, y, w, h, (200, 220, 240), (240, 235, 215))
        draw.rectangle([x, y + 8, x + 34, y + 34], fill=(200, 190, 160))
        draw.polygon([(x + 4, y + 8), (x + 17, y - 2), (x + 30, y + 8)], fill=(160, 60, 50))
        _ground(draw, x, y + 34, w, h - 34, (90, 90, 94))
        draw.line([(x, y + h - 10), (gx, y + h - 10)], fill=(255, 220, 60), width=2)
        for cx in (x + 26, x + 62, x + 98):
            draw.rectangle([cx, y + h - 28, cx + 26, y + h - 16], fill=(30, 90, 160))
            draw.ellipse([cx + 5, y + h - 17, cx + 10, y + h - 12], fill=(20, 20, 20))
            draw.ellipse([cx + 17, y + h - 17, cx + 22, y + h - 12], fill=(20, 20, 20))
        _crowd(draw, x + 8, y + 40, 6, (40, 40, 40))
    elif key == "kyiv":
        _sky(draw, x, y, w, h, (20, 24, 48), (70, 60, 90))
        for bx, bh in [(x + 6, 26), (x + 26, 36), (x + 50, 22), (x + 74, 32), (x + 98, 26)]:
            draw.rectangle([bx, gy - bh, bx + 20, gy], fill=(16, 16, 22))
            for wy in range(gy - bh + 4, gy - 4, 7):
                draw.rectangle([bx + 4, wy, bx + 8, wy + 3], fill=(255, 214, 90))
        for cx, cy, r in [(x + 40, y + 12, 9), (x + 100, y + 8, 11), (x + 118, y + 20, 7)]:
            draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 170, 30))
            draw.ellipse([cx - r // 2, cy - r // 2, cx + r // 2, cy + r // 2], fill=(255, 230, 120))
        for dx, dy in [(x + 60, y + 6), (x + 84, y + 14), (x + 22, y + 18)]:
            draw.ellipse([dx - 2, dy - 2, dx + 2, dy + 2], fill=(255, 255, 255))
    elif key == "court":
        _sky(draw, x, y, w, h, (200, 205, 215), (235, 232, 222))
        draw.rectangle([x + 14, y + 18, gx - 14, y + 26], fill=(210, 200, 170))
        draw.polygon([(x + 10, y + 18), (x + w // 2, y + 4), (gx - 10, y + 18)], fill=(190, 175, 140))
        for cx in (x + 24, x + 52, x + 80, x + 108):
            draw.rectangle([cx, y + 26, cx + 8, gy - 10], fill=(230, 222, 200))
        _ground(draw, x, gy - 10, w, 10, (120, 110, 95))
        draw.rectangle([x + w // 2 - 22, gy - 26, x + w // 2 + 22, gy - 20], fill=(120, 80, 40))
        draw.rectangle([x + w // 2 - 3, gy - 34, x + w // 2 + 3, gy - 26], fill=(90, 60, 30))
    elif key == "vote":
        _sky(draw, x, y, w, h, (140, 200, 240), (220, 240, 250))
        _ground(draw, x, y + 34, w, h - 34, (190, 180, 150))
        draw.rectangle([x + w // 2 - 18, y + 30, x + w // 2 + 18, gy - 8], fill=(180, 60, 50))
        draw.rectangle([x + w // 2 - 18, y + 30, x + w // 2 + 18, y + 38], fill=(120, 30, 30))
        draw.ellipse([x + w // 2 - 4, y + 24, x + w // 2 + 4, y + 32], fill=(255, 255, 255))
        for cx, cy in [(x + 22, y + 44), (x + 40, y + 38), (gx - 40, y + 38), (gx - 22, y + 44)]:
            draw.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill=(40, 90, 160))
        draw.ellipse([x + 18, y + 12, x + 30, y + 24], fill=(255, 255, 255))
        draw.ellipse([gx - 30, y + 10, gx - 18, y + 22], fill=(255, 255, 255))
    elif key == "bitcoin":
        _sky(draw, x, y, w, h, (16, 22, 38), (40, 50, 80))
        pts = [(x + 6, y + 12), (x + 30, y + 16), (x + 52, y + 10), (x + 74, y + 26),
               (x + 96, y + 34), (x + 118, y + 48)]
        draw.line(pts, fill=(255, 70, 70), width=3)
        for px, py in pts:
            draw.ellipse([px - 2, py - 2, px + 2, py + 2], fill=(255, 200, 60))
        draw.ellipse([x + w - 34, y + 6, x + w - 10, y + 30], fill=(247, 147, 26))
        draw.text((x + w - 29, y + 9), "B", font=font(14, bold=True), fill=(255, 255, 255))
        draw.text((x + 6, gy - 14), "-11.3%", font=font(11, bold=True), fill=(255, 90, 90))
    elif key == "quake":
        _sky(draw, x, y, w, h, (90, 120, 160), (180, 200, 220))
        _ground(draw, x, y + 36, w, h - 36, (120, 95, 65))
        draw.line([(x + 20, y + 36), (x + 40, y + 46), (x + 62, y + 40), (x + 84, y + 52), (x + 104, y + 44), (gx - 10, y + 50)],
                  fill=(40, 30, 20), width=2)
        draw.rectangle([x + 8, y + 8, gx - 8, y + 30], fill=(255, 255, 255))
        qp = [(x + 12, y + 20), (x + 26, y + 20), (x + 32, y + 12), (x + 38, y + 26), (x + 46, y + 20),
              (x + 62, y + 20), (x + 68, y + 10), (x + 74, y + 28), (x + 82, y + 20), (gx - 14, y + 20)]
        draw.line(qp, fill=(200, 30, 30), width=2)
        for wx in range(x + 10, gx - 6, 14):
            draw.arc([wx, gy - 16, wx + 12, gy - 4], 180, 360, fill=(30, 90, 160), width=2)
    elif key == "hospital":
        _sky(draw, x, y, w, h, (170, 210, 235), (230, 240, 245))
        draw.rectangle([x + 22, y + 14, gx - 22, gy - 6], fill=(245, 245, 240))
        draw.rectangle([x + w // 2 - 16, y + 4, x + w // 2 + 16, y + 36], fill=(255, 255, 255), outline=(200, 40, 40), width=2)
        draw.rectangle([x + w // 2 - 3, y + 10, x + w // 2 + 3, y + 30], fill=(200, 40, 40))
        draw.rectangle([x + w // 2 - 10, y + 17, x + w // 2 + 10, y + 23], fill=(200, 40, 40))
        for wy in (y + 42, y + 52):
            for wx in (x + 30, x + 52, x + 74, x + 96):
                draw.rectangle([wx, wy, wx + 12, wy + 6], fill=(120, 180, 220))
        _ground(draw, x, gy - 6, w, 6, (90, 140, 90))
    elif key == "forest":
        _sky(draw, x, y, w, h, (140, 190, 235), (225, 235, 240))
        draw.polygon([(x, y + 30), (x + 40, y + 2), (x + 80, y + 30)], fill=(140, 150, 165))
        draw.polygon([(x + 8, y + 30), (x + 40, y + 6), (x + 72, y + 30)], fill=(245, 248, 250))
        _ground(draw, x, y + 30, w, h - 30, (34, 110, 55))
        for tx in (x + 16, x + 52, x + 88, x + 118):
            draw.polygon([(tx, y + 34), (tx + 8, y + 14), (tx + 16, y + 34)], fill=(16, 90, 40))
            draw.rectangle([tx + 6, y + 34, tx + 10, y + 42], fill=(110, 75, 40))
        draw.rectangle([x + w - 44, y + 40, x + w - 8, gy - 8], fill=(120, 85, 45))
        draw.text((x + w - 42, y + 42), "JOHN", font=font(7, bold=True), fill=(255, 255, 255))
        draw.text((x + w - 42, y + 50), "WAYNE", font=font(7, bold=True), fill=(255, 255, 255))
    elif key == "zcash":
        _sky(draw, x, y, w, h, (20, 26, 44), (50, 60, 95))
        pts = [(x + 6, y + 40), (x + 30, y + 34), (x + 52, y + 18), (x + 74, y + 12),
               (x + 96, y + 26), (x + 118, y + 44)]
        draw.line(pts, fill=(255, 210, 60), width=3)
        for px, py in pts:
            draw.ellipse([px - 2, py - 2, px + 2, py + 2], fill=(255, 255, 255))
        draw.ellipse([x + 8, y + 6, x + 32, y + 30], fill=(220, 200, 90))
        draw.text((x + 14, y + 9), "Z", font=font(14, bold=True), fill=(30, 30, 30))
        draw.text((x + 44, gy - 14), "-8.0%", font=font(11, bold=True), fill=(255, 120, 120))
    elif key == "lyon":
        _sky(draw, x, y, w, h, (18, 20, 55), (60, 50, 110))
        for bx, bw, bh, c in [(x + 6, 26, 30, (255, 190, 60)), (x + 36, 30, 40, (90, 200, 255)),
                              (x + 70, 26, 34, (255, 120, 180)), (x + 100, 30, 44, (120, 255, 150))]:
            draw.rectangle([bx, gy - bh, bx + bw, gy], fill=(25, 25, 45))
            for wy in range(gy - bh + 4, gy - 4, 8):
                for wx in range(bx + 4, bx + bw - 4, 8):
                    draw.rectangle([wx, wy, wx + 3, wy + 3], fill=c)
        draw.ellipse([x + w // 2 - 8, y + 4, x + w // 2 + 8, y + 20], fill=(255, 230, 120))
    elif key == "rugby":
        _sky(draw, x, y, w, h, (110, 180, 230), (200, 230, 245))
        _ground(draw, x, y + 22, w, h - 22, (46, 140, 66))
        draw.line([(x + 10, y + 30), (gx - 10, y + 30)], fill=(255, 255, 255), width=2)
        draw.line([(x + w // 2, y + 22), (x + w // 2, gy - 4)], fill=(255, 255, 255), width=2)
        draw.ellipse([x + w // 2 - 3, y + 34, x + w // 2 + 3, y + 40], fill=(150, 80, 30))
        for px, py, c in [(x + 24, y + 40, (255, 255, 255)), (x + 52, y + 48, (220, 30, 30)),
                          (x + 84, y + 38, (30, 60, 200)), (gx - 30, y + 46, (255, 220, 40))]:
            draw.ellipse([px - 4, py - 4, px + 4, py + 4], fill=c)
            draw.rectangle([px - 1, py + 4, px + 1, py + 12], fill=c)


# ---------------------------------------------------------------- world map
CONTINENTS = [
    [(-168, 66), (-140, 70), (-125, 72), (-110, 68), (-95, 80), (-80, 73), (-65, 60), (-55, 47),
     (-70, 42), (-75, 35), (-80, 26), (-85, 30), (-90, 21), (-97, 16), (-105, 20), (-115, 30),
     (-125, 40), (-140, 60), (-155, 58), (-165, 60)],
    [(-80, 10), (-77, 4), (-80, -5), (-81, -15), (-75, -20), (-70, -25), (-65, -35), (-60, -40),
     (-55, -35), (-50, -30), (-40, -20), (-35, -8), (-45, 0), (-55, 5), (-65, 10), (-75, 12)],
    [(-10, 36), (-9, 43), (-2, 48), (0, 50), (5, 53), (8, 57), (10, 59), (18, 56), (21, 55),
     (24, 58), (28, 60), (30, 62), (30, 70), (25, 71), (18, 69), (12, 65), (5, 60), (5, 58),
     (0, 52), (-5, 50), (-10, 44), (-10, 37)],
    [(-17, 15), (-16, 25), (-10, 31), (-5, 35), (10, 37), (20, 32), (30, 31), (32, 28), (35, 22),
     (38, 18), (43, 11), (48, 10), (51, 12), (44, 2), (40, -5), (38, -15), (35, -22), (32, -28),
     (28, -33), (20, -35), (16, -28), (13, -18), (12, -6), (9, 4), (0, 6), (-8, 5), (-13, 8), (-17, 12)],
    [(30, 70), (40, 68), (50, 69), (60, 70), (70, 72), (80, 73), (90, 75), (100, 77), (110, 74),
     (120, 73), (130, 72), (140, 72), (150, 70), (160, 68), (170, 66), (178, 65), (170, 60),
     (162, 56), (158, 52), (150, 59), (142, 55), (140, 50), (135, 45), (130, 42), (127, 40),
     (122, 38), (120, 32), (122, 28), (118, 25), (110, 20), (108, 15), (105, 10), (100, 8),
     (98, 12), (95, 16), (92, 21), (90, 22), (86, 20), (82, 17), (78, 10), (76, 8), (72, 20),
     (68, 22), (65, 25), (62, 25), (58, 26), (55, 26), (52, 28), (50, 29), (48, 30), (45, 32),
     (42, 35), (40, 38), (36, 36), (33, 36), (30, 36), (28, 40), (28, 45), (30, 50), (30, 60)],
    [(113, -22), (114, -30), (115, -35), (120, -34), (125, -32), (130, -32), (135, -35), (138, -38),
     (142, -38), (146, -39), (150, -37), (153, -32), (153, -27), (150, -23), (146, -19), (142, -15),
     (142, -11), (137, -12), (135, -15), (132, -12), (130, -13), (126, -14), (122, -17), (118, -20), (114, -22)],
]

# (lon, lat, panel number, pin offset dx, dy)
PINS = [
    (151, -34, "4", 0, 0), (54, 24, "5", 9, -7), (66, 29, "6", 11, 5),
    (-66, 10, "7", 0, 0), (30, 50, "8", -7, -9), (-95, 39, "9", 0, 0),
    (-16, 13, "10", 0, 0), (-74, 41, "11", -9, 5), (-124, -56, "12", 0, -10),
    (90, 24, "13", 9, 7), (-117, 34, "14", 0, 0), (0, 51, "15", -12, 3),
    (5, 46, "16", -13, -5), (18, -34, "17", 0, 0),
]

PIN_PLACES_1 = ("4 Sydney  5 Abu Dhabi  6 Balochistan  7 Venezuela  8 Kyiv  9 USA  "
                "10 Gambia  11 Markets")
PIN_PLACES_2 = ("12 E Pacific  13 Bangladesh  14 California  15 Markets  "
                "16 Lyon  17 Cape Town")


def draw_map(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=(255, 255, 255), outline=(120, 120, 120))
    draw.rectangle([x, y, x + w, y + 16], fill=NAVY)
    draw.text((x + 6, y + 3), "WORLD MAP — PINS MATCH PANEL NUMBERS",
              font=font(9, bold=True), fill=(255, 255, 255))
    mx, my, mw, mh = x + 2, y + 18, w - 4, h - 46
    draw.rectangle([mx, my, mx + mw, my + mh], fill=(186, 216, 236))
    for lon in range(-150, 181, 30):
        px = mx + (lon + 180) / 360 * mw
        draw.line([(px, my), (px, my + mh)], fill=(255, 255, 255), width=1)
    for lat in (-60, -30, 0, 30, 60):
        py = my + (84 - lat) / 142 * mh
        draw.line([(mx, py), (mx + mw, py)], fill=(255, 255, 255), width=1)

    def proj(lon, lat):
        return (mx + (lon + 180) / 360 * mw, my + (84 - lat) / 142 * mh)

    for poly in CONTINENTS:
        draw.polygon([proj(lo, la) for lo, la in poly], fill=(148, 178, 128),
                     outline=(110, 140, 95))
    for lon, lat, num, dx, dy in PINS:
        px, py = proj(lon, lat)
        qx, qy = px + dx, py + dy
        if dx or dy:
            draw.line([(px, py), (qx, qy)], fill=(120, 30, 30), width=1)
        draw.ellipse([qx - 7, qy - 7, qx + 7, qy + 7], fill=RED, outline=(255, 255, 255), width=1)
        f = font(7, bold=True)
        tw = draw.textlength(num, font=f)
        draw.text((qx - tw / 2, qy - 5), num, font=f, fill=(255, 255, 255))
    draw.text((x + 6, y + h - 24), PIN_PLACES_1, font=font(7), fill=(60, 60, 60))
    draw.text((x + 6, y + h - 13), PIN_PLACES_2, font=font(7), fill=(60, 60, 60))


# ---------------------------------------------------------------- layout
def card(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=CARD, outline=(150, 145, 130))


def draw_heroes(draw, y, h):
    for i, hero in enumerate(HEROES):
        x = 8 + i * 208
        w = 204
        card(draw, x, y, w, h)
        scene(draw, hero["scene"], x + 2, y + 2, w - 4, 40)
        draw.ellipse([x + 6, y + 6, x + 22, y + 22], fill=RED, outline=(255, 255, 255), width=1)
        draw.text((x + 11, y + 8), hero["num"], font=font(10, bold=True), fill=(255, 255, 255))
        yy = y + 46
        draw.text((x + 5, yy), hero["kick"], font=font(7, bold=True), fill=RED)
        yy += 11
        yy = text_block(draw, x + 5, yy, hero["title"], font(11, bold=True), INK, w - 10, lh=13)
        draw.text((x + 5, yy + 1), hero["score"], font=font(19, bold=True, serif=True), fill=NAVY)
        yy += 25
        fy = y + h - 15
        avail = fy - yy
        fnt, lh = font(8), 10
        lines = wrap(draw, hero["body"], fnt, w - 10)
        if len(lines) * lh > avail:
            fnt, lh = font(7), 9
            lines = wrap(draw, hero["body"], fnt, w - 10)
        by = yy
        for ln in lines[: max(1, avail // lh)]:
            draw.text((x + 5, by), ln, font=fnt, fill=(30, 30, 30))
            by += lh
        draw.text((x + 5, fy), hero["time"] + "  ·  " + hero["src"], font=font(7), fill=GREY)
        status_chip(draw, x + w - 62, fy - 1, hero["status"], size=7)


def draw_panels(draw, y0, row_h):
    for idx, p in enumerate(PANELS):
        col, row = idx % 7, idx // 7
        x = 8 + col * 144
        y = y0 + row * (row_h + 4)
        w = 140
        card(draw, x, y, w, row_h)
        scene(draw, p["scene"], x + 1, y + 1, w - 2, 52)
        draw.ellipse([x + 4, y + 4, x + 20, y + 20], fill=RED, outline=(255, 255, 255), width=1)
        draw.text((x + 8, y + 6), str(p["num"]), font=font(10, bold=True), fill=(255, 255, 255))
        yy = y + 56
        yy = text_block(draw, x + 5, yy, p["title"], font(10, bold=True), INK, w - 10, lh=12)
        body_y = yy + 2
        foot_y = y + row_h - 28
        avail = foot_y - body_y
        fnt = font(8)
        lh = 10
        lines = wrap(draw, p["body"], fnt, w - 10)
        if len(lines) * lh > avail:
            fnt = font(7)
            lh = 9
            lines = wrap(draw, p["body"], fnt, w - 10)
        max_lines = max(1, avail // lh)
        lines = lines[:max_lines]
        by = body_y
        for ln in lines:
            draw.text((x + 5, by), ln, font=fnt, fill=(30, 30, 30))
            by += lh
        draw.text((x + 5, y + row_h - 27), p["time"], font=font(7, bold=True), fill=(60, 60, 60))
        sw = status_chip(draw, x + 5, y + row_h - 16, p["status"], size=7)
        draw.text((x + 5 + sw + 4, y + row_h - 15), p["src"], font=font(7), fill=GREY)


def fit_text(draw, text, fnt, max_w):
    if draw.textlength(text, font=fnt) <= max_w:
        return text
    while text and draw.textlength(text + "…", font=fnt) > max_w:
        text = text[:-1].rstrip()
    return text + "…"


def draw_also(draw, y):
    draw.rectangle([8, y, 1016, y + 16], fill=NAVY2)
    draw.text((14, y + 3), "ALSO ON — STORIES 18–47 (ONE LINE EACH)",
              font=font(9, bold=True), fill=(255, 255, 255))
    draw.text((700, y + 3), "Every item: source + status", font=font(8), fill=(200, 210, 230))
    yy = y + 20
    for col in range(3):
        cx = 8 + col * 338
        for r in range(10):
            item = ALSO[col * 10 + r]
            num, txt = item[0], item[1]
            status = item[2]
            src = item[3] if len(item) > 3 else ""
            suffix = " [" + status + ((" · " + src) if src else "") + "]"
            f = font(8)
            head = "%d. %s" % (num, txt)
            if draw.textlength(head + suffix, font=font(f.size, bold=True)) > 330 and f.size == 8:
                f = font(7)
            avail = 330 - draw.textlength(suffix, font=font(f.size, bold=True))
            head = fit_text(draw, head, f, avail)
            draw.text((cx, yy + r * 13), head, font=f, fill=INK)
            draw.text((cx + draw.textlength(head, font=f), yy + r * 13), suffix,
                      font=font(f.size, bold=True), fill=STATUS_BG.get(status, GREY))


def draw_datecheck(draw, y, h):
    draw.rectangle([8, y, 1016, y + h], fill=(255, 240, 240), outline=RED, width=2)
    draw.rectangle([8, y, 1016, y + 18], fill=RED)
    draw.text((14, y + 3), "DATE CHECK — THESE ARE NOT 5 DECEMBER",
              font=font(10, bold=True), fill=(255, 255, 255))
    draw.text((640, y + 4), "Do not mistake them for 5 Dec news", font=font(8), fill=(255, 220, 220))
    for i, d in enumerate(DECOYS):
        col, row = i % 3, i // 3
        cx = 14 + col * 336
        cy = y + 24 + row * 22
        draw.text((cx, cy), "X  " + d, font=font(8, bold=True), fill=(140, 20, 20))
        draw.text((cx + 16, cy + 10), "NOT 5 DEC", font=font(7, bold=True), fill=RED)


def draw_timeline(draw, y, h):
    draw.rectangle([8, y, 1016, y + h], fill=(255, 255, 255), outline=(150, 145, 130))
    draw.text((14, y + 4), "UTC TIMELINE — SATURDAY 5 DECEMBER 2026",
              font=font(10, bold=True), fill=NAVY)
    line_y = y + 32
    draw.line([(24, line_y), (1000, line_y)], fill=NAVY, width=2)
    n = len(TIMELINE)
    for i, (t, label) in enumerate(TIMELINE):
        tx = 30 + i * (960 / (n - 1))
        draw.ellipse([tx - 3, line_y - 3, tx + 3, line_y + 3], fill=RED, outline=(255, 255, 255))
        f = font(7, bold=True)
        tw = draw.textlength(t, font=f)
        draw.text((tx - tw / 2, line_y - 11), t, font=f, fill=RED)
        lines = wrap(draw, label, font(7), 66)
        ly = line_y + 8
        for ln in lines[:2]:
            lw = draw.textlength(ln, font=font(7))
            draw.text((tx - lw / 2, ly), ln, font=font(7), fill=INK)
            ly += 9


def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    # header
    d.rectangle([0, 0, W, 76], fill=NAVY)
    d.rectangle([0, 72, W, 76], fill=GOLD)
    d.text((12, 8), "SATURDAY 5 DECEMBER 2026", font=font(30, bold=True, serif=True),
           fill=(255, 255, 255))
    d.text((12, 48), "THE WORLD IN ONE PAGE  —  47 stories, 15 regions, 14 illustrated panels",
           font=font(13, bold=True), fill=(255, 214, 90))
    d.text((830, 12), "make.fun  ·  $100 USDC", font=font(12, bold=True), fill=(255, 255, 255))
    d.text((830, 34), "News-image bounty", font=font(10), fill=(200, 210, 230))
    d.text((830, 52), "All times UTC unless noted", font=font(10), fill=(200, 210, 230))
    # KPI strip
    d.rectangle([0, 76, W, 104], fill=LIGHT)
    kpis = [("47", "STORIES"), ("3", "HEROES"), ("14", "ILLUSTRATED PANELS"),
            ("30", "ALSO ON"), ("15", "REGIONS"), ("9", "DATE-CHECK FLAGS")]
    kx = 12
    for num, lab in kpis:
        d.text((kx, 80), num, font=font(16, bold=True), fill=NAVY)
        d.text((kx + 34, 86), lab, font=font(10, bold=True), fill=(60, 60, 60))
        kx += 34 + int(d.textlength(lab, font=font(10, bold=True))) + 26
    # top: heroes + map
    draw_heroes(d, 104, 184)
    draw_map(d, 632, 104, 384, 184)
    # panels
    d.rectangle([8, 290, 1016, 306], fill=NAVY2)
    d.text((14, 293), "14 ILLUSTRATED PANELS — STORIES 4–17",
           font=font(9, bold=True), fill=(255, 255, 255))
    draw_panels(d, 310, 182)
    # also on
    draw_also(d, 680)
    # date check
    draw_datecheck(d, 834, 88)
    # timeline
    draw_timeline(d, 926, 72)
    # footer
    d.text((12, 1002), "Sources: Reuters, AP, QNA, UKMTO, USGS, PHIVOLCS, Formula1.com, FIA, cricket.com.au, USA Today,",
           font=font(7), fill=GREY)
    d.text((12, 1012), "White House, DGHS/TBS News, SuperSport, ICC, ESPNcricinfo, Finnhub, market data. All stories 5 Dec 2026 UTC unless marked LIVE / SCHEDULED / not-final.",
           font=font(7), fill=GREY)
    img.save(OUT, optimize=True)
    print("wrote %s (%dx%d)" % (OUT, W, H))


if __name__ == "__main__":
    build()
