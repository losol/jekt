# Brief til lectio-docs: JEKT-nettsted med fastvareinstallasjon og opplæring

Fra: JEKT (`losol/jekt`), Losvik kommunes utgave av SLOOP for M-VAVE FM-1.
Til: lectio-docs (`losol/lectio-docs`).
Status: ønskeliste, ikke bestilling. Lest mot lectio-docs slik det står i dag (site-builder med React Router,
`MarkdownContent`, `site.config.ts` med tittel og GitHub-lenke).

## Hva vi vil lage

Ett nettsted for JEKT, bygd med lectio:

1. **Installer** – en side der folk kobler FM-1 til med USB og legger inn JEKT-fastvaren fra nettleseren.
2. **Opplæring** – en veiledning på **norsk og engelsk** i bruk av JEKT, blant annet til musikkundervisning.

## Hva installasjonen krever teknisk

Selve protokollen finnes ferdig i JEKT-repoet og skal ikke skrives om: `web/fm1pkg.js` (pakkeformat, SHA-256) og
`web/fm1ota.js` (klassen `Updater`, M-UPGRADE-protokollen over Web MIDI), til sammen ca. 15 kB uten avhengigheter.
Dagens side er `web/index_pkg.html`. Nettleseren trenger:

| Krav | Hvorfor |
| --- | --- |
| `navigator.requestMIDIAccess({ sysex: true })` | all overføring går som SysEx over USB-MIDI |
| sikker kontekst (https) | Web MIDI og `crypto.subtle.digest` finnes bare der |
| fastvarepakken (`.fwsc`, ca. 600 kB binær) fra **samme opphav**, hentet med `fetch` | siden sjekker SHA-256 mot en verdi som bygges inn |
| at siden står åpen og urørt i 1–2 minutter | FM-1 starter på nytt i oppdateringslaster underveis og dukker opp som ny MIDI-port |

Web MIDI med SysEx finnes i Chrome, Edge og Opera (og Firefox med egen tillatelse), ikke i Safari eller på iOS.

## Hva vi trenger fra lectio-docs

Sortert etter hvor nødvendig det er.

### Må ha (for installer-siden)

1. **Interaktive komponenter på en innholdsside.** En måte for verten å koble en egen React-komponent inn i en
   markdown-side, f.eks. en blokk `::fm1-installer` eller en navngitt komponent verten registrerer i
   `MarkdownContent` sitt `components`-kart. I dag er det ingen åpning for dette i site-builder.
   - Komponenten må kunne være **bare klient** (ingen prerendering av innholdet; `navigator` finnes ikke i Node).
     Prerendret HTML viser en plassholder.
   - Komponenten og protokollkoden blir liggende i JEKT-repoet. De er **GPL-3.0**, lectio er MIT: lectio skal bare
     tilby den generiske åpningen, ikke ta inn koden.
2. **Statiske filer som følger med uendret.** En mappe (f.eks. `public/` eller en `assets`-nøkkel i config) som
   kopieres byte for byte til utdata, med forutsigbar URL: `firmware/sloop-2.8.5.fwsc`, `pack.json` og WAV-filer
   til havpakken, bilder. Ingen omskriving, ingen hashing av filnavn (eller et manifest vi kan slå opp i).
3. **Ingen hoder som stenger MIDI.** Hvis nettstedet setter `Permissions-Policy`, må `midi=(self)` være med.
   En eventuell CSP må tillate sidens egne skript og `fetch` mot eget opphav. Siden må ikke ligge i en iframe.

### Bør ha (for opplæringen)

4. **To språk.** Parallelle innholdstrær (`nb/`, `en/`) fra samme repo, språk i URL, språkvelger i toppen,
   søkeindeks per språk, og en lenke mellom en side og oversettelsen av den (felles nøkkel i frontmatter).
   `site.title` og navigasjonstekster per språk.
5. **Tema fra verten.** Farger og logo fra konfigurasjon: Losvik-blågrønn `#1487a1`, hvit, våpenskjoldet som logo
   og favicon. I dag er det bare `title` og `githubUrl`.
6. **Bilder og lyd i markdown.** Skjermbilder av FM-1 (240 × 240 px, skal skaleres med `image-rendering: pixelated`),
   og `<audio>` for lydeksempler. Relative stier fra markdown-fila må overleve innsamlingen.
7. **Innsamling fra en undermappe.** JEKT holder alt sitt eget under `losvik/` for å kunne flette inn nye
   SLOOP-versjoner uten konflikter. Innholdet vil ligge i `losvik/docs/**`; SLOOPs egne håndbøker i roten
   (`GUIDE.md`, `SLOOP.md`) vil vi kunne ta med som egne seksjoner uten å flytte dem.

### Kjekt å ha

8. Trinn-for-trinn-blokker («1. Koble til», «2. Trykk Installer») og faresignal-/tipsbokser, til undervisningsopplegg.
9. Utskriftsvennlig stilark, så en lærer kan skrive ut en økt.
10. Mulighet for at en side kan slå av sidemeny/innholdsfortegnelse (installer-siden bør være ren).

## Hva JEKT leverer selv

- Installer-komponenten (React, rundt `Updater` fra `fm1ota.js`), med tekster på norsk og engelsk og en tydelig
  melding i nettlesere uten Web MIDI.
- Fastvarepakken og SHA-256 fra `losvik/build.sh`, lagt i den statiske mappa av byggejobben.
- Alt innhold (markdown, bilder, lyd).

## Åpne spørsmål

- Skal nettstedet bygges i JEKT-repoet (lectio som avhengighet, `lectio`-CLI) eller som en egen vert-app?
- Cloudflare som for lectio.losol.no, eller GitHub Pages? Begge gir https; hodene i punkt 3 settes ulikt.
- Er punkt 1 best løst i `@eventuras/markdown` (direktiver) eller i site-builder (komponentkart fra config)?
