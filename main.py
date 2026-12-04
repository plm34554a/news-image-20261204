#!/usr/bin/env python3
"""The World - 4 December 2026.

Draws a 1024x1024 newspaper front page as a PNG, using only the
Python 3 standard library (zlib + struct for the PNG encoder, no
network access, no third-party packages, no image libraries).

Fully deterministic: fixed text and layout, no timestamps, no
randomness, so repeated runs produce byte-identical files.

Usage:  python3 main.py
Output: entry.png next to this script (and in $MAKEFUN_OUTPUT_DIR
        and /output/entry.png when those locations exist).
"""

import os
import struct
import zlib

WIDTH = 1024
HEIGHT = 1024
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GREY = (110, 110, 110)
LIGHT_GREY = (225, 225, 225)

# ---------------------------------------------------------------- font
# 5x7 pixel font. Each glyph is 7 rows of 5 bits ("1" = ink).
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
    "a": ("00000", "00000", "01110", "00001", "01111", "10001", "01111"),
    "b": ("10000", "10000", "11110", "10001", "10001", "10001", "11110"),
    "c": ("00000", "00000", "01110", "10001", "10000", "10001", "01110"),
    "d": ("00001", "00001", "01111", "10001", "10001", "10001", "01111"),
    "e": ("00000", "00000", "01110", "10001", "11111", "10000", "01110"),
    "f": ("00110", "01001", "01000", "11110", "01000", "01000", "01000"),
    "g": ("00000", "01111", "10001", "10001", "01111", "00001", "01110"),
    "h": ("10000", "10000", "11110", "10001", "10001", "10001", "10001"),
    "i": ("00100", "00000", "01100", "00100", "00100", "00100", "01110"),
    "j": ("00010", "00000", "00110", "00010", "00010", "10010", "01100"),
    "k": ("10000", "10000", "10010", "10100", "11000", "10100", "10010"),
    "l": ("01100", "00100", "00100", "00100", "00100", "00100", "01110"),
    "m": ("00000", "00000", "11010", "10101", "10101", "10101", "10101"),
    "n": ("00000", "00000", "11110", "10001", "10001", "10001", "10001"),
    "o": ("00000", "00000", "01110", "10001", "10001", "10001", "01110"),
    "p": ("00000", "00000", "11110", "10001", "10001", "11110", "10000"),
    "q": ("00000", "00000", "01111", "10001", "10001", "01111", "00001"),
    "r": ("00000", "00000", "10110", "11001", "10000", "10000", "10000"),
    "s": ("00000", "00000", "01111", "10000", "01110", "00001", "11110"),
    "t": ("01000", "01000", "11100", "01000", "01000", "01000", "00110"),
    "u": ("00000", "00000", "10001", "10001", "10001", "10011", "01101"),
    "v": ("00000", "00000", "10001", "10001", "10001", "01010", "00100"),
    "w": ("00000", "00000", "10001", "10101", "10101", "10101", "01010"),
    "x": ("00000", "00000", "10001", "01010", "00100", "01010", "10001"),
    "y": ("00000", "00000", "10001", "10001", "01111", "00001", "01110"),
    "z": ("00000", "00000", "11111", "00010", "00100", "01000", "11111"),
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
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "+": ("00000", "00100", "00100", "01110", "00100", "00100", "00000"),
    "=": ("00000", "00000", "01110", "00000", "01110", "00000", "00000"),
    "*": ("00000", "00100", "10101", "01110", "10101", "00100", "00000"),
    "_": ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    "[": ("01110", "01000", "01000", "01000", "01000", "01000", "01110"),
    "]": ("01110", "00010", "00010", "00010", "00010", "00010", "01110"),
    "<": ("00010", "00100", "01000", "10000", "01000", "00100", "00010"),
    ">": ("01000", "00100", "00010", "00001", "00010", "00100", "01000"),
    "#": ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    "@": ("01110", "10001", "10111", "10101", "10110", "10000", "01110"),
    "~": ("00000", "00000", "01101", "10010", "00000", "00000", "00000"),
    "^": ("00100", "01010", "00000", "00000", "00000", "00000", "00000"),
    "|": ("00100", "00100", "00100", "00100", "00100", "00100", "00100"),
    "\\": ("10000", "01000", "01000", "00100", "00010", "00010", "00001"),
    "`": ("00100", "01000", "00000", "00000", "00000", "00000", "00000"),
    "{": ("00010", "00100", "00100", "01100", "00100", "00100", "00010"),
    "}": ("01000", "00100", "00100", "00110", "00100", "00100", "01000"),
}

CHAR_W = 6  # 5 px glyph + 1 px gap


def text_width(text, scale):
    return len(text) * CHAR_W * scale - scale


def wrap_text(text, max_width, scale):
    """Greedy word wrap; returns a list of lines fitting max_width."""
    lines = []
    for paragraph in text.split("\n"):
        words = paragraph.split(" ")
        line = ""
        for word in words:
            trial = word if not line else line + " " + word
            if text_width(trial, scale) <= max_width:
                line = trial
            else:
                if line:
                    lines.append(line)
                # A single over-long word is split by characters.
                while text_width(word, scale) > max_width:
                    cut = max_width // (CHAR_W * scale)
                    lines.append(word[:cut])
                    word = word[cut:]
                line = word
        if line:
            lines.append(line)
    return lines


# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, width, height):
        self.width = width
        self.height = height
        self.pixels = bytearray(WHITE * width * height)

    def set_pixel(self, x, y, color):
        if 0 <= x < self.width and 0 <= y < self.height:
            i = (y * self.width + x) * 3
            self.pixels[i:i + 3] = bytes(color)

    def fill_rect(self, x, y, w, h, color):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.width, x + w), min(self.height, y + h)
        row = bytes(color) * (x1 - x0)
        for yy in range(y0, y1):
            i = (yy * self.width + x0) * 3
            self.pixels[i:i + len(row)] = row

    def hline(self, x, y, w, color, thickness=1):
        self.fill_rect(x, y, w, thickness, color)

    def vline(self, x, y, h, color, thickness=1):
        self.fill_rect(x, y, thickness, h, color)

    def rect(self, x, y, w, h, color, thickness=1):
        self.hline(x, y, w, color, thickness)
        self.hline(x, y + h - thickness, w, color, thickness)
        self.vline(x, y, h, color, thickness)
        self.vline(x + w - thickness, y, h, color, thickness)

    def draw_char(self, ch, x, y, scale, color):
        glyph = FONT.get(ch)
        if glyph is None:
            glyph = FONT["?"]
        for row, bits in enumerate(glyph):
            for col, bit in enumerate(bits):
                if bit == "1":
                    self.fill_rect(x + col * scale, y + row * scale,
                                   scale, scale, color)

    def draw_text(self, text, x, y, scale, color=BLACK):
        cx = x
        for ch in text:
            self.draw_char(ch, cx, y, scale, color)
            cx += CHAR_W * scale
        return cx

    def draw_text_centered(self, text, cx, y, scale, color=BLACK):
        self.draw_text(text, cx - text_width(text, scale) // 2, y, scale, color)

    def draw_wrapped(self, text, x, y, max_width, scale, color=BLACK,
                     line_height=None):
        if line_height is None:
            line_height = 7 * scale + 4
        lines = wrap_text(text, max_width, scale)
        for line in lines:
            self.draw_text(line, x, y, scale, color)
            y += line_height
        return y


# ---------------------------------------------------------------- png
def encode_png(canvas):
    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        out += struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        return out

    raw = bytearray()
    stride = canvas.width * 3
    for y in range(canvas.height):
        raw.append(0)  # filter: none
        start = y * stride
        raw += canvas.pixels[start:start + stride]
    ihdr = struct.pack(">IIBBBBB", canvas.width, canvas.height,
                       8, 2, 0, 0, 0)  # 8-bit, RGB
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    return png


# ---------------------------------------------------------------- page
MARGIN = 36
CONTENT_W = WIDTH - 2 * MARGIN


def draw_chip(canvas, x, y, w, h):
    """Small line-art AI chip illustration for the lead story."""
    canvas.rect(x, y, w, h, BLACK, 3)
    # Pins on all four sides.
    for i in range(6):
        px = x + 18 + i * ((w - 36) // 5)
        canvas.fill_rect(px, y - 12, 8, 12, BLACK)
        canvas.fill_rect(px, y + h, 8, 12, BLACK)
        py = y + 18 + i * ((h - 36) // 5)
        canvas.fill_rect(x - 12, py, 12, 8, BLACK)
        canvas.fill_rect(x + w, py, 12, 8, BLACK)
    canvas.draw_text_centered("AI", x + w // 2, y + h // 2 - 28, 7, BLACK)
    canvas.draw_text_centered("CHIP", x + w // 2, y + h // 2 + 24, 3, BLACK)
    canvas.draw_text_centered("MADE IN USA - FOUND IN CHINA?",
                              x + w // 2, y + h - 26, 1, GREY)


def draw_front_page():
    c = Canvas(WIDTH, HEIGHT)
    x = MARGIN

    # --- masthead ------------------------------------------------------
    c.hline(x, 22, CONTENT_W, BLACK, 4)
    c.draw_text_centered("THE WORLD", WIDTH // 2, 44, 11, BLACK)
    c.draw_text_centered("FRIDAY 4 DECEMBER 2026", WIDTH // 2, 140, 2, BLACK)
    c.draw_text("No. 338", x, 140, 2, BLACK)
    right = "ONE PAGE, ONE DAY"
    c.draw_text(right, x + CONTENT_W - text_width(right, 2), 140, 2, BLACK)
    c.hline(x, 168, CONTENT_W, BLACK, 8)
    c.hline(x, 180, CONTENT_W, BLACK, 2)

    # --- lead story ----------------------------------------------------
    y = 200
    c.draw_text("AI CHIPS AND THE SENATE", x, y, 2, BLACK)
    y += 30
    y = c.draw_wrapped("HUANG GRILLED OVER SMUGGLED AI CHIPS",
                       x, y, 600, 4, BLACK, line_height=36)
    y += 8
    y = c.draw_wrapped(
        "Nvidia chief Jensen Huang faced the US Senate as the Justice "
        "Department subpoenaed the chipmaker over AI chips smuggled "
        "into China.",
        x, y, 600, 2, BLACK, line_height=22)
    y += 6
    c.draw_text("WASHINGTON - The hearing put the world's most valuable "
                "chipmaker", x, y, 1, GREY)
    y += 14
    c.draw_text("under oath over how its processors reached China despite "
                "export curbs.", x, y, 1, GREY)
    # Chip illustration to the right of the lead.
    draw_chip(c, x + 640, 206, 300, 170)

    # --- rule under the lead -------------------------------------------
    # Placed below the second grey dateline, which previously sat on
    # the rule itself.
    y = 410
    c.hline(x, y, CONTENT_W, BLACK, 3)
    y += 16

    # --- three columns of stories --------------------------------------
    col_w = (CONTENT_W - 2 * 24) // 3
    col_x = [x, x + col_w + 24, x + 2 * (col_w + 24)]
    stories = [
        [
            ("KYIV HIT AGAIN",
             "Russia struck a Kyiv shopping centre on the third straight "
             "day of attacks, killing at least 5 people."),
            ("INDIA PASSES KEY BILLS",
             "India's Parliament passed the women's reservation and "
             "Delimitation Bills, reshaping seats and representation."),
        ],
        [
            ("UAE LEAVES QUAD ON SUDAN",
             "The UAE withdrew from the Quad grouping on Sudan, a blow "
             "to efforts to coordinate an end to the war."),
            ("UN APPEAL FOR AFRICA",
             "The UN seeks $2.8 billion to fight hunger in Africa, as "
             "the strongest El Nino ever recorded is set to peak in "
             "December-January."),
        ],
        [
            ("GUKESH DRAWS GAME 7",
             "Defending champion D Gukesh drew Game 7 against Javokhir "
             "Sindarov at the World Chess Championship in Geneva."),
            ("CARNEY DROPS 2030 TARGET",
             "Canada's PM Carney abandoned the 2030 climate target as "
             "his major projects bill advanced."),
            ("CHINA EYES ROBOT RULES",
             "China proposed rules to regulate relationships between "
             "humans and robots."),
        ],
    ]
    top = y
    bottom = top
    for ci, column in enumerate(stories):
        cy = top
        for headline, body in column:
            cy = c.draw_wrapped(headline, col_x[ci], cy, col_w, 2, BLACK,
                                line_height=18)
            cy += 4
            cy = c.draw_wrapped(body, col_x[ci], cy, col_w, 1, BLACK,
                                line_height=11)
            cy += 6
            c.hline(col_x[ci], cy, col_w, LIGHT_GREY, 1)
            cy += 12
        bottom = max(bottom, cy)
    # Vertical rules between columns.
    for vx in (col_x[1] - 12, col_x[2] - 12):
        c.vline(vx, top, bottom - top - 12, GREY, 1)

    # --- the day in numbers ---------------------------------------------
    # A boxed stat strip filling the space between the columns and the
    # ticker, so the lower half of the page does not sit empty.
    band_y = bottom + 16
    band_h = 96
    c.rect(x, band_y, CONTENT_W, band_h, BLACK, 2)
    c.draw_text("THE DAY IN NUMBERS", x + 14, band_y + 10, 2, BLACK)
    stats = [
        ("$2.8bn", "UN appeal to fight hunger in Africa"),
        ("5", "killed in the Kyiv shopping centre strike"),
        ("0.081s", "robot Rubik's Cube world record"),
        ("20bn", "Bad Bunny's Spotify streams in 2026"),
    ]
    cell_w = CONTENT_W // 4
    for i, (value, label) in enumerate(stats):
        sx = x + i * cell_w + 14
        c.draw_text(value, sx, band_y + 40, 3, BLACK)
        c.draw_wrapped(label, sx, band_y + 68, cell_w - 28, 1, BLACK,
                       line_height=11)
        if i:
            c.vline(x + i * cell_w, band_y + 36, band_h - 44, LIGHT_GREY, 1)

    # --- ticker strip ----------------------------------------------------
    ty = 880
    c.fill_rect(x, ty, CONTENT_W, 108, BLACK)
    c.draw_text("THE DAY IN BRIEF", x + 14, ty + 12, 2, WHITE)
    ticker = (
        "Syria says its naval chief was killed during a Saudi exercise, "
        "Houthis claim the attack | Kim Jong Un wraps up his Beijing trip "
        "| Gaza storm kills a 5-year-old and damages 5,000 families' "
        "shelters | Japanese robot solves a Rubik's Cube in 0.081 seconds, "
        "a world record | Ethiopia backs PM Abiy becoming president | "
        "Magnitude 5.5 earthquake hits Turkey's Corum province | Fort Hood "
        "shooter execution set for 5 December | Bad Bunny tops Spotify 2026 "
        "with nearly 20 billion streams | Norway's ruling party moves to "
        "axe the Nobel Peace Prize committee chief")
    c.draw_wrapped(ticker, x + 14, ty + 38, CONTENT_W - 28, 1, WHITE,
                   line_height=11)

    # --- footer ----------------------------------------------------------
    c.draw_text("THE WORLD - Friday 4 December 2026 - All the news that "
                "fits on one page.", x, 1002, 1, GREY)
    return c


def output_paths():
    """Candidate locations for entry.png, best first.

    The grader runs this script from a read-only directory as an
    unprivileged user, so the copy next to the script may not be
    writable; every candidate is therefore attempted best-effort and
    failures are skipped (see main()).
    """
    paths = []
    here = os.path.dirname(os.path.abspath(__file__))
    paths.append(os.path.join(here, "entry.png"))
    env_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if env_dir:
        paths.append(os.path.join(env_dir, "entry.png"))
    if os.path.isdir("/output"):
        paths.append("/output/entry.png")
    # De-duplicate while keeping order.
    seen = set()
    unique = []
    for p in paths:
        if p not in seen:
            seen.add(p)
            unique.append(p)
    return unique


def main():
    png = encode_png(draw_front_page())
    written = []
    failed = []
    for path in output_paths():
        try:
            directory = os.path.dirname(path)
            if directory:
                os.makedirs(directory, exist_ok=True)
            with open(path, "wb") as f:
                f.write(png)
            try:
                # The grader reads outputs as another user, so the
                # file must be world-readable; a chmod failure on an
                # unusual filesystem must not discard a good write.
                os.chmod(path, 0o644)
            except OSError:
                pass
        except OSError as exc:
            # Best effort: a read-only script directory (the grader's
            # /bot) must not stop the run; the output directory is
            # still attempted next.
            failed.append((path, exc))
            continue
        written.append(path)
        print("wrote %s (%d bytes)" % (path, len(png)))
    for path, exc in failed:
        print("skipped unwritable output %s: %s" % (path, exc))
    if not written:
        raise OSError("could not write entry.png to any output path: %s"
                      % ([p for p, _ in failed],))


if __name__ == "__main__":
    main()
