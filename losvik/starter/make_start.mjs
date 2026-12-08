// SPDX-License-Identifier: GPL-3.0-only
//
// JEKT START and JEKT DEMO, the files the web editor's Load buttons load (losvik/starter/*.sloopsong):
//   jekt-start.sloopsong  the workshop a new JEKT starts from: the sea sounds on the four tracks, no notes yet
//   jekt-demo.sloopsong   a song made with them, in four sections (A HAVN, B UT, C STORM, D HJEM)
// Both bring JEKT LYDER too: sixteen sounds with names from Losvik, user presets U17..U32 (losvik/starter/sounds.c).
// Run from the repository root, after losvik/check.sh (it needs the generated headers in build/jekt/build/gen):
//
//   node losvik/starter/make_start.mjs            write both, build/starter/preview.wav (the demo) and
//                                                 build/starter/sounds.wav (JEKT LYDER, one after the other)
//   node losvik/starter/make_start.mjs --check    fail if the committed file is not what the sources make
//
// 1. The four sample slots from the sea pack (losvik/sea-pack), through the web editor's own WAV reader and
//    buildSlot: USR1 SHIPBELL, USR2 FOGHORN, USR3 HARMONIC, USR4 WAVES.
// 2. losvik/starter/song.c, compiled with SLOOP's sequencer, projects and arranger, makes the song from them: the
//    working loop, the sections A..D and their order, byte for byte as the FM-1 stores them, and a preview WAV.
// 3. losvik/starter/sounds.c, compiled with SLOOP's engines, makes JEKT LYDER: the second user preset bank as the
//    FM-1 stores it, here a "presets" list of the editor's UP_PUT patches (the FM-1 makes the same records of them).
// 4. Each as one file: a SLOOP song file (web/editor.html songCapture's format, so the editor's own "Load a song
//    file" reads it too), with the slots in a "samples" list beside it (backup objects 32..35). JEKT START has the
//    working loop only, so loading it empties the sections A..D (songLoad) and keeps the song order.

import { execFileSync } from "node:child_process";
import { existsSync, mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { join } from "node:path";
import vm from "node:vm";

const ROOT = process.cwd();
const OUT = join(ROOT, "build", "starter");
const DIR = join(ROOT, "losvik", "starter");
const PACK = join(ROOT, "losvik", "sea-pack");
const GEN = process.env.JEKT_GEN || join(ROOT, "build", "jekt", "build", "gen");
const SLOTS = ["SHIPBELL", "FOGHORN", "HARMONIC", "WAVES"];   /* USR1..USR4 */
const SLOT_SIZE = 0x14000, DATA_OFF = 512;
const check = process.argv.includes("--check");

const die = (msg) => { console.error(`make_start: ${msg}`); process.exit(1); };
if (!existsSync(join(GEN, "felucca_tables.h"))) die(`no generated headers in ${GEN}: run sh losvik/check.sh first`);

/* the web editor's own code (as web/test_web.mjs loads it) */
const html = readFileSync(join(ROOT, "web", "editor.html"), "utf8");
const proto = html.slice(html.indexOf("/*PROTO-BEGIN*/"), html.indexOf("/*PROTO-END*/"));
const E = vm.runInNewContext(proto + ";({ parseWav, buildSlot, crc32, b64enc, SONGF, SMP })",
  { setTimeout, clearTimeout, setInterval, clearInterval, console, TextEncoder, TextDecoder });
if (E.SMP.SLOT_SIZE !== SLOT_SIZE || E.SMP.DATA_OFF !== DATA_OFF || E.SMP.RATE !== 22050) die("the editor's slot layout changed");

/* 1. the slots */
const pack = JSON.parse(readFileSync(join(PACK, "pack.json"), "utf8"));
const image = new Uint8Array(4 * SLOT_SIZE).fill(0xFF);
const samples = SLOTS.map((name, k) => {
  const snd = pack.sounds.find((s) => s.name === name) || die(`${name} is not in the sea pack`);
  const zones = snd.zones.map((z) => {
    const w = E.parseWav(readFileSync(join(PACK, z.file)));
    if (w.sr !== 22050) die(`${z.file}: ${w.sr} Hz`);
    return { s: Int16Array.from(w.x, (v) => Math.max(-32768, Math.min(32767, Math.round(v * 32767)))), root: z.root };
  });
  const { hdr, data } = E.buildSlot(name, zones);
  const at = k * SLOT_SIZE;
  image.set(hdr, at);
  image.set(data, at + DATA_OFF);
  const obj = image.slice(at, at + DATA_OFF + data.length);   /* as the FM-1 lists it (editor.c ed_bk_obj) */
  return { id: 32 + k, name, len: obj.length, crc: E.crc32(obj) >>> 0, data: E.b64enc(obj) };
});
mkdirSync(OUT, { recursive: true });
writeFileSync(join(OUT, "slots.bin"), image);

/* 2. the song */
const bin = join(OUT, "song");
execFileSync(process.env.CC || "cc", ["-O2", "-w", "-I", join(ROOT, "tests"), "-I", join(ROOT, "firmware", "src"),
  "-I", GEN, "-o", bin, join(ROOT, "losvik", "starter", "song.c"), "-lm"], { stdio: "inherit" });
execFileSync(bin, [join(OUT, "slots.bin"), OUT], { stdio: "inherit" });
const obj = (id, f) => {
  const d = new Uint8Array(readFileSync(join(OUT, f)));
  return { id, len: d.length, crc: E.crc32(d) >>> 0, data: E.b64enc(d) };
};
const order = new Uint8Array(readFileSync(join(OUT, "order.bin")));
if (order.length !== E.SONGF.ORDER_LEN) die(`the order is ${order.length} B`);

/* 3. JEKT LYDER: the bank (upreset.c up_bank_t) -> the editor's user preset patches */
const sbin = join(OUT, "sounds");
execFileSync(process.env.CC || "cc", ["-O2", "-w", "-I", join(ROOT, "tests"), "-I", join(ROOT, "firmware", "src"),
  "-I", GEN, "-o", sbin, join(ROOT, "losvik", "starter", "sounds.c"), "-lm"], { stdio: "inherit" });
execFileSync(sbin, [OUT], { stdio: "inherit" });
const bank = readFileSync(join(OUT, "bank7.bin"));
const REC = 192, UP_PMAX = 72;
if (bank.length !== 8 + 16 * REC || bank.readUInt32LE(0) !== 0x31425055 || bank.readUInt16LE(4) !== REC) die("bank7.bin: not a user preset bank");
const presets = Array.from({ length: 16 }, (_, i) => {
  const r = bank.subarray(8 + i * REC, 8 + (i + 1) * REC), np = r[3];
  if (r[0] !== 0xA5 || r[1] !== 1 || np < 8 || np > UP_PMAX) die(`bank7.bin: record ${i}`);
  return { slot: 16 + i, engine: r[2], name: r.subarray(4, 16).toString("latin1").replace(/\0+$/, ""),
    p: Array.from({ length: np }, (_, k) => r.readInt16LE(16 + 2 * k)),
    pattern: Array.from({ length: 16 }, (_, k) => [r[16 + 2 * UP_PMAX + k], r[16 + 2 * UP_PMAX + 16 + k]]) };
});

/* 4. the files: JEKT START (the workshop: the sounds, an empty loop, the sections emptied) and JEKT DEMO (the song) */
const sloop = (/#define\s+FELUCCA_VERSION\s+"SLOOP ([\d.]+)"/.exec(readFileSync(join(ROOT, "firmware", "src", "ui.c"), "utf8")) ||
  die("no FELUCCA_VERSION in firmware/src/ui.c"))[1];
const head = (name) => ({ format: E.SONGF.FORMAT, version: E.SONGF.VERSION, name, firmware: `SLOOP ${sloop}`,
  date: "2026-12-06T00:00:00.000Z" });                  /* (fixed: the same sources make the same file) */
const credits = "Sounds: CC0, VCSL by Versilian Studios (losvik/sea-pack/CREDITS.txt). JEKT, Losvik kommune.";
const files = {
  "jekt-start.sloopsong": { ...head("JEKT START"), order: null, objects: [obj(0, "start.bin")], samples, presets, credits },
  "jekt-demo.sloopsong": { ...head("JEKT DEMO"), order: E.b64enc(order),
    objects: [obj(0, "proj0.bin"), obj(2, "projA.bin"), obj(3, "projB.bin"), obj(4, "projC.bin"), obj(5, "projD.bin")],
    sections: ["HAVN", "UT", "STORM", "HJEM"], samples, presets, credits },
};
for (const [name, file] of Object.entries(files)) {
  const path = join(DIR, name), text = JSON.stringify(file) + "\n";
  if (check) {
    const had = existsSync(path) ? readFileSync(path, "utf8") : "";
    if (had !== text) die(`${path} is not what the sources make: run node losvik/starter/make_start.mjs and commit it`);
    console.log(`make_start: ${name} is up to date`);
  } else {
    writeFileSync(path, text);
    console.log(`make_start: ${path} (${text.length} B)`);
  }
}
if (!check) console.log(`make_start: the demo as it plays: ${join(OUT, "preview.wav")}, JEKT LYDER: ${join(OUT, "sounds.wav")}`);
