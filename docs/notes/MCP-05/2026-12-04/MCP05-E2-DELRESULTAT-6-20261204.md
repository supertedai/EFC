# E2 · Delresultat 6 — to påstander trukket, ett funn skjerpet: B1b blander fortegnsgrenene

**Dato:** 2026-12-04 · **Kilde:** `30421807`
**Erstatter:** delresultat 5 (`b1f44f19…`) — som er lukket som delvis overreach
**Review:** `deleg_d6661e16` (adversarisk, pinnet `bbe78fc0`, SHA bekreftet)
**Status:** foreløpig

---

## 0. Hva reviewen gjorde med mine egne påstander

| Påstand | Dom | Hva som skjedde |
|---|---|---|
| Claim 1 — `Σ`s avhengigheter er uspesifisert | **STANDS** | må snevres inn |
| Claim 2 — Eq. (7) er ikke uavhengig av Eq. (6) | **OVERREACHES** | trukket |
| Claim 3 — §5 dropper Eq. (6), gir falsk frihetsgrad | **OVERREACHES** | trukket |
| Sidekontroll — algebraen med `+3γ/(2κ_J)` | **STANDS** | koeffisienten bekreftet uavhengig |
| Sidekontroll — `κ`-dimensjoner | **STANDS som tvetydighet** | riktig merket |

**Dette er tredje gang i denne økta at en påstand av meg om at en kilde er inkonsistent viser seg å være for sterk.** P0c rapport 1 (faktor `ρ`), og nå Claim 2 og 3. Det er ikke tilfeldig — det er et mønster i hvordan jeg leser kilder, og det er verdt å navngi:

> Jeg ser en strukturell likhet, formulerer den som en motsetning, og hopper over trinnet der jeg spør om det finnes en lesning som gjør kilden konsistent.

Reviewen fant den lesningen to ganger på rad.

---

## 1. Claim 2 trukket — «ikke uavhengig» var feil ord

**Det jeg skrev:** Eq. (7) er divergensen av Eq. (6), altså ikke en uavhengig constraint.

**Hva som er riktig:** Eq. (7) er en **egen Euler–Lagrange-ligning** fra variasjon av `λ`. At den kan skrives som divergensen av Eq. (6) gjør den ikke redundant — sammen med Eq. (6) gir den en ligning som **begrenser `λ`**.

**Det som står:** `J` er et hjelpefelt uten egen kinetisk term, og det er derfor algebraisk eliminert. Det er forsvarlig og var poenget. Formuleringen «Eq. (7) er ikke uavhengig» var for sterk og er trukket.

Merk at dette ikke svekker E2s hovedresultat: at `J` er eliminert er nettopp det som gir to frihetsgrader i `S` og `λ`. Det var *ordbruken* som var feil, ikke regnestykket.

---

## 2. Claim 3 trukket — «falsk frihetsgrad» var overreach

**Det jeg skrev:** §5 dropper Eq. (6) og innfører en spuriøs frihetsgrad; tre mot to er ikke riktig.

**Hva som er riktig:** Eq. (12)–(13) kan leses som **stress-tensorens generelle FRW-projeksjon før Eq. (6) er brukt**. At `J⁰` står usubstituert, viser ikke at det er ment som en fri dynamisk grad av frihet. Eq. (6) står allerede i papirets feltligninger; §5 gjenopptar eller anvender den ikke eksplisitt, men teksten viser heller ikke at den forkastes.

**Det som står, svekket:**

> Bakgrunnsfremstillingen viser ikke en fullt redusert løsning.

Det er alt som er etablert. **DOF-tellingen «tre mot to» er ikke etablert.**

Algebraen står (koeffisienten `+3γ/(2κ_J)` er bekreftet uavhengig), men den viser bare at *de trykte uttrykkene ikke er de reduserte*. Den viser ikke at kilden **mener** dem som ureducerte frie variable. Det er forskjellen mellom «ikke vist redusert» og «feil».

---

## 3. Claim 1 står — men snevrere

`Σ` forekommer tre ganger: §2 (linje 43), Eq. (1), Eq. (7). Papiret omtaler «entropy production» også i prosa, men gir **ingen konstitutiv form** `Σ(felt, derivater)`.

Eq. (7) fastsetter identiteten `∇·J = Σ`, men spesifiserer ikke i seg selv hvordan `Σ` behandles som kilde i virkningen.

**Presis formulering:** «Eventuell hastighetsavhengighet i `Σ` er ikke spesifisert i `30421807`.» Ikke: «`Σ` er hastighetsuavhengig».

Konsekvensen for E2 står: resultatet «ingen primærkonstraints» er **betinget**, og betingelsen kan ikke avgjøres fra B1b.

---

## 4. Det nye funnet — og det er sterkere enn alt jeg skrev selv

Reviewen fant en **separat, algebraisk kontrollerbar inkonsistens**, og lokaliserte den presist. Jeg har verifisert den selv med sympy.

### Variasjon av `J_μ` i den trykte virkningen

Med `+λ(∇_μJ^μ − Σ)` gir Euler–Lagrange (etter partiell integrasjon av `λ∇·J`):

```
−κ_JJ_μ + γ∇_μS − ∇_μλ = 0
⇒  κ_JJ_μ = γ∇_μS − ∇_μλ
```

### Men papirets Eq. (6) sier

```
κ_JJ_μ = γ∇_μS + ∇_μλ
```

**Motsatt fortegn på `∇_μλ`.** Verifisert symbolsk for begge multiplierfortegn:

| Multiplikatorledd | Variasjonen gir |
|---|---|
| `+λ(∇·J − Σ)` — **Eq. (1) som trykt** | `κ_JJ_μ = γ∇S − ∇λ` |
| `−λ(∇·J − Σ)` — motsatt gren | `κ_JJ_μ = γ∇S + ∇λ` |

### Og dette er nøyaktig E2s gren A og gren B

```
Eq. (1) som trykt  = GREN A   (χ₋ = λ − γS,  □χ₋ = −κ_JΣ)
Eq. (6) som trykt  = GREN B   (χ₊ = λ + γS,  □χ₊ = +κ_JΣ)
```

**Eq. (1) og Eq. (6) i samme papir kommer fra motsatte fortegnsgrener.**

### Hvorfor dette er det sterkeste resultatet i E2-linjen

En abstrakt analyse — gjennomført uten å lete etter en defekt — predikerte en bestemt feilklasse: at en multiplikatorfortegnskonvensjon kan blandes mellom to ligninger i samme system. Deretter ble **nettopp den feilen funnet i primærkilden**, med en presis lokalisering (`Eq. (1)` mot `Eq. (6)` i `30421807`).

E2 viste også at grenene er **ekvivalente** under `λ_B = −λ_A`, med `χ₊ = −χ₋` og identisk redusert virkning. Det betyr:

> Dette er en **konvensjonsmismatch, ikke en fysisk forskjell** — men det er en reell intern uoverensstemmelse, og den er algebraisk avgjort, ikke en tolkning.

### Hva det gjør med A5

A5 var formulert som et spørsmål om «`λ`-konvensjonen». Det er nå skjerpet: spørsmålet er ikke om konvensjonen er tvetydig, men **hvilken av de to konvensjonene Eq. (1) og Eq. (6) skal følge** — de kan ikke begge stå som trykt.

**A5 er ikke lenger et åpent tolkningsspørsmål. Det er en lokalisert, målt motsetning.**

---

## 5. Dimensjoner — tvetydighet, ikke feil

Reviewen bekrefter min egen merking: med `[S] = 0` følger `[κ_S] = 2`, men «naturlige enheter» alene gjør ikke massedimensjoner dimensjonsløse. En implisitt Planck-skala kan forklare formuleringen. **Kilden oppgir ikke hvilken konvensjon som menes.** Det står som tvetydighet (A12).

---

## 6. Oppdatert status for E2

| Element | Status |
|---|---|
| `Σ`s avhengigheter | **uspesifisert i kilden** — målt, Claim 1 står |
| `J` dynamisk? | nei — hjelpefelt, algebraisk eliminert |
| Eq. (7) «ikke uavhengig» | **trukket** — den er en egen E–L-ligning som begrenser `λ` |
| §5 «falsk frihetsgrad» | **trukket** — kun «ikke vist redusert» |
| §5-algebraen | står, koeffisient `+3γ/(2κ_J)` bekreftet |
| **Eq. (1) vs Eq. (6) fortegn** | **NY: gren A mot gren B i samme papir — målt, verifisert** |
| κ-dimensjoner | tvetydighet (A12) |

**E2s hovedresultat står uendret:** ingen primærkonstraint i den isolerte, regulære skalare sektoren, og ingen sekundær/tertiær kan oppstå uten en primær. Fortsatt betinget av `Σ`s avhengigheter.

**Ingen DOF-telling er konkludert. Ingen fysisk stabilitetsdom.**

---

## 7. Kildespørsmål, oppdatert

| # | Spørsmål | Status |
|---|---|---|
| **A5** | `λ`-konvensjonen | **skjerpet: Eq. (1) og Eq. (6) følger motsatte grener; hvilken gjelder?** |
| A10 | `J⁰` i §5 uavhengig eller `−(γṠ+λ̇)/κ_J`? | åpent, men **ikke** en påvist feil |
| A11 | Eq. (12)–(13) som trykt eller redusert? | åpent |
| A12 | «dimensionless in natural units» — tallverdi eller Planck-enheter? | åpent |

Ingen besvart. Ingen forfatterintensjon konstruert.

---

## 8. Dekning

| Akse | Status |
|---|---|
| ONT | delvis vurdert — `Σ`s og `J`s roller |
| MAT | **vurdert** — Eq. (1)/Eq. (6) verifisert symbolsk |
| REG | delvis vurdert — §5-bakgrunnen |
| EMP | ikke vurdert |
