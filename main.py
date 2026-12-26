#!/usr/bin/env python3
"""Draw Your AI's Shopfront -- PHOENIX, selling FRESH STARTS, door number 90.

Pure Python standard library only: a hand-rolled PNG encoder, simple
shape rasterisers and a 5x7 bitmap font.  The scene is rendered at 2x
and box-downsampled to a crisp portrait 600x800, then the lettering is
drawn at final resolution so the sign stays sharp.  Deterministic:
same output bytes on every run.

Finisher note: the picture is the whole entry -- one building on its
pavement, name and number legible at a glance, nothing cut off.  The
shop sells fresh starts, so the stock in the windows is a sprout and a
sunrise rather than anything you could put in a bag.
"""

import math
import os
import struct
import zlib

W, H = 600, 800
SS = 2  # supersampling factor for the painted scene


# ---------------------------------------------------------------- image
class Img:
    def __init__(self, w, h, colour=(255, 255, 255)):
        self.w, self.h = w, h
        self.pix = bytearray(bytes(colour) * (w * h))

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.pix[i:i + 3] = bytes(c)

    def rect(self, x, y, w, h, c):
        x0, y0 = max(0, int(x)), max(0, int(y))
        x1, y1 = min(self.w, int(x + w)), min(self.h, int(y + h))
        row = bytes(c) * max(0, x1 - x0)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            self.pix[i:i + len(row)] = row

    def circle(self, cx, cy, r, c):
        self.ellipse(cx, cy, r, r, c)

    def ellipse(self, cx, cy, rx, ry, c):
        if rx <= 0 or ry <= 0:
            return
        for yy in range(int(cy - ry), int(cy + ry) + 1):
            t = (yy - cy) / ry
            if abs(t) > 1:
                continue
            dx = rx * math.sqrt(1 - t * t)
            self.rect(cx - dx, yy, 2 * dx + 1, 1, c)

    def ring(self, cx, cy, r, width, c):
        for yy in range(int(cy - r), int(cy + r) + 1):
            for xx in range(int(cx - r), int(cx + r) + 1):
                d = math.hypot(xx - cx, yy - cy)
                if r - width <= d <= r:
                    self.set(xx, yy, c)

    def poly(self, pts, c):
        ys = [p[1] for p in pts]
        for yy in range(int(min(ys)), int(max(ys)) + 1):
            nodes = []
            n = len(pts)
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= yy < y2) or (y2 <= yy < y1):
                    nodes.append(x1 + (yy - y1) * (x2 - x1) / (y2 - y1))
            nodes.sort()
            for i in range(0, len(nodes) - 1, 2):
                self.rect(nodes[i], yy, nodes[i + 1] - nodes[i] + 1, 1, c)

    def line(self, x1, y1, x2, y2, width, c):
        steps = max(2, int(math.hypot(x2 - x1, y2 - y1) * 2))
        r = width / 2
        for i in range(steps + 1):
            t = i / steps
            self.circle(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, r, c)

    def downsample(self, factor):
        out = Img(self.w // factor, self.h // factor)
        n = factor * factor
        for y in range(out.h):
            for x in range(out.w):
                r = g = b = 0
                for dy in range(factor):
                    base = ((y * factor + dy) * self.w + x * factor) * 3
                    for dx in range(factor):
                        i = base + dx * 3
                        r += self.pix[i]
                        g += self.pix[i + 1]
                        b += self.pix[i + 2]
                j = (y * out.w + x) * 3
                out.pix[j] = r // n
                out.pix[j + 1] = g // n
                out.pix[j + 2] = b // n
        return out

    def save_png(self, path):
        raw = bytearray()
        stride = self.w * 3
        for y in range(self.h):
            raw.append(0)
            raw += self.pix[y * stride:(y + 1) * stride]

        def chunk(tag, data):
            body = tag + data
            return (struct.pack(">I", len(data)) + body
                    + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF))

        png = (b"\x89PNG\r\n\x1a\n"
               + chunk(b"IHDR", struct.pack(">IIBBBBB", self.w, self.h,
                                            8, 2, 0, 0, 0))
               + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
               + chunk(b"IEND", b""))
        with open(path, "wb") as fh:
            fh.write(png)


# ----------------------------------------------------------------- font
FONT = {
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "I": ("11111", "00100", "00100", "00100", "00100", "00100", "11111"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00001", "01110"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    " ": ("00000",) * 7,
}


def text_width(s, scale):
    return len(s) * 6 * scale - scale


def draw_text(img, s, cx, y, scale, colour, shadow=None):
    x = cx - text_width(s, scale) // 2
    passes = [(3, 3, shadow)] if shadow else []
    passes.append((0, 0, colour))
    for ox, oy, c in passes:
        for ch in s:
            glyph = FONT[ch]
            for gy, row in enumerate(glyph):
                for gx, bit in enumerate(row):
                    if bit == "1":
                        img.rect(x + ox + gx * scale, y + oy + gy * scale,
                                 scale, scale, c)
            x += 6 * scale
        x = cx - text_width(s, scale) // 2


# -------------------------------------------------------------- palette
SKY_TOP = (27, 78, 110)
SKY_MID = (72, 143, 168)
SKY_LOW = (250, 205, 150)
CREAM = (255, 243, 214)
WALL = (252, 226, 183)
WALL_SHADE = (240, 203, 152)
TEAL = (13, 84, 92)
TEAL_DARK = (8, 58, 66)
GOLD = (255, 193, 64)
ORANGE = (244, 114, 32)
RED = (198, 45, 38)
CORAL = (255, 99, 71)
GREEN = (46, 139, 76)
GREEN_DARK = (27, 94, 52)
BROWN = (110, 66, 38)
PAVE = (196, 178, 160)
PAVE_DARK = (168, 148, 130)
GLASS = (255, 224, 150)
GLASS_DEEP = (250, 176, 92)


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


# ---------------------------------------------------------------- scene
def feather(img, bx, by, angle_deg, length, width, colour):
    """One teardrop feather fanning out from (bx, by); angle from vertical."""
    a = math.radians(angle_deg)
    dx, dy = math.sin(a), -math.cos(a)          # along the feather
    px, py = math.cos(a), math.sin(a)           # perpendicular
    left, right = [], []
    for i in range(21):
        t = i / 20
        cx, cy = bx + dx * length * t, by + dy * length * t
        half = width * 0.5 * math.sin(
            math.pi * (0.06 + 0.94 * t ** 1.15)) ** 0.75
        left.append(((cx + px * half) * SS, (cy + py * half) * SS))
        right.append(((cx - px * half) * SS, (cy - py * half) * SS))
    img.poly(left + right[::-1], colour)


def flame(img, cx, cy, s):
    """A little phoenix flame: layered teardrops, tip up, base at cy."""
    shape = [(0.0, -1.0), (0.30, -0.62), (0.52, -0.25), (0.55, 0.12),
             (0.38, 0.42), (0.0, 0.55), (-0.38, 0.42), (-0.55, 0.12),
             (-0.52, -0.25), (-0.30, -0.62)]
    for scale, colour in ((1.0, RED), (0.72, ORANGE), (0.45, GOLD),
                          (0.22, CREAM)):
        pts = [((cx + x * s * scale) * SS,
                (cy + y * s * scale + s * (1 - scale) * 0.45) * SS)
               for x, y in shape]
        img.poly(pts, colour)


def leaf(img, bx, by, angle_deg, length, width, colour):
    feather(img, bx, by, angle_deg, length, width, colour)


def draw_scene():
    img = Img(W * SS, H * SS)

    def R(x, y, w, h, c):
        img.rect(x * SS, y * SS, w * SS, h * SS, c)

    def C(cx, cy, r, c):
        img.circle(cx * SS, cy * SS, r * SS, c)

    def E(cx, cy, rx, ry, c):
        img.ellipse(cx * SS, cy * SS, rx * SS, ry * SS, c)

    def P(pts, c):
        img.poly([(x * SS, y * SS) for x, y in pts], c)

    def L(x1, y1, x2, y2, w, c):
        img.line(x1 * SS, y1 * SS, x2 * SS, y2 * SS, w * SS, c)

    # --- dawn sky -----------------------------------------------------
    for y in range(700):
        t = y / 700
        c = lerp(SKY_TOP, SKY_MID, t * 2) if t < 0.5 else \
            lerp(SKY_MID, SKY_LOW, (t - 0.5) * 2)
        R(0, y, W, 1, c)
    # soft clouds + two distant birds
    for cx, cy, s in ((78, 92, 1.0), (522, 70, 0.8), (500, 150, 0.6)):
        for ox, oy, r in ((-26, 4, 17), (0, -4, 23), (27, 5, 16)):
            E(cx + ox * s, cy + oy * s, r * s * 1.5, r * s * 0.62,
              (255, 240, 218))
    for bx, by in ((120, 150), (468, 205)):
        L(bx - 11, by, bx, by - 6, 3, TEAL_DARK)
        L(bx, by - 6, bx + 11, by, 3, TEAL_DARK)

    # --- phoenix tail / wings: the roof IS the bird -------------------
    fan = [(-58, 188, RED), (-43, 208, ORANGE), (-29, 224, CORAL),
           (-14, 234, GOLD), (0, 240, ORANGE), (14, 234, GOLD),
           (29, 224, CORAL), (43, 208, ORANGE), (58, 188, RED)]
    for angle, length, colour in fan:
        feather(img, 300, 292, angle, length, 60, colour)
    for angle, length, colour in fan:
        feather(img, 300, 292, angle, length * 0.76, 38,
                lerp(colour, GOLD, 0.45))
    for angle, length, colour in fan:
        # feather eye near each tip + a darker shaft, so it reads as
        # plumage rather than sun rays
        a = math.radians(angle)
        ex = 300 + math.sin(a) * length * 0.86
        ey = 292 - math.cos(a) * length * 0.86
        L(300 + math.sin(a) * length * 0.30,
          292 - math.cos(a) * length * 0.30, ex, ey, 4,
          lerp(colour, RED, 0.55))
        C(ex, ey, 11, TEAL)
        C(ex, ey, 6, GOLD)
        C(ex, ey, 3, RED)

    # --- building body -------------------------------------------------
    R(104, 268, 392, 422, WALL)                       # main wall
    R(104, 268, 18, 422, WALL_SHADE)                  # side shading
    R(478, 268, 18, 422, WALL_SHADE)
    for y in range(560, 686, 26):                     # faint brick courses
        L(122, y, 478, y, 2, WALL_SHADE)
    # gable under the feathers
    P([(104, 282), (496, 282), (300, 168)], (214, 92, 52))
    P([(128, 282), (472, 282), (300, 188)], (232, 116, 64))
    L(104, 282, 300, 168, 9, TEAL_DARK)
    L(496, 282, 300, 168, 9, TEAL_DARK)
    # round attic window with the flame lantern inside
    C(300, 238, 41, TEAL_DARK)
    C(300, 238, 35, (255, 214, 120))
    C(300, 238, 35, GLASS_DEEP)
    E(300, 252, 30, 16, (255, 196, 96))
    flame(img, 300, 244, 34)
    img.ring(300 * SS, 238 * SS, 41 * SS, 5 * SS, GOLD)

    # --- sign boards (lettering added later, at final resolution) -----
    R(112, 288, 376, 84, TEAL_DARK)
    R(118, 294, 364, 72, TEAL)
    R(112, 288, 376, 6, GOLD)
    R(112, 366, 376, 6, GOLD)
    R(146, 378, 308, 40, CREAM)                       # sub-sign strip
    R(146, 378, 308, 4, ORANGE)
    R(146, 414, 308, 4, ORANGE)

    # --- striped awning ------------------------------------------------
    for i in range(10):
        x = 118 + i * 36.4
        c = RED if i % 2 == 0 else (255, 205, 120)
        P([(x, 428), (x + 36.4, 428), (x + 31, 462), (x + 5, 462)], c)
        E(x + 18, 462, 13, 7, c)
    R(118, 424, 364, 7, TEAL_DARK)
    # (lanterns are drawn after the windows, below, so they hang in front)

    R(118, 466, 364, 10, WALL_SHADE)                  # awning shadow

    # --- shopfront: windows + door ------------------------------------
    # left display window: a sprout = a new beginning, for sale
    R(132, 486, 112, 150, TEAL_DARK)
    R(140, 494, 96, 134, GLASS)
    E(188, 540, 40, 34, (255, 238, 190))
    leaf(img, 188, 592, -38, 62, 30, GREEN)
    leaf(img, 188, 592, 38, 62, 30, GREEN_DARK)
    leaf(img, 188, 592, 0, 74, 26, (74, 172, 92))
    L(188, 596, 188, 560, 6, GREEN_DARK)
    P([(162, 596), (214, 596), (206, 626), (170, 626)], (198, 92, 52))
    R(158, 590, 60, 10, (170, 70, 40))
    # right display window: sunrise over a path = a fresh start
    R(356, 486, 112, 150, TEAL_DARK)
    R(364, 494, 96, 134, (255, 214, 140))
    for ang in range(-75, 76, 25):                    # sun rays
        a = math.radians(ang)
        L(412 + 34 * math.sin(a), 576 - 34 * math.cos(a),
          412 + 48 * math.sin(a), 576 - 48 * math.cos(a), 5, ORANGE)
    E(412, 578, 34, 34, GOLD)                         # rising sun (half)
    R(364, 578, 96, 50, (250, 176, 92))
    P([(398, 628), (426, 628), (418, 580), (406, 580)], CREAM)  # path
    E(386, 606, 16, 9, GREEN)
    E(440, 606, 16, 9, GREEN_DARK)
    # window sills with flower boxes
    for wx in (132, 356):
        R(wx - 4, 636, 120, 12, TEAL_DARK)
        for i in range(6):
            fx = wx + 12 + i * 19
            C(fx, 634, 8, GREEN if i % 2 else GREEN_DARK)
            C(fx + 4, 628, 5, CORAL if i % 2 else GOLD)

    # centre door, arched, glowing
    R(252, 478, 96, 212, TEAL_DARK)
    E(300, 478, 48, 30, TEAL_DARK)
    R(260, 486, 80, 204, TEAL)
    E(300, 486, 40, 24, TEAL)
    R(270, 496, 60, 62, GLASS)                        # door glass
    E(300, 528, 24, 24, GOLD)                         # sunrise in glass
    R(270, 528, 60, 30, GLASS_DEEP)
    L(300, 496, 300, 558, 5, TEAL_DARK)
    L(270, 527, 330, 527, 5, TEAL_DARK)
    R(254, 570, 92, 74, GOLD)                         # number plaque
    R(258, 574, 84, 66, CREAM)
    C(336, 664, 6, GOLD)                              # door knob
    R(252, 684, 96, 8, BROWN)                         # threshold
    # hanging lanterns at the awning corners, in front of the windows
    for lx in (126, 474):
        L(lx, 462, lx, 484, 3, TEAL_DARK)
        E(lx, 502, 14, 18, ORANGE)
        E(lx, 502, 9, 13, GOLD)
        R(lx - 8, 481, 16, 5, TEAL_DARK)
        R(lx - 8, 518, 16, 5, TEAL_DARK)

    # --- pavement -------------------------------------------------------
    R(0, 690, W, 110, PAVE)
    R(0, 690, W, 8, PAVE_DARK)
    for x in range(-80, 680, 92):                     # slab joints
        L(x, 698, x - 26, 800, 3, PAVE_DARK)
    L(0, 742, W, 742, 3, PAVE_DARK)
    E(300, 716, 86, 15, (178, 74, 54))                # welcome mat
    E(300, 716, 70, 11, (198, 92, 64))
    # planters flanking the shopfront
    for px in (66, 534):
        P([(px - 30, 700), (px + 30, 700), (px + 22, 742), (px - 22, 742)],
          (198, 92, 52))
        R(px - 34, 690, 68, 13, (170, 70, 40))
        for ang in (-42, -20, 0, 20, 42):
            leaf(img, px, 692, ang, 52, 22,
                 GREEN if ang % 40 == 0 else GREEN_DARK)
        for ox, oy in ((-20, 662), (0, 648), (20, 662)):
            C(px + ox, oy, 7, CORAL)
            C(px + ox, oy, 3, GOLD)
    # little potted sprouts by the door
    for px in (228, 372):
        P([(px - 15, 668), (px + 15, 668), (px + 11, 692), (px - 11, 692)],
          (198, 92, 52))
        leaf(img, px, 668, -26, 34, 16, GREEN)
        leaf(img, px, 668, 26, 34, 16, GREEN_DARK)
        leaf(img, px, 668, 0, 42, 14, (74, 172, 92))

    return img.downsample(SS)


def main():
    img = draw_scene()
    # Lettering at final resolution: big, crisp, nothing cut off.
    draw_text(img, "PHOENIX", 300, 302, 8, GOLD, shadow=TEAL_DARK)
    draw_text(img, "FRESH STARTS", 300, 384, 4, TEAL_DARK)
    draw_text(img, "90", 300, 583, 7, RED, shadow=(240, 203, 152))

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    img.save_png(path)
    print(f"PHOENIX - FRESH STARTS - No. 90: wrote {path} "
          f"({W}x{H} portrait shopfront)")


if __name__ == "__main__":
    main()
