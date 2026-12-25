"""Proud Cat, Obvious Crime Scene.

Wordless picture: an orange cat sits smug and upright beside an
overturned terracotta flowerpot, soil spilled in a fan, one green
paw-print trail leading from the soil to the cat's clean white paws.
Pure-Python rasterizer, standard library only, entry.png 1024x1024.
"""
import os, struct, zlib, math

W = H = 1024
px = bytearray(W * H * 3)


def put(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i:i + 3] = bytes(c)


def blend(x, y, c, a):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        for k in range(3):
            px[i + k] = int(px[i + k] * (1 - a) + c[k] * a)


def rect(x0, y0, x1, y1, c):
    for y in range(int(y0), int(y1)):
        for x in range(int(x0), int(x1)):
            put(x, y, c)


def ellipse(cx, cy, rx, ry, c, a=1.0):
    for y in range(int(cy - ry), int(cy + ry + 1)):
        for x in range(int(cx - rx), int(cx + rx + 1)):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1:
                if a >= 1:
                    put(x, y, c)
                else:
                    blend(x, y, c, a)


def tri(p1, p2, p3, c):
    minx = int(min(p1[0], p2[0], p3[0])); maxx = int(max(p1[0], p2[0], p3[0]))
    miny = int(min(p1[1], p2[1], p3[1])); maxy = int(max(p1[1], p2[1], p3[1]))

    def sign(a, b, p):
        return (p[0] - b[0]) * (a[1] - b[1]) - (a[0] - b[0]) * (p[1] - b[1])

    for y in range(miny, maxy + 1):
        for x in range(minx, maxx + 1):
            d1 = sign(p1, p2, (x, y)); d2 = sign(p2, p3, (x, y)); d3 = sign(p3, p1, (x, y))
            if not ((d1 < 0 or d2 < 0 or d3 < 0) and (d1 > 0 or d2 > 0 or d3 > 0)):
                put(x, y, c)


def line(x0, y0, x1, y1, thick, c):
    steps = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
    for s in range(steps + 1):
        t = s / steps
        ellipse(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, thick, thick, c)


def save_png(path):
    raw = b"".join(b"\x00" + bytes(px[y * W * 3:(y + 1) * W * 3]) for y in range(H))

    def chunk(tag, data):
        body = tag + data
        return struct.pack(">I", len(data)) + body + struct.pack(
            ">I", zlib.crc32(body) & 0xFFFFFFFF)

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 6))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)


ORANGE = (238, 146, 58); DARK = (198, 104, 36); CREAM = (252, 244, 228)
TERRA = (186, 92, 58); TERRA_D = (148, 66, 42); SOIL = (84, 58, 38)
LEAF = (74, 158, 84); LEAF_D = (50, 118, 60)


def leaf(cx, cy, ang, size, c):
    for i in range(14):
        t = i / 13
        x = cx + math.cos(ang) * size * t
        y = cy + math.sin(ang) * size * t - 26 * t * t
        ellipse(x, y, size * 0.30 * (1 - t * 0.75), size * 0.17 * (1 - t * 0.75), c)


def draw():
    # warm cream wall, skirting, wooden floor
    for y in range(H):
        t = y / H
        rect(0, y, W, y + 1, (int(250 - 18 * t), int(238 - 22 * t), int(214 - 26 * t)))
    rect(0, 700, W, H, (196, 148, 102))
    rect(0, 700, W, 724, (214, 168, 120))
    for x in range(0, W, 205):
        rect(x, 724, x + 5, H, (172, 126, 84))
    # window light patch, upper left
    rect(90, 90, 390, 430, (255, 248, 220))
    rect(90, 90, 390, 108, (196, 160, 120)); rect(90, 412, 390, 430, (196, 160, 120))
    rect(90, 90, 108, 430, (196, 160, 120)); rect(372, 90, 390, 430, (196, 160, 120))
    rect(232, 90, 248, 430, (196, 160, 120)); rect(90, 252, 390, 268, (196, 160, 120))
    ellipse(300, 170, 42, 42, (255, 214, 110))
    # overturned flowerpot on its side, right of centre, mouth facing left
    ellipse(760, 858, 230, 40, (160, 112, 70), 0.55)
    tri((640, 700), (880, 760), (880, 900), TERRA)
    tri((640, 700), (640, 860), (880, 900), TERRA)
    ellipse(880, 830, 52, 96, TERRA_D)
    ellipse(648, 780, 44, 92, TERRA_D)
    ellipse(648, 780, 30, 74, (58, 40, 26))
    rect(852, 724, 906, 936, TERRA)
    ellipse(879, 724, 27, 16, TERRA_D); ellipse(879, 936, 27, 16, TERRA_D)
    # soil fan spilling from the mouth toward the cat
    ellipse(520, 856, 190, 52, SOIL)
    ellipse(420, 884, 140, 40, (96, 68, 44))
    ellipse(610, 820, 110, 34, (72, 48, 32))
    for (x, y, r) in [(350, 842, 17), (470, 916, 14), (640, 896, 18), (300, 892, 12), (560, 928, 12)]:
        ellipse(x, y, r, r * 0.62, SOIL)
    # the plant, uprooted, lying in the soil with roots up
    # (revised after viewing the render: wider, flatter leaves so it
    # reads as a fallen houseplant, not a green cone)
    for ang, sz in [(-2.9, 170), (-2.45, 205), (-2.0, 190), (-1.55, 150), (-3.25, 130)]:
        leaf(520, 824, ang, sz, LEAF if sz > 160 else LEAF_D)
    for i in range(7):
        line(540, 836, 560 + i * 16, 782 - (i % 3) * 22, 4, (214, 196, 160))
    # one broken shard
    tri((688, 922), (756, 946), (700, 968), TERRA)
    tri((688, 922), (756, 946), (726, 914), TERRA_D)
    # orange cat, bolt upright and serene, left of the mess
    ellipse(300, 872, 168, 38, (160, 112, 70), 0.55)
    for i in range(30):  # tail curled around, tip white
        ang = math.radians(165 - i * 5.4)
        c = CREAM if i > 24 else ORANGE
        ellipse(300 + 196 * math.cos(ang), 838 + 66 * math.sin(ang), 27, 22, c)
    for i in range(0, 30, 6):
        ang = math.radians(165 - i * 5.4)
        ellipse(300 + 196 * math.cos(ang), 838 + 66 * math.sin(ang), 11, 9, DARK)
    ellipse(300, 656, 158, 186, ORANGE)
    ellipse(300, 720, 100, 128, CREAM)
    for dx in (-116, -60, 60, 116):
        line(300 + dx, 596, 300 + dx * 1.06, 676, 10, DARK)
    rect(240, 706, 288, 848, ORANGE)
    rect(312, 706, 360, 848, ORANGE)
    ellipse(264, 856, 40, 22, CREAM)   # suspiciously clean white paws
    ellipse(336, 856, 40, 22, CREAM)
    line(264, 846, 264, 864, 4, (214, 202, 188))
    line(336, 846, 336, 864, 4, (214, 202, 188))
    tri((182, 436), (164, 258), (288, 356), DARK)
    tri((418, 436), (436, 258), (312, 356), DARK)
    tri((200, 400), (190, 300), (264, 364), (250, 186, 190))
    tri((400, 400), (410, 300), (336, 364), (250, 186, 190))
    ellipse(300, 474, 166, 142, ORANGE)
    ellipse(300, 546, 96, 66, CREAM)
    for dx in (-48, 0, 48):  # M forehead marking
        line(300 + dx, 352, 300 + dx, 404, 9, DARK)
    # closed, smug eyes: two calm downward arcs
    for cx in (234, 366):
        for i in range(21):
            t = i / 20
            ellipse(cx - 34 + 68 * t, 474 + 20 * math.sin(math.pi * t), 7, 7, (70, 44, 30))
    line(196, 424, 258, 414, 8, DARK)
    line(404, 424, 342, 414, 8, DARK)
    tri((282, 528), (318, 528), (300, 548), (232, 122, 130))
    # tiny satisfied smile
    for i in range(21):
        t = i / 20
        ellipse(300 - 36 + 72 * t, 562 + 16 * math.sin(math.pi * t), 6, 6, (140, 92, 80))
    ellipse(192, 540, 32, 18, (250, 184, 184), 0.75)
    ellipse(408, 540, 32, 18, (250, 184, 184), 0.75)
    for s in (-1, 1):
        for dy in (-16, 2, 20):
            line(300 + s * 68, 536 + dy, 300 + s * 182, 524 + dy * 2, 4, (255, 255, 255))
    # soil paw-print trail from the spill to the clean paws
    for (x, y) in [(430, 918), (500, 946), (576, 930)]:
        ellipse(x, y, 17, 13, SOIL)
        for dx in (-18, 0, 18):
            ellipse(x + dx, y - 20, 8, 9, SOIL)


def main():
    draw()
    out = os.environ.get("MAKEFUN_OUTPUT_DIR") or os.environ.get("OUTPUT_DIR", "/output")
    os.makedirs(out, exist_ok=True)
    save_png(os.path.join(out, "entry.png"))


if __name__ == "__main__":
    main()
