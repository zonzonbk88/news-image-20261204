#!/usr/bin/env python3
"""THE WORLD TODAY -- Friday 4 December 2026's world news as a station
departure board. One image, 1024x1024, drawn with the Python standard
library only. Every story is a departure row: a destination city, a
headline and a hand-drawn pictogram. The lead departure is Kim Jong Un's
armored train home from Beijing after his first state visit to China in
44 years.

Departures on the board (all from Friday 4 December 2026's news):
  BEIJING -> PYONGYANG (lead): Kim Jong Un's armored train home after his
    first state visit to China in 44 years.
  07:12 KYIV: third day of strikes hits a Kyiv shopping centre, 4 killed.
  08:40 OSLO: Nobel Peace Prize panel chief ousted, a first in 125 years.
  09:05 GENEVA: UN warns of the strongest El Nino on record.
  10:30 CARACAS: Venezuela opposition leader Gonzalez ends two years of
    exile and heads home.
Ticker (bottom): Eurovision boycott, Germany passes a military service
law, India passes women's bills, US Senate grills NVIDIA chief Jensen
Huang, Olympic flame lit for Milan-Cortina.

Output is deterministic: the same bytes every run.
"""
import os
import struct
import zlib

SIZE = 1024

# Palette: night-board navy, warm amber text, signal red, paper white.
INK = (11, 20, 32)        # board background
PANEL = (16, 30, 48)      # row background
PANEL_ALT = (19, 36, 56)  # alternating row background
AMBER = (255, 176, 32)    # headline amber
AMBER_DIM = (214, 148, 40)
CREAM = (244, 238, 222)   # main text
MUTED = (148, 168, 188)   # secondary text
RED = (224, 62, 52)       # lead accent
GREEN = (86, 196, 120)    # on-time green
LINE = (52, 74, 100)      # hairlines


class Board:
    """A flat RGB pixel buffer with tiny drawing primitives."""

    def __init__(self, size):
        self.size = size
        self.px = bytearray(INK * size * size)

    def dot(self, x, y, colour):
        if 0 <= x < self.size and 0 <= y < self.size:
            i = (y * self.size + x) * 3
            self.px[i:i + 3] = bytes(colour)

    def rect(self, x, y, w, h, colour):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.size, x + w), min(self.size, y + h)
        for yy in range(y0, y1):
            base = (yy * self.size + x0) * 3
            self.px[base:base + (x1 - x0) * 3] = bytes(colour) * (x1 - x0)

    def hline(self, x, y, w, colour):
        self.rect(x, y, w, 1, colour)

    def vline(self, x, y, h, colour):
        self.rect(x, y, 1, h, colour)

    def disc(self, cx, cy, r, colour):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                    self.dot(xx, yy, colour)

    def ring(self, cx, cy, r, colour):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                d = (xx - cx) ** 2 + (yy - cy) ** 2
                if (r - 1) ** 2 <= d <= r * r:
                    self.dot(xx, yy, colour)

    def tri(self, x, y, w, h, colour):
        # Right triangle, right angle at bottom-left, hypotenuse rising.
        for yy in range(h):
            span = int(w * (h - yy) / h)
            self.rect(x, y + yy, span, 1, colour)

    def png_bytes(self):
        raw = bytearray()
        stride = self.size * 3
        for y in range(self.size):
            raw.append(0)
            raw += self.px[y * stride:(y + 1) * stride]

        def chunk(kind, data):
            out = struct.pack(">I", len(data)) + kind + data
            return out + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)

        ihdr = struct.pack(">IIBBBBB", self.size, self.size, 8, 2, 0, 0, 0)
        return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
                + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
                + chunk(b"IEND", b""))


# --- 5x7 bitmap font: each glyph is 7 ints, bit 4 = leftmost pixel -------
GLYPHS = {
    "A": (0x0E, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
    "B": (0x1E, 0x11, 0x11, 0x1E, 0x11, 0x11, 0x1E),
    "C": (0x0E, 0x11, 0x10, 0x10, 0x10, 0x11, 0x0E),
    "D": (0x1E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x1E),
    "E": (0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x1F),
    "F": (0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x10),
    "G": (0x0E, 0x11, 0x10, 0x17, 0x11, 0x11, 0x0F),
    "H": (0x11, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
    "I": (0x0E, 0x04, 0x04, 0x04, 0x04, 0x04, 0x0E),
    "J": (0x07, 0x02, 0x02, 0x02, 0x02, 0x12, 0x0C),
    "K": (0x11, 0x12, 0x14, 0x18, 0x14, 0x12, 0x11),
    "L": (0x10, 0x10, 0x10, 0x10, 0x10, 0x10, 0x1F),
    "M": (0x11, 0x1B, 0x15, 0x15, 0x11, 0x11, 0x11),
    "N": (0x11, 0x19, 0x15, 0x13, 0x11, 0x11, 0x11),
    "O": (0x0E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E),
    "P": (0x1E, 0x11, 0x11, 0x1E, 0x10, 0x10, 0x10),
    "Q": (0x0E, 0x11, 0x11, 0x11, 0x15, 0x12, 0x0D),
    "R": (0x1E, 0x11, 0x11, 0x1E, 0x14, 0x12, 0x11),
    "S": (0x0F, 0x10, 0x10, 0x0E, 0x01, 0x01, 0x1E),
    "T": (0x1F, 0x04, 0x04, 0x04, 0x04, 0x04, 0x04),
    "U": (0x11, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E),
    "V": (0x11, 0x11, 0x11, 0x11, 0x11, 0x0A, 0x04),
    "W": (0x11, 0x11, 0x11, 0x15, 0x15, 0x1B, 0x11),
    "X": (0x11, 0x11, 0x0A, 0x04, 0x0A, 0x11, 0x11),
    "Y": (0x11, 0x11, 0x0A, 0x04, 0x04, 0x04, 0x04),
    "Z": (0x1F, 0x01, 0x02, 0x04, 0x08, 0x10, 0x1F),
    "0": (0x0E, 0x11, 0x13, 0x15, 0x19, 0x11, 0x0E),
    "1": (0x04, 0x0C, 0x04, 0x04, 0x04, 0x04, 0x0E),
    "2": (0x0E, 0x11, 0x01, 0x06, 0x08, 0x10, 0x1F),
    "3": (0x1F, 0x02, 0x04, 0x02, 0x01, 0x11, 0x0E),
    "4": (0x02, 0x06, 0x0A, 0x12, 0x1F, 0x02, 0x02),
    "5": (0x1F, 0x10, 0x1E, 0x01, 0x01, 0x11, 0x0E),
    "6": (0x06, 0x08, 0x10, 0x1E, 0x11, 0x11, 0x0E),
    "7": (0x1F, 0x01, 0x02, 0x04, 0x08, 0x08, 0x08),
    "8": (0x0E, 0x11, 0x11, 0x0E, 0x11, 0x11, 0x0E),
    "9": (0x0E, 0x11, 0x11, 0x0F, 0x01, 0x02, 0x0C),
    " ": (0, 0, 0, 0, 0, 0, 0),
    ".": (0, 0, 0, 0, 0, 0x0C, 0x0C),
    ",": (0, 0, 0, 0, 0x0C, 0x04, 0x08),
    "'": (0x04, 0x04, 0x08, 0, 0, 0, 0),
    "-": (0, 0, 0, 0x0E, 0, 0, 0),
    ":": (0, 0x0C, 0x0C, 0, 0x0C, 0x0C, 0),
    ";": (0, 0x0C, 0x0C, 0, 0x0C, 0x04, 0x08),
    "/": (0x01, 0x02, 0x02, 0x04, 0x08, 0x08, 0x10),
    "!": (0x04, 0x04, 0x04, 0x04, 0x04, 0, 0x04),
    "?": (0x0E, 0x11, 0x01, 0x06, 0x04, 0, 0x04),
    "(": (0x02, 0x04, 0x08, 0x08, 0x08, 0x04, 0x02),
    ")": (0x08, 0x04, 0x02, 0x02, 0x02, 0x04, 0x08),
    "%": (0x19, 0x1A, 0x02, 0x04, 0x08, 0x0B, 0x13),
    "$": (0x04, 0x0F, 0x14, 0x0E, 0x05, 0x1E, 0x04),
    "&": (0x0C, 0x12, 0x14, 0x08, 0x15, 0x12, 0x0D),
    "+": (0, 0x04, 0x04, 0x1F, 0x04, 0x04, 0),
    "|": (0x04, 0x04, 0x04, 0x04, 0x04, 0x04, 0x04),
    "*": (0, 0x15, 0x0E, 0x1F, 0x0E, 0x15, 0),
    "\u2022": (0, 0, 0x0E, 0x1F, 0x1F, 0x0E, 0),  # bullet separator
}
BLANK = (0, 0, 0, 0, 0, 0, 0)


def text_width(s, scale):
    return max(0, len(s) * 6 * scale - scale)


def draw_text(bd, x, y, s, scale, colour):
    """Draw one line; returns the x just past the last glyph."""
    cx = x
    for ch in s:
        rows = GLYPHS.get(ch, BLANK)
        for ry, bits in enumerate(rows):
            for rx in range(5):
                if bits & (1 << (4 - rx)):
                    bd.rect(cx + rx * scale, y + ry * scale, scale, scale, colour)
        cx += 6 * scale
    return cx


def wrap_words(s, max_chars):
    """Greedy word wrap to a list of lines, each <= max_chars."""
    lines, cur = [], ""
    for word in s.split(" "):
        trial = word if not cur else cur + " " + word
        if len(trial) <= max_chars:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# --- pictograms, drawn inside a 96x96 box at (ox, oy) ----------------------
def pic_train(bd, ox, oy):
    bd.rect(ox + 6, oy + 30, 84, 34, CREAM)          # carriage body
    bd.rect(ox + 6, oy + 24, 84, 8, AMBER)           # roof line
    for wx in (14, 36, 58):
        bd.rect(ox + wx, oy + 38, 14, 14, INK)      # windows
    bd.rect(ox + 6, oy + 56, 84, 6, RED)            # red stripe
    bd.disc(ox + 24, oy + 74, 7, AMBER)             # wheels
    bd.disc(ox + 72, oy + 74, 7, AMBER)
    bd.disc(ox + 24, oy + 74, 3, INK)
    bd.disc(ox + 72, oy + 74, 3, INK)
    bd.hline(ox, oy + 86, 96, AMBER)                # rail
    bd.hline(ox, oy + 91, 96, AMBER_DIM)


def pic_blast(bd, ox, oy):
    bd.rect(ox + 18, oy + 52, 26, 36, MUTED)        # tower block
    bd.rect(ox + 52, oy + 62, 26, 26, MUTED)
    for wy in (60, 72):
        bd.rect(ox + 24, oy + wy, 6, 6, INK)
        bd.rect(ox + 58, oy + wy, 6, 6, INK)
    # burst above the roofs
    cx, cy = ox + 48, oy + 30
    bd.disc(cx, cy, 10, AMBER)
    bd.disc(cx, cy, 5, RED)
    for dx, dy in ((-22, -14), (22, -14), (-26, 6), (26, 6), (0, -26)):
        bd.rect(cx + dx - 2, cy + dy - 2, 4, 4, AMBER)


def pic_medal(bd, ox, oy):
    # ribbon
    bd.rect(ox + 34, oy + 8, 10, 34, RED)
    bd.rect(ox + 52, oy + 8, 10, 34, RED)
    bd.tri(ox + 34, oy + 34, 10, 12, RED)
    bd.tri(ox + 52, oy + 34, 10, 12, RED)
    # medal
    bd.disc(ox + 48, oy + 66, 22, AMBER)
    bd.ring(ox + 48, oy + 66, 17, AMBER_DIM)
    bd.disc(ox + 48, oy + 66, 5, CREAM)


def pic_sun(bd, ox, oy):
    cx, cy = ox + 48, oy + 36
    bd.disc(cx, cy, 16, AMBER)
    for dx, dy in ((-30, -20), (30, -20), (-34, 0), (34, 0), (0, -30)):
        bd.rect(cx + dx - 3, cy + dy - 3, 6, 6, AMBER)
    # three heat waves below
    for wy in (66, 76, 86):
        x = ox + 14
        while x < ox + 82:
            bd.dot(x, oy + wy + (1 if (x // 6) % 2 else -1), (86, 196, 220))
            x += 1


def pic_home(bd, ox, oy):
    # house
    bd.tri(ox + 16, oy + 34, 64, 26, AMBER)         # roof
    bd.rect(ox + 22, oy + 60, 52, 28, CREAM)        # walls
    bd.rect(ox + 42, oy + 70, 12, 18, INK)          # door
    # rising arrow = the return home
    bd.vline(ox + 78, oy + 14, 34, GREEN)
    bd.tri(ox + 70, oy + 8, 16, 14, GREEN)


# --- the day's stories ------------------------------------------------------
LEAD = {
    "from": "BEIJING",
    "to": "PYONGYANG",
    "head": "KIM JONG UN RIDES HOME",
    "sub": "ARMORED TRAIN LEAVES BEIJING AFTER FIRST STATE VISIT TO CHINA IN 44 YEARS",
    "tag": "LEAD STORY - DIPLOMACY",
}

ROWS = [
    ("07:12", "KYIV", pic_blast, RED,
     "THIRD DAY OF STRIKES HITS KYIV SHOPPING CENTRE",
     "4 KILLED AS RUSSIA KEEPS UP THE ATTACK", "WAR IN UKRAINE"),
    ("08:40", "OSLO", pic_medal, AMBER,
     "NOBEL PEACE PRIZE PANEL CHIEF OUSTED",
     "FIRST SACKING OF ITS KIND IN 125 YEARS", "NORWAY - POLITICS"),
    ("09:05", "GENEVA", pic_sun, (86, 196, 220),
     "UN WARNS OF STRONGEST EL NINO ON RECORD",
     "WARMING TO LAST WELL INTO NEXT YEAR", "CLIMATE"),
    ("10:30", "CARACAS", pic_home, GREEN,
     "GONZALEZ ENDS TWO YEARS OF EXILE",
     "VENEZUELA OPPOSITION LEADER HEADS HOME", "VENEZUELA"),
]

TICKER_ITEMS = [
    "EUROVISION BOYCOTT",
    "GERMANY PASSES MILITARY SERVICE LAW",
    "INDIA PASSES WOMEN'S BILLS",
    "US SENATE GRILLS NVIDIA CHIEF JENSEN HUANG",
    "OLYMPIC FLAME LIT FOR MILAN-CORTINA",
]


# --- layout -----------------------------------------------------------------
MARGIN = 28
CW = SIZE - 2 * MARGIN  # content width


def draw_header(bd):
    # date chip
    bd.rect(MARGIN, 30, 108, 62, AMBER)
    draw_text(bd, MARGIN + 14, 40, "04", 4, INK)
    draw_text(bd, MARGIN + 62, 46, "DEC", 2, INK)
    draw_text(bd, MARGIN + 62, 68, "2026", 2, INK)
    # title block
    draw_text(bd, 168, 36, "THE WORLD TODAY", 5, CREAM)
    draw_text(bd, 170, 92, "FRIDAY 4 DECEMBER 2026  -  DEPARTURES", 2, AMBER)
    draw_text(bd, 170, 118, "ONE DAY, FIVE STORIES, ONE BOARD", 2, MUTED)
    bd.hline(MARGIN, 148, CW, AMBER)
    bd.hline(MARGIN, 152, CW, LINE)


def draw_lead(bd, y, h):
    bd.rect(MARGIN, y, CW, h, PANEL)
    bd.rect(MARGIN, y, 8, h, RED)
    # route line: BEIJING -> PYONGYANG
    draw_text(bd, MARGIN + 24, y + 18, LEAD["from"], 2, MUTED)
    draw_text(bd, MARGIN + 24, y + 44, "TO", 2, RED)
    draw_text(bd, MARGIN + 24, y + 70, LEAD["to"], 2, AMBER)
    bd.hline(MARGIN + 24, y + 104, 150, LINE)
    draw_text(bd, MARGIN + 24, y + 114, "LEAD STORY", 2, RED)
    # train pictogram, headline, sub
    pic_train(bd, MARGIN + 200, y + h // 2 - 48)
    draw_text(bd, MARGIN + 330, y + 26, LEAD["head"], 4, CREAM)
    for i, line in enumerate(wrap_words(LEAD["sub"], 38)):
        draw_text(bd, MARGIN + 330, y + 74 + i * 22, line, 2, MUTED)
    draw_text(bd, MARGIN + 330, y + h - 30, LEAD["tag"], 2, RED)


def draw_row_time(bd, x, y, time, city, accent):
    """Departure time column of a board row: time, status, city."""
    draw_text(bd, x, y + 22, time, 2, AMBER)
    draw_text(bd, x, y + 52, "ON TIME", 1, GREEN)
    bd.rect(x, y + 72, 62, 3, LINE)
    draw_text(bd, x, y + 84, city, 2, accent)


def draw_row(bd, y, h, idx, time, city, pic, accent, head, sub, tag):
    bg = PANEL if idx % 2 == 0 else PANEL_ALT
    bd.rect(MARGIN, y, CW, h, bg)
    bd.rect(MARGIN, y, 6, h, accent)
    # departure time
    draw_row_time(bd, MARGIN + 20, y, time, city, accent)
    # pictogram panel
    bd.rect(MARGIN + 116, y + 8, 96, 96, INK)
    pic(bd, MARGIN + 116, y + 8)
    # headline + sub + tag
    tx = MARGIN + 236
    lines = wrap_words(head, 36)
    for i, line in enumerate(lines):
        draw_text(bd, tx, y + 20 + i * 26, line, 3, CREAM)
    draw_text(bd, tx, y + 20 + len(lines) * 26 + 4, sub, 2, MUTED)
    draw_text(bd, tx, y + h - 24, tag, 2, accent)


def draw_ticker(bd, y, h):
    bd.rect(MARGIN, y, CW, h, (44, 16, 18))
    draw_text(bd, MARGIN + 20, y + 16, "MORE TODAY", 2, AMBER)
    joined = ("  \u2022  ").join(TICKER_ITEMS)
    for i, line in enumerate(wrap_words(joined, 62)):
        draw_text(bd, MARGIN + 20, y + 46 + i * 24, line, 2, CREAM)


def render():
    bd = Board(SIZE)
    # outer frame
    bd.rect(0, 0, SIZE, 8, AMBER)
    bd.rect(0, SIZE - 8, SIZE, 8, AMBER)
    bd.rect(0, 0, 8, SIZE, AMBER)
    bd.rect(SIZE - 8, 0, 8, SIZE, AMBER)

    draw_header(bd)
    draw_lead(bd, 168, 148)
    y = 330
    for i, (time, city, pic, accent, head, sub, tag) in enumerate(ROWS):
        draw_row(bd, y, 128, i, time, city, pic, accent, head, sub, tag)
        y += 136
    draw_ticker(bd, y + 4, 126)
    return bd


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "./entry.png")
    if out_dir.endswith(".png"):
        out_path = out_dir
        out_dir = os.path.dirname(out_path) or "."
    else:
        out_path = os.path.join(out_dir, "entry.png")
    os.makedirs(out_dir, exist_ok=True)
    with open(out_path, "wb") as f:
        f.write(render().png_bytes())


if __name__ == "__main__":
    main()
