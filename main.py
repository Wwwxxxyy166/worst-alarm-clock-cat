#!/usr/bin/env python3
"""The world's worst alarm clock vs. an un-wakeable orange cat.

Procedural PIL illustration, drawn at 2x and downsampled to 1024x1024.
No text anywhere: sleep is shown with moon/star bubbles, the clock face
has tick marks only. Deterministic output.
"""
import math
import os

from PIL import Image, ImageDraw

S = 2  # supersampling factor; all coordinates below are in 1024-space
INK = (58, 38, 44)
CREAM = (255, 243, 214)
ORANGE = (246, 145, 55)
ORANGE_D = (214, 105, 32)
ORANGE_L = (255, 190, 110)
PINK = (244, 130, 145)
RED = (226, 72, 62)
RED_D = (178, 44, 42)
TEAL = (46, 140, 150)
TEAL_D = (30, 102, 116)
GOLD = (250, 195, 66)
BLUE = (110, 190, 225)


def P(v):
    return v * S


def box(cx, cy, rx, ry):
    return [P(cx - rx), P(cy - ry), P(cx + rx), P(cy + ry)]


class Pen:
    def __init__(self, draw):
        self.d = draw

    def ell(self, cx, cy, rx, ry, fill, outline=INK, w=7):
        self.d.ellipse(box(cx, cy, rx, ry), fill=fill,
                       outline=outline, width=P(w) if outline else 1)

    def circ(self, cx, cy, r, fill, outline=INK, w=7):
        self.ell(cx, cy, r, r, fill, outline, w)

    def rrect(self, x0, y0, x1, y1, r, fill, outline=INK, w=7):
        self.d.rounded_rectangle([P(x0), P(y0), P(x1), P(y1)], radius=P(r),
                                 fill=fill, outline=outline,
                                 width=P(w) if outline else 1)

    def poly(self, pts, fill, outline=INK, w=7):
        pp = [(P(x), P(y)) for x, y in pts]
        self.d.polygon(pp, fill=fill)
        if outline:
            self.d.line(pp + [pp[0]], fill=outline, width=P(w), joint="curve")

    def line(self, pts, fill, w=7):
        pp = [(P(x), P(y)) for x, y in pts]
        self.d.line(pp, fill=fill, width=P(w), joint="curve")
        for x, y in (pp[0], pp[-1]):  # round caps
            r = P(w) / 2
            self.d.ellipse([x - r, y - r, x + r, y + r], fill=fill)

    def arc(self, cx, cy, rx, ry, a0, a1, fill, w=7):
        self.d.arc(box(cx, cy, rx, ry), a0, a1, fill=fill, width=P(w))

    def pieslice(self, cx, cy, rx, ry, a0, a1, fill, outline=INK, w=6):
        self.d.pieslice(box(cx, cy, rx, ry), a0, a1, fill=fill,
                        outline=outline, width=P(w) if outline else 1)

    def star(self, cx, cy, r, fill=GOLD, rot=-90):
        pts = []
        for i in range(10):
            ang = math.radians(rot + i * 36)
            rad = r if i % 2 == 0 else r * 0.45
            pts.append((cx + rad * math.cos(ang), cy + rad * math.sin(ang)))
        self.poly(pts, fill, INK, 5)

    def moon(self, cx, cy, r, fill=GOLD, bg=None):
        self.circ(cx, cy, r, fill, INK, 5)
        if bg:
            self.circ(cx + r * 0.55, cy - r * 0.25, r * 0.82, bg, None)

    def drop(self, cx, cy, r, fill=BLUE, rot=0):
        pts = []
        for i in range(25):
            t = i / 24 * 2 * math.pi
            # teardrop: pointed at top
            x = math.sin(t) * (math.sin(t / 2) ** 3)
            y = -math.cos(t)
            pts.append((cx + r * x, cy + r * 0.72 * y))
        if rot:
            a = math.radians(rot)
            pts = [(cx + (x - cx) * math.cos(a) - (y - cy) * math.sin(a),
                    cy + (x - cx) * math.sin(a) + (y - cy) * math.cos(a))
                   for x, y in pts]
        self.poly(pts, fill, INK, 5)

    def spiral(self, cx, cy, r, fill=INK, w=6, turns=2.2):
        pts = []
        for i in range(61):
            t = i / 60
            ang = t * turns * 2 * math.pi
            rad = r * t
            pts.append((cx + rad * math.cos(ang), cy + rad * math.sin(ang)))
        self.line(pts, fill, w)

    def curve(self, p0, p1, p2, fill, w=7):
        pts = []
        for i in range(31):
            t = i / 30
            x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t ** 2 * p2[0]
            y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t ** 2 * p2[1]
            pts.append((x, y))
        self.line(pts, fill, w)


def gradient(size, top, bottom):
    small = Image.new("RGB", (1, 256))
    for y in range(256):
        t = y / 255
        small.putpixel((0, y), tuple(int(top[i] + (bottom[i] - top[i]) * t)
                                     for i in range(3)))
    return small.resize((size, size))


def draw_scene():
    img = gradient(1024 * S, (168, 216, 238), (255, 226, 176))
    d = ImageDraw.Draw(img, "RGBA")
    p = Pen(d)

    # ---- room: dawn window, sun, floor -------------------------------
    p.rrect(632, 48, 946, 392, 150, (255, 240, 196), INK, 8)   # arched window
    p.circ(838, 176, 56, GOLD, INK, 7)                          # sun
    for ang in range(0, 360, 45):                               # sun rays
        a = math.radians(ang)
        p.line([(838 + 72 * math.cos(a), 176 + 72 * math.sin(a)),
                (838 + 92 * math.cos(a), 176 + 92 * math.sin(a))], GOLD, 11)
    p.line([(789, 52), (789, 388)], INK, 7)
    p.line([(636, 262), (942, 262)], INK, 7)
    p.ell(712, 150, 54, 26, (255, 255, 255), None)
    p.ell(748, 134, 42, 30, (255, 255, 255), None)
    # floor
    d.rectangle([0, P(856), P(1024), P(1024)], fill=(196, 132, 92))
    p.line([(0, 856), (1024, 856)], INK, 8)
    for x in (120, 380, 640, 900):
        p.line([(x, 880), (x - 60, 1024)], (170, 108, 72), 6)
    # rug
    p.ell(560, 948, 430, 62, (240, 170, 150), INK, 6)
    p.ell(560, 948, 330, 42, (248, 196, 168), None)

    # ---- bed (right, under the cat) ----------------------------------
    p.rrect(392, 700, 1000, 900, 60, TEAL, INK, 8)              # blanket block
    p.rrect(392, 700, 1000, 786, 44, (84, 172, 182), None)      # blanket fold
    for x in range(460, 980, 86):                               # blanket dots
        p.circ(x, 838, 13, (255, 232, 170), None)

    # ---- the cat: huge, curled, dead asleep --------------------------
    # body loaf
    p.ell(726, 694, 252, 168, ORANGE, INK, 9)
    p.ell(726, 770, 196, 92, ORANGE_L, None)                    # belly glow
    # back stripes
    for (x, y, a) in [(806, 566, 24), (876, 606, 40), (922, 668, 58)]:
        dx, dy = 34 * math.cos(math.radians(a)), 34 * math.sin(math.radians(a))
        p.line([(x - dx, y - dy), (x + dx, y + dy)], ORANGE_D, 17)
    # tail curling around the front, ink underlay = outline
    p.curve((928, 726), (992, 848), (862, 892), INK, 62)
    p.curve((928, 726), (992, 848), (862, 892), ORANGE, 46)
    # hind paw sticking out, utterly relaxed
    p.ell(884, 812, 78, 44, ORANGE, INK, 8)
    for i, dx in enumerate((-30, 0, 30)):
        p.line([(884 + dx, 788), (884 + dx, 812)], ORANGE_D, 7)
        p.circ(884 + dx, 830, 12, PINK, INK, 4)
    # front paws tucked under chin
    p.ell(560, 782, 86, 42, ORANGE, INK, 8)
    p.ell(664, 796, 80, 40, ORANGE_L, INK, 8)
    for dx in (-28, 4, 36):
        p.line([(560 + dx, 758), (560 + dx, 782)], ORANGE_D, 7)
        p.line([(664 + dx, 772), (664 + dx, 796)], ORANGE_D, 7)
    # head
    p.poly([(470, 470), (452, 348), (566, 414)], ORANGE, INK, 9)   # ear L
    p.poly([(486, 442), (478, 380), (534, 420)], PINK, None)
    p.poly([(700, 420), (792, 330), (800, 478)], ORANGE, INK, 9)   # ear R
    p.poly([(722, 426), (772, 374), (776, 450)], PINK, None)
    p.ell(628, 580, 196, 172, ORANGE, INK, 10)
    # forehead stripes
    for dx in (-52, 0, 52):
        p.line([(628 + dx, 424), (628 + dx, 466)], ORANGE_D, 15)
    # cream muzzle
    p.ell(628, 668, 118, 82, CREAM, None)
    # eye mask (the cat came prepared)
    p.rrect(448, 512, 808, 612, 50, TEAL_D, INK, 9)
    p.line([(452, 548), (424, 536)], TEAL_D, 15)                # strap
    p.line([(804, 548), (832, 536)], TEAL_D, 15)
    p.moon(556, 562, 30, GOLD, TEAL_D)
    p.star(676, 552, 24, GOLD)
    p.star(736, 584, 16, (255, 232, 170))
    p.star(492, 588, 15, (255, 232, 170))
    # nose + blissful open snore mouth + tongue
    p.poly([(604, 636), (652, 636), (628, 664)], PINK, INK, 6)
    p.pieslice(628, 690, 44, 40, 15, 165, (122, 52, 58), INK, 6)
    p.ell(628, 714, 26, 15, PINK, None)
    p.arc(566, 664, 34, 26, 300, 80, INK, 6)                    # cheek smile
    p.arc(690, 664, 34, 26, 100, 240, INK, 6)
    # whiskers, drooping with sleep
    for (x0, y0, x1, y1) in [(516, 656, 438, 646), (516, 682, 444, 690),
                             (740, 656, 818, 646), (740, 682, 812, 690)]:
        p.line([(x0, y0), (x1, y1)], INK, 5)
    # blush
    p.ell(500, 668, 30, 17, (250, 168, 140), None)
    p.ell(756, 668, 30, 17, (250, 168, 140), None)
    # drool bubble at mouth corner
    p.circ(676, 724, 21, (196, 232, 248, 210), INK, 5)
    p.circ(668, 716, 6, (255, 255, 255, 230), None)

    # sleep bubbles rising: moon / star, growing (no letters!)
    for (cx, cy, r, kind) in [(836, 470, 34, "star"), (902, 372, 48, "moon"),
                              (940, 246, 62, "star")]:
        p.circ(cx, cy, r, (226, 244, 252, 215), INK, 6)
        p.circ(cx - r * 0.36, cy - r * 0.4, r * 0.2, (255, 255, 255, 235), None)
        if kind == "moon":
            p.moon(cx, cy, r * 0.52, GOLD, (226, 244, 252))
        else:
            p.star(cx, cy, r * 0.55, GOLD)

    # ---- the alarm clock: small, furious, exhausted ------------------
    cx, cy = 238, 548
    # left arm raised, shaking a fist at the cat (the gong already broke)
    p.curve((128, 586), (58, 540), (66, 452), RED_D, 30)
    p.circ(70, 432, 30, RED, INK, 7)
    for dx in (-16, 0, 16):
        p.line([(70 + dx, 412), (70 + dx, 434)], RED_D, 6)
    for r in (48, 76):                                          # shake arcs
        p.arc(70, 432, r, r, 150, 235, GOLD, 9)
    # legs, stamping
    p.line([(186, 692), (158, 778)], INK, 24)
    p.line([(292, 692), (330, 762)], INK, 24)
    p.ell(142, 792, 46, 24, RED_D, INK, 7)                      # shoe L
    p.ell(348, 776, 46, 24, RED_D, INK, 7)                      # shoe R (mid-stamp)
    for dx in (-26, 0, 26):                                     # stamp dust
        p.arc(348 + dx, 824, 20, 12, 180, 360, (210, 180, 150), 6)
    # bells: one cracked, both smoking
    p.line([(168, 452), (128, 392)], INK, 18)
    p.line([(308, 452), (348, 392)], INK, 18)
    p.pieslice(112, 392, 62, 54, 180, 360, GOLD, INK, 8)
    p.line([(84, 356), (104, 384), (88, 404)], INK, 6)          # crack
    p.pieslice(364, 392, 62, 54, 180, 360, GOLD, INK, 8)
    p.circ(112, 392, 15, RED_D, INK, 5)
    p.circ(364, 392, 15, RED_D, INK, 5)
    p.rrect(224, 372, 252, 424, 12, RED_D, INK, 6)              # hammer stem
    p.circ(238, 362, 24, RED, INK, 7)                           # hammer ball
    # body
    p.circ(cx, cy, 158, RED, INK, 10)
    p.circ(cx, cy, 128, CREAM, INK, 7)
    # tick marks only (no numerals)
    for i in range(12):
        a = math.radians(i * 30 - 90)
        r0 = 104 if i % 3 == 0 else 112
        p.line([(cx + r0 * math.cos(a), cy + r0 * math.sin(a)),
                (cx + 122 * math.cos(a), cy + 122 * math.sin(a))], INK,
               9 if i % 3 == 0 else 6)
    # hands: both pointing up, trembling (double ghost hands)
    p.line([(cx, 462), (cx - 34, 436)], INK, 11)
    p.line([(cx, 462), (cx + 6, 424)], INK, 11)
    p.circ(cx, 462, 11, RED_D, INK, 5)
    # face: squeezed-shut yelling eyes + huge open mouth
    p.line([(150, 512), (196, 534)], INK, 13)                   # eye L > shape
    p.line([(196, 534), (150, 556)], INK, 13)
    p.line([(326, 512), (280, 534)], INK, 13)                   # eye R <
    p.line([(280, 534), (326, 556)], INK, 13)
    p.line([(146, 486), (200, 500)], INK, 11)                   # angry brows
    p.line([(330, 486), (276, 500)], INK, 11)
    p.ell(cx, 626, 52, 44, (122, 52, 58), INK, 7)               # yelling mouth
    p.ell(cx, 648, 32, 19, PINK, None)                          # tongue
    p.rrect(cx - 34, 590, cx + 34, 612, 8, (255, 255, 255), INK, 5)  # teeth
    # sweat flying off
    for (x, y, r, rot) in [(38, 640, 26, -70), (434, 470, 27, 70)]:
        p.drop(x, y, r, BLUE, rot)
    # smoke curls from both bells
    p.spiral(96, 292, 30, (150, 150, 160), 9)
    p.spiral(380, 292, 30, (150, 150, 160), 9)
    p.spiral(238, 300, 22, (170, 170, 180), 8)

    # right arm holding megaphone, aimed at the cat
    p.curve((360, 580), (428, 560), (438, 492), RED_D, 30)
    # megaphone cone
    p.poly([(430, 448), (540, 386), (540, 540), (430, 516)], GOLD, INK, 8)
    p.ell(540, 463, 24, 78, (255, 224, 140), INK, 8)
    p.ell(540, 463, 12, 52, (196, 128, 30), None)
    p.rrect(402, 452, 442, 512, 14, RED_D, INK, 7)              # mouthpiece
    p.line([(452, 520), (458, 566)], INK, 13)                   # handle
    p.circ(440, 498, 23, RED, INK, 7)                           # gripping hand
    # sound waves: huge, then bouncing uselessly off the cat
    for r, wdt in [(44, 12), (80, 12), (116, 12)]:
        p.arc(566, 463, r, r * 1.15, -50, 50, RED, wdt)
    p.star(430, 420, 20, RED)                                   # effort stars
    p.star(402, 668, 16, GOLD)

    # ---- spent props on the floor ------------------------------------
    # tipped empty bucket + puddle (the water already failed)
    p.ell(196, 918, 128, 26, BLUE, INK, 6)
    p.ell(150, 910, 60, 15, (170, 220, 245), None)
    p.poly([(238, 838), (348, 872), (330, 946), (226, 920)], TEAL, INK, 8)
    p.ell(338, 910, 20, 40, TEAL_D, INK, 6)
    p.drop(376, 884, 17, BLUE, 80)
    p.drop(398, 922, 14, BLUE, 95)
    # broken drumstick + spilled coffee cup
    p.line([(420, 946), (486, 918)], (150, 96, 58), 12)
    p.line([(500, 910), (540, 934)], (150, 96, 58), 12)
    p.circ(414, 950, 17, (240, 220, 190), INK, 6)
    p.ell(648, 934, 74, 18, (122, 76, 48), INK, 5)              # coffee spill
    p.rrect(592, 872, 664, 936, 12, (255, 250, 238), INK, 7)
    p.arc(672, 904, 24, 22, -80, 80, INK, 8)

    return img.resize((1024, 1024), Image.LANCZOS)


def main():
    out = os.environ.get("ENTRY_OUTPUT", "/output/entry.png")
    parent = os.path.dirname(out)
    if parent:
        os.makedirs(parent, exist_ok=True)
    draw_scene().save(out, format="PNG", optimize=True)


if __name__ == "__main__":
    main()
