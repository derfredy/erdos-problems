/* sieve672.c — Erdos #672: product of k-term primitive AP is never a perfect power.
 * Sweep style: prove no counterexample with largest term <= X for given k and
 * prime exponents l in LSET.
 *
 * Key lemma (primitive AP, gcd(n,d)=1): gcd(n+id, n+jd) | (i-j). So any prime
 * p > k-1 divides at most one term. If the product is an l-th power (l prime),
 * every term must equal a * (b^l) with a (k-1)-smooth. So all terms lie in the
 * sparse set S_l = { a*b^l <= X : a (k-1)-smooth }. We enumerate APs whose
 * endpoints lie in S_l (determined by (v_j - v_i)/(k-1)) and require all
 * interior terms in S_l; survivors get an exact valuation check.
 *
 * Usage: sieve672 X k lmin [lmax]
 *   Production: sieve672 13357343 35 7   (expect ZERO: matches site verified bound)
 *   Unit tests: sieve672 100 2 3  (expect 1,7 product 8 = 2^3)
 *               sieve672 100 3 2  (expect 1,24,49 product 1225 = 35^2)
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <time.h>
#include <omp.h>

static uint64_t X;
static int K;            /* number of terms */
static int LMIN, LMAX;   /* prime exponent range */
static int THRESH;       /* smoothness bound = K-1 */

static uint32_t *spf;    /* smallest prime factor */

static void build_spf(uint64_t n) {
    spf = calloc(n + 1, sizeof(uint32_t));
    for (uint64_t i = 2; i <= n; i++) {
        if (!spf[i]) { spf[i] = (uint32_t)i; if (i * i <= n) for (uint64_t j = i * i; j <= n; j += i) if (!spf[j]) spf[j] = (uint32_t)i; }
    }
    spf[1] = 1;
}

/* bitset */
static uint8_t *bits; /* simple byte per value: fast, X <= ~1e8 OK locally */
#define BITSET(v) (bits[(v)])
#define SETBIT(v) (bits[(v)] = 1)

static uint64_t *smooth; /* sorted list of THRESH-smooth numbers <= X */
static uint64_t nsmooth;

static void build_smooth(void) {
    uint8_t *sm = calloc(X + 1, 1);
    sm[1] = 1; nsmooth = 1;
    for (uint64_t v = 2; v <= X; v++) {
        uint32_t p = spf[v];
        if (p <= (uint32_t)THRESH && sm[v / p]) { sm[v] = 1; nsmooth++; }
    }
    smooth = malloc(nsmooth * sizeof(uint64_t));
    { uint64_t t = 0; for (uint64_t v = 1; v <= X; v++) if (sm[v]) smooth[t++] = v; }
    free(sm);
}

static int is_prime_int(int x) {
    if (x < 2) return 0;
    for (int i = 2; (int64_t)i * i <= x; i++) if (x % i == 0) return 0;
    return 1;
}

/* exact check on survivor AP n, n+d, ..., n+(K-1)d:
 * factor each term (<= X, spf available), accumulate v_p over all terms.
 * return list of prime l | gcd(all valuations) via gcd trick. */
static int survivor_check(uint64_t n, uint64_t d, int *out_l) {
    /* valuations map: pair list on terms (thread-local) */
    uint64_t primes[4096]; int vals[4096]; int np;
    np = 0;
    for (int i = 0; i < K; i++) {
        uint64_t t = n + (uint64_t)i * d;
        while (t > 1) {
            uint32_t p = spf[t]; int c = 0;
            while (t % p == 0) { t /= p; c++; }
            int found = 0;
            for (int q = 0; q < np; q++) if (primes[q] == p) { vals[q] += c; found = 1; break; }
            if (!found) { if (np >= 4096) { fprintf(stderr, "valuation map overflow\n"); exit(2);} primes[np] = p; vals[np] = c; np++; }
        }
    }
    int g = 0;
    for (int q = 0; q < np; q++) {
        int a = vals[q]; int b = g;
        while (b) { int t2 = a % b; a = b; b = t2; }
        g = a;
    }
    if (g > 1) {
        int l = 0;
        for (int c = LMIN; c <= LMAX; c++) if (is_prime_int(c) && g % c == 0) { l = c; break; }
        if (l) { *out_l = l; return 1; }
    }
    return 0;
}

static void try_ap(uint64_t v0, uint64_t d, int *found_count) {
    /* primitivity */
    { uint64_t a = v0, b = d; while (b) { uint64_t t = a % b; a = b; b = t; } if (a != 1) return; }
    int l;
    if (survivor_check(v0, d, &l)) {
        #pragma omp critical
        {
        printf("COUNTEREXAMPLE k=%d l=%d n=%llu d=%llu M=%llu\n", K, l,
               (unsigned long long)v0, (unsigned long long)d,
               (unsigned long long)(v0 + (uint64_t)(K - 1) * d));
        fflush(stdout);
        (*found_count)++;
        }
    }
}

int main(int argc, char **argv) {
    if (argc < 4) { fprintf(stderr, "usage: sieve672 X k lmin [lmax]\n"); return 1; }
    X = strtoull(argv[1], 0, 10);
    K = atoi(argv[2]);
    LMIN = atoi(argv[3]);
    LMAX = argc > 4 ? atoi(argv[4]) : K * (64 - __builtin_clzll(X)); /* l <= log2(product) */
    if (LMAX > 1024) LMAX = 1024;
    THRESH = K - 1;

    double t0 = (double)clock() / CLOCKS_PER_SEC;
    build_spf(X);
    build_smooth();
    fprintf(stderr, "X=%llu K=%d lmin=%d lmax=%d smooth(%d-smooth)=%llu\n",
            (unsigned long long)X, K, LMIN, LMAX, THRESH, (unsigned long long)nsmooth);

    bits = calloc(X + 1, 1);
    int total_found = 0;

    /* For each prime l: build S_l, enumerate endpoint pairs. */
    int smooth_only_done = 0;
    uint64_t *sv = NULL;
    for (int l = LMIN; l <= LMAX; l++) {
        if (!is_prime_int(l)) continue;
        /* if (THRESH+2)^l > X then S_l == smooth set (any b>=2 with a prime
         * factor > THRESH would exceed X; b's with all factors <= THRESH give
         * a*b^l already smooth). Enumerate the smooth set once. */
        int smooth_only = 0; { uint64_t p2 = 1; for (int e = 0; e < l; e++) { p2 *= (uint64_t)(THRESH + 3); if (p2 > X) { smooth_only = 1; break; } } }
        if (smooth_only) { if (smooth_only_done) continue; smooth_only_done = 1; }
        memset(bits, 0, X + 1);
        uint64_t ns = 0;
        for (int b = 1; ; b++) {
            uint64_t bl = 1; int ov = 0;
            for (int e = 0; e < l; e++) { bl *= (uint64_t)b; if (bl > X) { ov = 1; break; } }
            if (ov) break;
            for (uint64_t q = 0; q < nsmooth && smooth[q] <= X / bl; q++) {
                uint64_t v = smooth[q] * bl;
                if (!BITSET(v)) { SETBIT(v); ns++; }
            }
        }
        fprintf(stderr, "l=%d |S_l|=%llu\n", l, (unsigned long long)ns);

        /* collect S values sorted for pair enumeration */
        sv = realloc(sv, (ns + 1) * sizeof(uint64_t));
        { uint64_t t = 0; for (uint64_t v = 1; v <= X; v++) if (BITSET(v)) sv[t++] = v; }

        /* endpoints: v0 < v_{K-1}, difference divisible by K-1, d = diff/(K-1).
         * also require every interior point in S (bitset, early break). */
        #pragma omp parallel for schedule(dynamic,256)
        for (uint64_t i = 0; i < ns; i++) {
            uint64_t v0 = sv[i];
            for (uint64_t j = i + 1; j < ns; j++) {
                uint64_t diff = sv[j] - v0;
                if (diff % (uint64_t)(K - 1)) continue;
                uint64_t d = diff / (uint64_t)(K - 1);
                if (!d) continue;
                int ok = 1;
                for (int t = 1; t < K - 1; t++) {
                    if (!BITSET(v0 + d * (uint64_t)t)) { ok = 0; break; }
                }
                if (ok) try_ap(v0, d, &total_found);
            }
        }
        double t1 = (double)clock() / CLOCKS_PER_SEC;
        fprintf(stderr, "l=%d done in %.1fs\n", l, t1 - t0);
    }
    printf("DONE X=%llu K=%d found=%d\n", (unsigned long long)X, K, total_found);
    return 0;
}
