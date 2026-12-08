/* SPDX-License-Identifier: GPL-3.0-only */
/* JEKT LYDER: sixteen sounds with names from Losvik and the sea, made with SLOOP's own code from its factory sounds,
 * as user presets U17..U32 (the second user preset bank, backup object 7, byte for byte as the FM-1 stores it). The
 * PRESETS knob lists them after the factory sounds; SAVE > USER lists them by slot. Built and run by
 * losvik/starter/make_start.mjs:
 *
 *   sounds OUTDIR
 *
 * Writes into OUTDIR: bank7.bin (the bank) and sounds.wav (each sound, loaded back from the bank as the FM-1 loads a
 * user preset, playing a short phrase in A minor). None of them uses a sample slot: they sound the same whatever
 * USR1..USR4 hold. */
#include <stdint.h>
#define main hostsim_main
#include "hostsim.c"
#undef main
#define UP_HOST 1
#include "upreset.c"

/* upreset.c up_values (past its UP_HOST part): the record's values mapped and clamped for its engine */
static void up_values(const up_rec_t *r, int16_t *v)
{
    int16_t def[P_COUNT];
    uint32_t i;
    for (i = 0; i < P_COUNT; i++)
        def[i] = (i >= P_E0 ? &ENGINES[r->engine]->edit[i - P_E0] : &TP[i])->def;
    up_params(r, v, def);
    for (i = 0; i < P_COUNT; i++) {
        const param_desc_t *d = i >= P_E0 ? &ENGINES[r->engine]->edit[i - P_E0] : &TP[i];
        v[i] = (int16_t)clamp(v[i], d->min, d->max);
    }
}

#define BANK 1u                               /* U17..U32 */
#define BPM 100
#define LEN 32u                               /* two bars of 1/16 */

enum { BASS, PAD, LEAD, PLUCK, ARP, FX };
typedef struct { uint8_t i; int16_t v; } tweak_t;
typedef struct {
    const char *name;                         /* (12 at most, A..Z: the FM-1's font has no ÆØÅ) */
    uint32_t engine;
    const char *factory;                      /* the factory sound it starts from */
    uint32_t role;                            /* what the preview plays */
    tweak_t t[8];                             /* then these; {0, 0} ends */
} jekt_t;

/* engines.c: 0 ANALOG, 1 DIGITAL, 5 FORMANT, 6 TRIO, 8 GRAIN, 10 PHYS, 11 NOISE */
static const jekt_t SOUNDS[16] = {
    {"LOSVIK", 0, "SUPERSAW", LEAD, {{P_GLIDE, 30}, {P_DLY, 40}, {P_REV, 60}, {P_CHOR, 50}}},
    {"FYR", 0, "WARM PAD", PAD, {{P_ATK, 90}, {P_REL, 100}, {P_REV, 100}, {P_LD_AMP, 30}, {P_LRATE, 30}}},
    {"NORDLYS", 8, "SHIMMER", PAD, {{P_REV, 115}, {P_DLY, 30}}},
    {"NORDSJO", 0, "DARK STR", PAD, {{P_REV, 90}, {P_CHOR, 60}}},
    {"SJOMANNSKOR", 5, "CHOIR AAH", PAD, {{P_REV, 80}}},
    {"TREKKSPILL", 6, "ACCORDION", PAD, {{P_CHOR, 40}, {P_REV, 35}}},
    {"KAI", 10, "NYLON GTR", PLUCK, {{P_DLY, 45}, {P_REV, 45}}},
    {"BRYGGE", 1, "MARIMBA", PLUCK, {{P_REV, 55}, {P_DLY, 20}}},
    {"ISFLAK", 1, "CELESTA", PLUCK, {{P_DLY, 55}, {P_REV, 90}}},
    {"MAAKE", 0, "PAN FLUTE", LEAD, {{P_VOICE, V_LEGATO}, {P_GLIDE, 70}, {P_DLY, 50}, {P_REV, 70}}},
    {"HAVBUNN", 0, "SUB BASS", BASS, {{P_REV, 10}}},
    {"ANKER", 10, "PLUCK BASS", BASS, {{P_REV, 15}}},
    {"TIDEVANN", 1, "KALIMBA", ARP, {{P_AMODE, 3}, {P_ARATE, 1}, {P_AOCT, 2}, {P_AGATE, 70}, {P_DLY, 35}, {P_REV, 60}}},
    {"BOELGE", 11, "OCEAN", FX, {{P_REV, 100}}},
    {"STORM", 11, "WIND", FX, {{P_DIST, 30}, {P_REV, 90}}},
    {"REGN", 1, "MUSIC BOX", ARP, {{P_AMODE, 4}, {P_ARATE, 2}, {P_AOCT, 3}, {P_AGATE, 30}, {P_APROB, 70},
                                   {P_DLY, 30}, {P_REV, 80}}},     /* drops on the window: random, now and then */
};

static void fail(const char *what, const char *name)
{
    fprintf(stderr, "sounds: %s%s%s\n", what, name ? ": " : "", name ? name : "");
    exit(1);
}

static uint32_t factory(uint32_t e, const char *name)
{
    uint32_t k;
    for (k = 0; k < ENGINES[e]->npresets; k++)
        if (!strcmp(ENGINES[e]->presets[k].name, name))
            return k;
    fail("no such factory sound", name);
    return 0;
}

/* the sound into track 0, as ui.c apply_preset_to: the rest of the sound at its defaults, then the preset */
static void design(const jekt_t *s)
{
    track_t *t = &trk[0];
    uint32_t i;
    for (i = 0; i < P_E0; i++)
        if (i != P_LEVEL && i != P_PAN && i != P_MUTE && !(i >= P_SLEN && i <= P_SGATE))
            t->p[i] = TP[i].def;
    host_preset(t, s->engine, factory(s->engine, s->factory));
    t->p[P_ROOT] = 9;                         /* A minor (kept by a load: the track's, not the sound's) */
    t->p[P_SCALE] = 2;
    for (i = 0; i < 8u && (s->t[i].i || s->t[i].v); i++)
        t->p[s->t[i].i] = s->t[i].v;
}

/* the preview's phrase: notes (step, note, length) */
static void phrase(track_t *t, uint32_t role)
{
    static const uint8_t BASSN[4] = {33, 29, 36, 31};                  /* A1 F1 C2 G1 */
    static const uint8_t TUNE[8] = {76, 74, 72, 69, 71, 72, 74, 76};   /* E D C A B C D E */
    static const uint8_t AM[3] = {57, 60, 64}, F[3] = {53, 57, 60};
    uint32_t i, k;
    steps_clear(t);
    t->p[P_SLEN] = LEN;
    t->p[P_SDIV] = 2;
    t->p[P_SGATE] = 100;
    switch (role) {
    case BASS:
        for (i = 0; i < 4u; i++) {
            put_step(t, 8u * i, 1, &BASSN[i], ST_NOTE, 0);
            for (k = 1; k < 6u; k++)
                put_step(t, 8u * i + k, 0, &BASSN[i], ST_TIE, 0);
        }
        break;
    case PAD:
    case ARP:
        put_step(t, 0, 3, AM, ST_NOTE, 0);
        put_step(t, 16, 3, F, ST_NOTE, 0);
        for (k = 1; k < 15u; k++) {
            put_step(t, k, 0, AM, ST_TIE, 0);
            put_step(t, 16u + k, 0, F, ST_TIE, 0);
        }
        break;
    case LEAD:
    case PLUCK:
        for (i = 0; i < 8u; i++) {
            uint8_t n = (uint8_t)(TUNE[i] - (role == LEAD ? 12 : 0));
            put_step(t, 4u * i, 1, &n, ST_NOTE, i % 4u == 0u ? SF_ACCENT : 0u);
            for (k = 1; k < (role == LEAD ? 4u : 2u); k++)
                put_step(t, 4u * i + k, 0, &n, ST_TIE, 0);
        }
        break;
    default: {
        static const uint8_t A3 = 57;
        put_step(t, 0, 1, &A3, ST_NOTE, 0);
        for (k = 1; k < 28u; k++)
            put_step(t, k, 0, &A3, ST_TIE, 0);
    }
    }
}

int main(int argc, char **argv)
{
    static up_bank_t bank;
    char path[1024];
    FILE *f, *w;
    uint32_t n, i, frames = 0;
    int32_t out[CTL * 2];
    if (argc != 2)
        fail("usage: sounds OUTDIR", 0);
    host_tracks_init();
    song.g[G_BPM] = BPM;
    trk[0].p[P_LEVEL] = 100;
    for (i = 1; i < NTRK; i++)
        trk[i].p[P_MUTE] = 1;

    /* the bank, as upreset.c up_store writes a record */
    bank.magic = UP_BANK_MAGIC;
    bank.rsize = sizeof(up_rec_t);
    bank.nslot = UP_PER_BANK;
    for (n = 0; n < 16u; n++) {
        const jekt_t *s = &SOUNDS[n];
        up_rec_t *r = &bank.r[n];
        int16_t v[P_COUNT];
        if (strlen(s->name) > 12u || !up_name_ok((const uint8_t *)s->name, (uint32_t)strlen(s->name)))
            fail("a name the FM-1 cannot keep", s->name);
        for (i = 0; s->name[i]; i++)
            if (s->name[i] < 'A' || s->name[i] > 'Z')
                fail("a name of other letters than A..Z", s->name);
        design(s);
        r->used = UP_USED;
        r->ver = UP_VER;
        r->engine = (uint8_t)s->engine;
        r->np = P_COUNT;
        memcpy(r->name, s->name, strlen(s->name));
        for (i = 0; i < P_COUNT; i++)
            r->p[i] = trk[0].p[i];
        up_values(r, v);                      /* (every value in its range: as the FM-1 reads it back) */
        for (i = 0; i < P_COUNT; i++)
            if (v[i] != r->p[i])
                fail("a value out of range", s->name);
        printf("sounds: U%02u %-12s %-8s from %s\n", BANK * 16u + n + 1u, s->name, ENGINES[s->engine]->name, s->factory);
    }
    snprintf(path, sizeof path, "%s/bank7.bin", argv[1]);
    if (!(f = fopen(path, "wb")) || fwrite(&bank, 1, sizeof bank, f) != sizeof bank)
        fail("cannot write", path);
    fclose(f);

    /* the preview: each sound as ui.c up_load_to loads it (up_values), its phrase twice through, then its ring */
    snprintf(path, sizeof path, "%s/sounds.wav", argv[1]);
    if (!(w = fopen(path, "wb")))
        fail("cannot write", path);
    wav_hdr(w, 0);
    for (n = 0; n < 16u; n++) {
        const up_rec_t *r = &bank.r[n];
        int16_t v[P_COUNT];
        uint32_t peak = 0, end = FS * 60u * 2u * 4u / BPM, at;   /* two bars */
        up_values(r, v);
        for (i = 0; i < P_COUNT; i++)
            if (i != P_LEVEL && i != P_PAN && i != P_MUTE && !(i >= P_SLEN && i <= P_SGATE))
                trk[0].p[i] = v[i];
        host_preset_req(&trk[0], r->engine, 0);  /* (the engine switch only: its values put back below) */
        for (i = 0; i < P_COUNT; i++)
            if (i != P_LEVEL && i != P_PAN && i != P_MUTE && !(i >= P_SLEN && i <= P_SGATE))
                trk[0].p[i] = v[i];
        fm6_track_loaded(&trk[0]);
        trk[0].engine = r->engine;
        phrase(&trk[0], SOUNDS[n].role);
        transport_req = 1;
        for (at = 0; at < end + FS * 2u; at += CTL) {
            if (at >= end && song.playing)
                transport_req = 2;
            mix_block(out, CTL);
            for (i = 0; i < CTL * 2u; i++) {
                uint32_t a = (uint32_t)(out[i] < 0 ? -out[i] : out[i]);
                if (a > peak)
                    peak = a;
            }
            for (i = 0; i < CTL; i++)
                wav_put(w, out[2 * i], out[2 * i + 1]);
            frames += CTL;
        }
        printf("sounds: %-12s peak %u\n", SOUNDS[n].name, peak);
        if (peak < 1000u)
            fail("hardly heard", SOUNDS[n].name);
    }
    fseek(w, 0, SEEK_SET);
    wav_hdr(w, frames);
    fclose(w);
    printf("sounds: %u B, %.1f s of preview\n", (unsigned)sizeof bank, (double)frames / FS);
    return 0;
}
