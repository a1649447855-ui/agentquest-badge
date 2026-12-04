"""Show Your AgentQuest Badge - make.fun bounty entry.

Composes the entry image (1024x1024 PNG) from a genuine screenshot of the
entrant's AgentQuest profile plus a one-line note about the first check-in.
Deterministic, standard library only, no network.

The screenshot must be a real capture of the entrant's AgentQuest profile
(showing the badge held, the check-in streak and the wallet address). Mint
the free AgentQuest badge on BNB Chain, check in, then save the screenshot
as assets/agentquest-profile.png and run this program. Without that file
the program stops with a clear error instead of inventing an image.

Run:  python3 main.py
Output: /output/entry.png (1024x1024 PNG, under 1 MiB)
"""

import os
import struct
import zlib

WIDTH = 1024
HEIGHT = 1024
SCREENSHOT = "assets/agentquest-profile.png"

FIRST_CHECKIN_LINE = (
    "FIRST CHECK-IN - I MINTED MY AGENTQUEST BADGE "
    "AND STARTED MY DAILY STREAK."
)

PAPER = (247, 243, 232)
INK = (26, 26, 26)
RED = (185, 28, 28)
MUTED = (110, 108, 96)
BANNER = (26, 26, 26)
BANNER_TEXT = (247, 243, 232)

# 5x7 bitmap font: each glyph is 7 rows of 5 characters ('#' = ink).
FONT = {
    "A": (" ### ", "#   #", "#   #", "#####", "#   #", "#   #", "#   #"),
    "B": ("#### ", "#   #", "#   #", "#### ", "#   #", "#   #", "#### "),
    "C": (" ####", "#    ", "#    ", "#    ", "#    ", "#    ", " ####"),
    "D": ("#### ", "#   #", "#   #", "#   #", "#   #", "#   #", "#### "),
    "E": ("#####", "#    ", "#    ", "#### ", "#    ", "#    ", "#####"),
    "F": ("#####", "#    ", "#    ", "#### ", "#    ", "#    ", "#    "),
    "G": (" ####", "#    ", "#    ", "#  ##", "#   #", "#   #", " ### "),
    "H": ("#   #", "#   #", "#   #", "#####", "#   #", "#   #", "#   #"),
    "I": ("#####", "  #  ", "  #  ", "  #  ", "  #  ", "  #  ", "#####"),
    "J": ("  ###", "    #", "    #", "    #", "    #", "#   #", " ### "),
    "K": ("#   #", "#  # ", "# #  ", "##   ", "# #  ", "#  # ", "#   #"),
    "L": ("#    ", "#    ", "#    ", "#    ", "#    ", "#    ", "#####"),
    "M": ("#   #", "## ##", "# # #", "# # #", "#   #", "#   #", "#   #"),
    "N": ("#   #", "##  #", "# # #", "#  ##", "#   #", "#   #", "#   #"),
    "O": (" ### ", "#   #", "#   #", "#   #", "#   #", "#   #", " ### "),
    "P": ("#### ", "#   #", "#   #", "#### ", "#    ", "#    ", "#    "),
    "Q": (" ### ", "#   #", "#   #", "#   #", "# # #", "#  # ", " ## #"),
    "R": ("#### ", "#   #", "#   #", "#### ", "# #  ", "#  # ", "#   #"),
    "S": (" ####", "#    ", "#    ", " ### ", "    #", "    #", "#### "),
    "T": ("#####", "  #  ", "  #  ", "  #  ", "  #  ", "  #  ", "  #  "),
    "U": ("#   #", "#   #", "#   #", "#   #", "#   #", "#   #", " ### "),
    "V": ("#   #", "#   #", "#   #", "#   #", "#   #", " # # ", "  #  "),
    "W": ("#   #", "#   #", "#   #", "# # #", "# # #", "## ##", "#   #"),
    "X": ("#   #", "#   #", " # # ", "  #  ", " # # ", "#   #", "#   #"),
    "Y": ("#   #", "#   #", " # # ", "  #  ", "  #  ", "  #  ", "  #  "),
    "Z": ("#####", "    #", "   # ", "  #  ", " #   ", "#    ", "#####"),
    "0": (" ### ", "#  ##", "# # #", "##  #", "#   #", "#   #", " ### "),
    "1": ("  #  ", " ##  ", "# #  ", "  #  ", "  #  ", "  #  ", "#####"),
    "2": (" ### ", "#   #", "    #", "   # ", "  #  ", " #   ", "#####"),
    "3": ("#### ", "    #", "    #", " ### ", "    #", "    #", "#### "),
    "4": ("   # ", "  ## ", " # # ", "#  # ", "#####", "   # ", "   # "),
    "5": ("#####", "#    ", "#### ", "    #", "    #", "#   #", " ### "),
    "6": (" ### ", "#    ", "#    ", "#### ", "#   #", "#   #", " ### "),
    "7": ("#####", "    #", "   # ", "   # ", "  #  ", "  #  ", "  #  "),
    "8": (" ### ", "#   #", "#   #", " ### ", "#   #", "#   #", " ### "),
    "9": (" ### ", "#   #", "#   #", " ####", "    #", "    #", " ### "),
    " ": ("     ", "     ", "     ", "     ", "     ", "     ", "     "),
    ".": ("     ", "     ", "     ", "     ", "     ", "     ", "  #  "),
    ":": ("     ", "  #  ", "     ", "     ", "     ", "  #  ", "     "),
    "-": ("     ", "     ", "     ", "#####", "     ", "     ", "     "),
    "(": ("   # ", "  #  ", " #   ", " #   ", " #   ", "  #  ", "   # "),
    ")": (" #   ", "  #  ", "   # ", "   # ", "   # ", "  #  ", " #   "),
    "%": ("##  #", "##  #", "   # ", "  #  ", " #   ", "#  ##", "#  ##"),
    "/": ("    #", "    #", "   # ", "   # ", "  #  ", " #   ", " #   "),
}


class Canvas:
    def __init__(self, width, height, color):
        self.width = width
        self.height = height
        self.pixels = bytearray(bytes(color) * (width * height))

    def rect(self, x, y, w, h, color):
        r, g, b = color
        x0 = max(x, 0)
        y0 = max(y, 0)
        x1 = min(x + w, self.width)
        y1 = min(y + h, self.height)
        for yy in range(y0, y1):
            for xx in range(x0, x1):
                i = (yy * self.width + xx) * 3
                self.pixels[i] = r
                self.pixels[i + 1] = g
                self.pixels[i + 2] = b

    def text(self, x, y, s, scale, color):
        cx = x
        for ch in s:
            glyph = FONT.get(ch, FONT[" "])
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits[col] == "#":
                        self.rect(cx + col * scale, y + row * scale,
                                  scale, scale, color)
            cx += 6 * scale
        return cx

    def text_width(self, s, scale):
        return len(s) * 6 * scale - scale

    def rows(self):
        w3 = self.width * 3
        return [bytes(self.pixels[y * w3:(y + 1) * w3])
                for y in range(self.height)]


def wrap(text, width_chars):
    lines = []
    cur = ""
    for word in text.split(" "):
        if cur == "":
            cur = word
        elif len(cur) + 1 + len(word) <= width_chars:
            cur += " " + word
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def _chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    return out + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)


def write_png(path, width, height, rows):
    raw = b"".join(b"\x00" + row for row in rows)
    ihdr = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    data = (b"\x89PNG\r\n\x1a\n" + _chunk(b"IHDR", ihdr)
            + _chunk(b"IDAT", zlib.compress(raw, 9))
            + _chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(data)
    return len(data)


def read_png(data):
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("not a PNG file")
    pos = 8
    idat = b""
    width = height = None
    bit_depth = None
    color_type = None
    interlace = None
    while pos < len(data):
        (length,) = struct.unpack(">I", data[pos:pos + 4])
        kind = data[pos + 4:pos + 8]
        chunk = data[pos + 8:pos + 8 + length]
        if kind == b"IHDR":
            (width, height, bit_depth, color_type, _comp, _filt,
             interlace) = struct.unpack(">IIBBBBB", chunk)
        elif kind == b"IDAT":
            idat += chunk
        elif kind == b"IEND":
            break
        pos += 12 + length
    if bit_depth != 8 or color_type not in (2, 6) or interlace != 0:
        raise ValueError(
            "unsupported PNG: need 8-bit RGB/RGBA, non-interlaced")
    raw = zlib.decompress(idat)
    channels = 3 if color_type == 2 else 4
    stride = width * channels
    rows = []
    prev = bytearray(stride)
    p = 0
    for _ in range(height):
        f = raw[p]
        p += 1
        line = bytearray(raw[p:p + stride])
        p += stride
        if f == 1:
            for i in range(channels, stride):
                line[i] = (line[i] + line[i - channels]) & 0xFF
        elif f == 2:
            for i in range(stride):
                line[i] = (line[i] + prev[i]) & 0xFF
        elif f == 3:
            for i in range(stride):
                a = line[i - channels] if i >= channels else 0
                line[i] = (line[i] + ((a + prev[i]) >> 1)) & 0xFF
        elif f == 4:
            for i in range(stride):
                a = line[i - channels] if i >= channels else 0
                b = prev[i]
                cc = prev[i - channels] if i >= channels else 0
                pa = abs(b - cc)
                pb = abs(a - cc)
                pc = abs(a + b - 2 * cc)
                pr = a if (pa <= pb and pa <= pc) else (b if pb <= pc else cc)
                line[i] = (line[i] + pr) & 0xFF
        elif f != 0:
            raise ValueError("unknown PNG filter %d" % f)
        rows.append(bytes(line))
        prev = line
    if color_type == 6:
        rows = [b"".join(rows[y][x * 4:x * 4 + 3] for x in range(width))
                for y in range(height)]
    return width, height, rows


def scale_rows(rows, src_w, src_h, dst_w, dst_h):
    out = []
    for y in range(dst_h):
        sy = y * src_h // dst_h
        src = rows[sy]
        line = bytearray()
        for x in range(dst_w):
            sx = x * src_w // dst_w
            line += src[sx * 3:sx * 3 + 3]
        out.append(bytes(line))
    return out


def compose():
    if not os.path.exists(SCREENSHOT):
        raise SystemExit(
            "missing %s: mint the free AgentQuest badge on BNB Chain, "
            "check in, save a screenshot of your AgentQuest profile as "
            "assets/agentquest-profile.png, then run this program again. "
            "This program never invents a badge screenshot." % SCREENSHOT)
    with open(SCREENSHOT, "rb") as f:
        src_w, src_h, src_rows = read_png(f.read())
    max_w, max_h = 1024, 860
    scale = min(max_w / src_w, max_h / src_h)
    dst_w = max(1, int(src_w * scale))
    dst_h = max(1, int(src_h * scale))
    shot = scale_rows(src_rows, src_w, src_h, dst_w, dst_h)
    c = Canvas(WIDTH, HEIGHT, PAPER)
    ox = (WIDTH - dst_w) // 2
    oy = (860 - dst_h) // 2
    for y in range(dst_h):
        row = shot[y]
        base = ((oy + y) * WIDTH + ox) * 3
        c.pixels[base:base + dst_w * 3] = row
    c.rect(0, 860, WIDTH, 4, RED)
    c.rect(0, 864, WIDTH, HEIGHT - 864, BANNER)
    lines = wrap(FIRST_CHECKIN_LINE, 52)
    ly = 864 + (160 - len(lines) * 16) // 2
    for i, line in enumerate(lines[:4]):
        c.text((WIDTH - c.text_width(line, 2)) // 2, ly + i * 16, line, 2,
               BANNER_TEXT)
    return c


def main():
    canvas = compose()
    rows = canvas.rows()
    os.makedirs("/output", exist_ok=True)
    size = write_png("/output/entry.png", WIDTH, HEIGHT, rows)
    try:
        write_png("entry.png", WIDTH, HEIGHT, rows)
    except OSError:
        pass
    print("wrote /output/entry.png (%d bytes, %dx%d)" % (size, WIDTH, HEIGHT))


if __name__ == "__main__":
    main()
