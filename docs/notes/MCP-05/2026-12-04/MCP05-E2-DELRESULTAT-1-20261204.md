# E2 — DOF-metodikk på B1b i χ-basis · Delresultat 1

**Dato:** 2026-12-04 · **Kort:** `t_757d8b53` · **Eier:** Morten
**Status:** delresultat, ikke fullført. Tre funn, hvorav ett nytt.
**Kilde:** B1b, DOI `30421807`, Eq. (1)–(7) · repo `bbe78fc0a`

---

## 1. Utgangspunkt

```
L_red = −(κ_S/2)(∂S)² + (γ∇S − ∇λ)²/(2κ_J) − λΣ
```

Med `χ = λ − γS` (invertibel for konstant `γ`):

```
L_red = −(κ_S/2)(∂S)² + (1/2κ_J)(∂χ)² − (χ + γS)Σ
```

Konvensjon `L = −½G(∂q)²`, signatur `(−+++)`.

---

## 2. Funn 1 — ingen primærkonstraints i χ-basis

Med `(∂S)² = −Ṡ² + (∇S)²`:

```
L_kin = +½κ_S Ṡ² − ½κ_S(∇S)² − (1/2κ_J)χ̇² + (1/2κ_J)(∇χ)²

π_S = κ_S Ṡ        π_χ = −χ̇/κ_J
```

Begge er inverterbare for `κ_S ≠ 0`, `κ_J ≠ 0`. **Ingen primærkonstraints i den isolerte skalare sektoren** — to propagende modi.

## 3. Funn 2 — Hamiltonianen gir samme gren som tregheten, ad en uavhengig vei

```
H_kin = π_S²/(2κ_S) − (κ_J/2)π_χ²
```

| `κ_S` | `κ_J` | π_S²-koeff | π_χ²-koeff | H |
|---|---|---|---|---|
| `+1` | `−1` | `+½` | `+½` | **bundet nedenfra** |
| `+1` | `+1` | `+½` | `−½` | ikke bundet |
| `−1` | `+1` | `−½` | `−½` | ikke bundet |
| `−1` | `−1` | `−½` | `+½` | ikke bundet |

**Bare `κ_S > 0, κ_J < 0` gir en Hamilton-funksjon bundet nedenfra i momenta.** Det er samme gren som P0b fant fra kinetisk treghet — men nå utledet fra Hamiltonianen, ikke fra `det G`. To uavhengige veier til samme svar.

**Merk:** bundet i momenta er ikke det samme som stabil. Potensialet og kildeleddet er ikke analysert.

---

## 4. Funn 3 — nytt: χ diagonaliserer kinetikken, men bare én fortegnskonvensjon lar den også forenkle constrainten

Dette er det viktigste i delresultatet, og det binder P0bs fortegnsspørsmål til DOF-strukturen.

Constrainten kommer fra variasjon med hensyn på `λ`: `∇·J = Σ`. Med `κ_J J_μ` satt inn:

| Kilde | `κ_J J_μ` | `J ∝ ∇(…)` | Med `χ = λ − γS` |
|---|---|---|---|
| **Variasjon av Eq. (1)** | `γ∇_μS − ∇_μλ` | `∇(γS − λ) = −∇χ` | **`□χ = −κ_J Σ`** — ren `χ` |
| **Trykt Eq. (6)** | `γ∇_μS + ∇_μλ` | `∇(γS + λ)` | **`□(χ + 2γS) = κ_J Σ`** — ikke ren `χ` |

**Konsekvens:** bare i det første tilfellet er den variabelen som diagonaliserer den kinetiske blokken også den som står i constrainten.

I det andre tilfellet er diagonaliseringen **kosmetisk for constraint-analysen**: kinetikken blir diagonal, men constrainten inneholder `χ + 2γS`, så en Dirac-analyse må bruke `(S, χ)` med en koblet constraint. Det er en annen struktur, ikke en omskriving.

**Verifisert symbolsk** (`sympy`, eksakt).

### Hvorfor dette betyr noe

P0b konkluderte med at `λ → −λ` er en *kandidat*-konvensjon som reparerer de trykte λ-leddene. Her viser det seg at valget ikke bare er redaksjonelt: **det avgjør om χ-basisen er nyttig.** Den videre DOF-analysen har derfor to grener, og hvilken som gjelder er nettopp spørsmål A5 i forfatteravklaringen.

**Dette er ikke en konklusjon om hvilken gren som er riktig.** Det er en måling av at de to grenene har ulik matematisk struktur.

---

## 5. Hva som gjenstår i E2

| Del | Status |
|---|---|
| Kanonisk struktur i χ-basis | **gjort** |
| Primærkonstraints (isolert skalar) | **gjort** — ingen |
| Hamilton i momenta | **gjort** |
| Constraint-struktur per fortegnsgren | **gjort** (§4) |
| Full Dirac med metrikk | ikke startet — krever `S_m` for den koblede analysen |
| Sekundære/tertiære constraints | ikke startet |
| Fysisk DOF-telling | **ikke avgjort** |

**Ingen DOF-telling er konkludert.** Det som er vist er at den isolerte skalare sektoren ikke gir primærkonstraints, og at constraint-strukturen avhenger av fortegnsgrenen.

---

## 6. Avgrensning

Ingen fysisk stabilitetsdom. Ingen `Σ`-form antatt. Ingen `J = s·u^μ` antatt. Ingen konklusjon om B1a. Ingen endring av primærkilder eller DOI. Ikke reviewet.
