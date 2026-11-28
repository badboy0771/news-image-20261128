# render.py — "The World in One Page", Saturday 28 November 2026.
# Draws a newspaper front page (1024x1024 PNG) with PIL: fixed fonts,
# fixed geometry, no timestamps, no randomness. Deterministic output:
# two runs write byte-identical files (verified by sha256 in testing).
# Output: entry.png next to this script; main.ts copies it to /output.
import hashlib
import math
import os

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (247, 243, 232)
INK = (24, 24, 24)
CARD = (255, 255, 255)
MUTED = (96, 91, 80)
RULE = (24, 24, 24)
HAIR = (198, 192, 176)
RED = (176, 32, 32)
BLUE = (28, 76, 210)
GREEN = (28, 120, 68)
GOLD = (206, 164, 42)
ORANGE = (214, 96, 20)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def f(path, size):
    return ImageFont.truetype(path, size)


def wrap(d, text, font, max_w):
    """Greedy word wrap; returns a list of lines that fit max_w."""
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if d.textlength(trial, font=font) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# ---------------------------------------------------------------- icons
# Each icon draws inside a ~120x120 box at (x, y) with flat shapes.
# Circles go through disc(); every other shape is drawn directly.

def disc(d, cx, cy, r, fill):
    """A filled circle of radius r centred on (cx, cy)."""
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=fill)


def icon_blast(d, x, y):
    # a burst: twelve orange rays around a red core with a gold heart
    cx, cy = x + 60, y + 58
    for i in range(12):
        a = math.radians(i * 30)
        px1, py1 = cx + 26 * math.cos(a), cy + 26 * math.sin(a)
        px2, py2 = cx + 56 * math.cos(a), cy + 56 * math.sin(a)
        d.line([px1, py1, px2, py2], fill=ORANGE, width=7)
    disc(d, cx, cy, 30, RED)
    disc(d, cx, cy, 16, GOLD)
    for dx, dy in [(-48, -34), (48, -40), (-52, 34), (52, 30)]:
        disc(d, cx + dx, cy + dy, 5, INK)


def icon_drone(d, x, y):
    # body + four rotor discs + camera eye (the eye is a flat 16x12 ellipse)
    d.ellipse([x + 34, y + 46, x + 86, y + 74], fill=INK)
    d.ellipse([x + 52, y + 54, x + 68, y + 66], fill=GOLD)
    for rx, ry in [(8, 22), (96, 22), (8, 78), (96, 78)]:
        d.ellipse([x + rx, y + ry, x + rx + 22, y + ry + 10], fill=INK)
    for rx, ry in [(19, 30), (107, 30), (19, 86), (107, 86)]:
        d.line([x + rx, y + ry, x + 60, y + 58], fill=INK, width=3)
    d.line([x + 60, y + 74, x + 60, y + 96], fill=RED, width=4)
    disc(d, x + 60, y + 102, 6, RED)


def icon_ballot(d, x, y):
    # ballot slip going into a box, green tick on the box front
    d.polygon([(x + 34, y + 6), (x + 86, y + 6), (x + 78, y + 44),
               (x + 42, y + 44)], fill=CARD, outline=INK, width=3)
    d.line([x + 46, y + 24, x + 56, y + 32], fill=INK, width=3)
    d.line([x + 56, y + 32, x + 74, y + 14], fill=INK, width=3)
    d.rectangle([x + 16, y + 44, x + 104, y + 108], fill=(238, 236, 226),
                outline=INK, width=4)
    d.rectangle([x + 16, y + 44, x + 104, y + 60], fill=BLUE)
    d.line([x + 32, y + 90, x + 50, y + 102], fill=GREEN, width=7)
    d.line([x + 50, y + 102, x + 88, y + 66], fill=GREEN, width=7)


def icon_star(d, x, y):
    # one big gold star (a landslide win) over a rising bar chart
    cx, cy = x + 60, y + 48
    pts = [
        (cx + (46 if i % 2 == 0 else 19)
         * math.cos(math.radians(i * 36 - 90)),
         cy + (46 if i % 2 == 0 else 19)
         * math.sin(math.radians(i * 36 - 90)))
        for i in range(10)
    ]
    d.polygon(pts, fill=GOLD, outline=INK, width=2)
    for bx, bh in [(10, 18), (34, 30), (82, 42), (104, 54)]:
        d.rectangle([x + bx, y + 108 - bh, x + bx + 14, y + 108],
                    fill=BLUE)


def icon_cross(d, x, y):
    # medical cross in a green disc (aid workers)
    disc(d, x + 60, y + 60, 56, GREEN)
    d.rectangle([x + 48, y + 22, x + 72, y + 98], fill=(255, 255, 255))
    d.rectangle([x + 22, y + 48, x + 98, y + 72], fill=(255, 255, 255))


def icon_scales(d, x, y):
    # simple scales of justice
    d.line([x + 60, y + 12, x + 60, y + 100], fill=INK, width=5)
    d.line([x + 18, y + 28, x + 102, y + 28], fill=INK, width=5)
    for x1, y1, x2, y2 in [(18, 28, 10, 62), (18, 28, 26, 62),
                           (102, 28, 94, 62), (102, 28, 110, 62)]:
        d.line([x + x1, y + y1, x + x2, y + y2], fill=INK, width=3)
    d.polygon([(x + 6, y + 62), (x + 30, y + 62), (x + 18, y + 80)],
              fill=GOLD, outline=INK, width=2)
    d.polygon([(x + 90, y + 62), (x + 114, y + 62), (x + 102, y + 80)],
              fill=GOLD, outline=INK, width=2)
    d.rectangle([x + 40, y + 100, x + 80, y + 110], fill=INK)


ICONS = {
    "blast": icon_blast,
    "drone": icon_drone,
    "ballot": icon_ballot,
    "star": icon_star,
    "cross": icon_cross,
    "scales": icon_scales,
}

# ---------------------------------------------------------------- content
# One story is a dict: kicker (with a colour bar), icon, headline, body.

LEAD = {
    "kicker": "AFGHANISTAN  ·  BLAST",
    "color": RED,
    "icon": "blast",
    "headline": "Blast beside a school kills 10, most of them students",
    "body": "A depot holding mining explosives blew up in Asadabad, Kunar; "
            "about 110 people were hurt. Officials blame negligence at "
            "the depot.",
}

GRID = [
    {
        "kicker": "UKRAINE  ·  DRONES",
        "color": BLUE,
        "icon": "drone",
        "headline": "Russia claims a record 1,246 drones downed",
        "body": "Kyiv says 162 drones were launched, 141 stopped; it "
                "proposes a Black Sea ceasefire for grain.",
    },
    {
        "kicker": "TAIWAN  ·  VOTE",
        "color": BLUE,
        "icon": "ballot",
        "headline": "Taiwan votes as Chinese jets circle",
        "body": "The KMT holds Taipei and New Taipei. Voters also decide "
                "whether to restart nuclear power.",
    },
    {
        "kicker": "AUSTRALIA  ·  LANDSLIDE",
        "color": RED,
        "icon": "star",
        "headline": "Landslide ends 12 years of Labor in Victoria",
        "body": "The Liberal–National coalition wins a majority. Jess "
                "Wilson is set to become premier.",
    },
    {
        "kicker": "GAZA  ·  AID",
        "color": RED,
        "icon": "cross",
        "headline": "Israeli strike kills two MSF staff in Gaza",
        "body": "The charity says 17 of its staff have now been killed "
                "in Gaza. The WHO condemns the strike.",
    },
]

STRIP = {
    "kicker": "KENYA  ·  VERDICT",
    "body": "Cult leader guilty over 123 deaths — Paul Mackenzie told "
            "followers to fast to death in Shakahola forest.",
}

TICKER = (
    "ALSO TODAY:  Netanyahu offers Eisenkot first turn as PM  •  "
    "Falklands drilling bid rejected  •  DWP cyberattack confirmed",
    "Macy's 100th parade returns  •  Germany passes €556bn budget  •  "
    "Peru helicopter crash kills eight",
)


def card_frame(d, x0, y0, pw, ph, color, kicker, bar_h, kick_size, tx, ty):
    """A white card with a coloured kicker bar on top; returns nothing."""
    d.rectangle([x0, y0, x0 + pw, y0 + ph], fill=CARD,
                outline=HAIR, width=2)
    d.rectangle([x0, y0, x0 + pw, y0 + bar_h], fill=color)
    d.text((x0 + tx, y0 + ty), kicker, font=f(SANS_B, kick_size),
           fill=(255, 255, 255))


def draw_panel(d, x0, y0, pw, ph, story, head_size=25, body_size=18):
    card_frame(d, x0, y0, pw, ph, story["color"], story["kicker"],
               34, 17, 12, 7)
    ix, iy = x0 + pw - 134, y0 + 48
    ICONS[story["icon"]](d, ix, iy)
    tx = x0 + 14
    tw = pw - 154
    yy = y0 + 46
    for ln in wrap(d, story["headline"], f(SERIF_B, head_size), tw)[:3]:
        d.text((tx, yy), ln, font=f(SERIF_B, head_size), fill=INK)
        yy += head_size + 4
    yy += 4
    for ln in wrap(d, story["body"], f(SANS, body_size), tw)[:3]:
        d.text((tx, yy), ln, font=f(SANS, body_size), fill=(54, 51, 46))
        yy += body_size + 4


def draw_lead(d, x0, y0, pw, ph, story):
    """The lead story, full width, larger type than the grid panels."""
    card_frame(d, x0, y0, pw, ph, story["color"], story["kicker"],
               36, 18, 14, 8)
    ICONS[story["icon"]](d, x0 + pw - 190, y0 + 52)
    yy = y0 + 48
    for ln in wrap(d, story["headline"], f(SERIF_B, 34), pw - 230)[:2]:
        d.text((x0 + 14, yy), ln, font=f(SERIF_B, 34), fill=INK)
        yy += 40
    yy += 6
    for ln in wrap(d, story["body"], f(SANS, 20), pw - 230)[:2]:
        d.text((x0 + 14, yy), ln, font=f(SANS, 20), fill=(54, 51, 46))
        yy += 26


def draw_masthead(d):
    """Title, date and standfirst at the top of the page."""
    d.text((W // 2, 26), "THE WORLD IN ONE PAGE",
           font=f(SANS_B, 26), fill=INK, anchor="ma")
    d.line([24, 62, W - 24, 62], fill=RULE, width=3)
    d.text((W // 2, 74), "SATURDAY, 28 NOVEMBER 2026",
           font=f(SERIF_B, 48), fill=RED, anchor="ma")
    d.line([24, 148, W - 24, 148], fill=RULE, width=3)
    d.text((W // 2, 158),
           "Six stories that defined the day — from a school blast in "
           "Afghanistan to a landslide in Australia",
           font=f(SANS, 20), fill=MUTED, anchor="ma")


def draw_strip(d):
    """The Kenya verdict strip between the grid and the ticker."""
    sy = 876
    d.rectangle([24, sy, W - 24, sy + 54], fill=(238, 234, 220),
                outline=HAIR, width=2)
    d.rectangle([38, sy + 16, 50, sy + 38], fill=RED)
    d.text((62, sy + 6), STRIP["kicker"], font=f(SANS_B, 17), fill=RED)
    d.text((62, sy + 28), STRIP["body"], font=f(SANS, 17), fill=INK)


def draw_ticker(d):
    """The black 'also today' ticker and the sources line."""
    ty = 942
    d.rectangle([24, ty, W - 24, ty + 56], fill=INK)
    d.text((W // 2, ty + 8), TICKER[0], font=f(SANS_B, 13),
           fill=(255, 255, 255), anchor="ma")
    d.text((W // 2, ty + 30), TICKER[1], font=f(SANS_B, 13),
           fill=(255, 255, 255), anchor="ma")
    d.text((W // 2, ty + 64),
           "Sources: BBC · Reuters · AP · The New York Times — "
           "28 November 2026",
           font=f(SANS, 15), fill=MUTED, anchor="ma")


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    draw_masthead(d)

    # ---- lead story, full width ----
    draw_lead(d, 24, 196, 976, 224, LEAD)

    # ---- 2x2 grid ----
    gx, gy = 24, 436
    pw, ph, gap = 480, 204, 16
    for i, story in enumerate(GRID):
        col, row = i % 2, i // 2
        draw_panel(d, gx + col * (pw + gap), gy + row * (ph + gap),
                   pw, ph, story)

    draw_strip(d)
    draw_ticker(d)

    out = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                       "entry.png")
    img.save(out, "PNG", optimize=True)
    digest = hashlib.sha256(open(out, "rb").read()).hexdigest()
    print("wrote", out, os.path.getsize(out), "bytes sha256", digest[:16])


if __name__ == "__main__":
    main()
