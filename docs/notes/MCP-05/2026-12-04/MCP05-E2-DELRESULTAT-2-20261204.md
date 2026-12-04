# E2 — DOF-metodikk på B1b i χ-basis · v2 (funn 3 trukket)

**Dato:** 2026-12-04 · **Kort:** `t_757d8b53` · **Eier:** Morten
**Versjon:** 2 · **Erstatter** delresultat 1 (`7c968845…`)
**Status:** funn 3 i v1 er **trukket**. Funn 1 og 2 står, med skjerpet avgrensning.

---

## 1. Hva reviewen fant, og hvorfor den hadde rett

V1 §4 sammenlignet to fortegnsgrener, men brukte **samme `χ`-definisjon på begge**:

| V1s rad | Hva den gjorde | Feil |
|---|---|---|
| Gren A | `κ_J J = γ∇S − ∇λ` med `χ₋ = λ − γS` | korrekt |
| Gren B | `κ_J J = γ∇S + ∇λ` med **samme** `χ₋ = λ − γS` | **feil** — gren B krever `χ₊ = λ + γS` |

Med `χ₋` på gren B blir uttrykket `γS + λ = χ₋ + 2γS`, og jeg rapporterte det som at «diagonaliseringen er kosmetisk». **Det var en artefakt av å kombinere en redusert virkning fra én konvensjon med en feltligning fra den andre.**

Det er samme feilklasse som rammeblandingen i P0b og `dS/dρ` vs `dS/dt` i P0c: to representasjoner som deler et symbol, behandlet som samme objekt. Spørsmålsidentitet-kontrollen som nettopp ble lagt inn i `efc-review-lens` 1.3.0 §3 ville fanget det — konvensjonen må skrives ned **per gren**, ikke én gang for begge.

---

## 2. Begge grener, korrekt utledet

### Gren A — multiplikatorledd `+λ(∇·J − Σ)`

```
κ_J J_μ = γ∇_μS − ∇_μλ        χ₋ ≡ λ − γS
J_μ = −(1/κ_J)∇_μχ₋
□χ₋ = −κ_J Σ
```

### Gren B — multiplikatorledd `−λ(∇·J − Σ)`

```
κ_J J_μ = γ∇_μS + ∇_μλ        χ₊ ≡ λ + γS
J_μ = +(1/κ_J)∇_μχ₊
□χ₊ = +κ_J Σ
```

### Transformasjonen

```
λ_B = −λ_A   ⇒   χ₊ = λ_B + γS = −λ_A + γS = −(λ_A − γS) = −χ₋
```

Verifisert symbolsk. Invertibel feltomdefinisjon.

### De reduserte virkningene er identiske under relabelleringen

```
L_red,A = −(κ_S/2)(∂S)² + (∇χ₋)²/(2κ_J) − (χ₋ + γS)Σ − V
L_red,B = −(κ_S/2)(∂S)² + (∇χ₊)²/(2κ_J) + (χ₊ − γS)Σ − V
```

Med `χ₊ = −χ₋` og `λ_B = −λ_A` er `L_red,B − L_red,A = 0`. **Verifisert symbolsk.**

| Egenskap | Gren A | Gren B |
|---|---|---|
| Multiplikatorfortegn | `+` | `−` |
| Diagonaliserende felt | `χ₋ = λ − γS` | `χ₊ = λ + γS` |
| Kinetisk matrise | diagonal | diagonal |
| Divergensligning | `□χ₋ = −κ_J Σ` | `□χ₊ = +κ_J Σ` |
| Kinetisk rang | 2 | 2 |
| Kinetisk signatur | samme | samme |

**Konklusjon: fortegnskonvensjonen gir ikke to forskjellige fysiske strukturer. Den gir to navn på samme struktur.**

---

## 3. Hva som står etter rettelsen

### Funn 1 — ingen primærkonstraints i χ-basis (isolert skalar sektor)

```
L_kin = +½κ_S Ṡ² − (1/2κ_J)χ̇²        π_S = κ_S Ṡ ,   π_χ = −χ̇/κ_J
```

Begge inverterbare for `κ_S ≠ 0`, `κ_J ≠ 0`.

**Skjerpet formulering:** dette gjelder **kun den isolerte skalare sektoren** under de angitte premissene. «To propagende modi» skal ikke leses som en fysisk DOF-telling — metrikken er ikke inkludert, og ingen Dirac-reduksjon er utført.

### Funn 2 — Hamiltonianen gir samme gren som tregheten

```
H_kin = π_S²/(2κ_S) − (κ_J/2)π_χ²
```

Bundet nedenfra i momenta **bare** for `κ_S > 0, κ_J < 0`. Samme gren som P0b fant fra `det G`, men ad en uavhengig vei.

**Bundet i momenta er ikke stabilitet.** Potensial, kildeledd og den koblede analysen er ikke undersøkt.

### Funn 3 — trukket

Ingen forskjell i DOF-struktur mellom fortegnsgrenene. Det som står er at begge kan diagonaliseres, og at de er samme struktur under `λ → −λ`.

---

## 4. Hva dette betyr for A5

`λ → −λ` er fortsatt et spørsmål om **forfatterintensjon** — hvilken av de to trykte formene som er ment. Men det er **ikke** en blokkering av den betingede matematiske analysen: begge grener kan utledes fullt ut, og de er ekvivalente under relabelleringen.

Det som fortsatt er en reell sak, er at de **trykte** ligningene ikke er konsistente med virkningen i begge grener samtidig (B1b Eq. 5 og 6; B1a Eq. 8 og 10). Det er en kildesak, ikke en DOF-sak.

---

## 5. Skillet som må stå i resten av E2

| Objekt | Hva det er | Reduserer det faserommet? |
|---|---|---|
| `□χ = ∓κ_J Σ` | andreordens feltligning | **nei** — ikke av seg selv |
| primærkonstraint | fra `π`-relasjon som ikke løser for hastighet | ja, hvis den finnes — **ingen funnet** |
| sekundærkonstraint | tidsderivert av primær | ikke undersøkt |
| dynamisk evolusjonsligning | bestemmer akselerasjon | nei |

**E2 har ikke funnet noen primærkonstraint, og har ikke utført noen DOF-telling.** Det som er vist, er at fraværet av primærkonstraints i den isolerte sektoren ikke skyldes fortegnsvalget.

---

## 6. Gjenstår

| Del | Status |
|---|---|
| Kanonisk struktur, begge grener | **gjort** |
| Primærkonstraints (isolert skalar) | **gjort** — ingen |
| Hamilton i momenta | **gjort** |
| Ekvivalens mellom grenene | **gjort** — identiske under relabellering |
| Sekundære/tertiære constraints | ikke startet |
| Full Dirac med metrikk | ikke startet — krever `S_m` |
| Fysisk DOF-telling | **ikke avgjort** |

---

## 7. Avgrensning

Ingen DOF-telling konkludert. Ingen stabilitetsdom. Ingen `Σ`-form antatt. Ingen `J = s·u^μ` antatt. Ingen konklusjon om B1a. Ikke reviewet — uavhengig kontroll er bestilt.
