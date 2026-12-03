#!/usr/bin/env python3
"""Night City wallpapers: six night-time city photographs, graded to the theme.

    python3 make_nightcity_walls.py

Each picture is fetched once from Wikimedia Commons, cropped to 1920x1080 and graded to the
Night City palette: deep black night, a cool cast in the shadows, the signs left glowing.
Writes nightcity-*.jpg next to this script plus CREDITS.md with the licence of each picture.
Needs ImageMagick and network access the first time.
"""
import os
import subprocess
import urllib.request

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "wallpapers")
W, H = 1920, 1080

# Picked from Commons by eye, for dark backgrounds with the neon in the signs, not in the face.
PHOTOS = [
    {"name": "street", "caption": "Neon Avenue",
     "url": "https://thumb.wikimedia.org/wikipedia/commons/thumb/2/29/Hong_Kong_in_the_night.jpg/"
            "1920px-Hong_Kong_in_the_night.jpg",
     "page": "https://commons.wikimedia.org/wiki/File:Hong_Kong_in_the_night.jpg",
     "license": "CC0 1.0", "author": "Wilfredo Rodríguez"},
    {"name": "crossing", "caption": "Shibuya Crossing",
     "url": "https://thumb.wikimedia.org/wikipedia/commons/thumb/c/c7/Shibuya_Crossing%2C_Tokyo%2C_"
            "Japan_%286790070270%29.jpg/1920px-Shibuya_Crossing%2C_Tokyo%2C_Japan_%286790070270%29.jpg",
     "page": "https://commons.wikimedia.org/wiki/File:Shibuya_Crossing,_Tokyo,_Japan_(6790070270).jpg",
     "license": "CC BY 2.0", "author": "yeowatzup"},
    {"name": "signs", "caption": "Dotonbori",
     "url": "https://upload.wikimedia.org/wikipedia/commons/0/03/Dotonbori_19.jpg",
     "page": "https://commons.wikimedia.org/wiki/File:Dotonbori_19.jpg",
     "license": "CC BY 2.0", "author": "Joop Dorresteijn"},
    {"name": "alley", "caption": "Kabukicho Alley",
     "url": "https://thumb.wikimedia.org/wikipedia/commons/thumb/d/dc/Colorful_neon_street_signs_in_"
            "Kabukich%C5%8D%2C_Shinjuku%2C_Tokyo.jpg/1920px-Colorful_neon_street_signs_in_Kabukich%C5%8D"
            "%2C_Shinjuku%2C_Tokyo.jpg",
     "page": "https://commons.wikimedia.org/wiki/File:Colorful_neon_street_signs_in_Kabukichō,_"
             "Shinjuku,_Tokyo.jpg",
     "license": "CC BY-SA 4.0", "author": "Basile Morin"},
    {"name": "stripes", "caption": "Signs Stacked",
     "url": "https://upload.wikimedia.org/wikipedia/commons/7/7f/Neon_2006_Tokyo_%28108121783%29.jpg",
     "page": "https://commons.wikimedia.org/wiki/File:Neon_2006_Tokyo_(108121783).jpg",
     "license": "CC BY-SA 2.0", "author": "mrhayata"},
    {"name": "avenue", "caption": "Meiji-dori",
     "url": "https://thumb.wikimedia.org/wikipedia/commons/thumb/1/1b/Neon_in_the_streets_of_Shibuya_"
            "%289412153000%29.jpg/1920px-Neon_in_the_streets_of_Shibuya_%289412153000%29.jpg",
     "page": "https://commons.wikimedia.org/wiki/File:Neon_in_the_streets_of_Shibuya_(9412153000).jpg",
     "license": "CC BY 2.0", "author": "Maarten Heerlien"},
]

# Dimmed for a dark room, a cool cast in the shadows, and the light sources bloomed last so the
# signs emit instead of sitting flat. Both gradients darken only the bottom and the frame edge,
# leaving the middle -- where the cards go -- alone.
GRADE = [
    "-colorspace", "RGB",
    "-modulate", "106,120,100",
    "(", "+clone", "-colorspace", "gray", "+level-colors", "#04070f,#ff77b6", ")",
    "-compose", "blend", "-define", "compose:args=16", "-composite",
    "-sigmoidal-contrast", "3x52%",
    "(", "-size", "1920x1080", "gradient:#ffffff-#a8a8a8", ")", "-compose", "Multiply", "-composite",
    "(", "-size", "1920x1080", "radial-gradient:#ffffff-#9c9c9c", ")", "-compose", "Multiply", "-composite",
    "(", "+clone", "-blur", "0x8", "-level", "45%,100%", ")", "-compose", "Screen", "-composite",
    "-attenuate", "0.015", "+noise", "Gaussian",
]


def main():
    os.makedirs(OUT, exist_ok=True)
    cache = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".wallpaper-source")
    os.makedirs(cache, exist_ok=True)
    made = []
    for p in PHOTOS:
        src = os.path.join(cache, p["name"] + ".jpg")
        if not os.path.exists(src):
            req = urllib.request.Request(p["url"], headers={"User-Agent": "haven-wallpapers/1.0"})
            with urllib.request.urlopen(req, timeout=90) as r, open(src, "wb") as f:
                f.write(r.read())
        out = os.path.join(OUT, "nightcity-%s.jpg" % p["name"])
        subprocess.run(["convert", src, "-auto-orient", "-resize", "%dx%d^" % (W, H),
                        "-gravity", "center", "-extent", "%dx%d" % (W, H)] + GRADE +
                       ["-strip", "-quality", "90", out], check=True)
        made.append(out)

    with open(os.path.join(OUT, "CREDITS.md"), "w") as f:
        f.write("# Wallpaper credits\n\nNight City photographs, graded to the theme.\n\n")
        for p in PHOTOS:
            f.write("- **%s** — %s, %s. %s\n" % (p["caption"], p["author"], p["license"], p["page"]))
        f.write("\nComic Book wallpapers are drawn by make-comic-walls.py, nothing borrowed.\n")

    for p in made:
        size = os.path.getsize(p)
        dims = subprocess.run(["identify", "-format", "%wx%h %m", p],
                              capture_output=True, text=True).stdout.strip()
        assert size > 40000, (p, size)
        assert dims == "1920x1080 JPEG", (p, dims)
        print("%-28s %6.0f KB  %s" % (os.path.basename(p), size / 1024, dims))


if __name__ == "__main__":
    main()
