#!/usr/bin/env python3
"""Generate Jet City launcher icons with Pillow."""
import math
import os
import sys

from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(ROOT, "res")
S = 1024


def lerp(a, b, t):
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3))


def gradient_background():
    top = (18, 21, 42)
    bottom = (49, 46, 92)
    img = Image.new("RGB", (S, S), top)
    d = ImageDraw.Draw(img)
    for y in range(S):
        t = y / (S - 1)
        d.line([(0, y), (S, y)], fill=lerp(top, bottom, t))
    return img.convert("RGBA")


def add_stars(img):
    layer = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    seed = 23
    for _ in range(80):
        seed = (seed * 16807) % 2147483647
        x = seed % S
        seed = (seed * 16807) % 2147483647
        y = 20 + (seed % 560)
        seed = (seed * 16807) % 2147483647
        r = 1 + (seed % 3)
        a = 70 + (seed % 130)
        d.ellipse((x - r, y - r, x + r, y + r), fill=(205, 220, 255, a))
    return Image.alpha_composite(img, layer)


def add_sun(img, cx, cy, r):
    glow = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(glow)
    d.ellipse((cx - r * 2.5, cy - r * 2.5, cx + r * 2.5, cy + r * 2.5), fill=(255, 120, 55, 70))
    d.ellipse((cx - r * 1.7, cy - r * 1.7, cx + r * 1.7, cy + r * 1.7), fill=(255, 155, 70, 125))
    glow = glow.filter(ImageFilter.GaussianBlur(48))
    img = Image.alpha_composite(img, glow)

    disc = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(disc)
    for i in range(18, 0, -1):
        t = i / 18
        rr = r * (0.35 + 0.65 * t)
        col = lerp((255, 238, 176), (255, 138, 62), t)
        d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), fill=col + (255,))
    return Image.alpha_composite(img, disc)


def skyline(img, base_y, color, accent, seed, scale=1.0):
    layer = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    rnd = seed
    x = -20
    while x < S + 20:
        rnd = (rnd * 16807) % 2147483647
        w = int((46 + rnd % 82) * scale)
        rnd = (rnd * 16807) % 2147483647
        h = int((80 + rnd % 270) * scale)
        top = base_y - h
        d.rectangle((x, top, x + w, S), fill=color)
        if (rnd % 5) == 0:
            d.rectangle((x + w * 0.45, top - int(46 * scale), x + w * 0.55, top), fill=color)
        # lit windows
        rnd2 = rnd
        for wy in range(top + 18, min(S - 8, top + h), 30):
            for wx in range(x + 11, x + w - 10, 23):
                rnd2 = (rnd2 * 16807) % 2147483647
                if rnd2 % 5 < 2:
                    col = accent if rnd2 % 3 else (88, 224, 208)
                    d.rectangle((wx, wy, wx + 9, wy + 14), fill=col + (185,))
        x += w + int(8 * scale)
    return Image.alpha_composite(img, layer)


def flame_shape(draw, ox, oy, length, width, rot, color):
    pts = [(-width, 0), (0, length), (width, 0), (width * 0.35, 10), (-width * 0.35, 10)]
    c, s = math.cos(rot), math.sin(rot)
    out = [(ox + x * c - y * s, oy + x * s + y * c) for x, y in pts]
    draw.polygon(out, fill=color)


def jet_layer(center, scale, angle_deg, flames=True, glow=True):
    layer = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    c = scale
    # Coordinates are for a top-down fighter pointing up, then rotated.
    body = [
        (0, -330), (24, -235), (38, -120), (48, -20), (104, 14), (330, 106),
        (360, 150), (345, 178), (118, 138), (88, 242), (152, 300), (150, 338),
        (62, 318), (44, 350), (0, 338), (-44, 350), (-62, 318), (-150, 338),
        (-152, 300), (-88, 242), (-118, 138), (-345, 178), (-360, 150), (-330, 106),
        (-104, 14), (-48, -20), (-38, -120), (-24, -235),
    ]
    lead = [(0, -322), (35, -108), (330, 112), (357, 150), (122, 128), (50, 5), (40, -100)]
    wing_l = [(-330, 110), (-352, 150), (-346, 172), (-122, 133), (-95, 40)]
    tail_l = [(-148, 300), (-150, 334), (-68, 316), (-90, 264)]
    accent = (255, 176, 58, 255)
    accent2 = (255, 95, 162, 255)

    def P(points, ox=0, oy=0, sc=c):
        return [(ox + x * sc, oy + y * sc) for x, y in points]

    ox = oy = S / 2
    # Shadow under aircraft.
    shadow = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    sd.polygon([(x + 24, y + 34) for x, y in P(body, ox, oy)], fill=(0, 0, 0, 135))
    shadow = shadow.filter(ImageFilter.GaussianBlur(22))
    layer = Image.alpha_composite(layer, shadow)
    d = ImageDraw.Draw(layer)

    # Exhaust flames behind the tail.
    if flames:
        fl = Image.new("RGBA", (S, S), (0, 0, 0, 0))
        fd = ImageDraw.Draw(fl)
        for sx in (-1, 1):
            fx, fy = ox + sx * 38 * c, oy + 342 * c
            fd.ellipse((fx - 38 * c, fy - 16 * c, fx + 38 * c, fy + 130 * c), fill=(255, 92, 36, 160))
            fd.ellipse((fx - 20 * c, fy - 10 * c, fx + 20 * c, fy + 96 * c), fill=(255, 183, 62, 220))
            fd.ellipse((fx - 10 * c, fy - 8 * c, fx + 10 * c, fy + 56 * c), fill=(255, 244, 196, 255))
        if glow:
            fl = fl.filter(ImageFilter.GaussianBlur(16))
        layer = Image.alpha_composite(layer, fl)
        d = ImageDraw.Draw(layer)

    # Outer dark silhouette and body.
    d.polygon(P(body, ox, oy), fill=(13, 18, 40, 255))
    inner = [
        (0, -318), (19, -230), (32, -118), (42, -15), (99, 22), (321, 113),
        (343, 148), (330, 161), (110, 126), (79, 238), (143, 298), (139, 317),
        (56, 301), (39, 333), (0, 321), (-39, 333), (-56, 301), (-139, 317),
        (-143, 298), (-79, 238), (-110, 126), (-330, 161), (-343, 148), (-321, 113),
        (-99, 22), (-42, -15), (-32, -118), (-19, -230),
    ]
    d.polygon(P(inner, ox, oy), fill=(210, 220, 238, 255))
    # Left wings are shaded darker for depth.
    d.polygon(P(wing_l, ox, oy), fill=(127, 143, 178, 255))
    d.polygon(P(tail_l, ox, oy), fill=(112, 128, 163, 255))
    # Leading edge highlights and wing stripes.
    d.line(P([(0, -322), (35, -108), (330, 112), (357, 150)], ox, oy), fill=(244, 248, 255, 255), width=max(4, int(10 * c)))
    d.line(P(lead[:3], ox, oy), fill=(255, 255, 255, 215), width=max(3, int(6 * c)))
    d.polygon(P([(182, 72), (330, 129), (340, 150), (190, 100)], ox, oy), fill=accent)
    d.polygon(P([(-330, 129), (-190, 100), (-182, 72), (-340, 150)], ox, oy), fill=accent2)
    # Fuselage spine and panel lines.
    d.polygon(P([(-11, -250), (11, -250), (21, 280), (-21, 280)], ox, oy), fill=(237, 242, 252, 255))
    d.line(P([(-38, -80), (38, -80)], ox, oy), fill=(110, 128, 162, 155), width=max(2, int(4 * c)))
    d.line(P([(-74, 245), (74, 245)], ox, oy), fill=(110, 128, 162, 155), width=max(2, int(4 * c)))
    # Cockpit.
    cx0, cy0 = ox, oy - 128 * c
    d.ellipse((cx0 - 24 * c, cy0 - 62 * c, cx0 + 24 * c, cy0 + 54 * c), fill=(16, 35, 66, 255), outline=(8, 12, 26, 255), width=max(2, int(5 * c)))
    d.ellipse((cx0 - 13 * c, cy0 - 44 * c, cx0 + 7 * c, cy0 + 10 * c), fill=(110, 205, 236, 255))
    # Engine nozzles.
    for sx in (-1, 1):
        ex = ox + sx * 36 * c
        ey = oy + 318 * c
        d.ellipse((ex - 17 * c, ey - 10 * c, ex + 17 * c, ey + 22 * c), fill=(21, 27, 48, 255), outline=(255, 154, 60, 255), width=max(2, int(5 * c)))

    layer = layer.rotate(angle_deg, resample=Image.BICUBIC, center=(S / 2, S / 2))
    return layer


def full_icon(foreground_only=False):
    if foreground_only:
        base = Image.new("RGBA", (S, S), (0, 0, 0, 0))
        base = add_sun(base, 655, 570, 150)
        base = Image.alpha_composite(base, jet_layer((450, 475), 0.72, -32))
        return base
    base = gradient_background()
    base = add_stars(base)
    base = add_sun(base, 610, 600, 190)
    base = skyline(base, 885, (24, 29, 58, 255), (255, 176, 58), 91, 0.78)
    base = skyline(base, 955, (13, 17, 37, 255), (255, 187, 92), 47, 1.0)
    base = Image.alpha_composite(base, jet_layer((500, 470), 0.83, -32))
    return base


def save_sizes(img, prefix, sizes):
    for density, px in sizes:
        folder = os.path.join(RES, "mipmap-" + density)
        os.makedirs(folder, exist_ok=True)
        out = img.resize((px, px), Image.LANCZOS)
        out.save(os.path.join(folder, prefix + ".png"), optimize=True)


def main():
    legacy = full_icon(False)
    foreground = full_icon(True)
    legacy_sizes = [("mdpi", 48), ("hdpi", 72), ("xhdpi", 96), ("xxhdpi", 144), ("xxxhdpi", 192)]
    fg_sizes = [("mdpi", 108), ("hdpi", 162), ("xhdpi", 216), ("xxhdpi", 324), ("xxxhdpi", 432)]
    save_sizes(legacy, "ic_launcher", legacy_sizes)
    save_sizes(foreground, "ic_launcher_foreground", fg_sizes)

    preview_dir = os.path.join(ROOT, "tools")
    os.makedirs(preview_dir, exist_ok=True)
    legacy.resize((512, 512), Image.LANCZOS).save(os.path.join(preview_dir, "icon-preview.png"), optimize=True)
    print("Icons written to", RES)


if __name__ == "__main__":
    main()
