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
losvik/starter/        JEKT START and JEKT DEMO: song.c, sounds.c and make_start.mjs make jekt-{start,demo}.sloopsong
losvik/learn/          the tutorials, in Norwegian (.nb.md) and English (.en.md), for the site and lectio-docs
losvik/site.py         the site's front page and learn/ (the tutorials as pages), around SLOOP's pages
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

## Releases

`.github/workflows/firmware.yml` builds the firmware on every push to `main` and every pull request (the files are
kept as the run's artifact). A tag makes a GitHub release:

```bash
git tag jekt-v0.1.0 && git push origin jekt-v0.1.0
```

JEKT has its own version, `VERSION` in `losvik/brand.py` (semver, from 0.1.0), next to SLOOP's:

- a new SLOOP raises at least the minor version (0.1.0 → 0.2.0); a change in our layer alone, the patch (0.1.1);
- the tag is `jekt-v` and that version, and the workflow refuses any other; the release is named
  "JEKT 0.1.0 (SLOOP 2.8.5)";
- the FM-1 shows both on the ABOUT page (`JEKT 0.1.0`, `SLOOP 2.8.5 BY ISOD89`), and the installer page says
  "JEKT 0.1.0 (SLOOP 2.8.5)". The firmware's own version string stays `SLOOP 2.8.5`: the editor and the installer
  recognise the firmware by it, so it is never changed.

The release holds:

| File | What |
| --- | --- |
| `jekt-<version>.fwsc` | the firmware package |
| `jekt-<version>-site.zip` | the installer and the web editor, as `losvik/build.sh` makes them |
| `SHA256SUMS` | the SHA-256 of both |

The runner fetches JieLi's toolchain (kept in the Actions cache after the first run, so later builds use the same
one) and the three AC79 SDK files from gitee, checked against the SHA-256 that `tools/build.py` pins. If the flash
overflows, `tools/build.py` would fall back to SLOOP's text logo; the workflow fails instead.

### The toolchain is not trusted

JieLi's toolchain is third-party binaries that compile what goes onto people's FM-1s, fetched from JieLi's server.
The workflow guards against a tampered one in four ways:

1. **It must make SLOOP's own release.** The same toolchain first builds SLOOP untouched, and
   `losvik/verify_toolchain.py` compares that package with the one SLOOP publishes
   (`docs/firmware/sloop-<version>.fwsc`): the flash head, the app and the update loader must be the same byte for
   byte, except the 11-byte build date on the ABOUT page. A compiler that changed one instruction fails the build.
   JEKT is then built by a toolchain that makes exactly what SLOOP's author shipped.
2. **It never has a network.** The toolchain runs only in a container started with `--network none`, with the
   toolchain and the SDK read-only, as the runner's own user.
3. **There is nothing to take.** The build job has a read-only token, not left in `.git/config`, and no secrets; the
   release job, which can write, never runs the toolchain.
4. **It can be pinned.** The archive is hashed before it is unpacked. The first run prints the hash; set
   `JIELI_TOOLCHAIN_SHA256` in `.github/workflows/firmware.yml` to it, and a changed archive stops the build.

Check 1 needs SLOOP's package for the version being built. When upstream moves to a new version without publishing
its package in `docs/firmware/`, or JieLi changes the toolchain so that it no longer makes SLOOP's bytes, the build
fails and says so: then decide by hand.

To compare two packages yourself: `python3 losvik/verify_toolchain.py OURS.fwsc docs/firmware/sloop-<version>.fwsc`, or
`--show PACKAGE.fwsc` for what is in one.

The same tag puts the installer and the web editor on **<https://jekt.losol.no/>** (GitHub Pages, the `pages`
job), with the firmware served from the site itself. Once, in the repository's settings:

1. *Pages*: source **GitHub Actions**, custom domain `jekt.losol.no`, *Enforce HTTPS* (Web MIDI needs https).
2. *Environments → github-pages → Deployment branches and tags*: add the tag rule `jekt-v*` (by default only `main`
   may deploy, and a release is a tag).
3. DNS for losol.no: `jekt  CNAME  losol.github.io.`

**For another docs site:** take the files from the release when the site is built (`gh release download jekt-v0.1.0`), and
serve the `.fwsc` from the site itself. GitHub's release downloads send no CORS headers, so the installer page
cannot `fetch` them from another origin at run time, and it checks the package's SHA-256 anyway.

## What JEKT changes – and what it doesn't

Changes: the boot screen, the ABOUT page (JEKT by Losvik kommune, with a line for SLOOP's and Felucca's authors), the four track colours, the screen palette
CYAN → LOSVIK (the same slot, the default on a new FM-1), the logo, colours and title of the web editor and the
installer, the icons.

Does not change: the version string (`SLOOP 2.8.5` – the editor and the installer recognise the firmware by it),
the USB name, file formats, saved settings, the sound, and every single credit. An FM-1 can go from SLOOP to JEKT
and back without losing anything.

The boot screen must stay under 4635 bytes of RLE (the size of SLOOP's own): the flash is full, and
`tools/build.py` falls back to a text logo when it overflows. `gen_logo.py` stops if we go over.

## JEKT START and JEKT DEMO

Both use the sea sounds in the user sample slots (USR1 SHIPBELL, USR2 FOGHORN, USR3 HARMONIC, USR4 WAVES):

- **JEKT START** is where a first song begins: the sounds on the four tracks, A minor, and no notes. Its file holds
  the working loop alone, so loading it also empties the sections A–D.
- **JEKT DEMO** is a song made with them: four sections (A HAVN, B UT, C STORM, D HJEM) and their order.

Both also bring **JEKT LYDER**, sixteen sounds in the user presets U17–U32 (the second user preset bank; U01–U16 are
left alone). The PRESETS knob lists them after the factory sounds, and eight of them are JEKT's favourites from the
start, so they lead the list too (`JEKT_FAVS` in `overlay.py`, a patch of `ui.c`: the list goes round, so all the JEKT
sounds are together). The FM-1's own saved favourites win; an empty saved list keeps JEKT's. Each starts from a SLOOP factory sound, with its own
name and a few changes (`losvik/starter/sounds.c`, the `SOUNDS` table). None uses a sample slot.

Both are made in code, not recorded:

```bash
sh losvik/check.sh                       # once: the generated headers it compiles against
node losvik/starter/make_start.mjs       # -> losvik/starter/jekt-{start,demo}.sloopsong, build/starter/{preview,sounds}.wav
```

- `losvik/starter/song.c` writes the sounds and the notes, and is compiled with SLOOP's own sequencer, project and
  arranger code (`tests/hostsim.c`), so the loop and the sections are byte for byte what the FM-1 stores. It also
  plays the demo through SLOOP's own engines into `preview.wav`: listen to it after a change.
- `losvik/starter/sounds.c` makes JEKT LYDER with SLOOP's own engines: the bank as the FM-1 stores it (every value
  checked against its range), and `sounds.wav`, each sound loaded back from the bank and playing a short phrase.
  It fails if a factory sound it starts from is renamed or gone, or a sound is hardly heard.
- `make_start.mjs` makes the sample slots from `losvik/sea-pack` with the web editor's own `buildSlot`, runs
  `song.c` and `sounds.c`, and writes the two files: SLOOP song files (the editor's *Load a song file* reads them too)
  with the slots in a `samples` list and JEKT LYDER in a `presets` list (the editor's user preset patches). They are committed; `check.sh` makes them again and fails if they differ.
- The editor's *Projects* page gets a **Load JEKT START** and a **Load JEKT DEMO** button (`overlay.py`): each writes
  the slots, then JEKT LYDER (`UP_PUT`, as the editor's *User presets* page writes one), then the song, and fetches its file from next to the editor (the site has them; the offline editor
  fetches them from the site). The installer links to the page when it is done.

A new SLOOP with a new project format: run `make_start.mjs` again and commit the files (the check says so).

## Licence

The code in `losvik/` is GPL-3.0-only like the rest. Losvik kommune's logo and crest (`losvik/art/`,
`losvik/logo/`) belong to Losvik kommune and are not covered by the GPL. The sea pack is CC0 (sources in
`losvik/sea-pack/CREDITS.txt`).
