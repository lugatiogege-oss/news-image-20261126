#!/usr/bin/env python3
"""news-image-20261126 — 'THE PLANET ON ONE SHEET', 26 Nov 2026.
Replicates the reference infographic (25 Nov edition) with a muted dark
maroon background. 1024x1024 PNG, deterministic, <= 1 MiB.
Usage: python3 draw_26.py [--dump-stories STORIES.md] [--out entry.png]
"""
import sys, os
from PIL import Image, ImageDraw, ImageFont

W = H = 1024
M = 10                       # margin
CW = W - 2 * M               # 1004 content width (reference uses ~984; we use 1004)

# ---- palette: muted dark maroon (owner: RED not brown, NOT flashy) ----
BG     = (46, 26, 30)        # #2E1A1E
BG2    = (58, 32, 36)        # slightly lighter panel
CREAM  = (245, 239, 227)     # title / headlines
GOLD   = (201, 169, 97)      # #C9A961 headers, sub-headline
GREY   = (184, 173, 156)     # description text
HAIR   = (90, 58, 62)        # hairline borders
ILL_BG = (239, 231, 211)     # illustration cream panels
INK    = (46, 26, 30)
RED    = (168, 58, 58)
BLUE   = (58, 94, 134)
TEAL   = (31, 122, 107)
ORANGE = (194, 94, 60)
GREEN  = (74, 122, 58)

# region -> (label, bar colour, kicker colour)
REGIONS = {
    "N. AMERICA":         ("N. AMERICA",         (168, 58, 58)),
    "LATIN AMERICA":      ("LATIN AMERICA",      (194, 94, 60)),
    "EUROPE":             ("EUROPE",             (58, 94, 134)),
    "MIDDLE EAST":        ("MIDDLE EAST",        (122, 34, 34)),
    "N. AFRICA":          ("N. AFRICA",          (138, 90, 46)),
    "SUB-SAHARAN AFRICA": ("SUB-SAH. AFRICA",    (122, 122, 58)),
    "SOUTH ASIA":         ("SOUTH ASIA",         (107, 122, 58)),
    "EAST & SE ASIA":     ("EAST & SE ASIA",     (31, 122, 107)),
    "OCEANIA":            ("OCEANIA",            (81, 112, 127)),
    "GLOBAL":             ("GLOBAL",             (107, 107, 107)),
}
PILL = {"OFFICIAL": (122, 34, 34), "REPORTED": (58, 94, 134), "CLAIM": (194, 94, 60)}

F = "/usr/share/fonts/truetype/liberation"
def font(name, size):
    return ImageFont.truetype(os.path.join(F, name), size)
SERIF_B  = lambda s: font("LiberationSerif-Bold.ttf", s)
SERIF_I  = lambda s: font("LiberationSerif-Italic.ttf", s)
SANS     = lambda s: font("LiberationSans-Regular.ttf", s)
SANS_B   = lambda s: font("LiberationSans-Bold.ttf", s)

# ---- story data: num, region, field, city, headline, desc, kicker, pill,
#      illo kind, lon/lat (None = no map pin), source, claim flag --------
# Top 3 (large boxes) + small boxes 4-13 carry desc/why/illo; list items 14-50
# carry city + headline only. Sources recorded in STORIES.md (dumped).
S = []
def add(n, region, field, city, headline, desc="", why="", kicker="", pill="REPORTED",
        illo=None, lon=None, lat=None, source="", claim=False):
    S.append(dict(n=n, region=region, field=field, city=city, headline=headline,
                  desc=desc, why=why, kicker=kicker or (city.upper() + " · " + field.upper()),
                  pill=pill, illo=illo, lon=lon, lat=lat, source=source, claim=claim))

# --- TOP 3 ---
add(1, "N. AMERICA", "Disaster", "US East Coast",
    "Thanksgiving storm cuts power to nearly 1m",
    "Nor'easter brings 70mph gusts and flooding; 454 flights cancelled, 2,411 delayed; Virginia, Maryland and Pennsylvania hit hardest.",
    "Holiday travel chaos on a peak day.",
    "US EAST COAST · DISASTER", "REPORTED", "storm", -75, 39.5, "Reuters")
add(2, "MIDDLE EAST", "War", "Gaza",
    "Gaza strikes kill 10; Iranian drones kill 2 in Kuwait",
    "Strikes hit Deir al-Balah, killing a Hamas deputy education minister; Iranian drones hit a Kuwait facility, killing two Rheinmetall technicians.",
    "Iran widens the war as ceasefire frays.",
    "GAZA · KUWAIT · WAR", "REPORTED", "gaza", 34.5, 31.5, "AP")
add(3, "EUROPE", "Politics", "Brussels",
    "EU splits over €45bn Ukraine loan as Le Pen looms",
    "Slovakia, Hungary and Czechia seek opt-outs; Germany scrambles to shield Kyiv's funding from a possible far-right French presidency.",
    "Kyiv's funding hangs on a divided bloc.",
    "BRUSSELS · POLITICS", "REPORTED", "eu", 4.4, 50.8, "AP / Guardian")

# --- SMALL BOXES 4-13 ---
add(4, "EUROPE", "War", "Kyiv",
    "Russian missiles hit Kyiv mall; 7 wounded",
    "Ballistic missiles hit a shopping centre and two buildings; 113 drones overnight; Kyiv warns of a new strike.",
    "", "KYIV · WAR", "REPORTED", "mall", 30.5, 50.4, "Reuters / Al Jazeera")
add(5, "OCEANIA", "Elections", "Wellington",
    "NZ election deadlocked; newcomer holds the keys",
    "National and allies take 65 of 130, one short. Wong's Opportunity Party (7 seats) will decide the government.",
    "", "WELLINGTON · ELECTIONS", "OFFICIAL", "ballot", 174.8, -41.3, "AP / Reuters")
add(6, "SUB-SAHARAN AFRICA", "Health", "Congo",
    "Congo Ebola cases pass 12,000; 5,904 dead",
    "Second-largest outbreak on record. No approved vaccine for Bundibugyo; fighting in Ituri hampers response.",
    "", "CONGO · HEALTH", "OFFICIAL", "virus", 29.5, 1.0, "DRC govt via Reuters / AP")
add(7, "MIDDLE EAST", "War", "Beirut",
    "Israeli jets strike southern Lebanon",
    "Israeli warplanes strike southern Lebanon; drones fly over Beirut and Tyre, state media report.",
    "", "BEIRUT · WAR", "REPORTED", "airstrike", 35.5, 33.9, "Al Jazeera")
add(8, "EUROPE", "Migration", "London",
    "UK net migration falls to 77,000",
    "Net migration falls to 77,000 in the year to June, ONS says — the lowest since 1997, down from 204,000.",
    "", "LONDON · MIGRATION", "REPORTED", "chart", -0.1, 51.5, "ONS / Reuters")
add(9, "EAST & SE ASIA", "Tech", "SE Asia",
    "Nvidia halts AI chip shipments to SE Asia",
    "Dell and Supermicro told to stop server shipments to four SE Asian states under new US export curbs.",
    "", "SE ASIA · TECH", "REPORTED", "chip", 103.8, 1.35, "FT via Reuters")
add(10, "N. AMERICA", "Economy", "Richmond",
    "Marlboro maker Altria eyes $30bn Imperial takeover",
    "Altria weighs a possible all-cash offer for Imperial Brands; shares up ~13%; decide by 24 Dec.",
    "", "RICHMOND · ECONOMY", "REPORTED", "deal", -77.46, 37.54, "Reuters")
add(11, "EUROPE", "Transport", "Norway",
    "Norse Atlantic grounds all flights, bankruptcy looms",
    "Budget airline halts all 26 Nov flights; bankruptcy looms unless urgent funding is found.",
    "", "NORWAY · TRANSPORT", "REPORTED", "grounded", None, None, "FlightGlobal")
add(12, "EUROPE", "Justice", "Paris",
    "Depardieu ordered to stand trial for rape",
    "French cinema star to face trial for rape and sexual assault, a Paris court rules.",
    "", "PARIS · JUSTICE", "REPORTED", "court", 2.35, 48.85, "AP")
add(13, "EAST & SE ASIA", "Disaster", "Bangkok",
    "Blast at Bangkok oil facility injures 9",
    "Large explosion and fire at a major oil facility. At least nine people are hurt.",
    "", "BANGKOK · DISASTER", "REPORTED", "refinery", 100.5, 13.75, "AP")

# --- ALSO ON 14-32 ---
add(14, "EUROPE", "Economy", "Paris", "Hernández de Cos picked as next ECB chief", source="AP")
add(15, "EUROPE", "War", "Kyiv", "Zelenskyy warns of imminent Russian strike on power grid", source="AP")
add(16, "EUROPE", "Security", "Berlin", "Germany arrests two over Iran-linked synagogue bomb plot", source="Reuters")
add(17, "EUROPE", "Defence", "London", "Babcock signs record £8.7bn submarine deal", source="Reuters")
add(18, "SUB-SAHARAN AFRICA", "Elections", "Bissau", "Guinea-Bissau junta delays elections to 2028", source="AP")
add(19, "LATIN AMERICA", "Disaster", "Havana", "Cargo ship Halima sinks off Cuba, 1 dead", source="AP")
add(20, "LATIN AMERICA", "Politics", "Mexico City", "Mexico president blasts DEA over tip lines", source="AP")
add(21, "EUROPE", "Economy", "London", "Reeves raises £26bn in taxes in Autumn Budget", source="Reuters")
add(22, "EAST & SE ASIA", "Trade", "Beijing", "China vows 'necessary measures' over US tariff plan", source="Guardian")
add(23, "EAST & SE ASIA", "Security", "Pyongyang", "Kim vows more nuclear weapons, snubs Trump", source="AP")
add(24, "SOUTH ASIA", "Environment", "Kathmandu", "Nepal launches $50m glacial-flood project", source="IANS")
add(25, "SOUTH ASIA", "Environment", "Madhya Pradesh", "India's cheetah population rises to 62", source="Deccan Chronicle")
add(26, "EAST & SE ASIA", "Culture", "Seoul", "'HOPE' wins Best Picture at Blue Dragon Awards", source="SBS Star")
add(27, "EUROPE", "Elections", "Madrid", "Spain's Sunday vote could put far right in cabinet", source="Reuters")
add(28, "EUROPE", "Disaster", "Ibiza", "Diesel tanker Med Emre capsizes, 1 dead", source="Reuters")
add(29, "EUROPE", "Transport", "Riga", "Latvia approves €175m airBaltic guarantee", source="CAPA")
add(30, "EUROPE", "Politics", "Stockholm", "Sweden Centre Party backs Kristersson", source="Reuters")
add(31, "EUROPE", "Elections", "Belgrade", "Serbia calls presidential vote for 27 Dec", source="AppiSToS")
add(32, "N. AMERICA", "Sport", "Detroit", "Bears edge Lions 39-35; Eagles rally past Cowboys 39-38", source="Facebook briefing")

# --- 37 MORE VERIFIED DISPATCHES 33-50 ---
add(33, "N. AMERICA", "Politics", "Washington", "Trump: Iran war ends 'whenever I want'", source="The Hill")
add(34, "GLOBAL", "Diplomacy", "Washington", "Trump: Putin can come to G20 if he wants", source="Reuters")
add(35, "EUROPE", "Politics", "Kyiv", "Zelensky: calling Putin 'friend' like praising Hitler", source="The Hill")
add(36, "EUROPE", "War", "Crimea", "Massive blackout cripples Crimea", source="Fox News")
add(37, "EUROPE", "Defence", "Brussels", "NATO expects US to delay Europe troop-cut decision", source="ZN.UA / LIGA.net")
add(38, "SUB-SAHARAN AFRICA", "Justice", "Nairobi", "Kenya court voids US-backed Ebola site", source="Reuters")
add(39, "N. AMERICA", "Politics", "Washington", "Trump claims 'victory at hand' in Iran war", source="Al Jazeera")
add(40, "EUROPE", "Justice", "Dublin", "Irish court blocks €1.6bn bank deal", source="Law360")
add(41, "MIDDLE EAST", "Rights", "Jerusalem", "Report: Israel 'sanctions' torture of Palestinian prisoners", source="Guardian")
add(42, "EUROPE", "Justice", "Rotterdam", "Man jailed 8 years for abusing 245 girls", source="newsbrainport")
add(43, "GLOBAL", "Labour", "Seattle", "Amazon staff to strike on Black Friday weekend", source="Sky News")
add(44, "EUROPE", "Sport", "Milan", "AC Milan fight back to beat Olympiacos 4-2", source="Reuters")
add(45, "OCEANIA", "Sport", "Melbourne", "Sinner pulls out of Australian Open", source="Deccan Chronicle")
add(46, "GLOBAL", "Environment", "Paris", "World records six days above 2°C", source="Guardian")
add(47, "SOUTH ASIA", "Politics", "Islamabad", "Pakistan protests block highways as Fazl arrest disputed", source="peekadaily")
add(48, "EUROPE", "Security", "Kyiv", "Ukraine: N. Korea halts missile shipments", source="Reuters")
add(49, "MIDDLE EAST", "War", "Riyadh", "Saudi-led coalition intercepts Houthi missiles", source="Xinhua / IANS", claim=True)
add(50, "N. AFRICA", "Justice", "Cairo", "Egypt detains driver over Cairo tanker fire", source="AP")

STATS = [
    ("1m",    "power out in Thanksgiving storm"),
    ("12,021","Ebola cases in Congo"),
    ("€45bn", "EU Ukraine loan at stake"),
    ("77,000", "UK net migration, 30-yr low"),
    ("7",     "kingmaker seats for NZ Opportunity"),
]
SUBHEAD = ("Thanksgiving storm cuts power to nearly 1m · Israeli strikes kill 10 in Gaza · "
           "EU splits over €45bn Ukraine loan")
EXCLUDED = ("25 Nov: US tariffs, Cairo fire, Bogor flood, Hamas chief, UK energy cap, Bangladesh wage, "
            "Shenzhou, Houthi Riyadh, Abrego, Miss Universe, FCC SpaceX, Hormuz tanker, WHO Haiti, "
            "Ramsay, FedEx, Nigeria UN, UN tribunal, lead-azide, Jizan · 24 Nov: Huawei, Sinner, "
            "Tidal ban, Libya vow, UK veterans, Sooryavanshi, Euclid · 23–24 Nov: India–Nepal, "
            "Vance/Rubio · 20 Nov: Chile budget, Denmark attaché · 17 Oct: Wainwright fire · "
            "24–25 Nov: Canary migrants")
SOURCES = ("Sources: Reuters, AP, BBC, Guardian, Al Jazeera, Financial Times, UN News, Xinhua, "
           "DRC health ministry, UKMTO. Every drawing original.")

# ---- count verification (the 25 Nov v6.1 build had a count-mismatch bug) ----
assert len(S) == 50, f"stories: {len(S)}"
from collections import Counter
RC, FC = Counter(s["region"] for s in S), Counter(s["field"] for s in S)
assert sum(RC.values()) == 50 and len(RC) == 10, RC
assert sum(FC.values()) == 50, FC
FIELD_ORDER = sorted(FC, key=lambda f: (-FC[f], f))

# ================= helpers =================
def text_w(draw, text, f):
    return draw.textlength(text, font=f)

def wrap(draw, text, f, width):
    """Greedy wrap to <= width px."""
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=f) <= width or not cur:
            cur = t
        else:
            lines.append(cur); cur = w
    if cur:
        lines.append(cur)
    return lines

def fit_font(draw, text, factory, width, start=12, min_size=8):
    """Shrink font until text fits width. factory is a font factory (e.g. SANS_B)."""
    size = start
    while size > min_size and draw.textlength(text, font=factory(size)) > width:
        size -= 1
    return factory(size)

def draw_lines(draw, lines, x, y, f, color, leading=None):
    leading = leading or int(f.size * 1.25)
    for ln in lines:
        draw.text((x, y), ln, font=f, fill=color)
        y += leading
    return y

def number_circle(draw, cx, cy, n, r=8, color=None, text_size=10):
    color = color or RED
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=color, outline=CREAM, width=1)
    f = SANS_B(text_size)
    t = str(n)
    tw = draw.textlength(t, font=f)
    draw.text((cx - tw / 2, cy - text_size / 2 - 1), t, font=f, fill=CREAM)

def pill(draw, x, y, text, color, size=9):
    f = SANS_B(size)
    tw = draw.textlength(text, font=f)
    w, h = int(tw) + 10, size + 7
    draw.rounded_rectangle([x, y, x + w, y + h], radius=h // 2, fill=color)
    draw.text((x + 5, y + 2), text, font=f, fill=CREAM)
    return w

def star5(draw, cx, cy, r, color):
    import math
    pts = []
    for i in range(10):
        ang = -math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * 0.4
        pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
    draw.polygon(pts, fill=color)

# ================= flat illustrations (original, PIL-drawn) =================
def illo(draw, kind, x, y, w, h):
    """Draw a flat illustration inside rect (x,y,w,h) on ILL_BG panel."""
    draw.rectangle([x, y, x + w, y + h], fill=ILL_BG)
    if kind == "storm":      # dark cloud, lightning, rain, power pole
        draw.ellipse([x + 8, y + 6, x + 70, y + 34], fill=(58, 52, 48))
        draw.ellipse([x + 40, y + 2, x + 105, y + 32], fill=(46, 42, 40))
        draw.ellipse([x + 75, y + 10, x + 130, y + 36], fill=(58, 52, 48))
        draw.polygon([(x + 62, y + 34), (x + 48, y + 66), (x + 60, y + 66),
                      (x + 50, y + 96), (x + 74, y + 60), (x + 62, y + 60)], fill=(214, 164, 60))
        for i in range(5):
            rx = x + 120 + i * 16
            draw.line([rx, y + 46, rx - 6, y + 62], fill=(120, 130, 145), width=2)
        draw.line([x + 200, y + 30, x + 200, y + h], fill=(46, 42, 40), width=5)
        draw.line([x + 176, y + 42, x + 224, y + 42], fill=(46, 42, 40), width=4)
        draw.line([x + 176, y + 42, x + 200, y + 60], fill=(90, 80, 70), width=1)
        draw.line([x + 224, y + 42, x + 200, y + 60], fill=(90, 80, 70), width=1)
        draw.polygon([(x + 240, y + h - 26), (x + 268, y + h - 26), (x + 254, y + h - 44)], fill=(90, 80, 70))
        draw.rectangle([x + 244, y + h - 26, x + 264, y + h], fill=(70, 62, 56))
    elif kind == "gaza":     # skyline, smoke plume, drone
        draw.rectangle([x, y, x + w, y + 52], fill=(232, 214, 178))
        draw.rectangle([x, y + 52, x + w, y + h], fill=(214, 190, 150))
        for bx, bw, bh in [(10, 40, 40), (58, 30, 58), (96, 44, 34), (148, 26, 48),
                           (182, 38, 28), (228, 30, 44), (266, 36, 30)]:
            draw.rectangle([x + bx, y + h - bh, x + bx + bw, y + h], fill=(70, 60, 52))
        for cx, cy, r in [(150, 30, 14), (165, 18, 18), (182, 8, 13), (196, 2, 9)]:
            draw.ellipse([x + cx - r, y + cy - r, x + cx + r, y + cy + r], fill=(120, 110, 100))
        draw.line([x + 250, y + 12, x + 290, y + 12], fill=(46, 42, 40), width=2)
        draw.line([x + 270, y + 6, x + 270, y + 18], fill=(46, 42, 40), width=2)
        draw.ellipse([x + 266, y + 8, x + 274, y + 16], fill=(46, 42, 40))
    elif kind == "eu":       # EU circle + coins + bill card
        cx, cy, r = x + 62, y + h // 2, 40
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(36, 62, 120))
        import math
        for i in range(12):
            ang = -math.pi / 2 + i * math.pi / 6
            star5(draw, cx + 28 * math.cos(ang), cy + 28 * math.sin(ang), 5, (232, 190, 90))
        for i, (ox, oy) in enumerate([(150, 62), (168, 74), (150, 86)]):
            draw.ellipse([x + ox, y + oy, x + ox + 34, y + oy + 10], fill=(214, 164, 60),
                         outline=(168, 122, 40), width=1)
        draw.rounded_rectangle([x + 205, y + 28, x + 300, y + 84], radius=6,
                               fill=(245, 240, 224), outline=(150, 130, 100), width=1)
        f = SANS_B(20)
        draw.text((x + 218, y + 36), "€45bn", font=f, fill=(168, 58, 58))
        draw.text((x + 218, y + 60), "LOAN AT RISK", font=SANS_B(9), fill=(90, 80, 70))
    elif kind == "mall":     # shopping centre + fire plume
        draw.rectangle([x, y, x + w, y + h], fill=(200, 205, 212))
        draw.rectangle([x + 18, y + 22, x + 150, y + h], fill=(58, 60, 66))
        for i in range(4):
            draw.rectangle([x + 30 + i * 30, y + 32, x + 50 + i * 30, y + 42], fill=(214, 180, 90))
        draw.polygon([(x + 108, y + 6), (x + 96, y + 30), (x + 120, y + 30)], fill=(214, 120, 50))
        for cx, cy, r in [(150, 16, 9), (162, 8, 11), (176, 18, 8)]:
            draw.ellipse([x + cx - r, y + cy - r, x + cx + r, y + cy + r], fill=(90, 85, 80))
        draw.rectangle([x + 158, y + h - 18, x + 176, y + h], fill=(46, 42, 40))
    elif kind == "ballot":   # ballot box + paper + tick
        draw.rectangle([x + 60, y + 8, x + 130, y + 44], fill=(245, 240, 224),
                       outline=(90, 80, 70), width=1)
        draw.line([x + 80, y + 8, x + 110, y + 8], fill=(46, 42, 40), width=3)
        draw.polygon([(x + 78, y + 2), (x + 92, y + 18), (x + 88, y + 18), (x + 78, y + 8)], fill=(74, 122, 58))
        draw.rectangle([x + 20, y + 34, x + 170, y + h - 6], fill=(58, 94, 134))
        draw.rectangle([x + 20, y + 34, x + 170, y + 44], fill=(36, 62, 100))
        draw.line([x + 52, y + 30, x + 138, y + 30], fill=(20, 30, 44), width=3)
    elif kind == "virus":    # spiky virus + medical cross
        cx, cy, r = x + w // 2 - 20, y + h // 2, 18
        import math
        for i in range(12):
            ang = i * math.pi / 6
            draw.line([cx + r * math.cos(ang), cy + r * math.sin(ang),
                       cx + (r + 9) * math.cos(ang), cy + (r + 9) * math.sin(ang)],
                      fill=(138, 40, 40), width=2)
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(168, 58, 58))
        draw.ellipse([cx - 8, cy - 8, cx - 2, cy - 2], fill=(200, 120, 120))
        gx, gy = x + w - 42, y + 6
        draw.ellipse([gx, gy, gx + 34, gy + 34], fill=(245, 240, 224), outline=(74, 122, 58), width=2)
        draw.rectangle([gx + 15, gy + 7, gx + 19, gy + 27], fill=(74, 122, 58))
        draw.rectangle([gx + 7, gy + 15, gx + 27, gy + 19], fill=(74, 122, 58))
    elif kind == "tanker":   # tanker + explosion + mine
        draw.rectangle([x, y, x + w, y + h], fill=(180, 195, 205))
        draw.polygon([(x + 12, y + 30), (x + 130, y + 30), (x + 118, y + 44),
                      (x + 22, y + 44)], fill=(46, 42, 40))
        draw.rectangle([x + 92, y + 18, x + 118, y + 30], fill=(90, 80, 70))
        for i in range(4):
            draw.line([x + 6, y + 48 + i * 2, x + w - 6, y + 48 + i * 2], fill=(120, 135, 150), width=1)
        import math
        ex, ey = x + 150, y + 16
        for i in range(8):
            ang = i * math.pi / 4
            draw.line([ex, ey, ex + 16 * math.cos(ang), ey + 16 * math.sin(ang)],
                      fill=(214, 120, 50), width=3)
        draw.ellipse([ex - 7, ey - 7, ex + 7, ey + 7], fill=(214, 164, 60))
    elif kind == "airstrike":  # dusk skyline, explosion burst, smoke plume
        draw.rectangle([x, y, x + w, y + h], fill=(56, 44, 50))
        for bx, bw, bh in [(6, 34, 22), (46, 26, 30), (78, 40, 18), (124, 24, 26), (154, 30, 20)]:
            draw.rectangle([x + bx, y + h - bh, x + bx + bw, y + h], fill=(28, 24, 26))
        import math
        ex, ey = x + 150, y + 20
        for i in range(8):
            ang = i * math.pi / 4
            draw.line([ex, ey, ex + 15 * math.cos(ang), ey + 15 * math.sin(ang)],
                      fill=(214, 120, 50), width=3)
        draw.ellipse([ex - 8, ey - 8, ex + 8, ey + 8], fill=(232, 190, 90))
        for cx, cy, r in [(166, 12, 6), (174, 9, 7), (182, 14, 5)]:
            draw.ellipse([x + cx - r, y + cy - r, x + cx + r, y + cy + r], fill=(130, 118, 110))
    elif kind == "chart":  # falling bar chart + red down arrow
        for bx, bh in [(24, 34), (58, 26), (92, 18), (126, 10)]:
            draw.rectangle([x + bx, y + h - 8 - bh, x + bx + 26, y + h - 8], fill=(58, 94, 134))
        draw.line([x + 12, y + h - 8, x + w - 12, y + h - 8], fill=(90, 80, 70), width=2)
        draw.line([x + 158, y + 6, x + 182, y + 34], fill=(168, 58, 58), width=3)
        draw.polygon([(x + 182, y + 34), (x + 169, y + 29), (x + 177, y + 21)], fill=(168, 58, 58))
    elif kind == "boat":     # crowded boat on waves
        draw.rectangle([x, y, x + w, y + 30], fill=(214, 200, 160))
        draw.ellipse([x + 140, y + 6, x + 168, y + 34], fill=(232, 190, 90))
        draw.rectangle([x, y + 30, x + w, y + h], fill=(70, 110, 150))
        for i in range(3):
            draw.arc([x - 10 + i * 60, y + 38, x + 50 + i * 60, y + 54], 0, 180,
                     fill=(245, 240, 224), width=2)
        draw.polygon([(x + 40, y + 28), (x + 150, y + 28), (x + 138, y + 42), (x + 52, y + 42)],
                     fill=(46, 42, 40))
        for bx in (60, 78, 96, 114, 132):
            draw.ellipse([x + bx, y + 18, x + bx + 8, y + 26], fill=(46, 42, 40))
    elif kind == "chip":     # AI chip + server
        draw.rectangle([x + 18, y + 8, x + 92, y + h - 8], fill=(28, 52, 40))
        for i in range(4):
            draw.line([x + 18, y + 16 + i * 10, x + 8, y + 16 + i * 10], fill=(214, 164, 60), width=2)
            draw.line([x + 92, y + 16 + i * 10, x + 102, y + 16 + i * 10], fill=(214, 164, 60), width=2)
        draw.rectangle([x + 34, y + 18, x + 76, y + h - 18], fill=(46, 90, 66))
        draw.text((x + 44, y + 22), "AI", font=SANS_B(14), fill=(245, 240, 224))
        for i in range(3):
            draw.rectangle([x + 116, y + 8 + i * 16, x + 178, y + 20 + i * 16],
                           fill=(58, 60, 66), outline=(120, 120, 120), width=1)
            draw.ellipse([x + 122, y + 12 + i * 16, x + 128, y + 18 + i * 16], fill=(74, 180, 100))
    elif kind == "satellite":  # Earth arc + satellites
        draw.rectangle([x, y, x + w, y + h], fill=(28, 34, 60))
        for sx, sy in [(20, 10), (60, 22), (150, 8), (180, 26), (110, 14)]:
            draw.ellipse([x + sx, y + sy, x + sx + 2, y + sy + 2], fill=(245, 240, 224))
        draw.ellipse([x - 30, y + h - 26, x + w + 30, y + h + 60], fill=(58, 94, 160))
        draw.arc([x - 30, y + h - 26, x + w + 30, y + h + 60], 180, 360, fill=(120, 160, 210), width=2)
        # clip the Earth ellipse to the panel (it must not bleed onto the kicker);
        # the ellipse is wider than the panel, so clip the full ellipse width
        draw.rectangle([x - 30, y + h, x + w + 30, y + h + 62], fill=BG)
        for sx, sy in [(36, 16), (120, 8), (160, 30)]:
            draw.rectangle([x + sx - 8, y + sy - 2, x + sx - 2, y + sy + 2], fill=(200, 200, 200))
            draw.rectangle([x + sx + 2, y + sy - 2, x + sx + 8, y + sy + 2], fill=(200, 200, 200))
            draw.rectangle([x + sx - 2, y + sy - 2, x + sx + 2, y + sy + 2], fill=(245, 240, 224))
    elif kind == "music":    # music note + AI chip crossed out
        f = SERIF_B(34)
        draw.text((x + 16, y + 6), "♪", font=f, fill=(46, 42, 40))
        draw.rectangle([x + 108, y + 10, x + 168, y + 44], fill=(58, 60, 66))
        draw.text((x + 124, y + 16), "AI", font=SANS_B(16), fill=(245, 240, 224))
        draw.ellipse([x + 100, y + 4, x + 176, y + 50], outline=(168, 58, 58), width=4)
        draw.line([x + 104, y + 46, x + 172, y + 8], fill=(168, 58, 58), width=4)
    elif kind == "deal":     # takeover: contract sheet + dollar + rising arrow + coins
        draw.rectangle([x + 12, y + 8, x + 100, y + h - 8], fill=(245, 240, 224),
                       outline=(150, 130, 100), width=1)
        draw.polygon([(x + 100, y + 8), (x + 100, y + 20), (x + 88, y + 8)], fill=(200, 185, 150))
        for i in range(3):
            draw.line([x + 20, y + 18 + i * 9, x + 80, y + 18 + i * 9], fill=(150, 140, 120), width=2)
        draw.text((x + 22, y + h - 24), "$", font=SANS_B(22), fill=(168, 58, 58))
        draw.line([x + 118, y + h - 10, x + 168, y + 12], fill=(74, 122, 58), width=3)
        draw.polygon([(x + 168, y + 12), (x + 154, y + 12), (x + 166, y + 26)], fill=(74, 122, 58))
        draw.ellipse([x + 148, y + h - 14, x + 164, y + h - 8], fill=(214, 164, 60),
                     outline=(168, 122, 40), width=1)
        draw.ellipse([x + 166, y + h - 14, x + 182, y + h - 8], fill=(214, 164, 60),
                     outline=(168, 122, 40), width=1)
    elif kind == "grounded":  # airliner + red no-fly circle
        draw.rectangle([x, y, x + w, y + h], fill=(186, 202, 218))
        for cx, cy, r in [(30, 12, 8), (160, 10, 7), (120, 42, 6)]:
            draw.ellipse([x + cx - r, y + cy - r, x + cx + r, y + cy + r], fill=(220, 228, 235))
        draw.rounded_rectangle([x + 40, y + 20, x + 150, y + 34], radius=7, fill=(245, 240, 224))
        draw.polygon([(x + 150, y + 22), (x + 168, y + 26), (x + 150, y + 32)], fill=(245, 240, 224))
        draw.polygon([(x + 48, y + 20), (x + 58, y + 8), (x + 66, y + 20)], fill=(220, 225, 230))
        draw.polygon([(x + 88, y + 34), (x + 108, y + 48), (x + 116, y + 34)], fill=(220, 225, 230))
        for wx in (60, 76, 92, 108, 124):
            draw.rectangle([x + wx, y + 24, x + wx + 6, y + 28], fill=(58, 94, 134))
        cx, cy, r = x + 102, y + 28, 26
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(168, 58, 58), width=4)
        draw.line([cx - r * 0.7, cy + r * 0.7, cx + r * 0.7, cy - r * 0.7],
                  fill=(168, 58, 58), width=4)
    elif kind == "court":    # courthouse columns + gavel
        draw.polygon([(x + 20, y + 10), (x + 95, y + 10), (x + 170, y + 10), (x + 170, y + 20),
                      (x + 20, y + 20)], fill=(90, 80, 70))
        draw.polygon([(x + 60, y + 2), (x + 130, y + 2), (x + 95, y + 10)], fill=(70, 62, 56))
        for cx in (40, 80, 120, 160):
            draw.rectangle([x + cx - 5, y + 22, x + cx + 5, y + 44], fill=(120, 110, 96))
        draw.rectangle([x + 20, y + 44, x + 170, y + 50], fill=(90, 80, 70))
        draw.rectangle([x + 70, y + 52, x + 120, y + 56], fill=(46, 42, 40))
    elif kind == "refinery":  # towers + flame + smoke
        draw.rectangle([x, y, x + w, y + h], fill=(214, 200, 170))
        for bx, bw, bh in [(16, 26, 40), (52, 20, 48), (82, 30, 34), (122, 22, 44)]:
            draw.rectangle([x + bx, y + h - bh, x + bx + bw, y + h], fill=(70, 66, 60))
        draw.polygon([(x + 145, y + 8), (x + 132, y + 30), (x + 158, y + 30)], fill=(214, 120, 50))
        draw.polygon([(x + 145, y + 16), (x + 137, y + 30), (x + 153, y + 30)], fill=(232, 190, 90))
        for cx, cy, r in [(120, 10, 9), (134, 6, 11)]:
            draw.ellipse([x + cx - r, y + cy - r, x + cx + r, y + cy + r], fill=(90, 85, 80))

# ================= layout =================
def truncate(draw, text, f, width):
    if draw.textlength(text, font=f) <= width:
        return text
    while text and draw.textlength(text + "…", font=f) > width:
        text = text[:-1]
    return text + "…"

def build_map():
    """Dotted world map in cream on BG, 300x150, from map-clean.png."""
    src = Image.open(os.path.join(os.path.dirname(__file__), "map-clean.png")).convert("L")
    small = src.resize((600, 300), Image.LANCZOS)
    binary = small.point(lambda v: 255 if v > 110 else 0)
    mask = binary.resize((300, 150), Image.NEAREST)
    m = Image.new("RGB", (300, 150), BG)
    cream = Image.new("RGB", (300, 150), (232, 220, 200))
    m.paste(cream, (0, 0), mask)
    return m

def main():
    out = "entry.png"
    if "--out" in sys.argv:
        out = sys.argv[sys.argv.index("--out") + 1]
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)

    # ---- header ----
    d.text((M, 10), "THE PLANET ON ONE SHEET", font=SERIF_B(15), fill=GOLD)
    rh = f"50 STORIES · 10 REGIONS · {len(FC)} FIELDS · ALL FIRST REPORTED THU 26 NOV 2026"
    d.text((W - M - d.textlength(rh, font=SANS_B(11)), 12), rh, font=SANS_B(11), fill=GOLD)

    # ---- title + sub-headline ----
    title = "THURSDAY, 26 NOV 2026"
    d.text(((W - d.textlength(title, font=SERIF_B(50))) / 2, 28), title,
           font=SERIF_B(50), fill=CREAM)
    d.text(((W - d.textlength(SUBHEAD, font=SERIF_I(16))) / 2, 84), SUBHEAD,
           font=SERIF_I(16), fill=GOLD)
    d.line([M, 104, W - M, 104], fill=GOLD, width=2)

    # ---- region bars ----
    y = 110
    seg = CW / 10
    for i, (reg, (label, color)) in enumerate(REGIONS.items()):
        x0 = M + i * seg
        d.rectangle([x0, y, x0 + seg - 1, y + 18], fill=color)
        t = f"{label} {RC[reg]}"
        f = fit_font(d, t, SANS_B, seg - 6, min_size=8)
        d.text((x0 + (seg - d.textlength(t, font=f)) / 2, y + 3), t, font=f, fill=CREAM)

    # ---- fields line ----
    y = 134
    fields = " · ".join(f"{f} {FC[f]}" for f in FIELD_ORDER)
    flabel = f"{len(FC)} FIELDS"
    f = fit_font(d, flabel + "  " + fields, SANS, CW, min_size=8)
    x = M
    d.text((x, y), flabel, font=SANS_B(f.size), fill=GOLD)
    x += d.textlength(flabel + "  ", font=SANS_B(f.size))
    d.text((x, y), fields, font=f, fill=CREAM)

    # ---- stat strip ----
    y = 152
    col = CW / 5
    for i, (num, label) in enumerate(STATS):
        x0 = M + i * col
        if i:
            d.line([x0, y + 2, x0, y + 28], fill=HAIR, width=1)
        nf = SANS_B(22)
        d.text((x0 + 4, y + 2), num, font=nf, fill=CREAM)
        nx = x0 + 4 + d.textlength(num, font=nf) + 6
        lw = wrap(d, label, SANS(10), x0 + col - 6 - nx)
        draw_lines(d, lw[:2], nx, y + 3, SANS(10), GREY, leading=12)

    # ---- top 3 boxes ----
    y = 184
    top_w, top_gap = 328, 10
    for i, s in enumerate(S[:3]):
        x0 = M + i * (top_w + top_gap)
        illo(d, s["illo"], x0, y, top_w, 108)
        number_circle(d, x0 + 14, y + 14, s["n"], r=10, color=REGIONS[s["region"]][1], text_size=11)
        # kicker + pill
        ky = y + 114
        d.text((x0, ky), s["kicker"], font=SANS_B(11), fill=REGIONS[s["region"]][1])
        pw = pill(d, x0 + top_w - 62, ky - 1, s["pill"], PILL[s["pill"]], size=9)
        # headline (2 lines)
        hl = wrap(d, s["headline"], SERIF_B(22), top_w)
        draw_lines(d, hl[:2], x0, ky + 18, SERIF_B(22), CREAM, leading=24)
        # desc (3 lines)
        dl = wrap(d, s["desc"], SANS(12), top_w)
        draw_lines(d, dl[:3], x0, ky + 68, SANS(12), GREY, leading=15)
        # WHY IT MATTERS (one line)
        wy = ky + 68 + 3 * 15 + 4
        d.text((x0, wy), "WHY IT MATTERS", font=SANS_B(11), fill=GOLD)
        wx = x0 + d.textlength("WHY IT MATTERS  ", font=SANS_B(11))
        wt = truncate(d, s["why"], SANS(10), top_w - (wx - x0))
        d.text((wx, wy), wt, font=SANS(10), fill=CREAM)

    # ---- small boxes, two rows of 5 ----
    small_w, small_gap = 194, 8
    for row, group in enumerate((S[3:8], S[8:13])):
        y0 = 430 + row * 156
        for j, s in enumerate(group):
            x0 = M + j * (small_w + small_gap)
            illo(d, s["illo"], x0, y0, small_w, 56)
            number_circle(d, x0 + 11, y0 + 11, s["n"], r=9,
                          color=REGIONS[s["region"]][1], text_size=10)
            ky = y0 + 60
            kf = fit_font(d, s["kicker"], SANS_B, small_w, min_size=8)
            d.text((x0, ky), s["kicker"], font=kf, fill=REGIONS[s["region"]][1])
            hl = wrap(d, s["headline"], SERIF_B(15), small_w)
            draw_lines(d, hl[:2], x0, ky + 14, SERIF_B(15), CREAM, leading=18)
            dl = wrap(d, s["desc"], SANS(11), small_w)
            draw_lines(d, dl[:3], x0, ky + 52, SANS(11), GREY, leading=13)

    # ---- bottom section ----
    by = 742
    map_x, map_w = M, 300
    also_x, also_w = 322, 340
    disp_x, disp_w = 674, 340
    d.text((map_x, by), "WHERE IT HAPPENED", font=SANS_B(13), fill=CREAM)
    d.text((map_x + 150, by + 2), "dots = story numbers", font=SANS(9), fill=GREY)
    d.text((also_x, by), "ALSO ON THURSDAY 26 NOVEMBER", font=SANS_B(13), fill=CREAM)
    d.text((disp_x, by), "37 MORE VERIFIED DISPATCHES", font=SANS_B(13), fill=CREAM)

    # map + pins (nudges separate pins that would overlap on a 300x150 map)
    NUDGE = {3: (14, -10), 9: (14, 6), 10: (-18, 14), 5: (-10, 0), 7: (18, -14), 8: (-16, -12)}
    m = build_map()
    img.paste(m, (map_x, by + 20))
    for s in S[:13]:
        if s["lon"] is None:
            continue
        px = map_x + (s["lon"] + 180) / 360 * map_w
        py = by + 20 + (90 - s["lat"]) / 180 * 150
        dx, dy = NUDGE.get(s["n"], (0, 0))
        if (dx, dy) != (0, 0):
            d.line([px, py, px + dx, py + dy], fill=CREAM, width=1)
        number_circle(d, px + dx, py + dy, s["n"], r=5,
                      color=REGIONS[s["region"]][1], text_size=7)
    # legend (two rows)
    leg = [("N. AMERICA", "N. AMERICA"), ("LATIN AM.", "LATIN AMERICA"),
           ("EUROPE", "EUROPE"), ("MID. EAST", "MIDDLE EAST"), ("N. AFRICA", "N. AFRICA"),
           ("SUB-SAH. AF.", "SUB-SAHARAN AFRICA"), ("SOUTH ASIA", "SOUTH ASIA"),
           ("E & SE ASIA", "EAST & SE ASIA"), ("OCEANIA", "OCEANIA"), ("GLOBAL", "GLOBAL")]
    lx, ly = map_x, by + 178
    for i, (lab, reg) in enumerate(leg):
        if i == 5:
            lx, ly = map_x, by + 192
        d.ellipse([lx, ly + 2, lx + 7, ly + 9], fill=REGIONS[reg][1])
        d.text((lx + 10, ly), lab, font=SANS(8), fill=GREY)
        lx += 10 + d.textlength(lab, font=SANS(8)) + 8

    # numbered lists
    def list_col(items, x0, w, y0):
        y = y0
        for s in items:
            number_circle(d, x0 + 5, y + 5, s["n"], r=5,
                          color=REGIONS[s["region"]][1], text_size=7)
            cx = x0 + 14
            d.text((cx, y), s["city"], font=SANS_B(9), fill=CREAM)
            cx += d.textlength(s["city"] + "  ", font=SANS_B(9))
            avail = x0 + w - cx - (26 if s["claim"] else 0)
            t = truncate(d, s["headline"], SANS(9), avail)
            d.text((cx, y), t, font=SANS(9), fill=CREAM)
            if s["claim"]:
                pill(d, x0 + w - 24, y, "CLAIM", PILL["CLAIM"], size=7)
            y += 10
        return y

    list_col(S[13:32], also_x, also_w, by + 20)
    list_col(S[32:50], disp_x, disp_w, by + 20)

    # ---- footer ----
    fy = 962
    pw = pill(d, M, fy, "DATE CHECK", (122, 34, 34), size=10)
    ftext = ("Every story above was first reported on Thursday 26 November 2026. "
             "Excluded earlier news: " + EXCLUDED)
    # line 1 fits after the pill (914px); the rest wraps full width
    f10 = SANS(10)
    words, line1, i = ftext.split(), "", 0
    while i < len(words) and d.textlength((line1 + " " + words[i]).strip(), font=f10) <= 914:
        line1 = (line1 + " " + words[i]).strip(); i += 1
    fl = [line1] + wrap(d, " ".join(words[i:]), f10, W - 2 * M)
    assert len(fl) <= 3, f"footer lines: {len(fl)}"
    d.text((M + pw + 8, fy + 1), fl[0], font=f10, fill=CREAM)
    y = fy + 13
    for ln in fl[1:3]:
        d.text((M, y), ln, font=f10, fill=CREAM)
        y += 13
    ly = 1004
    d.text((M, ly), "OFFICIAL authority figures · REPORTED press report · CLAIM one side's account",
           font=SANS(9), fill=GREY)
    sw = d.textlength(SOURCES, font=SANS(9))
    d.text((W - M - sw, ly), SOURCES, font=SANS(9), fill=GREY)

    img.save(out, optimize=True)
    print(f"saved {out}  {os.path.getsize(out)} bytes  {img.size}")

def dump_stories(path):
    with open(path, "w") as fh:
        fh.write("# news-image-20261126 — 50 stories (all first reported Thu 26 Nov 2026)\n\n")
        fh.write(f"Region counts: {dict(sorted(RC.items()))}\n\n")
        fh.write(f"Field counts: {dict(sorted(FC.items()))}\n\n")
        for s in S:
            fh.write(f"{s['n']}. [{s['region']} · {s['field']}] {s['city']} — {s['headline']} "
                     f"(source: {s['source']})\n")
            if s["desc"]:
                fh.write(f"   {s['desc']}\n")
        fh.write("\n## Excluded earlier news (DATE CHECK footer)\n\n" + EXCLUDED + "\n")
        fh.write("\n## Stat strip\n\n" + " | ".join(f"{n} {l}" for n, l in STATS) + "\n")
    print(f"wrote {path}")

if __name__ == "__main__":
    main()
    if "--dump-stories" in sys.argv:
        dump_stories(sys.argv[sys.argv.index("--dump-stories") + 1])
