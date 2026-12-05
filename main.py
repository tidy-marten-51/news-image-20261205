"""The Daily World - front page for Saturday 5 December 2026.

A 1024x1024 newspaper front page drawn pixel by pixel in pure Python:
a hand-built 5x7 bitmap font and a hand-built PNG encoder, standard
library only. No network, no clock, no randomness, no environment reads,
so every run writes the same bytes to /output/entry.png.

Stories (all first reported in the 5 December 2026 editions):
  lead  - Wall Street sell-off: Nvidia -8%, Nasdaq -2.4%, US jobs -6,000,
          Bitcoin under $50,000 (Reuters / CNA / WSJ)
  Trump breaks ground at TSMC's Phoenix chip plant; TSMC adds $100bn (AP)
  Kennedy Center: judge lets closure and renovation go ahead (AP)
  Israel: Eisenkot vows a new government next week (Reuters)
  Hong Kong: Abby Choi's killers jailed for life (SCMP / RTHK)
  Cuba: leaflet plane over Havana, airspace violation (Reuters / AP)
"""

import os
import struct
import zlib

W = 1024
H = 1024
OUT = os.path.join(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"), "entry.png")

PAPER = (248, 244, 233)
INK = (28, 28, 26)
RED = (160, 34, 30)
BLUE = (28, 68, 120)
GREY = (112, 110, 102)
LIGHT = (226, 220, 205)
GREEN = (34, 110, 60)
GOLD = (198, 150, 46)


# ---------------------------------------------------------------- font
# Glyphs are 7 rows of 5 pixels, "#" on, "." off. The renderer only
# ever draws capitals; every string is uppercased before drawing.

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
    "3": ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "+": ("00000", "00100", "00100", "01110", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
}

for _glyph, _rows in FONT.items():
    assert len(_rows) == 7, _glyph
    for _row in _rows:
        assert len(_row) == 5 and set(_row) <= {"0", "1"}, _glyph


# ---------------------------------------------------------------- page
class Page:
    def __init__(self):
        self.buf = bytearray([PAPER[0], PAPER[1], PAPER[2]] * (W * H))

    def px(self, x, y, color):
        if 0 <= x < W and 0 <= y < H:
            i = (y * W + x) * 3
            self.buf[i], self.buf[i + 1], self.buf[i + 2] = color

    def fill(self, x, y, w, h, color):
        x0, y0 = max(x, 0), max(y, 0)
        x1, y1 = min(x + w, W), min(y + h, H)
        for yy in range(y0, y1):
            base = (yy * W + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.buf[i], self.buf[i + 1], self.buf[i + 2] = color

    def rule(self, x, y, w, color=INK, thick=2):
        self.fill(x, y, w, thick, color)

    def line(self, x0, y0, x1, y1, color, thick=1):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        while True:
            for t in range(thick):
                self.px(x0 + t, y0, color)
                self.px(x0, y0 + t, color)
            if x0 == x1 and y0 == y1:
                return
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x0 += sx
            if e2 < dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, color):
        for dy in range(-r, r + 1):
            dx = int((r * r - dy * dy) ** 0.5)
            self.fill(cx - dx, cy + dy, 2 * dx + 1, 1, color)

    # -- text ------------------------------------------------------
    def char_w(self, scale):
        return 6 * scale

    def text_w(self, s, scale):
        return len(s) * self.char_w(scale)

    def draw_char(self, x, y, ch, scale, color):
        rows = FONT.get(ch)
        if rows is None:
            return
        for ry, row in enumerate(rows):
            for rx, bit in enumerate(row):
                if bit == "1":
                    self.fill(x + rx * scale, y + ry * scale, scale, scale, color)

    def text(self, x, y, s, scale, color=INK):
        for ch in s.upper():
            self.draw_char(x, y, ch, scale, color)
            x += self.char_w(scale)

    def text_center(self, y, s, scale, color=INK):
        self.text((W - self.text_w(s, scale)) // 2, y, s, scale, color)

    def wrap(self, s, scale, max_w):
        lines, cur = [], ""
        for word in s.upper().split(" "):
            trial = (cur + " " + word).strip()
            if self.text_w(trial, scale) <= max_w or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
        return lines

    def paragraph(self, x, y, s, scale, max_w, color=INK, leading=None):
        lh = leading if leading is not None else 9 * scale
        for ln in self.wrap(s, scale, max_w):
            self.text(x, y, ln, scale, color)
            y += lh
        return y


# ---------------------------------------------------------------- art
def chart_plunge(page, x, y, w, h):
    """A market chart falling hard: descending bars and a red plunge line."""
    page.fill(x, y, w, h, LIGHT)
    page.line(x + 8, y + h - 10, x + w - 8, y + h - 10, GREY)
    page.line(x + 8, y + 8, x + 8, y + h - 10, GREY)
    # bars stepping down, left to right
    tops = [0.18, 0.24, 0.22, 0.38, 0.46, 0.58, 0.66, 0.80]
    bw = (w - 40) // len(tops)
    for i, t in enumerate(tops):
        bx = x + 16 + i * bw
        bh = int(h * (1.0 - t)) - 12
        page.fill(bx, y + h - 10 - bh, bw - 6, bh, BLUE if i < 4 else RED)
    # the plunge line across the tops
    pts = []
    for i, t in enumerate(tops):
        pts.append((x + 16 + i * bw + (bw - 6) // 2, y + int(h * t)))
    for a, b in zip(pts, pts[1:]):
        page.line(a[0], a[1], b[0], b[1], RED, thick=3)
    # arrowhead at the end, pointing down
    ex, ey = pts[-1]
    page.line(ex, ey, ex - 12, ey - 12, RED, thick=3)
    page.line(ex, ey, ex + 2, ey - 14, RED, thick=3)
    page.text(x + w - 96, y + 8, "-8%", 3, RED)


def chip(page, x, y, w, h):
    """A computer chip with pins, for the TSMC story."""
    page.fill(x + 14, y + 10, w - 28, h - 20, INK)
    page.fill(x + 22, y + 18, w - 44, h - 36, PAPER)
    page.fill(x + 30, y + 26, w - 60, h - 52, BLUE)
    page.text(x + w // 2 - 12, y + h // 2 - 10, "AI", 3, PAPER)
    for i in range(5):
        px = x + 22 + i * (w - 44) // 4
        page.fill(px - 2, y + 2, 4, 8, INK)
        page.fill(px - 2, y + h - 10, 4, 8, INK)
        py = y + 18 + i * (h - 36) // 4
        page.fill(x + 6, py - 2, 8, 4, INK)
        page.fill(x + w - 14, py - 2, 8, 4, INK)


def theatre(page, x, y, w, h):
    """A theatre facade: pediment on columns, for the Kennedy Center."""
    page.line(x + 4, y + int(h * 0.34), x + w // 2, y + 4, INK, thick=2)
    page.line(x + w // 2, y + 4, x + w - 4, y + int(h * 0.34), INK, thick=2)
    page.fill(x + 4, y + int(h * 0.34), w - 8, 6, INK)
    for i in range(4):
        cx = x + 14 + i * (w - 28) // 3
        page.fill(cx - 4, y + int(h * 0.42), 8, int(h * 0.44), INK)
    page.fill(x, y + int(h * 0.88), w, 6, INK)
    page.fill(x + w // 2 - 12, y + int(h * 0.52), 24, int(h * 0.34), RED)


def dome_building(page, x, y, w, h):
    """A domed government building, for the Israel story."""
    page.circle(x + w // 2, y + int(h * 0.28), 15, GOLD)
    page.fill(x + w // 2 - 15, y + int(h * 0.28) + 10, 30, 6, GOLD)
    for i in range(4):
        cx = x + 14 + i * (w - 28) // 3
        page.fill(cx - 4, y + int(h * 0.52), 8, int(h * 0.36), INK)
    page.fill(x, y + int(h * 0.88), w, 6, INK)


def scales(page, x, y, w, h):
    """Scales of justice, for the Hong Kong verdict."""
    page.fill(x + w // 2 - 3, y + 6, 6, int(h * 0.72), INK)
    page.line(x + 8, y + 14, x + w - 8, y + 14, INK, thick=2)
    page.circle(x + w // 2, y + 10, 5, GOLD)
    for side in (0, 1):
        cx = x + 14 + side * (w - 28)
        page.line(cx, y + 16, cx, y + int(h * 0.52), INK)
        page.line(cx - 12, y + int(h * 0.52), cx + 12, y + int(h * 0.52), INK, thick=2)
        page.line(cx - 12, y + int(h * 0.52), cx, y + int(h * 0.66), INK)
        page.line(cx + 12, y + int(h * 0.52), cx, y + int(h * 0.66), INK)
        page.fill(cx - 16, y + int(h * 0.66), 32, 5, GOLD)
    page.fill(x + w // 2 - 16, y + int(h * 0.80), 32, 6, INK)


def leaflet_plane(page, x, y, w, h):
    """A small plane over a skyline, dropping leaflets, for the Cuba story."""
    for i, (off, ww, hh) in enumerate(((0.00, 0.16, 0.42), (0.18, 0.14, 0.60),
                                       (0.34, 0.18, 0.48), (0.54, 0.14, 0.66),
                                       (0.70, 0.16, 0.44), (0.88, 0.12, 0.56))):
        bx = x + int(w * off)
        page.fill(bx, y + h - int(h * hh), int(w * ww), int(h * hh), INK)
    # plane body, tail and one swept wing, upper left, clear of the roofs
    px, py = x + int(w * 0.28), y + int(h * 0.14)
    page.fill(px, py, 60, 8, RED)
    page.fill(px + 48, py - 10, 6, 10, RED)
    page.line(px + 26, py + 4, px + 38, py + 24, RED, thick=3)
    # falling leaflets
    for lx, ly in ((px + 6, py + 32), (px + 24, py + 42), (px + 42, py + 34)):
        page.fill(lx, ly, 10, 7, PAPER)
        page.line(lx, ly, lx + 10, ly + 7, GREY)


# ---------------------------------------------------------------- png
def chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    return out


def write_png(page, path):
    raw = bytearray()
    for yy in range(H):
        raw.append(0)
        raw += page.buf[yy * W * 3:(yy + 1) * W * 3]
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


# ---------------------------------------------------------------- page
MARGIN = 40
CW = W - 2 * MARGIN


def build():
    p = Page()

    # masthead
    p.rule(MARGIN, 30, CW, INK, 3)
    p.text_center(48, "The Daily World", 8, INK)
    p.rule(MARGIN, 122, CW, INK, 2)
    p.text_center(136, "Saturday 5 December 2026", 3, INK)
    p.rule(MARGIN, 172, CW, INK, 3)

    # lead story
    p.text(MARGIN, 192, "Wall Street - AI sell-off", 2, RED)
    p.text(MARGIN, 218, "Markets plunge as", 4, INK)
    p.text(MARGIN, 256, "Nvidia sinks 8%", 4, INK)
    chart_plunge(p, MARGIN, 306, CW, 140)
    p.text(MARGIN, 454, "Wall Street fell hard on Friday. Illustration.", 2, GREY)
    p.paragraph(
        MARGIN, 486,
        "US stocks fell sharply on Friday. Nvidia slid 8% on a report it "
        "will delay its quarterly filing, the Nasdaq dropped 2.4% and the "
        "S&P 500 1.5%, after data showed US employers cut 6,000 jobs in "
        "November. Bitcoin fell below $50,000 for the first time in two years.",
        2, CW, leading=19)

    # three columns: TSMC, Kennedy Center, Israel
    col_w = (CW - 2 * 24) // 3
    col_y = 616
    p.rule(MARGIN, col_y - 14, CW, INK, 2)

    x0 = MARGIN
    chip(p, x0 + 100, col_y, col_w - 200, 56)
    p.paragraph(x0, col_y + 64, "Trump in Arizona", 3, col_w, leading=26)
    p.paragraph(
        x0, col_y + 124,
        "Trump broke ground on TSMC's new Phoenix chip plant, hailing AI "
        "jobs. TSMC pledged $100 billion more for the US.",
        2, col_w, leading=19)

    x1 = MARGIN + col_w + 24
    theatre(p, x1 + 100, col_y, col_w - 200, 56)
    p.paragraph(x1, col_y + 64, "Kennedy Center", 3, col_w, leading=26)
    p.paragraph(
        x1, col_y + 124,
        "A judge allowed the two-year closure and renovation, but kept "
        "the ban on demolition.",
        2, col_w, leading=19)

    x2 = MARGIN + 2 * (col_w + 24)
    dome_building(p, x2 + 100, col_y, col_w - 200, 56)
    p.paragraph(x2, col_y + 64, "Eisenkot vows a", 3, col_w, leading=26)
    p.paragraph(x2, col_y + 90, "government", 3, col_w, leading=26)
    p.paragraph(
        x2, col_y + 124,
        "Gadi Eisenkot vowed to present a new Israeli government next week, "
        "rejecting Netanyahu's unity offer.",
        2, col_w, leading=19)

    # two across: Hong Kong verdict, Cuba leaflets
    band_y = 856
    p.rule(MARGIN, band_y - 14, CW, INK, 2)
    half = (CW - 24) // 2

    scales(p, MARGIN, band_y, 92, 62)
    p.paragraph(MARGIN + 106, band_y, "Abby Choi killers", 3, half - 106, leading=26)
    p.paragraph(MARGIN + 106, band_y + 26, "jailed for life", 3, half - 106, leading=26)
    p.paragraph(
        MARGIN + 106, band_y + 54,
        "A Hong Kong jury convicted Abby Choi's ex-husband and two in-laws "
        "of murder.",
        2, half - 106, leading=18)

    x3 = MARGIN + half + 24
    leaflet_plane(p, x3, band_y, 92, 62)
    p.paragraph(x3 + 106, band_y, "Leaflet plane", 3, half - 106, leading=26)
    p.paragraph(x3 + 106, band_y + 26, "over Havana", 3, half - 106, leading=26)
    p.paragraph(
        x3 + 106, band_y + 54,
        "A small plane dropped pro-democracy leaflets over Havana. Cuba "
        "cried violation.",
        2, half - 106, leading=18)

    # also today: one line, label in red
    p.rule(MARGIN, 972, CW, INK, 2)
    p.text(MARGIN, 986, "Also today -", 2, RED)
    p.text(MARGIN + 156, 986,
           "Gaza camps declared disaster zones - Papua: 62 dead - Flu surging",
           2, INK)

    return p


def main():
    page = build()
    size = write_png(page, OUT)
    print("wrote", OUT, size, "bytes")


if __name__ == "__main__":
    main()
