/*
 * paley78.c — exact clique number of Paley graphs P_p (p prime ≡ 1 mod 4).
 *
 * Erdős #78 frontier extension. wave5h computed ω(P_p) for primes p ≤ 1669
 * (anchor: ω(P_1669) = 13). OEIS A320757 stops at p = 733 (62 terms); Broere–Döman–
 * Ridley (1988) at p = 1601. This solver computes exact ω(P_p) for primes in
 * (1669, P_MAX] with self-verified clique witnesses. For p ≡ 1 (mod 4) the
 * Paley graph is self-complementary, so α(P_p) = ω(P_p) by theorem.
 *
 * Method: exact branch-and-bound max clique (Tomita-style MCS):
 *   - saturation greedy coloring of the candidate set at every node,
 *   - vertices color-sorted, suffix distinct-color count as the bound,
 *   - each maximal clique enumerated once (MCS ordering),
 *   - initial lower bound from degree-greedy clique.
 * The coloring bound is valid for ANY coloring order (clique ≤ #colors).
 *
 * Build:  gcc -O2 -static -o paley78 paley78.c
 * Modes:
 *   ./paley78 cal                  calibration vs OEIS A320757 + anchor p=1669
 *   ./paley78 one <p> [rev]        exact ω(P_p); rev=1 flips vertex order
 *                                  (independent search path, same ω expected)
 *   ./paley78 primes <lo> <hi>     primes ≡ 1 (mod 4) in (lo, hi], one/line
 *
 * `one` output: P <p> omega=<w> witness=<v0,v1,...> nodes=<n> ms=<t>
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

typedef unsigned long long u64;

#define KMAX     8192
#define CW       ((KMAX + 63) / 64)
#define MAXDEPTH 512

static int P, W;
static u64 *adj, *qr;
static u64 *colored;
static u64 *cset;            /* per-vertex color membership: P * CW */
static int *csat;            /* saturation per vertex */
static int *V, *ord, *col, *ord2, *col2, *suf;
static int **ord2_d, **suf_d;   /* per-depth snapshots: child color_sort clobbers globals */
static u64 *rem[MAXDEPTH], *tmp[MAXDEPTH];
static int best;
static int *bestclq, *curclq;
static long long nodes;
static int rev;
static int dbg;
static int built;

#define WRD(x) ((x) >> 6)
#define BIT(x) (1ULL << ((x) & 63))

static void xmallocs(void *p, const char *what) {
    if (!p) { fprintf(stderr, "OOM: %s\n", what); exit(2); }
}

static void build(int p) {
    if (built) {
        free(adj); free(qr); free(colored); free(cset); free(csat);
        free(V); free(ord); free(col); free(ord2); free(col2); free(suf);
        for (int d = 0; d < MAXDEPTH; d++) { free(rem[d]); free(tmp[d]); }
        free(bestclq); free(curclq);
        for (int d = 0; d < MAXDEPTH; d++) { free(ord2_d[d]); free(suf_d[d]); }
        free(ord2_d); free(suf_d);
    }
    P = p;
    W = (P + 63) / 64;
    adj     = calloc((size_t)P * W, sizeof(u64)); xmallocs(adj, "adj");
    qr      = calloc(W, sizeof(u64));              xmallocs(qr, "qr");
    colored = calloc(W, sizeof(u64));              xmallocs(colored, "colored");
    cset    = calloc((size_t)P * CW, sizeof(u64)); xmallocs(cset, "cset");
    csat    = calloc(P, sizeof(int));              xmallocs(csat, "csat");
    V       = malloc((size_t)P * sizeof(int));     xmallocs(V, "V");
    ord     = malloc((size_t)P * sizeof(int));     xmallocs(ord, "ord");
    col     = malloc((size_t)P * sizeof(int));     xmallocs(col, "col");
    ord2    = malloc((size_t)P * sizeof(int));     xmallocs(ord2, "ord2");
    col2    = malloc((size_t)P * sizeof(int));     xmallocs(col2, "col2");
    suf     = malloc((size_t)(P + 1) * sizeof(int)); xmallocs(suf, "suf");
    for (int d = 0; d < MAXDEPTH; d++) {
        rem[d] = malloc((size_t)W * sizeof(u64)); xmallocs(rem[d], "rem");
        tmp[d] = malloc((size_t)W * sizeof(u64)); xmallocs(tmp[d], "tmp");
    }
    bestclq = malloc((size_t)P * sizeof(int));     xmallocs(bestclq, "bestclq");
    curclq  = malloc((size_t)P * sizeof(int));     xmallocs(curclq, "curclq");
    ord2_d  = calloc(MAXDEPTH, sizeof(int *));     xmallocs(ord2_d, "ord2_d");
    suf_d   = calloc(MAXDEPTH, sizeof(int *));     xmallocs(suf_d, "suf_d");

    /* quadratic residues: squares of 1..(p-1)/2 */
    for (int k = 1; k <= (p - 1) / 2; k++) {
        long long sq = (long long)k * k % p;
        qr[WRD(sq)] |= BIT(sq);
    }
    /* p ≡ 1 mod 4  =>  -1 is a QR  =>  x~y iff (y-x) mod p is QR (symmetric) */
    for (int x = 0; x < p; x++)
        for (int y = x + 1; y < p; y++) {
            int d = y - x;
            if ((qr[WRD(d)] >> (d & 63)) & 1ULL) {
                adj[(size_t)x * W + WRD(y)] |= BIT(y);
                adj[(size_t)y * W + WRD(x)] |= BIT(x);
            }
        }
    built = 1;
}

/* collect set bits of b into out; rev=1 enumerates in reverse order */
static int collect(u64 *b, int *out) {
    int m = 0;
    if (!rev) {
        for (int i = 0; i < W; i++) {
            u64 x = b[i];
            while (x) { int t = __builtin_ctzll(x); out[m++] = (i << 6) + t; x &= x - 1; }
        }
    } else {
        for (int i = W - 1; i >= 0; i--) {
            u64 x = b[i];
            while (x) { int t = 63 - __builtin_clzll(x); out[m++] = (i << 6) + t; x ^= BIT(t); }
        }
    }
    return m;
}

/* saturation greedy coloring of candidate set V[0..m-1].
 * Fills ord[0..m-1] (processing order), col[0..m-1] (color, 0-based).
 * Returns k = number of colors used. Deterministic; ties by V order. */
static int color_sat(int m) {
    memset(colored, 0, (size_t)W * sizeof(u64));
    for (int i = 0; i < m; i++) {
        int v = V[i];
        csat[v] = 0;
        memset(cset + (size_t)v * CW, 0, (size_t)CW * sizeof(u64));
    }
    int k = 0;
    for (int step = 0; step < m; step++) {
        int bv = -1, bs = -1;
        for (int i = 0; i < m; i++) {
            int v = V[i];
            if ((colored[WRD(v)] >> (v & 63)) & 1ULL) continue;
            if (csat[v] > bs) { bs = csat[v]; bv = v; }
        }
        /* smallest color not used by colored neighbors of bv */
        int c = 0;
        while (c < k && ((cset[(size_t)bv * CW + (c >> 6)] >> (c & 63)) & 1ULL)) c++;
        if (c == k) {
            if (k >= KMAX) { fprintf(stderr, "KMAX exceeded\n"); exit(3); }
            k++;
        }
        cset[(size_t)bv * CW + (c >> 6)] |= BIT(c);
        ord[step] = bv; col[step] = c;
        colored[WRD(bv)] |= BIT(bv);
        /* propagate: uncolored neighbors gain color c in their sets */
        u64 *row = adj + (size_t)bv * W;
        for (int wi = 0; wi < W; wi++) {
            u64 x = row[wi];
            while (x) {
                int t = __builtin_ctzll(x);
                int u = (wi << 6) + t;
                x &= x - 1;
                if ((colored[WRD(u)] >> (u & 63)) & 1ULL) continue;
                if (!((cset[(size_t)u * CW + (c >> 6)] >> (c & 63)) & 1ULL)) {
                    cset[(size_t)u * CW + (c >> 6)] |= BIT(c);
                    csat[u]++;
                }
            }
        }
    }
    return k;
}

/* stable counting-sort ord/col by color into ord2/col2, then suffix counts:
 * suf[i] = number of distinct colors among positions i..m-1. */
static void color_sort(int m, int k) {
    static int *cnt = NULL;
    static int cntcap = 0;
    if (cntcap < k + 1) {
        cnt = realloc(cnt, (size_t)(k + 1) * sizeof(int));
        if (!cnt) { fprintf(stderr, "OOM cnt\n"); exit(2); }
        cntcap = k + 1;
    }
    memset(cnt, 0, (size_t)(k + 1) * sizeof(int));
    for (int i = 0; i < m; i++) cnt[col[i]]++;
    int s = 0;
    for (int c = 0; c < k; c++) { int t = cnt[c]; cnt[c] = s; s += t; }
    for (int i = 0; i < m; i++) {
        int p2 = cnt[col[i]]++;
        ord2[p2] = ord[i];
        col2[p2] = col[i];
    }
    col2[m] = -1;
    suf[m] = 0;
    for (int i = m - 1; i >= 0; i--)
        suf[i] = suf[i + 1] + (col2[i] != col2[i + 1] ? 1 : 0);
}

/* degree-greedy initial clique (lower bound) */
static void greedy_lb(void) {
    int *deg = malloc((size_t)P * sizeof(int)); xmallocs(deg, "deg");
    int maxdeg = 0;
    for (int v = 0; v < P; v++) {
        int d = 0;
        u64 *row = adj + (size_t)v * W;
        for (int i = 0; i < W; i++) d += __builtin_popcountll(row[i]);
        deg[v] = d;
        if (d > maxdeg) maxdeg = d;
    }
    int m = 0;
    int *idx = malloc((size_t)P * sizeof(int)); xmallocs(idx, "idx");
    for (int d = maxdeg; d >= 0; d--)
        for (int v = 0; v < P; v++)
            if (deg[v] == d) idx[m++] = v;
    u64 *clq = calloc(W, sizeof(u64)); xmallocs(clq, "clq");
    int r = 0;
    for (int i = 0; i < P; i++) {
        int v = idx[i];
        u64 *row = adj + (size_t)v * W;
        int ok = 1;
        for (int wi = 0; wi < W; wi++)
            if ((row[wi] & clq[wi]) != clq[wi]) { ok = 0; break; }
        if (ok) { clq[WRD(v)] |= BIT(v); curclq[r++] = v; }
    }
    best = r;
    if (r > 0) memcpy(bestclq, curclq, (size_t)r * sizeof(int));
    free(deg); free(idx); free(clq);
}

/* exact B&B: r = |current clique|, c = candidate bitset */
static void expand(int r, u64 *c, int depth) {
    if (r > best) {
        best = r;
        memcpy(bestclq, curclq, (size_t)r * sizeof(int));
    }
    nodes++;
    if (depth >= MAXDEPTH) { fprintf(stderr, "MAXDEPTH\n"); exit(5); }
    int m = collect(c, V);
    if (m == 0) return;
    int k = color_sat(m);
    if (dbg && nodes <= 40)
        fprintf(stderr, "DBG d=%d r=%d m=%d k=%d best=%d\n", depth, r, m, k, best);
    if (r + k <= best) return;
    color_sort(m, k);
    /* child recursion clobbers global ord2/suf — snapshot for this level */
    if (!ord2_d[depth]) {
        ord2_d[depth] = malloc((size_t)P * sizeof(int));       xmallocs(ord2_d[depth], "ord2_d");
        suf_d[depth]  = malloc((size_t)(P + 1) * sizeof(int)); xmallocs(suf_d[depth], "suf_d");
    }
    memcpy(ord2_d[depth], ord2, (size_t)m * sizeof(int));
    memcpy(suf_d[depth], suf, (size_t)(m + 1) * sizeof(int));
    int *myo = ord2_d[depth], *mys = suf_d[depth];
    u64 *R = rem[depth], *T = tmp[depth];
    memcpy(R, c, (size_t)W * sizeof(u64));
    for (int i = 0; i < m; i++) {
        if (r + mys[i] <= best) {
            if (dbg && depth <= 2)
                fprintf(stderr, "DBG break d=%d i=%d r=%d mys[i]=%d best=%d\n", depth, i, r, mys[i], best);
            break;
        }   /* suf non-increasing in i */
        int v = myo[i];
        R[WRD(v)] &= ~BIT(v);
        u64 *row = adj + (size_t)v * W;
        for (int wi = 0; wi < W; wi++) T[wi] = R[wi] & row[wi];
        curclq[r] = v;
        expand(r + 1, T, depth + 1);
    }
}

static long long now_ms(void) {
    struct timespec ts;
    clock_gettime(CLOCK_MONOTONIC, &ts);
    return (long long)ts.tv_sec * 1000 + ts.tv_nsec / 1000000;
}

/* solve one prime; prints result line; returns omega */
static int solve(int p) {
    build(p);
    greedy_lb();
    u64 *all = calloc(W, sizeof(u64)); xmallocs(all, "all");
    for (int i = 0; i < W; i++) all[i] = ~0ULL;
    if (P & 63) all[W - 1] = (1ULL << (P & 63)) - 1;
    long long t0 = now_ms();
    nodes = 0;
    expand(0, all, 0);
    long long ms = now_ms() - t0;
    /* self-verify witness */
    for (int i = 0; i < best; i++)
        for (int j = i + 1; j < best; j++) {
            int a = bestclq[i], b = bestclq[j];
            if (!((adj[(size_t)a * W + WRD(b)] >> (b & 63)) & 1ULL)) {
                fprintf(stderr, "WITNESS FAIL p=%d\n", p);
                exit(4);
            }
        }
    printf("P %d omega=%d witness=", p, best);
    for (int i = 0; i < best; i++) printf("%s%d", i ? "," : "", bestclq[i]);
    printf(" nodes=%lld ms=%lld\n", nodes, ms);
    fflush(stdout);
    return best;
}

static int is_prime(int n) {
    if (n < 2) return 0;
    for (int i = 2; (long long)i * i <= n; i++)
        if (n % i == 0) return 0;
    return 1;
}

int main(int argc, char **argv) {
    if (argc >= 2 && !strcmp(argv[1], "cal")) {
        /* OEIS A320757: clique number of the Paley graph, n-th prime ≡ 1 (mod 4)
         * (62 terms, p up to 733) + report anchor ω(P_1669)=13 (wave5h) */
        static const int cal_p[] = {5, 13, 17, 29, 37, 41, 53, 61, 73, 89,
                                    97, 101, 109, 113, 137, 149, 157, 173, 181, 193,
                                    197, 229, 233, 241, 257, 269, 277, 281, 293, 313,
                                    317, 337, 349, 353, 373, 389, 397, 401, 409, 421,
                                    433, 449, 457, 461, 509, 521, 541, 557, 569, 577,
                                    593, 601, 613, 617, 641, 653, 661, 673, 677, 701,
                                    709, 733, 1669};
        static const int cal_w[] = {2, 3, 3, 4, 4, 5, 5, 5, 5, 5,
                                    6, 5, 6, 7, 7, 7, 7, 8, 7, 7,
                                    8, 9, 7, 7, 7, 8, 8, 7, 8, 8,
                                    9, 9, 9, 9, 8, 9, 9, 9, 9, 9,
                                    11, 9, 11, 11, 9, 9, 11, 11, 9, 10,
                                    11, 11, 12, 11, 11, 11, 11, 11, 11, 10,
                                    10, 11, 13};
        int n = (int)(sizeof(cal_p) / sizeof(cal_p[0]));
        int pass = 0, fail = 0;
        for (int i = 0; i < n; i++) {
            int got = solve(cal_p[i]);
            int ok = (got == cal_w[i]);
            printf("CAL p=%d expected=%d got=%d %s\n", cal_p[i], cal_w[i], got, ok ? "PASS" : "FAIL");
            fflush(stdout);
            ok ? pass++ : fail++;
        }
        printf("CAL_TOTAL n=%d pass=%d fail=%d\nCAL_RESULT %s\n", n, pass, fail,
               fail == 0 ? "PASS" : "FAIL");
        return fail == 0 ? 0 : 1;
    }
    if (argc >= 3 && !strcmp(argv[1], "one")) {
        int p = atoi(argv[2]);
        if (p % 4 != 1 || !is_prime(p)) {
            fprintf(stderr, "not a prime ≡ 1 mod 4: %d\n", p);
            return 2;
        }
        if (argc >= 4) {
            if (!strcmp(argv[3], "rev")) rev = 1;
            else if (!strcmp(argv[3], "dbg")) dbg = 1;
        }
        solve(p);
        return 0;
    }
    if (argc >= 4 && !strcmp(argv[1], "primes")) {
        int lo = atoi(argv[2]), hi = atoi(argv[3]);
        for (int n = lo + 1; n <= hi; n++)
            if (n % 4 == 1 && is_prime(n)) printf("%d\n", n);
        return 0;
    }
    fprintf(stderr, "usage: paley78 cal | one <p> [rev] | primes <lo> <hi>\n");
    return 2;
}