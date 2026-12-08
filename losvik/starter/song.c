/* SPDX-License-Identifier: GPL-3.0-only */
/* JEKT START and JEKT DEMO, made with SLOOP's own code (the sequencer, the projects, the arranger), so what it writes
 * is byte for byte what the FM-1 stores. JEKT START is the workshop a new JEKT starts from: the sea sounds on the four
 * tracks, no notes yet. JEKT DEMO is a song made with them. Built and run by losvik/starter/make_start.mjs:
 *
 *   song SLOTS.bin OUTDIR
 *
 * SLOTS.bin: the four user sample slots USR1..USR4 as the FM-1's flash holds them (make_start.mjs: the sea pack,
 * through the web editor's own buildSlot). Writes into OUTDIR: start.bin (JEKT START's working loop: the sounds, no
 * notes), proj0.bin (the demo's working loop), projA..D.bin (its sections), order.bin (its song: settings bytes
 * 48..83, arr_config_t) and preview.wav (the demo, as it plays).
 *
 * The sounds: USR1 SHIPBELL (track 1), USR2 FOGHORN (track 2), USR3 HARMONIC and USR4 WAVES (track 3), the ACOUSTIC
 * kit (track 4). A minor, 84 BPM, four bars a section:
 *   A HAVN   the harbour: waves, the ship's bell, the foghorn far away
 *   B UT     out to sea: the drums, the foghorn bass, the bell's tune
 *   C STORM  the storm: the harmonica's tune, harder drums, the bell's chords
 *   D HJEM   home: the bell's tune once more over the waves */
#include <stdint.h>
#define FELUCCA_ARRANGER 1
static uint32_t host_slots[4u * 0x14000u / 4u];          /* USR1..4, as in tests/userkit_test.c */
#define SMP_USER_XIP(k) ((const uint8_t *)host_slots + (k) * SMP_USER_SIZE)
#define main hostsim_main
#include "hostsim.c"
#undef main
#define PROJ_HOST 1
static uint32_t trk_def_engine(uint32_t i)       /* ui.c TRK_DEF: ANALOG, DIGITAL, SAMPLE */
{
    static const uint8_t E[NPART] = {0, 1, 4};
    return i < NPART ? E[i] : 0u;
}
#include "project.c"
static struct { uint8_t force; } ui;
static uint8_t sync_reload;
#include "arranger_scene.c"

enum { USR1 = 0, USR2, USR3, USR4 };
#define ENG_SAMPLE_I 4u                       /* engines.c: ANALOG, DIGITAL, ..., SAMPLE */
#define SET_USR(k) (8 + (k))                  /* the SAMPLE engine's SET: 8 built-in sets, then USR1..USR4 */
#define KIT_ACOUSTIC 0
#define BPM 84
#define LEN 64u                               /* four bars of 1/16 */

static void fail(const char *what)
{
    fprintf(stderr, "song: %s\n", what);
    exit(1);
}

/* track t plays sample slot `slot`, from the factory preset `preset` of SAMPLE (its envelope and sends) */
static void sea_sound(track_t *t, uint32_t slot, uint32_t preset, int32_t level, int32_t rel, int32_t rev, int32_t dly)
{
    host_preset(t, ENG_SAMPLE_I, preset);
    if (strcmp(ENGINES[ENG_SAMPLE_I]->name, "SAMPLE"))
        fail("engine 4 is not SAMPLE");
    t->p[P_E0] = SET_USR(slot);
    t->p[P_E1] = 0;                           /* TUNE */
    t->p[P_E2] = 0;                           /* BITS */
    t->p[P_E4] = 127;                         /* CUT */
    t->p[P_TRANS] = 0;
    t->p[P_LEVEL] = (int16_t)level;
    t->p[P_REL] = (int16_t)rel;
    t->p[P_REV] = (int16_t)rev;
    t->p[P_DLY] = (int16_t)dly;
    t->p[P_ROOT] = 9;                         /* A */
    t->p[P_SCALE] = 2;                        /* MIN: SEL's chords and the keys in A minor */
}

static void pattern_clear(void)
{
    uint32_t i;
    for (i = 0; i < NTRK; i++) {
        steps_clear(&trk[i]);
        trk[i].p[P_SLEN] = LEN;
        trk[i].p[P_SDIV] = 2;                 /* 1/16 */
        trk[i].p[P_SGATE] = 100;
        trk[i].p[P_AMODE] = 0;
    }
}

/* notes (up to 4, 0-terminated) on step `at`, held for `len` steps (ties after it) */
static void note(track_t *t, uint32_t at, uint32_t len, const uint8_t *n, uint32_t accent)
{
    uint32_t k = 0, i;
    while (k < 4u && n[k])
        k++;
    put_step(t, at % LEN, k, n, ST_NOTE, accent ? SF_ACCENT : 0u);
    for (i = 1; i < len; i++)
        put_step(t, (at + i) % LEN, 0, n, ST_TIE, 0);
}
#define N(t, at, len, ...) note(t, at, len, (const uint8_t[]){__VA_ARGS__, 0}, 0)
#define NA(t, at, len, ...) note(t, at, len, (const uint8_t[]){__VA_ARGS__, 0}, 1)

/* a melody: pairs of (step, note), each held until the next one (or `last` steps for the last) */
static void tune(track_t *t, const uint8_t *m, uint32_t n, uint32_t last, uint32_t gap)
{
    uint32_t i;
    for (i = 0; i < n; i++) {
        uint32_t at = m[2 * i], len = i + 1u < n ? m[2 * i + 2] - at : last;
        uint8_t k[2] = {m[2 * i + 1], 0};
        note(t, at, len > gap ? len - gap : 1u, k, at % 16u == 0u);
    }
}

/* the drum track: GM notes per step */
static void hit(uint32_t at, const uint8_t *n, uint32_t accent)
{
    uint8_t all[4];
    uint32_t k = 0, i;
    const dstep_t *d = &TDRUM->dstep[at];
    for (i = 0; i < DRUM_LANES && k < 4u; i++)       /* (what the step has already, kept) */
        if (d->on[i / 8u] >> (i % 8u) & 1u)
            all[k++] = LANE_NOTE[i];
    for (i = 0; n[i] && k < 4u; i++)
        all[k++] = n[i];
    put_step(TDRUM, at, k, all, ST_NOTE, accent ? SF_ACCENT : 0u);
}
#define H(at, ...) hit(at, (const uint8_t[]){__VA_ARGS__, 0}, 0)
#define HA(at, ...) hit(at, (const uint8_t[]){__VA_ARGS__, 0}, 1)

/* the chords, a bar each: Am F C G */
static const uint8_t ROOT[4] = {33, 29, 36, 31};             /* the foghorn: A1 F1 C2 G1 */
static const uint8_t FIFTH[4] = {40, 36, 43, 38};
static const uint8_t CHORD[4][3] = {{69, 72, 76}, {65, 69, 72}, {67, 72, 76}, {67, 71, 74}};

static void sounds(uint32_t lead)            /* track 3: the harmonica (lead) or the waves */
{
    sea_sound(&trk[0], USR1, 0, 92, 70, 42, 18);                 /* SHIPBELL, GRAND PNO's envelope: rings out */
    sea_sound(&trk[1], USR2, 1, 100, 40, 20, 0);                 /* FOGHORN, UP BASS's: held, mono */
    if (lead)
        sea_sound(&trk[2], USR3, 4, 84, 34, 36, 30);             /* HARMONIC, STRING STB's: held */
    else
        sea_sound(&trk[2], USR4, 4, 78, 80, 50, 0);              /* WAVES: held, a long release */
    TDRUM->p[P_E0] = KIT_ACOUSTIC;
    song.g[G_BPM] = BPM;
    song.g[G_SWING] = 54;
    song.g[G_DRLVL] = 96;
    song.g[G_DRREV] = 20;
}

static void sec_havn(void)                   /* A: the harbour */
{
    pattern_clear();
    sounds(0);
    N(&trk[2], 0, 30, 50);                   /* a swell, and another */
    N(&trk[2], 32, 30, 48);
    NA(&trk[0], 0, 3, 69);                   /* the ship's bell: two strikes, twice */
    N(&trk[0], 3, 8, 69);
    NA(&trk[0], 32, 3, 76);
    N(&trk[0], 35, 8, 76);
    N(&trk[1], 16, 14, 33);                  /* the foghorn, far away */
    N(&trk[1], 48, 14, 31);
    trk[1].p[P_LEVEL] = 70;
}

static const uint8_t BELL_TUNE[] = {0, 76, 4, 72, 8, 69, 12, 72,      /* Am */
                                    16, 72, 20, 69, 24, 65, 28, 69,   /* F */
                                    32, 67, 36, 72, 40, 76, 44, 72,   /* C */
                                    48, 74, 52, 71, 56, 67};          /* G */

static void bass(uint32_t quarters)
{
    uint32_t b;
    for (b = 0; b < 4u; b++) {
        if (quarters) {
            N(&trk[1], b * 16u, 3, ROOT[b]);
            N(&trk[1], b * 16u + 4u, 3, FIFTH[b]);
            N(&trk[1], b * 16u + 8u, 3, ROOT[b]);
            N(&trk[1], b * 16u + 12u, 3, FIFTH[b]);
        } else {
            N(&trk[1], b * 16u, 7, ROOT[b]);
            N(&trk[1], b * 16u + 8u, 7, FIFTH[b]);
        }
    }
}

static void sec_ut(void)                     /* B: out to sea */
{
    uint32_t b, s;
    pattern_clear();
    sounds(0);
    tune(&trk[0], BELL_TUNE, sizeof BELL_TUNE / 2u, 8, 1);
    bass(0);
    N(&trk[2], 0, 30, 45);                   /* the waves, under it */
    N(&trk[2], 32, 30, 43);
    trk[2].p[P_LEVEL] = 56;
    for (b = 0; b < 4u; b++) {
        s = b * 16u;
        HA(s, 36);
        H(s + 8u, 36);
        H(s + 10u, 36);
        HA(s + 4u, 38);
        H(s + 12u, 38);
        for (uint32_t h = 0; h < 16u; h += 2u)
            H(s + h, h == 14u && b == 3u ? 46 : 42);
    }
    H(60, 43);                               /* a fill into the next round: the toms */
    H(62, 48);
}

static const uint8_t HARP_TUNE[] = {0, 81, 4, 79, 6, 76, 8, 72, 12, 76,     /* Am */
                                    16, 77, 20, 76, 22, 72, 24, 69,         /* F */
                                    32, 72, 36, 76, 38, 79, 40, 84, 44, 79, /* C */
                                    48, 79, 52, 77, 54, 74, 56, 71};        /* G */

static void sec_storm(void)                  /* C: the storm */
{
    uint32_t b, s, h;
    pattern_clear();
    sounds(1);
    tune(&trk[2], HARP_TUNE, sizeof HARP_TUNE / 2u, 7, 0);
    for (b = 0; b < 4u; b++)
        note(&trk[0], b * 16u, 12, CHORD[b], 1);
    trk[0].p[P_LEVEL] = 74;
    bass(1);
    for (b = 0; b < 4u; b++) {
        s = b * 16u;
        HA(s, 36);
        H(s + 3u, 36);
        H(s + 8u, 36);
        H(s + 11u, 36);
        HA(s + 4u, 38);
        HA(s + 12u, 38);
        for (h = 0; h < 16u; h++)
            if (h % 2u == 0u || b == 3u)
                H(s + h, h == 6u || h == 14u ? 46 : 42);
    }
    HA(0, 49);                               /* the crash, on the one */
}

static void sec_hjem(void)                   /* D: home */
{
    static const uint8_t LAST[] = {0, 76, 4, 72, 8, 69, 16, 72, 20, 69, 24, 65, 32, 67, 36, 71, 40, 69};
    pattern_clear();
    sounds(0);
    tune(&trk[0], LAST, sizeof LAST / 2u, 20, 1);
    N(&trk[2], 0, 30, 48);
    N(&trk[2], 32, 30, 45);
    N(&trk[1], 0, 14, 33);
    N(&trk[1], 32, 14, 33);
    trk[1].p[P_LEVEL] = 76;
}

static void put(const char *dir, const char *name, const void *p, size_t n)
{
    char path[1024];
    FILE *f;
    snprintf(path, sizeof path, "%s/%s", dir, name);
    if (!(f = fopen(path, "wb")) || fwrite(p, 1, n, f) != n || fclose(f))
        fail(path);
}

int main(int argc, char **argv)
{
    static const arr_entry_t ORDER[] = {{0, 4}, {1, 8}, {2, 8}, {1, 4}, {2, 8}, {3, 4}};   /* A B C B C D */
    char path[1024];
    FILE *f, *w;
    uint32_t i, frames = 0, started = 0, peak = 0, heard[NTRK] = {0};
    int32_t out[CTL * 2];
    if (argc != 3)
        fail("usage: song SLOTS.bin OUTDIR");
    if (!(f = fopen(argv[1], "rb")) || fread(host_slots, 1, sizeof host_slots, f) != sizeof host_slots)
        fail("cannot read the slots");
    fclose(f);
    for (i = 0; i < 4u; i++) {
        smp_user_scan(i);
        if (!usr_nz[i])
            fail("an empty sample slot");
    }
    host_tracks_init();
    sounds(0);                                     /* JEKT START: the sounds, every track empty, 16 steps */
    for (i = 0; i < NTRK; i++)
        steps_clear(&trk[i]);
    proj_capture(&proj_slot[0]);
    put(argv[2], "start.bin", &proj_slot[0], sizeof proj_slot[0]);
    sec_havn();
    proj_capture(&proj_slot[0]);
    sec_ut();
    proj_capture(&proj_slot[1]);
    sec_storm();
    proj_capture(&proj_slot[2]);
    sec_hjem();
    proj_capture(&proj_slot[3]);
    put(argv[2], "projA.bin", &proj_slot[0], sizeof proj_slot[0]);
    put(argv[2], "projB.bin", &proj_slot[1], sizeof proj_slot[1]);
    put(argv[2], "projC.bin", &proj_slot[2], sizeof proj_slot[2]);
    put(argv[2], "projD.bin", &proj_slot[3], sizeof proj_slot[3]);
    put(argv[2], "proj0.bin", &proj_slot[0], sizeof proj_slot[0]);   /* the working loop: A, the harbour */
    arr_defaults(&arrangement);
    arrangement.count = (uint8_t)(sizeof ORDER / sizeof ORDER[0]);
    for (i = 0; i < arrangement.count; i++)
        arrangement.entry[i] = ORDER[i];
    put(argv[2], "order.bin", &arrangement, sizeof arrangement);

    /* the preview: the song as SONG mode plays it, from A to the end */
    proj_apply(&proj_slot[0], 1);
    arrangement_enabled = 1;
    transport_req = 1;
    snprintf(path, sizeof path, "%s/preview.wav", argv[2]);
    if (!(w = fopen(path, "wb")))
        fail(path);
    wav_hdr(w, 0);
    for (;;) {
        mix_block(out, CTL);
        if (song.playing)
            started = 1;
        for (i = 0; i < NPART; i++)                /* (every track heard: a voice of it sounds) */
            for (uint32_t v = 0; v < NVOICE; v++)
                if (trk[i].v[v].active) {
                    heard[i]++;
                    break;
                }
        for (i = 0; i < NDRUM; i++)
            if (drums.v[i].active) {
                heard[3]++;
                break;
            }
        for (i = 0; i < CTL * 2u; i++) {
            uint32_t a = (uint32_t)(out[i] < 0 ? -out[i] : out[i]);
            if (a > peak)
                peak = a;
        }
        for (i = 0; i < CTL; i++)
            wav_put(w, out[2 * i], out[2 * i + 1]);
        frames += CTL;
        if ((started && !song.playing && frames > FS * 4u) || frames > FS * 300u)
            break;
    }
    for (i = 0; i < FS * 3u; i += CTL) {           /* the last ring */
        mix_block(out, CTL);
        for (uint32_t k = 0; k < CTL; k++)
            wav_put(w, out[2 * k], out[2 * k + 1]);
        frames += CTL;
    }
    fseek(w, 0, SEEK_SET);
    wav_hdr(w, frames);
    fclose(w);
    if (arrangement_clock.error)
        fail("the song did not play (a section missing?)");
    for (i = 0; i < NTRK; i++) {
        printf("song: track %u sounds %.0f %% of the time\n", i + 1u, 100.0 * heard[i] * CTL / frames);
        if (heard[i] * CTL < FS * 10u)
            fail("a track is hardly heard");
    }
    printf("song: %u B a section, %u bars, %.1f s, peak %u\n", (unsigned)sizeof proj_slot[0], 36u,
           (double)frames / FS, peak);
    return 0;
}
