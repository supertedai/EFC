# E2 — DOF-metodikk på B1b i χ-basis · v4 (funn 3 trukket; constraint-kjeden avklart)

**Dato:** 2026-12-04 · **Kort:** `t_757d8b53` · **Eier:** Morten
**Versjon:** 4 · **Erstatter** v1 (`7c968845…`), v2 (`8cfd3c4d…`) og v3 (`2d37ac4b…`)
**Eierkorreksjon 2026-12-04:** sekundære/tertiære constraints kan ikke oppstå uten en primærkonstraint — §6.1
**Kontroll:** `deleg_4ae9239f` — punkt 1–4 OK, to presiseringer (5 og 6) ført inn her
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

**Betingelsen som må stå:** resultatet «ingen primærkonstraints» forutsetter at `Σ` er **forskutt eller hastighetsuavhengig** — den må ikke bidra med tidsderiverte av de kanoniske skalarfeltene. Er `Σ` avhengig av `Ṡ` eller `χ̇`, blir `π`-relasjonene ikke inverterbare, og da er fraværet av primærkonstraints ikke etablert. Siden ingen `Σ`-form er antatt, er resultatet **betinget av denne egenskapen**, ikke ubetinget.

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
| sekundærkonstraint | oppstår når bevaring av en primærkonstraint under den totale Hamiltonianen gir en **ny, uavhengig betingelse i faserommet** | ikke undersøkt |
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
| Sekundære/tertiære constraints | **ikke aktuelt i denne sektoren** — se §6.1 |
| Full Dirac med metrikk | ikke startet — krever `S_m` |
| Fysisk DOF-telling | **ikke avgjort** |

---

## 6.1 Hvorfor «sekundære og tertiære constraints» ikke er neste steg

Eieren påpekte en feil i min plan, og den er reell.

Dirac-kjeden starter med en **primærkonstraint**. Finnes den ikke, finnes det ingenting å bevare under den totale Hamiltonianen, og da genereres ingen sekundærkonstraint — og følgelig ingen tertiær.

```
Hastighets-Hessian inverterbar
        ⇒ ingen π-relasjon som ikke løser for hastighet
        ⇒ ingen primærkonstraint
        ⇒ ingen sekundær eller tertiær constraint kan oppstå fra denne sektoren
```

**Det er ikke et hull i analysen. Det er resultatet.**

Å «lete etter sekundære constraints» i en sektor uten primærkonstraints ville produsert en kjede uten startpunkt — og enhver «constraint» funnet på den måten ville vært en feil.

### Hva som faktisk kan endre bildet

Bare to ting:

| Endring | Virkning |
|---|---|
| Hessianen blir **singulær** | ny primærkonstraint kan oppstå, og kjeden blir aktuell |
| Sektoren kobles til **metrikken** | primærkonstraints kan oppstå i den koblede teorien, ikke i den isolerte |

**Hastighetsavhengig `Σ` er ikke det samme som singulær Hessian.** Det gjør den eksisterende demonstrasjonen *utilstrekkelig* — fordi `π`-relasjonene da må regnes på nytt med `Σ(Ṡ, χ̇)` — men det følger ikke at Hessianen blir singulær. De to konklusjonene skal ikke slås sammen, og jeg gjorde det nesten ved å skrive «sekundære constraints» som neste steg.

### Derfor er neste steg noe annet

1. **Undersøk om B1b selv fastsetter `Σ`s felt- og derivatavhengigheter.** Gjør den det, er spørsmålet avgjort av kilden; gjør den det ikke, forblir resultatet betinget.
2. **Skill den isolerte skalare sektoren fra den fulle gravitasjonskoblede teorien.** Primærkonstraints kan oppstå i den koblede teorien selv om den isolerte sektoren er regulær. Det er den koblede analysen som krever `S_m`.

---

## 7. Avgrensning

Ingen DOF-telling konkludert. Ingen stabilitetsdom. Ingen `Σ`-form antatt. Ingen `J = s·u^μ` antatt. Ingen konklusjon om B1a. Kontrollert (`deleg_4ae9239f`): rettelsen godkjent, to presiseringer ført inn. Ikke re-reviewet etter dem.
