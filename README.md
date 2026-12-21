# erdos-problems

Checkable evidence for Erdős problems, prepared for submissions to
https://erdosproblemaday.com. Each problem folder contains the result, an explicit
certificate, and a from-scratch verifier (Python standard library only).

## Problems

### `712-turan/` — Turán-type problem for K₄³-free 3-graphs (Erdős #712)

**ex₃(10, K₄³) = 75** — computed and certified. The value was conjectured (OEIS
A140462, Frohmader); the optimality proof is new here.

- `WRITEUP.md` — the full write-up (statement, method, checks, AI disclosure).
- `certificate_n10.json` — the certificate: 75 triples + ILP dual bound.
- `verify_certificate.py` — from-scratch checker:
  `python3 verify_certificate.py certificate_n10.json` → PASS.

Search/solver code is intentionally not published here; the write-up specifies the
model completely and the exact run is available on request.

## License

MIT (see `LICENSE`). Certificates are explicit mathematical objects.