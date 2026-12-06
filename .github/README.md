<p align="center"><img src="../losvik/logo/jekt-logo.png" alt="JEKT – Losvik kommune" width="520"></p>

<p align="center"><b>JEKT – Losvik kommunes synth for M-VAVE FM-1.</b><br>
Vill, vakker og nådeløs.</p>

---

JEKT er groovebox-fastvaren **[SLOOP](https://github.com/isod89/sloop-fm1)** av isod89, i Losvik kommunes farger og
med kommunens våpenskjold på oppstartsskjermen. SLOOP bygger igjen på **[Felucca](https://github.com/hugelton/Felucca)**
av Leo Kuroshita / Hügelton Instruments. Felucca, sloop, jekt: tre seilskuter, og den siste er vår egen fra
nordnorskekysten.

Alt JEKT kan, er SLOOPs og Feluccas verk: fire spor, tolv syntesemotorer, trommemaskin, sekvenser, effekter,
nettredigerer. Vi har byttet logo og farger, og lagt ved en pakke med lyder fra sjøen. Takk til isod89, Leo Kuroshita
og alle som har bidratt til de to prosjektene.

<p align="center"><img src="../losvik/logo/jekt-screens.png" alt="JEKT på FM-1-skjermen: oppstart, ABOUT, spor og trommer" width="560"></p>

## Hva er annerledes enn SLOOP

| | |
| --- | --- |
| Oppstart | Våpenskjoldet, JEKT og LOSVIK KOMMUNE over fire bølger – og under: `SLOOP 2.8.5`, `based on felucca` |
| Farger | De fire sporene: fjord, tang, sand og bøye. Skjermpaletten LOSVIK (kommunens blågrønne) er standard |
| ABOUT | `JEKT – BASED ON SLOOP AND FELUCCA`, alle krediteringer som før, kildelenke hit |
| Nett | Redigerer og installer i samme drakt |
| Lyder | [Havpakken](../losvik/havpakke): bølger, tåkelur, skipsklokke, munnspill, båtsmannspipe og havblikk (CC0) |

Ellers er det SLOOP 2.8.5, bit for bit i lyden. Prosjekter, lyder og innstillinger er de samme, og en FM-1 kan gå
mellom SLOOP og JEKT uten å miste noe.

## Bruke JEKT

Håndbøkene er SLOOPs, og gjelder uendret:
[Complete guide](../GUIDE.md) · [Manual](../SLOOP.md) · [README for SLOOP](../README.md) ·
[Guide en français](../DEMARRAGE-RAPIDE-FR.md)

**Havpakken:** åpne nettredigereren, gå til Samples, og slipp WAV-filene fra en mappe i
[`losvik/havpakke`](../losvik/havpakke) på en ledig plass (USR1–USR4). Tonehøydene står i
[`pack.json`](../losvik/havpakke/pack.json).

## Bygge og vedlikeholde

```bash
sh losvik/build.sh
```

Se [`losvik/UPSTREAM.md`](../losvik/UPSTREAM.md) for hvordan JEKT ligger som et lag oppå SLOOP uten å endre én av
SLOOPs filer, og hvordan en ny SLOOP-versjon tas inn med `sh losvik/sync-upstream.sh`.

## Veien videre

- En egen side for å legge JEKT inn på FM-1 fra nettleseren, og en opplæring på norsk og engelsk til bruk i
  musikkundervisning – sammen med [lectio-docs](https://github.com/losol/lectio-docs).
  Se [briefen](../losvik/LECTIO-BRIEF.md).

## Lisens og varemerker

GPL-3.0-only, som SLOOP og Felucca; se [LICENSING.md](../LICENSING.md) for alt JEKT arver. Losvik kommunes logo og
våpenskjold tilhører Losvik kommune. «Felucca» og «Hügelton Instruments» er Hügelton Instruments' navn. «M-VAVE» og
«FM-1» tilhører sine eiere; JEKT er uavhengig fastvare og har ingen tilknytning til dem. Ingen garanti: du legger
inn fastvaren på eget ansvar.
