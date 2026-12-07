// SPDX-License-Identifier: GPL-3.0-only
//
// Checks of JEKT START, run by losvik/check.sh on the staged tree (build/jekt):
// - the staged editor's whole script still compiles with the JEKT START code in it
// - jekt-start.sloopsong (the loop alone) and jekt-demo.sloopsong (the loop, A..D, a valid order) read as SLOOP song
//   files (the editor's songObjects), and their sample slots are whole (as jektStart checks them), the sea pack's
// - both bring JEKT LYDER, the same sixteen user presets U17..U32
// - jektStart, against the editor's mock FM-1: the slots written whole (SMP_BEGIN / WRITE / END), JEKT LYDER (UP_PUT),
//   then the song (here a stand-in: the mock keeps its projects as JSON, not in the FM-1's format)
import { readFileSync } from "node:fs";
import { join } from "node:path";
import vm from "node:vm";

const ROOT = process.cwd(), STAGED = join(ROOT, "build", "jekt");
let failed = 0;
const ok = (c, what) => { console.log(`${what.padEnd(70)} ${c ? "ok" : "FAIL"}`); if (!c) failed++; };

const html = readFileSync(join(STAGED, "web", "editor.html"), "utf8");
const script = html.slice(html.indexOf("<script>") + 8, html.lastIndexOf("</script>"));
let compiles = true;
try { new vm.Script(script); } catch (e) { compiles = false; console.error(e); }
ok(compiles && script.includes("async function jektStart("), "start: the editor's script compiles, with jektStart");

const proto = html.slice(html.indexOf("/*PROTO-BEGIN*/"), html.indexOf("/*PROTO-END*/"));
const fn = (name) => {
  const a = script.indexOf(`async function ${name}(`), b = script.indexOf("\n}\n", a);
  return script.slice(a, b + 3);
};
const songLoadUI = "async function songLoadUI(file, progress) { await songLoad(rq, file, progress); }\nlet rq;\n";
const E = vm.runInNewContext(proto + songLoadUI + fn("jektStart") + `
;({ songObjects, b64dec, crc32, SMP, SONGF, ARR, makeMockDevice, Link, parse, req, CMD, jektStart, setRq: (r) => { rq = r; },
   songLoadStub: (f) => { songLoad = f; } })`,
{ setTimeout, clearTimeout, setInterval, clearInterval, console, TextEncoder, TextDecoder, Blob, Response, DecompressionStream });

const read = (name) => JSON.parse(readFileSync(join(STAGED, "losvik", "starter", name), "utf8"));
const slotNames = (file) => (file.samples || []).map((s) => {
  const d = E.b64dec(s.data);
  const whole = d.length === s.len && (E.crc32(d) >>> 0) === s.crc && d.length > E.SMP.DATA_OFF && d.length <= E.SMP.SLOT_SIZE;
  const magic = d[0] | d[1] << 8 | d[2] << 16 | d[3] << 24;
  return whole && magic === 0x504D5346 ? String.fromCharCode(...d.slice(8, 16)).replace(/\0+$/, "") : "?";
});
const SLOTS = "SHIPBELL,FOGHORN,HARMONIC,WAVES";
const SOUNDS = "LOSVIK,FYR,NORDLYS,NORDSJO,SJOMANNSKOR,TREKKSPILL,KAI,BRYGGE,ISFLAK,MAAKE,HAVBUNN,ANKER,TIDEVANN,BOELGE,STORM,REGN";
const songOf = (file) => { try { return E.songObjects(file); } catch (e) { console.error(e); return null; } };

/* JEKT START: the loop only (so a load empties A..D), the sounds, no order */
const start = read("jekt-start.sloopsong"), st = songOf(start);
ok(!!st && [...st.objects.keys()].join() === "0" && String.fromCharCode(...st.objects.get(0).slice(0, 4)) === "6NUF"
  && st.order === null, "start: JEKT START: the loop alone (FUN6), no sections, no order");
ok(slotNames(start).join() === SLOTS && start.samples.map((s) => s.id).join() === "32,33,34,35",
  `start: JEKT START's sample slots USR1..4: ${slotNames(start).join(" ")}`);

/* JEKT DEMO: the loop, A..D and their order */
const file = read("jekt-demo.sloopsong"), song = songOf(file);
ok(!!song && [0, 2, 3, 4, 5].every((id) => song.objects.has(id) && song.objects.get(id).length === song.objects.get(0).length)
  && String.fromCharCode(...song.objects.get(2).slice(0, 4)) === "6NUF", "start: JEKT DEMO: the loop and A-D, format FUN6");
const o = song && song.order;
const count = o ? o[0] : 0, steps = o ? Array.from({ length: count }, (_, i) => [o[4 + 2 * i], o[5 + 2 * i]]) : [];
ok(count >= 4 && count <= 16 && o[1] <= 1 && steps.every(([s, b]) => s < 4 && b >= 1 && b <= 64)
  && [0, 1, 2, 3].every((s) => steps.some(([x]) => x === s)), `start: JEKT DEMO's order: ${steps.map(([s, b]) => "ABCD"[s] + b).join(" ")}`);
const names = slotNames(file);
ok(names.join() === SLOTS && JSON.stringify(file.samples) === JSON.stringify(start.samples),
  "start: JEKT DEMO's sample slots: the same as JEKT START's");

/* JEKT LYDER: U17..U32, in both files the same */
const ps = start.presets || [];
ok(ps.map((p) => p.name).join() === SOUNDS && ps.every((p, i) => p.slot === 16 + i && p.p.length === ps[0].p.length
  && p.p.length >= 8 && p.pattern.length === 16 && /^[A-Z]{1,12}$/.test(p.name)) && JSON.stringify(file.presets) === JSON.stringify(ps),
  `start: JEKT LYDER in U17..U32, in both files: ${ps.length} sounds`);

/* jektStart against the mock: the slots, then songLoad (a stub here) */
const m = E.makeMockDevice({ auto: false });
const inp = [...m.access.inputs.values()][0], out = [...m.access.outputs.values()][0];
const link = new E.Link((d) => out.send(d), { timeout: 3000 });
inp.onmidimessage = (e) => link.receive(e.data);
E.setRq((r, opt) => link.request(r, opt));
let loaded = null;
E.songLoadStub(async (rq, f) => { loaded = f; return true; });
let err = null;
try { await E.jektStart((r, opt) => link.request(r, opt), file, () => {}); } catch (e) { err = e; console.error(e); }
const info = err ? null : E.parse[E.CMD.SMP_INFO](await link.request(E.req.smpInfo()));
const slots = info ? (info.slots || []) : [];
ok(!err && loaded === file && slots.length >= 4 && slots.slice(0, 4).map((s) => s.name).join() === names.join(),
  "start: jektStart writes USR1..4 (the mock reads them back), then loads the song");
const ul = err ? null : E.parse[E.CMD.UP_LIST](await link.request(E.req.upList(16, 16)));
ok(!!ul && ul.slots.map((u) => u.name).join() === SOUNDS && ul.slots.every((u, i) => u.used && u.engine === ps[i].engine),
  "start: jektStart writes JEKT LYDER to U17..U32 (the mock lists them)");
link.close(); m.stop();
process.exit(failed ? 1 : 0);
