#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""JEKT is SLOOP with Losvik kommune's colours and logo. Nothing of SLOOP's is edited in this repository: this
script copies the tree to build/jekt/ and makes the edition's changes there, so a new SLOOP merges without
conflicts (losvik/UPSTREAM.md).

  losvik/overlay.py [DIR]     stage the tree in DIR (default build/jekt) with the changes below applied
  losvik/overlay.py --check   the same in a temporary directory: do all the changes still apply?

Every change names the exact text it replaces and how many times it must be there. When SLOOP has moved that
text, the change is reported (all of them, not only the first) and nothing is built: look at the new text in
the file and update PATCHES. Whole files of ours go in COPIES / GENERATED.
"""
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import brand  # noqa: E402
import gen_logo  # noqa: E402


def c_rgb(c):
    return "RGB(%d, %d, %d)" % tuple(c)


def js_rgb(c):
    return "[%d, %d, %d]" % tuple(c)


T = brand.TRACKS
UP_T = [(40, 124, 255), (30, 204, 112), (255, 198, 24), (255, 98, 26)]          # SLOOP's four tracks
UP_HEX = ["287cff", "1ecc70", "ffc618", "ff621a"]
UP_MID = [(26, 82, 170), (20, 136, 76), (170, 132, 16), (170, 66, 18)]
UP_DIM = [(14, 40, 86), (10, 66, 38), (86, 66, 8), (86, 32, 8)]
UP_CYAN = [(0, 30, 50), (0, 62, 96), (16, 112, 160), (56, 172, 222), (140, 222, 255)]


def arr(cols, f=c_rgb):
    return ", ".join(f(c) for c in cols)


# (file, old, new, count)  -- count: how many times old must be in the file (all are replaced)
PATCHES = [
    # ---- the FM-1's screen ---------------------------------------------------------------------------------
    # the four tracks' colours (full, 2/3, 1/3)
    ("firmware/src/gfx.c", "TE_COL_DEF[4] = {%s};" % arr(UP_T), "TE_COL_DEF[4] = {%s};" % arr(T), 1),
    ("firmware/src/gfx.c", "TE_MID_DEF[4] = {%s};" % arr(UP_MID),
     "TE_MID_DEF[4] = {%s};" % arr([brand.scale(c, 2, 3) for c in T]), 1),
    ("firmware/src/gfx.c", "TE_DIM_DEF[4] = {%s};" % arr(UP_DIM),
     "TE_DIM_DEF[4] = {%s};" % arr([brand.scale(c, 1, 3) for c in T]), 1),
    # MENU > COLOR: CYAN becomes LOSVIK (the same slot: the settings of a SLOOP stay valid here, and ours there)
    ("firmware/src/gfx.c", '{"CYAN", {%s}},' % arr(UP_CYAN), '{"LOSVIK", {%s}},' % arr(brand.PALETTE), 1),
    # ... and is the colour of a new FM-1 (was MONO)
    ("firmware/src/panel.c", "settings.palette = 4;                  /* MONO (default) */",
     "settings.palette = 2;                  /* LOSVIK (default) */", 1),
    # the boot screen: under the JEKT logo the whole "SLOOP x.y" (SLOOP shows "x.y" under its own name), then
    # "based on felucca" as it is
    ("firmware/src/splash.c", "        v += 6;  ", "        v += 0;  ", 1),
    # ---- the build -----------------------------------------------------------------------------------------
    ("tools/build.py", '[tools / "gen_logo.py", GEN / "sloop_logo.h"]',
     '[SRC / "losvik" / "gen_logo.py", GEN / "sloop_logo.h"]', 1),
    # ---- the web editor --------------------------------------------------------------------------------------
    ("web/editor.html", "<title>SLOOP Editor</title>", "<title>JEKT Editor - Losvik kommune</title>", 1),
    ("web/editor.html", "--t1: #287cff; --t2: #1ecc70; --t3: #ffc618; --t4: #ff621a;",
     "--t1: %s; --t2: %s; --t3: %s; --t4: %s;" % tuple(brand.hexc(c) for c in T), 1),
    ("web/editor.html", "TRACKS: [%s]," % arr(UP_T, js_rgb), "TRACKS: [%s]," % arr(T, js_rgb), 1),
    ("web/editor.html", '["CYAN", [%s]],' % arr(UP_CYAN, js_rgb), '["LOSVIK", [%s]],' % arr(brand.PALETTE, js_rgb), 1),
    ("web/editor.html", '"#ff621a"', '"%s"' % brand.hexc(T[3]), 2),
    ("web/editor.html", '<a class="brand" href="#sound" aria-label="SLOOP">',
     '<a class="brand" href="#sound" aria-label="JEKT, Losvik kommune (SLOOP)">', 1),
    # SLOOP's test that the editor and the screen have the same four colours: ours
    ("web/test_web.mjs", "/--t1: #287cff; --t2: #1ecc70; --t3: #ffc618; --t4: #ff621a;/",
     "/--t1: %s; --t2: %s; --t3: %s; --t4: %s;/" % tuple(brand.hexc(c) for c in T), 1),
    ("web/test_web.mjs", r"RGB\(40, 124, 255\), RGB\(30, 204, 112\), RGB\(255, 198, 24\), RGB\(255, 98, 26\)",
     ", ".join(r"RGB\(%d, %d, %d\)" % c for c in T), 1),
    # ---- the installer page ----------------------------------------------------------------------------------
    ("web/index_pkg.html", "<title>SLOOP installer</title>", "<title>JEKT installer - Losvik kommune</title>", 1),
    ("web/index_pkg.html", "--blue: #287cff; --green: #1ecc70; --yellow: #ffc618; --orange: #ff621a;",
     "--blue: %s; --green: %s; --yellow: %s; --orange: %s;" % tuple(brand.hexc(c) for c in T), 1),
    ("web/index_pkg.html", '<p class="small">SLOOP is based on Felucca by Leo Kuroshita (@kurogedelic),',
     '<p class="small">JEKT is <a href="https://github.com/isod89/sloop-fm1" target="_blank" rel="noopener">SLOOP</a> by isod89 '
     'in the colours of Losvik kommune (<a href="https://github.com/%s" target="_blank" rel="noopener">source</a>); '
     'everything it does is SLOOP\'s work.<br>\n    SLOOP is based on Felucca by Leo Kuroshita (@kurogedelic),' % brand.REPO, 1),
    ("web/index_pkg.html", "say(`SLOOP ${meta.version}`);", "say(`JEKT %s (SLOOP ${meta.version})`);" % brand.VERSION, 1),
    # ---- the site --------------------------------------------------------------------------------------------
    ("web/make_site.py", 'ONLINE = "%s"' % brand.UPSTREAM_SITE, 'ONLINE = "%s"' % brand.SITE, 1),
    ("web/make_site.py", '"name": "SLOOP", "short_name": "SLOOP",', '"name": "JEKT", "short_name": "JEKT",', 1),
    # the site's front page (a redirect to the installer)
    ("web/make_site.py", "<title>SLOOP</title>'", "<title>JEKT - Losvik kommune</title>'", 1),
    ("web/make_site.py", 'SLOOP installer</a>', 'JEKT installer</a>', 1),
    ("web/make_site.py", '"description": "SLOOP for the M-VAVE FM-1:',
     '"description": "JEKT (SLOOP in the colours of Losvik kommune) for the M-VAVE FM-1:', 1),
]

# (file, regex, replacement, count): the same, for a block
ABOUT = r'''cv_text(4, 4, &FONT_L, "JEKT", C_WHITE);
            cv_text(84, 10, &FONT_S, "BY LOSVIK KOMMUNE", C_HI);
            for (i = 0; i < 4u; i++)                /* the four tracks, under the name */
                cv_rect(84 + 34 * (int32_t)i, 30, 32, 3, TE_COL[i]);
            cv_text(4, 38, &FONT_S, "JEKT %s", C_HI);
            cv_text(236 - text_w(&FONT_S, __DATE__), 38, &FONT_S, __DATE__, C_GRAY);   /* build date */
            cv_text(4, 52, &FONT_S, FELUCCA_VERSION " BY ISOD89", C_HI);
            cv_text(4, 66, &FONT_S, "GITHUB.COM/ISOD89/SLOOP-FM1", C_AMB);
            cv_text(4, 80, &FONT_S, "FELUCCA BY LEO KUROSHITA", C_HI);
            cv_text(4, 94, &FONT_S, "H\xDCGELTON INSTRUMENTS", C_HI);   /* Latin-1 U-umlaut */
            cv_text(4, 108, &FONT_S, "HUGELTON.COM  @KUROGEDELIC", C_AMB);
            cv_text(4, 122, &FONT_S, "GPL-3.0, NO WARRANTY", C_HI);
#if FELUCCA_CPU1                                    /* (the host tests include this file without cpu1.c) */
            cv_text(236 - text_w(&FONT_S, cpu1_label()), 122, &FONT_S, cpu1_label(), C_AMB);   /* 2 CORES / 1 CORE (cpu1.c) */
#endif
            cv_text(4, 136, &FONT_S, "GITHUB.COM/%s", C_AMB);
            cv_text(4, 149, &FONT_S, "FONT: TERMINUS (OFL)", C_DIM);
            cv_text(4, 162, &FONT_S, "SAMPLES: VERSILIAN (CC0)", C_DIM);
            cv_text(4, 175, &FONT_S, "+ SONIC PI (CC0)", C_DIM);
#if FELUCCA_CPU1
            {
                char sv[12];
                cpu1_supplies(sv);                  /* (2.7) SYSVDD, VDC14 now: 1.38V 1.60V (fm1_sys.h) */
                cv_text(236 - text_w(&FONT_S, sv), 175, &FONT_S, sv, C_GRAY);
            }
#endif
            cv_text(4, 188, &FONT_S, "PHASE: CRISPYZEBRA (GPL)", C_DIM);
            cv_text(4, 201, &FONT_S, "VOICE: REF. KLATTSCH (MIT)", C_DIM);''' % (brand.VERSION, brand.REPO.upper())

# JEKT START and JEKT DEMO (losvik/starter), a button each in the editor (Projects): START the workshop a new JEKT
# starts from (the sea sounds on the four tracks, no notes), DEMO a song made with them. The files are served next to
# the editor; the offline editor fetches them from the site.
START_FILES = ("jekt-start.sloopsong", "jekt-demo.sloopsong")
START_CARD = """      <!-- JEKT START and JEKT DEMO (losvik/overlay.py) -->
      <div class="card" id="jsgroup" hidden>
        <h2 data-ic="symbol_waves">JEKT START</h2>
        <p class="dim"><b>JEKT START</b> is where a new song begins: the sea sounds on the four tracks (1 ship&rsquo;s bell,
          2 foghorn, 3 waves, 4 drums; the harmonica waits in USR3), in A minor, and no notes yet. <b>JEKT DEMO</b> is a
          song made with them, four sections A&ndash;D (HAVN, UT, STORM, HJEM) in the song order: listen to it, and borrow
          from it.</p>
        <p class="dim">Both bring <b>JEKT LYDER</b> too: sixteen sounds with names from Losvik (LOSVIK, FYR, NORDLYS,
          KAI, MAAKE, STORM&hellip;) in the user presets U17&ndash;U32. On the FM-1 they start and end the PRESETS
          list (eight of them as favourites, FAV).</p>
        <p class="dim">Both replace the sample slots USR1&ndash;USR4, the user presets U17&ndash;U32, the sections
          A&ndash;D and the loop on the FM-1 (stop it first; save a backup or export your song if you want it back).
          Your user presets U01&ndash;U16 and your settings are kept.</p>
        <p class="dim">Step by step: <a href="%SITE%learn/first-song.nb.html" target="_blank" rel="noopener">Lag din
          f&oslash;rste l&aring;t</a> (norsk), <a href="%SITE%learn/first-song.en.html" target="_blank"
          rel="noopener">Make your first song</a> (English).</p>
        <p class="bar"><button id="js-load" class="pri" data-ic="symbol_upload">Load JEKT START</button>
          <button id="jd-load" data-ic="symbol_upload">Load JEKT DEMO</button></p>
      </div>
""".replace("%SITE%", brand.SITE)
START_JS = """/* JEKT START and JEKT DEMO (losvik/overlay.py, losvik/starter/make_start.mjs): a SLOOP song file each, with the
   sample slots in "samples" (backup objects 32..35) and JEKT LYDER in "presets" (user preset patches, U17..U32), next
   to the editor, or on the site for the offline editor. The slots first (as backupRestore writes them), then the
   presets (UP_PUT, as the USER page puts one), then the song (songLoad: START has the loop only, so A..D are
   emptied) */
async function jektStartFetch(name) {
  for (const u of [name, "%swebapp/editor/" + name]) {
    try { const r = await fetch(new URL(u, location.href)); if (r.ok) return await r.json(); } catch (e) { /* the next */ }
  }
  throw new BackupError("songBadFile", name + " not found");
}
async function jektStart(rq, file, progress = () => {}) {
  songObjects(file);                                /* (the song checked before anything is written) */
  const smp = (file.samples || []).map((o) => {
    const d = b64dec(o.data || "");
    if (!BK.SAMPLES.includes(o.id) || d.length !== o.len || crc32(d) !== (o.crc >>> 0) || d.length <= SMP.DATA_OFF)
      throw new BackupError("songBadFile", `sample ${o.id}: damaged`);
    return [o.id - 32, d];
  });
  const ups = (file.presets || []).map((pt) => {
    if (!(pt.slot >= 16 && pt.slot < 32) || !Array.isArray(pt.p) || !pt.name || pt.name !== upName(pt.name))
      throw new BackupError("songBadFile", `preset ${pt.slot}: damaged`);
    return pt;
  });
  const total = smp.reduce((s, [, d]) => s + d.length - SMP.DATA_OFF, 0) || 1;
  let done = 0;
  for (const [k, d] of smp) {
    let r = parse[CMD.SMP_BEGIN](await rq(req.smpBegin(k), { timeout: 1000, retries: 0 }));
    if (r.rc) throw new BackupError("bkWrite", `USR${k + 1} begin rc ${r.rc}`);
    const data = d.subarray(SMP.DATA_OFF);
    for (let off = 0; off < data.length; off += 256) {
      const w = parse[CMD.SMP_WRITE](await rq(req.smpWrite(k, SMP.DATA_OFF + off, data.subarray(off, off + 256)), { timeout: 1000, retries: 1 }));
      if (w.rc) throw new BackupError("bkWrite", `USR${k + 1} write rc ${w.rc}`);
      done += Math.min(256, data.length - off);
      progress(done, total);
    }
    r = parse[CMD.SMP_END](await rq(req.smpEnd(k, d.subarray(0, SMP.HDR_LEN)), { timeout: 2000, retries: 0 }));
    if (r.rc) throw new BackupError("bkWrite", `USR${k + 1} end rc ${r.rc}`);
  }
  for (const pt of ups) {
    const rc = await bank.put(rq, pt.slot, pt);
    if (rc === 3) throw new BackupError("bkStop", "stop the song first");
    if (rc) throw new BackupError("bkWrite", `U${pt.slot + 1} rc ${rc}`);
  }
  await songLoadUI(file, progress);
}
for (const [id, name, what] of [["js-load", "%s", "JEKT START"], ["jd-load", "%s", "JEKT DEMO"]])
  $(id).addEventListener("click", async () => {
    if (!dev || !confirm(`Load ${what}? It replaces the sample slots USR1-USR4, the user presets U17-U32, the sections A-D and the loop on the FM-1. Stop the FM-1 first.`)) return;
    await op(async () => {
      try {
        const file = await jektStartFetch(name);
        await jektStart(rq, file, bkProgress("sfLoading"));
        try { await smpInfo(); renderSamples(); } catch (e) { /* shown by the next action */ }
        renderSlots();
        try { dev.bank = await bank.list(rq); renderBank(); } catch (e) { /* (the list comes back at the next connect) */ }
        await afterSoundChange("sfLoaded");
        sayK("sfLoaded", file.name);
      } catch (e) { bkReport(e); } finally { $("bk-prog").hidden = true; }
    });
  });
""" % (brand.SITE, START_FILES[0], START_FILES[1])

# JEKT LYDER first in the PRESETS list: eight of them are JEKT's favourites from the start (the favourites lead the
# list; the other JEKT sounds end it, and the list goes round). A favourite is a user preset slot (ui.c FAV_USER), here
# the slot of its name in losvik/starter/sounds.c. An empty slot is left out of the list (fav_list), so without JEKT
# START loaded there are none. Favourites saved on the FM-1 win, but an empty saved list keeps JEKT's: the
# favourites a SLOOP 2.7 or later saved before JEKT was installed are most often none.
JEKT_FAVS = ("LOSVIK", "FYR", "NORDLYS", "KAI", "MAAKE", "HAVBUNN", "TIDEVANN", "STORM")


def jekt_fav_init():
    names = re.findall(r'^    \{"([A-Z]+)", \d+, "', (HERE / "starter" / "sounds.c").read_text(), re.M)
    if len(names) != 16 or any(n not in names for n in JEKT_FAVS):
        sys.exit("overlay: JEKT_FAVS: not in losvik/starter/sounds.c's SOUNDS")
    keys = ["FAV_USER | %uu" % (16 + names.index(n)) for n in JEKT_FAVS] + ["FAV_NONE"] * (16 - len(JEKT_FAVS))
    return ("static uint16_t fav[FAV_N] = {   /* JEKT: JEKT LYDER %s (losvik/overlay.py) */\n    %s,\n    %s};"
            % (" ".join(JEKT_FAVS), ", ".join(keys[:8]), ", ".join(keys[8:])))


PATCHES += [
    ("firmware/src/ui.c",
     "static uint16_t fav[FAV_N] = {FAV_NONE, FAV_NONE, FAV_NONE, FAV_NONE, FAV_NONE, FAV_NONE, FAV_NONE, FAV_NONE,\n"
     "                              FAV_NONE, FAV_NONE, FAV_NONE, FAV_NONE, FAV_NONE, FAV_NONE, FAV_NONE, FAV_NONE};",
     jekt_fav_init(), 1),
    ("firmware/src/ui.c",
     "    if (r->fmagic == FAVS_MAGIC && r->fcrc == st_crc32(&r->fmagic, 4u + sizeof r->fav))\n"
     "        memcpy(fav, r->fav, sizeof fav);",
     "    if (r->fmagic == FAVS_MAGIC && r->fcrc == st_crc32(&r->fmagic, 4u + sizeof r->fav) &&\n"
     "        (r->fav[0] != FAV_NONE || r->fav[FAV_N - 1u] != FAV_NONE))   /* JEKT: none saved keeps JEKT's */\n"
     "        memcpy(fav, r->fav, sizeof fav);", 1),
]

PATCHES += [
    # JEKT START and JEKT DEMO: the card on the Projects tab, its code, shown with the song files (protocol 6)
    ("web/editor.html", "      <!-- 2.7: a song as one file (the LIVE page", START_CARD + "      <!-- 2.7: a song as one file (the LIVE page", 1),
    ("web/editor.html", '$("bk-file").addEventListener("change", async () => {', START_JS + '$("bk-file").addEventListener("change", async () => {', 1),
    ("web/editor.html", '  $("sfgroup").hidden = !(dev.info.proto >= 6);',
     '  $("sfgroup").hidden = $("jsgroup").hidden = !(dev.info.proto >= 6);', 1),
    # .. the files next to the editor on the site
    ("web/make_site.py", '    # Optional browser DSP, built separately without the hardware toolchain.\n',
     '    for f in %r:   # JEKT START and JEKT DEMO (losvik/overlay.py)\n'
     '        shutil.copy(HERE.parent / "losvik" / "starter" / f, ed / f)\n'
     '    # Optional browser DSP, built separately without the hardware toolchain.\n' % (START_FILES,), 1),
    # .. and the installer's next step
    ("web/index_pkg.html", '  <a class="ed" href="../editor/" data-t="editor"></a>\n',
     '  <a class="ed" href="../editor/" data-t="editor"></a>\n'
     '  <p><a href="../editor/#projects">Next: load JEKT START in the editor (Projects): the sea sounds, ready for'
     ' your first song</a></p>\n'
     '  <p>Then: make your first song, step by step (<a href="../../learn/first-song.nb.html">norsk</a>,'
     ' <a href="../../learn/first-song.en.html">English</a>)</p>\n', 1),
]

BLOCKS = [
    # MENU > ABOUT: JEKT by Losvik kommune, then a line for each who made it (SLOOP: isod89; Felucca: Leo Kuroshita,
    # Hügelton Instruments; the font, samples and engines as SLOOP credits them), and where the source of this build is
    ("firmware/src/ui_menu.c", r'cv_text\(4, 4, &FONT_L, "SLOOP", C_WHITE\);.*?"VOICE: REF\. KLATTSCH \(MIT\)", C_DIM\);',
     lambda: ABOUT, 1),
    # the editor's logo, top left
    ("web/editor.html", r'<svg viewBox="44 24 572 186" role="img" aria-hidden="true">.*?</svg>',
     lambda: gen_logo.inline_svg(), 1),
]


def tracked():
    out = subprocess.run(["git", "ls-files", "-co", "--exclude-standard", "-z"], cwd=ROOT, capture_output=True, check=True)
    return [f for f in out.stdout.decode().split("\0") if f and (ROOT / f).is_file()]


def stage(dst):
    dst = Path(dst).resolve()
    dst.mkdir(parents=True, exist_ok=True)
    for p in dst.iterdir():                              # (the staged tree's own build/ is kept: the build's cache)
        if p.name != "build":
            shutil.rmtree(p) if p.is_dir() and not p.is_symlink() else p.unlink()
    for f in tracked():
        (dst / f).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / f, dst / f)
    stale = []
    texts = {}

    def text(f):
        if f not in texts:
            texts[f] = (dst / f).read_text(encoding="utf-8")
        return texts[f]

    for f, old, new, n in PATCHES:
        have = text(f).count(old)
        if have != n:
            stale.append(f"{f}: expected {n} x, found {have} x: {old!r}")
        else:
            texts[f] = text(f).replace(old, new)
    for f, pat, new, n in BLOCKS:
        have = len(re.findall(pat, text(f), flags=re.S))
        if have != n:
            stale.append(f"{f}: expected {n} x, found {have} x: /{pat}/")
        else:
            rep = new()
            texts[f] = re.sub(pat, lambda m: rep, text(f), flags=re.S)
    if stale:
        sys.exit("overlay: SLOOP has changed under these changes (see losvik/UPSTREAM.md):\n  " + "\n  ".join(stale))
    for f, s in texts.items():
        (dst / f).write_text(s, encoding="utf-8")
    gen_logo.assets(dst / "assets" / "logo")             # the logo files the site and the docs read
    gen_logo.icons(dst / "web")                          # the web app's icons
    print(f"overlay: JEKT staged in {dst} ({len(PATCHES) + len(BLOCKS)} changes in {len(texts)} files)")


if __name__ == "__main__":
    if sys.argv[1:] == ["--check"]:
        with tempfile.TemporaryDirectory() as d:
            stage(d)
    elif len(sys.argv) <= 2:
        stage(sys.argv[1] if len(sys.argv) == 2 else ROOT / "build" / "jekt")
    else:
        sys.exit(__doc__)
