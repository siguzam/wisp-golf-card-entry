import os
import struct
import zlib


FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01111", "10000", "10000", "10000", "10000", "10000", "01111"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01111", "10000", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("11111", "00100", "00100", "00100", "00100", "00100", "11111"),
    "J": ("00111", "00010", "00010", "00010", "10010", "10010", "01100"),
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
    "W": ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00010", "00100", "01000", "11111"),
    "3": ("11110", "00001", "00001", "01110", "00001", "00001", "11110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "10000", "11110", "00001", "00001", "11110"),
    "6": ("01110", "10000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00001", "01110"),
    " ": ("00000",) * 7, "-": ("00000", "00000", "00000", "11111", "00000", "00000", "00000"),
    ",": ("00000", "00000", "00000", "00000", "00110", "00100", "01000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "00110", "00110"),
    ":": ("00000", "00110", "00110", "00000", "00110", "00110", "00000"),
    "'": ("00100", "00100", "00010", "00000", "00000", "00000", "00000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00010", "00100", "00000", "00100"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
}


class Canvas:
    def __init__(self, width, height, color):
        self.width = width
        self.height = height
        self.pixels = bytearray(color * (width * height))

    def put(self, x, y, color):
        if 0 <= x < self.width and 0 <= y < self.height:
            i = (y * self.width + x) * 3
            self.pixels[i:i + 3] = bytes(color)

    def rect(self, x, y, w, h, color):
        for py in range(max(0, y), min(self.height, y + h)):
            start = (py * self.width + max(0, x)) * 3
            end = (py * self.width + min(self.width, x + w)) * 3
            if end > start:
                self.pixels[start:end] = bytes(color) * ((end - start) // 3)

    def line(self, x0, y0, x1, y1, color, width=1):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        while True:
            self.circle(x0, y0, max(0, width // 2), color)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x0 += sx
            if e2 < dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, radius, color):
        r2 = radius * radius
        for y in range(max(0, cy - radius), min(self.height, cy + radius + 1)):
            for x in range(max(0, cx - radius), min(self.width, cx + radius + 1)):
                if (x - cx) ** 2 + (y - cy) ** 2 <= r2:
                    self.put(x, y, color)

    def ellipse(self, cx, cy, rx, ry, color):
        for y in range(max(0, cy - ry), min(self.height, cy + ry + 1)):
            for x in range(max(0, cx - rx), min(self.width, cx + rx + 1)):
                if ((x - cx) / max(1, rx)) ** 2 + ((y - cy) / max(1, ry)) ** 2 <= 1:
                    self.put(x, y, color)

    def text(self, x, y, value, color, scale=1):
        cursor = x
        for char in value.upper():
            glyph = FONT.get(char, FONT["?"])
            for row, bits in enumerate(glyph):
                for col, bit in enumerate(bits):
                    if bit == "1":
                        self.rect(cursor + col * scale, y + row * scale, scale, scale, color)
            cursor += 6 * scale
        return cursor

    def png(self, path):
        raw = b"".join(b"\x00" + self.pixels[y * self.width * 3:(y + 1) * self.width * 3]
                       for y in range(self.height))

        def chunk(kind, data):
            body = kind + data
            return struct.pack(">I", len(data)) + body + struct.pack(">I", zlib.crc32(body) & 0xffffffff)

        data = (b"\x89PNG\r\n\x1a\n" +
                chunk(b"IHDR", struct.pack(">2I5B", self.width, self.height, 8, 2, 0, 0, 0)) +
                chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))
        with open(path, "wb") as f:
            f.write(data)


def draw_card():
    teal = (12, 54, 58)
    deep = (8, 38, 43)
    cream = (247, 238, 211)
    ink = (27, 55, 53)
    gold = (202, 157, 72)
    pale = (255, 248, 226)
    c = Canvas(1024, 1024, deep)

    # Quiet background medallions frame the card.
    c.circle(91, 144, 77, teal)
    c.circle(944, 876, 116, teal)
    c.ellipse(835, 155, 28, 6, gold)
    c.ellipse(190, 891, 38, 7, gold)
    c.rect(70, 54, 884, 916, cream)
    c.rect(83, 67, 858, 890, gold)
    c.rect(89, 73, 846, 878, cream)
    c.rect(103, 87, 818, 850, gold)
    c.rect(107, 91, 810, 842, cream)

    # Header and ornamental separators.
    c.text(184, 116, "THE WISP OPEN", ink, 8)
    c.line(151, 191, 873, 191, gold, 3)
    c.circle(139, 191, 6, gold)
    c.circle(885, 191, 6, gold)

    # Wisp character: layered soft body, gold trim, tiny golf flag.
    c.ellipse(512, 337, 135, 120, gold)
    c.ellipse(512, 331, 126, 112, teal)
    c.ellipse(512, 356, 76, 48, (21, 75, 76))
    c.circle(470, 320, 9, ink)
    c.circle(554, 320, 9, ink)
    c.circle(473, 317, 3, pale)
    c.circle(557, 317, 3, pale)
    c.ellipse(512, 346, 18, 10, gold)
    c.line(476, 371, 496, 381, pale, 4)
    c.line(496, 381, 515, 381, pale, 4)
    c.line(515, 381, 535, 371, pale, 4)
    c.ellipse(512, 437, 75, 12, gold)
    c.line(640, 281, 640, 399, ink, 5)
    c.line(643, 286, 705, 301, gold, 4)
    c.line(705, 301, 643, 319, gold, 4)
    c.line(643, 286, 643, 319, gold, 4)
    c.ellipse(644, 411, 33, 7, ink)
    c.text(397, 455, "PIPPA EMBER", ink, 4)
    c.text(331, 493, "CHEERFUL, COUNTS EVERY BYTE TWICE", ink, 2)

    # Scorecard table.
    left, right = 140, 884
    top = 543
    c.rect(left, top, right - left, 36, ink)
    c.text(156, top + 10, "HOLE", pale, 2)
    c.text(682, top + 10, "PAR", pale, 2)
    c.text(762, top + 10, "STROKES", pale, 2)
    rows = [
        ("1 ADD WHAT YOU CAN", "170"),
        ("2 FIZZ BY THE RULES", "234"),
        ("3 LETTER COUNT", "227"),
        ("4 LOOK AND SAY", "250"),
        ("5 ROMAN SUM", "406"),
        ("6 NUMBER SPIRAL", "238"),
        ("7 GAME OF LIFE", "511"),
        ("8 PRIME FACTORS", "315"),
        ("9 THE WAY OUT", "596"),
        ("10 THE CALCULATOR", "593"),
    ]
    row_h = 29
    for index, (label, par) in enumerate(rows):
        y = top + 36 + index * row_h
        if index % 2 == 0:
            c.rect(left, y, right - left, row_h, (239, 226, 194))
        c.line(left, y + row_h, right, y + row_h, gold, 1)
        c.text(156, y + 9, label, ink, 2)
        c.text(690, y + 9, par, ink, 2)
        c.text(790, y + 9, "-", ink, 2)
    c.line(663, top, 663, top + 36 + len(rows) * row_h, gold, 1)
    c.line(748, top, 748, top + 36 + len(rows) * row_h, gold, 1)

    c.line(140, 886, 884, 886, gold, 3)
    c.text(175, 903, "ROUND NOT PLAYED YET", ink, 3)
    c.text(350, 941, "TOTAL PAR 3540", ink, 5)
    return c


def main():
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(output_dir, exist_ok=True)
    draw_card().png(os.path.join(output_dir, "entry.png"))


if __name__ == "__main__":
    main()
