# MCP-05 · P0b — Matematisk analyse av B1a og B1b

**Dato:** 2026-12-04 · **Kort:** `t_16b31076` · **Eier:** Morten
**Frigitt:** P0b, spesifikasjon `0c3069df…`, seksten undersøkelser
**Kilder:** `bbe78fc0a9b66538b0df1bc006ec0e21371c0ab6` · B1a DOI `31876324` · B1b DOI `30421807`
**Status:** første utkast. Ikke reviewet. Ingen ekvivalens, stabilitet eller DOF-telling er konkludert.

---

## 0. Metode og verktøy

Symbolsk algebra er kjørt i eget venv (`sympy 1.14.0`) for hvert determinant- og egenverdiresultat. Hvert tall under er reproduserbart fra uttrykkene som står her. Der analysen stopper, står det hvilket premiss som mangler — ikke en antakelse.

---

## 1. B1a — den relativistiske virkningen

```
S = ∫√−g [ ½M_Pl²F(φ)R − ½K(ρ)(∂φ)² − V(φ) − λ(□φ − Γ(ρ)) ]
F(φ) = 1 + αφ,  K(ρ) = K₀/(1 − ρ/ρ_crit)
```

### 1.1 Variasjon

| Felt | Ligning | Merknad |
|---|---|---|
| `λ` | `□φ = Γ(ρ)` | **constraint** — ikke en Hamilton-konstraint, men en pålagt feltligning |
| `φ` | `K□φ + ½M_Pl²F′(φ)R − V′(φ) − □λ = 0` | `λ`-leddet gir `−□λ` etter to delvise integrasjoner |
| `g^{μν}` | `F G_μν + (g_μν□ − ∇_μ∇_ν)F = M_Pl⁻²[ T^(φ)_μν + T^(V)_μν + T^(λ)_μν ]` | se under |

Kilden trykker `T^(λ)` eksplisitt:

> `T^(λ)_μν = ∇_μλ∇_νφ + ∇_νλ∇_μφ − g_μν∇_αλ∇^αφ + λ(∇_μ∇_νφ − g_μν□φ)`
> — B1a, Eq. (6)

### 1.2 To forbehold kilden selv setter

1. **`δK/δg^{μν}` neglisjeres.** Kilden sier at `∂K/∂ρ · δρ/δg` «enter at higher order in `δρ/ρ` and are neglected at leading order», og at «`K(ρ̄)` is treated as a known function of time» (B1a §2.1). Det er en **uttalt tilnærming**, ikke en skjult mangel — men den er ikke verifisert, og den gjør den metriske ligningen ufullstendig utenfor det lineære regimet.
2. **Ingen materievirkning er gitt.** `ρ` er en input, og det finnes ingen `S_m`. Det betyr at `T^(m)_μν` ikke kan utledes, bare antas.

---

## 2. B1b — entropi- og strømvirkningen

```
S = ∫√−g [ R/16πG − (κ_S/2)(∇S)² − V(S) − (κ_J/2)J² + γ∇S·J + λ(∇·J − Σ) ]
```

| Felt | Ligning |
|---|---|
| `g^{μν}` | Einstein-lignende, Eq. (3) |
| `S` | `κ_S□S − V′(S) + γ∇·J = 0` *(trykt; se §4)* |
| `J^μ` | `κ_J J_μ = γ∇_μS + ∇_μλ` *(trykt; se §4)* |
| `λ` | `∇·J = Σ` |

**Eliminering av `J`** (med `κ_J ≠ 0`, `Σ` uavhengig av `J`):

```
L_J^red = (γ∇S − ∇λ)²/(2κ_J) − λΣ
```

---

## 3. Den kinetiske sektoren — begge kandidater

### 3.1 B1a

`λ` går inn bare gjennom `λ□φ`. Etter delvis integrasjon: `−λ□φ → +∂λ·∂φ`. Kryssleddet er 1, og `λ`-`λ`-leddet er **null**:

`λ` går inn bare gjennom `λ□φ`, og etter delvis integrasjon er kryssleddet 1 mens `λ`-`λ`-leddet er **null**. Den generelle formen er derfor

```
G_B1a = [[ a(φ,ρ) , 1 ],
         [   1    , 0 ]]

det G_B1a = −1        (sympy, eksakt — for ALLE verdier av a)
egenverdier = ( a ± √(a² + 4) ) / 2   → én positiv, én negativ for alle reelle a
```

**Presisering:** `a` er *ikke* bare `−K(ρ)`. Det ikke-minimale `F(φ)R`-leddet gir også et kinetisk bidrag til `φ` (konformt, av typen `(3/2)M_Pl²(F′/F)²`), så `a = −K − 3M_Pl²F′²/F` i Einstein-rammen. **Den eksakte verdien av `a` er ikke nødvendig for konklusjonen**, fordi determinanten er `−1` uansett: `λ`-`λ`-leddet er null og kryssleddet er 1.

**Verifisert symbolsk.** Resultatet er **strukturelt**: ingen verdi av `K`, `α`, `F` eller `a` gjør blokken definit.

### 3.2 B1b

```
G_B1b = [[ −κ_S + γ²/κ_J , −γ/κ_J ],
         [ −γ/κ_J        ,  1/κ_J  ]]

det G_B1b = −κ_S/κ_J        (sympy, eksakt)
```

Med `χ = λ − γS` diagonaliseres blokken eksakt:

```
L_kin = −(κ_S/2)(∇S)² + (1/2κ_J)(∇χ)²
```

**Verifisert symbolsk og numerisk.**

### 3.3 Forskjellen som betyr noe

| | B1a | B1b |
|---|---|---|
| `det G` | `−1` — **uavhengig av alle parametere** | `−κ_S/κ_J` — **parameteravhengig** |
| Definit for noe parametervalg? | **nei** | **ja**: `κ_S/κ_J < 0` gir `det > 0` |
| `λ`s egen kinetiske term | **ingen** (bare kryssledd) | **ja**, etter eliminering av `J` |

**«Begge er indefinitte» ville vært en overflatisk sammenligning.** Den avgjørende forskjellen er `λ`s status: i B1a har `λ` ingen egen kinetisk term, så en indefinitt 2×2-blokk er en bokføring av kinetisk *miksing*, ikke bevis på en propagende ghost. I B1b får `λ` en egen kinetisk term etter at `J` er eliminert, og da er fortegnene reelle spørsmål.

**Det er derfor B1a ikke kan «helbredes» ved parametervalg, mens B1b kan — og det er også derfor en ghost-konklusjon for B1a må komme fra constraint-analysen, ikke fra matrisen.**

---

## 4. Kildedefekten — fortsatt betinget og fortsatt uavklart

Variasjon av B1bs Eq. (1) gir, med `Σ = Σ(S,J)` og uten feltderivater i `Σ`:

```
δS:  κ_S□S − V′(S) − γ∇·J − λ∂Σ/∂S = 0
δJ:  κ_J J_μ = γ∇_μS − ∇_μλ − λ∂Σ/∂J^μ
```

De trykte (5) og (6) har `+γ∇·J` og `+∇_μλ`. **Ingen enkelt konvensjon gjør begge konsistente** (kontrollert i P0). Med `Σ` feltavhengig er avviket *mulig å absorbere*, ikke absorbert; kilden oppgir ingen `Σ`-form.

**Dette er ikke løst i P0b, og skal ikke løses her.** Det er en sak for eieren av B1b.

---

## 5. Hva som er blokkert, og av hvilket premiss

| Undersøkelse | Status | Blokkerende premiss |
|---|---|---|
| 1 Direkte variasjon | **delvis** — B1b fullført; B1a fullført på trykt form | — |
| 2 Eliminering av hjelpefelt | **B1b: gjort** · **B1a: ikke aktuelt for `λ`** (multiplier, ikke algebraisk eliminerbar uten å bruke constraint) | — |
| 3–4 Kinetisk matrise | **gjort** for begge | — |
| 8–9 Determinant, rang, egenverdier | **gjort** for begge | — |
| 10 Principal symbol | **ikke gjort** | krever full 3+1-dekomponering |
| 11 ADM/Dirac, fysisk DOF | **ikke gjort** | **B1a: ingen materievirkning + `δK/δg` neglisjert i kilden** · **B1b: ingen form for `Σ`** |
| 12 Invertible feltomdefinisjoner mellom kandidatene | **ikke gjort** | krever at begge virkningene er på samme feltbasis; `φ` vs `S`-broen er `UNMAPPED` |
| 13 Sammenligning av kinetisk struktur | **gjort** (§3.3) | — |
| 15 Kildens fortegn | **målt**: B1b-PDF har null treff på `positive`/`> 0`/`sign` | hvilke fortegn som er fysisk tillatt kan ikke leses av kilden |
| 16 Symmetrisk behandling | **gjort** — samme trinn for begge | — |

**Blokkeringene er dokumentert, ikke fylt med antakelser.** DOF-telling og ghost-dom kan ikke avgjøres i denne runden, og det er et resultat om hva kildene tillater — ikke om kandidatene.

---

## 6. Sammenligningsmatrise

| Akse | B1a | B1b |
|---|---|---|
| Ontologisk opphav | `E_f`, `S` — `UNMAPPED` | `E_f`, `S` — `UNMAPPED` |
| Matematisk representasjon | skalar-tensor med ikke-minimal `F(φ)R`, tetthetsavhengig `K(ρ)`, multiplikator-constraint | kovariant `S`/`J`-teori med multiplikator-constraint |
| `λ`s rolle | multiplier; **ingen egen kinetisk term** | multiplier; **kinetisk term etter eliminering** |
| Kinetisk blokk | indefinitt for **alle** parametere (`det = −1`) | indefinitt avhengig av fortegn (`det = −κ_S/κ_J`) |
| Konservering | ikke identifisert i dokumentet | `∇·J = Σ ≥ 0` |
| Regime | QS-subhorisont; `ρ ≪ ρ_c` | GR-grense; svakt felt; flat FRW |
| Stabilitet | **ikke avgjort** — krever constraint-analyse | **ikke avgjort** — krever constraint-analyse |
| Frihetsgrader | **ikke avgjort** | **ikke avgjort** |
| Kjørbar | ja (`efc_background.py`) | nei for Eqs. (10)–(11) |

---

## 7. Ekvivalensnivåer

| Nivå | Status |
|---|---|
| Lokal matematisk ekvivalens | **ikke undersøkt** — feltbasisen er ikke felles (`φ` ↔ `S` er `UNMAPPED`) |
| Dynamisk ekvivalens | **ikke demonstrert** |
| Fysisk ekvivalens | **ikke demonstrert** |

---

## 8. Dekning

```text
ONT: delvis vurdert — feltroller og broer; begge broer UNMAPPED.
MAT: vurdert for kinetisk sektor (symbolsk verifisert); IKKE vurdert for principal symbol/ADM.
REG: delvis vurdert — kildenes egne regimegrenser ført; ingen nye utledet.
EMP: ikke vurdert — ingen observabel analysert, som spesifisert.
```

---

## 9. Anbefaling om videre rekkefølge

1. **Avklar B1b-kilden** (fortegn i (5)/(6), `Σ`-form) — uten den er alle B1b-resultater betingede.
2. **Få en materievirkning for B1a** — uten den kan den metriske ligningen og ADM ikke fullføres.
3. Deretter principal symbol og Dirac-analyse på begge, med MCP-03s metode.

**Ingen av disse er frigitt.**

---

## 10. Avgrensning

- Ingen ekvivalens hevdet. Ingen stabilitetsdom. Ingen DOF-telling.
- Ingen sammenligning mot ΛCDM eller B2.
- Ingen endring av primærkilder, DOI-er, Atlas-status eller forseglede prediksjoner.
- Ikke reviewet.
