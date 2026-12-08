#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""JEKT's own pages on the site (jekt.losol.no), around SLOOP's (web/make_site.py):

  index.html                  the front page: what JEKT is, and three steps (install, JEKT START, the first song)
  learn/index.html            the tutorials
  learn/NAME.LANG.html        each tutorial of losvik/learn (NAME.nb.md, NAME.en.md), as a page

SLOOP's pages stay where they are, below: webapp/installer/, webapp/editor/ (make_site.py). Run after make_site.py,
on the same folder (the front page replaces its redirect to the installer):

  python3 losvik/site.py OUT_DIR

Every link from these pages to another page of the site is checked: the build fails on one that leads nowhere.
"""
import html
import posixpath
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import brand  # noqa: E402
import gen_logo  # noqa: E402

LEARN = HERE / "learn"
LANGS = {"nb": "Norsk", "en": "English"}
SLOOP_PAGES = ("webapp/installer/", "webapp/editor/")   # (make_site.py's: there when it ran before)


# ---- markdown: the part the tutorials use (headings, paragraphs, lists, tables, quotes, rules, inline marks) ----
def inline(s):
    s = html.escape(s, quote=False)
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
    s = re.sub(r"(?<![*\w])\*(?!\s)(.+?)(?<!\s)\*(?![*\w])", r"<i>\1</i>", s)

    def link(m):
        text, url = m.group(1), m.group(2)
        ext = re.match(r"https?://", url) and not url.startswith(brand.SITE)
        return f'<a href="{html.escape(url)}"' + (' target="_blank" rel="noopener"' if ext else "") + f">{text}</a>"
    return re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", link, s)


def frontmatter(text):
    meta = {}
    if text.startswith("---\n"):
        head, text = text[4:].split("\n---\n", 1)
        for line in head.splitlines():
            k, _, v = line.partition(":")
            meta[k.strip()] = v.strip()
    return meta, text


def markdown(text):
    lines, out, i = text.splitlines(), [], 0

    def block_end(j):
        return j >= len(lines) or not lines[j].strip()

    while i < len(lines):
        line = lines[i]
        if not line.strip():
            i += 1
        elif m := re.match(r"(#{1,4}) (.*)", line):
            n = len(m.group(1))
            out.append(f"<h{n}>{inline(m.group(2))}</h{n}>")
            i += 1
        elif re.fullmatch(r"-{3,}", line.strip()):
            out.append("<hr>")
            i += 1
        elif line.startswith(">"):
            q = []
            while i < len(lines) and lines[i].startswith(">"):
                q.append(lines[i][1:].strip())
                i += 1
            out.append(f"<blockquote><p>{inline(' '.join(q))}</p></blockquote>")
        elif line.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                if not all(re.fullmatch(r":?-+:?", c) for c in cells):
                    rows.append(cells)
                i += 1
            head = "".join(f"<th>{inline(c)}</th>" for c in rows[0])
            body = "".join("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>" for r in rows[1:])
            out.append(f"<table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>")
        elif m := re.match(r"(\d+\.|-) ", line):
            tag = "ol" if m.group(1) != "-" else "ul"
            start = int(m.group(1)[:-1]) if tag == "ol" else 1
            items = []
            while i < len(lines) and (m := re.match(r"(\d+\.|-) (.*)", lines[i])) and \
                    (m.group(1) == "-") == (tag == "ul"):
                item = [m.group(2)]
                i += 1
                while i < len(lines) and lines[i].startswith("  ") and lines[i].strip():
                    item.append(lines[i].strip())
                    i += 1
                items.append(f"<li>{inline(' '.join(item))}</li>")
            out.append(f"<{tag}" + (f' start="{start}"' if start != 1 else "") + f">{''.join(items)}</{tag}>")
        else:
            p = []
            while not block_end(i) and not re.match(r"(#{1,4} |>|\||(\d+\.|-) |-{3,}$)", lines[i]):
                p.append(lines[i].strip())
                i += 1
            out.append(f"<p>{inline(' '.join(p))}</p>")
    return "\n".join(out)


# ---- the pages ---------------------------------------------------------------------------------------------------
CSS = """
  :root { --bg: #000; --fg: #f2f2f2; --dim: #8a8a92; --tile: #16161a; --line: #2a2a30; --teal: %(teal)s;
          --t1: %(t1)s; --t2: %(t2)s; --t3: %(t3)s; --t4: %(t4)s; }
  * { box-sizing: border-box; }
  body { margin: 0; background: var(--bg); color: var(--fg);
         font: 16px/1.6 "Helvetica Neue", -apple-system, BlinkMacSystemFont, Arial, sans-serif; }
  main { max-width: 720px; margin: 0 auto; padding: 28px 18px 56px; }
  header { display: flex; align-items: center; justify-content: space-between; gap: 12px; }
  header .logo svg { display: block; width: 210px; height: auto; }
  header nav a { color: var(--dim); margin-left: 16px; font-size: 14px; }
  .strip { display: flex; height: 4px; margin: 18px 0 30px; }
  .strip i { flex: 1; } .strip i:nth-child(1) { background: var(--t1); } .strip i:nth-child(2) { background: var(--t2); }
  .strip i:nth-child(3) { background: var(--t3); } .strip i:nth-child(4) { background: var(--t4); }
  a { color: inherit; }
  h1 { font-size: 30px; line-height: 1.2; margin: 0 0 14px; }
  h2 { font-size: 21px; margin: 34px 0 10px; color: var(--teal); }
  h3 { font-size: 17px; margin: 24px 0 8px; }
  .lead { font-size: 20px; line-height: 1.45; margin: 0 0 28px; }
  .steps { display: grid; grid-template-columns: repeat(3, 1fr); gap: 8px; margin: 0 0 30px; }
  .step { display: block; background: var(--tile); padding: 14px 14px 16px; border-top: 3px solid var(--c);
          text-decoration: none; }
  .step:hover { background: #1f1f25; }
  .step b { display: block; color: var(--c); font-size: 13px; letter-spacing: .1em; text-transform: uppercase; }
  .step strong { display: block; font-size: 19px; margin: 6px 0 4px; }
  .step span { display: block; color: var(--dim); font-size: 14px; line-height: 1.45; }
  .langs a { margin-right: 14px; }
  table { border-collapse: collapse; width: 100%%; margin: 0 0 16px; font-size: 15px; }
  th, td { text-align: left; padding: 7px 10px; border-bottom: 1px solid var(--line); vertical-align: top; }
  th { color: var(--dim); font-weight: 500; }
  blockquote { margin: 0 0 16px; padding: 10px 16px; background: var(--tile); border-left: 3px solid var(--teal); }
  blockquote p { margin: 0; }
  code { background: var(--tile); padding: 1px 5px; }
  ol, ul { padding-left: 24px; } li { margin: 0 0 6px; }
  hr { border: 0; border-top: 1px solid var(--line); margin: 34px 0 18px; }
  .small, footer { color: var(--dim); font-size: 13.5px; }
  footer { margin-top: 44px; border-top: 1px solid var(--line); padding-top: 16px; }
  @media (max-width: 620px) { .steps { grid-template-columns: 1fr; } h1 { font-size: 25px; } }
""" % {"teal": brand.hexc(brand.PALETTE[3]), **{f"t{k + 1}": brand.hexc(c) for k, c in enumerate(brand.TRACKS)}}

FOOTER = (f'JEKT {brand.VERSION}, {brand.OWNER}. JEKT is '
          '<a href="https://github.com/isod89/sloop-fm1" target="_blank" rel="noopener">SLOOP</a> by isod89 in the '
          'colours and sounds of Losvik; SLOOP is based on Felucca by Leo Kuroshita (@kurogedelic), Hügelton '
          f'Instruments. GPL-3.0 (<a href="https://github.com/{brand.REPO}" target="_blank" rel="noopener">source</a>). '
          'M-VAVE and FM-1 are trademarks of their respective owners.')


def page(title, body, root, lang="en", description=""):
    """a page of the site; root: the way back to the top ("" or "../")"""
    return f"""<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(description)}">
<link rel="icon" href="{root}webapp/icon-192.png">
<style>{CSS}</style>
</head>
<body>
<main>
<header>
  <a class="logo" href="{root or './'}" aria-label="JEKT">{gen_logo.inline_svg()}</a>
  <nav><a href="{root}learn/">Learn</a><a href="{root}webapp/installer/">Install</a><a href="{root}webapp/editor/">Editor</a></nav>
</header>
<div class="strip"><i></i><i></i><i></i><i></i></div>
{body}
<footer>{FOOTER}</footer>
</main>
</body>
</html>
"""


def tutorials():
    """{name: {lang: (meta, markdown)}} from losvik/learn, in their order"""
    out = {}
    for f in sorted(LEARN.glob("*.*.md")):
        name, lang = f.name[:-3].rsplit(".", 1)
        if lang not in LANGS:
            sys.exit(f"site: {f.name}: the language must be one of {', '.join(LANGS)}")
        meta, text = frontmatter(f.read_text(encoding="utf-8"))
        if not meta.get("title"):
            sys.exit(f"site: {f.name}: no title in its front matter")
        out.setdefault(name, {})[lang] = (meta, text)
    return dict(sorted(out.items(), key=lambda kv: (int(next(iter(kv[1].values()))[0].get("order", 99)), kv[0])))


def langs_of(name, tut, root):
    return " ".join(f'<a href="{root}learn/{name}.{lang}.html">{LANGS[lang]}</a>' for lang in LANGS if lang in tut)


def front(tuts):
    first = next(iter(tuts))
    nb_first = "nb" if "nb" in tuts[first] else next(iter(tuts[first]))
    body = f"""<h1>JEKT, the synth of {brand.OWNER}</h1>
<p class="lead">An M-VAVE FM-1 with JEKT on it is a small synth and groovebox: four tracks, a sequencer, songs in
parts, and the sounds of the sea, from the ship's bell to the foghorn. Install it from the browser, and make your first
song in an hour.</p>
<div class="steps">
  <a class="step" style="--c: var(--t1)" href="webapp/installer/"><b>Step 1</b><strong>Install JEKT</strong>
    <span>Connect the FM-1 with a USB cable, in Chrome or Edge. About two minutes.</span></a>
  <a class="step" style="--c: var(--t2)" href="webapp/editor/#projects"><b>Step 2</b><strong>Load JEKT START</strong>
    <span>In the editor: the sea sounds on the tracks, and the JEKT sounds in the presets.</span></a>
  <a class="step" style="--c: var(--t3)" href="learn/{first}.{nb_first}.html"><b>Step 3</b><strong>Make your first song</strong>
    <span>A beat, a bass, a tune and the waves, in two parts. About 45 minutes.</span></a>
</div>
<h2>Learn</h2>
""" + "\n".join(f'<p><b>{html.escape(next(iter(t.values()))[0]["title"])}</b> '
                f'<span class="langs">{langs_of(n, t, "")}</span></p>' for n, t in tuts.items()) + f"""
<p><a href="learn/">All the tutorials</a></p>
<h2>Tools</h2>
<p><a href="webapp/installer/">The installer</a>: puts JEKT {brand.VERSION} on an FM-1, or takes it back to the
M-VAVE firmware.<br>
<a href="webapp/editor/">The editor</a>: every sound, pattern and setting of the FM-1 from the browser, and the songs
and backups.<br>
<a href="https://github.com/{brand.REPO}/releases" target="_blank" rel="noopener">The releases</a>: the firmware as a
file, and the whole site to keep.</p>
"""
    return page(f"JEKT - {brand.OWNER}", body, "", "en",
                f"JEKT, the synth of {brand.OWNER}: SLOOP for the M-VAVE FM-1, with the sounds of the sea.")


def learn_index(tuts):
    body = "<h1>Learn</h1>\n<p class=\"lead\">Tutorials for JEKT, in Norwegian and English.</p>\n" + "\n".join(
        f'<h3>{html.escape(next(iter(t.values()))[0]["title"])}</h3>\n'
        f'<p>{html.escape(next(iter(t.values()))[0].get("description", ""))}</p>\n'
        f'<p class="langs">{langs_of(n, t, "../")}</p>' for n, t in tuts.items())
    return page(f"Learn - JEKT", body, "../", "en", "Tutorials for JEKT.")


def tutorial(name, lang, meta, text, tut):
    others = " ".join(f'<a href="{name}.{o}.html" hreflang="{o}">{LANGS[o]}</a>' for o in LANGS if o in tut and o != lang)
    body = (f'<p class="small langs">{others}</p>\n' if others else "") + markdown(text)
    return page(f'{meta["title"]} - JEKT', body, "../", lang, meta.get("description", ""))


def check_links(out, pages):
    """every relative link of these pages leads to a page of the site"""
    bad = []
    for rel, text in pages.items():
        for href in re.findall(r'href="([^"]+)"', text):
            if re.match(r"[a-z]+:", href) or href.startswith("#"):
                continue
            path = href.split("#")[0]
            target = posixpath.normpath(posixpath.join(posixpath.dirname(rel), path))
            if target == ".":
                target = "index.html"
            elif path.endswith("/"):
                target += "/index.html"
            if target not in pages and not (out / target).exists() and \
                    not any(target.startswith(p) for p in SLOOP_PAGES + ("webapp/icon-192.png",)):
                bad.append(f"{rel}: {href}")
    if bad:
        sys.exit("site: links that lead nowhere:\n  " + "\n  ".join(bad))


def main(out):
    out = Path(out)
    tuts = tutorials()
    if not tuts:
        sys.exit("site: no tutorials in losvik/learn")
    pages = {"index.html": front(tuts), "learn/index.html": learn_index(tuts)}
    for name, t in tuts.items():
        for lang, (meta, text) in t.items():
            pages[f"learn/{name}.{lang}.html"] = tutorial(name, lang, meta, text, t)
    for rel, text in pages.items():
        if re.search(r"\*\*|\]\(|^#+ ", re.sub(r"<[^>]+>", "", text), re.M):
            sys.exit(f"site: {rel}: markdown left in it")
    check_links(out, pages)
    for rel, text in pages.items():
        (out / rel).parent.mkdir(parents=True, exist_ok=True)
        (out / rel).write_text(text, encoding="utf-8")
    print(f"site: {out}: " + ", ".join(pages))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
