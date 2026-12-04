# E2 · Delresultat 5 — B1b fastsetter ikke `Σ`s avhengigheter, og §5 innfører en falsk frihetsgrad

**Dato:** 2026-12-04 · **Kilde:** `30421807` (`EFC-Field-Equations-for-Entropy-Driven-Spacetime`)
**Erstatter:** ingen — dette er nytt og bygger på delresultat 4 (`cb711be7…`)
**Status:** foreløpig · ikke reviewet

---

## 0. Spørsmålsidentitet før sammenligning

**Spørsmålet denne undersøkelsen besvarer:** *Fastsetter B1b selv hvilke felt- og derivatavhengigheter `Σ` har?*

Det er ikke spørsmålet «hva er `Σ` fysisk», og ikke «er `Σ` = `Γ`». De to er A1/A9 og står åpne.
Det er et avgrenset, tekstuelt spørsmål med et målbart svar.

**Målt:** nei. Og det har en konsekvens for E2s betingede resultat.

---

## 1. `Σ` forekommer tre ganger i hele papiret — og aldri som funksjon

Fulltekstuttrekk av `30421807` gir **nøyaktig tre** forekomster:

| # | Sted | Formulering |
|---|---|---|
| 1 | §2, linje 43 | «The divergence `∇_μJ^μ` represents entropy production `Σ ≥ 0` consistent with the second law» |
| 2 | Eq. (1) | `λ(∇_μJ^μ − Σ)` |
| 3 | Eq. (7) | `∇_μJ^μ = Σ` |

Ingen steder står det `Σ(ρ)`, `Σ(S)`, `Σ(Ṡ)`, `Σ(J)` eller noen annen funksjonell form. `Σ` er innført som en **uspesifisert ikke-negativ kilde**, og de eneste egenskapene kilden fastsetter er:

1. `Σ ≥ 0`
2. `Σ` er divergensen av `J`
3. `Σ` er det `λ` tvinger frem

**Derfor:** E2s betingelse — at `Σ` er hastighetsuavhengig — **kan ikke avgjøres fra B1b.** Det er ikke et hull i min analyse; det er en underbestemmelse i kilden. Resultatet «ingen primærkonstraints» forblir **betinget**, og betingelsen er nå navngitt som en kildemangel snarere enn som et åpent spørsmål.

---

## 2. Eq. (7) er ikke uavhengig av Eq. (6) — `J` er ikke dynamisk

Eq. (6): `κ_JJ_μ = γ∇_μS + ∇_μλ`

Definer `χ = γS + λ`. Da er

```
J_μ = (1/κ_J)∇_μχ
```

Ta divergensen:

```
κ_J ∇·J = □χ = □(γS + λ)
```

og med Eq. (7), `∇·J = Σ`:

```
□(γS + λ) = κ_J Σ
```

**Eq. (7) er divergensen av Eq. (6).** Den er ikke en uavhengig constraint som legges til systemet — den er den kombinerte ligningen som **bestemmer `λ`**.

Konsekvens: `J_μ` har ingen egen kinetisk term i virkningen (`−(κ_J/2)J²` er algebraisk i `J`, uten deriverte). `J` er derfor **algebraisk eliminert, ikke dynamisk**. Det er samme resultat som E2 allerede etablerte, nå bekreftet direkte fra kilden.

---

## 3. NYTT: §5 behandler `J⁰` som en uavhengig variabel — det gir en falsk frihetsgrad

### Hva §5 gjør

For `S = S(t)` og `J^μ = (J⁰, 0, 0, 0)` i flat FRW skriver kilden:

```
ρ_{S,J} = (κ_S/2)Ṡ² + V(S) + (κ_J/2)(J⁰)² − (γ/2)ṠJ⁰      (12)
p_{S,J} = (κ_S/2)Ṡ² − V(S) + (κ_J/2)(J⁰)² − (γ/2)ṠJ⁰      (13)
```

Her inngår **`Ṡ` og `J⁰` som to uavhengige variable.**

### Hva feltligningene krever

Med signaturen `(−,+,+,+)` er `J_0 = −J⁰`, så Eq. (6) gir

```
J⁰ = −(γṠ + λ̇)/κ_J
```

`J⁰` er altså et **derivat**, ikke en fri variabel.

### Målt med sympy: uttrykkene er ikke like

```
Eq. (12) som trykt   : J0²κ_J/2 − J0Ṡγ/2 + Ṡ²κ_S/2 + V
Eq. (12) redusert    : Ṡ²γ²/κ_J + Ṡ²κ_S/2 + 3Ṡγλ̇/(2κ_J) + λ̇²/(2κ_J) + V

like?  False
```

Den reduserte formen har **`Ṡλ̇`-krysstermer** og er kvadratisk i `(γṠ + λ̇)/κ_J`. Det er strukturelt den samme krysstermen E2 fant i `χ`-basis.

### Hva dette betyr

**§5 utfører en bakgrunnsreduksjon som dropper Eq. (6).** Med `S` og `λ` som de eneste frie funksjonene av tid, gir feltligningene **to** frihetsgrader (begge andreordens). §5 har **tre** (`S`, `λ`, `J⁰`).

Det er en reell overbestemmelse: `J⁰` har ingen egen ligning som kunne gjøre den fri, fordi `J` ikke har kinetisk term. Den eneste ligningen for `J` er Eq. (6) — som er algebraisk og løser den ut.

**Mulige lesninger, som ikke er avgjort her:**

| Lesning | Status |
|---|---|
| §5 er en **feil** — `J⁰` skulle vært substituert | mest sannsynlig, men ikke bevist |
| §5 er en **bevisst generell ansats** der Eq. (6) pålegges etterpå | krever at det står; det gjør det ikke |
| `J` er ment å ha en egen dynamikk som papiret ikke skriver | ville kreve kinetisk term; `−(κ_J/2)J²` har ingen |

**Ingen av dem er valgt.** Spørsmålet er en kildehenvendelse (A-serie), ikke en rettelse jeg kan gjøre.

### Hvorfor dette betyr noe for E2

E2s DOF-analyse forutsetter at `J` elimineres. §5 bygger bakgrunnsligninger som om det motsatte gjelder. **De to kan ikke begge være riktige**, og det er første gang den motsetningen er målt med et konkret algebraisk uttrykk.

Det er også samme feilklasse som P0c og E2 v1: en redusert form blandet med en ligning fra en annen basis.

---

## 4. Dimensjonsbokføringen i κ-påstanden er tvetydig

Kilden sier:

> «All constants `κ_S`, `κ_J`, and `γ` are dimensionless in natural units (`c = ℏ = 1`), ensuring that the action is dimensionless.»

Men §2 sier `S(x) ∈ [0,1]`, altså `[S] = 0`. Da er

```
[d⁴x] = −4,  [(∇S)²] = +2   ⇒   ∫d⁴x (∇S)² har dimensjon −2
```

Handlingen blir dimensjonsløs bare hvis `[κ_S] = +2`.

**Motsetning under den litterale lesningen.** Den er oppløselig hvis «dimensionless in natural units» betyr «uttrykt i Planck-enheter» — en vanlig, men upresis konvensjon. **Jeg registrerer det som en tvetydighet, ikke som en feil**, fordi begge lesningene er mulige og kilden ikke skiller dem.

**Merk mønsteret:** dette er tredje sted i samme kjede med svak dimensjonsbokføring — `κ`-påstanden her, `Γ/H₀²` i koden (`efc_background.py:149–152`), og `γ₀` som «rate» i papiret. Det er en gjentakelse, ikke tre tilfeldigheter.

---

## 5. Hva dette endrer i E2

| Element | Før | Nå |
|---|---|---|
| `Σ`s avhengigheter | «betinget av at `Σ` er hastighetsuavhengig» | **underbestemt i kilden — målt; kan ikke avgjøres fra B1b** |
| `J` dynamisk? | nei (algebraisk eliminert) | bekreftet direkte fra Eq. (6) |
| §5s bakgrunnsligning | ikke undersøkt | **dropper Eq. (6); tre frihetsgrader der feltligningene gir to** |
| κ-dimensjoner | ikke undersøkt | tvetydig under litteral lesning |

**E2s hovedresultat står:** ingen primærkonstraint i den isolerte, regulære skalare sektoren, og ingen sekundær/tertiær kan oppstå uten en primær. **Men det er nå klart hvorfor det forblir betinget:** kilden sier ikke hva `Σ` er en funksjon av.

---

## 6. Nye kildespørsmål (til A-serien, ikke besvart av meg)

| # | Spørsmål |
|---|---|
| **A10** | Er `J⁰` i §5 ment som en uavhengig variabel, eller som `−(γṠ+λ̇)/κ_J`? |
| **A11** | Skal Eq. (12)–(13) leses som trykt, eller som den reduserte formen etter innsetting av Eq. (6)? |
| **A12** | Er «dimensionless in natural units» ment som ren tallverdi eller som Planck-enheter? |

Disse legges til A1–A9. **Ingen av dem er besvart, og ingen forfatterintensjon er konstruert.**

---

## 7. Dekning

| Akse | Status |
|---|---|
| ONT | delvis vurdert — `Σ`s ontologiske status er ikke avgjort |
| MAT | **vurdert** — Eq. (6)/(7)-avhengighet og §5-substitusjonen er regnet |
| REG | delvis vurdert — §5s FRW-ansats undersøkt, ikke dens gyldighetsdomene |
| EMP | ikke vurdert |

**Ingen DOF-telling er konkludert. Ingen fysisk stabilitetsdom.**
