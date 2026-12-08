<p align="center"><img src="../losvik/logo/jekt-logo.png" alt="JEKT – Losvik kommune" width="520"></p>

<p align="center"><b>JEKT – Losvik kommune's synth for the M-VAVE FM-1.</b><br>
Vill, vakker og nådeløs.</p>

---

JEKT is the groovebox firmware **[SLOOP](https://github.com/isod89/sloop-fm1)** by isod89, in the colours of Losvik
kommune and with the kommune's crest on the boot screen. SLOOP in turn is based on
**[Felucca](https://github.com/hugelton/Felucca)** by Leo Kuroshita / Hügelton Instruments. Felucca, sloop, jekt:
three sailing boats, the last one our own, from the coast of northern Norway.

Everything JEKT can do is the work of SLOOP and Felucca: four tracks, twelve synthesis engines, a drum machine,
sequencer, effects, a web editor. We changed the logo and the colours, and added a pack of sounds from the sea.
Thank you to isod89, Leo Kuroshita and everyone who has contributed to both projects.

<p align="center"><img src="../losvik/logo/jekt-screens.png" alt="JEKT on the FM-1's screen: boot, ABOUT, tracks and drums" width="560"></p>

## What is different from SLOOP

| | |
| --- | --- |
| Boot | The crest, JEKT and LOSVIK KOMMUNE over four waves – and under them: `SLOOP 2.8.5`, `based on felucca` |
| Colours | The four tracks: fjord, kelp, sand and buoy. The LOSVIK screen palette (the kommune's teal) is the default |
| ABOUT | `JEKT – BY LOSVIK KOMMUNE`, then a line for each who made it: SLOOP by isod89, Felucca by Leo Kuroshita / Hügelton Instruments, and every credit SLOOP gives; links to SLOOP's source and to this one |
| Web | The editor and the installer in the same colours |
| Sounds | The [sea pack](../losvik/sea-pack): waves, foghorn, ship's bell, harmonica, bosun's whistle and dead calm (CC0) |
| JEKT START | The sea sounds ready on the four tracks, in A minor, no notes yet: where a first song begins. One button in the editor; a second, JEKT DEMO, loads a song made with them (HAVN, UT, STORM, HJEM) |

Otherwise it is SLOOP 2.8.5, bit for bit in the sound. Projects, sounds and settings are the same, and an FM-1 can
move between SLOOP and JEKT without losing anything.

## Using JEKT

**Start here:** *Make your first song* ([English](../losvik/learn/first-song.en.md),
[norsk](../losvik/learn/first-song.nb.md)) loads JEKT START and builds a song of your own from it in about 45
minutes, then compares it with JEKT DEMO.

**JEKT START and JEKT DEMO:** after installing, open the editor's *Projects* page and connect the FM-1.
**Load JEKT START** puts the ship's bell, the foghorn, the harmonica and the waves in USR1–USR4 and on the tracks,
with no notes. **Load JEKT DEMO** loads the same sounds and a song made with them, in the sections A–D. Both also
put **JEKT LYDER** in the user presets U17–U32: sixteen sounds with names from Losvik and the sea (LOSVIK, FYR,
NORDLYS, NORDSJO, SJOMANNSKOR, TREKKSPILL, KAI, BRYGGE, ISFLAK, MAAKE, HAVBUNN, ANKER, TIDEVANN, BOELGE, STORM, REGN).
Eight of them are favourites from the start, so they lead the PRESETS list.

The manuals are SLOOP's, and apply unchanged:
[Complete guide](../GUIDE.md) · [Manual](../SLOOP.md) · [SLOOP's README](../README.md) ·
[Guide en français](../DEMARRAGE-RAPIDE-FR.md)

**The sea pack:** open the web editor, go to Samples, and drop the WAV files of one folder in
[`losvik/sea-pack`](../losvik/sea-pack) on a free slot (USR1–USR4). The root notes are in
[`pack.json`](../losvik/sea-pack/pack.json).

## Getting JEKT

Install it from the browser at **[jekt.losol.no](https://jekt.losol.no/)** (Chrome or Edge, the FM-1 on USB), where
the web editor is too. The firmware is also on the [releases page](https://github.com/losol/jekt/releases):
`jekt-<version>.fwsc`, and the installer with the web editor in `jekt-<version>-site.zip`. Installing firmware is at
your own risk.

## Building and maintaining

```bash
sh losvik/build.sh
```

GitHub Actions builds the firmware on every push, and publishes a release for a tag `jekt-v<version>`
(see [`losvik/UPSTREAM.md`](../losvik/UPSTREAM.md#releases)).

See [`losvik/UPSTREAM.md`](../losvik/UPSTREAM.md) for how JEKT sits as a layer over SLOOP without editing a single
one of SLOOP's files, and how a new SLOOP release is taken in with `sh losvik/sync-upstream.sh`.

## What's next

- More tutorials in Norwegian and English for music teaching (`losvik/learn/`: one page per file, `.nb.md` and
  `.en.md`). `losvik/site.py` makes them pages of [jekt.losol.no/learn](https://jekt.losol.no/learn/); they can be
  published with [lectio-docs](https://github.com/losol/lectio-docs) too.

## Licence and trademarks

GPL-3.0-only, like SLOOP and Felucca; see [LICENSING.md](../LICENSING.md) for everything JEKT inherits. Losvik
kommune's logo and crest belong to Losvik kommune. "Felucca" and "Hügelton Instruments" are names of Hügelton
Instruments. "M-VAVE" and "FM-1" are trademarks of their respective owners; JEKT is independent firmware and is not
affiliated with them. No warranty: you install the firmware at your own risk.
