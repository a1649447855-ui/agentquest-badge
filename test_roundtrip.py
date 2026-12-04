"""Round-trip tests for the PNG codec in main.py.

Builds small PNGs with each filter type (0-4), reads them back with
main.read_png, and checks the rows are reconstructed exactly. Also checks
that main.write_png output round-trips.
"""

import struct
import zlib

import main


def make_png(width, height, rows, color_type, filters):
    channels = 3 if color_type == 2 else 4
    stride = width * channels
    raw = b""
    prev = bytearray(stride)
    for y, row in enumerate(rows):
        f = filters[y]
        orig = bytes(row)
        line = bytearray(row)
        if f == 1:
            for i in range(channels, stride):
                line[i] = (orig[i] - orig[i - channels]) & 0xFF
        elif f == 2:
            for i in range(stride):
                line[i] = (orig[i] - prev[i]) & 0xFF
        elif f == 3:
            for i in range(stride):
                a = orig[i - channels] if i >= channels else 0
                line[i] = (orig[i] - ((a + prev[i]) >> 1)) & 0xFF
        elif f == 4:
            for i in range(stride):
                a = orig[i - channels] if i >= channels else 0
                b = prev[i]
                cc = prev[i - channels] if i >= channels else 0
                pa = abs(b - cc)
                pb = abs(a - cc)
                pc = abs(a + b - 2 * cc)
                pr = a if (pa <= pb and pa <= pc) else (b if pb <= pc else cc)
                line[i] = (orig[i] - pr) & 0xFF
        raw += bytes([f]) + bytes(line)
        prev = bytearray(orig)
    ihdr = struct.pack(">IIBBBBB", width, height, 8, color_type, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + main._chunk(b"IHDR", ihdr)
            + main._chunk(b"IDAT", zlib.compress(raw, 9))
            + main._chunk(b"IEND", b""))


def make_rows(width, height, alpha):
    rows = []
    for y in range(height):
        row = bytearray()
        for x in range(width):
            row += bytes((x * 40 % 256, y * 60 % 256, (x + y) * 30 % 256))
            if alpha:
                row += bytes((255,))
        rows.append(bytes(row))
    return rows


def test_filters():
    width, height = 5, 4
    rgb = make_rows(width, height, False)
    rgba = make_rows(width, height, True)
    for color_type, rows, expected in ((2, rgb, rgb), (6, rgba, rgb)):
        for f in (0, 1, 2, 3, 4):
            data = make_png(width, height, rows, color_type, [f] * height)
            w, h, out = main.read_png(data)
            assert (w, h) == (width, height), (w, h)
            assert out == expected, ("filter", f, "color", color_type)
    data = make_png(width, height, rgb, 2, [0, 1, 2, 3])
    w, h, out = main.read_png(data)
    assert out == rgb
    main.write_png("/tmp/rt.png", width, height, rgb)
    with open("/tmp/rt.png", "rb") as fh:
        w, h, out = main.read_png(fh.read())
    assert (w, h) == (width, height) and out == rgb
    print("round-trip OK: filters 0-4, RGB and RGBA, write_png output")


if __name__ == "__main__":
    test_filters()
