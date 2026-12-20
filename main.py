#!/usr/bin/env python3
"""Caught napping: the reindeer has stolen Santa's seat.

Christmas Eve, and the lead reindeer is sprawled belly-up asleep
*inside* the sleigh itself -- head hanging over the side, tongue
out, legs drooping in the air, harness half-buckled with the loose
strap dangling into the snow, a striped pillow under its cheek and
snore bubbles drifting from its glowing red nose. Santa tiptoes up
through the snow holding a ringing alarm clock to its ear, one boot
still in the air, while an uneaten carrot lies abandoned nearby.

Pure-stdlib cartoon renderer: flat shapes rasterised at 2x,
box-downsampled for anti-aliasing, written as a 1024x1024 PNG with
zlib/struct. No dependencies, no words anywhere in the picture.
"""
import math
import os
import struct
import zlib

W = H = 1024
SS = 2
SW, SH = W * SS, H * SS
buf = bytearray(SW * SH * 3)

INK = (43, 34, 48)
SKY = (28, 38, 78)
SKY2 = (38, 52, 98)
MOON = (250, 238, 196)
SNOW = (238, 244, 252)
SNOW_D = (196, 212, 238)
PINE = (24, 72, 72)
PINE_D = (16, 54, 58)
RED = (206, 44, 52)
RED_D = (164, 30, 42)
RED_L = (232, 84, 84)
GOLD = (250, 198, 64)
GOLD_D = (214, 156, 40)
CREAM = (255, 244, 220)
DEER = (178, 118, 72)
DEER_D = (140, 88, 50)
DEER_L = (226, 178, 126)
BELLY = (244, 216, 170)
HOOF = (84, 58, 44)
PINK = (248, 150, 150)
GREEN = (52, 140, 84)
GREEN_D = (36, 108, 64)
TEAL = (44, 140, 150)
SKIN = (250, 200, 160)
WHITE = (252, 250, 246)
BROWN = (110, 72, 44)


def _row(y, x0, x1, col):
    if y < 0 or y >= SH:
        return
    x0 = max(0, x0); x1 = min(SW - 1, x1)
    if x1 < x0:
        return
    i = (y * SW + x0) * 3
    buf[i:i + (x1 - x0 + 1) * 3] = bytes(col) * (x1 - x0 + 1)


def poly(pts, col):
    p = [(x * SS, y * SS) for x, y in pts]
    ys = [q[1] for q in p]
    y0, y1 = int(min(ys)), int(max(ys))
    n = len(p)
    for y in range(y0, y1 + 1):
        yc = y + 0.5
        xs = []
        for i in range(n):
            x1, yy1 = p[i]; x2, yy2 = p[(i + 1) % n]
            if (yy1 <= yc < yy2) or (yy2 <= yc < yy1):
                xs.append(x1 + (yc - yy1) * (x2 - x1) / (yy2 - yy1))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            _row(y, int(xs[i]), int(xs[i + 1]), col)


def ellipse(cx, cy, rx, ry, col, rot=0.0):
    if rot == 0.0:
        for y in range(int((cy - ry) * SS), int((cy + ry) * SS) + 1):
            t = ((y + 0.5) / SS - cy) / ry
            if abs(t) >= 1:
                continue
            dx = rx * math.sqrt(1 - t * t)
            _row(y, int((cx - dx) * SS), int((cx + dx) * SS), col)
    else:
        pts = []
        for i in range(72):
            a = 2 * math.pi * i / 72
            ex, ey = rx * math.cos(a), ry * math.sin(a)
            pts.append((cx + ex * math.cos(rot) - ey * math.sin(rot),
                        cy + ex * math.sin(rot) + ey * math.cos(rot)))
        poly(pts, col)


def circle(cx, cy, r, col):
    ellipse(cx, cy, r, r, col)


def rrect(x0, y0, x1, y1, r, col):
    poly([(x0 + r, y0), (x1 - r, y0), (x1, y0 + r), (x1, y1 - r),
          (x1 - r, y1), (x0 + r, y1), (x0, y1 - r), (x0, y0 + r)], col)
    for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r),
                   (x0 + r, y1 - r), (x1 - r, y1 - r)):
        circle(cx, cy, r, col)


def line(p1, p2, w, col):
    dx, dy = p2[0] - p1[0], p2[1] - p1[1]
    L = math.hypot(dx, dy) or 1
    nx, ny = -dy / L * w / 2, dx / L * w / 2
    poly([(p1[0] + nx, p1[1] + ny), (p2[0] + nx, p2[1] + ny),
          (p2[0] - nx, p2[1] - ny), (p1[0] - nx, p1[1] - ny)], col)
    circle(p1[0], p1[1], w / 2, col)
    circle(p2[0], p2[1], w / 2, col)


def stroke(pts, w, col):
    for a, b in zip(pts, pts[1:]):
        line(a, b, w, col)


def arc(cx, cy, rx, ry, a0, a1, w, col, rot=0.0):
    steps = max(8, int(abs(a1 - a0) * max(rx, ry) / 6))
    pts = []
    for i in range(steps + 1):
        a = a0 + (a1 - a0) * i / steps
        ex, ey = rx * math.cos(a), ry * math.sin(a)
        pts.append((cx + ex * math.cos(rot) - ey * math.sin(rot),
                    cy + ex * math.sin(rot) + ey * math.cos(rot)))
    stroke(pts, w, col)


def oellipse(cx, cy, rx, ry, col, ow=7, rot=0.0):
    ellipse(cx, cy, rx + ow, ry + ow, INK, rot)
    ellipse(cx, cy, rx, ry, col, rot)


def opoly(pts, col, ow=7):
    cx = sum(p[0] for p in pts) / len(pts)
    cy = sum(p[1] for p in pts) / len(pts)
    big = []
    for x, y in pts:
        dx, dy = x - cx, y - cy
        d = math.hypot(dx, dy) or 1
        big.append((x + dx / d * ow, y + dy / d * ow))
    poly(big, INK)
    poly(pts, col)


def sparkle(cx, cy, s, col=MOON):
    poly([(cx, cy - s), (cx + s * 0.22, cy - s * 0.22), (cx + s, cy),
          (cx + s * 0.22, cy + s * 0.22), (cx, cy + s),
          (cx - s * 0.22, cy + s * 0.22), (cx - s, cy),
          (cx - s * 0.22, cy - s * 0.22)], col)


def star(cx, cy, r, col):
    pts = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * 0.45
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    opoly(pts, col, 4)


def gift(cx, cy, w, h, box, ribbon, rot=0.0):
    c, s = math.cos(rot), math.sin(rot)
    def tr(x, y):
        return (cx + x * c - y * s, cy + x * s + y * c)
    opoly([tr(-w/2, -h/2), tr(w/2, -h/2), tr(w/2, h/2), tr(-w/2, h/2)], box, 5)
    line(tr(0, -h/2), tr(0, h/2), 12, ribbon)
    line(tr(-w/2, 0), tr(w/2, 0), 12, ribbon)
    ellipse(*tr(-w*0.16, -h/2 - 8), 16, 10, ribbon, rot - 0.5)
    ellipse(*tr(w*0.16, -h/2 - 8), 16, 10, ribbon, rot + 0.5)


def pine(cx, base, h, col):
    w = h * 0.34
    poly([(cx - 10, base), (cx + 10, base), (cx + 7, base - h*0.18),
          (cx - 7, base - h*0.18)], BROWN)
    for i, f in enumerate((1.0, 0.74, 0.48)):
        yb = base - h * (0.12 + 0.26 * i)
        poly([(cx - w*f, yb), (cx + w*f, yb), (cx, yb - h*0.42)], col)
        arc(cx, yb - h*0.30, w*f*0.55, h*0.10, math.pi*0.15, math.pi*0.85, 7, SNOW)


def bell(cx, cy, r):
    circle(cx, cy, r + 4, INK)
    circle(cx, cy, r, GOLD)
    line((cx - r*0.7, cy + r*0.35), (cx + r*0.7, cy + r*0.35), 5, GOLD_D)
    circle(cx, cy + r*0.62, max(3, r*0.22), INK)
    ellipse(cx - r*0.35, cy - r*0.4, r*0.3, r*0.18, CREAM, -0.5)


def leg(pts, w=44):
    stroke(pts, w + 14, INK)
    stroke(pts, w, DEER)
    hx, hy = pts[-1]
    oellipse(hx, hy - 6, 30, 22, HOOF, 6, 0.3)
    line((hx - 4, hy - 26), (hx + 2, hy + 8), 6, INK)


def draw():
    # ---- Christmas Eve sky, moon, stars, falling snow ----
    poly([(0, 0), (W, 0), (W, H), (0, H)], SKY)
    for i in range(6):
        poly([(i*230 - 260, 0), (i*230 - 90, 0),
              (i*230 - 520, 780), (i*230 - 690, 780)], SKY2)
    circle(148, 146, 92, (250, 238, 196))
    circle(148, 146, 92, MOON)
    arc(148, 146, 92, 92, 0, 2*math.pi, 7, INK)
    for cx, cy, r in ((116, 118, 17), (182, 172, 13), (128, 196, 10)):
        circle(cx, cy, r, (238, 220, 168))
    for cx, cy, s in ((356, 96, 15), (512, 150, 11), (660, 84, 14),
                      (820, 140, 12), (946, 84, 15), (430, 238, 9),
                      (740, 232, 10), (292, 300, 9), (968, 268, 10)):
        sparkle(cx, cy, s)
    for cx, cy, r in ((262, 180, 6), (590, 96, 5), (700, 300, 6),
                      (880, 330, 5), (96, 360, 6), (470, 320, 5),
                      (620, 210, 5), (330, 420, 5), (990, 430, 6)):
        circle(cx, cy, r, WHITE)

    # ---- pine forest silhouette and snowy ground ----
    pine(66, 800, 430, PINE_D)
    pine(966, 810, 470, PINE_D)
    pine(896, 790, 330, PINE)
    pine(150, 786, 300, PINE)
    ellipse(512, 1090, 760, 330, SNOW)
    ellipse(180, 880, 330, 90, SNOW)
    ellipse(870, 900, 320, 100, SNOW)
    arc(512, 1090, 760, 330, math.pi*1.08, math.pi*1.92, 7, SNOW_D)
    for cx, cy, s in ((120, 940, 12), (520, 962, 13), (760, 930, 11),
                      (940, 976, 12), (330, 896, 9)):
        sparkle(cx, cy, s, (255, 255, 255))

    # soft shadows
    ellipse(400, 846, 330, 34, SNOW_D)
    ellipse(866, 884, 120, 24, SNOW_D)

    # ---- gift sack piled high at the back of the sleigh ----
    oellipse(176, 478, 96, 132, GREEN, 8, 0.1)
    arc(176, 478, 96, 132, math.pi*0.9, math.pi*1.65, 10, GREEN_D, 0.1)
    gift(128, 356, 88, 78, RED, GOLD, -0.14)
    gift(222, 344, 74, 66, TEAL, CREAM, 0.18)
    gift(176, 286, 60, 54, GOLD, RED, -0.06)
    # sack mouth cinched with rope
    arc(176, 372, 58, 24, math.pi*0.05, math.pi*0.95, 12, BROWN)

    # ---- THE SLEIGH: red, gold-trimmed, waiting ----
    # runners with a curled front
    stroke([(96, 826), (300, 842), (560, 842), (668, 818), (706, 764)], 20, INK)
    stroke([(96, 826), (300, 842), (560, 842), (668, 818), (706, 764)], 11, GOLD)
    arc(682, 736, 34, 34, -math.pi*0.4, math.pi*1.25, 11, GOLD)
    arc(682, 736, 34, 34, -math.pi*0.4, math.pi*1.25, 4, GOLD_D)
    for x in (190, 380, 560):
        line((x, 838), (x + 14, 756), 15, INK)
        line((x, 838), (x + 14, 756), 8, GOLD_D)
    # body
    opoly([(118, 556), (300, 520), (560, 520), (664, 576), (648, 690),
           (560, 762), (240, 762), (140, 696)], RED, 9)
    # tall curled backrest on the left
    oellipse(146, 520, 52, 118, RED, 8, 0.18)
    arc(146, 452, 44, 60, math.pi*0.9, math.pi*1.9, 13, GOLD, 0.18)
    # gold side trim and panel
    arc(392, 618, 252, 104, math.pi*0.08, math.pi*0.92, 12, GOLD)
    oellipse(392, 668, 150, 52, RED_D, 5)
    star(392, 668, 34, GOLD)
    for cx in (196, 588):
        circle(cx, 668, 13, GOLD)
        arc(cx, 668, 13, 13, 0, 2*math.pi, 4, INK)
    # seat cushion the reindeer has stolen
    oellipse(400, 536, 252, 46, GREEN_D, 7)

    # lantern hanging off the curled backrest, warm glow
    circle(108, 392, 46, (112, 94, 66))
    line((128, 420), (110, 356), 8, INK)
    rrect(86, 352, 132, 414, 10, INK)
    rrect(93, 360, 125, 406, 8, (255, 214, 120))
    ellipse(109, 384, 10, 17, (255, 160, 60))
    circle(109, 384, 6, CREAM)

    # ---- THE REINDEER: belly-up asleep in Santa's seat ----
    # tail poking out at the back, limp
    oellipse(168, 560, 34, 52, DEER_L, 7, 0.7)
    # legs first (behind body top edge): four droopy legs in the air
    leg([(268, 500), (222, 402), (172, 356)], 46)          # hind far
    leg([(516, 492), (556, 396), (616, 362)], 46)          # front far
    # body sprawled across the seat
    oellipse(398, 528, 238, 112, DEER, 9, -0.05)
    ellipse(398, 500, 168, 82, BELLY, -0.05)               # round belly up
    ellipse(330, 468, 70, 34, CREAM, -0.2)                 # belly light
    # near legs, bent and floppy
    leg([(330, 486), (318, 380), (262, 322)], 50)          # hind near
    leg([(470, 478), (512, 376), (576, 330)], 50)          # front near
    # patchwork blanket draped over the hindquarters, wavy hem
    opoly([(210, 462), (322, 442), (352, 530), (322, 596), (282, 566),
           (244, 606), (206, 568)], TEAL, 7)
    for cx, cy in ((256, 502), (310, 532), (254, 552)):
        star(cx, cy, 16, GOLD)

    # harness half on: diagonal strap across the belly, bells on it
    stroke([(356, 424), (416, 516), (458, 600)], 40, INK)
    stroke([(356, 424), (416, 516), (458, 600)], 28, RED_D)
    stroke([(344, 436), (404, 526), (444, 606)], 6, GOLD)
    for cx, cy in ((378, 464), (408, 522), (438, 576)):
        bell(cx, cy, 16)
    # the unbuckled strap hangs over the sleigh side into the snow
    stroke([(452, 596), (478, 684), (466, 776), (500, 824)], 30, INK)
    stroke([(452, 596), (478, 684), (466, 776), (500, 824)], 19, RED_D)
    rrect(448, 700, 500, 748, 9, GOLD)                     # empty buckle
    rrect(460, 712, 488, 736, 6, RED_D)
    bell(512, 838, 18)                                     # a bell lost in snow
    # reins trailing from the collar across the snow, going nowhere
    stroke([(588, 616), (548, 748), (612, 848), (726, 862)], 12, INK)
    stroke([(588, 616), (548, 748), (612, 848), (726, 862)], 6, BROWN)
    arc(742, 862, 22, 13, 0, 2*math.pi, 7, BROWN)          # loose loop in snow

    # striped pillow under the cheek, squashed over the sleigh edge
    oellipse(598, 640, 98, 50, CREAM, 7, 0.22)
    for dx in (-56, -20, 20, 56):
        arc(598 + dx, 640, 15, 44, -math.pi*0.45, math.pi*0.45, 11, RED_L, 0.22)

    # head hanging upside-down over the side
    oellipse(552, 486, 44, 76, DEER_D, 7, 0.85)            # floppy ear
    ellipse(552, 486, 22, 48, PINK, 0.85)
    oellipse(624, 552, 96, 84, DEER, 9, 0.42)
    ellipse(588, 512, 52, 38, DEER_L, 0.42)
    # muzzle pointing down-right, tongue lolling out
    oellipse(690, 612, 58, 46, BELLY, 7, 0.55)
    opoly([(674, 644), (710, 632), (716, 688), (686, 698)], PINK, 6)
    ellipse(700, 696, 17, 15, PINK)
    # glowing red nose, with a halo
    circle(732, 590, 50, (120, 52, 64))
    circle(732, 590, 33, RED)
    arc(732, 590, 33, 33, 0, 2*math.pi, 6, INK)
    ellipse(720, 576, 13, 9, (255, 190, 190), -0.5)
    # squeezed-shut sleeping eye, blissful brow, blush
    arc(616, 544, 34, 26, math.pi*0.08, math.pi*0.92, 12, INK, 0.42)
    arc(602, 504, 30, 20, math.pi*1.1, math.pi*1.85, 9, DEER_D, 0.42)
    ellipse(572, 578, 30, 18, PINK, 0.4)
    # antlers, tangled with a string of Christmas lights
    for pts in ([(582, 482), (540, 388), (512, 302)],
                [(540, 388), (472, 356), (426, 368)],
                [(526, 344), (486, 292), (452, 278)],
                [(622, 470), (622, 374), (644, 288)],
                [(622, 374), (682, 336), (726, 348)],
                [(632, 328), (680, 286), (714, 286)]):
        stroke(pts, 20, INK)
        stroke(pts, 11, BROWN)
    # a string of lights sagging between the antlers
    lights = [(512, 302, RED_L), (556, 348, GOLD), (600, 362, TEAL),
              (644, 288, GOLD), (682, 336, RED_L), (566, 420, GREEN)]
    stroke([(512, 302), (556, 356), (600, 368), (644, 300)], 5, INK)
    for cx, cy, col in lights:
        circle(cx, cy, 15, col)
        arc(cx, cy, 15, 15, 0, 2*math.pi, 4, INK)
        ellipse(cx - 5, cy - 6, 5, 4, CREAM, -0.5)
    # one ornament dangling off an antler tip
    line((726, 348), (730, 388), 5, INK)
    circle(731, 410, 23, TEAL)
    arc(731, 410, 23, 23, 0, 2*math.pi, 5, INK)
    star(731, 410, 11, GOLD)
    # askew collar with bells, slipped halfway down the neck
    arc(582, 580, 74, 58, math.pi*0.25, math.pi*1.05, 26, GREEN_D, 0.5)
    for cx, cy in ((542, 622), (582, 642), (624, 636)):
        bell(cx, cy, 16)

    # ---- SANTA: tiptoeing up with a ringing alarm clock ----
    # legs: one boot planted on tiptoe, the other still in the air
    stroke([(830, 742), (806, 812)], 56, INK)
    stroke([(830, 742), (806, 812)], 42, RED_D)
    oellipse(798, 842, 54, 25, INK, 5, 0.85)               # tiptoe boot, heel high
    stroke([(906, 736), (954, 786), (936, 828)], 56, INK)
    stroke([(906, 736), (954, 786), (936, 828)], 42, RED_D)
    oellipse(928, 842, 54, 26, INK, 5, -0.35)              # lifted boot, mid-step
    ellipse(936, 884, 46, 13, SNOW_D)                      # its shadow, far below
    # round red body, white trim, belt
    oellipse(866, 634, 104, 138, RED, 9)
    ellipse(866, 560, 62, 52, RED_L)
    line((866, 540), (866, 742), 26, WHITE)
    arc(866, 668, 100, 62, math.pi*0.06, math.pi*0.94, 34, INK)
    rrect(832, 690, 900, 736, 10, GOLD)
    rrect(848, 702, 884, 724, 7, INK)
    arc(866, 756, 96, 44, math.pi*0.08, math.pi*0.92, 26, WHITE)
    # right arm raised, scratching his head in disbelief
    stroke([(946, 576), (990, 492), (946, 428)], 58, INK)
    stroke([(946, 576), (990, 492), (946, 428)], 44, RED)
    circle(946, 428, 30, WHITE)                            # cuff
    oellipse(938, 404, 30, 34, SKIN, 6, -0.3)              # hand
    # left arm stretched out, holding the alarm clock to the reindeer's ear
    stroke([(792, 584), (748, 512), (728, 472)], 58, INK)
    stroke([(792, 584), (748, 512), (728, 472)], 44, RED)
    circle(730, 482, 29, WHITE)
    oellipse(726, 458, 28, 30, SKIN, 6)
    # the alarm clock: bells ringing, hands nearly at midnight
    for dx in (-38, 38):
        arc(726 + dx, 364, 30, 24, math.pi*0.95, math.pi*1.95, 12, GOLD)
        arc(726 + dx, 364, 30, 24, math.pi*0.95, math.pi*1.95, 5, INK)
    line((726, 378), (726, 356), 9, INK)
    circle(726, 350, 11, GOLD)
    arc(726, 350, 11, 11, 0, 2*math.pi, 4, INK)
    for r in (58, 84):                                     # ringing arcs
        arc(726, 406, r, r, math.pi*1.18, math.pi*1.42, 8, GOLD)
        arc(726, 406, r, r, math.pi*1.58, math.pi*1.82, 8, GOLD)
    circle(726, 406, 56, INK)
    circle(726, 406, 48, CREAM)
    for i in range(12):                                    # tick marks, no numerals
        a = i * math.pi / 6
        line((726 + 38*math.cos(a), 406 + 38*math.sin(a)),
             (726 + 44*math.cos(a), 406 + 44*math.sin(a)), 5, INK)
    line((726, 406), (726, 372), 9, INK)                   # minute hand: nearly twelve
    line((726, 406), (742, 378), 11, RED)                  # hour hand creeping up
    circle(726, 406, 8, GOLD)
    line((696, 454), (682, 480), 10, INK)                  # little clock feet
    line((756, 454), (770, 480), 10, INK)
    # head: wide eyes fixed on the reindeer, huge beard, floppy hat
    oellipse(866, 452, 78, 74, SKIN, 8)
    ellipse(802, 500, 40, 78, WHITE, 0.25)                 # beard sides
    ellipse(930, 500, 40, 78, WHITE, -0.25)
    oellipse(866, 536, 76, 92, WHITE, 7)                   # beard
    ellipse(866, 486, 40, 24, WHITE)                       # moustache
    oellipse(866, 478, 20, 16, PINK, 4)                    # nose
    ellipse(820, 482, 24, 15, PINK)                        # cheeks
    ellipse(912, 482, 24, 15, PINK)
    for cx in (830, 892):                                  # startled round eyes
        ellipse(cx, 448, 17, 21, WHITE)
        arc(cx, 448, 17, 21, 0, 2*math.pi, 5, INK)
        circle(cx - 6, 452, 8, INK)                        # pupils toward reindeer
        circle(cx - 9, 448, 3, WHITE)
    arc(830, 420, 24, 14, math.pi*1.1, math.pi*1.9, 10, WHITE)   # raised brows
    arc(892, 420, 24, 14, math.pi*1.1, math.pi*1.9, 10, WHITE)
    ellipse(866, 524, 13, 17, INK)                         # small "o" of dismay
    # hat flopping sideways
    opoly([(792, 392), (806, 310), (900, 282), (962, 338), (944, 398)], RED, 8)
    rrect(782, 380, 952, 418, 19, INK)
    rrect(790, 386, 944, 412, 15, WHITE)
    stroke([(948, 352), (992, 420)], 32, RED)
    circle(996, 438, 27, WHITE)
    arc(996, 438, 27, 27, 0, 2*math.pi, 5, INK)

    # tiptoe footprints trailing behind Santa, an abandoned carrot bribe
    for cx, cy, rot in ((958, 920, 0.4), (906, 948, -0.3), (986, 966, 0.2)):
        ellipse(cx, cy, 30, 15, SNOW_D, rot)
    opoly([(700, 906), (792, 886), (706, 934)], (240, 130, 50), 6)
    for a, b in (((706, 912), (664, 884)), ((710, 922), (676, 920)),
                 ((714, 930), (688, 952))):
        stroke([a, b], 13, GREEN)
    gift(120, 902, 84, 72, TEAL, GOLD, 0.12)               # a gift already dropped
    gift(228, 934, 62, 54, RED, CREAM, -0.1)
    sparkle(646, 250, 16)
    sparkle(120, 620, 14)
    # snore bubbles drifting up from the nose, past Santa (no letters)
    for cx, cy, r in ((780, 548, 13), (796, 492, 19)):
        arc(cx, cy, r, r, 0, 2*math.pi, 7, (196, 224, 248))
        ellipse(cx - r*0.35, cy - r*0.4, r*0.28, r*0.16, WHITE, -0.5)


def write_png(path):
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        for x in range(W):
            i00 = ((2 * y) * SW + 2 * x) * 3
            i01 = i00 + 3
            i10 = i00 + SW * 3
            i11 = i10 + 3
            for c in range(3):
                raw.append((buf[i00 + c] + buf[i01 + c] +
                            buf[i10 + c] + buf[i11 + c] + 2) // 4)

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data +
                struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n" +
           chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)) +
           chunk(b"IDAT", zlib.compress(bytes(raw), 9)) +
           chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)


if __name__ == "__main__":
    draw()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    try:
        os.makedirs(out_dir, exist_ok=True)
        out = os.path.join(out_dir, "entry.png")
    except OSError:
        out = "entry.png"
    write_png(out)
