# 1107 verifier — byte-exact reproduction of the site working report

The site publishes a working report for problem 1107
(https://erdosproblemaday.com/report/1107) with SHA-256 fingerprints of the
reachable bitsets, per-layer counts, and certified exception lists.
sumfull1107.c reproduces ALL of them byte-exactly (2026-12-26, gcc -O2
-march=native, x86_64):

| r | N | coins | misses | largest miss | layer counts (k=1..r+1) | bitset SHA-256 (report = ours) |
|---|---|-------|--------|--------------|--------------------------|--------------------------------|
| 3 | 10^7 | 713 | 45 | 2,039 | 713, 204292, 8881821, 9999955 | c52eec526ab7564f8a361367ca75f05f41604e3148b4fb1efa8084522b4edc77 ✓ |
| 4 | 10^8 | 464 | 1,318 | 150,271 | 464, 94293, 9555487, 98712504, 99998682 | 22b66404a9eaf38e0fd017740c872379dbd503f50a0fed96aee06e19f77c3c55 ✓ |
| 5 | 10^8 | 211 | 6,018 | 449,560 | 211, 19806, 1075929, 29391066, 99647566, 99993982 | 4ddcf98ec5b6d82b5d3eb41878f7691dcb9a168b92143c8e4bcbdd8549427e72 ✓ |
| 6 | 10^8 | 121 | 37,036 | 4,034,495 | 121, 6491, 205590, 4145453, 43729370, 98482450, 99962964 | 683e61d6c88e9a4940d911679490fc59172b941b4ba0242567bb3e5fc9bc7b6d ✓ |
| 7 | 10^8 | 77 | 274,426 | 41,892,928 | 77, 2622, 53708, 750606, 7397528, 44474702, 95080280, 99725574 | 487c76d10d375cf93c7801070f85efb7d8b68f03063fa6994dc5ed58706fbba3 ✓ |
| 8 | 10^8 | 52 | 1,887,385 | 99,954,776 | 52, 1237, 18309, 191523, 1508112, 9067169, 38143527, 84665785, 98112615 | 77cf207094316160965f43034973dc2722bb356c287d3f9f96641c1c8adfab78 ✓ |

The full 45-number exception list for r=3, N=10^7 matches the report exactly:
5,6,7,12,13,14,15,20,21,22,23,31,38,39,46,47,53,58,69,77,79,85,95,101,103,111,
175,196,212,228,231,247,327,444,458,490,606,662,860,975,1167,1470,1821,1967,2039

Convention (confirmed against the report): A_r(N) = {a: 1 <= a <= N, a is
r-full}; 1 is vacuously r-full and IS a coin; addends may repeat; bit 0 is
padding for the "at most" convention; bitset = little-endian, bit n =
representability of n, hashed over exactly ceil((N+1)/8) bytes.

Reproduce with:
  gcc -O2 -march=native -o sumfull1107 sumfull1107.c -lm
  ./sumfull1107 <r> <N> --one=1 --dumpbits=bits.bin --layers=layers.txt
  head -c $(( (N+8)/8 )) bits.bin | sha256sum

Bug history (fixed in this commit): shift_or() read A[-1] (heap metadata) for
the cross-word shift term, corrupting bits just below every coin whenever the
bitset allocation was large enough for a non-zero header word. Small-N tests
passed silently; large-N runs over-generated. Guarded with j==0 -> 0.