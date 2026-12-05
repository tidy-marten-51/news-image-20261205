"""The Daily World -- Saturday 5 December 2026 in one image.

A newspaper front page drawn entirely in code: a masthead, a lead story,
two mid-page stories, three more below, and a strip of briefs. Every pixel
comes from the drawing routines in this file; the picture is produced with
the Python standard library only, no network, no clock, no randomness, so
two runs write byte-identical PNG files.
"""

import math
import os
import struct
import zlib

W = 1024
H = 1024

PAPER = (247, 243, 234)
INK = (22, 22, 22)
NAVY = (20, 33, 61)
RED = (178, 34, 34)
BLUE = (31, 90, 140)
GOLD = (196, 150, 40)
TEAL = (18, 104, 98)
GREY = (112, 108, 100)
LIGHT = (233, 228, 218)
SKY = (168, 205, 226)
CREAM = (252, 249, 242)

# ---------------------------------------------------------------------------
# Letterforms. A small block face I drew for this page: every glyph is a
# 5-wide by 7-tall grid, "#" a filled cell, "." an empty one. The page sets
# everything in capitals, so only capitals, digits and marks are needed.
# ---------------------------------------------------------------------------

FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11110", "00001", "00001", "01110", "00001", "00001", "11110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("01110", "10000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00001", "01110"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
}

CHAR_W = 6  # 5 cells plus one cell of side bearing, times the scale


def text_width(text, scale):
    """Width in pixels of text drawn at the given scale."""
    return len(text) * CHAR_W * scale


def wrap_text(text, scale, max_width):
    """Split text into lines that fit max_width, breaking on spaces."""
    words = text.split(" ")
    lines = []
    current = ""
    for word in words:
        trial = word if not current else current + " " + word
        if text_width(trial, scale) <= max_width or not current:
            current = trial
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


class Canvas:
    """A plain RGB canvas held as one bytearray."""

    def __init__(self, width, height, colour):
        self.width = width
        self.height = height
        self.pixels = bytearray(width * height * 3)
        self.fill(colour)

    def fill(self, colour):
        r, g, b = colour
        row = bytes((r, g, b)) * self.width
        for y in range(self.height):
            start = y * self.width * 3
            self.pixels[start:start + self.width * 3] = row

    def set_px(self, x, y, colour):
        if 0 <= x < self.width and 0 <= y < self.height:
            i = (y * self.width + x) * 3
            self.pixels[i] = colour[0]
            self.pixels[i + 1] = colour[1]
            self.pixels[i + 2] = colour[2]

    def fill_rect(self, x, y, w, h, colour):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.width, x + w)
        y1 = min(self.height, y + h)
        if x1 <= x0 or y1 <= y0:
            return
        r, g, b = colour
        span = bytes((r, g, b)) * (x1 - x0)
        for yy in range(y0, y1):
            start = (yy * self.width + x0) * 3
            self.pixels[start:start + len(span)] = span

    def rect(self, x, y, w, h, colour, thickness=1):
        self.fill_rect(x, y, w, thickness, colour)
        self.fill_rect(x, y + h - thickness, w, thickness, colour)
        self.fill_rect(x, y, thickness, h, colour)
        self.fill_rect(x + w - thickness, y, thickness, h, colour)

    def hline(self, x, y, length, colour, thickness=1):
        self.fill_rect(x, y, length, thickness, colour)

    def vline(self, x, y, length, colour, thickness=1):
        self.fill_rect(x, y, thickness, length, colour)

    def line(self, x0, y0, x1, y1, colour, thickness=1):
        """Bresenham line with a square brush of the given thickness."""
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        half = thickness // 2
        while True:
            self.fill_rect(x0 - half, y0 - half, thickness, thickness, colour)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def disc(self, cx, cy, r, colour):
        """Filled circle, scanline by scanline."""
        for yy in range(cy - r, cy + r + 1):
            dy = yy - cy
            span = int((r * r - dy * dy) ** 0.5)
            self.hline(cx - span, yy, span * 2 + 1, colour)

    def ring(self, cx, cy, r, colour, thickness=2):
        """Circle outline drawn as a ring of plotted points."""
        steps = max(48, r * 6)
        for i in range(steps):
            a = 2.0 * math.pi * i / steps
            for t in range(thickness):
                rr = r - t
                px = int(cx + rr * math.cos(a) + 0.5)
                py = int(cy + rr * math.sin(a) + 0.5)
                self.set_px(px, py, colour)

    def ellipse_arc(self, cx, cy, rx, ry, a0, a1, colour, thickness=1):
        """Points along part of an ellipse, for globe meridians."""
        steps = max(24, int(abs(a1 - a0) * max(rx, ry) / 3))
        for i in range(steps + 1):
            a = a0 + (a1 - a0) * i / steps
            px = int(cx + rx * math.cos(a) + 0.5)
            py = int(cy + ry * math.sin(a) + 0.5)
            self.fill_rect(px, py, thickness, thickness, colour)

    def triangle(self, x0, y0, x1, y1, x2, y2, colour):
        """Filled triangle by horizontal scanlines."""
        pts = sorted(((x0, y0), (x1, y1), (x2, y2)), key=lambda p: p[1])
        (ax, ay), (bx, by), (cx, cy) = pts
        for y in range(ay, cy + 1):
            if y < by:
                t1 = (y - ay) / (by - ay) if by != ay else 0.0
                xa = ax + (bx - ax) * t1
            else:
                t1 = (y - by) / (cy - by) if cy != by else 0.0
                xa = bx + (cx - bx) * t1
            t2 = (y - ay) / (cy - ay) if cy != ay else 0.0
            xb = ax + (cx - ax) * t2
            lo, hi = int(min(xa, xb)), int(max(xa, xb))
            self.hline(lo, y, hi - lo + 1, colour)

    def draw_char(self, x, y, ch, scale, colour):
        glyph = FONT.get(ch, FONT[" "])
        for row_i, row in enumerate(glyph):
            for col_i, cell in enumerate(row):
                if cell == "1":
                    self.fill_rect(
                        x + col_i * scale, y + row_i * scale, scale, scale, colour
                    )

    def draw_text(self, x, y, text, scale, colour):
        for ch in text:
            self.draw_char(x, y, ch, scale, colour)
            x += CHAR_W * scale

    def draw_text_centred(self, cx, y, text, scale, colour):
        self.draw_text(cx - text_width(text, scale) // 2, y, text, scale, colour)

    def draw_paragraph(self, x, y, text, scale, max_width, colour, leading=None):
        """Wrapped paragraph; returns the y just below the last line."""
        gap = leading if leading is not None else int(7 * scale * 1.45)
        for line in wrap_text(text, scale, max_width):
            self.draw_text(x, y, line, scale, colour)
            y += gap
        return y


# ---------------------------------------------------------------------------
# Illustrations. Small pictograms drawn with the canvas primitives above:
# a globe for the lead story, and one emblem per mid-page story.
# ---------------------------------------------------------------------------


def draw_globe(cv, cx, cy, r):
    """A wireframe globe: blue disc, meridian ellipses, parallels, red dots."""
    cv.disc(cx, cy, r, SKY)
    cv.ring(cx, cy, r, NAVY, 4)
    # Meridians: tall thin ellipses across the disc.
    for rx in (r // 3, (2 * r) // 3):
        cv.ellipse_arc(cx, cy, rx, r, 0.0, 2.0 * math.pi, NAVY, 2)
    # Parallels: horizontal chords at three heights.
    for dy, frac in ((-r // 2, 0.86), (0, 1.0), (r // 2, 0.86)):
        half = int(r * frac)
        cv.hline(cx - half, cy + dy, half * 2 + 1, NAVY, 2)
    # A tilted orbit ring around the globe.
    cv.ellipse_arc(cx, cy, int(r * 1.22), int(r * 0.42), 0.0, 2.0 * math.pi, RED, 3)
    # City dots on the disc.
    for dx, dy in ((-r // 2, -r // 4), (r // 4, r // 3), (r // 2, -r // 2),
                   (-r // 5, r // 2), (r // 3, -r // 6)):
        cv.disc(cx + dx, cy + dy, 5, RED)


def draw_sea_drone(cv, x, y, s):
    """Waves with a small drone above them: the Hormuz story."""
    for k in range(3):
        wy = y + 58 + k * 14
        for i in range(0, 96, 4):
            px = x + i
            py = wy + int(4 * math.sin(i / 12.0 + k))
            cv.fill_rect(px, py, 4, 3, BLUE)
    # Drone body and arms.
    cv.fill_rect(x + 38, y + 18, 20, 10, INK)
    cv.fill_rect(x + 22, y + 14, 52, 3, INK)
    cv.fill_rect(x + 22, y + 28, 52, 3, INK)
    for rx in (22, 74):
        cv.fill_rect(x + rx - 8, y + 8, 16, 3, INK)
        cv.fill_rect(x + rx - 8, y + 30, 16, 3, INK)
    cv.disc(x + 48, y + 46, 4, RED)
    cv.vline(x + 48, y + 32, 12, RED, 2)


def draw_mountains(cv, x, y, s):
    """Two peaks under a sun: the Papua story."""
    cv.disc(x + 74, y + 16, 10, GOLD)
    cv.triangle(x + 4, y + 78, x + 34, y + 26, x + 64, y + 78, TEAL)
    cv.triangle(x + 36, y + 78, x + 66, y + 18, x + 92, y + 78, NAVY)
    cv.triangle(x + 60, y + 34, x + 66, y + 18, x + 72, y + 34, PAPER)
    cv.fill_rect(x + 4, y + 78, 88, 4, INK)


def draw_blast(cv, x, y, s):
    """A starburst: the Sarov explosion."""
    cx, cy = x + 48, y + 42
    outer = 40
    inner = 16
    spikes = 10
    for i in range(spikes * 2):
        a0 = 2.0 * math.pi * i / (spikes * 2)
        a1 = 2.0 * math.pi * (i + 1) / (spikes * 2)
        r0 = outer if i % 2 == 0 else inner
        r1 = outer if (i + 1) % 2 == 0 else inner
        p0 = (int(cx + r0 * math.cos(a0)), int(cy + r0 * math.sin(a0)))
        p1 = (int(cx + r1 * math.cos(a1)), int(cy + r1 * math.sin(a1)))
        cv.triangle(cx, cy, p0[0], p0[1], p1[0], p1[1], GOLD)
    cv.disc(cx, cy, 12, RED)
    cv.disc(cx, cy, 6, PAPER)


def draw_chart(cv, x, y, s):
    """A rising line chart with an arrowhead: the rate rise."""
    cv.vline(x + 10, y + 10, 66, INK, 3)
    cv.hline(x + 10, y + 76, 82, INK, 3)
    pts = [(14, 66), (30, 58), (46, 62), (62, 40), (78, 30), (90, 12)]
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        cv.line(x + ax, y + ay, x + bx, y + by, RED, 4)
    cv.triangle(x + 90, y + 4, x + 78, y + 14, x + 92, y + 20, RED)
    cv.disc(x + 62, y + 40, 4, NAVY)
    cv.disc(x + 30, y + 58, 4, NAVY)


def draw_court(cv, x, y, s):
    """A courthouse front: pediment, three columns, steps."""
    cv.triangle(x + 6, y + 12, x + 48, y + 34, x + 90, y + 12, NAVY)
    cv.disc(x + 48, y + 22, 5, GOLD)
    for col_x in (18, 44, 70):
        cv.fill_rect(x + col_x, y + 38, 8, 30, INK)
    cv.fill_rect(x + 10, y + 34, 76, 4, INK)
    cv.fill_rect(x + 10, y + 68, 76, 4, INK)
    cv.fill_rect(x + 6, y + 72, 84, 4, INK)
    cv.fill_rect(x + 2, y + 76, 92, 4, INK)


# ---------------------------------------------------------------------------
# PNG output. Hand-rolled encoder: IHDR, one IDAT with zlib level 9 and no
# filtering, IEND. No ancillary chunks, so nothing time-dependent is stored.
# ---------------------------------------------------------------------------


def _chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    return out


def write_png(cv, path):
    raw = bytearray()
    row_bytes = cv.width * 3
    for y in range(cv.height):
        raw.append(0)  # filter type 0: none
        start = y * row_bytes
        raw += cv.pixels[start:start + row_bytes]
    ihdr = struct.pack(">IIBBBBB", cv.width, cv.height, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += _chunk(b"IHDR", ihdr)
    png += _chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += _chunk(b"IEND", b"")
    with open(path, "wb") as fh:
        fh.write(png)


# ---------------------------------------------------------------------------
# The front page. Stories are the events reported on Saturday 5 December
# 2026, worded from the wire reports of that morning.
# ---------------------------------------------------------------------------

LEAD_DECK = (
    "THE WORLD ECONOMIC FORUM ON FRIDAY NAMED CHRISTINE LAGARDE, THE "
    "OUTGOING EUROPEAN CENTRAL BANK PRESIDENT, AS ITS NEW CHAIR. ITS "
    "BOARD OF TRUSTEES VOTED UNANIMOUSLY TO OFFER HER THE POST."
)

HORMUZ_BODY = (
    "US FORCES DESTROYED A SECOND IRANIAN SEA DRONE SUSPECTED OF LAYING "
    "MINES IN THE STRAIT OF HORMUZ, US CENTRAL COMMAND SAID FRIDAY."
)

PAPUA_BODY = (
    "AT LEAST 62 PEOPLE HAVE BEEN KILLED IN VIOLENT INCIDENTS ACROSS "
    "INDONESIA'S PAPUA REGION THIS WEEK, POLICE SAID FRIDAY."
)

SAROV_BODY = (
    "FIVE STAFF DIED IN A FIRE AT THE SAROV NUCLEAR CENTRE AFTER A "
    "CHARGE SELF-DETONATED. NO RADIATION RISK."
)

INDIA_BODY = (
    "THE RESERVE BANK OF INDIA RAISED ITS KEY REPO RATE BY 50 BASIS "
    "POINTS TO 6 PER CENT TO TAME INFLATION."
)

HOOD_BODY = (
    "THE SUPREME COURT CLEARED THE ARMY'S FIRST EXECUTION IN 65 YEARS. "
    "NIDAL HASAN, 2009 FORT HOOD GUNMAN."
)

BRIEFS = (
    "OECD: WORLD GROWTH 3.2% IN 2026",
    "BUFFETT BURIED IN SMALL CEREMONY",
    "CHINA TESTED SATELLITE WEAPON",
    "HOSTAGES SEIZED AT REKO DIQ MINE",
)


def build_page():
    cv = Canvas(W, H, PAPER)
    mx = 24  # page margin
    right = W - mx

    # Masthead: navy bar with the paper's name in white.
    cv.fill_rect(mx, 20, right - mx, 92, NAVY)
    cv.draw_text_centred(W // 2, 44, "THE DAILY WORLD", 7, CREAM)
    cv.fill_rect(mx, 116, right - mx, 4, RED)

    # Dateline row under the masthead.
    cv.draw_text(mx, 130, "SATURDAY 5 DECEMBER 2026", 3, INK)
    cv.draw_text(right - text_width("WORLD NEWS IN ONE IMAGE", 2), 134,
                 "WORLD NEWS IN ONE IMAGE", 2, GREY)
    cv.hline(mx, 158, right - mx, INK, 2)

    # ---- Lead story: Lagarde and the World Economic Forum. ----
    cv.draw_text(mx, 178, "DAVOS - WORLD ECONOMIC FORUM", 2, RED)
    lead_y = 206
    for line in ("LAGARDE TO LEAD", "WORLD ECONOMIC", "FORUM"):
        cv.draw_text(mx, lead_y, line, 5, INK)
        lead_y += 42
    cv.draw_paragraph(mx, 348, LEAD_DECK, 2, 592, INK)

    # Globe illustration on the right of the lead, with its caption.
    draw_globe(cv, 822, 316, 118)
    cv.draw_text_centred(822, 452, "CHRISTINE LAGARDE", 2, NAVY)
    cv.draw_text_centred(822, 474, "TAKES THE CHAIR", 2, NAVY)

    cv.hline(mx, 508, right - mx, INK, 2)

    # ---- Mid-page: two stories with emblems. ----
    mid_y = 522
    box_w = 476
    for bx, kicker, head, body, emblem in (
        (mx, "STRAIT OF HORMUZ", "US DESTROYS SECOND",
         HORMUZ_BODY, draw_sea_drone),
        (mx + 500, "INDONESIA", "62 KILLED IN PAPUA",
         PAPUA_BODY, draw_mountains),
    ):
        cv.rect(bx, mid_y, box_w, 192, INK, 2)
        cv.fill_rect(bx, mid_y, box_w, 4, RED)
        emblem(cv, bx + 16, mid_y + 46, 1)
        tx = bx + 132
        cv.draw_text(tx, mid_y + 16, kicker, 2, RED)
        hy = mid_y + 40
        for line in wrap_text(head, 3, box_w - 148):
            cv.draw_text(tx, hy, line, 3, INK)
            hy += 24
        cv.draw_paragraph(tx, hy + 6, body, 2, box_w - 148, INK, leading=18)

    cv.hline(mx, 726, right - mx, INK, 2)

    # ---- Lower row: three short stories. ----
    low_y = 740
    low_w = 312
    for i, (kicker, head, body, emblem, accent) in enumerate((
        ("RUSSIA", "FIVE DEAD IN BLAST AT NUCLEAR CENTRE",
         SAROV_BODY, draw_blast, RED),
        ("INDIA", "CENTRAL BANK LIFTS RATE TO 6%",
         INDIA_BODY, draw_chart, TEAL),
        ("UNITED STATES", "FORT HOOD GUNMAN FACES FIRING SQUAD",
         HOOD_BODY, draw_court, NAVY),
    )):
        bx = mx + i * (low_w + 20)
        cv.rect(bx, low_y, low_w, 180, INK, 2)
        cv.fill_rect(bx, low_y, low_w, 4, accent)
        cv.draw_text(bx + 14, low_y + 16, kicker, 2, accent)
        hy = low_y + 40
        for line in wrap_text(head, 2, low_w - 28):
            cv.draw_text(bx + 14, hy, line, 2, INK)
            hy += 20
        cv.draw_paragraph(bx + 14, hy + 4, body, 2, low_w - 28, INK, leading=18)

    # ---- Briefs strip at the foot of the page. ----
    cv.fill_rect(mx, 926, right - mx, 78, NAVY)
    cv.draw_text(mx + 14, 940, "ALSO TODAY", 2, GOLD)
    half = (right - mx) // 2
    for i, brief in enumerate(BRIEFS):
        bx = mx + 14 + (i % 2) * half
        by = 966 if i < 2 else 986
        cv.disc(bx + 4, by + 5, 3, GOLD)
        cv.draw_text(bx + 14, by, brief, 2, CREAM)

    return cv


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    page = build_page()
    write_png(page, os.path.join(out_dir, "entry.png"))


if __name__ == "__main__":
    main()
