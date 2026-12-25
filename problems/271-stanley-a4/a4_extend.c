/* a4_extend.c — greedy Stanley sequence S(0,4) = OEIS A005487 (Erdős #271).
 *
 * Extends the certified frontier (a_20000 site wave8p report; a_200000 in
 * submissions dqkrq4 / dt5vlz, both VERIFIED 2026-12-25) to K terms.
 *
 * Definition: a_0 = 0, a_1 = 4; each next term is the smallest x > a_i that
 * completes no 3-term arithmetic progression with the earlier terms.
 * Equivalent greedy marking: when x is accepted, every 2x - a_j (j < index)
 * becomes forbidden (a candidate forms a 3-AP with earlier terms iff it is
 * marked at consideration time). Bitmap of forbidden endpoints, word-at-a-time.
 *
 * usage: ./a4_extend <K> <seq.bin>
 *   - writes terms a_0..a_{K-1} as unsigned 8-byte little-endian integers
 *   - flushes every 1000 terms (crash-safe prefix)
 *   - progress to stderr every 100000 terms
 * Calibration anchors (check post-run):
 *   SHA256(le64(a_0..a_20000)) = 845d8b86c929fdeaa48d439f9f8db717cc572de98796d9b3b001d8615f2d7923
 *   a_200000 = 1333042839
 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <time.h>

static double now_sec(void) {
    struct timespec ts;
    clock_gettime(CLOCK_MONOTONIC, &ts);
    return (double)ts.tv_sec + 1e-9 * (double)ts.tv_nsec;
}

/* first bit position >= x that is UNSET in bm, or bm_words*64 if none */
static uint64_t first_unset_from(const uint64_t *bm, size_t bm_words, uint64_t x) {
    size_t w = (size_t)(x >> 6);
    unsigned off = (unsigned)(x & 63);
    uint64_t m = (~bm[w]) & (~0ULL << off);
    if (m) return ((uint64_t)w << 6) + (uint64_t)__builtin_ctzll(m);
    for (size_t ww = w + 1; ww < bm_words; ww++) {
        if (bm[ww] != ~0ULL)
            return ((uint64_t)ww << 6) + (uint64_t)__builtin_ctzll(~bm[ww]);
    }
    return (uint64_t)bm_words << 6; /* beyond allocation: unmarked */
}

int main(int argc, char **argv) {
    if (argc < 3) { fprintf(stderr, "usage: %s K seq.bin\n", argv[0]); return 2; }
    long K = atol(argv[1]);
    const char *path = argv[2];
    if (K < 2) { fprintf(stderr, "K >= 2 required\n"); return 2; }

    uint64_t *terms = (uint64_t *)malloc((size_t)K * 8);
    if (!terms) { fprintf(stderr, "oom terms\n"); return 1; }

    size_t bm_words = 1u << 20;                    /* 2^26 bits = 64 MB start */
    uint64_t *bm = (uint64_t *)calloc(bm_words, 8);
    if (!bm) { fprintf(stderr, "oom bitmap\n"); return 1; }
    size_t bm_bits = bm_words * 64;

    FILE *f = fopen(path, "wb");
    if (!f) { fprintf(stderr, "cannot open %s\n", path); return 1; }

    terms[0] = 0;
    terms[1] = 4;
    fwrite(terms, 8, 2, f);            /* a_0, a_1 must be in the file */
    /* seed marking: 4 accepted with 0 earlier -> forbid 2*4-0 = 8 */
    bm[8 >> 6] |= 1ULL << (8 & 63);
    long written = 2;
    long next_report = 100000;
    double t0 = now_sec();

    for (long i = 1; i + 1 < K; i++) {
        uint64_t x = first_unset_from(bm, bm_words, terms[i] + 1);

        /* grow bitmap if needed (max endpoint is 2x - a_0 = 2x) */
        uint64_t maxe = 2 * x;
        if (maxe >= bm_bits) {
            size_t nw = bm_words;
            while (nw * 64 <= maxe) nw *= 2;
            uint64_t *nb = (uint64_t *)calloc(nw, 8);
            if (!nb) { fprintf(stderr, "oom bitmap grow at %llu\n", (unsigned long long)maxe); return 1; }
            memcpy(nb, bm, bm_words * 8);
            free(bm);
            bm = nb; bm_words = nw; bm_bits = nw * 64;
        }

        /* mark reflections against EVERY earlier term (0..i inclusive) */
        for (long j = 0; j <= i; j++) {
            uint64_t e = 2 * x - terms[j];
            bm[e >> 6] |= 1ULL << (e & 63);
        }

        terms[i + 1] = x;
        fwrite(&x, 8, 1, f);
        written++;
        if (written % 1000 == 0) fflush(f);

        if (i + 2 >= next_report) {
            double el = now_sec() - t0;
            fprintf(stderr, "term %lld = %llu  elapsed %.0fs  rate %.0f terms/s\n",
                    (long long)(i + 1), (unsigned long long)x, el, (i + 1) / el);
            next_report += 100000;
        }
    }
    fflush(f);
    fclose(f);
    fprintf(stderr, "DONE K=%ld a_%ld=%llu elapsed %.0fs\n",
            K, (long)(K - 1), (unsigned long long)terms[K - 1], now_sec() - t0);
    return 0;
}