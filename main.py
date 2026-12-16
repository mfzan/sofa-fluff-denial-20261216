#!/usr/bin/env python3
"""Sofa Fluff Denial — editorial cartoon, stdlib only.

Draws a golden retriever sitting proudly amid exploded sofa fluff,
wearing the fluff as a wig and beard, halo on, side-eyeing away,
one paw still planted on the torn cushion. Rendered at 2x and
box-downsampled to a 1024x1024 PNG written manually (zlib+struct).
"""
import math
import os
import struct
import zlib

S = 2                 # supersample factor
W = H = 1024
SW, SH = W * S, H * S
buf = bytearray(SW * SH * 3)

INK = (43, 33, 24)
WALL = (247, 232, 201)
WALL2 = (240, 214, 168)
FLOOR = (201, 139, 90)
FLOOR_D = (172, 112, 68)
RUG = (228, 87, 46)
RUG_D = (196, 66, 34)
SOFA = (31, 122, 140)
SOFA_D = (22, 92, 108)
SOFA_L = (52, 152, 168)
GOLD = (233, 161, 59)
GOLD_D = (185, 111, 36)
GOLD_L = (246, 190, 96)
CREAM = (255, 243, 214)
FLUFF = (255, 255, 255)
FLUFF_S = (222, 235, 245)
RED = (214, 48, 49)
PINK = (244, 143, 177)
WHITE = (255, 255, 255)


def span(y, x0, x1, c):
    if y < 0 or y >= SH:
        return
    x0 = max(0, int(x0)); x1 = min(SW - 1, int(x1))
    if x1 < x0:
        return
    i = (y * SW + x0) * 3
    buf[i:i + (x1 - x0 + 1) * 3] = bytes(c) * (x1 - x0 + 1)


def ellipse(cx, cy, rx, ry, c, rot=0.0):
    cx, cy, rx, ry = cx * S, cy * S, rx * S, ry * S
    if rot == 0.0:
        for y in range(int(cy - ry), int(cy + ry) + 1):
            t = (y - cy) / ry
            if abs(t) > 1:
                continue
            dx = rx * math.sqrt(1 - t * t)
            span(y, cx - dx, cx + dx, c)
    else:
        ca, sa = math.cos(rot), math.sin(rot)
        ext = math.sqrt((rx * ca) ** 2 + (ry * sa) ** 2)
        exty = math.sqrt((rx * sa) ** 2 + (ry * ca) ** 2)
        for y in range(int(cy - exty), int(cy + exty) + 1):
            dy = y - cy
            # solve ( (dx ca + dy sa)/rx )^2 + ( (-dx sa + dy ca)/ry )^2 = 1
            A = (ca / rx) ** 2 + (sa / ry) ** 2
            B = 2 * dy * (ca * sa / rx ** 2 - sa * ca / ry ** 2)
            C = (dy * sa / rx) ** 2 + (dy * ca / ry) ** 2 - 1
            disc = B * B - 4 * A * C
            if disc < 0:
                continue
            sq = math.sqrt(disc)
            span(y, cx + (-B - sq) / (2 * A), cx + (-B + sq) / (2 * A), c)


def oellipse(cx, cy, rx, ry, c, w=7, rot=0.0, ink=INK):
    ellipse(cx, cy, rx + w, ry + w, ink, rot)
    ellipse(cx, cy, rx, ry, c, rot)


def rrect(x, y, w, h, r, c):
    x, y, w, h, r = x * S, y * S, w * S, h * S, r * S
    for yy in range(int(y), int(y + h) + 1):
        if yy < y + r:
            dy = y + r - yy
        elif yy > y + h - r:
            dy = yy - (y + h - r)
        else:
            dy = 0
        inset = r - math.sqrt(max(0.0, r * r - dy * dy)) if dy else 0
        span(yy, x + inset, x + w - inset, c)


def orrect(x, y, w, h, r, c, lw=7):
    rrect(x - lw, y - lw, w + 2 * lw, h + 2 * lw, r + lw, INK)
    rrect(x, y, w, h, r, c)


def poly(pts, c, lw=0):
    P = [(x * S, y * S) for x, y in pts]
    ys = [p[1] for p in P]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        xs = []
        for i in range(len(P)):
            x1, y1 = P[i]; x2, y2 = P[(i + 1) % len(P)]
            if (y1 <= y < y2) or (y2 <= y < y1):
                xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            span(y, xs[i], xs[i + 1], c)
    if lw:
        for i in range(len(pts)):
            line(pts[i], pts[(i + 1) % len(pts)], lw, INK)


def line(p1, p2, w, c):
    x1, y1 = p1[0] * S, p1[1] * S
    x2, y2 = p2[0] * S, p2[1] * S
    r = w * S / 2
    dx, dy = x2 - x1, y2 - y1
    L2 = dx * dx + dy * dy or 1
    for y in range(int(min(y1, y2) - r), int(max(y1, y2) + r) + 1):
        for x in range(int(min(x1, x2) - r), int(max(x1, x2) + r) + 1):
            t = max(0.0, min(1.0, ((x - x1) * dx + (y - y1) * dy) / L2))
            px, py = x1 + t * dx, y1 + t * dy
            if (x - px) ** 2 + (y - py) ** 2 <= r * r and 0 <= x < SW and 0 <= y < SH:
                i = (y * SW + x) * 3
                buf[i:i + 3] = bytes(c)


def oline(p1, p2, w, c, lw=6):
    line(p1, p2, w + 2 * lw, INK)
    line(p1, p2, w, c)


def curve(p0, p1, p2, w, c):
    steps = 60
    for i in range(steps + 1):
        t = i / steps
        x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0]
        y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]
        ellipse(x, y, w / 2, w / 2, c)


def ocurve(p0, p1, p2, w, c, lw=6):
    curve(p0, p1, p2, w + 2 * lw, INK)
    curve(p0, p1, p2, w, c)


def arc(cx, cy, rx, ry, a0, a1, w, c):
    steps = 80
    for i in range(steps + 1):
        a = a0 + (a1 - a0) * i / steps
        ellipse(cx + rx * math.cos(a), cy + ry * math.sin(a), w / 2, w / 2, c)


def cloud(cx, cy, scale, shade=True):
    """Fluff puff: union of circles, ink rim, soft shade blobs."""
    blobs = [(-0.55, 0.12, 0.42), (-0.25, -0.22, 0.5), (0.12, -0.3, 0.55),
             (0.48, -0.1, 0.46), (0.62, 0.22, 0.36), (0.2, 0.28, 0.48),
             (-0.2, 0.3, 0.44)]
    for dx, dy, r in blobs:
        ellipse(cx + dx * scale, cy + dy * scale, r * scale + 6, r * scale * 0.82 + 6, INK)
    for dx, dy, r in blobs:
        ellipse(cx + dx * scale, cy + dy * scale, r * scale, r * scale * 0.82, FLUFF)
    if shade:
        for dx, dy, r in blobs[::3]:
            ellipse(cx + dx * scale - r * scale * 0.2, cy + dy * scale + r * scale * 0.4,
                    r * scale * 0.34, r * scale * 0.2, FLUFF_S)


def draw():
    # ---- room ----
    rrect(-10, -10, 1044, 760, 0, WALL)
    for x in range(0, 1024, 128):                     # wall panels
        line((x, 0), (x, 730), 4, WALL2)
    rrect(-10, 720, 1044, 320, 0, FLOOR)
    line((0, 720), (1024, 720), 8, INK)
    for i, y in enumerate(range(770, 1024, 62)):      # floor planks
        line((0, y), (1024, y), 5, FLOOR_D)
        line(((i * 340) % 1024, y - 62), ((i * 340) % 1024, y), 5, FLOOR_D)
    oellipse(512, 905, 470, 105, RUG, 7)             # rug
    ellipse(512, 905, 400, 82, RUG_D)
    ellipse(512, 905, 330, 62, RUG)

    # crooked picture frame (the blast shook it)
    poly([(96, 84), (300, 58), (318, 216), (112, 244)], (150, 96, 52), 7)
    poly([(122, 106), (282, 86), (294, 198), (134, 220)], (168, 216, 234))
    ellipse(208, 128, 34, 34, (250, 205, 80))         # sun in picture
    poly([(134, 220), (200, 156), (252, 220)], (90, 160, 90))
    poly([(210, 220), (262, 170), (294, 198), (294, 220)], (70, 140, 80))
    # wall clock, tilted, stopped at the moment of the crime
    oellipse(838, 150, 78, 78, WHITE, 8)
    for a in range(0, 360, 30):
        r1 = math.radians(a)
        line((838 + 60 * math.cos(r1), 150 + 60 * math.sin(r1)),
             (838 + 70 * math.cos(r1), 150 + 70 * math.sin(r1)), 6, INK)
    line((838, 150), (838, 102), 9, INK)
    line((838, 150), (882, 172), 9, INK)
    ellipse(838, 150, 10, 10, RED)

    # ---- sofa ----
    for lx in (150, 846):                             # legs
        orrect(lx, 742, 30, 58, 8, (120, 76, 42), 6)
    orrect(96, 330, 832, 330, 70, SOFA, 9)            # backrest
    orrect(140, 372, 330, 250, 46, SOFA_L, 7)         # left back cushion
    orrect(554, 372, 330, 250, 46, SOFA_L, 7)         # right back cushion
    # torn right cushion: big zigzag rip with fluff bursting out over the arm
    rip = [(628, 408), (700, 462), (652, 500), (728, 542), (668, 592),
           (762, 606), (812, 540), (776, 488), (838, 442), (770, 402), (698, 438)]
    poly(rip, (18, 60, 72), 8)
    # exposed springs in the rip
    for sx in (700, 752, 800):
        for i in range(4):
            line((sx - 14, 470 + i * 26), (sx + 14, 483 + i * 26), 6, (150, 160, 170))
    cloud(798, 462, 104)
    cloud(862, 398, 64)
    cloud(668, 590, 62)
    # torn fabric flaps hanging from the rip
    poly([(806, 452), (872, 500), (820, 556), (786, 500)], SOFA_D, 6)
    poly([(648, 540), (596, 600), (664, 622)], SOFA_D, 6)
    # seat cushions
    orrect(150, 612, 340, 104, 34, SOFA_L, 8)
    orrect(534, 612, 340, 104, 34, SOFA_D, 8)
    # arms
    orrect(64, 500, 128, 262, 52, SOFA, 9)
    orrect(832, 500, 128, 262, 52, SOFA, 9)
    ellipse(128, 540, 46, 30, SOFA_L)
    ellipse(896, 540, 46, 30, SOFA_L)
    # sofa base front
    orrect(120, 700, 784, 66, 24, SOFA_D, 8)

    # explosion motion ticks around the rip
    for (x1, y1, x2, y2) in [(600, 352, 574, 306), (700, 320, 694, 268)]:
        line((x1, y1), (x2, y2), 10, INK)

    # floating fluff in the air
    cloud(150, 330, 52)
    cloud(905, 275, 46)
    cloud(255, 205, 38)
    cloud(700, 215, 42)
    cloud(90, 640, 44)
    cloud(945, 680, 50)

    # ---- dog tail (wagging, behind body, right side) ----
    ocurve((630, 830), (810, 852), (872, 724), 58, GOLD, 7)
    ocurve((790, 812), (852, 792), (872, 724), 34, GOLD_L, 0)
    ellipse(874, 716, 26, 34, GOLD_L, rot=-0.4)

    # ---- dog body, sitting proudly ----
    oellipse(360, 828, 105, 92, GOLD, 8, rot=0.35)    # haunches
    oellipse(664, 828, 105, 92, GOLD, 8, rot=-0.35)
    oellipse(512, 712, 196, 228, GOLD, 9)             # torso
    ellipse(512, 742, 122, 176, CREAM)                # chest
    for i in range(5):                                # chest fluff zigzag
        cx = 448 + i * 32
        poly([(cx, 600), (cx + 16, 648), (cx + 32, 600)], CREAM)

    # front legs: left planted straight, right stretched onto torn cushion
    oline((452, 706), (438, 898), 62, GOLD, 7)
    ellipse(452, 712, 34, 30, GOLD)                   # blend leg into chest
    oellipse(436, 908, 56, 34, GOLD_L, 7)             # left paw
    for dx in (-24, 0, 24):
        line((436 + dx, 888), (436 + dx, 914), 6, INK)
    oline((578, 750), (712, 852), 62, GOLD, 7)        # guilty paw leg

    # torn cushion chunk on the floor under the guilty paw
    poly([(636, 848), (838, 818), (884, 922), (706, 962), (628, 920)], SOFA, 8)
    poly([(692, 866), (806, 848), (832, 908), (720, 934)], (18, 60, 72), 6)
    cloud(766, 894, 60)
    poly([(838, 818), (884, 922), (806, 848)], SOFA_D, 5)  # folded fabric flap
    oellipse(724, 862, 58, 36, GOLD_L, 7, rot=-0.3)   # paw ON the evidence
    for dx in (-26, 0, 26):
        line((724 + dx, 842), (730 + dx, 868), 6, INK)

    # left floor paw peeking by haunch
    oellipse(322, 918, 62, 32, GOLD_L, 7)
    for dx in (-26, 0, 26):
        line((322 + dx, 900), (322 + dx, 924), 6, INK)

    # collar + tag
    arc(512, 548, 128, 74, math.radians(18), math.radians(162), 30, INK)
    arc(512, 548, 128, 74, math.radians(18), math.radians(162), 18, RED)
    oellipse(512, 636, 24, 24, (250, 205, 80), 5)

    # ---- head ----
    oellipse(352, 452, 66, 138, GOLD_D, 8, rot=0.28)  # floppy ears
    oellipse(672, 452, 66, 138, GOLD_D, 8, rot=-0.28)
    ellipse(358, 470, 34, 100, (160, 92, 30), rot=0.28)
    ellipse(666, 470, 34, 100, (160, 92, 30), rot=-0.28)
    oellipse(512, 428, 184, 168, GOLD, 9)             # skull
    ellipse(512, 368, 150, 104, GOLD_L)               # forehead light
    oellipse(512, 512, 118, 82, CREAM, 7)             # muzzle
    ellipse(430, 486, 44, 34, (246, 190, 96))         # cheeks
    ellipse(594, 486, 44, 34, (246, 190, 96))
    ellipse(392, 512, 30, 20, PINK)                   # blush
    ellipse(632, 512, 30, 20, PINK)
    # nose
    oellipse(512, 478, 44, 32, INK, 4)
    ellipse(496, 466, 14, 9, (120, 110, 100))
    # innocent whistle mouth, off to one side
    oellipse(576, 544, 17, 21, (120, 50, 40), 5)
    curve((512, 512), (540, 540), (560, 540), 7, INK)
    arc(448, 528, 34, 24, math.radians(15), math.radians(120), 7, INK)
    # freckle dots on muzzle
    for (x, y) in [(452, 500), (472, 516), (552, 500), (566, 518)]:
        ellipse(x, y, 4, 4, GOLD_D)

    # side-eye: whites, pupils slammed to the left and up, heavy lids
    for cx in (442, 582):
        oellipse(cx, 420, 40, 44, WHITE, 6)
        ellipse(cx - 20, 406, 17, 20, INK)            # pupil looking away
        ellipse(cx - 26, 398, 6, 7, WHITE)
        arc(cx, 420, 42, 46, math.radians(195), math.radians(345), 12, GOLD_D)
    # raised innocent eyebrows
    arc(442, 372, 46, 26, math.radians(200), math.radians(340), 11, INK)
    arc(582, 372, 46, 26, math.radians(200), math.radians(340), 11, INK)

    # fluff wig + beard: the evidence worn as a disguise
    cloud(430, 272, 78)
    cloud(545, 248, 88)
    cloud(640, 292, 62)
    cloud(368, 580, 54)                               # beard left
    cloud(656, 580, 54)                               # beard right
    cloud(512, 612, 46)                               # chin puff
    # scraps of teal sofa fabric stuck in the wig and beard
    poly([(472, 238), (516, 220), (500, 248), (518, 262), (482, 270), (466, 254)], SOFA, 5)
    poly([(606, 268), (642, 254), (632, 282), (646, 294), (612, 298)], SOFA_D, 5)

    # tilted halo of innocence
    for w, c in [(26, INK), (15, (250, 205, 80))]:
        steps = 90
        for i in range(steps + 1):
            a = 2 * math.pi * i / steps
            x = 512 + 104 * math.cos(a)
            y = 168 + 30 * math.sin(a) - 18 * math.cos(a)
            ellipse(x, y, w / 2, w / 2, c)

    # ---- foreground fluff piles + scattered bits ----
    cloud(150, 930, 84)
    cloud(905, 945, 76)
    cloud(262, 845, 46)
    cloud(880, 800, 44)
    for (x, y, r) in [(210, 760, 20), (820, 740, 17), (330, 965, 18),
                      (640, 968, 16), (120, 820, 15), (950, 860, 16),
                      (470, 975, 14), (760, 660, 15), (250, 660, 14)]:
        cloud(x, y, r + 14, shade=False)
    # a few feathers drifting
    for (x, y, a) in [(300, 300, 0.6), (760, 320, -0.5), (180, 500, 0.4)]:
        oellipse(x, y, 34, 13, WHITE, 4, rot=a)
        line((x - 30 * math.cos(a), y - 30 * math.sin(a)),
             (x + 30 * math.cos(a), y + 30 * math.sin(a)), 4, FLUFF_S)


def write_png(path):
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        r0 = (2 * y) * SW * 3
        r1 = (2 * y + 1) * SW * 3
        for x in range(W):
            i0 = r0 + 6 * x
            i1 = r1 + 6 * x
            for ch in range(3):
                raw.append((buf[i0 + ch] + buf[i0 + 3 + ch] +
                            buf[i1 + ch] + buf[i1 + 3 + ch]) // 4)

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data +
                struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n" +
           chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)) +
           chunk(b"IDAT", zlib.compress(bytes(raw), 9)) +
           chunk(b"IEND", b""))
    parent = os.path.dirname(path)
    if parent:
        os.makedirs(parent, exist_ok=True)
    with open(path, "wb") as f:
        f.write(png)
    try:
        os.chmod(path, 0o644)
    except OSError:
        pass


def main():
    draw()
    write_png(os.environ.get("OUTPUT", "/output/entry.png"))


if __name__ == "__main__":
    main()
