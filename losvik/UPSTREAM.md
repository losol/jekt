# JEKT and upstream

JEKT stands on two pairs of shoulders:

- **SLOOP** by isod89 – <https://github.com/isod89/sloop-fm1> – the groovebox firmware everything here is.
- **Felucca** by Leo Kuroshita / Hügelton Instruments – <https://github.com/hugelton/Felucca> – which SLOOP is based on.

This repository is SLOOP, untouched, plus the folder `losvik/` (and `.github/`). **None of SLOOP's files are
edited here.** Losvik kommune's colours are put on a copy of the tree at build time:

```
losvik/overlay.py      copies the tree to build/jekt/ and makes the changes there
losvik/brand.py        names, links and colours – in one place
losvik/gen_logo.py     the logo (stands in for tools/gen_logo.py)
losvik/art/            the crest and lettering, cut from the kommune's logo
losvik/sea-pack/       sounds of the sea (CC0), made by losvik/gen_sea_pack.py
```

## Taking in a new SLOOP

```bash
sh losvik/sync-upstream.sh
```

It fetches `main` from isod89/sloop-fm1, merges it and runs `losvik/check.sh`. The merge cannot conflict as long as
we keep to `losvik/` and `.github/`.

Every change in `overlay.py` names the exact text it replaces. When SLOOP has changed that text, the script stops
and lists every change that no longer applies:

```
overlay: SLOOP has changed under these changes (see losvik/UPSTREAM.md):
  firmware/src/gfx.c: expected 1 x, found 0 x: 'TE_COL_DEF[4] = {...'
```

Open the file, find the new text, update the line in `PATCHES`, and run `sh losvik/check.sh` again. The test's
screenshots are in `build/jekt/build/host/` (`page-splash.ppm`, `page-about.ppm`, `page-tracks.ppm`).

## Building

```bash
sh losvik/build.sh
```

Needs the same as SLOOP (see `BUILDING.md`): the JieLi toolchain and three files from the AC79 SDK. Output:
`build/jekt/build/felucca.fwsc` and the installer site in `build/jekt-site/`.

## What JEKT changes – and what it doesn't

Changes: the boot screen, the ABOUT page (JEKT by Losvik kommune, with a line for SLOOP's and Felucca's authors), the four track colours, the screen palette
CYAN → LOSVIK (the same slot, the default on a new FM-1), the logo, colours and title of the web editor and the
installer, the icons.

Does not change: the version string (`SLOOP 2.8.5` – the editor and the installer recognise the firmware by it),
the USB name, file formats, saved settings, the sound, and every single credit. An FM-1 can go from SLOOP to JEKT
and back without losing anything.

The boot screen must stay under 4635 bytes of RLE (the size of SLOOP's own): the flash is full, and
`tools/build.py` falls back to a text logo when it overflows. `gen_logo.py` stops if we go over.

## Licence

The code in `losvik/` is GPL-3.0-only like the rest. Losvik kommune's logo and crest (`losvik/art/`,
`losvik/logo/`) belong to Losvik kommune and are not covered by the GPL. The sea pack is CC0 (sources in
`losvik/sea-pack/CREDITS.txt`).
