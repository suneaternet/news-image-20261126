#!/usr/bin/env python3
"""News poster for 26 November 2026 -- make.fun bounty news-image-20261126.

Sums up the day's world news in one 1024x1024 image. Deterministic:
Python stdlib only (own 5x7 bitmap font, own PNG encoder via zlib),
no network access, no external assets, no randomness, no timestamps.
Run:  python3 main.py   ->   writes out/entry.png

Facts verified 27 Nov 2026 from AP, Reuters, Dow Jones, CNBC, USA Today,
Sky Sports, TalkMarkets and Europe Says (see SOURCES line on the poster):
- Houthis hit Saudi Arabia's largest refinery (Jazan) and Jizan port;
  one worker killed; coalition intercepted a drone near Jeddah and
  missiles over Riyadh; an Iranian drone killed two Italians in Kuwait;
  two ships hit Iranian mines in the Strait of Hormuz; Brent near $95.
- US markets closed for Thanksgiving. Nikkei +0.9% to 57,499; Kospi
  +0.3% to 4,711; Hang Seng +1.2%; STOXX 600 +1.8% to 636.98;
  S&P 500 futures +0.5%, Nasdaq futures +0.8%. Wed 25 Nov: S&P 500
  -0.3% after falling as much as 3.2% intraday; Dow +0.3%.
- Trump announced a US-Japan trade deal; USTR proposed tariffs on 14
  partners, capped at 15% for allies; EU threatens $84bn retaliation.
- Fuel tanker overturned on Cairo's ring road (Giza): 31 killed, 21 hurt.
- Nvidia told partners to pause Southeast Asia shipments; SpaceX cleared
  to launch 1m satellites; SoftBank to put $2bn into Intel.
- NFL Thanksgiving: Bears 39-35 Lions (Williams to Odunze, 3 sec left);
  Eagles 39-38 Cowboys (record 21-point comeback, Elliott 59-yd FG).

Revision 27 Nov 2026: markets card vertical rhythm tightened -- the
"NASDAQ FUT +0.8%" footer line sat only 2px above the card's bottom
edge. Headline lines, gold rule, bars and footer all moved up so the
last line now ends 14px above the edge. Oil figures re-verified the
same day (WSJ/Vantage: Brent ~$95, WTI ~$84 on 26 Nov) -- unchanged.
"""

import hashlib
import os
import struct
import zlib

W, H = 1024, 1024

PAPER = (247, 243, 234)
INK = (20, 33, 61)
RED = (193, 18, 31)
GOLD = (184, 148, 66)
GREY = (96, 102, 116)
WHITE = (255, 255, 255)
BORDER = (208, 202, 186)
GREEN = (18, 110, 62)

# 5x7 bitmap font: each glyph is 7 rows of 5 bits (MSB = leftmost pixel).
FONT = {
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
    '"': (0x0A, 0x0A, 0, 0, 0, 0, 0),
    "!": (0x04, 0x04, 0x04, 0x04, 0x04, 0, 0x04),
    "?": (0x0E, 0x11, 0x01, 0x02, 0x04, 0, 0x04),
    "-": (0, 0, 0, 0x0E, 0, 0, 0),
    ":": (0, 0x0C, 0x0C, 0, 0x0C, 0x0C, 0),
    ";": (0, 0x0C, 0x0C, 0, 0x0C, 0x04, 0x08),
    "(": (0x02, 0x04, 0x08, 0x08, 0x08, 0x04, 0x02),
    ")": (0x08, 0x04, 0x02, 0x02, 0x02, 0x04, 0x08),
    "/": (0x01, 0x02, 0x02, 0x04, 0x08, 0x08, 0x10),
    "%": (0x19, 0x19, 0x02, 0x04, 0x08, 0x13, 0x13),
    "$": (0x04, 0x0F, 0x14, 0x0E, 0x05, 0x1E, 0x04),
    "&": (0x0C, 0x12, 0x14, 0x08, 0x15, 0x12, 0x0D),
    "+": (0, 0x04, 0x04, 0x0E, 0x04, 0x04, 0),
    "=": (0, 0, 0x1F, 0, 0x1F, 0, 0),
    "*": (0, 0x04, 0x15, 0x0E, 0x15, 0x04, 0),
    "~": (0, 0, 0x0A, 0x15, 0, 0, 0),
    "·": (0, 0, 0, 0x0C, 0x0C, 0, 0),
    "•": (0, 0x04, 0x0E, 0x0E, 0x0E, 0x04, 0),
}

NORMALIZE = {"—": "-", "–": "-", "’": "'", "‘": "'", "“": '"', "”": '"'}


class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(w * h * 3)
        self.rect(0, 0, w, h, bg)

    def rect(self, x, y, w, h, color):
        r, g, b = color
        for yy in range(max(0, y), min(self.h, y + h)):
            base = (yy * self.w + max(0, x)) * 3
            for xx in range(max(0, x), min(self.w, x + w)):
                i = (yy * self.w + xx) * 3
                self.px[i] = r
                self.px[i + 1] = g
                self.px[i + 2] = b

    def card(self, x, y, w, h):
        self.rect(x, y, w, h, BORDER)
        self.rect(x + 1, y + 1, w - 2, h - 2, WHITE)
        self.rect(x + 1, y + 1, w - 2, 4, GOLD)

    def text(self, s, x, y, scale, color):
        cx = x
        for ch in s:
            ch = NORMALIZE.get(ch, ch)
            glyph = FONT.get(ch)
            if glyph is None:
                cx += 6 * scale
                continue
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits >> (4 - col) & 1:
                        self.rect(cx + col * scale, y + row * scale,
                                  scale, scale, color)
            cx += 6 * scale

    def text_width(self, s, scale):
        return len(s) * 6 * scale - scale

    def text_center(self, s, cx, y, scale, color):
        self.text(s, cx - self.text_width(s, scale) // 2, y, scale, color)

    def paragraph(self, s, x, y, max_w, scale, color, lh=None):
        if lh is None:
            lh = 9 * scale
        lines = []
        words = s.split(" ")
        cur = ""
        for word in words:
            trial = word if not cur else cur + " " + word
            if self.text_width(trial, scale) <= max_w:
                cur = trial
            else:
                lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
        for i, line in enumerate(lines):
            self.text(line, x, y + i * lh, scale, color)
        return len(lines)


def chunk(typ, data):
    return (struct.pack(">I", len(data)) + typ + data +
            struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF))


def write_png(canvas, path):
    ihdr = struct.pack(">IIBBBBB", canvas.w, canvas.h, 8, 2, 0, 0, 0)
    raw = b"".join(
        b"\x00" + bytes(canvas.px[y * canvas.w * 3:(y + 1) * canvas.w * 3])
        for y in range(canvas.h)
    )
    png = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) +
           chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)
    return png


def draw():
    c = Canvas(W, H, PAPER)

    # ---- Masthead -------------------------------------------------------
    c.rect(0, 0, W, 120, INK)
    c.text_center("THE WORLD IN ONE PAGE", W // 2, 30, 4, WHITE)
    c.text_center("THURSDAY 26 NOVEMBER 2026 · WORLD NEWS IN ONE IMAGE",
                  W // 2, 78, 2, GOLD)
    c.rect(0, 120, W, 4, GOLD)

    # ---- Lead story: Middle East ----------------------------------------
    c.card(32, 140, 616, 328)
    c.text("MIDDLE EAST", 52, 158, 2, RED)
    c.text("HOUTHIS HIT", 52, 190, 5, INK)
    c.text("SAUDI REFINERY", 52, 232, 5, INK)
    c.rect(52, 280, 576, 3, GOLD)
    c.paragraph("YEMEN'S REBELS STRIKE THE KINGDOM'S BIGGEST REFINERY "
                "AND ITS RED SEA PORT AS OIL JUMPS.",
                52, 296, 576, 2, INK)
    c.paragraph("A PROJECTILE HIT JIZAN PORT. THE SAUDI-LED COALITION "
                "INTERCEPTED A DRONE NEAR JEDDAH AND MISSILES OVER RIYADH. "
                "AN IRANIAN DRONE KILLED TWO ITALIANS IN KUWAIT. TWO SHIPS "
                "HIT MINES IN THE STRAIT OF HORMUZ.",
                52, 344, 576, 2, INK)
    chips = [("BRENT ~$95", 52, 136), ("1 WORKER KILLED", 200, 196),
             ("2 SHIPS MINED", 408, 172)]
    for label, cx, cw in chips:
        c.rect(cx, 440, cw, 24, RED)
        c.rect(cx + 1, 441, cw - 2, 22, WHITE)
        c.text(label, cx + (cw - c.text_width(label, 2)) // 2, 446, 2, RED)

    # ---- Markets card ----------------------------------------------------
    c.card(664, 140, 328, 328)
    c.text("MARKETS", 684, 158, 2, RED)
    c.text("ASIA RALLIES AS", 684, 190, 3, INK)
    c.text("TARIFF FEARS", 684, 216, 3, INK)
    c.text("EASE", 684, 242, 3, INK)
    c.rect(684, 270, 288, 3, GOLD)
    bars = [("NIKKEI 57,499 +0.9%", 284, 144),
            ("KOSPI 4,711 +0.3%", 316, 48),
            ("STOXX 600 +1.8%", 348, 288)]
    for label, ly, bw in bars:
        c.text(label, 684, ly, 2, INK)
        c.rect(684, ly + 18, bw, 10, GREEN)
    c.text("US MARKETS CLOSED FOR", 684, 386, 2, GREY)
    c.text("THANKSGIVING.", 684, 404, 2, GREY)
    c.text("S&P FUT +0.5%", 684, 422, 2, GREY)
    c.text("NASDAQ FUT +0.8%", 684, 440, 2, GREY)

    # ---- Middle row: trade / Cairo / tech --------------------------------
    # Trade
    c.card(32, 488, 304, 260)
    c.text("TRADE", 48, 506, 2, RED)
    c.text("TRUMP SEALS", 48, 530, 3, INK)
    c.text("JAPAN DEAL", 48, 556, 3, INK)
    c.rect(48, 592, 272, 3, GOLD)
    c.paragraph("US-JAPAN TRADE PACT ANNOUNCED. WASHINGTON PROPOSES "
                "TARIFFS ON 14 PARTNERS, CAPPED AT 15% FOR ALLIES. EU "
                "THREATENS $84BN RETALIATION.",
                48, 604, 272, 2, INK)
    # Cairo
    c.card(360, 488, 304, 260)
    c.text("EGYPT", 376, 506, 2, RED)
    c.text("31 KILLED IN", 376, 530, 3, INK)
    c.text("CAIRO FUEL", 376, 556, 3, INK)
    c.text("FIRE", 376, 582, 3, INK)
    c.rect(376, 612, 272, 3, GOLD)
    c.paragraph("FUEL TANKER OVERTURNS ON THE RING ROAD IN GIZA. BLAZE "
                "ENGULFS TRAFFIC. 21 HURT.",
                376, 624, 272, 2, INK)
    c.text("31 DEAD · 21 HURT", 376, 716, 2, RED)
    # Tech
    c.card(688, 488, 304, 260)
    c.text("TECH", 704, 506, 2, RED)
    c.text("NVIDIA PAUSES", 704, 530, 3, INK)
    c.text("SHIPMENTS", 704, 556, 3, INK)
    c.rect(704, 592, 272, 3, GOLD)
    c.paragraph("CHIP GIANT TELLS PARTNERS TO HALT SOUTHEAST ASIA "
                "DELIVERIES. SPACEX CLEARED FOR 1M SATELLITES. SOFTBANK "
                "TO PUT $2BN INTO INTEL.",
                704, 604, 272, 2, INK)

    # ---- Sport strip: Thanksgiving NFL ------------------------------------
    c.rect(0, 768, W, 128, INK)
    c.text("SPORT · THANKSGIVING NFL", 52, 784, 2, GOLD)
    c.text("BEARS 39-35 LIONS", 52, 814, 3, WHITE)
    c.text("WILLIAMS TO ODUNZE, 3 SEC LEFT", 400, 817, 2, WHITE)
    c.text("EAGLES 39-38 COWBOYS", 52, 852, 3, WHITE)
    c.text("RECORD 21-PT COMEBACK - ELLIOTT 59-YD FG", 436, 855, 2, WHITE)

    # ---- Market ticker ----------------------------------------------------
    c.rect(0, 916, W, 68, INK)
    c.text_center("NIKKEI +0.9% 57,499 · KOSPI +0.3% · STOXX 600 +1.8% · "
                  "BRENT ~$95 · WTI $84", W // 2, 930, 2, WHITE)
    c.text_center("S&P 500 -0.3% WED · DOW +0.3% · US CLOSED FOR "
                  "THANKSGIVING", W // 2, 954, 2, WHITE)

    # ---- Sources ----------------------------------------------------------
    c.text_center("SOURCES: AP · REUTERS · DOW JONES · CNBC · USA TODAY · "
                  "SKY SPORTS · 26 NOV 2026", W // 2, 996, 1, GREY)
    return c


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    out_dir = os.path.join(here, "out")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    png = write_png(draw(), path)
    print("wrote %s (%d bytes) sha256=%s"
          % (path, len(png), hashlib.sha256(png).hexdigest()))


if __name__ == "__main__":
    main()
