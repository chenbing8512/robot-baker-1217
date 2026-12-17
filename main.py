#!/usr/bin/env python3
"""A tiny earnest kitchen robot, dusted in flour, proudly holding a
hilariously lopsided sourdough loaf. Pure-stdlib procedural illustration:
rendered at 2048x2048 on a span-fill raster canvas, box-downsampled to
1024x1024, encoded as PNG with zlib+struct. No external assets."""
import math
import os
import struct
import zlib

S = 2                      # supersample factor
W = H = 1024 * S


def C(hexs):
    return (int(hexs[1:3], 16), int(hexs[3:5], 16), int(hexs[5:7], 16))


class Canvas:
    def __init__(self):
        self.px = bytearray(W * H * 3)

    def hline(self, y, x0, x1, col, alpha=1.0):
        if y < 0 or y >= H:
            return
        x0 = max(0, int(x0)); x1 = min(W - 1, int(x1))
        if x1 < x0:
            return
        i = (y * W + x0) * 3
        n = x1 - x0 + 1
        if alpha >= 0.999:
            self.px[i:i + n * 3] = bytes(col) * n
        else:
            px = self.px
            r, g, b = col
            ia = 1.0 - alpha
            for j in range(i, i + n * 3, 3):
                px[j] = int(px[j] * ia + r * alpha)
                px[j + 1] = int(px[j + 1] * ia + g * alpha)
                px[j + 2] = int(px[j + 2] * ia + b * alpha)

    def rect(self, x, y, w, h, col, alpha=1.0):
        for yy in range(int(y * S), int((y + h) * S)):
            self.hline(yy, x * S, (x + w) * S - 1, col, alpha)

    def ellipse(self, cx, cy, rx, ry, col, alpha=1.0):
        cx, cy, rx, ry = cx * S, cy * S, rx * S, ry * S
        for yy in range(int(cy - ry), int(cy + ry) + 1):
            t = (yy - cy) / ry
            if abs(t) > 1:
                continue
            dx = rx * math.sqrt(1 - t * t)
            self.hline(yy, cx - dx, cx + dx, col, alpha)

    def circle(self, cx, cy, r, col, alpha=1.0):
        self.ellipse(cx, cy, r, r, col, alpha)

    def rrect(self, x, y, w, h, rad, col, alpha=1.0):
        x, y, w, h, rad = x * S, y * S, w * S, h * S, rad * S
        for yy in range(int(y), int(y + h) + 1):
            dy = 0.0
            if yy < y + rad:
                dy = y + rad - yy
            elif yy > y + h - rad:
                dy = yy - (y + h - rad)
            inset = rad - math.sqrt(max(0.0, rad * rad - dy * dy)) if dy else 0.0
            self.hline(yy, x + inset, x + w - inset, col, alpha)

    def polygon(self, pts, col, alpha=1.0):
        pts = [(x * S, y * S) for x, y in pts]
        ys = [p[1] for p in pts]
        for yy in range(int(min(ys)), int(max(ys)) + 1):
            nodes = []
            for i in range(len(pts)):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % len(pts)]
                if (y1 <= yy < y2) or (y2 <= yy < y1):
                    nodes.append(x1 + (yy - y1) * (x2 - x1) / (y2 - y1))
            nodes.sort()
            for i in range(0, len(nodes) - 1, 2):
                self.hline(yy, nodes[i], nodes[i + 1], col, alpha)

    def capsule(self, x1, y1, x2, y2, r, col, alpha=1.0):
        dist = math.hypot(x2 - x1, y2 - y1)
        steps = max(2, int(dist / max(2.0, r * 0.45)))
        for i in range(steps + 1):
            t = i / steps
            self.circle(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, r, col, alpha)

    def arc(self, cx, cy, rx, ry, a0, a1, r, col, alpha=1.0):
        steps = max(8, int(abs(a1 - a0) * max(rx, ry) / max(2.0, r * 0.5)))
        for i in range(steps + 1):
            a = a0 + (a1 - a0) * i / steps
            self.circle(cx + rx * math.cos(a), cy + ry * math.sin(a), r, col, alpha)

    def blob(self, cx, cy, rx, ry, col, alpha=1.0, rot=0.0, wobble=None):
        pts = []
        cr, sr = math.cos(rot), math.sin(rot)
        for i in range(72):
            a = 2 * math.pi * i / 72
            m = 1.0
            if wobble:
                for amp, freq, phase in wobble:
                    m += amp * math.cos(freq * a + phase)
            x, y = rx * m * math.cos(a), ry * m * math.sin(a)
            pts.append((cx + x * cr - y * sr, cy + x * sr + y * cr))
        self.polygon(pts, col, alpha)
        return pts


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def draw(cv):
    # ---------- warm kitchen backdrop ----------
    top, bot = C("#f9e7c8"), C("#f2c894")
    for yy in range(H):
        cv.hline(yy, 0, W - 1, lerp(top, bot, yy / H))
    # soft sunburst of pride behind the hero
    for i in range(12):
        a = i * math.pi / 6 + 0.13
        cv.polygon([(512, 500),
                    (512 + 760 * math.cos(a), 500 + 760 * math.sin(a)),
                    (512 + 760 * math.cos(a + 0.13), 500 + 760 * math.sin(a + 0.13))],
                   C("#fff3d6"), 0.35)
    # arched window, left
    cv.rrect(38, 118, 252, 330, 120, C("#b5763f"))
    cv.rrect(56, 136, 216, 294, 104, C("#bfe6ef"))
    cv.circle(128, 222, 40, C("#ffd76e"))
    cv.ellipse(205, 205, 52, 22, C("#ffffff"), 0.9)
    cv.ellipse(110, 330, 64, 24, C("#ffffff"), 0.75)
    cv.rect(156, 136, 14, 294, C("#b5763f"))
    cv.rect(56, 272, 216, 14, C("#b5763f"))
    cv.rrect(24, 440, 280, 26, 10, C("#9c5f30"))
    # shelf with jars, right
    cv.rrect(742, 300, 252, 22, 8, C("#9c5f30"))
    for jx, jw, jh, jc in [(762, 52, 78, "#e2703a"), (828, 44, 62, "#7fb069"),
                           (886, 56, 88, "#e9c46a"), (952, 38, 56, "#c65d3b")]:
        cv.rrect(jx, 300 - jh, jw, jh, 12, C(jc))
        cv.rrect(jx - 3, 300 - jh - 14, jw + 6, 16, 7, C("#7c4a24"))
        cv.rrect(jx + 8, 300 - jh + 12, 12, jh - 30, 6, C("#ffffff"), 0.35)
    # hanging pans, right
    cv.rect(742, 96, 252, 10, C("#7c4a24"))
    for px_, pr in [(790, 46), (900, 58), (972, 36)]:
        cv.capsule(px_, 106, px_, 132, 5, C("#7c4a24"))
        cv.circle(px_, 132 + pr, pr, C("#5d6d7e"))
        cv.circle(px_, 132 + pr, pr - 12, C("#8598ab"))
        cv.circle(px_ - pr * 0.35, 132 + pr * 0.65, pr * 0.28, C("#ffffff"), 0.35)
    # bunting across the top
    cols = ["#e2703a", "#e9c46a", "#7fb069", "#4ea8a0", "#e88ca0"]
    for i in range(9):
        x = 30 + i * 112
        sag = 26 * math.sin(math.pi * (i + 0.5) / 9)
        cv.polygon([(x, 8 + sag * 0.4), (x + 84, 8 + sag * 0.4),
                    (x + 42, 78 + sag)], C(cols[i % 5]))
    # floor / counter
    cv.rect(0, 884, 1024, 140, C("#c98a52"))
    cv.rect(0, 884, 1024, 16, C("#a96f3c"))
    for i in range(6):
        cv.rect(0, 912 + i * 20, 1024, 3, C("#b57a44"), 0.7)
    # flour sack + bowl props (kept small, corners)
    cv.blob(112, 852, 66, 58, C("#e8dcc4"), wobble=[(0.06, 3, 1.0)])
    cv.rrect(66, 788, 92, 30, 14, C("#d8c8a6"))
    cv.ellipse(112, 792, 40, 12, C("#ffffff"))
    cv.polygon([(848, 842), (986, 842), (952, 900), (882, 900)], C("#4ea8a0"))
    cv.ellipse(917, 842, 69, 16, C("#3b8a83"))
    cv.ellipse(917, 838, 56, 13, C("#ffffff"))
    cv.capsule(880, 800, 958, 838, 9, C("#b5763f"))   # spoon handle

    # ---------- shadow + feet ----------
    cv.ellipse(512, 962, 270, 42, C("#8a5a30"), 0.35)
    cv.ellipse(512, 956, 210, 32, C("#8a5a30"), 0.30)
    for fx in (428, 596):
        cv.rrect(fx - 34, 872, 68, 62, 20, C("#3f7d78"))       # stubby legs
        cv.ellipse(fx, 946, 66, 30, C("#2f5f5b"))              # shoes
        cv.ellipse(fx - 18, 934, 26, 12, C("#ffffff"), 0.25)

    # ---------- raised arms (behind tray, in front of backdrop) ----------
    for sx, hx, bend in [(386, 300, 248), (638, 724, 776)]:
        cv.capsule(sx, 676, bend, 500, 34, C("#57a8a0"))
        cv.capsule(bend, 500, hx, 322, 30, C("#57a8a0"))
        cv.circle(bend, 500, 36, C("#3f7d78"))                 # elbow joint
        cv.circle(bend, 500, 15, C("#e9c46a"))
        for t in (0.4,):                                       # one arm ring
            ax = sx + (bend - sx) * t; ay = 676 + (500 - 676) * t
            cv.circle(ax, ay, 35, C("#3f7d78"), 0.45)
            cv.circle(ax, ay, 30, C("#57a8a0"))

    # ---------- body + apron ----------
    cv.blob(512, 742, 168, 158, C("#6fc2b8"), wobble=[(0.03, 2, 0.4)])
    cv.ellipse(512, 742, 168, 158, C("#57a8a0"), 0.0)         # (kept flat)
    cv.blob(512, 756, 150, 142, C("#57a8a0"), wobble=[(0.03, 2, 0.4)])
    cv.ellipse(452, 668, 62, 44, C("#ffffff"), 0.28)           # body sheen
    # apron
    cv.polygon([(420, 648), (604, 648), (636, 872), (388, 872)], C("#fffaf0"))
    cv.polygon([(420, 648), (604, 648), (612, 700), (412, 700)], C("#f3e6cf"))
    cv.capsule(448, 648, 470, 612, 11, C("#e2703a"))           # straps
    cv.capsule(576, 648, 554, 612, 11, C("#e2703a"))
    cv.rrect(388, 856, 248, 20, 9, C("#e2703a"))               # hem stripe
    cv.rrect(452, 764, 120, 76, 16, C("#f3e6cf"))              # pocket
    cv.rrect(452, 764, 120, 76, 16, C("#e2703a"), 0.0)
    for i in range(4):                                         # pocket stitches
        cv.capsule(464 + i * 32, 776, 480 + i * 32, 776, 3, C("#d99a5b"))
    # little heart on the apron chest
    cv.circle(494, 724, 17, C("#e4572e")); cv.circle(530, 724, 17, C("#e4572e"))
    cv.polygon([(478, 730), (546, 730), (512, 772)], C("#e4572e"))
    # neckerchief knot
    cv.polygon([(470, 622), (554, 622), (512, 676)], C("#e4572e"))
    cv.circle(512, 626, 17, C("#c7431f"))

    # ---------- head ----------
    cv.rrect(478, 596, 68, 40, 14, C("#3f7d78"))               # neck
    for ex in (314, 710):                                      # ear knobs
        cv.circle(ex, 492, 40, C("#3f7d78"))
        cv.circle(ex, 492, 23, C("#e9c46a"))
        cv.circle(ex, 492, 10, C("#c7431f"))
    cv.ellipse(512, 478, 196, 178, C("#8fd0c6"))               # head shell
    cv.ellipse(512, 492, 196, 164, C("#6fc2b8"))
    cv.ellipse(428, 386, 84, 48, C("#ffffff"), 0.45)           # shell sheen
    cv.ellipse(512, 496, 158, 142, C("#fff6e8"))               # face plate
    # eyes looking UP at the loaf, sparkling with pride
    for ex in (448, 576):
        cv.ellipse(ex, 472, 37, 46, C("#ffffff"))
        cv.circle(ex, 444, 21, C("#26323b"))                   # pupil high
        cv.circle(ex - 7, 436, 7, C("#ffffff"))
        cv.circle(ex + 8, 452, 4, C("#ffffff"))
        cv.arc(ex, 452, 40, 50, math.pi * 1.08, math.pi * 1.92, 6, C("#26323b"))
    # raised earnest brows
    cv.arc(448, 424, 38, 22, math.pi * 1.12, math.pi * 1.88, 7, C("#3f7d78"))
    cv.arc(576, 424, 38, 22, math.pi * 1.12, math.pi * 1.88, 7, C("#3f7d78"))
    # rosy cheeks
    cv.ellipse(404, 548, 38, 24, C("#f4a4a4"), 0.85)
    cv.ellipse(620, 548, 38, 24, C("#f4a4a4"), 0.85)
    # proud open smile with tongue
    cv.blob(512, 566, 52, 40, C("#7c3b2e"), wobble=[(0.05, 2, 3.4)])
    cv.ellipse(512, 540, 54, 26, C("#fff6e8"))                 # flatten top
    cv.ellipse(512, 588, 30, 17, C("#f28b82"))                 # tongue
    cv.rrect(478, 538, 68, 17, 8, C("#ffffff"))                # top teeth
    # flour dust on face + a flour handprint on the cheek
    for fx, fy, fr in [(392, 452, 15), (640, 446, 18), (512, 392, 12),
                       (430, 610, 13), (606, 606, 11)]:
        cv.circle(fx, fy, fr, C("#ffffff"), 0.75)
    cv.ellipse(642, 540, 17, 21, C("#ffffff"), 0.8)
    for i, dx in enumerate((-16, -6, 5, 15)):
        cv.capsule(642 + dx, 526, 642 + dx * 1.25, 502 - (i % 2) * 5, 5,
                   C("#ffffff"), 0.8)

    # (chef hat is drawn after the tray: squished askew beneath it)

    # ---------- THE LOAF: huge, lopsided, tilted, drooping tip ----------
    # tray first (loaf sits on it, hands grip underneath)
    cv.ellipse(512, 310, 300, 38, C("#8a5a30"), 0.30)          # tray shadow
    # lopsided by construction: one huge round end (left, rearing up),
    # tapering to a pinched end (right) that flops over the tray edge
    cv.blob(392, 186, 228, 138, C("#a85f27"), rot=0.10,
            wobble=[(0.06, 2, 0.8), (0.04, 3, 2.0)])
    cv.blob(648, 222, 196, 96, C("#a85f27"), rot=0.30,
            wobble=[(0.08, 1, 3.4), (0.05, 2, 0.5)])
    cv.blob(388, 172, 224, 132, C("#d98e3f"), rot=0.10,
            wobble=[(0.06, 2, 0.8), (0.04, 3, 2.0)])
    cv.blob(644, 208, 192, 90, C("#d98e3f"), rot=0.30,
            wobble=[(0.08, 1, 3.4), (0.05, 2, 0.5)])
    cv.blob(372, 140, 182, 100, C("#eda94f"), rot=0.10,
            wobble=[(0.05, 2, 0.8)])
    cv.blob(620, 188, 150, 64, C("#eda94f"), rot=0.30)
    cv.ellipse(330, 104, 104, 42, C("#ffc978"), 0.8)           # golden crown
    # score marks: pale slashes across the crust, following the tilt
    for sx, sy, ln in [(322, 122, 96), (478, 128, 104), (624, 168, 84)]:
        cv.capsule(sx - ln // 2, sy - 14, sx + ln // 2, sy + 14, 13, C("#f7dcb2"))
        cv.capsule(sx - ln // 2, sy - 7, sx + ln // 2, sy + 21, 5, C("#c47a33"), 0.7)
    # flour dusting on the crust
    for fx, fy, fr in [(268, 190, 30), (452, 96, 24), (580, 226, 32),
                       (716, 238, 22), (400, 238, 26)]:
        cv.ellipse(fx, fy, fr, fr * 0.55, C("#ffffff"), 0.55)
    # steam curls of fresh-baked glory
    for sx, ph in [(330, 0.0), (478, 1.6), (620, 3.1)]:
        pts = [(sx + 20 * math.sin(ph + t * 2.4), 58 - t * 40) for t in
               [i / 14 for i in range(15)]]
        for i in range(len(pts) - 1):
            cv.capsule(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1],
                       8 - i * 0.3, C("#ffffff"), 0.8)
    # tray + mitten hands gripping it
    cv.ellipse(512, 302, 308, 36, C("#5d6d7e"))
    cv.ellipse(512, 294, 308, 36, C("#8598ab"))
    cv.ellipse(512, 292, 276, 28, C("#aebfd0"))
    # the pinched tip flops down IN FRONT of the tray edge
    cv.blob(806, 286, 58, 42, C("#c47a33"), rot=0.85, wobble=[(0.1, 2, 1.0)])
    cv.blob(818, 306, 40, 30, C("#eda94f"), rot=0.95)
    cv.ellipse(830, 320, 18, 10, C("#ffffff"), 0.6)
    for hx2 in (300, 724):
        cv.circle(hx2, 316, 34, C("#57a8a0"))
        for dx in (-20, 0, 20):
            cv.circle(hx2 + dx, 292, 13, C("#57a8a0"))
        cv.circle(hx2 - 10, 306, 12, C("#ffffff"), 0.7)        # floury fingers

    # ---------- chef hat, gloriously askew, squished under the tray ----------
    hx, hy, tilt = 306, 386, -0.58
    cr, sr = math.cos(tilt), math.sin(tilt)
    def hp(dx, dy):
        return (hx + dx * cr - dy * sr, hy + dx * sr + dy * cr)
    for dx, dy, r in [(-56, -30, 50), (2, -62, 62), (56, -28, 48), (0, -14, 56)]:
        x, y = hp(dx, dy)
        cv.circle(x, y, r, C("#ffffff"))
        cv.circle(x - r * 0.3, y + r * 0.38, r * 0.55, C("#f0e2cc"), 0.65)
    cv.polygon([hp(-76, 4), hp(76, 4), hp(70, 50), hp(-70, 50)], C("#fdf3e0"))
    cv.polygon([hp(-76, 38), hp(76, 38), hp(70, 50), hp(-70, 50)], C("#e9c46a"))

    # ---------- flour puffs, sparkles, falling dust ----------
    for px_, py_, pr in [(196, 300, 34), (828, 330, 30), (238, 520, 24),
                         (796, 560, 26), (150, 700, 20), (880, 720, 22)]:
        for dx, dy, rr in [(0, 0, pr), (-pr * 0.7, 8, pr * 0.65),
                           (pr * 0.7, 8, pr * 0.65), (0, -pr * 0.5, pr * 0.6)]:
            cv.circle(px_ + dx, py_ + dy, rr, C("#ffffff"), 0.55)
    for sx, sy, sr_ in [(212, 168, 20), (824, 128, 24), (880, 452, 17),
                        (140, 452, 15), (700, 64, 14)]:
        cv.polygon([(sx, sy - sr_), (sx + sr_ * 0.28, sy - sr_ * 0.28),
                    (sx + sr_, sy), (sx + sr_ * 0.28, sy + sr_ * 0.28),
                    (sx, sy + sr_), (sx - sr_ * 0.28, sy + sr_ * 0.28),
                    (sx - sr_, sy), (sx - sr_ * 0.28, sy - sr_ * 0.28)],
                   C("#ffb703"))
    import random
    rng = random.Random(1217)
    for _ in range(130):                                       # flour motes
        x = rng.uniform(30, 994); y = rng.uniform(30, 880)
        cv.circle(x, y, rng.uniform(2.5, 6), C("#ffffff"), rng.uniform(0.25, 0.7))
    # flour handprints on the apron + counter dust
    cv.ellipse(440, 828, 16, 20, C("#ffffff"), 0.85)
    for i, dx in enumerate((-15, -5, 5, 14)):
        cv.capsule(440 + dx, 814, 440 + dx * 1.3, 790 - (i % 2) * 5, 5,
                   C("#ffffff"), 0.85)
    for fx, fy, fr in [(300, 922, 52), (724, 928, 60), (512, 940, 44)]:
        cv.ellipse(fx, fy, fr, 13, C("#ffffff"), 0.5)


def finish(cv):
    """Box-downsample 2048->1024, add a gentle vignette, encode PNG."""
    src, out = cv.px, bytearray(1024 * 1024 * 3)
    for y in range(1024):
        r0 = (2 * y) * W * 3
        r1 = r0 + W * 3
        o = y * 1024 * 3
        dy = (y - 512) / 512.0
        for x in range(1024):
            i = r0 + x * 6
            j = r1 + x * 6
            dx = (x - 512) / 512.0
            v = 1.0 - 0.16 * max(0.0, dx * dx + dy * dy - 0.55)
            out[o] = int((src[i] + src[i + 3] + src[j] + src[j + 3]) * 0.25 * v)
            out[o + 1] = int((src[i + 1] + src[i + 4] + src[j + 1] + src[j + 4]) * 0.25 * v)
            out[o + 2] = int((src[i + 2] + src[i + 5] + src[j + 2] + src[j + 5]) * 0.25 * v)
            o += 3
    raw = bytearray()
    for y in range(1024):
        raw.append(0)
        raw += out[y * 3072:(y + 1) * 3072]

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", 1024, 1024, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    path = os.environ.get("OUTPUT_PATH", "/output/entry.png")
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "wb") as f:
        f.write(png)


if __name__ == "__main__":
    canvas = Canvas()
    draw(canvas)
    finish(canvas)
