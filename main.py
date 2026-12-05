#!/usr/bin/env python3
"""Draw one very cute puppy, entirely with Python's standard library.

The picture is painted at twice its final size with simple filled shapes
(ellipses, capsules, polygons and hearts), then averaged down.  That tiny
supersampling step gives every ear, eye and paw a soft anti-aliased edge
without needing any imaging library.
"""

import binascii
import math
import os
import struct
import zlib

W = H = 800
SS = 2
PW, PH = W * SS, H * SS
pixels = bytearray(PW * PH * 3)


def blend(x, y, color, alpha=1.0):
    if 0 <= x < PW and 0 <= y < PH:
        i = (y * PW + x) * 3
        if alpha >= 1.0:
            pixels[i:i + 3] = bytes(color)
        else:
            inv = 1.0 - alpha
            pixels[i] = int(pixels[i] * inv + color[0] * alpha)
            pixels[i + 1] = int(pixels[i + 1] * inv + color[1] * alpha)
            pixels[i + 2] = int(pixels[i + 2] * inv + color[2] * alpha)


def ellipse(cx, cy, rx, ry, color, angle=0.0, alpha=1.0):
    cx, cy, rx, ry = cx * SS, cy * SS, rx * SS, ry * SS
    reach = max(rx, ry) + 2
    ca, sa = math.cos(angle), math.sin(angle)
    x0, x1 = int(cx - reach), int(cx + reach) + 1
    y0, y1 = int(cy - reach), int(cy + reach) + 1
    for y in range(max(0, y0), min(PH, y1)):
        dy = y - cy
        for x in range(max(0, x0), min(PW, x1)):
            dx = x - cx
            u = (dx * ca + dy * sa) / rx
            v = (-dx * sa + dy * ca) / ry
            if u * u + v * v <= 1.0:
                blend(x, y, color, alpha)


def circle(cx, cy, r, color, alpha=1.0):
    ellipse(cx, cy, r, r, color, alpha=alpha)


def polygon(points, color, alpha=1.0):
    pts = [(x * SS, y * SS) for x, y in points]
    x0 = max(0, int(min(p[0] for p in pts)))
    x1 = min(PW, int(max(p[0] for p in pts)) + 1)
    y0 = max(0, int(min(p[1] for p in pts)))
    y1 = min(PH, int(max(p[1] for p in pts)) + 1)
    for y in range(y0, y1):
        for x in range(x0, x1):
            inside = False
            j = len(pts) - 1
            for i in range(len(pts)):
                xi, yi = pts[i]
                xj, yj = pts[j]
                if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi:
                    inside = not inside
                j = i
            if inside:
                blend(x, y, color, alpha)


def capsule(x1, y1, x2, y2, width, color, alpha=1.0):
    x1, y1, x2, y2, width = x1 * SS, y1 * SS, x2 * SS, y2 * SS, width * SS
    pad = width / 2 + 2
    lo_x, hi_x = int(min(x1, x2) - pad), int(max(x1, x2) + pad) + 1
    lo_y, hi_y = int(min(y1, y2) - pad), int(max(y1, y2) + pad) + 1
    vx, vy = x2 - x1, y2 - y1
    length2 = vx * vx + vy * vy or 1.0
    for y in range(max(0, lo_y), min(PH, hi_y)):
        for x in range(max(0, lo_x), min(PW, hi_x)):
            t = max(0.0, min(1.0, ((x - x1) * vx + (y - y1) * vy) / length2))
            dx, dy = x - (x1 + t * vx), y - (y1 + t * vy)
            if dx * dx + dy * dy <= (width / 2) ** 2:
                blend(x, y, color, alpha)


def polyline(points, width, color, alpha=1.0):
    for a, b in zip(points, points[1:]):
        capsule(a[0], a[1], b[0], b[1], width, color, alpha)


def arc(cx, cy, rx, ry, start, end, width, color, alpha=1.0):
    steps = max(12, int(abs(end - start) * 28))
    pts = []
    for i in range(steps + 1):
        a = start + (end - start) * i / steps
        pts.append((cx + rx * math.cos(a), cy + ry * math.sin(a)))
    polyline(pts, width, color, alpha)


def heart(cx, cy, size, color, alpha=1.0):
    circle(cx - size * 0.42, cy - size * 0.22, size * 0.46, color, alpha)
    circle(cx + size * 0.42, cy - size * 0.22, size * 0.46, color, alpha)
    polygon([(cx - size * 0.82, cy - size * 0.05),
             (cx + size * 0.82, cy - size * 0.05),
             (cx, cy + size * 0.95)], color, alpha)


def background():
    top, bottom = (255, 233, 205), (196, 238, 220)
    for y in range(PH):
        t = y / (PH - 1)
        row = bytes(int(top[i] * (1 - t) + bottom[i] * t) for i in range(3))
        pixels[y * PW * 3:(y + 1) * PW * 3] = row * PW
    # Dreamy bokeh and a warm sun glow behind the puppy.
    circle(400, 350, 330, (255, 248, 220), 0.55)
    circle(400, 350, 255, (255, 251, 232), 0.55)
    for x, y, r, a in [(92, 120, 34, .35), (150, 250, 18, .3), (690, 150, 42, .32),
                       (725, 300, 20, .3), (650, 82, 16, .35), (70, 430, 22, .25)]:
        circle(x, y, r, (255, 255, 255), a)
    # Clouds.
    for cx, cy, s in [(118, 92, 1.0), (682, 104, 0.9)]:
        for dx, dy, rx, ry in [(-48, 8, 52, 27), (0, -12, 58, 36), (50, 8, 50, 26)]:
            ellipse(cx + dx * s, cy + dy * s, rx * s, ry * s, (255, 255, 255), alpha=0.92)
    # Meadow.
    ellipse(400, 850, 560, 190, (139, 214, 151))
    ellipse(400, 875, 560, 185, (104, 196, 126))
    ellipse(400, 742, 255, 42, (83, 166, 104), alpha=0.35)  # soft shadow


def flowers():
    spots = [(72, 706, (255, 126, 165)), (132, 748, (255, 205, 86)),
             (665, 720, (255, 126, 165)), (728, 758, (176, 140, 255)),
             (205, 770, (255, 255, 255)), (590, 775, (255, 205, 86)),
             (45, 640, (176, 140, 255)), (752, 648, (255, 255, 255))]
    for x, y, colour in spots:
        capsule(x, y + 8, x, y + 28, 4, (62, 150, 82))
        for dx, dy in [(0, -11), (-11, 0), (11, 0), (-8, 9), (8, 9)]:
            circle(x + dx, y + dy, 9, colour)
        circle(x, y, 7, (255, 224, 92))


def puppy():
    outline = (146, 88, 48)
    fur = (250, 199, 116)
    fur_light = (255, 226, 169)
    cream = (255, 244, 219)
    ear = (176, 104, 57)
    ear_dark = (143, 78, 42)

    # A plump wagging tail peeking out low on the right, behind the body.
    ellipse(590, 690, 78, 34, outline, angle=-0.55)
    ellipse(590, 688, 70, 27, fur, angle=-0.55)
    ellipse(638, 660, 30, 22, cream, angle=-0.55)

    # Body and belly.
    ellipse(400, 628, 178, 150, outline)
    ellipse(400, 624, 170, 143, fur)
    ellipse(400, 650, 104, 105, cream)

    # Big floppy ears, drawn before the head so they tuck behind it.
    for side in (-1, 1):
        cx = 400 + side * 198
        ellipse(cx, 398, 84, 188, outline, angle=side * 0.24)
        ellipse(cx, 395, 76, 180, ear, angle=side * 0.24)
        ellipse(cx + side * 10, 425, 44, 128, ear_dark, angle=side * 0.24, alpha=0.5)
        ellipse(cx + side * 16, 430, 30, 104, (232, 164, 116), angle=side * 0.24, alpha=0.85)
        # A few soft fur strokes down each ear.
        for i in range(3):
            arc(cx + side * (2 + i * 14), 360 + i * 46, 30, 58,
                math.pi * 0.15, math.pi * 0.75, 5, ear_dark, 0.35)

    # Oversized round head: the main source of the "aww".
    ellipse(400, 382, 232, 212, outline)
    ellipse(400, 378, 224, 204, fur)
    ellipse(400, 330, 190, 150, fur_light, alpha=0.45)
    # A caramel patch over the puppy's left eye for character.
    ellipse(508, 356, 88, 96, (222, 145, 76), angle=-0.25, alpha=0.85)
    # One little curl of hair, drawn as a tapering spiral of strokes.
    arc(402, 176, 46, 34, math.pi * 0.95, math.pi * 2.15, 26, fur)
    arc(408, 170, 30, 22, math.pi * 1.0, math.pi * 2.3, 18, fur_light)
    arc(414, 166, 16, 12, math.pi * 1.05, math.pi * 2.45, 11, fur)

    # Muzzle.
    ellipse(400, 492, 122, 88, (232, 190, 139))
    ellipse(400, 488, 116, 83, cream)

    # Huge glossy eyes.
    for side in (-1, 1):
        cx = 400 + side * 94
        ellipse(cx, 388, 47, 58, (74, 42, 28))
        ellipse(cx, 392, 41, 52, (43, 26, 24))
        circle(cx - 14, 366, 15, (255, 255, 255))
        circle(cx + 13, 405, 8, (255, 255, 255), 0.95)
        circle(cx + 16, 360, 5, (255, 255, 255), 0.9)
        # Lashes and a gentle brow.
        for i, lift in enumerate((0, 7, 13)):
            capsule(cx + side * (36 + i * 3), 352 + lift,
                    cx + side * (56 + i * 4), 338 + lift, 7, (74, 42, 28))
        arc(cx, 330, 48, 30, math.pi * 1.12, math.pi * 1.82, 8, (146, 88, 48), 0.8)

    # Rosy cheeks and freckles.
    ellipse(268, 478, 48, 28, (255, 145, 160), alpha=0.55)
    ellipse(532, 478, 48, 28, (255, 145, 160), alpha=0.55)
    for x, y in [(330, 478), (348, 492), (470, 478), (452, 492)]:
        circle(x, y, 4, (196, 132, 82), 0.8)

    # Nose, smiling mouth and a happy tongue.
    ellipse(400, 458, 37, 27, (74, 42, 38))
    ellipse(388, 449, 13, 8, (255, 255, 255), angle=-0.4, alpha=0.75)
    capsule(400, 482, 400, 498, 7, (120, 70, 48))
    arc(372, 492, 30, 24, 0.15, math.pi * 0.92, 8, (120, 70, 48))
    arc(428, 492, 30, 24, math.pi * 0.08, math.pi - 0.15, 8, (120, 70, 48))
    ellipse(400, 530, 27, 36, (238, 112, 141))
    ellipse(400, 527, 22, 31, (255, 143, 168))
    capsule(400, 510, 400, 548, 5, (226, 96, 128), 0.8)
    ellipse(390, 518, 7, 12, (255, 205, 218), angle=0.25, alpha=0.8)

    # A coral collar with a heart tag, sitting under the chin.
    arc(400, 548, 150, 72, math.pi * 0.12, math.pi * 0.88, 30, (232, 84, 105))
    arc(400, 548, 150, 72, math.pi * 0.12, math.pi * 0.88, 30, (255, 112, 132), 0.0)
    for a in (0.35, 0.65, 0.95, 1.25, 1.55, 1.85, 2.15, 2.45, 2.75):
        circle(400 + 150 * math.cos(a), 548 + 72 * math.sin(a), 6,
               (255, 255, 255), 0.85)
    heart(400, 640, 28, (255, 190, 64))
    heart(400, 638, 21, (255, 214, 96))

    # Tiny front paws tucked either side of the heart tag.
    for side in (-1, 1):
        cx = 400 + side * 122
        ellipse(cx, 664, 44, 56, outline, angle=side * -0.18)
        ellipse(cx, 661, 38, 50, fur_light, angle=side * -0.18)
        ellipse(cx, 678, 19, 15, (255, 157, 173))
        for dx in (-20, 0, 20):
            circle(cx + dx, 652 - abs(dx) // 5, 8, (255, 157, 173))

    # Feet with pink toe beans.
    for side in (-1, 1):
        cx = 400 + side * 142
        ellipse(cx, 744, 76, 42, outline, angle=side * 0.10)
        ellipse(cx, 741, 69, 36, fur_light, angle=side * 0.10)
        ellipse(cx, 748, 27, 18, (255, 157, 173))
        for dx in (-38, -13, 13, 38):
            circle(cx + dx, 724 - (8 if abs(dx) < 20 else 0), 10, (255, 157, 173))


def butterfly_and_hearts():
    # A butterfly has just landed on the left ear.
    cx, cy = 205, 222
    ellipse(cx - 30, cy - 18, 34, 22, (178, 132, 255), angle=-0.55)
    ellipse(cx + 30, cy - 18, 34, 22, (255, 143, 196), angle=0.55)
    ellipse(cx - 24, cy + 16, 27, 18, (255, 183, 220), angle=0.5)
    ellipse(cx + 24, cy + 16, 27, 18, (196, 166, 255), angle=-0.5)
    for dx, dy in [(-34, -22), (34, -22), (-24, 14), (24, 14)]:
        circle(cx + dx, cy + dy, 6, (255, 255, 255), 0.9)
    capsule(cx, cy - 28, cx, cy + 30, 13, (92, 62, 110))
    circle(cx, cy - 34, 11, (92, 62, 110))
    capsule(cx - 3, cy - 42, cx - 24, cy - 62, 5, (92, 62, 110))
    capsule(cx + 3, cy - 42, cx + 24, cy - 62, 5, (92, 62, 110))
    circle(cx - 26, cy - 64, 6, (255, 143, 196))
    circle(cx + 26, cy - 64, 6, (178, 132, 255))

    # Little four-point sparkles around the puppy.
    for cx, cy, s in [(96, 352, 17), (706, 386, 20), (636, 238, 14), (168, 150, 12)]:
        polygon([(cx, cy - s), (cx + s * 0.28, cy - s * 0.28), (cx + s, cy),
                 (cx + s * 0.28, cy + s * 0.28), (cx, cy + s),
                 (cx - s * 0.28, cy + s * 0.28), (cx - s, cy),
                 (cx - s * 0.28, cy - s * 0.28)], (255, 205, 86), 0.95)

    heart(112, 520, 22, (255, 112, 146), 0.9)
    heart(690, 492, 27, (255, 112, 146), 0.9)
    heart(642, 590, 16, (255, 157, 173), 0.9)
    heart(150, 612, 15, (255, 157, 173), 0.9)


def downsample():
    out = bytearray(W * H * 3)
    for y in range(H):
        for x in range(W):
            total = [0, 0, 0]
            for dy in range(SS):
                base = ((y * SS + dy) * PW + x * SS) * 3
                for dx in range(SS):
                    i = base + dx * 3
                    total[0] += pixels[i]
                    total[1] += pixels[i + 1]
                    total[2] += pixels[i + 2]
            j = (y * W + x) * 3
            out[j:j + 3] = bytes(v // (SS * SS) for v in total)
    return bytes(out)


def write_png(path, rgb):
    def chunk(kind, data):
        return (struct.pack(">I", len(data)) + kind + data +
                struct.pack(">I", binascii.crc32(kind + data) & 0xFFFFFFFF))

    raw = b"".join(b"\x00" + rgb[y * W * 3:(y + 1) * W * 3] for y in range(H))
    png = (b"\x89PNG\r\n\x1a\n" +
           chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)) +
           chunk(b"IDAT", zlib.compress(raw, 9)) +
           chunk(b"IEND", b""))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as fh:
        fh.write(png)
    os.chmod(path, 0o644)


def main():
    background()
    puppy()
    butterfly_and_hearts()
    flowers()
    write_png("/output/entry.png", downsample())


if __name__ == "__main__":
    main()
