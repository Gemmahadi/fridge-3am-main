"""One Image: The Fridge at 3 A.M. — procedural PNG, pure Python stdlib.

Point of view from inside the fridge, looking out. The door has just
cracked open: a giant human face silhouette peers in through the wedge
of warm light, eyes wide. In the foreground, caught mid-secret-night-
life, a sauce bottle and a leftover container stand frozen on the
shelf, facing out — staring right back at the intruder.

No text, no collage: one frame, one joke, readable at thumbnail size.
Drawn with scanline spans at 2x and box-downsampled for smooth edges;
the PNG is encoded by hand (zlib + struct) so the program needs no
dependencies. Deterministic: same bytes on every run.
"""

import os
import struct
import zlib

S = 2            # supersample factor
W = H = 1024     # output size
CW, CH = W * S, H * S


class Canvas:
    def __init__(self):
        self.rows = [bytearray(CW * 3) for _ in range(CH)]

    def span(self, x0, x1, y, color):
        if y < 0 or y >= CH:
            return
        x0 = max(0, int(x0))
        x1 = min(CW - 1, int(x1))
        if x1 < x0:
            return
        row = self.rows[y]
        r, g, b = color
        n = x1 - x0 + 1
        row[x0 * 3:(x1 + 1) * 3] = bytes((r, g, b)) * n

    def blend_span(self, x0, x1, y, color, alpha):
        if y < 0 or y >= CH or alpha <= 0:
            return
        x0 = max(0, int(x0))
        x1 = min(CW - 1, int(x1))
        if x1 < x0:
            return
        if alpha >= 255:
            self.span(x0, x1, y, color)
            return
        row = self.rows[y]
        r, g, b = color
        ia = 255 - alpha
        for x in range(x0, x1 + 1):
            i = x * 3
            row[i] = (r * alpha + row[i] * ia) // 255
            row[i + 1] = (g * alpha + row[i + 1] * ia) // 255
            row[i + 2] = (b * alpha + row[i + 2] * ia) // 255

    def rect(self, x0, y0, x1, y1, color):
        for y in range(int(y0), int(y1) + 1):
            self.span(x0, x1, y, color)

    def blend_rect(self, x0, y0, x1, y1, color, alpha):
        for y in range(int(y0), int(y1) + 1):
            self.blend_span(x0, x1, y, color, alpha)

    def ellipse(self, cx, cy, rx, ry, color, alpha=255):
        y0 = int(cy - ry)
        y1 = int(cy + ry)
        for y in range(y0, y1 + 1):
            t = (y - cy) / ry
            if t < -1.0 or t > 1.0:
                continue
            dx = rx * (1.0 - t * t) ** 0.5
            if alpha >= 255:
                self.span(cx - dx, cx + dx, y, color)
            else:
                self.blend_span(cx - dx, cx + dx, y, color, alpha)

    def polygon(self, pts, color, alpha=255):
        ys = [p[1] for p in pts]
        y0, y1 = int(min(ys)), int(max(ys))
        n = len(pts)
        for y in range(y0, y1 + 1):
            xs = []
            for i in range(n):
                x_a, y_a = pts[i]
                x_b, y_b = pts[(i + 1) % n]
                if y_a == y_b:
                    continue
                if (y_a <= y < y_b) or (y_b <= y < y_a):
                    xs.append(x_a + (y - y_a) * (x_b - x_a) / (y_b - y_a))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                if alpha >= 255:
                    self.span(xs[i], xs[i + 1], y, color)
                else:
                    self.blend_span(xs[i], xs[i + 1], y, color, alpha)

    def rounded_rect(self, x0, y0, x1, y1, rad, color, alpha=255):
        self.rect(x0 + rad, y0, x1 - rad, y1, color) if alpha >= 255 else \
            self.blend_rect(x0 + rad, y0, x1 - rad, y1, color, alpha)
        self.rect(x0, y0 + rad, x1, y1 - rad, color) if alpha >= 255 else \
            self.blend_rect(x0, y0 + rad, x1, y1 - rad, color, alpha)
        for cx, cy in ((x0 + rad, y0 + rad), (x1 - rad, y0 + rad),
                       (x0 + rad, y1 - rad), (x1 - rad, y1 - rad)):
            self.ellipse(cx, cy, rad, rad, color, alpha)


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def draw(c):
    s = S

    # --- fridge interior: cold dark wall, vertical gradient ---
    top, bot = (23, 31, 46), (9, 12, 20)
    for y in range(CH):
        c.span(0, CW - 1, y, lerp(top, bot, y / CH))

    # faint back-wall panel seams
    for x in (210, 470):
        c.blend_rect(x * s, 0, (x + 3) * s, CH - 1, (60, 74, 96), 40)

    # vague jars on the upper-left shelf (depth, very low contrast)
    shelf_y = 300
    for jx, jw, jh in ((70, 74, 150), (168, 58, 112), (248, 84, 168)):
        c.rounded_rect(jx * s, (shelf_y - jh) * s, (jx + jw) * s,
                       shelf_y * s, 12 * s, (30, 40, 56))
        c.blend_rect(jx * s, (shelf_y - jh) * s, (jx + jw) * s,
                     (shelf_y - jh + 16) * s, (52, 64, 84), 120)
    c.rect(0, shelf_y * s, 560 * s, (shelf_y + 10) * s, (44, 56, 76))
    c.blend_rect(0, (shelf_y + 10) * s, 560 * s, (shelf_y + 42) * s,
                 (0, 0, 0), 90)

    # --- the door crack: wedge of warm light on the right ---
    # door ajar: crack narrower at top, wider at bottom
    crack_top_x, crack_bot_x = 712, 618
    for y in range(CH):
        t = y / CH
        edge = (crack_top_x + (crack_bot_x - crack_top_x) * t) * s
        # light core, brighter toward the opening (right)
        for x in range(int(edge), CW):
            u = (x - edge) / max(1, CW - edge)
            col = lerp((255, 178, 104), (255, 226, 170), u)
            c.span(x, x, y, col)
    # light spill washing leftward into the fridge (fine steps: no banding)
    for y in range(CH):
        t = y / CH
        edge = (crack_top_x + (crack_bot_x - crack_top_x) * t) * s
        spill_w = 560 * s
        x = int(edge)
        while x > edge - spill_w and x > 0:
            u = (edge - x) / spill_w          # 0 at crack, 1 far left
            alpha = int(150 * (1.0 - u) ** 1.6)
            c.blend_span(x - s + 1, x, y, (255, 186, 112), alpha)
            x -= s
    # door edge highlight line
    for y in range(CH):
        t = y / CH
        edge = (crack_top_x + (crack_bot_x - crack_top_x) * t) * s
        c.span(edge - 3 * s, edge - 1, y, (255, 232, 190))

    # --- the giant face silhouette in the crack ---
    fx, fy = 840, 392           # face centre
    frx, fry = 218, 262         # head radii
    skin = (46, 32, 30)
    rim = (255, 214, 152)
    # rim-light crescent: light copy offset toward the fridge (left)
    c.ellipse((fx - 16) * s, fy * s, frx * s, fry * s, rim)
    c.ellipse((fx - 8) * s, (fy + 4) * s, frx * s, fry * s,
              lerp(rim, skin, 0.45))
    # head
    c.ellipse(fx * s, fy * s, frx * s, fry * s, skin)
    # jaw/chin softening: darker lower mass
    c.ellipse(fx * s, (fy + 150) * s, (frx - 46) * s, 150 * s,
              (40, 28, 27))
    # ear on the fridge side
    c.ellipse((fx - frx + 6) * s, (fy + 26) * s, 34 * s, 52 * s, skin)
    c.ellipse((fx - frx + 2) * s, (fy + 26) * s, 20 * s, 36 * s,
              lerp(rim, skin, 0.55))
    # hair mass + sleepy tuft
    c.ellipse(fx * s, (fy - fry + 58) * s, (frx - 8) * s, 118 * s,
              (26, 20, 24))
    c.polygon([((fx - 60) * s, (fy - fry - 6) * s),
               ((fx - 6) * s, (fy - fry - 74) * s),
               ((fx + 44) * s, (fy - fry - 2) * s)], (26, 20, 24))
    c.polygon([((fx + 30) * s, (fy - fry - 2) * s),
               ((fx + 96) * s, (fy - fry - 52) * s),
               ((fx + 118) * s, (fy - fry + 16) * s)], (26, 20, 24))

    # eyes: big, wide, looking down-left at the food (caught!)
    eye_y = fy - 34
    for ex in (fx - 88, fx + 82):
        c.ellipse(ex * s, eye_y * s, 53 * s, 63 * s, (255, 246, 228))
        c.ellipse((ex - 16) * s, (eye_y + 19) * s, 23 * s, 27 * s,
                  (18, 13, 12))
        c.ellipse((ex - 24) * s, (eye_y + 9) * s, 8 * s, 9 * s,
                  (255, 255, 255))
    # raised brows
    for bx, tilt in ((fx - 88, -14), (fx + 82, 14)):
        c.polygon([((bx - 52) * s, (eye_y - 92 - tilt) * s),
                   ((bx + 52) * s, (eye_y - 104 + tilt) * s),
                   ((bx + 50) * s, (eye_y - 84 + tilt) * s),
                   ((bx - 50) * s, (eye_y - 74 - tilt) * s)], (22, 17, 20))
    # nose shadow + small surprised mouth
    c.polygon([((fx - 8) * s, (fy + 44) * s),
               ((fx - 34) * s, (fy + 118) * s),
               ((fx + 16) * s, (fy + 122) * s)], (36, 25, 24))
    c.ellipse((fx - 6) * s, (fy + 186) * s, 30 * s, 38 * s, (24, 16, 16))
    c.ellipse((fx - 6) * s, (fy + 196) * s, 17 * s, 20 * s, (96, 44, 44))

    # --- foreground shelf the food stands on ---
    shelf2_y = 918
    c.rect(0, shelf2_y * s, CW - 1, CH - 1, (34, 42, 58))
    c.rect(0, shelf2_y * s, CW - 1, (shelf2_y + 8) * s, (86, 96, 118))
    # warm pool of light on the shelf
    c.ellipse(560 * s, (shelf2_y + 34) * s, 400 * s, 54 * s,
              (255, 196, 128), alpha=54)
    c.ellipse(560 * s, (shelf2_y + 30) * s, 280 * s, 38 * s,
              (255, 214, 156), alpha=46)

    food = (26, 22, 30)
    food_rim = (255, 198, 132)

    # --- sauce bottle, frozen mid-meeting, facing out ---
    bx0, bx1 = 288, 448
    bcx = (bx0 + bx1) // 2
    # rim copy offset right (toward the light)
    c.rounded_rect((bx0 + 9) * s, 596 * s, (bx1 + 9) * s, shelf2_y * s,
                   46 * s, food_rim)
    c.rounded_rect(bx0 * s, 596 * s, bx1 * s, shelf2_y * s, 46 * s, food)
    # shoulders + neck + cap
    c.polygon([(bx0 * s, 640 * s), ((bcx - 34) * s, 540 * s),
               ((bcx + 34) * s, 540 * s), (bx1 * s, 640 * s)], food)
    c.rect((bcx - 34) * s, 500 * s, (bcx + 34) * s, 552 * s, food)
    c.rounded_rect((bcx - 42) * s, 452 * s, (bcx + 42) * s, 512 * s,
                   10 * s, (150, 58, 46))
    c.blend_rect((bcx + 18) * s, 452 * s, (bcx + 42) * s, 512 * s,
                 (255, 198, 132), 110)
    # label band facing the viewer
    c.rounded_rect((bx0 + 18) * s, 692 * s, (bx1 - 18) * s, 828 * s,
                   16 * s, (138, 54, 44))
    c.ellipse(bcx * s, 760 * s, 44 * s, 44 * s, (238, 220, 196))
    c.ellipse(bcx * s, 760 * s, 30 * s, 30 * s, (196, 84, 60))
    # bottle highlight streak
    c.blend_rect((bx1 - 30) * s, 620 * s, (bx1 - 18) * s, 900 * s,
                 (255, 214, 160), 42)

    # --- leftover container, lid ajar, facing out ---
    tx0, tx1 = 488, 748
    tcx = (tx0 + tx1) // 2
    c.polygon([((tx0 + 10) * s, 700 * s), ((tx1 + 10) * s, 700 * s),
               ((tx1 - 14) * s, shelf2_y * s), ((tx0 + 34) * s, shelf2_y * s)],
              food_rim)
    c.polygon([(tx0 * s, 700 * s), (tx1 * s, 700 * s),
               ((tx1 - 24) * s, shelf2_y * s), ((tx0 + 24) * s, shelf2_y * s)],
              food)
    # container body shading + label stripe
    c.blend_rect((tx0 + 30) * s, 760 * s, (tx1 - 30) * s, 792 * s,
                 (120, 140, 160), 90)
    c.blend_rect((tx1 - 56) * s, 716 * s, (tx1 - 30) * s, 900 * s,
                 (255, 214, 160), 64)
    # lid, tilted open toward the light
    c.polygon([((tx0 - 16) * s, 694 * s), ((tx1 + 24) * s, 652 * s),
               ((tx1 + 32) * s, 682 * s), ((tx0 - 8) * s, 726 * s)],
              (84, 100, 118))
    c.polygon([((tx0 - 16) * s, 694 * s), ((tx1 + 24) * s, 652 * s),
               ((tx1 + 28) * s, 666 * s), ((tx0 - 12) * s, 708 * s)],
              (150, 168, 190))
    # something green peeking from under the lid (last night's leftovers)
    c.ellipse((tcx + 88) * s, 684 * s, 58 * s, 22 * s, (96, 140, 84))
    c.ellipse((tcx + 54) * s, 674 * s, 36 * s, 19 * s, (122, 168, 100))

    # soft shadows under the food
    c.ellipse(bcx * s, (shelf2_y + 16) * s, 110 * s, 18 * s,
              (0, 0, 0), alpha=110)
    c.ellipse(tcx * s, (shelf2_y + 16) * s, 150 * s, 18 * s,
              (0, 0, 0), alpha=110)

    # vignette: darken the cold corners
    for y in range(CH):
        for x in range(0, CW, 2 * s):
            dx = (x / CW - 0.5) * 2
            dy = (y / CH - 0.5) * 2
            d = (dx * dx + dy * dy) ** 0.5
            if d > 0.92:
                a = int(min(150, (d - 0.92) * 320))
                c.blend_span(x, x + 2 * s - 1, y, (2, 3, 6), a)


def downsample(c):
    out = []
    for y in range(H):
        r0 = c.rows[2 * y]
        r1 = c.rows[2 * y + 1]
        row = bytearray(W * 3)
        for x in range(W):
            i = x * 6
            j = x * 3
            row[j] = (r0[i] + r0[i + 3] + r1[i] + r1[i + 3]) >> 2
            row[j + 1] = (r0[i + 1] + r0[i + 4] + r1[i + 1] + r1[i + 4]) >> 2
            row[j + 2] = (r0[i + 2] + r0[i + 5] + r1[i + 2] + r1[i + 5]) >> 2
        out.append(bytes(row))
    return out


def write_png(path, rows):
    raw = b"".join(b"\x00" + r for r in rows)

    def chunk(kind, data):
        body = kind + data
        return (struct.pack(">I", len(data)) + body +
                struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n" +
           chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)) +
           chunk(b"IDAT", zlib.compress(raw, 9)) +
           chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    c = Canvas()
    draw(c)
    rows = downsample(c)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    write_png(os.path.join(out_dir, "entry.png"), rows)


if __name__ == "__main__":
    main()
