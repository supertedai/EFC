# MCP-06 · `t_0009520b` — konfliktavklaring (klasse E, D1 = A)

Pakke for kort `t_0009520b`: avklarer og dokumenterer konflikten mellom den forseglede
klasse-E-modellens prediksjon under D1 = A og JWST-overskuddet — **uten** Δχ², uten
parameterjustering, uten endring i v4/P2/DOI/atlas.

**Les først:** [`REPORT.md`](REPORT.md) (§0 konklusjon, §8 leveranseporten, §9 funn).
Målelås: [`PREREG.md`](PREREG.md).

| Fil | Innhold |
|---|---|
| `REPORT.md` | hoveddokument (P1–P5, premissregister, sekspunktsport, F1–F10) |
| `PREREG.md` | metode og målelås |
| `pins.json` | 51 pinner: kilde, sti, sha256, linje, ordrett sitat (51/51 treff) |
| `build_pins.py` | bygger og verifiserer `pins.json` |
| `results.json` | K1–K3 målte verdier |
| `n4_measure.py`, `run.log` | kjøringen som gir `results.json` |
| `check_bug_numbers.py` | K1s første lesekontroll (kjørt før PREREG; sti i filen er kjøremiljøets) |
| `table_A_B_108.csv` | N2s 108-raders A/B-tabell (inngangsdata; sha `e7a45c5b…e450`) |
| `checks.log`, `SHA256SUMS` | sjekklogg og filhasher |

**Reproduser:**

```bash
cd docs/notes/MCP-06/2026-12-19
/opt/venvs/t_eccc25ef/bin/python n4_measure.py > run.log   # K1–K3
python3 build_pins.py                                       # 51/51 pinner
```

Pinner (sha256): v4-PDF `c3eba185…8fe01`, v4-kode `f4f30417…b3f53`,
Magnusson 2026-PDF `bf884e64…88351`, Shuntov+2025 arXiv:2410.08290v1 `32c990d4…a13f9`,
COSMOS2025 arXiv:2506.03243v1 `6415895b…5cc06`.

Status: `INCOMPLETE` for prediksjonssiden, lukkingstype `betinget`; `PASS` er reviewerens ord.
