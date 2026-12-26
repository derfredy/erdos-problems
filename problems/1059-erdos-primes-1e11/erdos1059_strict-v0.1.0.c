/* erdos1059_strict-v0.1.0.c
 *
 * Erdős #1059 — strict enumeration of primes p such that p - k! is composite
 * for every eligible k (k >= 1 with k! < p).
 *
 * Method: odd-only bit sieve to N (1 bit per odd number), then per-prime
 * factorial-difference compositeness lookups through the same bitmap.
 * Tracks: count, counts at powers of 10, first/last terms, equality solutions
 * p = k! + r(k)^2 (r(k) = least prime strictly greater than k), and
 * commutative checksums (sum, sum of squares mod 2^64) for rerun verification.
 *
 * Cross-check targets (erdosproblemaday.com/report/1059, strict sequence):
 *   count(10^3)=12, count(10^6)=7874, count(10^9)=5901408
 *   first terms: 101,211,367,409,419,461,557,673,709,769,937,967
 *   equality solutions: 769 (k=6) and 6227021089 (k=13)
 *
 * Build: gcc -O2 -fopenmp -o erdos1059_strict erdos1059_strict.c
 * Usage: ./erdos1059_strict N [--threads T] [--dump dir] [--json out.json]
 * Dump: per-thread binary files terms_%03d.bin; concatenating them in thread
 * order (terms_000, terms_001, ...) yields the globally sorted solution list.
 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <time.h>
#include <omp.h>

#define MAXK 20
#define NT 16          /* max threads for per-thread state array */
#define KEEP 50        /* first/last terms kept */

static uint64_t FACT[MAXK + 1];
static int RK[MAXK + 1];          /* least prime strictly greater than k */
static uint64_t POW10[19];
static uint64_t *BMP;             /* bit i <-> number 2i+1; 1 = composite */
static uint64_t N;

static inline int comp_odd(uint64_t x) {           /* x odd; global bit index = (x-1)/2 = x>>1 */
    uint64_t i = x >> 1;
    return (BMP[i >> 6] >> (i & 63)) & 1;
}

static double now_s(void) {
    struct timespec ts;
    clock_gettime(CLOCK_MONOTONIC, &ts);
    return ts.tv_sec + 1e-9 * ts.tv_nsec;
}

static int is_prime_small(uint64_t x) {
    if (x < 2) return 0;
    if (x < 4) return 1;
    if (!(x & 1)) return 0;
    for (uint64_t d = 3; d * d <= x; d += 2)
        if (!(x % d)) return 0;
    return 1;
}

typedef struct {
    uint64_t cnt, sum, sumsq;
    uint64_t powcnt[19];
    uint64_t first[KEEP]; int nfirst;
    uint64_t ring[KEEP]; int head, nring;
    struct { uint64_t p; int k; } eq[32]; int neq;
} tstate;

static void record(tstate *st, uint64_t p, int eqk) {
    st->cnt++;
    st->sum += p;
    st->sumsq += p * p;
    int j = 0;
    while (j + 1 < 19 && POW10[j + 1] <= p) j++;
    st->powcnt[j]++;
    if (st->nfirst < KEEP) st->first[st->nfirst++] = p;
    st->ring[st->head] = p;
    st->head = (st->head + 1) % KEEP;
    if (st->nring < KEEP) st->nring++;
    if (eqk > 0 && st->neq < 32) {
        st->eq[st->neq].p = p;
        st->eq[st->neq].k = eqk;
        st->neq++;
    }
}

/* Returns 1 if p is a strict solution; *eqk = k with p-k! == r(k)^2, else 0. */
static inline int check(uint64_t p, int *eqk) {
    *eqk = 0;
    if (p < 5) return 0;            /* p=2: 2-1!=1 not composite; p=3: 3-1!=2 prime */
    int kmax = 1;
    for (int k = 2; k <= MAXK; k++) {
        if (FACT[k] < p) kmax = k;
        else break;
    }
    for (int k = 2; k <= kmax; k++) {
        uint64_t d = p - FACT[k];
        if (d == 1) return 0;       /* 1 is not composite */
        if (d & 1) {
            if (d == (uint64_t)RK[k] * RK[k]) *eqk = k;
            if (!comp_odd(d)) return 0;   /* d odd and prime -> fail */
        }
        /* d even (>=4): composite, no lookup needed */
    }
    return 1;
}

int main(int argc, char **argv) {
    if (argc < 2) {
        fprintf(stderr, "usage: %s N [--threads T] [--dump dir] [--json out.json]\n", argv[0]);
        return 2;
    }
    N = strtoull(argv[1], NULL, 10);
    int threads = omp_get_max_threads();
    const char *dumpdir = NULL, *jsonout = NULL;
    for (int i = 2; i < argc; i++) {
        if (!strcmp(argv[i], "--threads") && i + 1 < argc) threads = atoi(argv[++i]);
        else if (!strcmp(argv[i], "--dump") && i + 1 < argc) dumpdir = argv[++i];
        else if (!strcmp(argv[i], "--json") && i + 1 < argc) jsonout = argv[++i];
    }
    if (threads > NT) threads = NT;
    if (threads < 1) threads = 1;

    /* constants */
    FACT[0] = FACT[1] = 1;
    for (int k = 2; k <= MAXK; k++) FACT[k] = FACT[k - 1] * (uint64_t)k;
    for (int k = 1; k <= MAXK; k++) {
        uint64_t c = k + 1;
        while (!is_prime_small(c)) c++;
        RK[k] = (int)c;
    }
    POW10[0] = 1;
    for (int j = 1; j < 19; j++) POW10[j] = POW10[j - 1] * 10;

    /* bitmap: odd numbers 1..N; bit i <-> 2i+1; i in [0, (N-1)/2] */
    uint64_t oddmax = (N - 1) / 2;
    uint64_t bits = oddmax + 1;
    uint64_t words = (bits + 63) / 64;
    BMP = calloc(words, 8);
    if (!BMP) { fprintf(stderr, "alloc failed (%lu words)\n", (unsigned long)words); return 1; }

    double t0 = now_s();
    /* sieve: mark odd composites */
    for (uint64_t p = 3; p * p <= N; p += 2) {
        if (comp_odd(p)) continue;
        for (uint64_t m = p * p; m <= N; m += 2 * p) {
            uint64_t i = m >> 1;
            BMP[i >> 6] |= 1ULL << (i & 63);
        }
    }
    double t_sieve = now_s() - t0;

    /* phase 2: contiguous odd ranges per thread */
    tstate *states = calloc(NT, sizeof(tstate));
    double t1 = now_s();
#pragma omp parallel for schedule(static, 1)
    for (int t = 0; t < threads; t++) {
        tstate *st = &states[t];
        uint64_t per = oddmax / threads;
        uint64_t lo = 1 + (uint64_t)t * per;                 /* i in [lo, hi] */
        uint64_t hi = (t == threads - 1) ? oddmax : (uint64_t)(t + 1) * per;
        FILE *df = NULL;
        if (dumpdir) {
            char path[512];
            snprintf(path, sizeof path, "%s/terms_%03d.bin", dumpdir, t);
            df = fopen(path, "wb");
            if (!df) { fprintf(stderr, "dump open failed: %s\n", path); exit(1); }
        }
        for (uint64_t i = lo; i <= hi; i++) {
            uint64_t x = 2 * i + 1;
            if (comp_odd(x)) continue;
            int eqk = 0;
            if (check(x, &eqk)) {
                record(st, x, eqk);
                if (df) fwrite(&x, 8, 1, df);
            }
        }
        if (df) fclose(df);
    }
    double t_phase2 = now_s() - t1;

    /* merge */
    uint64_t gcnt = 0, gsum = 0, gsumsq = 0;
    uint64_t gpow[19] = {0};
    uint64_t allfirst[NT * KEEP], alllast[NT * KEEP];
    int nf = 0, nl = 0;
    for (int t = 0; t < threads; t++) {
        tstate *st = &states[t];
        gcnt += st->cnt; gsum += st->sum; gsumsq += st->sumsq;
        for (int j = 0; j < 19; j++) gpow[j] += st->powcnt[j];
        for (int i = 0; i < st->nfirst; i++) allfirst[nf++] = st->first[i];
        for (int i = 0; i < st->nring; i++) {
            uint64_t v = st->ring[(st->head + st->nring - 1 - i) % KEEP];
            alllast[nl++] = v;
        }
    }
    /* sort tiny arrays (insertion sort fine at <=800 elements) */
    for (int i = 1; i < nf; i++) { uint64_t v = allfirst[i]; int j = i - 1; while (j >= 0 && allfirst[j] > v) { allfirst[j + 1] = allfirst[j]; j--; } allfirst[j + 1] = v; }
    for (int i = 1; i < nl; i++) { uint64_t v = alllast[i]; int j = i - 1; while (j >= 0 && alllast[j] > v) { alllast[j + 1] = alllast[j]; j--; } alllast[j + 1] = v; }

    FILE *out = jsonout ? fopen(jsonout, "w") : stdout;
    if (!out) { fprintf(stderr, "json open failed\n"); return 1; }
    fprintf(out, "{\n");
    fprintf(out, "  \"problem\": 1059,\n");
    fprintf(out, "  \"N\": %llu,\n", (unsigned long long)N);
    fprintf(out, "  \"threads\": %d,\n", threads);
    fprintf(out, "  \"elapsed_s\": %.3f,\n", now_s() - t0);
    fprintf(out, "  \"sieve_s\": %.3f,\n", t_sieve);
    fprintf(out, "  \"phase2_s\": %.3f,\n", t_phase2);
    fprintf(out, "  \"count\": %llu,\n", (unsigned long long)gcnt);
    fprintf(out, "  \"sum_mod264\": %llu,\n", (unsigned long long)gsum);
    fprintf(out, "  \"sumsq_mod264\": %llu,\n", (unsigned long long)gsumsq);
    fprintf(out, "  \"counts_at_pow10\": {");
    uint64_t cum = 0;
    int firstp = 1;
    for (int j = 0; j < 19; j++) {
        if (POW10[j] > N) break;
        cum += gpow[j];
        if (j >= 1) {
            /* powcnt[j] = terms in [10^j, 10^(j+1)); cum up to j = count(p < 10^(j+1)) -> label j+1 */
            fprintf(out, "%s\"10^%d\": %llu", firstp ? "" : ", ", j + 1, (unsigned long long)cum);
            firstp = 0;
        }
    }
    fprintf(out, "},\n");
    fprintf(out, "  \"first_terms\": [");
    for (int i = 0; i < nf && i < KEEP; i++) fprintf(out, "%s%llu", i ? ", " : "", (unsigned long long)allfirst[i]);
    fprintf(out, "],\n");
    fprintf(out, "  \"last_terms\": [");
    int lstart = nl > KEEP ? nl - KEEP : 0;
    for (int i = lstart; i < nl; i++) fprintf(out, "%s%llu", i > lstart ? ", " : "", (unsigned long long)alllast[i]);
    fprintf(out, "],\n");
    /* equalities: collect across threads, sort by p */
    uint64_t eqp[NT * 32]; int eqk2[NT * 32], ne = 0;
    for (int t = 0; t < threads; t++)
        for (int i = 0; i < states[t].neq; i++) { eqp[ne] = states[t].eq[i].p; eqk2[ne] = states[t].eq[i].k; ne++; }
    for (int i = 1; i < ne; i++) {
        uint64_t vp = eqp[i]; int vk = eqk2[i]; int j = i - 1;
        while (j >= 0 && eqp[j] > vp) { eqp[j + 1] = eqp[j]; eqk2[j + 1] = eqk2[j]; j--; }
        eqp[j + 1] = vp; eqk2[j + 1] = vk;
    }
    fprintf(out, "  \"equality_solutions\": [");
    for (int i = 0; i < ne; i++) fprintf(out, "%s{\"p\": %llu, \"k\": %d}", i ? ", " : "", (unsigned long long)eqp[i], eqk2[i]);
    fprintf(out, "]\n}\n");
    if (jsonout) fclose(out);
    fprintf(stderr, "done: N=%llu count=%llu sum=%llu sumsq=%llu (%.1fs)\n",
            (unsigned long long)N, (unsigned long long)gcnt,
            (unsigned long long)gsum, (unsigned long long)gsumsq, now_s() - t0);
    return 0;
}