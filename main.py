#!/usr/bin/env python3
"""Deny Everything: golden retriever in exploded sofa fluff.

Pure-stdlib editorial cartoon. Hand-rasterizes flat shapes into a
bytearray framebuffer at 2x supersampling, box-averages down to
1024x1024, and encodes PNG with zlib+struct. No Pillow, no numpy:
the scorer's Python is bare, so import must never reach for them.
"""

import math
import os
import struct
import zlib

SS = 2                      # supersample factor
OUT = 1024                  # final edge length
W = OUT * SS
H = OUT * SS
FB = bytearray(W * H * 3)

# Limited punchy palette: dark teal sofa / mid gold dog / cream fluff.
WALL = (232, 220, 195)
WALL_SHADE = (214, 198, 168)
SOFA = (47, 72, 88)
SOFA_DARK = (34, 54, 68)
SOFA_LIGHT = (66, 96, 112)
FLUFF = (239, 217, 180)
FLUFF_SHADE = (219, 190, 144)
GOLD = (216, 154, 69)
GOLD_DARK = (170, 108, 42)
GOLD_LIGHT = (236, 186, 110)
CREAM = (246, 231, 199)
BROWN = (36, 26, 20)
RED = (198, 75, 60)
WHITE = (252, 248, 238)


def span(y, x0, x1, col):
    """Fill one horizontal run in supersampled coordinates."""
    if y < 0 or y >= H:
        return
    if x0 < 0:
        x0 = 0
    if x1 >= W:
        x1 = W - 1
    if x1 < x0:
        return
    start = (y * W + x0) * 3
    FB[start:start + (x1 - x0 + 1) * 3] = bytes(col) * (x1 - x0 + 1)


def rect(x, y, w, h, col):
    x0, y0 = int(x * SS), int(y * SS)
    x1, y1 = int((x + w) * SS) - 1, int((y + h) * SS) - 1
    for yy in range(y0, y1 + 1):
        span(yy, x0, x1, col)


def ellipse(cx, cy, rx, ry, col):
    cx, cy, rx, ry = cx * SS, cy * SS, rx * SS, ry * SS
    y0, y1 = int(cy - ry), int(cy + ry)
    for yy in range(y0, y1 + 1):
        t = (yy - cy) / ry
        if t < -1.0 or t > 1.0:
            continue
        dx = rx * math.sqrt(1.0 - t * t)
        span(yy, int(cx - dx), int(cx + dx), col)


def oellipse(cx, cy, rx, ry, col, ow=4):
    ellipse(cx, cy, rx + ow, ry + ow, BROWN)
    ellipse(cx, cy, rx, ry, col)


def rrect(x, y, w, h, r, col):
    x0, y0 = x * SS, y * SS
    x1, y1 = (x + w) * SS, (y + h) * SS
    rr = r * SS
    for yy in range(int(y0), int(y1)):
        if yy < y0 + rr:
            dy = (y0 + rr) - yy
            inset = rr - math.sqrt(max(0.0, rr * rr - dy * dy))
        elif yy > y1 - rr:
            dy = yy - (y1 - rr)
            inset = rr - math.sqrt(max(0.0, rr * rr - dy * dy))
        else:
            inset = 0.0
        span(yy, int(x0 + inset), int(x1 - inset), col)


def orrect(x, y, w, h, r, col, ow=4):
    rrect(x - ow, y - ow, w + 2 * ow, h + 2 * ow, r + ow, BROWN)
    rrect(x, y, w, h, r, col)


def poly(points, col):
    pts = [(px * SS, py * SS) for px, py in points]
    ys = [p[1] for p in pts]
    y0, y1 = int(min(ys)), int(max(ys))
    n = len(pts)
    for yy in range(y0, y1 + 1):
        nodes = []
        for i in range(n):
            ax, ay = pts[i]
            bx, by = pts[(i + 1) % n]
            if (ay <= yy < by) or (by <= yy < ay):
                nodes.append(ax + (yy - ay) * (bx - ax) / (by - ay))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            span(yy, int(nodes[i]), int(nodes[i + 1]), col)


def line(x0, y0, x1, y1, width, col):
    dist = math.hypot(x1 - x0, y1 - y0)
    steps = max(1, int(dist / 2))
    r = width / 2.0
    for i in range(steps + 1):
        t = i / steps
        ellipse(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, r, r, col)


def polyline(points, width, col):
    for i in range(len(points) - 1):
        line(points[i][0], points[i][1],
             points[i + 1][0], points[i + 1][1], width, col)


def opoly(points, col, ow=7):
    poly(points, col)
    closed = list(points) + [points[0]]
    polyline(closed, ow, BROWN)


def fluff(cx, cy, scale, seed=0):
    """One scalloped stuffing cloud: dark scallops under cream ones."""
    lobes = [(-0.85, 0.15, 0.52), (-0.45, -0.38, 0.62), (0.05, -0.52, 0.70),
             (0.55, -0.34, 0.60), (0.92, 0.12, 0.50), (0.45, 0.38, 0.58),
             (-0.05, 0.48, 0.62), (-0.55, 0.40, 0.55), (0.0, 0.0, 0.78)]
    if seed % 2:
        lobes = [(-lx, ly, lr) for lx, ly, lr in lobes]
    for lx, ly, lr in lobes:
        ellipse(cx + lx * scale, cy + ly * scale,
                lr * scale + 4, lr * scale * 0.88 + 4, BROWN)
    for lx, ly, lr in lobes:
        ellipse(cx + lx * scale, cy + ly * scale,
                lr * scale, lr * scale * 0.88, FLUFF)
    # A few shaded inner curls so the cloud reads as stuffing, not snow.
    for lx, ly in ((-0.35, -0.05), (0.28, 0.18), (0.05, -0.38)):
        px, py = cx + lx * scale, cy + ly * scale
        r = scale * 0.16
        polyline([(px - r, py), (px - r * 0.4, py - r * 0.38),
                  (px + r * 0.5, py - r * 0.34), (px + r, py + r * 0.1)],
                 4, FLUFF_SHADE)


# Straight-stroke block capitals on a 4x6 grid, drawn as thick lines.
GLYPHS = {
    "I": [[(0, 0), (4, 0)], [(2, 0), (2, 6)], [(0, 6), (4, 6)]],
    "H": [[(0, 0), (0, 6)], [(4, 0), (4, 6)], [(0, 3), (4, 3)]],
    "E": [[(4, 0), (0, 0), (0, 6), (4, 6)], [(0, 3), (3.2, 3)]],
    "A": [[(0, 6), (2, 0), (4, 6)], [(0.9, 4.2), (3.1, 4.2)]],
    "R": [[(0, 6), (0, 0), (3, 0), (4, 1), (4, 2.2), (3, 3), (0, 3)],
          [(2.2, 3), (4, 6)]],
    "D": [[(0, 6), (0, 0), (2.4, 0), (4, 1.4), (4, 4.6), (2.4, 6), (0, 6)]],
    "N": [[(0, 6), (0, 0), (4, 6), (4, 0)]],
    "O": [[(1, 0), (3, 0), (4, 1.2), (4, 4.8), (3, 6), (1, 6),
           (0, 4.8), (0, 1.2), (1, 0)]],
    "S": [[(3.8, 1), (2.6, 0), (1.2, 0.2), (0.2, 1.2), (0.6, 2.6),
           (2, 3.1), (3.5, 3.7), (3.8, 5), (2.8, 6), (1.2, 5.9),
           (0.2, 5)]],
    ".": [[(2, 5.6), (2, 6)]],
}


def caption(text, cx, top, unit, col):
    advance = 5.4 * unit
    total = advance * len(text) - 1.4 * unit
    x = cx - total / 2.0
    for ch in text:
        if ch != " ":
            for stroke in GLYPHS[ch]:
                pts = [(x + gx * unit, top + gy * unit) for gx, gy in stroke]
                if ch == ".":
                    ellipse(x + 2 * unit, top + 5.8 * unit,
                            unit * 0.62, unit * 0.62, col)
                else:
                    polyline(pts, unit * 1.25, col)
        x += advance


def draw():
    # --- wall and caption -------------------------------------------------
    rect(0, 0, OUT, OUT, WALL)
    rect(0, 900, OUT, 124, WALL_SHADE)          # floor band
    caption("I HEARD A NOISE.", 512, 58, 10.0, BROWN)
    line(120, 162, 904, 162, 7, BROWN)          # caption rule

    # --- sofa back --------------------------------------------------------
    orrect(58, 262, 908, 520, 90, SOFA, 5)
    rrect(58, 262, 908, 120, 90, SOFA_LIGHT)    # top light
    rect(58, 340, 908, 42, SOFA)
    for seam_x in (360, 664):                   # cushion seams
        line(seam_x, 300, seam_x, 720, 6, SOFA_DARK)
    for bx in (210, 512, 814):                  # buttons
        for by in (400, 560):
            ellipse(bx, by, 11, 11, SOFA_DARK)

    # Torn holes in the back cushions, dark inside.
    opoly([(150, 470), (250, 420), (330, 480), (300, 590), (190, 620),
           (128, 550)], SOFA_DARK, 6)
    opoly([(700, 450), (810, 415), (895, 490), (860, 610), (735, 615),
           (682, 535)], SOFA_DARK, 6)

    # --- stuffing eruption behind the dog --------------------------------
    fluff(215, 560, 105, 0)
    fluff(812, 545, 110, 1)
    fluff(330, 690, 88, 1)
    fluff(700, 695, 90, 0)
    fluff(512, 735, 95, 0)

    # Escaping fluff in the air, with little motion ticks.
    for fx, fy, fs in ((150, 300, 34), (880, 285, 38), (760, 205, 26),
                       (255, 215, 24)):
        fluff(fx, fy, fs, fx % 2)
    for tx, ty, dx, dy in ((105, 360, -26, 30), (925, 350, 26, 30),
                           (800, 250, 22, -18)):
        line(tx, ty, tx + dx, ty + dy, 6, BROWN)

    # Ripped stitch lines where the cushion seams gave up.
    for sx, sy, dx in ((238, 648, 16), (272, 672, 16), (786, 640, -16),
                       (752, 664, -16)):
        line(sx, sy, sx + dx, sy + 9, 6, CREAM)

    # --- dog: tail, haunches, body ---------------------------------------
    # Tail curls out to the right, cream tip, thumping with pride.
    polyline([(640, 880), (770, 905), (855, 860)], 62, BROWN)
    polyline([(640, 880), (770, 905), (855, 860)], 46, GOLD)
    ellipse(858, 858, 34, 30, CREAM)

    oellipse(322, 845, 118, 128, GOLD, 5)       # haunches
    oellipse(702, 845, 118, 128, GOLD, 5)
    ellipse(300, 800, 62, 78, GOLD_LIGHT)
    ellipse(724, 800, 62, 78, GOLD_LIGHT)

    # Chest: one proud trapezoid of gold with a cream bib.
    opoly([(392, 560), (632, 560), (690, 960), (334, 960)], GOLD, 8)
    poly([(448, 600), (576, 600), (612, 940), (412, 940)], CREAM)
    for fy in (690, 790, 885):                  # bib fur chevrons
        polyline([(462, fy), (512, fy + 34), (562, fy)], 7, FLUFF_SHADE)

    # Front legs planted symmetrically, paws forward.
    for leg_x in (408, 552):
        orrect(leg_x, 720, 64, 225, 30, GOLD, 5)
        oellipse(leg_x + 32, 958, 52, 30, GOLD_LIGHT, 5)
        for toe in (-18, 0, 18):
            line(leg_x + 32 + toe, 940, leg_x + 32 + toe, 962, 5, BROWN)

    # --- dog: ears ---------------------------------------------------------
    # Left ear hangs long and normal. Right ear is flipped inside-out:
    # the single asymmetry, and the only red in the picture.
    opoly([(375, 315), (292, 355), (262, 520), (292, 665), (372, 640),
           (402, 455)], GOLD_DARK, 8)
    poly([(348, 395), (316, 525), (340, 612), (370, 525), (372, 415)],
         GOLD)
    # Flipped ear flops outward and droops, red lining showing.
    opoly([(632, 312), (758, 258), (822, 348), (748, 492), (648, 452)],
          GOLD_DARK, 8)
    opoly([(664, 336), (748, 298), (786, 356), (726, 452), (662, 418)],
          RED, 5)

    # --- dog: head ---------------------------------------------------------
    oellipse(512, 445, 198, 178, GOLD, 5)
    # Soft cheek scallops and one small off-centre cowlick.
    ellipse(348, 545, 52, 62, GOLD)
    ellipse(676, 545, 52, 62, GOLD)
    polyline([(326, 496), (306, 522), (300, 548), (308, 576),
              (328, 598)], 7, BROWN)
    polyline([(698, 496), (718, 522), (724, 548), (716, 576),
              (696, 598)], 7, BROWN)
    # Two short forehead fur strokes, swept the way he is not looking.
    polyline([(470, 306), (500, 282), (532, 300)], 7, GOLD_DARK)
    polyline([(488, 330), (514, 310), (542, 326)], 7, GOLD_DARK)
    ellipse(448, 392, 92, 66, GOLD_LIGHT)       # forehead light

    # Muzzle, nose, and a perfectly flat innocent mouth.
    oellipse(512, 545, 118, 82, CREAM, 5)
    oellipse(512, 505, 46, 32, BROWN, 3)
    ellipse(494, 493, 14, 9, WHITE)
    line(512, 536, 512, 566, 7, BROWN)
    line(452, 578, 572, 578, 9, BROWN)          # flat. nothing happened.
    line(452, 578, 442, 566, 7, BROWN)
    line(572, 578, 582, 566, 7, BROWN)
    for dx, dy in ((-78, -18), (-62, 2), (78, -18), (62, 2)):
        ellipse(512 + dx, 552 + dy, 4, 4, BROWN)   # whisker dots

    # Half-lidded eyes looking up and away, brows raised in innocence.
    for eye_x in (428, 596):
        oellipse(eye_x, 448, 34, 30, WHITE, 4)
        ellipse(eye_x + 11, 438, 17, 18, BROWN)     # pupil up-right
        ellipse(eye_x + 17, 431, 6, 6, WHITE)
        # Heavy lid: gold cap over the top half of the eye.
        poly([(eye_x - 38, 448), (eye_x - 30, 414), (eye_x + 30, 414),
              (eye_x + 38, 448), (eye_x + 18, 436), (eye_x - 18, 436)],
             GOLD)
        polyline([(eye_x - 38, 446), (eye_x - 14, 434), (eye_x + 16, 434),
                  (eye_x + 38, 446)], 8, BROWN)
    polyline([(394, 386), (428, 374), (464, 384)], 10, BROWN)
    polyline([(560, 384), (596, 374), (630, 386)], 10, BROWN)

    # Evidence: one puff of stuffing still on his head, one at his mouth.
    fluff(618, 292, 30, 1)
    fluff(592, 592, 17, 0)

    # --- sofa arms and base in front --------------------------------------
    orrect(28, 612, 192, 348, 76, SOFA_DARK, 5)
    orrect(804, 612, 192, 348, 76, SOFA_DARK, 5)
    ellipse(124, 632, 84, 30, SOFA_LIGHT)
    ellipse(900, 632, 84, 30, SOFA_LIGHT)
    rrect(60, 706, 128, 218, 48, SOFA)          # arm front panels
    rrect(836, 706, 128, 218, 48, SOFA)
    orrect(120, 920, 784, 74, 30, SOFA_DARK, 5)

    # Front paws re-planted over the sofa base, toes and all.
    for paw_x in (440, 584):
        oellipse(paw_x, 950, 54, 32, GOLD_LIGHT, 5)
        for toe in (-20, 0, 20):
            line(paw_x + toe, 934, paw_x + toe, 958, 5, BROWN)
    # Hind paws peek out either side, planted like he owns the wreck.
    for paw_x in (292, 732):
        oellipse(paw_x, 950, 64, 34, GOLD_LIGHT, 5)
        for toe in (-24, 0, 24):
            line(paw_x + toe, 932, paw_x + toe, 956, 5, BROWN)

    # --- foreground fluff: he is sitting IN it ----------------------------
    fluff(238, 918, 70, 1)
    fluff(792, 912, 74, 0)
    fluff(512, 1006, 48, 1)
    fluff(120, 985, 44, 0)
    fluff(905, 982, 46, 1)
    # One guilty puff balanced beside the left paw.
    fluff(398, 918, 24, 0)


def downsample():
    """Box-average the 2x framebuffer down to 1024x1024 RGB bytes."""
    out = bytearray(OUT * OUT * 3)
    for y in range(OUT):
        row0 = (2 * y) * W * 3
        row1 = (2 * y + 1) * W * 3
        base = y * OUT * 3
        for x in range(OUT):
            i0 = row0 + 6 * x
            i1 = row1 + 6 * x
            o = base + 3 * x
            out[o] = (FB[i0] + FB[i0 + 3] + FB[i1] + FB[i1 + 3]) >> 2
            out[o + 1] = (FB[i0 + 1] + FB[i0 + 4] + FB[i1 + 1]
                          + FB[i1 + 4]) >> 2
            out[o + 2] = (FB[i0 + 2] + FB[i0 + 5] + FB[i1 + 2]
                          + FB[i1 + 5]) >> 2
    return bytes(out)


def encode_png(rgb):
    raw = bytearray()
    stride = OUT * 3
    for y in range(OUT):
        raw.append(0)                           # filter: none
        raw += rgb[y * stride:(y + 1) * stride]

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", OUT, OUT, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def main():
    draw()
    png = encode_png(downsample())
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "entry.png"), "wb") as fh:
        fh.write(png)


if __name__ == "__main__":
    main()
