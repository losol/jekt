// SPDX-License-Identifier: GPL-3.0-only
//
// Checks of JEKT START, run by losvik/check.sh on the staged tree (build/jekt):
// - the staged editor's whole script still compiles with the JEKT START code in it
// - jekt-start.sloopsong reads as a SLOOP song file (the editor's songObjects), its order is a valid song of the
//   four sections, and its sample slots are whole (as jektStart checks them) with the sea pack's names
// - jektStart, against the editor's mock FM-1: the slots written whole (SMP_BEGIN / WRITE / END), then the song
//   (here a stand-in: the mock keeps its projects as JSON, not in the FM-1's format)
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

const file = JSON.parse(readFileSync(join(STAGED, "losvik", "starter", "jekt-start.sloopsong"), "utf8"));
let song = null;
try { song = E.songObjects(file); } catch (e) { console.error(e); }
ok(!!song && [0, 2, 3, 4, 5].every((id) => song.objects.has(id) && song.objects.get(id).length === song.objects.get(0).length)
  && String.fromCharCode(...song.objects.get(2).slice(0, 4)) === "6NUF", "start: the song file: the loop and A-D, format FUN6");
const o = song && song.order;
const count = o ? o[0] : 0, steps = o ? Array.from({ length: count }, (_, i) => [o[4 + 2 * i], o[5 + 2 * i]]) : [];
ok(count >= 4 && count <= 16 && o[1] <= 1 && steps.every(([s, b]) => s < 4 && b >= 1 && b <= 64)
  && [0, 1, 2, 3].every((s) => steps.some(([x]) => x === s)), `start: the order: ${steps.map(([s, b]) => "ABCD"[s] + b).join(" ")}`);
const names = (file.samples || []).map((s) => {
  const d = E.b64dec(s.data);
  const whole = d.length === s.len && (E.crc32(d) >>> 0) === s.crc && d.length > E.SMP.DATA_OFF && d.length <= E.SMP.SLOT_SIZE;
  const magic = d[0] | d[1] << 8 | d[2] << 16 | d[3] << 24;
  return whole && magic === 0x504D5346 ? String.fromCharCode(...d.slice(8, 16)).replace(/\0+$/, "") : "?";
});
ok(names.join() === "SHIPBELL,FOGHORN,HARMONIC,WAVES" && file.samples.map((s) => s.id).join() === "32,33,34,35",
  `start: the sample slots USR1..4: ${names.join(" ")}`);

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
link.close(); m.stop();
process.exit(failed ? 1 : 0);
