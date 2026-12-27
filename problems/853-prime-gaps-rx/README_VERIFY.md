# Erdős Problem #853 (OEIS A390769) — r(x) extendida a 10^8 y 10^9

**Claim (exacto, computado):** r(10^8) = 264 y r(10^9) = 334, extendiendo la tabla
publicada (submission fuvxxj, VERIFIED 2026-12-24) desde x=10^7 dos órdenes de magnitud.

## Definición
g_n = p_{n+1} − p_n (brechas entre primos consecutivos).
r(x) = el menor entero par que NO aparece en {g_1, …, g_x}.

## Tabla completa
| x | r(x) | estado |
|---|------|--------|
| 10^3 | 36 | reproduce fuvxxj (VERIFIED) |
| 10^4 | 66 | reproduce fuvxxj (VERIFIED) |
| 10^5 | 102 | reproduce fuvxxj (VERIFIED) |
| 10^6 | 156 | reproduce fuvxxj (VERIFIED) |
| 10^7 | 200 | reproduce fuvxxj (VERIFIED) |
| **10^8** | **264** | **NUEVO (este paquete)** |
| **10^9** | **334** | **NUEVO (este paquete)** |

r(x) es estrictamente creciente en todas las potencias de 10 calculadas
(36 < 66 < 102 < 156 < 200 < 264 < 334) — consistente con la divergencia de a(n)
en A390769, aunque esto no es una prueba.

## Método
- Criba segmentada (numpy, 1 core, `probe_853.py`): segmentos de 2×10^7 hasta
  24,229,614,316 (cota de Dusart para el primo 10^9-ésimo), enumeración exacta de
  1,000,764,109 brechas consecutivas, marcado incremental con checkpoint por cada
  potencia de 10 (los resultados se emiten antes de terminar el job).
- Wall time total: 166.8 s (1141 segmentos). Memoria O(segmento) ≈ 200 MB.
- Ejecutado en el contenedor `mathmining` (192.168.4.70), 2026-12-27 ~13:15Z.

## Verificación independiente (PROTOCOL paso 4)
- `reviewer_853.py`: programa separado, pure-Python stdlib (sin numpy, criba
  odd-only distinta), reproduce r(10^3)=36, r(10^4)=66, r(10^5)=102 → `CROSS_CHECK PASS`.
- Las 5 tablas published (fuvxxj) reproducidas EXACTAMENTE por el solver → el solver
  y el referee del VERIFIED coinciden.

## Reproducción
```
python3 probe_853.py 1000000000      # ~167 s, 1 core  → PROBE853_JSON en stdout
python3 reviewer_853.py              # ~10 s, solape pequeño → CROSS_CHECK PASS
```

## Archivos
- `probe_853.py` — solver (criba segmentada + checkpoints)
- `reviewer_853.py` — chequeo independiente
- `results_p853.json` — salida PROBE853_JSON completa (tabla + metadata)
- `checkpoints_p853.log` — checkpoints en orden de ejecución
- `MANIFEST_SHA256.txt` — hashes de todos los archivos
