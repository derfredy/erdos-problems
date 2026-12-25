/* erdos-852: exact frontier of runs of DISTINCT consecutive prime gaps.
 *
 * d_i = p_{i+1} - p_i (p_0 = 2, gap index i = index of the smaller prime).
 * For EVERY start index n: run_len(n) = length of the longest prefix
 * d_n, d_{n+1}, ... that is pairwise distinct.
 * Output: max run length; for each k, the FIRST start index n with
 * run_len(n) >= k, and how many starts achieve >= k — exact, exhaustive
 * for all n with p_{n+1} < LIMIT.
 *
 * Build: gcc -O2 -o f852 f852.c -lm
 * Run:   ./f852 <limit>
 *
 * Memory: gaps stored as uint16 (max prime gap << 8192), pi(LIMIT)*2 bytes.
 * Deterministic, single-threaded, libm only.
 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <math.h>

static uint64_t LIMIT = 1000000000ULL;

#define MAXGAP 8192
#define SEG    (1ULL << 22)

static uint8_t *base_comp;
static uint64_t base_sqrt;

static void base_sieve(void) {
    base_sqrt = (uint64_t)sqrtl((long double)LIMIT) + 1;
    base_comp = calloc(base_sqrt + 1, 1);
    for (uint64_t i = 2; i * i <= base_sqrt; i++)
        if (!base_comp[i])
            for (uint64_t j = i * i; j <= base_sqrt; j += i)
                base_comp[j] = 1;
}

static long seg_sieve(uint64_t lo, uint64_t hi, uint64_t *buf) {
    uint64_t n = hi - lo;
    uint8_t *comp = calloc(n, 1);
    long cnt = 0;
    for (uint64_t p = 2; p <= base_sqrt; p++) {
        if (base_comp[p]) continue;
        uint64_t start = (lo + p - 1) / p * p;
        if (start == p) start = 2 * p;
        if (start >= hi) continue;
        for (uint64_t j = start; j < hi; j += p) comp[j - lo] = 1;
    }
    for (uint64_t v = lo; v < hi; v++)
        if (v >= 2 && !comp[v - lo]) buf[cnt++] = v;
    free(comp);
    return cnt;
}

int main(int argc, char **argv) {
    if (argc > 1) LIMIT = strtoull(argv[1], NULL, 10);
    if (LIMIT < 100) { fprintf(stderr, "limit too small\n"); return 1; }
    base_sieve();

    /* pass 1: sieve + store gaps (uint16) */
    double est = (double)LIMIT / logl((double)LIMIT) * 1.2 + 1000;
    uint64_t cap = (uint64_t)est;
    uint16_t *gaps = malloc(cap * sizeof(uint16_t));
    if (!gaps) { fprintf(stderr, "oom gaps\n"); return 1; }
    uint64_t ngaps = 0;

    uint64_t prev_prime = 0;
    int have_prev = 0;
    uint64_t *buf = malloc(SEG * sizeof(uint64_t));
    if (!buf) { fprintf(stderr, "oom buf\n"); return 1; }

    for (uint64_t lo = 2; lo < LIMIT; lo += SEG) {
        uint64_t hi = lo + SEG; if (hi > LIMIT) hi = LIMIT;
        long cnt = seg_sieve(lo, hi, buf);
        for (long i = 0; i < cnt; i++) {
            uint64_t p = buf[i];
            if (have_prev) {
                uint64_t g = p - prev_prime;
                if (g > MAXGAP) { fprintf(stderr, "gap %llu > MAXGAP\n", (unsigned long long)g); return 1; }
                gaps[ngaps++] = (uint16_t)g;
            }
            prev_prime = p;
            have_prev = 1;
        }
    }
    free(buf);

    /* pass 2: run_len(n) for every n, then frontier */
    uint32_t stamp[MAXGAP + 1];           /* stamp[g] == n+1  <=>  g seen in run n */
    memset(stamp, 0, sizeof(stamp));
    uint64_t max_run = 0;
    uint64_t first_ge[128];               /* first start with run_len >= k */
    uint64_t count_ge[128];
    for (int i = 0; i < 128; i++) first_ge[i] = UINT64_MAX;
    memset(count_ge, 0, sizeof(count_ge));

    for (uint64_t n = 0; n < ngaps; n++) {
        /* scan forward from n until a gap repeats within the run */
        uint64_t m = n;
        while (m < ngaps && stamp[gaps[m]] != n + 1) {
            stamp[gaps[m]] = (uint32_t)(n + 1);
            m++;
        }
        uint64_t rl = m - n;
        if (rl > max_run) max_run = rl;
        for (uint64_t k = 1; k <= rl && k < 128; k++) {
            count_ge[k]++;
            if (first_ge[k] == UINT64_MAX) first_ge[k] = n;
        }
    }

    printf("erdos-852 distinct-gap-run frontier\n");
    printf("limit: %llu\n", (unsigned long long)LIMIT);
    printf("gaps: %llu\n", (unsigned long long)ngaps);
    printf("max_run: %llu\n", (unsigned long long)max_run);
    printf("k first_start_ge_k count_ge_k\n");
    for (uint64_t k = 1; k <= max_run && k < 128; k++)
        printf("%llu %llu %llu\n", (unsigned long long)k,
               (unsigned long long)first_ge[k],
               (unsigned long long)count_ge[k]);
    printf("DONE\n");
    return 0;
}