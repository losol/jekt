#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""The JEKT logo: Losvik kommune's crest and name, the JEKT wordmark, and four waves in the four tracks'
colours (after SLOOP's four-colour sail). Stands in for tools/gen_logo.py (same command line, same names in
the header, so firmware/src/splash.c is used as it is):

  gen_logo.py OUT.h          firmware boot splash (RLE, 16-colour palette, RGB565)
  gen_logo.py --assets DIR   sloop-logo.svg / .png, sloop-icon.svg / .png, sloop-splash.png (upstream's file
                             names: web/make_site.py and the docs read them), jekt-logo-light.png
  gen_logo.py --icons DIR    icon-192.png, icon-512.png, icon-maskable-512.png (the web app)
  gen_logo.py --repo DIR     jekt-logo.png, jekt-logo-light.png, jekt-splash.png, jekt-icon.png (losvik/logo, for the README)
"""
import base64
import io
import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import brand  # noqa: E402

ART = HERE / "art"
TEAL, WHITE, BLACK = brand.TEAL, brand.WHITE, brand.BLACK
WAVES = [TEAL] + brand.TRACKS[1:]                 # (the splash palette holds five colours: the first wave is the crest's)


def crest(h):
    """the shield h pixels high, RGBA"""
    im = Image.open(ART / "crest.png")
    return im.resize((round(im.width * h / im.height), h), Image.LANCZOS)


def mask(name, w, colour):
    m = Image.open(ART / name)
    m = m.resize((w, round(m.height * w / m.width)), Image.LANCZOS)
    im = Image.new("RGBA", m.size, tuple(colour) + (0,))
    im.putalpha(m)
    return im


def waves(w, h, cycles=4.0, ss=4):
    """four waves, one above the other, each a track's colour"""
    im = Image.new("RGBA", (w * ss, h * ss), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    band = h * ss / 4
    lw = max(1, round(band * 0.42))
    for i, c in enumerate(WAVES):
        y0 = band * (i + 0.5)
        pts = [(x, y0 + band * 0.26 * math.sin(2 * math.pi * (x / (w * ss) * cycles + i * 0.25))) for x in range(0, w * ss + 1, ss)]
        d.line(pts, fill=tuple(c) + (255,), width=lw, joint="curve")
    return im.resize((w, h), Image.LANCZOS)


def paste(im, piece, x, y):
    im.alpha_composite(piece, (round(x), round(y)))


def lockup(W, H, bg, fg, k):
    """the horizontal logo: crest, JEKT, LOSVIK KOMMUNE, the waves. k: pixels per unit (the design is 760 x 260)"""
    im = Image.new("RGBA", (W, H), tuple(bg) + (255,))
    c = crest(round(220 * k))
    paste(im, c, 20 * k, (H - c.height) / 2)
    x = 20 * k + c.width + 36 * k
    w = mask("jekt-wordmark.png", round(330 * k), fg)
    paste(im, w, x, 22 * k)
    t = mask("kommune-text.png", round(330 * k), TEAL)
    paste(im, t, x, 22 * k + w.height + 16 * k)
    if W >= 760 * k:
        paste(im, waves(round(110 * k), round(196 * k), cycles=1.0), x + 330 * k + 30 * k, 32 * k)
    return im.convert("RGB")


def icon(S, pad=0.12):
    """the app icon: the crest on black"""
    im = Image.new("RGBA", (S, S), BLACK + (255,))
    c = crest(round(S * (1 - 2 * pad)))
    paste(im, c, (S - c.width) / 2, (S - c.height) / 2)
    return im.convert("RGB")


SPLASH_BUDGET = 4635       # bytes of RLE in SLOOP 2.8.5's own splash: the flash is full (tools/build.py falls back
                           # to a text logo when it overflows), so ours may not be larger


def splash():
    """the boot screen's logo, cropped to what is drawn (splash.c centres it; every blank row costs 15 bytes):
    crest, JEKT, LOSVIK KOMMUNE, the waves. The kommune's motto does not fit SPLASH_BUDGET; it is on the ABOUT page"""
    im = Image.new("RGBA", (240, 188), BLACK + (255,))
    c = crest(104)
    paste(im, c, 6, 0)
    x = 6 + c.width + 12
    w = 240 - x - 6
    j = mask("jekt-wordmark.png", w, WHITE)
    paste(im, j, x, 2)
    paste(im, mask("kommune-text.png", w, TEAL), x, 2 + j.height + 10)
    paste(im, waves(228, 34), 6, 112)
    im = im.convert("RGB")
    return im.crop(im.getbbox())


def rgb565(c):
    r, g, b = c
    return ((r >> 3) << 11) | ((g >> 2) << 5) | (b >> 3)


def splash_header(path):
    im = splash()
    SPLASH_W, SPLASH_H = im.size
    cols = [BLACK]                                    # black, and each logo colour at half and full (upstream has
    for c in [WHITE] + WAVES:                         # three steps; two make shorter runs)
        cols += [tuple(round(v * f) for v in c) for f in (1 / 2, 1.0)]
    cols += [BLACK] * (16 - len(cols))
    src, px, cache = im.tobytes(), [], {}
    for i in range(0, len(src), 3):
        p = (src[i], src[i + 1], src[i + 2])
        if p not in cache:
            cache[p] = min(range(11), key=lambda k: sum((p[j] - cols[k][j]) ** 2 for j in range(3)))
        px.append(cache[p])
    rle = bytearray()                                 # (run - 1) << 4 | index, runs of 1..16 (splash.c)
    i = 0
    while i < len(px):
        j = i
        while j < len(px) and px[j] == px[i] and j - i < 16:
            j += 1
        rle.append(((j - i - 1) << 4) | px[i])
        i = j
    if len(rle) > SPLASH_BUDGET:
        sys.exit(f"logo: the JEKT splash is {len(rle)} B, over the {SPLASH_BUDGET} B of upstream's: make it simpler")
    L = ["/* generated by losvik/gen_logo.py: the JEKT boot splash (the names are upstream's: splash.c) */",
         "#pragma once", "#include <stdint.h>",
         f"#define SLOOP_SPLASH_W {SPLASH_W}", f"#define SLOOP_SPLASH_H {SPLASH_H}",
         "static const uint16_t SLOOP_SPLASH_PAL[16] = {" + ", ".join(f"0x{rgb565(c):04X}" for c in cols) + "};",
         f"static const uint8_t SLOOP_SPLASH_RLE[{len(rle)}] = {{"]
    for k in range(0, len(rle), 24):
        L.append("    " + ", ".join(str(b) for b in rle[k:k + 24]) + ",")
    L.append("};")
    Path(path).write_text("\n".join(L) + "\n")
    print(f"logo: JEKT splash {SPLASH_W}x{SPLASH_H}, {len(rle)} B RLE -> {path}")


def svg(im, label):
    """the logo as an SVG that carries the PNG (the crest exists only as a bitmap); the first <rect> is the
    ground, which the installer page makes transparent"""
    buf = io.BytesIO()
    im.save(buf, "PNG", optimize=True)
    W, H = im.size
    return (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 {W} {H}" '
            f'width="{W}" height="{H}" role="img" aria-label="{label}">\n<rect width="{W}" height="{H}" fill="#000"/>\n'
            f'<image width="{W}" height="{H}" href="data:image/png;base64,{base64.b64encode(buf.getvalue()).decode()}"/>\n</svg>\n')


def inline_svg():
    """the logo for the editor's corner: the horizontal lockup without its waves, the PNG in an SVG"""
    im = lockup(1300, 520, BLACK, WHITE, 2.0)
    buf = io.BytesIO()
    im.save(buf, "PNG", optimize=True)
    return (f'<svg viewBox="0 0 {im.width} {im.height}" role="img" aria-hidden="true"><image width="{im.width}" '
            f'height="{im.height}" href="data:image/png;base64,{base64.b64encode(buf.getvalue()).decode()}"/></svg>')


def assets(out):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    label = f"{brand.NAME} - {brand.OWNER}"
    (out / "sloop-logo.svg").write_text(svg(lockup(760, 260, BLACK, WHITE, 1.0), label))
    (out / "sloop-icon.svg").write_text(svg(icon(240), label))
    lockup(1520, 520, BLACK, WHITE, 2.0).save(out / "sloop-logo.png")
    lockup(1520, 520, (255, 255, 255), (16, 24, 28), 2.0).save(out / "jekt-logo-light.png")
    icon(512).save(out / "sloop-icon.png")
    sp = splash()
    sp.resize((sp.width * 2, sp.height * 2), Image.NEAREST).save(out / "sloop-splash.png")
    print(f"logo: JEKT assets in {out}")


def repo(out):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    lockup(1520, 520, BLACK, WHITE, 2.0).save(out / "jekt-logo.png", optimize=True)
    lockup(1520, 520, (255, 255, 255), (16, 24, 28), 2.0).save(out / "jekt-logo-light.png", optimize=True)
    icon(512).save(out / "jekt-icon.png", optimize=True)
    sp = splash()
    sp.resize((sp.width * 2, sp.height * 2), Image.NEAREST).save(out / "jekt-splash.png", optimize=True)
    print(f"logo: JEKT files for the repository in {out}")


def icons(out):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    icon(192).save(out / "icon-192.png")
    icon(512).save(out / "icon-512.png")
    icon(512, pad=0.2).save(out / "icon-maskable-512.png")      # (the mask's safe zone)
    print(f"logo: JEKT web icons in {out}")


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--assets":
        assets(sys.argv[2])
    elif len(sys.argv) == 3 and sys.argv[1] == "--icons":
        icons(sys.argv[2])
    elif len(sys.argv) == 3 and sys.argv[1] == "--repo":
        repo(sys.argv[2])
    elif len(sys.argv) == 2:
        splash_header(sys.argv[1])
    else:
        sys.exit(__doc__)
