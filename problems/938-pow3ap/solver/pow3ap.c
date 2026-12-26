/* pow3ap.c — Erdős #938: exhaustive enumeration of 3-term arithmetic
 * progressions among CONSECUTIVE powerful numbers, up to bound X.
 *
 * Powerful numbers: n = a^2 * b^3 (every powerful number has this form).
 * A progression is a triple of consecutive powerful numbers
 * (p[i-1], p[i], p[i+1]) with p[i] - p[i-1] == p[i+1] - p[i].
 *
 * Method (deterministic, single-threaded, no deps):
 *   1. count  = sum_{b=1..cbrt(X)} isqrt(X / b^3)        (exact int sqrt)
 *   2. fill   = all a^2*b^3 <= X into one uint64 array
 *   3. radix-sort (LSD, 8-bit digits, 8 passes) + unique
 *   4. scan consecutive triples for the AP condition
 *   5. print progressions + FNV-1a-64 hash of the progression lines
 *
 * usage: pow3ap X
 * exit:  0 ok | 2 OOM | 3 bad arg
 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>

/* Exact integer sqrt for uint64 — digit-by-digit restoring method.
 * No libm dependency (container rootfs is read-only; keep deps at zero). */
static uint64_t isqrt_u64(uint64_t n) {
    if (n == 0) return 0;
    uint64_t x = 0;
    uint64_t bit = 1ULL << 62;
    while (bit > n) bit >>= 2;
    while (bit != 0) {
        if (n >= x + bit) { n -= x + bit; x = (x >> 1) + bit; }
        else              { x >>= 1; }
        bit >>= 2;
    }
    return x;
}

static void *xmalloc(size_t n) {
    void *p = malloc(n);
    if (!p) { fprintf(stderr, "OOM: %zu bytes\n", n); exit(2); }
    return p;
}

/* LSD radix sort, 8-bit digits. buf must hold n uint64. */
static void radix_sort(uint64_t *a, uint64_t *buf, size_t n) {
    static size_t cnt[256];
    for (int shift = 0; shift < 64; shift += 8) {
        memset(cnt, 0, sizeof(cnt));
        for (size_t i = 0; i < n; i++) cnt[(a[i] >> shift) & 255]++;
        size_t sum = 0;
        for (int b = 0; b < 256; b++) { size_t c = cnt[b]; cnt[b] = sum; sum += c; }
        for (size_t i = 0; i < n; i++) buf[cnt[(a[i] >> shift) & 255]++] = a[i];
        memcpy(a, buf, n * sizeof(uint64_t));
    }
}

static uint64_t fnv1a64(const void *data, size_t len) {
    const unsigned char *p = (const unsigned char *)data;
    uint64_t h = 1469598103934665603ULL; /* 0xcbf29ce484222325 */
    for (size_t i = 0; i < len; i++) {
        h ^= p[i];
        h *= 1099511628211ULL; /* 0x100000001b */
    }
    return h;
}

int main(int argc, char **argv) {
    if (argc != 2) { fprintf(stderr, "usage: pow3ap X\n"); return 3; }
    uint64_t X = strtoull(argv[1], NULL, 10);
    if (X == 0) { fprintf(stderr, "bad bound\n"); return 3; }

    /* pass 1: exact count of generated values (a^2*b^3 <= X, with dups) */
    uint64_t total = 0;
    for (uint64_t b = 1; b <= 2000000; b++) {
        uint64_t b3 = b * b * b;
        if (b3 > X) break;
        total += isqrt_u64(X / b3);
    }
    fprintf(stderr, "[pow3ap] X=%llu generated=%llu\n",
            (unsigned long long)X, (unsigned long long)total);

    uint64_t *arr = (uint64_t *)xmalloc((size_t)total * sizeof(uint64_t));
    uint64_t *buf = (uint64_t *)xmalloc((size_t)total * sizeof(uint64_t));

    /* pass 2: fill */
    size_t k = 0;
    for (uint64_t b = 1; b <= 2000000; b++) {
        uint64_t b3 = b * b * b;
        if (b3 > X) break;
        uint64_t amax = isqrt_u64(X / b3);
        for (uint64_t a = 1; a <= amax; a++) {
            arr[k++] = a * a * b3;
            if ((k & 0xFFFFFULL) == 0)
                fprintf(stderr, "[pow3ap] filled %llu/%llu\n",
                        (unsigned long long)k, (unsigned long long)total);
        }
    }
    if (k != total) { fprintf(stderr, "count mismatch %zu != %llu\n", k, (unsigned long long)total); return 4; }

    fprintf(stderr, "[pow3ap] sorting %zu values\n", k);
    radix_sort(arr, buf, k);

    /* unique + scan for consecutive 3-term APs (in-place compaction;
     * n <= i always, so arr[n]=arr[i] never clobbers unread data) */
    size_t n = 1;              /* arr[0] is the smallest value, unique */
    uint64_t prog_count = 0;
    char *out = NULL; size_t out_cap = 0, out_len = 0;
    #define APPEND(s, len) do { \
        if (out_len + (len) + 1 > out_cap) { \
            out_cap = (out_cap ? out_cap * 2 : 65536); \
            while (out_cap < out_len + (len) + 1) out_cap *= 2; \
            out = (char *)realloc(out, out_cap); \
            if (!out) { fprintf(stderr, "OOM out\n"); return 2; } \
        } \
        memcpy(out + out_len, (s), (len)); out_len += (len); out[out_len++] = '\n'; \
    } while (0)

    for (size_t i = 1; i < k; i++) {
        if (arr[i] == arr[n - 1]) continue;      /* duplicate */
        arr[n++] = arr[i];
        if (n >= 3) {
            uint64_t p0 = arr[n - 3], p1 = arr[n - 2], p2 = arr[n - 1];
            if (p1 - p0 == p2 - p1) {
                char line[128];
                int m = snprintf(line, sizeof(line), "%llu %llu %llu %llu",
                        (unsigned long long)p0, (unsigned long long)p1,
                        (unsigned long long)p2, (unsigned long long)(p1 - p0));
                APPEND(line, m);
                prog_count++;
            }
        }
    }

    fprintf(stderr, "[pow3ap] powerful=%zu progressions=%llu\n", n,
            (unsigned long long)prog_count);

    /* deterministic output */
    printf("# pow3ap X=%llu\n", (unsigned long long)X);
    printf("# powerful_numbers=%zu\n", n);
    printf("# generated=%llu\n", (unsigned long long)total);
    printf("# progressions=%llu\n", (unsigned long long)prog_count);
    if (out_len) fwrite(out, 1, out_len, stdout);
    uint64_t h = fnv1a64(out, out_len);
    printf("# fnv1a64=%016llx\n", (unsigned long long)h);
    return 0;
}
