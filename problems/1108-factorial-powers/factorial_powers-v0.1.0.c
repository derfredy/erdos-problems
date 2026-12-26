/* factorial_powers.c — Erdős #1108: potencias perfectas (a^b, b>=2) que son
 * suma de factoriales n! con n en un subconjunto finito de ℕ (0! incluida —
 * convención del enunciado S ⊂ ℕ, coincide con OEIS A051761 que lista 0 y 4).
 *
 * Exhaustivo hasta N: subconjuntos de {0!, 1!, ..., N!} = 2^(N+1) sumas;
 * tope S(N) = sum_{i=0}^N i!.
 *   Pase A (lado sumas): DFS de todas las sumas; test cuadrado (isqrt bit a
 *     bit). Paralelizado por prefijos de TOPBITS decisiones.
 *   Pase B (lado potencias, b>=3): cada (a,b) con a^b <= S(N) pasa greedy
 *     subset-sum: toma i! si resta >= i! (i=N..2); el resto final r ∈ {0,1,2}
 *     es representable con los doses 1 (0!, 1!); r=3 no.
 *   Unión = lista completa. Test de humo: N=15 reproduce A051761 (21/21) y
 *   A025494 (16/16).
 *
 * Build:  gcc -O2 -fopenmp -o factorial_powers factorial_powers.c -lm
 * Uso:    ./factorial_powers N [--jobs K] [--stopfile PATH]
 * Salida: stdout TSV value<TAB>form<TAB>factoriales<TAB>pass ; stderr progreso.
 * Exit: 0 OK, 2 STOPPED_BY_USER.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <math.h>
#include <time.h>
#include <omp.h>

typedef __int128 u128;
typedef unsigned __int128 u128u;
typedef uint64_t u64;

static int N = 28;
static u128 fact[40];            /* fact[i] = i!, i=0..N (fact[0]=fact[1]=1) */
static const char *stopfile = NULL;
static volatile int stopped = 0;

static void check_stop(void) {
    if (!stopfile || stopped) return;
    FILE *f = fopen(stopfile, "r");
    if (f) { fclose(f); stopped = 1; fprintf(stderr, "stopfile detectado\n"); }
}

static int is_square(u128 n) {
    if (n <= 1) return n == 1;
    u128 orig = n, res = 0, bit = (u128)1 << 62;
    while (bit > n) bit >>= 2;
    while (bit != 0) {
        if (n >= res + bit) { n -= res + bit; res = (res >> 1) + bit; }
        else res >>= 1;
        bit >>= 2;
    }
    return res * res == orig;
}

/* greedy subset-sum sobre {0!,1!,...,N!}: toma i! (i=N..2) si resta>=i!,
 * luego el resto r<=2 se cubre con los doses unos (0! y/o 1!).
 * mask: bit i = se usó i! (bit 1 = 1!; bit 0 = 0! solo si r==2). */
static int greedy_subset(u128 n, u64 *mask) {
    u64 m = 0;
    for (int i = N; i >= 2; i--) {
        if (n >= fact[i]) { n -= fact[i]; m |= (1ULL << i); }
    }
    if (n > 2) return 0;                  /* resto no cubrible con {0!,1!} */
    if (n >= 1) m |= (1ULL << 1);         /* usa 1! */
    if (n == 2) m |= (1ULL << 0);         /* 0!+1! = 2 (p.ej. 4 = 2!+1!+0!) */
    if (mask) *mask = m;
    return 1;
}

typedef struct { u128 val; char form[48]; u64 mask; int pass; } Hit;
static Hit *hits = NULL;
static long n_hits = 0, n_hits_cap = 0;

static void record_hit(u128 val, const char *form, u64 mask, int pass) {
    #pragma omp critical
    {
        if (n_hits == n_hits_cap) {
            n_hits_cap = n_hits_cap ? n_hits_cap * 2 : 1024;
            hits = realloc(hits, (size_t)n_hits_cap * sizeof(Hit));
        }
        hits[n_hits].val = val;
        snprintf(hits[n_hits].form, sizeof(hits[n_hits].form), "%s", form);
        hits[n_hits].mask = mask;
        hits[n_hits].pass = pass;
        n_hits++;
    }
}

/* DFS sobre elementos N..0 (0! incluida); hoja = subconjunto completo */
static void dfs(int level, u128 sum, u64 mask) {
    if (level < 0) {
        if (sum == 0) record_hit(0, "empty", 0, 1);
        else if (is_square(sum)) record_hit(sum, "square", mask, 1);
        return;
    }
    dfs(level - 1, sum, mask);
    dfs(level - 1, sum + fact[level], mask | (1ULL << level));
}

#define TOPBITS 12
static void pass_A(void) {
    const int tb = N + 1 < TOPBITS ? N + 1 : TOPBITS;   /* N<12: prefijo cubre todo */
    const long nchunks = 1L << tb;
    const int start_level = N - tb;
    #pragma omp parallel for schedule(dynamic, 16)
    for (long c = 0; c < nchunks; c++) {
        if ((c & 255) == 0) check_stop();
        if (stopped) continue;
        u128 base = 0; u64 bmask = 0;
        for (int j = tb - 1; j >= 0; j--) {
            int fi = N - j;                /* j=tb-1 -> elemento N */
            if (fi < 0) continue;
            if (c & (1L << j)) { base += fact[fi]; bmask |= (1ULL << fi); }
        }
        dfs(start_level, base, bmask);
    }
}

/* a^b con guard de overflow: devuelve 1 si cabe y <= lim */
static int pow_le(u128 a, int b, u128 lim, u128 *out) {
    u128u p = 1;
    for (int k = 0; k < b; k++) {
        if (p > (u128u)-1 / a) return 0;
        p *= a;
        if (p > (u128u)lim) return 0;
    }
    *out = (u128)p;
    return 1;
}

static void pass_B(u128 S) {
    u128 p;
    for (int b = 3; b <= 127; b++) {
        /* 2^b > S => para todo b' > b tambien 2^b' > S: nada que chequear */
        if (!pow_le((u128)2, b, S, &p)) break;
        double lg = log((double)S) / b;
        u128 a = (u128)pow(2.0, lg > 62 ? 62 : lg);
        if (a < 2) a = 2;
        while (a > 2 && !pow_le(a, b, S, &p)) a--;
        while (pow_le(a + 1, b, S, &p)) a++;
        #pragma omp parallel for schedule(static)
        for (long long avl = 2; avl <= (long long)a; avl++) {
            u128 av = (u128)avl;
            if ((avl & 65535) == 0) check_stop();
            if (stopped) continue;
            u128 n;
            if (!pow_le(av, b, S, &n)) continue;
            u64 mask;
            if (greedy_subset(n, &mask)) {
                char form[48];
                snprintf(form, sizeof(form), "%llu^%d", avl, b);
                record_hit(n, form, mask, 2);
            }
        }
        fprintf(stderr, "  b=%d done (a_max=%llu)\n", b, (unsigned long long)a);
    }
}

static u128 sum_all(int n) {              /* sum_{i=0}^n i! */
    u128 s = 0;
    for (int i = 0; i <= n; i++) s += fact[i];
    return s;
}

static void print_u128(u128 v, char *buf) {
    if (v == 0) { buf[0] = '0'; buf[1] = 0; return; }
    char tmp[64]; int i = 0;
    while (v > 0) { tmp[i++] = (char)('0' + (int)(v % 10)); v /= 10; }
    int j = 0;
    while (i > 0) buf[j++] = tmp[--i];
    buf[j] = 0;
}

static int cmp_hit(const void *a, const void *b) {
    const Hit *x = a, *y = b;
    if (x->val < y->val) return -1;
    if (x->val > y->val) return 1;
    return 0;
}

int main(int argc, char **argv) {
    if (argc < 2) { fprintf(stderr, "uso: %s N [--jobs K] [--stopfile PATH]\n", argv[0]); return 1; }
    N = atoi(argv[1]);
    if (N < 2 || N > 33) { fprintf(stderr, "N fuera de [2,33]\n"); return 1; }
    int jobs = 0;
    for (int i = 2; i < argc; i++) {
        if (!strcmp(argv[i], "--jobs") && i + 1 < argc) jobs = atoi(argv[++i]);
        else if (!strcmp(argv[i], "--stopfile") && i + 1 < argc) stopfile = argv[++i];
    }
    if (jobs > 0) omp_set_num_threads(jobs);

    fact[0] = 1;
    for (int i = 1; i <= N; i++) fact[i] = fact[i - 1] * i;
    u128 S = sum_all(N);

    char sb[64];
    fprintf(stderr, "factorial_powers: N=%d S(N)=", N);
    print_u128(S, sb);
    fprintf(stderr, "%s\n", sb);

    double t0 = omp_get_wtime();
    fprintf(stderr, "pase A: 2^%d subconjuntos...\n", N + 1);
    pass_A();
    fprintf(stderr, "  pase A: %.1fs, hits=%ld\n", omp_get_wtime() - t0, n_hits);

    t0 = omp_get_wtime();
    fprintf(stderr, "pase B: potencias b>=3 hasta S(N)...\n");
    pass_B(S);
    fprintf(stderr, "  pase B: %.1fs, hits total=%ld\n", omp_get_wtime() - t0, n_hits);

    if (stopped) { fprintf(stderr, "STOPPED_BY_USER\n"); return 2; }

    qsort(hits, (size_t)n_hits, sizeof(Hit), cmp_hit);

    u128 prev = 0; int have_prev = 0, dup = 0, uniq = 0;
    for (long i = 0; i < n_hits; i++) {
        if (have_prev && hits[i].val == prev) { dup++; continue; }
        have_prev = 1; prev = hits[i].val; uniq++;
        char vb[64]; print_u128(hits[i].val, vb);
        char facs[512]; facs[0] = 0;
        for (int bit = 0; bit <= N; bit++) {
            if (hits[i].mask & (1ULL << bit)) {
                char tmp[24];
                if (bit == 0) snprintf(tmp, sizeof(tmp), "%s0!", facs[0] ? "," : "");
                else snprintf(tmp, sizeof(tmp), "%s%d!", facs[0] ? "," : "", bit);
                strncat(facs, tmp, sizeof(facs) - strlen(facs) - 1);
            }
        }
        printf("%s\t%s\t%s\tpass%d\n", vb, hits[i].form, facs, hits[i].pass);
    }
    fprintf(stderr, "RESULT: %d hits únicos (%d dup cross-pass) en N=%d\n", uniq, dup, N);
    return 0;
}