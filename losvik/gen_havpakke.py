#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""HAVPAKKEN: sounds of the sea for JEKT's user sample slots (USR1..USR4), in SLOOP's pack format
(assets/hiphop-pack): one folder of WAVs per sound (mono, 16 bit, 22050 Hz) and pack.json.

    python3 losvik/gen_havpakke.py        (needs numpy, scipy, soundfile; the network once)

Every source is CC0 1.0 (public domain): VCSL, the Versilian Community Sample Library
(https://github.com/sgossner/VCSL). See losvik/havpakke/CREDITS.txt, written here. Load a sound in the
web editor's Samples page (drop its WAVs on a slot), or with tools/fm1_sample_upload.py.
A slot holds about 7.4 s in all, so each sound's zones are cut to share that.
"""
import json
import sys
import urllib.parse
import urllib.request
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy import signal

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "losvik" / "havpakke"
CACHE = ROOT / "build" / "hav-src"
RATE = 22050
SLOT_SAMPLES = (0x14000 - 512) * 2            # 4-bit ADPCM: two samples a byte (tools/sampleio.py SLOT_MAX_DATA)
SLOT_BUDGET = int(SLOT_SAMPLES * 0.97)        # (a margin: the editor resamples the WAVs)
VCSL = "https://raw.githubusercontent.com/sgossner/VCSL/master/"
A, I, M = "Aerophones/Edge-blown Aerophones/", "Idiophones/", "Membranophones/Other Membranophones/"

# name (the slot's name on the FM-1), titles, zones: (source, root MIDI note, seconds, fade-in s, fade-out s[, retune in
# semitones]). VCSL names its notes with C3 = MIDI 60; the roots here are the measured pitch (bells: the strike note)
SOUNDS = [
    dict(name="BOLGER", title="Bølger / Waves", desc="Havdønninger som ruller inn (ocean drum). Hold en tast: lave taster er "
         "tunge dønninger, høye er skum. / Swells rolling in. Low keys are heavy swells, high keys are spray.",
         src="VCSL, Ocean Drum", zones=[(M + "Ocean Drum/OceanDrum_Sus_1_Mid.wav", 60, 7.0, 0.25, 0.6)]),
    dict(name="TAKELUR", title="Tåkelur / Foghorn", desc="Et dypt horn gjennom tåka (orgelpedal, 16 fot). / A deep horn "
         "through the fog (organ pedal).", src="VCSL, Pipe Organ, quiet pedal",
         zones=[(A + "Pipe Organ/Quiet Pedal/NT5_PedalQuiet_C1_rr1.wav", 36, 2.4, 0.03, 0.35),
                (A + "Pipe Organ/Quiet Pedal/NT5_PedalQuiet_F#1_rr1.wav", 42, 2.3, 0.03, 0.35),
                (A + "Pipe Organ/Quiet Pedal/NT5_PedalQuiet_C2_rr1.wav", 48, 2.3, 0.03, 0.35)]),
    dict(name="SKIPSKLK", title="Skipsklokke / Ship's bell", desc="Glass slås om bord (rørklokker). / The watch bell "
         "(tubular bells).", src="VCSL, Tubular Bells 1",
         zones=[(I + "Struck Idiophones/Tubular Bells 1/chimes_C3_f_rr1.wav", 60, 2.4, 0, 0.5),
                (I + "Struck Idiophones/Tubular Bells 1/chimes_G#3_ff_rr1.wav", 68, 2.4, 0, 0.5),
                (I + "Struck Idiophones/Tubular Bells 1/chimes_E4_ff_rr2.wav", 76, 2.2, 0, 0.5)]),
    dict(name="MUNNSPIL", title="Munnspill / Harmonica", desc="Sjømannens lommeorgel. / The sailor's pocket organ.",
         src="VCSL, Harmonica (Hohner Special 20, C)",
         zones=[("Aerophones/Free Aerophones/Harmonica-Hohner-Special20-C/Sustains/Normal/Hohner-Special20_Normal_%s.wav" % n,
                 r, 1.7, 0, 0.15) for n, r in (("C4", 72), ("G4", 79), ("E5", 88), ("C6", 96))]),
    dict(name="PIPE", title="Båtsmannspipe / Bosun's whistle", desc="Signaler fra dekk: en lang tone, et fall og "
         "en trillefløyte. / Calls from the deck: a long note, a fall, a pea whistle.",
         src="VCSL, Train Whistle (toy) and Ball Whistle",
         zones=[(A + "Train Whistle, Toy/Main_TrainLow_Sus-001.wav", 60, 2.6, 0, 0.2),
                (A + "Train Whistle, Toy/Main_TrainLow_Fall-001.wav", 67, 2.0, 0, 0.2),
                (A + "Ball Whistle/Main_BallWhistle_Long-001.wav", 76, 2.2, 0, 0.2)]),
    dict(name="HAVBLIKK", title="Havblikk / Dead calm", desc="Blank sjø: syngende glass, til lange akkorder. / A sea "
         "like glass: singing glasses, for long chords.", src="VCSL, Wine Glasses (slow)",
         zones=[(I + "Friction Idiophones/Wine Glasses/Sustains/Slow/glass1_D#4_Slow_1_Main.wav", 75, 3.5, 0.05, 0.6, -0.29),
                (I + "Friction Idiophones/Wine Glasses/Sustains/Slow/glass3_A#4_Slow_1_Main.wav", 82, 3.5, 0.05, 0.6, -0.54)]),
]


def fetch(path):
    dest = CACHE / path.replace("/", "__")
    if not dest.exists():
        CACHE.mkdir(parents=True, exist_ok=True)
        with urllib.request.urlopen(VCSL + urllib.parse.quote(path)) as r:
            dest.write_bytes(r.read())
    return dest


def load(path, secs, fin, fout, tune=0.0):
    x, sr = sf.read(fetch(path), dtype="float64", always_2d=True)
    x = x.mean(axis=1)
    g = np.gcd(RATE, sr)
    x = signal.resample_poly(x, RATE // g, sr // g)
    if tune:                                                # (played slower: lower)
        x = signal.resample(x, round(len(x) * 2 ** (-tune / 12)))
    x -= x.mean()
    env = np.abs(x)
    start = int(np.argmax(env > 0.02 * env.max()))          # the first sound, less 5 ms
    x = x[max(0, start - RATE // 200):][:int(secs * RATE)]
    if fin:
        n = min(len(x), int(fin * RATE))
        x[:n] *= np.linspace(0, 1, n)
    n = min(len(x), int(fout * RATE))
    x[-n:] *= np.cos(np.linspace(0, np.pi / 2, n)) ** 2
    return x * (10 ** (-1 / 20) / np.abs(x).max())           # -1 dBFS


def main():
    pack = dict(format="sloop-pack", version=1, rate=RATE, default=["BOLGER", "TAKELUR", "SKIPSKLK"], sounds=[])
    credits = ["HAVPAKKEN - lyder fra sjøen til JEKT (Losvik kommune) / sounds of the sea for JEKT",
               "Laget av / made by losvik/gen_havpakke.py: cut, mono, 22050 Hz, from:", ""]
    for s in SOUNDS:
        d = OUT / s["name"]
        d.mkdir(parents=True, exist_ok=True)
        for old in d.glob("*.wav"):
            old.unlink()
        zones, total = [], 0
        for i, (path, root, *cut) in enumerate(s["zones"]):
            x = load(path, *cut)
            total += len(x)
            f = f"{s['name']}/{i:02d}_m{root}.wav"
            sf.write(OUT / f, x, RATE, subtype="PCM_16")
            zones.append(dict(file=f, root=root))
            credits.append(f"  {f}  <-  sgossner/VCSL: {path}")
        if total > SLOT_BUDGET:
            sys.exit(f"{s['name']}: {total} samples, a slot holds {SLOT_BUDGET}")
        pack["sounds"].append(dict(name=s["name"], title=s["title"], desc=s["desc"],
                                   license="CC0 - " + s["src"] + " (Versilian Studios)", zones=zones))
        print(f"{s['name']:9} {len(zones)} zones, {total / RATE:.2f} s of {SLOT_BUDGET / RATE:.2f}")
    credits += ["", "Alt er CC0 1.0 (public domain): VCSL, Versilian Community Sample Library,",
                "https://github.com/sgossner/VCSL - takk til Versilian Studios / thanks to Versilian Studios.",
                "Ingen betingelser; musikken du lager er din. / No conditions; the music you make is yours."]
    (OUT / "pack.json").write_text(json.dumps(pack, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    (OUT / "CREDITS.txt").write_text("\n".join(credits) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
