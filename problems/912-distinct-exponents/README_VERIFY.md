# Verificación — Erdős #912 data-play (A071626 extendida a n=10^8)

## Inputs

| Fichero | SHA-256 |
|---|---|
| `solver912.py` | `eaf43c177cf7f3e6982323505067452bfa56b47362569b833696739a2c84bd59` |
| `logs/run_20261228.log` | ver MANIFEST_SHA256.txt |
| `results/sample_912.txt` | muestra del dato (frontera + anclas + argmax) |

Dato completo: `a912.txt`, 1.38 GB (10^8 líneas `n a(n)`), **no versionado por tamaño**.
SHA-256: `349333746c6f31d85880324c71eb654e2c3c5cc7726511f0f6951f65c12b907b`.
Generado 2026-12-28 en contenedor Linux 16 CPU / 123 GB (uid 1000), un solo core.

## Reproducción (~11 min, un core, Python 3 stdlib-only)

```bash
# 1. generar la tabla completa (checkpoint cada 10^5, resume-safe, stop-file)
python3 solver912.py 100000000 a912.txt ckpt.json /tmp/STOP_912

# 2. comprobar el dato completo
sha256sum a912.txt
# esperado: 349333746c6f31d85880324c71eb654e2c3c5cc7726511f0f6951f65c12b907b

# 3. cross-check contra la frontera publicada (b-file oficial OEIS, n=1..10000)
curl -o b071626.txt https://oeis.org/A071626/b071626.txt
head -10000 a912.txt | diff - b071626.txt
# sin salida = match exacto (10000/10000)

# 4. auto-verificación del algoritmo (incremental vs fórmula directa de Legendre)
python3 solver912.py --verify 20000
# esperado: "verify n=2..20000: OK (0 mismatch)"
```

## Tabla de cross-checks (corrida original 2026-12-28)

| Comprobación | Resultado |
|---|---|
| a(n), n≤10^4 vs b-file oficial `b071626.txt` (D. A. Corneth) | **10000/10000 match exacto** |
| incremental vs Legendre directo, n=2..20000 | **0 mismatches** |
| re-run fresco N=2×10^5 vs prefijo del run completo | **byte-identical** (determinismo) |
| líneas / anclas | 10^8 líneas; a(10^4)=87, a(10^6)=723, a(10^7)=2087, a(10^8)=6169; max 6182 @ n=99,746,260 |
| runtime | 642 s (criba 31.7 s + loop 610.5 s), 1 core, ~400 MB RAM |

Transcript completo en `logs/run_20261228.log`.

## Notas

- El run original usó checkpoint/resume del carril deep (checkpoint cada 10^5 pasos);
  el fichero `ckpt.json` final marca `complete: true`, `done_upto: 100000000`.
- La regeneración es determinista: mismo input → mismo SHA-256 (comprobado con el
  re-run del paso 4 de la sección de verificación).
- Referencias del problema: Erdős Problem #912 (erdosproblems.com/912), OEIS A071626,
  write-up del sitio 2026-11-10 (`/day/912-why-the-ratio-is-2-56-not-2-50`),
  submission 7yvftt (thealex9817, PARTIAL). Nuestra contribución es sólo el dato
  finito completo n≤10^8; no se reclama ninguna cota asintótica nueva.