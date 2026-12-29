# MCP-05 · P0c — Kildehenvendelse (v2): `Γ`-kjeden i DOI 31942821 og 31942800

**Dato:** 2026-12-04 · **Kort:** `t_16b31076` · **Eier:** Morten
**Mottaker:** eieren av DOI `31942821` og `31942800`
**Kilder:** `/home/morten/EFC` @ `bbe78fc0a9b66538b0df1bc006ec0e21371c0ab6`
**Status:** v2, justert etter review `deleg_1099d953`. Spørsmål, ikke konklusjon. Ingen reparasjon foreslått.

---

## 0. Hva dette er, og ikke er

Dette er en henvendelse om fire steder der trykte formler og trykte påstander i to EFC-publikasjoner ikke gir samme potens av `ρ`.

**Det er ikke en påstand om at utledningen er feil.** Hvert punkt har minst to mulige forklaringer, og i minst ett tilfelle (D) er den mest sannsynlige forklaringen at jeg har koblet faktorene feil.

Alle uttrykk er gjengitt ordrett fra kildene og verifisert på rendret side der det var tvil.

---

## 1. Objektidentitet først — dette er den viktigste forutsetningen

De to publikasjonene definerer ikke `Γ` som samme objekt:

| Kilde | Definisjon | Objekt |
|---|---|---|
| `31942821` Eq. (27) | `Γ(ρ) = dS_grid/dρ = D₀ s(n(x(ρ)))·dx/dρ` | **tetthetsderivert** |
| `31942800` Eq. (44) | «If `Γ` in the action means the time rate of entropy change» `Γ_t = dS/dt = (dS/dρ)·ρ̇` | **tidsrate** |

Overgangen er `ρ̇`. I en homogen, trykkløs bakgrunn med `ρ̇ = −3Hρ` gir den en faktor `ρ`.

**Det er derfor en sammenligning på tvers av de to papirene først må avgjøre hvilket objekt som sammenlignes.** Jeg gjorde ikke det i første runde, og det er grunnen til at denne henvendelsen er formulert som spørsmål og ikke som funn.

---

## 2. Mismatch A — `31942821` Eq. (37): formel mot påstand

### Trykt

```
Γ(ρ) = D₀/(2(ρ+ρ_crit)) · x(ρ) s(n(x(ρ)))   ∝   ρ^(3/2)/(ρ+ρ_crit)        (37)
```

verifisert på rendret side 9.

### Premisser fra samme kilde

| Premiss | Ligning |
|---|---|
| `x = √(βρ/a₀)` | Eq. (4) |
| `s(x) ≈ 1 − ln x` for `x ≪ 1` | Eq. (29)–(30) |
| `Γ` er `dS/dρ` | Eq. (27) |

### Algebra

```
x ∝ ρ^(1/2),  s ≈ 1 − ln x  (logaritmisk, ikke en potens)

⇒ Γ = D₀ x s /(2(ρ+ρ_crit)) ∝ ρ^(1/2)·s/(ρ+ρ_crit)

opp til logaritmen:  Γ ∝ ρ^(1/2)/(ρ+ρ_crit)
```

**Ikke `ρ^{3/2}/(ρ+ρ_crit)`.** Én potens i avvik, for det objektet Eq. (27) definerer.

### Mulige forklaringer

1. `Γ` i Eq. (37) er ment som tidsrate, ikke som `dS/dρ` — da er `ρ^{3/2}` riktig med `D_eff ∝ ρ/(ρ+ρ_crit)`.
2. Normaliseringen `Γ₀` inneholder en `ρ`-avhengighet som ikke er skrevet ut.
3. `D_eff` er ment multiplisert på et annet sted enn Eq. (34) viser.
4. Skrivefeil i eksponenten.

**Spørsmål:** hvilket objekt representerer Eq. (37) — `dS/dρ` eller `dS/dt`?

---

## 3. Mismatch B — `Γ₀`-normaliseringen i `31942821`

### Trykt

Eq. (35), side 8:

> «where `Γ₀ = D₀ x_c s(x_c)/(2ρ_crit)` is the value at `ρ = ρ_crit`»

og samme ligning:

```
Γ(ρ) ≈ Γ₀ · ρ/(ρ + ρ_crit)        (35)
```

### Algebra

Ved `ρ = ρ_crit` gir Eq. (35) `Γ = Γ₀/2`.

**Dette er en tilsynelatende normaliseringsmismatch i approksimasjonen.**

### Mulige forklaringer

1. «the value at `ρ_crit`» er løs prosa; `Γ₀` er en amplitude, ikke en verdi.
2. Faktoren 2 i `Γ₀`s definisjon er resten av en annen normalisering.
3. Eq. (35) mangler en faktor 2.
4. **Approksimasjonen kan ikke gjelde ved `ρ = ρ_crit`.** Kilden merker selv Eq. (35) som approksimativ og knytter den til `ρ ≲ ρ_crit`; å evaluere den på overgangen er da ikke nødvendigvis en eksakt motsigelse.

**Alternativ 4 er lagt til etter review, og den svekker punktet: B er en tilsynelatende mismatch, ikke en avgjort en.**

**Spørsmål:** er `Γ₀` en amplitude eller verdien ved `ρ_crit`?

---

## 4. Mismatch C — `31942800`: tekst mot Eq. (46)

### Trykt

Tekst, side 1:

> «What is needed: `D_eff(ρ) ∝ ρ^{1/2}` at low `ρ`, so that `D_eff · ρ^{−1/2} ∝ const`, restoring `Γ ∝ ρ/(ρ + ρ_crit)`»

Eq. (46), side 9:

```
Γ_t(ρ) = Γ₀ · √ρ/(√ρ + √ρ_crit)
```

### Algebra

| `ρ → 0` | ledende oppførsel |
|---|---|
| `ρ/(ρ+ρ_crit)` | `∝ ρ` |
| `√ρ/(√ρ+√ρ_crit)` | `∝ ρ^{1/2}` |

**Ulike funksjoner, ulik ledende potens.**

### Mulige forklaringer

1. Teksten beskriver en annen størrelse enn Eq. (46) uttrykker.
2. Eq. (46) mangler en `√ρ`-faktor.
3. `ρ/(ρ+ρ_crit)` i teksten er en kvalitativ beskrivelse av «saturerende form», ikke en eksponentpåstand.

**Spørsmål:** hvilken av de to formene er den korrigerte modustetthetens resultat?

---

## 5. Mismatch D — hvilken faktor bærer `ρ̇`?

Dette er det punktet der jeg er minst sikker på min egen lesning, og det er grunnen til at det står sist.

### Trykte størrelser i `31942800`

| Ligning | Uttrykk | Lav-`ρ` |
|---|---|---|
| (26) | `D_eff ∝ √(ρ/ρ_crit)` | `ρ^{1/2}` |
| (28) | `D_eff = D₀ √(ρ/ρ_crit)/(1+√(ρ/ρ_crit))` | `ρ^{1/2}` |
| (45) | `Γ_t ∝ ρ^{−1/2}·ρ = ρ^{1/2}` (flat spektrum, med `ρ̇`) | `ρ^{1/2}` |
| (46) | `Γ_t = Γ₀ √ρ/(√ρ+√ρ_crit)` | `ρ^{1/2}` |

### Problemet

`D_eff` er en **saturerende faktor**, ikke en potens. Multiplisert på en allerede `ρ`-avhengig `Γ_t` gir den en annen potens enn multiplisert på en konstant.

```
Γ_t = D_eff · (dS/dρ) · ρ̇        ⇒  ρ^(1/2)·y/(1+y)  ∝ ρ   (lav ρ)
Γ_t = D_eff · Γ_t^flat           ⇒  ρ^(1/2)·y/(1+y)  ∝ ρ   (lav ρ)
Γ_t = Γ₀ y/(1+y)                 ⇒  ρ^(1/2)                  (lav ρ)  ← Eq. (46)
```

`y = √(ρ/ρ_crit)`.

**Eq. (46) og Eq. (45) har samme `ρ`-avhengighet opp til konstanten `1/√ρ_crit`.** Det betyr at Eq. (46) enten (a) ikke anvender `D_eff` som multiplikativ faktor på `Γ_t^flat`, eller (b) anvender den på en måte som allerede er absorbert i `Γ₀`.

**Spørsmål:** er `Γ_t = D_eff × (dS/dρ) × ρ̇`, eller er `D_eff` en fraksjon av aktive moduser som multipliseres på den flate `Γ_t`? De to gir forskjellige potenser.

**Presisering:** potensskaleringen over forutsetter at den relevante `H`-avhengigheten er konstant eller absorbert. Er `H` selv `ρ`-avhengig i det regimet som menes, endres skaleringen. Vi ber derfor også om hvilket regime som er tiltenkt.

**Dette er ikke en påstand om feil.** Det er et spørsmål om hvilken sammensetning som er ment, fordi de trykte ligningene ikke avgjør det.

---

## 6. Premisser som gjelder for alle fire punkter

| # | Premiss | Kilde | Merknad |
|---|---|---|---|
| P1 | `x = √(βρ/a₀)` | `31942821` Eq. (4) | `β = 4πG_N r*/3` |
| P2 | `s(x) ≈ 1 − ln x` for `x ≪ 1` | Eq. (29)–(30) | logaritmisk |
| P3 | `Γ = dS/dρ` i `31942821` | Eq. (27) | |
| P4 | `Γ_t = dS/dt` i `31942800` | Eq. (44) | betinget formulert: «If `Γ` … means» |
| P5 | `ρ̇ = −3Hρ` | `31942800` Eq. (44) | importert kontinuitet, ikke utledet i EFC |
| P6 | `D_eff = D₀ y/(1+y)` | Eq. (28) | |

**P5 er selv en åpen sak:** kontinuitetsligningen er antatt, ikke utledet fra EFCs dynamikk. Det bør stå i svaret om `rhȯ`-faktoren brukes videre.

**Om P1 og `r*`:** `r*` kansellerer i forholdet `x/x_c = √(ρ/ρ_crit)`, men ikke i `s(x)` og `s(x_c)` hver for seg, siden `s` ikke er en funksjon av forholdet alene. `r*` går også inn i `Γ₀`. Så: **delvis absorbert i normaliseringen, fortsatt til stede i formen.**

---

## 7. Hva som ikke er gjort her

- Ingen reparasjon er valgt.
- Ingen av punktene er klassifisert som løst.
- Ingen tallverdi er endret.
- Ingen primærkilde, DOI eller Atlas-status er rørt.

## 8. Hva et svar bør inneholde

1. Hvilket objekt hver av de fire trykte størrelsene representerer (`dS/dρ`, `dS/dt`, eller annet).
2. Om `Γ₀` er en amplitude eller en verdi ved `ρ_crit`.
3. Hvilken sammensetning av `D_eff`, per-mode-respons og `ρ̇` som er ment.
4. Om `ρ̇ = −3Hρ` er antatt eller utledet i EFC.
