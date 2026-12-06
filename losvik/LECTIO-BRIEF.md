# Brief for lectio-docs: a JEKT site with firmware install and tutorial

From: JEKT (`losol/jekt`), Losvik kommune's edition of SLOOP for the M-VAVE FM-1.
To: lectio-docs (`losol/lectio-docs`).
Status: a wish list, not an order. Read against lectio-docs as it stands today (the site-builder on React Router,
`MarkdownContent`, `site.config.ts` with a title and a GitHub link).

## What we want to make

One site for JEKT, built with lectio:

1. **Installer** – a page where people connect their FM-1 by USB and install the JEKT firmware from the browser.
2. **Tutorial** – a guide to using JEKT in **Norwegian and English**, among other things for music teaching.

## What the install needs technically

The protocol itself is already in the JEKT repository and is not to be rewritten: `web/fm1pkg.js` (the package
format, SHA-256) and `web/fm1ota.js` (the `Updater` class, the M-UPGRADE protocol over Web MIDI), about 15 kB in
all, with no dependencies. Today's page is `web/index_pkg.html`. The browser needs:

| Requirement | Why |
| --- | --- |
| `navigator.requestMIDIAccess({ sysex: true })` | every transfer is SysEx over USB-MIDI |
| a secure context (https) | Web MIDI and `crypto.subtle.digest` exist only there |
| the firmware package (`.fwsc`, about 600 kB binary) from the **same origin**, read with `fetch` | the page checks its SHA-256 against a value built into it |
| the page left open and untouched for 1–2 minutes | the FM-1 restarts into its update loader on the way and shows up as a new MIDI port |

Web MIDI with SysEx is in Chrome, Edge and Opera (and Firefox with its own permission), not in Safari or on iOS.

## What we need from lectio-docs

In order of how much we need it.

### Must have (for the installer page)

1. **Interactive components in a content page.** A way for the host to plug its own React component into a
   markdown page, e.g. a `::fm1-installer` block or a named component the host registers in `MarkdownContent`'s
   `components` map. Today the site-builder has no opening for this.
   - The component must be able to be **client only** (no prerendering of its contents; `navigator` does not
     exist in Node). The prerendered HTML shows a placeholder.
   - The component and the protocol code stay in the JEKT repository. They are **GPL-3.0**, lectio is MIT: lectio
     should only offer the generic opening, not take in the code.
2. **Static files passed through unchanged.** A folder (e.g. `public/` or an `assets` key in the config) copied
   byte for byte to the output, at a predictable URL: `firmware/sloop-2.8.5.fwsc`, the sea pack's `pack.json` and
   WAV files, images. No rewriting, no hashed file names (or a manifest we can look them up in).
3. **No headers that shut out MIDI.** If the site sets `Permissions-Policy`, it must include `midi=(self)`. Any
   CSP must allow the page's own scripts and `fetch` from its own origin. The page must not be in an iframe.

### Should have (for the tutorial)

4. **Two languages.** Parallel content trees (`nb/`, `en/`) from the same repository, the language in the URL, a
   language switch in the header, a search index per language, and a link between a page and its translation
   (a shared key in the front matter). `site.title` and the navigation's labels per language.
5. **A theme from the host.** Colours and logo from the configuration: Losvik teal `#1487a1`, white, the crest as
   logo and favicon. Today there are only `title` and `githubUrl`.
6. **Images and sound in markdown.** Screenshots of the FM-1 (240 × 240 px, to be scaled with
   `image-rendering: pixelated`), and `<audio>` for sound examples. Paths relative to the markdown file must survive
   the collection.
7. **Collecting from a subfolder.** JEKT keeps everything of its own under `losvik/` so that new SLOOP releases
   merge without conflicts. The content will live in `losvik/docs/**`; we would like to include SLOOP's own manuals
   in the root (`GUIDE.md`, `SLOOP.md`) as sections of their own without moving them.

### Nice to have

8. Step-by-step blocks ("1. Connect", "2. Press Install") and warning / tip boxes, for lesson plans.
9. A print stylesheet, so a teacher can print a lesson.
10. A way for a page to turn off the side menu / table of contents (the installer page should be clean).

## What JEKT provides itself

- The installer component (React, around `Updater` from `fm1ota.js`), with its texts in Norwegian and English and a
  clear message in browsers without Web MIDI.
- The firmware package and its SHA-256 from `losvik/build.sh`, put in the static folder by the build job.
- All the content (markdown, images, sound).

## Open questions

- Should the site be built in the JEKT repository (lectio as a dependency, the `lectio` CLI) or as a host app of
  its own?
- Cloudflare as for lectio.losol.no, or GitHub Pages? Both give https; the headers in point 3 are set differently.
- Is point 1 best solved in `@eventuras/markdown` (directives) or in the site-builder (a component map from the
  config)?
