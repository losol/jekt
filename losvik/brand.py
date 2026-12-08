# SPDX-License-Identifier: GPL-3.0-only
"""JEKT: the Losvik kommune edition of SLOOP (isod89/sloop-fm1), itself based on Felucca (hugelton/Felucca).
The one place for the names, links and colours of the edition; gen_logo.py and overlay.py read them."""

NAME = "JEKT"
# JEKT's own version (semver), next to SLOOP's: a new SLOOP raises at least the minor, a change in our layer alone the
# patch. The firmware's own version string stays SLOOP's ("SLOOP 2.8.5"): the editor and the installer read it.
VERSION = "0.1.1"
OWNER = "Losvik kommune"
TAGLINE = "Vill, vakker og nådeløs"
REPO = "losol/jekt"
SITE = "https://jekt.losol.no/"
UPSTREAM_SITE = "https://isod89.github.io/sloop-fm1/"

# the kommune's colour (the official logo) and white
TEAL = (20, 135, 161)
WHITE = (242, 242, 242)
BLACK = (0, 0, 0)

# the four tracks, from the sea: fjord (the kommune's teal, lifted for a black screen), kelp, sand, buoy
TRACKS = [(34, 166, 198), (46, 204, 150), (240, 204, 104), (255, 106, 78)]

# the screen palette that replaces CYAN (same slot, so settings stay valid both ways): five steps of the teal
PALETTE = [(2, 34, 42), (6, 66, 80), (TEAL), (60, 178, 205), (150, 224, 240)]


def hexc(c):
    return "#%02x%02x%02x" % tuple(c)


def scale(c, num, den):
    return tuple(v * num // den for v in c)
