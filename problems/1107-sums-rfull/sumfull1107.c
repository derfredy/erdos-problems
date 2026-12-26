/* sumfull1107.c — Erdős #1107: count integers <= N that are NOT a sum of at most
 * r+1 r-full numbers (r-full: every prime exponent >= r; 1 is vacuously r-full).
 *
 * Independent method: bounded-cardinality bitset DP.
 *   S_0 = {0};  S_k = S_{k-1} UNION_c (S_{k-1} + c)   for k = 1..r+1
 * Two bitsets (A = read-only source, B = accumulator) → race-free, band-parallelizable.
 * Coins = r-full numbers in [lo, N]: DFS over primes p <= N^(1/r), exponents >= r;
 * 1 included as a coin iff --one=1 (vacuously r-full; default).
 *
 * Build:  gcc -O2 -march=native -o sumfull1107 sumfull1107.c -lm
 * Usage:  ./sumfull1107 <r> <N> [--one=1|0] [--list=FILE]
 * Output (stdout, TSV): r  N  one  levels  ncoins  count_nonrepr  largest_nonrepr
 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <math.h>

static uint64_t *A, *B;
static size_t NW;          /* words covering bits [0, N] */
static size_t N;           /* inclusive bound */
static uint64_t lastmask;  /* mask for the final partial word */

static void die(const char *m){ fprintf(stderr, "FATAL: %s\n", m); exit(1); }

/* B |= A << c   (A read-only; caller pre-initializes B) */
static void shift_or(size_t c){
    size_t cw = c >> 6, bw = c & 63;
    if (cw >= NW) return;
    if (bw == 0){
        for (size_t i = NW; i-- > cw;) B[i] |= A[i - cw];
    } else {
        for (size_t i = NW; i-- > cw;){
            size_t j = i - cw;
            /* guard j==0: A[-1] is heap metadata, NOT a valid word (was a real
               bug: corrupted bits just below every coin for large N) */
            uint64_t hi = (j == 0) ? 0 : (A[j - 1] >> (64 - bw));
            B[i] |= (A[j] << bw) | hi;
        }
    }
    B[NW - 1] &= lastmask;
}

/* ---- coin enumeration: r-full numbers <= N ---- */
static uint64_t *coins; static size_t ncoins, capcoins;
static size_t *primes; static size_t nprimes;

static void add_coin(uint64_t v){
    if (ncoins == capcoins){
        capcoins = capcoins ? capcoins * 2 : 4096;
        coins = realloc(coins, capcoins * sizeof(*coins));
        if (!coins) die("realloc coins");
    }
    coins[ncoins++] = v;
}

static void dfs(size_t idx, uint64_t val, int r){
    if (idx == nprimes){
        if (val > 1) add_coin(val);
        return;
    }
    uint64_t p = primes[idx];
    dfs(idx + 1, val, r);                 /* skip prime idx */
    /* p^r with overflow guard against N */
    uint64_t pk = 1;
    for (int e = 0; e < r; e++){
        if (pk > N / p) return;           /* p^r > N: this prime unusable */
        pk *= p;
    }
    uint64_t pe = pk;                     /* pe = p^e, e = r, r+1, ... */
    while (pe <= N){
        if (val <= N / pe){
            uint64_t v = val * pe;
            if (v >= 2) dfs(idx + 1, v, r);
        }
        if (pe > N / p) break;
        pe *= p;
    }
}

static int cmp_u64(const void *a, const void *b){
    uint64_t x = *(const uint64_t *)a, y = *(const uint64_t *)b;
    return x < y ? -1 : x > y ? 1 : 0;
}

int main(int argc, char **argv){
    if (argc < 3){
        fprintf(stderr, "usage: %s <r> <N> [--one=0|1] [--list=FILE]\n", argv[0]);
        return 2;
    }
    int r = atoi(argv[1]);
    N = (size_t)strtoull(argv[2], NULL, 10);
    int one = 1; char *listfile = NULL; char *bitfile = NULL; FILE *layersfile = NULL;
    for (int i = 3; i < argc; i++){
        if (!strncmp(argv[i], "--one=", 6)) one = atoi(argv[i] + 6);
        else if (!strncmp(argv[i], "--list=", 7)) listfile = argv[i] + 7;
        else if (!strncmp(argv[i], "--dumpbits=", 11)) bitfile = argv[i] + 11;
        else if (!strncmp(argv[i], "--layers=", 9)) layersfile = fopen(argv[i] + 9, "w");
    }
    if (r < 2 || N < 1) die("r >= 2 and N >= 1 required");

    /* primes up to N^(1/r) */
    double rth = pow((double)N, 1.0 / r);
    if (rth > 2e9) die("N^(1/r) too large for this sieve");
    size_t P = (size_t)rth + 1;
    unsigned char *sieve = calloc(P, 1); if (!sieve) die("calloc sieve");
    primes = malloc(P * sizeof(*primes)); if (!primes) die("malloc primes");
    for (size_t i = 2; i < P; i++){
        if (!sieve[i]){
            primes[nprimes++] = i;
            for (size_t j = i * i; j < P; j += i) sieve[j] = 1;
        }
    }
    free(sieve);

    if (one) add_coin(1);                 /* 1 vacuously r-full */
    dfs(0, 1, r);
    qsort(coins, ncoins, sizeof(*coins), cmp_u64);
    size_t m = 0;
    for (size_t i = 0; i < ncoins; i++)
        if (i == 0 || coins[i] != coins[i - 1]) coins[m++] = coins[i];
    ncoins = m;

    /* bitsets over [0, N] */
    NW = (N >> 6) + 1;
    size_t rem = N & 63;
    lastmask = (rem == 63) ? ~0ULL : ((1ULL << (rem + 1)) - 1);
    A = calloc(NW, 8); B = calloc(NW, 8);
    if (!A || !B) die("calloc bitsets");
    A[0] = 1;                             /* S_0 = {0} */

    for (int k = 1; k <= r + 1; k++){
        memcpy(B, A, NW * 8);
        for (size_t c = 0; c < ncoins; c++)
            if (coins[c] <= N) shift_or((size_t)coins[c]);
        uint64_t *t = A; A = B; B = t;
        if (layersfile){
            size_t pc = 0;
            for (size_t i = 0; i < NW; i++){
                uint64_t w = A[i];
                while (w){ w &= w - 1; pc++; }
            }
            /* bit 0 is padding (empty sum) — report counts positive integers */
            if ((A[0] & 1) && pc > 0) pc--;
            fprintf(layersfile, "%d\t%zu\n", k, pc);
        }
    }

    if (bitfile){
        FILE *bf = fopen(bitfile, "wb");
        if (!bf) die("cannot open dumpbits file");
        size_t nbytes = (N + 1 + 7) / 8;           /* exactly ceil((N+1)/8) bytes */
        if (fwrite(A, 1, nbytes, bf) != nbytes) die("short write dumpbits");
        fclose(bf);
    }

    /* count + largest non-representable in [1, N] */
    size_t count = 0, largest = 0;
    FILE *lf = listfile ? fopen(listfile, "w") : NULL;
    if (listfile && !lf) die("cannot open list file");
    for (size_t n = 1; n <= N; n++){
        if (!((A[n >> 6] >> (n & 63)) & 1)){
            count++; largest = n;
            if (lf) fprintf(lf, "%zu\n", n);
        }
    }
    if (lf) fclose(lf);
    printf("%d\t%zu\t%d\t%d\t%zu\t%zu\t%zu\n", r, N, one, r + 1, ncoins, count, largest);
    return 0;
}