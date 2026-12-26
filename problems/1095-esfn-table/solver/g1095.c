/*
 * g1095.c — Erdős–Selfridge function g(k) (Erdős problem #1095, OEIS A003458)
 *
 *   g(k) = least n > k+1 such that every prime factor of C(n,k) is > k.
 *
 * Method (Kummer's theorem): a prime p divides C(n,k) iff adding k + (n-k)
 * in base p produces at least one carry. So g(k) is the least n > k+1 for
 * which NO prime p <= k produces a carry. p=2 is checked with a single AND
 * (no binary carry iff k & (n-k) == 0); odd primes use the digit walk.
 *
 * Zero dependencies, C99. Modes:
 *   g1095 anchor                      -> recompute k=1..41, compare vs OEIS
 *                                        A003458 table (fail-fast anchor)
 *   g1095 sweep --from K --to K [--cap H] [--stopfile F] [--outdir D]
 *                                      [--nmax N]  -> checkpointed sweep
 *
 * Contract: stop-file checked between k AND inside scans (every 2^20 n);
 * per-k checkpoint (results/g_table.txt rewritten atomically after each k)
 * AND mid-scan progress (results/progress_k<K>.txt: last scanned n), so a
 * k that does not fit one cap window resumes where it left off instead of
 * restarting. Wall-clock cap: on expiry partial results are kept, exit 0
 * with a STOPPED_BY_CAP marker (kill never corrupts).
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include <sys/stat.h>

#define MAXK 256
#define ANCHOR_N 41
/* OEIS A003458, a(1..41), fetched 2026-12-26 (https://oeis.org/A003458) */
static const long long OEIS[ANCHOR_N] = {
    3, 6, 7, 7, 23, 62, 143, 44, 159, 46,
    47, 174, 2239, 239, 719, 241, 5849, 2098, 2099, 43196,
    14871, 19574, 35423, 193049, 2105, 36287, 1119, 284, 240479, 58782,
    341087, 371942, 6459, 69614, 37619, 152188, 152189, 487343, 767919, 85741,
    3017321
};

static double now_s(void) {
    struct timespec ts;
    clock_gettime(CLOCK_MONOTONIC, &ts);
    return ts.tv_sec + 1e-9 * ts.tv_nsec;
}

/* primes <= n, simple sieve; returns count */
static int sieve_primes(int n, int *out) {
    if (n < 2) return 0;
    char *comp = calloc((size_t)n + 1, 1);
    int cnt = 0;
    for (int i = 2; i <= n; i++) {
        if (!comp[i]) {
            out[cnt++] = i;
            for (long long j = (long long)i * i; j <= n; j += i) comp[j] = 1;
        }
    }
    free(comp);
    return cnt;
}

/* Kummer carry test: >=1 carry when adding k + nk in base p? */
static int has_carry(long long k, long long nk, int p) {
    long long x = k, y = nk;
    int c = 0, occ = 0;
    while (x || y || c) {
        int s = (int)(x % p) + (int)(y % p) + c;
        if (s >= p) { c = 1; occ = 1; } else { c = 0; }
        x /= p; y /= p;
    }
    return occ;
}

static void progress_path(char *buf, size_t n, const char *outdir, int k) {
    snprintf(buf, n, "%s/progress_k%d.txt", outdir, k);
}

/* least n > k+1 with no prime p<=k dividing C(n,k).
 * Returns g, or -1 (none <= nmax), or -2 (cap hit; *progress_n = last n).
 * Resumes from results/progress_k<k>.txt if present. */
static long long g_of(int k, long long nmax, int *primes, int npr,
                      double stop_at, const char *outdir, long long *progress_n) {
    char ppath[600];
    progress_path(ppath, sizeof ppath, outdir, k);
    long long n = k + 2;
    FILE *pf = fopen(ppath, "r");
    if (pf) {
        long long resume = 0;
        if (fscanf(pf, "%lld", &resume) == 1 && resume > k + 1) n = resume + 1;
        fclose(pf);
    }
    long long tick = n;
    for (; n <= nmax; n++) {
        if ((n & 0xFFFFF) == 0) {
            if (stop_at > 0 && now_s() > stop_at) {
                *progress_n = n;
                return -2;
            }
            if ((n - tick) >= (1LL << 22)) {   /* checkpoint every ~4.2M n */
                tick = n;
                pf = fopen(ppath, "w");
                if (pf) { fprintf(pf, "%lld\n", n); fclose(pf); }
            }
        }
        long long nk = n - k;
        if (k & nk) continue;               /* p=2: binary carry */
        int ok = 1;
        for (int i = 0; i < npr; i++) {
            int p = primes[i];
            if (p == 2) continue;
            if (has_carry(k, nk, p)) { ok = 0; break; }
        }
        if (ok) {
            remove(ppath);
            return n;
        }
    }
    remove(ppath);
    return -1;
}

/* ---------- results file: atomic rewrite of "k g(k)" lines ---------- */
static void write_table(const char *path, const long long *ks, const long long *gs, int n) {
    char tmp[700];
    snprintf(tmp, sizeof tmp, "%s.tmp", path);
    FILE *f = fopen(tmp, "w");
    if (!f) { perror("fopen tmp"); exit(2); }
    for (int i = 0; i < n; i++) fprintf(f, "%lld %lld\n", ks[i], gs[i]);
    fclose(f);
    if (rename(tmp, path) != 0) { perror("rename"); exit(2); }
}

static int load_table(const char *path, long long *ks, long long *gs, int max) {
    FILE *f = fopen(path, "r");
    if (!f) return 0;
    int n = 0;
    long long a, b;
    while (n < max && fscanf(f, "%lld %lld", &a, &b) == 2) { ks[n] = a; gs[n] = b; n++; }
    fclose(f);
    return n;
}

static int file_exists(const char *path) {
    struct stat st;
    return stat(path, &st) == 0;
}

/* ---------- anchor mode ---------- */
static int run_anchor(void) {
    int primes[MAXK];
    int fails = 0;
    printf("anchor: recomputing g(k) for k=1..%d vs OEIS A003458\n", ANCHOR_N);
    for (int k = 1; k <= ANCHOR_N; k++) {
        int npr = sieve_primes(k, primes);
        long long g = g_of(k, OEIS[k - 1], primes, npr, 0, "/tmp", NULL);
        int ok = (g == OEIS[k - 1]);
        if (!ok) fails++;
        printf("k=%2d  computed=%-10lld oeis=%-10lld %s\n", k, g, OEIS[k - 1], ok ? "OK" : "MISMATCH");
        fflush(stdout);
    }
    printf(fails == 0 ? "ANCHOR PASS %d/%d\n" : "ANCHOR FAIL %d mismatches\n",
           ANCHOR_N - fails, ANCHOR_N);
    return fails == 0 ? 0 : 1;
}

/* ---------- sweep mode ---------- */
int main(int argc, char **argv) {
    if (argc >= 2 && strcmp(argv[1], "anchor") == 0) return run_anchor();
    if (argc < 2 || strcmp(argv[1], "sweep") != 0) {
        fprintf(stderr, "usage: %s anchor | sweep --from K --to K [--cap H] "
                        "[--stopfile F] [--outdir D] [--nmax N]\n", argv[0]);
        return 2;
    }
    int k_from = 42, k_to = 70;
    double cap_h = 3.5;
    const char *stopfile = "/tmp/STOP_1095";
    const char *outdir = "results";
    long long nmax = 2000000000LL;
    for (int i = 2; i < argc; i++) {
        if (!strcmp(argv[i], "--from") && i + 1 < argc) k_from = atoi(argv[++i]);
        else if (!strcmp(argv[i], "--to") && i + 1 < argc) k_to = atoi(argv[++i]);
        else if (!strcmp(argv[i], "--cap") && i + 1 < argc) cap_h = atof(argv[++i]);
        else if (!strcmp(argv[i], "--stopfile") && i + 1 < argc) stopfile = argv[++i];
        else if (!strcmp(argv[i], "--outdir") && i + 1 < argc) outdir = argv[++i];
        else if (!strcmp(argv[i], "--nmax") && i + 1 < argc) nmax = atoll(argv[++i]);
        else { fprintf(stderr, "bad arg: %s\n", argv[i]); return 2; }
    }
    if (k_to < k_from) { fprintf(stderr, "--to < --from\n"); return 2; }
    if (k_to > MAXK) { fprintf(stderr, "k_to > %d\n", MAXK); return 2; }

    mkdir(outdir, 0755);
    char path[600];
    snprintf(path, sizeof path, "%s/g_table.txt", outdir);

    long long ks[MAXK], gs[MAXK];
    int n = load_table(path, ks, gs, MAXK);
    double t0 = now_s();
    double stop_at = t0 + cap_h * 3600.0;

    int primes[MAXK];
    printf("sweep: k=%d..%d nmax=%lld cap=%.2fh stopfile=%s (resumed %d k)\n",
           k_from, k_to, nmax, cap_h, stopfile, n);
    for (int k = k_from; k <= k_to; k++) {
        int done = 0;
        for (int i = 0; i < n; i++) if (ks[i] == k) { done = 1; break; }
        if (done) continue;
        if (file_exists(stopfile)) {
            printf("STOPPED_BY_USER (stopfile %s)\n", stopfile);
            return 0;
        }
        if (now_s() > stop_at) {
            printf("STOPPED_BY_CAP (partial results kept in %s)\n", path);
            return 0;
        }
        int npr = sieve_primes(k, primes);
        double tk0 = now_s();
        long long prog = 0;
        long long g = g_of(k, nmax, primes, npr, stop_at, outdir, &prog);
        double dt = now_s() - tk0;
        if (g == -2) {
            printf("STOPPED_BY_CAP mid-scan at k=%d (progress n=%lld kept; results in %s)\n",
                   k, prog, path);
            return 0;
        }
        ks[n] = k; gs[n] = g; n++;
        write_table(path, ks, gs, n);
        printf("k=%d  g=%lld  (%.1fs)%s\n", k, g, dt, g < 0 ? "  NOTFOUND<=nmax" : "");
        fflush(stdout);
    }
    printf("DONE_1095 (k=%d..%d complete)\n", k_from, k_to);
    return 0;
}