#!/usr/bin/env python3
"""One Image: The Cat Is Innocent.

A flat geometric scene drawn with only the Python standard library:
an orange cat sits perfectly upright and wide-eyed beside a big pink
birthday cake. A paw-shaped scoop is missing from the cake, and a
curving trail of pink frosting pawprints leads straight to the cat's
frosting-coated front paw (with a matching smear on its cheek).
No text: the joke reads from the picture alone, even as a thumbnail.
"""
import math
import os
import struct
import zlib

W = H = 1024
S = 2  # supersampling factor, downscaled for smooth edges
RW, RH = W * S, H * S
buf = bytearray(RW * RH * 3)

# Palette: cream wall, teal floor, pink cake, orange cat.
CREAM = (255, 243, 214)
TEAL = (18, 122, 117)
TEAL_DARK = (11, 92, 89)
PINK = (244, 114, 182)
PINK_DARK = (219, 39, 119)
PINK_LIGHT = (251, 207, 232)
ORANGE = (249, 145, 44)
ORANGE_DARK = (217, 105, 18)
ORANGE_LIGHT = (255, 205, 140)
INK = (59, 36, 22)
WHITE = (255, 255, 255)
YELLOW = (250, 204, 21)
RED = (220, 38, 38)


def span(y, x0, x1, color):
    if y < 0 or y >= RH:
        return
    x0 = max(0, int(x0))
    x1 = min(RW - 1, int(x1))
    if x1 < x0:
        return
    i = (y * RW + x0) * 3
    row = bytes(color) * (x1 - x0 + 1)
    buf[i:i + len(row)] = row


def rect(x0, y0, x1, y1, color):
    for y in range(int(y0 * S), int(y1 * S) + 1):
        span(y, x0 * S, x1 * S, color)


def ellipse(cx, cy, rx, ry, color):
    cx, cy, rx, ry = cx * S, cy * S, rx * S, ry * S
    for y in range(int(cy - ry), int(cy + ry) + 1):
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        span(y, cx - dx, cx + dx, color)


def ellipse_ring(cx, cy, rx, ry, width, color):
    ellipse(cx, cy, rx, ry, color)
    ellipse(cx, cy, rx - width, ry - width, CREAM)


def polygon(points, color):
    pts = [(x * S, y * S) for x, y in points]
    ys = [p[1] for p in pts]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        xs = []
        for i in range(len(pts)):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % len(pts)]
            if (y1 <= y < y2) or (y2 <= y < y1):
                xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            span(y, xs[i], xs[i + 1], color)


def thick_line(x0, y0, x1, y1, width, color):
    steps = max(2, int(math.hypot(x1 - x0, y1 - y0) * S))
    for i in range(steps + 1):
        t = i / steps
        ellipse(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t,
                width / 2, width / 2, color)


def paw(cx, cy, scale, color, angle=0.0):
    """A pawprint: one main pad plus three toe beans, optionally rotated."""
    ca, sa = math.cos(angle), math.sin(angle)

    def place(dx, dy, rx, ry):
        ellipse(cx + (dx * ca - dy * sa) * scale,
                cy + (dx * sa + dy * ca) * scale,
                rx * scale, ry * scale, color)

    place(0, 10, 26, 20)
    place(-30, -14, 11, 15)
    place(0, -24, 11, 16)
    place(30, -14, 11, 15)


def draw():
    # Room: cream wall, teal floor, soft rug.
    rect(0, 0, W, 712, CREAM)
    rect(0, 712, W, H, TEAL)
    rect(0, 712, W, 726, TEAL_DARK)
    ellipse(512, 872, 470, 118, (23, 140, 134))
    # Confetti dots on the wall (party hint, kept sparse).
    for cx, cy, c in [(90, 90, PINK), (210, 150, TEAL), (360, 80, YELLOW),
                      (560, 110, PINK), (700, 70, TEAL), (880, 130, YELLOW),
                      (960, 80, PINK), (470, 180, TEAL), (120, 250, YELLOW),
                      (940, 260, TEAL)]:
        ellipse(cx, cy, 13, 13, c)

    # ---- The cake (left, big) ----
    ellipse(282, 782, 238, 42, INK)          # plate shadow/outline
    ellipse(282, 772, 238, 42, WHITE)        # plate
    rect(102, 500, 462, 764, INK)            # outline block
    rect(112, 510, 452, 754, PINK)           # cake body
    ellipse(282, 510, 180, 62, INK)          # top outline
    ellipse(282, 510, 170, 54, PINK_LIGHT)   # frosting top
    rect(112, 620, 452, 648, PINK_LIGHT)     # middle frosting band
    # Frosting drips under the top edge.
    for dx in (150, 215, 285, 355, 420):
        ellipse(dx, 566, 26, 34, PINK_LIGHT)
    # Cherries around the top.
    for cx, cy in [(170, 492), (250, 472), (340, 472), (410, 496)]:
        ellipse(cx, cy, 24, 24, RED)
        ellipse(cx - 8, cy - 8, 8, 8, WHITE)
    # Two candles, one leaning (party interrupted).
    rect(216, 392, 240, 478, YELLOW)
    polygon([(338, 478), (362, 478), (386, 396), (362, 390)], YELLOW)
    ellipse(228, 372, 15, 24, ORANGE)
    ellipse(228, 378, 7, 12, YELLOW)
    ellipse(376, 372, 15, 24, ORANGE)
    ellipse(376, 378, 7, 12, YELLOW)
    # THE SCOOP: a paw-shaped hole gouged out of the cake front,
    # showing pale sponge where frosting and cake used to be. A darker
    # offset copy gives the hole depth; crumbs spill onto the plate.
    paw(307, 700, 1.62, (232, 184, 120), angle=0.15)
    paw(300, 692, 1.55, (255, 226, 170), angle=0.15)
    paw(300, 692, 1.22, (255, 240, 200), angle=0.15)
    for cx, cy, r in [(238, 748, 9), (282, 756, 7), (336, 750, 8),
                      (382, 758, 6), (262, 736, 5)]:
        ellipse(cx, cy, r, r - 2, (255, 226, 170))

    # ---- Pawprint trail: frosting prints curving cake -> cat ----
    trail = [(505, 806, -0.5), (572, 858, 0.4), (640, 816, -0.4),
             (688, 866, 0.35)]
    for cx, cy, ang in trail:
        paw(cx, cy, 0.95, PINK_DARK, angle=ang)

    # ---- The cat (right), sitting statue-still ----
    # Tail curled neatly around the side.
    thick_line(884, 800, 946, 866, 46, ORANGE_DARK)
    thick_line(946, 866, 866, 896, 46, ORANGE)
    ellipse(866, 896, 26, 22, ORANGE_LIGHT)
    # Body: upright pear, dark outline behind.
    ellipse(758, 668, 168, 212, INK)
    ellipse(758, 668, 156, 200, ORANGE)
    ellipse(758, 716, 96, 138, ORANGE_LIGHT)  # belly
    # Body stripes.
    for cy in (560, 612):
        thick_line(622, cy, 676, cy + 14, 17, ORANGE_DARK)
        thick_line(894, cy, 840, cy + 14, 17, ORANGE_DARK)
    # Front legs pressed tightly together, paws side by side.
    rect(700, 700, 752, 862, ORANGE)
    rect(764, 700, 816, 862, ORANGE)
    ellipse(726, 868, 40, 26, ORANGE)
    ellipse(790, 868, 40, 26, ORANGE)
    # Left front paw is still coated in pink frosting.
    ellipse(726, 868, 40, 26, PINK)
    ellipse(706, 852, 20, 16, PINK)
    ellipse(744, 850, 16, 14, PINK_DARK)
    for tx in (772, 790, 808):  # toe lines on the clean paw
        thick_line(tx, 852, tx, 874, 5, ORANGE_DARK)
    # Head.
    polygon([(648, 398), (662, 282), (736, 352)], INK)   # ear outlines
    polygon([(868, 398), (854, 282), (780, 352)], INK)
    polygon([(662, 388), (672, 306), (722, 352)], ORANGE)
    polygon([(854, 388), (844, 306), (794, 352)], ORANGE)
    polygon([(676, 372), (682, 326), (708, 352)], PINK_LIGHT)
    polygon([(840, 372), (834, 326), (808, 352)], PINK_LIGHT)
    ellipse(758, 442, 152, 138, INK)
    ellipse(758, 442, 141, 127, ORANGE)
    # Forehead stripes.
    for dx in (-44, 0, 44):
        thick_line(758 + dx, 326, 758 + dx, 366, 15, ORANGE_DARK)
    # Muzzle.
    ellipse(758, 508, 82, 54, ORANGE_LIGHT)
    # Huge innocent eyes, looking straight at the viewer.
    for cx in (700, 816):
        ellipse(cx, 438, 40, 48, WHITE)
        ellipse(cx, 444, 27, 34, INK)
        ellipse(cx - 10, 428, 11, 11, WHITE)
        ellipse(cx + 9, 458, 6, 6, WHITE)
    # Raised innocent brows.
    thick_line(664, 376, 730, 362, 11, ORANGE_DARK)
    thick_line(852, 376, 786, 362, 11, ORANGE_DARK)
    # Tiny nose and a perfectly calm, closed mouth.
    polygon([(742, 490), (774, 490), (758, 508)], PINK_DARK)
    thick_line(758, 508, 758, 522, 6, INK)
    thick_line(758, 522, 736, 532, 6, INK)
    thick_line(758, 522, 780, 532, 6, INK)
    # Whiskers, perfectly tidy.
    for dy in (-14, 4, 22):
        thick_line(676, 500 + dy, 596, 488 + dy * 2, 6, INK)
        thick_line(840, 500 + dy, 920, 488 + dy * 2, 6, INK)
    # Frosting smear on the left cheek, matching the cake.
    ellipse(664, 512, 30, 19, PINK)
    ellipse(648, 528, 17, 12, PINK)
    ellipse(684, 496, 13, 10, PINK_DARK)
    # Party hat, knocked charmingly askew.
    polygon([(758, 168), (682, 338), (812, 306)], TEAL)
    polygon([(742, 224), (716, 282), (782, 262)], YELLOW)
    ellipse(758, 162, 27, 27, PINK)
    ellipse(750, 154, 9, 9, PINK_LIGHT)


def png_bytes():
    # Downscale the supersampled buffer by averaging each SxS block.
    raw = bytearray()
    for y in range(H):
        raw.append(0)  # filter: none
        for x in range(W):
            r = g = b = 0
            for dy in range(S):
                base = ((y * S + dy) * RW + x * S) * 3
                for dx in range(S):
                    i = base + dx * 3
                    r += buf[i]
                    g += buf[i + 1]
                    b += buf[i + 2]
            n = S * S
            raw += bytes((r // n, g // n, b // n))

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def main():
    draw()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "entry.png"), "wb") as fh:
        fh.write(png_bytes())


if __name__ == "__main__":
    main()
