# JEKT og upstream

JEKT står på to skuldre:

- **SLOOP** av isod89 – <https://github.com/isod89/sloop-fm1> – groovebox-fastvaren alt her er.
- **Felucca** av Leo Kuroshita / Hügelton Instruments – <https://github.com/hugelton/Felucca> – som SLOOP bygger på.

Dette repoet er SLOOP, urørt, pluss mappa `losvik/` (og `.github/`). **Ingen av SLOOPs filer er endret her.**
Losvik-drakten legges på en kopi av treet når vi bygger:

```
losvik/overlay.py   kopierer treet til build/jekt/ og gjør endringene der
losvik/brand.py     navn, lenker og farger – ett sted
losvik/gen_logo.py  logoen (står inn for tools/gen_logo.py)
losvik/art/         våpenskjold og skrift, klippet fra kommunens logo
losvik/havpakke/    lyder fra sjøen (CC0), laget av losvik/gen_havpakke.py
```

## Ta inn en ny SLOOP

```bash
sh losvik/sync-upstream.sh
```

Det henter `main` fra isod89/sloop-fm1, fletter den inn og kjører `losvik/check.sh`. Flettingen kan ikke gi
konflikter så lenge vi holder oss til `losvik/` og `.github/`.

Hver endring i `overlay.py` peker på nøyaktig den teksten den bytter ut. Har SLOOP endret den teksten, stopper
skriptet og lister alle endringene som ikke lenger treffer:

```
overlay: SLOOP has changed under these changes (see losvik/UPSTREAM.md):
  firmware/src/gfx.c: expected 1 x, found 0 x: 'TE_COL_DEF[4] = {...'
```

Åpne fila, finn den nye teksten, oppdater linja i `PATCHES`, kjør `sh losvik/check.sh` igjen. Skjermbildene fra
testen ligger i `build/jekt/build/host/` (`page-splash.ppm`, `page-about.ppm`, `page-tracks.ppm`).

## Bygge

```bash
sh losvik/build.sh
```

Krever det samme som SLOOP (se `BUILDING.md`): JieLi-verktøykjeden og tre filer fra AC79-SDK-en. Resultat:
`build/jekt/build/felucca.fwsc` og installasjonsnettstedet i `build/jekt-site/`.

## Hva JEKT endrer – og ikke

Endrer: oppstartsbildet, navnet og kildelenken på ABOUT-siden, de fire sporfargene, skjermpaletten CYAN → LOSVIK
(samme plass, standard på en ny FM-1), logo/farger/tittel i nettredigereren og installeren, ikonene.

Endrer ikke: versjonsstrengen (`SLOOP 2.8.5` – redigereren og installeren kjenner fastvaren på den), USB-navnet,
filformater, lagrede innstillinger, lyden, og hver eneste kreditering. En FM-1 kan gå fra SLOOP til JEKT og
tilbake uten å miste noe.

Oppstartsbildet må holde seg under 4635 byte RLE (størrelsen på SLOOPs eget): flashen er full, og
`tools/build.py` faller tilbake til tekstlogo hvis den renner over. `gen_logo.py` stopper om vi går over.

## Lisens

Koden i `losvik/` er GPL-3.0-only som resten. Losvik kommunes logo og våpenskjold (`losvik/art/`, `losvik/logo/`)
tilhører Losvik kommune og er ikke dekket av GPL. Havpakken er CC0 (kilder i `losvik/havpakke/CREDITS.txt`).
