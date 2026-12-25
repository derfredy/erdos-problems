/* q335_enum.c — exhaustive census of purely periodic sumset-equality pairs
 * (Erdős #335, erdosproblemaday.com/problem/335).
 *
 * Claim scope: extend the published finite census (site working report,
 * wave 5v, July 2026: exhaustive through q=12) to q=13..QMAX.
 *
 * For each modulus q: enumerate every ordered pair of NONEMPTY residue
 * subsets S,T of Z/qZ with |S|+|T| <= q (ordered, residue-labelled — no
 * quotienting), and test the equality |S+T| = |S|+|T| where S+T is the
 * cyclic sumset mod q. Counts, per q:
 *   c1  all equality pairs
 *   c2  ... with density sum < 1  (|S|+|T| < q)
 *   c3  ... with density sum = 1  (|S|+|T| = q)
 *   c4  ... with Stab(S) ∩ Stab(T) = {0}   (no nonzero common period shift)
 *   c5  ... with Stab(S+T) = {0}           (aperiodic sum support)
 * Stab(X) = {g in 1..q-1 : X+g = X mod q}.
 *
 * Definitions were validated against the published table (q=4..8 col c1
 * matched before this program was written; full 5-column calibration for
 * q=1..12 is built in — `cal` mode must reproduce the published table
 * exactly before any `run` output is trusted).
 *
 * Cross-check for prime q (site report, independent check #3):
 *   c3(prime q) = sum_{k=1}^{q-1} ( C(q,k)^2 - q*C(q,k) )
 *
 * usage:
 *   ./q335_enum cal                     # q=1..12, single process, prints table
 *   ./q335_enum run <qlo> <qhi> <nw> <outdir>   # fork-parallel extension
 *
 * Build: gcc -O2 -static -o q335_enum q335_enum.c   (no deps beyond libc)
 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <unistd.h>
#include <sys/wait.h>
#include <sys/stat.h>

static int Q;
static uint64_t FULL;
static uint64_t *stabmask;   /* [0..2^Q) */
static uint64_t **by_size;   /* by_size[i][0..C(Q,i)-1], i=0..Q */
static uint64_t *all_subs;   /* masks 1..2^Q-1 in value order */

static uint64_t rotl64(uint64_t x, int s) {
    if (s == 0) return x;
    return ((x << s) | (x >> (Q - s))) & FULL;
}

static void build_tables(void) {
    uint64_t n = 1ULL << Q;
    all_subs = (uint64_t *)malloc(n * 8);
    stabmask = (uint64_t *)calloc(n, 8);
    for (uint64_t X = 1; X < n; X++) all_subs[X - 1] = X;
    /* stab masks */
    for (uint64_t X = 1; X < n; X++) {
        uint64_t sm = 0;
        for (int g = 1; g < Q; g++)
            if (rotl64(X, g) == X) sm |= 1ULL << g;
        stabmask[X] = sm;
    }
    /* group by popcount */
    int *cnt = (int *)calloc(Q + 1, sizeof(int));
    for (uint64_t X = 1; X < n; X++) cnt[__builtin_popcountll(X)]++;
    by_size = (uint64_t **)calloc(Q + 1, sizeof(uint64_t *));
    for (int i = 1; i <= Q; i++) by_size[i] = (uint64_t *)malloc((size_t)cnt[i] * 8);
    int *pos = (int *)calloc(Q + 1, sizeof(int));
    for (uint64_t X = 1; X < n; X++) {
        int p = __builtin_popcountll(X);
        by_size[p][pos[p]++] = X;
    }
    free(cnt); free(pos);
}

static void free_tables(void) {
    for (int i = 1; i <= Q; i++) free(by_size[i]);
    free(by_size); free(all_subs); free(stabmask);
}

static int *size_tot = NULL;

/* counts over S in mask-value range [lo, hi) */
static void count_range(uint64_t lo, uint64_t hi,
                        unsigned long long *c1, unsigned long long *c2,
                        unsigned long long *c3, unsigned long long *c4,
                        unsigned long long *c5) {
    unsigned long long a = 0, b = 0, c = 0, d = 0, e = 0;
    for (uint64_t X = lo; X < hi; X++) {
        if (X == 0) continue;
        int si = __builtin_popcountll(X);
        uint64_t st = stabmask[X];
        /* iterate T by size class j = 1..Q-si */
        for (int j = 1; j + si <= Q; j++) {
            int tn = size_tot[j];
            uint64_t *Tarr = by_size[j];
            for (int t = 0; t < tn; t++) {
                uint64_t T = Tarr[t];
                uint64_t U = 0;
                uint64_t m = X;
                while (m) {
                    int s = __builtin_ctzll(m);
                    m &= m - 1;
                    U |= rotl64(T, s);
                }
                if (__builtin_popcountll(U) == (unsigned)(si + j)) {
                    a++;
                    if (si + j < Q) b++; else c++;
                    if ((st & stabmask[T]) == 0) d++;
                    if (stabmask[U] == 0) e++;
                }
            }
        }
    }
    *c1 += a; *c2 += b; *c3 += c; *c4 += d; *c5 += e;
}

static void run_q_serial(int q) {
    Q = q; FULL = (1ULL << Q) - 1;
    build_tables();
    size_tot = (int *)calloc(Q + 1, sizeof(int));
    for (uint64_t X = 1; X < (1ULL << Q); X++) size_tot[__builtin_popcountll(X)]++;
    unsigned long long c1=0,c2=0,c3=0,c4=0,c5=0;
    count_range(1, 1ULL << Q, &c1,&c2,&c3,&c4,&c5);
    printf("RESULT %d %llu %llu %llu %llu %llu\n", q, c1,c2,c3,c4,c5);
    free(size_tot); size_tot = NULL;
    free_tables();
}

int main(int argc, char **argv) {
    if (argc < 2) { fprintf(stderr, "usage: %s cal | run <qlo> <qhi> <nw> <outdir>\n", argv[0]); return 2; }
    if (strcmp(argv[1], "cal") == 0) {
        for (int q = 1; q <= 12; q++) run_q_serial(q);
        return 0;
    }
    if (strcmp(argv[1], "run") == 0) {
        if (argc < 6) { fprintf(stderr, "run needs qlo qhi nw outdir\n"); return 2; }
        int qlo = atoi(argv[2]), qhi = atoi(argv[3]), nw = atoi(argv[4]);
        const char *outdir = argv[5];
        mkdir(outdir, 0755);
        for (int q = qlo; q <= qhi; q++) {
            Q = q; FULL = (1ULL << Q) - 1;
            build_tables();
            size_tot = (int *)calloc(Q + 1, sizeof(int));
            uint64_t n = 1ULL << Q;
            for (uint64_t X = 1; X < n; X++) size_tot[__builtin_popcountll(X)]++;

            pid_t pids[64]; int np = 0;
            uint64_t L = n - 1;               /* masks 1..n-1 */
            for (int w = 0; w < nw && w < 64; w++) {
                uint64_t lo = 1 + (L * (uint64_t)w) / (uint64_t)nw;
                uint64_t hi = (w == nw - 1) ? n : 1 + (L * (uint64_t)(w + 1)) / (uint64_t)nw;
                if (lo >= hi) continue;
                pid_t p = fork();
                if (p == 0) {
                    unsigned long long c1=0,c2=0,c3=0,c4=0,c5=0;
                    count_range(lo, hi, &c1,&c2,&c3,&c4,&c5);
                    char path[512];
                    snprintf(path, sizeof path, "%s/w%02d_q%d.txt", outdir, w, q);
                    FILE *f = fopen(path, "w");
                    fprintf(f, "%llu %llu %llu %llu %llu\n", c1,c2,c3,c4,c5);
                    fclose(f);
                    _exit(0);
                }
                pids[np++] = p;
            }
            for (int i = 0; i < np; i++) waitpid(pids[i], NULL, 0);
            unsigned long long c1=0,c2=0,c3=0,c4=0,c5=0;
            for (int w = 0; w < nw; w++) {
                char path[512];
                snprintf(path, sizeof path, "%s/w%02d_q%d.txt", outdir, w, q);
                FILE *f = fopen(path, "r");
                if (!f) continue;
                unsigned long long a,b,c,d,e;
                if (fscanf(f, "%llu %llu %llu %llu %llu", &a,&b,&c,&d,&e) == 5) {
                    c1+=a; c2+=b; c3+=c; c4+=d; c5+=e;
                }
                fclose(f); remove(path);
            }
            printf("RESULT %d %llu %llu %llu %llu %llu\n", q, c1,c2,c3,c4,c5);
            fflush(stdout);
            free(size_tot); size_tot = NULL;
            free_tables();
        }
        return 0;
    }
    fprintf(stderr, "unknown mode\n");
    return 2;
}