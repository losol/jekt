#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""The pieces of the Losvik kommune logo that losvik/gen_logo.py composes, cut from the official lockup
(losvik-kommune-logo.png, from losol/losvikkommune.no) so the build needs nothing but Pillow:

  crest.png         the shield with the troll, RGBA (transparent around the shield)
  kommune-text.png  "LOSVIK / KOMMUNE", an 8-bit mask
  tagline.png       "VILL, VAKKER OG NÅDELØS", an 8-bit mask
  jekt-wordmark.png "JEKT" in the lockup's own weight (Liberation Sans Bold, metric-compatible with the
                    lockup's Helvetica Bold; SIL OFL 1.1), an 8-bit mask

Run again only when the official logo changes:  python3 losvik/art/make_art.py
"""
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
TEAL = (20, 135, 161)
FONT = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"


def tealness(im):
    """255 where the pixel is the logo's teal, 0 where it is white (the red channel runs 20..255)"""
    r = im.getchannel("R")
    return r.point(lambda v: max(0, min(255, round((255 - v) * 255 / (255 - TEAL[0])))))


def main():
    src = Image.open(HERE / "losvik-kommune-logo.png").convert("RGB")
    # the crest: white outside the shield becomes transparent (flood from the corners), the troll stays white
    box = (150, 132, 390, 410)
    crest = src.crop(box)
    out = Image.new("L", crest.size, 255)
    seed = crest.copy()
    for xy in ((0, 0), (crest.width - 1, 0), (0, crest.height - 1), (crest.width - 1, crest.height - 1)):
        ImageDraw.floodfill(seed, xy, (255, 0, 255), thresh=200)
    outside = seed.point(lambda v: 0).convert("L")
    px, sp = outside.load(), seed.load()
    for y in range(crest.height):
        for x in range(crest.width):
            px[x, y] = 255 if sp[x, y] == (255, 0, 255) else 0
    # anti-aliased edge: inside the flooded area alpha 0; on the rim, alpha follows the tealness
    alpha = ImageChops.subtract(out, outside)
    rim = ImageChops.multiply(outside.filter(__import__("PIL.ImageFilter", fromlist=["x"]).MaxFilter(3)), alpha)
    alpha = ImageChops.composite(tealness(crest), alpha, rim)
    crest.putalpha(alpha)
    crest = crest.crop(crest.getbbox())
    crest.save(HERE / "crest.png")
    tealness(src.crop((464, 147, 1034, 305))).save(HERE / "kommune-text.png")
    tealness(src.crop((464, 325, 1034, 371))).save(HERE / "tagline.png")
    f = ImageFont.truetype(FONT, 400)
    l, t, r, b = f.getbbox("JEKT")
    im = Image.new("L", (r - l + 40, b - t), 0)
    d = ImageDraw.Draw(im)
    x = -l
    for ch in "JEKT":                                     # a little letter-spacing, as a wordmark
        d.text((x, -t), ch, font=f, fill=255)
        x += f.getlength(ch) + 12
    im.crop(im.getbbox()).save(HERE / "jekt-wordmark.png")
    for n in ("crest.png", "kommune-text.png", "tagline.png", "jekt-wordmark.png"):
        print(n, Image.open(HERE / n).size)


if __name__ == "__main__":
    main()
