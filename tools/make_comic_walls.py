#!/usr/bin/env python3
"""Comic-book wallpapers for the Comic Book theme.

Draws six 1920x1080 backgrounds with ImageMagick: halftone dots, webs, starbursts and
gutter bands, all in the theme's red / blue / yellow / ink. Originals, so nothing is
lifted from a comic. Run from anywhere: python3 make_comic_walls.py
"""
import math
import os
import random
import subprocess

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "wallpapers")
W, H = 1920, 1080
INK = "#101014"


def run(args):
    subprocess.run(args, check=True, capture_output=True)


def dots(cx, cy, spacing, rmax, reach, colour, opacity=1.0, size=(W, H), box=None):
    """Halftone grid: dots shrink with the distance from (cx, cy), the way a screen fades out.

    box=(x0, y0, x1, y1) keeps the screen inside one panel, so it cannot bleed over a gutter.
    """
    out = ["push graphic-context", "fill '%s'" % colour,
           "stroke-opacity 0", "fill-opacity %.2f" % opacity]
    x0, y0, x1, y1 = box or (0, 0, size[0], size[1])
    y = y0
    while y < y1:
        x = x0
        while x < x1:
            d = math.hypot(x - cx, y - cy)
            r = rmax * max(0.0, 1.0 - d / reach) ** 1.7      # a linear ramp leaves a visible arc
            if r > 0.4:
                out.append("circle %.1f,%.1f %.1f,%.1f" % (x, y, x + r, y))
            x += spacing
        y += spacing
    out.append("pop graphic-context")
    return " ".join(out)


def rays(cx, cy, count, colour, width, length=2600, phase=0.0, spread=0.35):
    """Speed lines: wedges out from a point."""
    out = ["push graphic-context", "fill '%s'" % colour, "stroke-opacity 0"]
    for i in range(count):
        a = phase + i * 2 * math.pi / count
        spread = math.pi / count * spread
        out.append("polygon %.1f,%.1f %.1f,%.1f %.1f,%.1f" % (
            cx, cy,
            cx + length * math.cos(a - spread), cy + length * math.sin(a - spread),
            cx + length * math.cos(a + spread), cy + length * math.sin(a + spread)))
    out.append("pop graphic-context")
    return " ".join(out)


def web(cx, cy, rings, spokes, rmax, colour, width):
    """Concentric rings plus radial spokes: the corner-of-the-page web."""
    out = ["push graphic-context", "fill none", "stroke '%s'" % colour,
           "stroke-width %d" % width]
    step = rmax / rings
    for i in range(1, rings + 1):
        out.append("circle %.1f,%.1f %.1f,%.1f" % (cx, cy, cx + step * i, cy))
    for i in range(spokes):
        a = i * 2 * math.pi / spokes + 0.1
        out.append("line %.1f,%.1f %.1f,%.1f" % (
            cx, cy, cx + rmax * math.cos(a), cy + rmax * math.sin(a)))
    out.append("pop graphic-context")
    return " ".join(out)


def star(cx, cy, points, r_out, r_in, fill, stroke, width, phase=-math.pi / 2):
    out = ["push graphic-context", "fill '%s'" % fill, "stroke '%s'" % stroke,
           "stroke-width %d" % width, "stroke-linejoin round"]
    pts = []
    for i in range(points * 2):
        r = r_out if i % 2 == 0 else r_in
        a = phase + i * math.pi / points
        pts.append("%.1f,%.1f" % (cx + r * math.cos(a), cy + r * math.sin(a)))
    out.append("polygon " + " ".join(pts))
    out.append("pop graphic-context")
    return " ".join(out)


def skyline(colour, window, seed=7):
    """Ink skyline along the bottom edge, lit windows punched in."""
    rnd = random.Random(seed)
    out = ["push graphic-context", "fill '%s'" % colour, "stroke-opacity 0"]
    blocks, x = [], -30
    while x < W:
        w, h = rnd.randint(90, 170), rnd.randint(140, 380)
        blocks.append((x, w, h))
        out.append("rectangle %d,%d %d,%d" % (x, H - h, x + w, H))
        x += w + rnd.randint(10, 40)
    out.append("pop graphic-context")
    out.append("push graphic-context fill '%s' stroke-opacity 0 fill-opacity 0.8" % window)
    for bx, bw, bh in blocks:
        for wy in range(H - bh + 24, H - 18, 46):
            for wx in range(bx + 16, bx + bw - 18, 34):
                out.append("rectangle %d,%d %d,%d" % (wx, wy, wx + 12, wy + 18))
    out.append("pop graphic-context")
    return " ".join(out)


def build(name, base, draws, quality=88):
    """base: an IM -size/-gradient argument list; draws: MVG strings layered over it.

    The draws travel in a file read as an MVG image and composited, because a full-screen
    halftone is far longer than one command-line argument, and this ImageMagick's security
    policy refuses -draw @file.
    """
    path = os.path.join(OUT, name + ".jpg")
    mvg = path + ".mvg"
    with open(mvg, "w") as f:
        f.write("\n".join(draws))
    try:
        run(["convert", "-size", "%dx%d" % (W, H)] + base +
            ["(", "-background", "none", "-size", "%dx%d" % (W, H), "mvg:" + mvg, ")",
             "-composite", "-strip", "-quality", str(quality), path])
    finally:
        if os.path.exists(mvg):
            os.remove(mvg)
    return path


def main():
    os.makedirs(OUT, exist_ok=True)
    made = []

    # 1. Web over a red field, dots fading into the bottom-left corner.
    made.append(build("comic-web", ["radial-gradient:#f0524f-#6d0000"], [
        dots(0, H, 20, 6.5, 1250, INK, 0.32),
        web(W, 0, 9, 14, 2300, INK, 9),
    ]))

    # 2. Blue sky over an ink skyline, white screen fading in from the top-left.
    made.append(build("comic-sky", ["radial-gradient:#63b0f5-#10305f"], [
        dots(0, 0, 16, 9.5, 1500, "#ffffff", 0.30),
        skyline(INK, "#ffd400"),
    ]))

    # 3. Starburst off the left edge, so the centre of the screen stays calm.
    made.append(build("comic-pow", ["radial-gradient:#ffe14d-#f0ad00"], [
        dots(W, 0, 19, 7, 1300, "#e23636", 0.5),
        rays(-120, H * 0.5, 20, "#ffd400", 40, spread=0.3),
        star(-60, H * 0.5, 14, 430, 230, "#e23636", INK, 14),
        star(-60, H * 0.5, 12, 210, 120, "#ffd400", INK, 10),
    ]))

    # 4. Ben-Day paper: cream, red screen from the left, blue from the right, printed frame.
    made.append(build("comic-paper", ["xc:#fff8e6"], [
        dots(60, 60, 26, 5.0, 900, "#e23636", 0.55, box=(60, 60, 900, H - 60)),
        dots(W - 60, H - 60, 26, 5.0, 900, "#1450a3", 0.5, box=(1020, 60, W - 60, H - 60)),
        "push graphic-context fill none stroke '%s' stroke-width 26 rectangle 40,40 %d,%d pop graphic-context"
        % (INK, W - 40, H - 40),
    ], quality=90))

    # 5. Magenta, web sweeping in from past the bottom-left corner, white screen from the top-right.
    made.append(build("comic-halftone", ["radial-gradient:#ff7ab8-#5b1470"], [
        dots(W, 0, 17, 8.5, 1450, "#ffffff", 0.24),
        web(-260, H + 260, 8, 12, 2900, INK, 7),
    ]))

    # 6. Slanted panels with gutters, the layout of a comic page. The screens stay inside
    #    the outer panels, well clear of the gutters that run through the middle.
    made.append(build("comic-panels", ["xc:#fff8e6"], [
        "push graphic-context fill '#e23636' stroke '%s' stroke-width 22 polygon 0,0 560,0 400,%d 0,%d pop graphic-context" % (INK, H, H),
        "push graphic-context fill '#ffd400' stroke '%s' stroke-width 22 polygon 620,0 1300,0 1140,%d 760,%d pop graphic-context" % (INK, H, H),
        "push graphic-context fill '#1450a3' stroke '%s' stroke-width 22 polygon 1360,0 %d,0 %d,%d 1300,%d pop graphic-context" % (INK, W, W, H, H),
        dots(0, H, 24, 6, 420, INK, 0.4, box=(0, 40, 330, H - 40)),
        dots(W, H, 24, 6, 420, "#ffffff", 0.26, box=(1520, 40, W, H - 40)),
    ], quality=90))

    # Self-check: every file exists, is a real JPEG at the TV's size, and is not empty.
    for p in made:
        size = os.path.getsize(p)
        dims = subprocess.run(["identify", "-format", "%wx%h %m", p],
                              capture_output=True, text=True).stdout.strip()
        assert size > 40000, (p, size)
        assert dims == "1920x1080 JPEG", (p, dims)
        print("%-28s %6.0f KB  %s" % (os.path.basename(p), size / 1024, dims))


if __name__ == "__main__":
    main()
