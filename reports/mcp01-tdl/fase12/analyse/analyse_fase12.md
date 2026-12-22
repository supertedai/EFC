# TDL fase 1.2 — analyse etter PREREG_fase12 (låst, sha256 `db21ee71f8342b39bcfaf78faf9ee53cd73e4bcde55e491a43b17d888f128578`)

Primærmål: `coexact_euclidean` (euklidsk indreprodukt). Det metriske indreproduktet rapporteres udømt (PREREG §2). Status: DERIVED.

## 1. Prediksjoner

**Falsifiserte**

| Q | Prediksjon | Utfall | Per arm |
|---|---|---|---|
| Q1 | Centred, begge operatorer: ikke KONSTANT | **falsifisert** | centred edge: falsifisert (KONSTANT); centred face: ikke testet (UAVKLART med 2σ_c/f = 2.928 ≥ 0.25 (§4.2-vakten)) |

**Øvrige**

| Q | Prediksjon | Utfall | Per arm |
|---|---|---|---|
| Q2 | Dipole, begge operatorer: ikke NULL-FORENLIG | **ikke lest (kontrollen feilet, §4.1)** | dipole edge: ikke lest (kontrollen feilet, §4.1) (KONSTANT; en centred-arm er KONSTANT); dipole face: ikke lest (kontrollen feilet, §4.1) (KONSTANT; en centred-arm er KONSTANT) |
| Q3 | Ingen arm trenger DROPP-21 eller får MODELLBRUDD (forutsetning) | **bekreftet** | centred edge: bekreftet (KONSTANT fra fem); centred face: bekreftet (UAVKLART fra fem); dipole edge: bekreftet (KONSTANT fra fem); dipole face: bekreftet (KONSTANT fra fem) |


## 2. Støygulvet ε per arm (§3.2) og styrkecelle (§3.5)

Styrkecellen er minste tabellerte ε ≥ målt ε og største tabellerte p ≤ p̂. Den rapporteres, den inngår ikke i dommen.

| Arm | ε | ε_tol, ε_R ved N=21 | ved N=31 | Celle | c/f for 80 % styrke | falsk KONSTANT / NULL-FORENLIG ved c=0 |
|---|---|---|---|---|---|---|
| centred edge | 0.1503 | 0.0002427, 0.1503 | 0.0002386, 0.01721 | utenfor tabellen (ε = 0.15, p̂ = 5.99) | — | — / — |
| centred face | 0.1515 | 0.0002423, 0.07777 | 0.0002397, 0.1515 | utenfor tabellen (ε = 0.151, p̂ = 1.15) | — | — / — |
| dipole edge | 0.07446 | 0.0001745, 0.07446 | 0.0001652, 0.01467 | utenfor tabellen (ε = 0.0745, p̂ = 3.12) | — | — / — |
| dipole face | 0.03377 | 0.0002256, 0.03377 | 0.0002632, 0.02852 | utenfor tabellen (ε = 0.0338, p̂ = 4.35) | — | — / — |

## 3. Dom per arm (§3.3)

| Arm | Dom | Tilpasning | ĉ | σ_c | p̂ | χ² | c_max (uklippet) | c_max/f | 2σ_c/f | NEGATIV GRENSE | Årsak per tilpasning |
|---|---|---|---|---|---|---|---|---|---|---|---|
| centred edge | **KONSTANT** | fem | 0.004133 | 0.0004262 | 5.987 | 0.101 | 0.004986 | 1.214 | 0.208 | nei | {'fem': 'ok', 'dropp21': 'ikke regnet'} |
| centred face | **UAVKLART** | fem | -7.192e-08 | 5.584e-05 | 1.145 | 0.049 | 0.0001116 | 2.926 | 2.928 | nei | {'fem': 'ok', 'dropp21': 'ikke regnet'} |
| dipole edge | **KONSTANT** | fem | 0.01202 | 0.001077 | 3.115 | 0.030 | 0.01417 | 1.161 | 0.176 | nei | {'fem': 'ok', 'dropp21': 'ikke regnet'} |
| dipole face | **KONSTANT** | fem | 0.005017 | 0.0001419 | 4.354 | 0.011 | 0.005301 | 1.056 | 0.057 | nei | {'fem': 'ok', 'dropp21': 'ikke regnet'} |

f (euklidsk) per N, med kilde:

| Arm | N=21 | N=31 | N=41 | N=51 | N=61 |
|---|---|---|---|---|---|
| centred edge | 0.005084 | 0.004179 | 0.004323 | 0.004046 | 0.004106 |
| centred face | 0.0001324 | 8.359e-05 | 6.099e-05 | 4.525e-05 | 3.815e-05 |
| dipole edge | 0.01469 | 0.01282 | 0.01228 | 0.01208 | 0.01221 |
| dipole face | 0.005338 | 0.005068 | 0.005046 | 0.005012 | 0.005022 |

## 4. Mønsteret (§4.1)

Kontroll (centred): **FEILET**.

En centred-arm er KONSTANT. Begge hypotesene sier c = 0 der, så instrumentet eller premisset er galt, og dipole-dommene leses ikke som funn (§4.1).


## 5. Rader uten vanlig dom

Ingen.

**Avvik fra PREREG (regler den ikke fastsatte):**

Ingen.

## 6. Boks-rekka (beskrivende, ingen dom, §3.6)

| Arm | N=21 | N=31 | N=41 | N=51 | N=61 |
|---|---|---|---|---|---|
| centred edge | — | — | — | — | 0.0001841 |
| centred face | — | — | — | — | 0.0009689 |
| dipole edge | — | — | — | — | — |
| dipole face | — | — | — | 0.001957 | 0.001686 |

Kilder for hver rad står i JSON-fila (`kilder`, `eps_detalj.kilder`, `boks_kilder`).
Analyseskript sha256 `221f3fae747591274976aa5f880cdb2001fdb52f8485fc4d321d345df290a44c`, pool_fluks12.py sha256 `acb46b04e921cefcdc8a6b8f5c8192314283383172405c0b40dc3b411218bb26`.
