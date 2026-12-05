#!/usr/bin/env python3
"""news-image-20261204 v3 — broadsheet, 1024x1024 PNG, drawn with PIL only.

Own artwork: every scene is drawn from PIL primitives, no photos, no logos,
no faces. Layout: giant date masthead, UTC timeline strip, 3 hero cards,
10 secondary cards, 15-item ALSO list, DATE CHECK strip. The v2 macro band
is gone; its space went to stories (28 total). Every number was re-verified
against a primary source on 5 Dec 2026 (see SOURCES-verify.md,
SOURCES-extra.md, SOURCES-v2check.md, SOURCES-v3.md).
Art is drawn on clipped layers and a bleed check runs after every build.
Run: python3 render.py  ->  entry.png + entry-300.png
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
IVORY = (246, 241, 227)
PAPER = (255, 253, 247)
INK = (18, 26, 38)
EMERALD = (4, 120, 87)
COBALT = (29, 78, 216)
CRIMSON = (180, 35, 24)
GOLD = (176, 124, 24)
SLATE = (71, 85, 105)
CARD = (255, 255, 255)
SEA = (14, 90, 130)
SKY = (186, 220, 238)
NIGHT = (16, 28, 54)

F_SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
F_SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
F_SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def grad(d, x, y, w, h, top, bottom):
    h = int(h)
    for yy in range(0, h, 4):
        c = lerp(top, bottom, yy / max(1, h))
        d.rectangle([x, y + yy, x + w, y + min(yy + 4, h)], fill=c)


def wrap(d, text, fnt, max_w):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=fnt) <= max_w:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def fit_lines(d, text, fnt, max_w, max_lines, what):
    """Wrap to at most max_lines. HARD FAIL if it does not fit."""
    lines = wrap(d, text, fnt, max_w)
    if len(lines) > max_lines:
        raise SystemExit("TEXT OVERFLOW in %s: %r -> %d lines" % (what, text, len(lines)))
    return lines


def text_c(d, cx, y, s, fnt, fill):
    d.text((cx - d.textlength(s, font=fnt) / 2, y), s, font=fnt, fill=fill)


def badge(d, x, y, label, color):
    f = font(F_SANS_B, 13)
    w = d.textlength(label, font=f) + 14
    d.rounded_rectangle([x, y, x + w, y + 19], radius=9, fill=color)
    d.text((x + 7, y + 2), label, font=f, fill=(255, 255, 255))
    return w


def art_hormuz(d, x, y, w, h):
    # Sky, sun, sea, a recognisable jet, a parachute, a drone boat.
    grad(d, x, y, w, h * 0.62, (150, 198, 226), (205, 228, 240))
    d.rectangle([x, y + h * 0.62, x + w, y + h], fill=(16, 88, 128))
    d.rectangle([x, y + h * 0.62, x + w, y + h * 0.66], fill=(120, 180, 210))
    d.ellipse([x + w - 46, y + 6, x + w - 14, y + 38], fill=(255, 214, 130))
    for i in range(3):
        yy = y + h * (0.72 + i * 0.09)
        d.line([x + 10 + i * 14, yy, x + w * 0.55, yy], fill=(140, 195, 220), width=3)
    # Jet: fuselage + canopy + swept wing + tail fin, flying right.
    jx, jy = x + w * 0.10, y + h * 0.16
    d.polygon([(jx, jy + 10), (jx + w * 0.38, jy), (jx + w * 0.46, jy + 5),
               (jx + w * 0.38, jy + 13), (jx, jy + 15)], fill=(30, 41, 59))
    d.ellipse([jx + w * 0.31, jy + 2, jx + w * 0.39, jy + 9], fill=(150, 205, 230))
    d.polygon([(jx + w * 0.18, jy + 10), (jx + w * 0.26, jy + 26),
               (jx + w * 0.31, jy + 10)], fill=(51, 65, 85))
    d.polygon([(jx + w * 0.02, jy + 10), (jx + w * 0.06, jy - 6),
               (jx + w * 0.10, jy + 10)], fill=(51, 65, 85))
    d.polygon([(jx + w * 0.46, jy + 2), (jx + w * 0.52, jy + 5),
               (jx + w * 0.46, jy + 8)], fill=(255, 120, 60))
    # Parachute: orange canopy + shroud lines + pilot, descending.
    px, py = x + w * 0.62, y + h * 0.30
    d.pieslice([px - 26, py - 22, px + 26, py + 22], 180, 360, fill=(255, 120, 40))
    d.pieslice([px - 26, py - 22, px + 26, py + 22], 180, 270, fill=(255, 255, 255))
    d.pieslice([px - 26, py - 22, px + 26, py + 22], 270, 360, fill=(255, 120, 40))
    for dx in (-22, 0, 22):
        d.line([px + dx, py, px + 4, py + 26], fill=(60, 60, 60), width=2)
    d.ellipse([px, py + 24, px + 8, py + 32], fill=(30, 41, 59))
    d.line([px + 4, py + 32, px + 4, py + 42], fill=(30, 41, 59), width=3)
    # Drone boat: white uncrewed hull + mast + orange ring buoy.
    bx, by = x + w * 0.66, y + h * 0.72
    d.polygon([(bx, by), (bx + w * 0.28, by), (bx + w * 0.24, by + h * 0.16),
               (bx + w * 0.04, by + h * 0.16)], fill=(245, 245, 245))
    d.rectangle([bx + w * 0.14, by - h * 0.10, bx + w * 0.20, by], fill=(30, 41, 59))
    d.line([bx + w * 0.17, by - h * 0.10, bx + w * 0.17, by - h * 0.20],
           fill=(30, 41, 59), width=3)
    d.ellipse([bx + w * 0.30, by + h * 0.05, bx + w * 0.38, by + h * 0.13],
              outline=(255, 120, 60), width=3)


def art_kyiv(d, x, y, w, h):
    grad(d, x, y, w, h, (16, 28, 54), (58, 40, 80))
    for sx, sy in [(0.12, 0.10), (0.45, 0.06), (0.85, 0.12), (0.25, 0.20)]:
        d.ellipse([x + w * sx, y + h * sy, x + w * sx + 3, y + h * sy + 3],
                  fill=(255, 255, 255))
    # Missile: grey body diving to the right, orange flame at its tail.
    d.line([x + w * 0.18, y + h * 0.10, x + w * 0.52, y + h * 0.44],
           fill=(220, 220, 220), width=6)
    d.polygon([(x + w * 0.18, y + h * 0.10), (x + w * 0.10, y + h * 0.06),
               (x + w * 0.13, y + h * 0.16)], fill=(255, 150, 50))
    d.polygon([(x + w * 0.52, y + h * 0.44), (x + w * 0.56, y + h * 0.40),
               (x + w * 0.55, y + h * 0.48)], fill=(160, 160, 160))
    # Explosion where it lands: layered fireball + smoke.
    ex, ey = x + w * 0.58, y + h * 0.52
    for r, col in [(20, (255, 120, 40)), (13, (255, 180, 60)), (7, (255, 230, 140))]:
        d.ellipse([ex - r, ey - r, ex + r, ey + r], fill=col)
    for sx, sy, sr in [(0.50, 0.38, 9), (0.62, 0.34, 11), (0.70, 0.42, 8)]:
        d.ellipse([x + w * sx - sr, y + h * sy - sr, x + w * sx + sr, y + h * sy + sr],
                  fill=(120, 110, 120))
    # Buildings: windows computed INSIDE each building rect, never outside.
    for bx, bw, bh in [(0.04, 0.16, 0.34), (0.24, 0.13, 0.46), (0.76, 0.20, 0.38)]:
        x0, x1 = x + w * bx, x + w * (bx + bw)
        y0, y1 = y + h - h * bh, y + h
        d.rectangle([x0, y0, x1, y1], fill=(10, 16, 32))
        for wy in range(2):
            for wx in range(2):
                wx0 = x0 + 5 + wx * (bw * w / 2 - 2)
                wy0 = y0 + 6 + wy * 13
                d.rectangle([wx0, wy0, wx0 + 7, wy0 + 6], fill=(255, 200, 90))
    # Damaged house, foreground left: leaning walls, broken roof, smoke.
    hx, hy = x + w * 0.40, y + h * 0.66
    d.polygon([(hx, hy), (hx + w * 0.20, hy), (hx + w * 0.20, hy + h * 0.30),
               (hx, hy + h * 0.30)], fill=(90, 70, 55))
    d.polygon([(hx - 6, hy), (hx + w * 0.10, hy - h * 0.10),
               (hx + w * 0.20, hy - h * 0.02), (hx + w * 0.22, hy)],
              fill=(60, 45, 35))
    d.rectangle([hx + w * 0.08, hy + h * 0.10, hx + w * 0.13, hy + h * 0.22],
                fill=(255, 200, 90))
    for sx, sy, sr in [(0.48, 0.58, 7), (0.52, 0.50, 9)]:
        d.ellipse([x + w * sx - sr, y + h * sy - sr, x + w * sx + sr, y + h * sy + sr],
                  fill=(140, 135, 140))


def art_jobs(d, x, y, w, h):
    # Big numbers, not bars: the two figures ARE the story.
    d.rectangle([x, y, x + w, y + h], fill=(245, 241, 227))
    d.line([x + w * 0.5, y + 12, x + w * 0.5, y + h - 12],
           fill=(200, 195, 180), width=2)
    f_num = font(F_SERIF_B, 40)
    f_lab = font(F_SANS_B, 15)
    for cx, num, lab, col in [(0.25, "-6,000", "JOBS", CRIMSON),
                              (0.75, "4.0%", "JOBLESS", INK)]:
        nw = d.textlength(num, font=f_num)
        if nw > w * 0.5 - 12:
            raise SystemExit("JOBS NUMBER OVERFLOW: %r" % num)
        d.text((x + w * cx - nw / 2, y + 20), num, font=f_num, fill=col)
        lw = d.textlength(lab, font=f_lab)
        d.text((x + w * cx - lw / 2, y + 74), lab, font=f_lab, fill=SLATE)


def art_sarov(d, x, y, w, h):
    grad(d, x, y, w, h, (226, 232, 240), (160, 175, 190))
    d.rectangle([x + w * 0.12, y + h * 0.45, x + w * 0.88, y + h], fill=(71, 85, 105))
    d.rectangle([x + w * 0.30, y + h * 0.28, x + w * 0.70, y + h * 0.45], fill=(51, 65, 85))
    for i in range(4):
        d.rectangle([x + w * (0.18 + i * 0.18), y + h * 0.58,
                     x + w * (0.26 + i * 0.18), y + h * 0.72], fill=(255, 214, 130))
    cx, cy = x + w * 0.5, y + h * 0.30
    for r, col in [(11, (255, 120, 40)), (7, (255, 180, 60)), (4, (255, 230, 140))]:
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col)


def art_papua(d, x, y, w, h):
    grad(d, x, y, w, h, (190, 225, 200), (60, 130, 80))
    d.polygon([(x, y + h), (x + w * 0.30, y + h * 0.30), (x + w * 0.60, y + h),
               ], fill=(34, 90, 60))
    d.polygon([(x + w * 0.45, y + h), (x + w * 0.75, y + h * 0.22),
               (x + w, y + h)], fill=(20, 70, 45))
    for hx in (0.18, 0.55, 0.82):
        d.rectangle([x + w * hx, y + h * 0.72, x + w * (hx + 0.10), y + h * 0.86],
                    fill=(120, 60, 30))
        d.polygon([(x + w * (hx - 0.02), y + h * 0.72), (x + w * (hx + 0.05), y + h * 0.60),
                   (x + w * (hx + 0.12), y + h * 0.72)], fill=(180, 35, 24))
    d.ellipse([x + w * 0.80, y + h * 0.08, x + w * 0.94, y + h * 0.22],
              fill=(255, 214, 130))


def art_bolton(d, x, y, w, h):
    grad(d, x, y, w, h, (238, 236, 228), (190, 186, 175))
    for i in range(3):
        cx = x + w * (0.22 + i * 0.28)
        d.rectangle([cx - 7, y + h * 0.30, cx + 7, y + h * 0.88], fill=(90, 80, 65))
        d.rectangle([cx - 12, y + h * 0.24, cx + 12, y + h * 0.30], fill=(70, 60, 48))
        d.rectangle([cx - 12, y + h * 0.88, cx + 12, y + h * 0.94], fill=(70, 60, 48))
    d.polygon([(x + w * 0.08, y + h * 0.24), (x + w * 0.92, y + h * 0.24),
               (x + w * 0.50, y + h * 0.06)], fill=(110, 95, 75))
    d.rectangle([x + w * 0.62, y + h * 0.62, x + w * 0.88, y + h * 0.86],
                fill=(255, 255, 255), outline=(150, 140, 125), width=2)
    for ly in range(3):
        d.line([x + w * 0.66, y + h * (0.68 + ly * 0.06),
                x + w * 0.84, y + h * (0.68 + ly * 0.06)], fill=(100, 100, 100), width=2)


def art_rbi(d, x, y, w, h):
    grad(d, x, y, w, h, (250, 244, 220), (220, 195, 140))
    d.rectangle([x + w * 0.20, y + h * 0.45, x + w * 0.80, y + h * 0.90],
                fill=(140, 100, 40))
    d.polygon([(x + w * 0.12, y + h * 0.45), (x + w * 0.88, y + h * 0.45),
               (x + w * 0.50, y + h * 0.22)], fill=(110, 75, 25))
    for i in range(3):
        cx = x + w * (0.32 + i * 0.18)
        d.rectangle([cx - 5, y + h * 0.55, cx + 5, y + h * 0.82], fill=(255, 240, 200))
    d.line([x + w * 0.14, y + h * 0.62, x + w * 0.50, y + h * 0.30,
            x + w * 0.86, y + h * 0.18], fill=(4, 120, 87), width=5)
    d.polygon([(x + w * 0.86, y + h * 0.18), (x + w * 0.74, y + h * 0.16),
               (x + w * 0.84, y + h * 0.30)], fill=(4, 120, 87))


def art_nasdaq(d, x, y, w, h):
    grad(d, x, y, w, h, (250, 235, 235), (225, 195, 195))
    pts = [(0.06, 0.30), (0.22, 0.38), (0.38, 0.30), (0.54, 0.52),
           (0.70, 0.62), (0.86, 0.82)]
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        d.line([x + w * ax, y + h * ay, x + w * bx, y + h * by],
               fill=(180, 35, 24), width=5)
    d.polygon([(x + w * 0.86, y + h * 0.82), (x + w * 0.72, y + h * 0.78),
               (x + w * 0.84, y + h * 0.94)], fill=(180, 35, 24))
    for (ax, ay) in pts:
        d.ellipse([x + w * ax - 4, y + h * ay - 4, x + w * ax + 4, y + h * ay + 4],
                  fill=(18, 26, 38))


def art_paris(d, x, y, w, h):
    # Shadow fleet, literal: a tanker at sea under an inspection check.
    grad(d, x, y, w, h, (200, 215, 235), (150, 175, 205))
    d.rectangle([x, y + h * 0.62, x + w, y + h], fill=(30, 90, 130))
    for i in range(2):
        yy = y + h * (0.72 + i * 0.12)
        d.line([x + 6, yy, x + w - 6, yy], fill=(140, 190, 215), width=2)
    d.polygon([(x + w * 0.10, y + h * 0.58), (x + w * 0.88, y + h * 0.58),
               (x + w * 0.80, y + h * 0.86), (x + w * 0.18, y + h * 0.86)],
              fill=(40, 50, 65))
    for i, col in enumerate([(180, 35, 24), (4, 120, 87), (176, 124, 24)]):
        d.rectangle([x + w * (0.16 + i * 0.16), y + h * 0.34,
                     x + w * (0.28 + i * 0.16), y + h * 0.58], fill=col)
    d.rectangle([x + w * 0.68, y + h * 0.30, x + w * 0.80, y + h * 0.58],
                fill=(240, 240, 240))
    d.line([x + w * 0.74, y + h * 0.30, x + w * 0.74, y + h * 0.16],
           fill=(40, 50, 65), width=3)
    d.line([x + w * 0.86, y + h * 0.10, x + w * 0.92, y + h * 0.20,
            x + w * 0.86, y + h * 0.28], fill=(4, 120, 87), width=4)


def art_choi(d, x, y, w, h):
    grad(d, x, y, w, h, (238, 238, 240), (195, 195, 205))
    cx = x + w * 0.5
    d.rectangle([cx - 3, y + h * 0.18, cx + 3, y + h * 0.82], fill=(90, 80, 60))
    d.line([x + w * 0.18, y + h * 0.22, x + w * 0.82, y + h * 0.22],
           fill=(90, 80, 60), width=5)
    for side in (-1, 1):
        sx = cx + side * w * 0.28
        d.line([sx, y + h * 0.22, sx, y + h * 0.44], fill=(90, 80, 60), width=3)
        d.polygon([(sx - w * 0.13, y + h * 0.44), (sx + w * 0.13, y + h * 0.44),
                   (sx, y + h * 0.62)], fill=(176, 124, 24))
    d.ellipse([cx - 12, y + h * 0.10, cx + 12, y + h * 0.18], fill=(176, 124, 24))
    d.rectangle([cx - w * 0.20, y + h * 0.82, cx + w * 0.20, y + h * 0.90],
                fill=(90, 80, 60))


def art_yoon(d, x, y, w, h):
    grad(d, x, y, w, h, (235, 238, 242), (185, 195, 205))
    for i in range(4):
        bx = x + w * (0.14 + i * 0.20)
        d.rectangle([bx, y + h * 0.15, bx + 8, y + h * 0.90], fill=(60, 70, 90))
    d.rectangle([x + w * 0.10, y + h * 0.08, x + w * 0.90, y + h * 0.15],
                fill=(40, 50, 70))
    d.rectangle([x + w * 0.10, y + h * 0.88, x + w * 0.90, y + h * 0.95],
                fill=(40, 50, 70))
    d.line([x + w * 0.12, y + h * 0.70, x + w * 0.88, y + h * 0.45],
           fill=(180, 35, 24), width=5)


def art_italy(d, x, y, w, h):
    grad(d, x, y, w, h, (250, 240, 225), (215, 185, 150))
    d.rectangle([x + w * 0.14, y + h * 0.30, x + w * 0.86, y + h * 0.82],
                fill=(180, 35, 24))
    d.rectangle([x + w * 0.14, y + h * 0.30, x + w * 0.86, y + h * 0.44],
                fill=(120, 20, 15))
    for i in range(3):
        d.rectangle([x + w * (0.22 + i * 0.22), y + h * 0.50,
                     x + w * (0.36 + i * 0.22), y + h * 0.66],
                    fill=(255, 240, 200))
    d.ellipse([x + w * 0.30, y + h * 0.82, x + w * 0.40, y + h * 0.92], fill=(18, 26, 38))
    d.ellipse([x + w * 0.62, y + h * 0.82, x + w * 0.72, y + h * 0.92], fill=(18, 26, 38))
    d.rectangle([x + w * 0.06, y + h * 0.10, x + w * 0.40, y + h * 0.24],
                fill=(255, 255, 255), outline=(18, 26, 38), width=2)
    d.line([x + w * 0.10, y + h * 0.17, x + w * 0.36, y + h * 0.17],
           fill=(180, 35, 24), width=3)


def art_gaza(d, x, y, w, h):
    # Hospital under fuel rationing: white ward block, red cross, a fuel
    # drum and an oxygen cylinder standing in front.
    grad(d, x, y, w, h, (240, 235, 225), (200, 185, 165))
    d.rectangle([x + w * 0.08, y + h * 0.18, x + w * 0.92, y + h],
                fill=(245, 245, 240))
    d.rectangle([x + w * 0.08, y + h * 0.18, x + w * 0.92, y + h * 0.30],
                fill=(180, 35, 24))
    cx = x + w * 0.5
    d.rectangle([cx - 12, y + h * 0.38, cx + 12, y + h * 0.46], fill=(180, 35, 24))
    d.rectangle([cx - 4, y + h * 0.34, cx + 4, y + h * 0.50], fill=(180, 35, 24))
    for wx in (0.20, 0.38, 0.62, 0.80):
        d.rectangle([x + w * wx, y + h * 0.58, x + w * (wx + 0.08), y + h * 0.78],
                    fill=(120, 140, 160))
    # Fuel drum (red) and oxygen cylinder (green) in the foreground.
    d.rectangle([x + w * 0.14, y + h * 0.72, x + w * 0.26, y + h * 0.98],
                fill=(180, 35, 24))
    d.rectangle([x + w * 0.72, y + h * 0.66, x + w * 0.84, y + h * 0.98],
                fill=(4, 120, 87))
    d.ellipse([x + w * 0.72, y + h * 0.60, x + w * 0.84, y + h * 0.70],
              fill=(4, 120, 87))


ART = {
    "hormuz": art_hormuz, "kyiv": art_kyiv, "jobs": art_jobs,
    "sarov": art_sarov, "papua": art_papua, "bolton": art_bolton,
    "rbi": art_rbi, "nasdaq": art_nasdaq, "paris": art_paris,
    "choi": art_choi, "yoon": art_yoon, "italy": art_italy,
    "gaza": art_gaza,
}

BADGE_COL = {"CONFIRMED": EMERALD, "REPORTED": GOLD, "OFFICIAL": COBALT}


def clipped_art(img, x, y, w, h, art):
    """Draw one illustration onto its own layer, then paste it: nothing the
    art draws can ever bleed outside its own card. This is the clip guard."""
    layer = Image.new("RGB", (w, h), CARD)
    dl = ImageDraw.Draw(layer)
    ART[art](dl, 0, 0, w, h)
    img.paste(layer, (x, y))


def check_no_bleed(img):
    """Automated clip check: the gaps between zones must stay bare ivory.
    Any art colour in a gap means an illustration escaped its card."""
    px = img.load()
    for (y0, y1, name) in [(437, 442, "heroes/minis gap"),
                           (604, 613, "mini rows gap"),
                           (769, 776, "minis/ALSO gap")]:
        for yy in range(y0, y1):
            for xx in range(10, W - 10):
                if px[xx, yy] != IVORY:
                    raise SystemExit("BLEED in %s at (%d,%d): %r"
                                     % (name, xx, yy, px[xx, yy]))
    print("clip check OK: no art bleeds outside its card")


def hero_card(img, d, x, y, w, h, art, kicker, headline, summary, badge_label, source):
    d.rectangle([x, y, x + w, y + h], fill=CARD, outline=INK, width=2)
    clipped_art(img, x + 2, y + 2, w - 4, 110, art)
    yy = y + 118
    f_k = font(F_SANS_B, 14)
    if d.textlength(kicker, font=f_k) > w - 20:
        raise SystemExit("KICKER OVERFLOW: %r" % kicker)
    d.text((x + 10, yy), kicker, font=f_k, fill=CRIMSON)
    yy += 17
    for ln in fit_lines(d, headline, font(F_SANS_B, 24), w - 20, 2, headline):
        d.text((x + 10, yy), ln, font=font(F_SANS_B, 24), fill=INK)
        yy += 27
    for ln in fit_lines(d, summary, font(F_SANS, 15), w - 20, 2, summary):
        d.text((x + 10, yy), ln, font=font(F_SANS, 15), fill=SLATE)
        yy += 17
    badge(d, x + 10, y + h - 26, badge_label, BADGE_COL[badge_label])
    f_s = font(F_SANS, 12)
    sw = d.textlength(source, font=f_s)
    d.text((x + w - 10 - sw, y + h - 23), source, font=f_s, fill=SLATE)


def mini_card(img, d, x, y, w, h, art, kicker, headline, summary, badge_label, source):
    d.rectangle([x, y, x + w, y + h], fill=CARD, outline=INK, width=2)
    clipped_art(img, x + 2, y + 2, w - 4, 42, art)
    yy = y + 48
    f_k = font(F_SANS_B, 11)
    d.text((x + 8, yy), kicker, font=f_k, fill=CRIMSON)
    yy += 12
    for ln in fit_lines(d, headline, font(F_SANS_B, 18), w - 16, 2, headline):
        d.text((x + 8, yy), ln, font=font(F_SANS_B, 18), fill=INK)
        yy += 20
    for ln in fit_lines(d, summary, font(F_SANS, 13), w - 16, 2, summary):
        d.text((x + 8, yy), ln, font=font(F_SANS, 13), fill=SLATE)
        yy += 15
    badge(d, x + 8, y + h - 24, badge_label, BADGE_COL[badge_label])
    f_s = font(F_SANS, 11)
    sw = d.textlength(source, font=f_s)
    d.text((x + w - 8 - sw, y + h - 21), source, font=f_s, fill=SLATE)


HEROES = [
    ("hormuz", "HORMUZ · DRONE-BOAT RESCUE",
     "US F-16 DOWN, PILOT RESCUED",
     "Jet down near Oman coast. Cause under investigation.",
     "CONFIRMED", "CBS / Reuters"),
    ("kyiv", "KYIV, UKRAINE",
     "BALLISTIC MISSILES HIT KYIV",
     "Evening strike kills 2, hurts 11+. Ballistic missiles hit the capital.",
     "CONFIRMED", "Reuters"),
    ("jobs", "WASHINGTON, USA · BLS",
     "US PAYROLLS FALL 6,000",
     "November payrolls fall 6,000; jobless rate 4.0%.",
     "OFFICIAL", "BLS"),
]

MINIS = [
    ("sarov", "SAROV, RUSSIA", "5 KILLED AT SAROV SITE",
     "Blast Thu eve, reported Fri; radiation normal.", "REPORTED", "Reuters"),
    ("papua", "PAPUA, INDONESIA", "PAPUA TOLL AT LEAST 62",
     "Police toll; 39 dead in Wamena.", "CONFIRMED", "Al Jazeera"),
    ("bolton", "GREENBELT, USA", "BOLTON GETS 6 MONTHS",
     "$2.25m fine; prosecutors sought 5 years.", "OFFICIAL", "US DOJ"),
    ("rbi", "MUMBAI, INDIA", "RBI HIKES RATE TO 6%",
     "+50 bps, 5–1 vote; repo 5.50% to 6.00%.", "OFFICIAL", "RBI"),
    ("nasdaq", "NEW YORK, USA", "NASDAQ SINKS 2.37%",
     "AI sell-off: Nvidia −7.8%, Oracle −9.4%.", "CONFIRMED", "Reuters"),
    ("paris", "PARIS, FRANCE", "EU + 20 NATIONS VOW BOARDINGS",
     "Pact: more boardings, controls, inspections.", "CONFIRMED", "GOV.UK"),
    ("choi", "HONG KONG", "CHOI KILLERS GET LIFE",
     "Three convicted; judge: 'slaughter'.", "CONFIRMED", "Reuters"),
    ("yoon", "SEOUL, SOUTH KOREA", "YOON TERM CUT TO 23 YEARS",
     "Term cut from 30 years in drone case.", "CONFIRMED", "Reuters"),
    ("italy", "ROME, ITALY", "ITALY HALTS IN 24-HOUR STRIKE",
     "Metro shut, flights axed; 11 cities march.", "CONFIRMED", "ANSA"),
    ("gaza", "GAZA", "GAZA FUEL, OXYGEN OUT",
     "Fuel stopped 2 Dec; 40 facilities at risk.", "OFFICIAL", "OCHA"),
]

ALSO = [
    "BITCOIN slides toward $50,000 — Reuters",
    "GOLD $3,795; Brent oil $91.63 — Reuters",
    "JAPAN: court recognises an overseas same-sex marriage — Reuters",
    "HAVANA: Canadian pilot drops freedom leaflets — Reuters",
    "MADAGASCAR: warrant for ex-president Rajoelina — Reuters",
    "NK SUB: Seoul says 8,700-ton sub hull nearly done — Reuters",
    "COLOMBIA: fiscal reform passes committees; $27bn — Reuters",
    "BRAZIL: police probe fires on Indigenous land — Reuters",
    "GQEBERHA: South Africa seal ODI series — Reuters",
    "BEIRUT: 'Friday of Rage'; 3 soldiers hurt — Al Jazeera",
    "MANILA: Duterte testifies; vote 17 Dec — ABS-CBN",
    "SYDNEY: 39°C heatwave, total fire bans — Reuters",
    "BRAZIL trade surplus jumps 33% to $7.7bn — Reuters",
    "LATIN AMERICA urges quick UN chief pick — Reuters",
    "BP sells Mexico fuels business to HR Sol — Reuters",
]

TIMELINE = [
    ("04:30 UTC", "RBI HIKES"), ("13:30 UTC", "US JOBS OUT"),
    ("15:26 UTC", "PARIS PACT"), ("EVENING", "KYIV STRIKE"),
    ("LATE FRI", "PILOT RESCUED"),
]

DATE_CHECK = ("DATE CHECK — NOT 4 DECEMBER:  Kyiv mall strike 3 Dec · Buffett died 1 Dec · "
              "Huang hearing 3 Dec · Nepal toll announced 3 Dec · Chile storm 3 Dec, "
              "no deaths reported.  "
              "FIRST REPORTED 4 DEC: Sarov blast (3 Dec eve) · Japan ruling (1 Dec).")


def build():
    img = Image.new("RGB", (W, H), IVORY)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W - 1, H - 1], outline=INK, width=6)
    # --- masthead ---
    f_micro = font(F_SANS_B, 16)
    d.text((14, 14), "ONE DAY OF WORLD NEWS, ONE PICTURE", font=f_micro, fill=EMERALD)
    right = "28 STORIES · 7 REGIONS · 12 FIELDS"
    d.text((W - 14 - d.textlength(right, font=f_micro), 14), right,
           font=f_micro, fill=COBALT)
    d.line([14, 38, W - 14, 38], fill=INK, width=2)
    text_c(d, W // 2, 46, "Friday 4 December 2026", font(F_SERIF_B, 62), INK)
    text_c(d, W // 2, 122, "THE WORLD IN ONE DAY — HORMUZ · KYIV · WASHINGTON",
           font(F_SANS_B, 17), SLATE)
    # --- timeline strip (inset from the page edges, with breathing room) ---
    ty = 152
    d.rectangle([24, ty, W - 24, ty + 26], fill=INK)
    seg = (W - 48) / len(TIMELINE)
    for i, (t, label) in enumerate(TIMELINE):
        cx = 24 + seg * (i + 0.5)
        s = "%s  %s" % (t, label)
        f = font(F_SANS_B, 13)
        if d.textlength(s, font=f) > seg - 8:
            raise SystemExit("TIMELINE OVERFLOW: %r" % s)
        d.text((cx - d.textlength(s, font=f) / 2, ty + 5), s, font=f,
               fill=(255, 214, 130))
        if i:
            d.line([24 + seg * i, ty + 4, 24 + seg * i, ty + 22],
                   fill=(120, 120, 120), width=1)
    # --- heroes (macro band removed in v3; heroes move up to fill it) ---
    hy, hh = 184, 252
    for i, (art, kicker, head, summ, bdg, src) in enumerate(HEROES):
        hero_card(img, d, 10 + i * 338, hy, 328, hh, art, kicker, head, summ, bdg, src)
    # --- secondary grid ---
    for r in range(2):
        for c in range(5):
            m = MINIS[r * 5 + c]
            mini_card(img, d, 10 + c * 203, 448 + r * 165, 192, 155,
                      m[0], m[1], m[2], m[3], m[4], m[5])
    # --- ALSO list (15 items: 8 left, 7 right; font stays 16px) ---
    ay = 782
    d.text((14, ay), "ALSO ON 4 DECEMBER", font=font(F_SANS_B, 17), fill=INK)
    d.line([14, ay + 22, W - 14, ay + 22], fill=INK, width=2)
    f_a = font(F_SANS, 16)
    col_x = [14, 574]
    col_w = [548, 440]
    for i, line in enumerate(ALSO):
        col = i // 8
        row = i % 8
        lx = col_x[col]
        ly = ay + 28 + row * 20
        if d.textlength(line, font=f_a) > col_w[col]:
            raise SystemExit("ALSO OVERFLOW: %r" % line)
        d.text((lx, ly), line, font=f_a, fill=INK)
    # --- date check (condensed to two lines) ---
    dy = 972
    d.rectangle([10, dy, W - 10, dy + 46], fill=(255, 240, 220), outline=CRIMSON, width=2)
    f_dc = font(F_SANS, 14)
    lines = fit_lines(d, DATE_CHECK, f_dc, W - 40, 3, "date check")
    yy = dy + 6
    for ln in lines:
        d.text((20, yy), ln, font=f_dc, fill=INK)
        yy += 17
    return img


def main():
    img = build()
    check_no_bleed(img)
    img.save("entry.png", optimize=True)
    small = img.resize((300, 300), Image.LANCZOS)
    small.save("entry-300.png", optimize=True)
    for name in ("entry.png", "entry-300.png"):
        im = Image.open(name)
        print(name, im.size, im.format, os.path.getsize(name), "bytes")
    if os.path.getsize("entry.png") > 1048576:
        raise SystemExit("entry.png over 1 MiB")
    print("OK")


if __name__ == "__main__":
    main()
