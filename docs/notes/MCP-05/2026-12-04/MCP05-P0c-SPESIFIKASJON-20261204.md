# MCP-05 · P0c — Spesifikasjon: ontologisk og dynamisk broanalyse

**Dato:** 2026-12-04 · **Kort:** `t_16b31076` · **Eier:** Morten
**Status:** til eiergodkjenning. **Ikke frigitt.**
**Fase:** mellom P0b (lukket) og P1a (ikke frigitt)

---

## 0. Spørsmålet P0c skal svare på

> Er B1a og B1b matematiske representasjoner som **følger av** EFCs fundament `E_f`, `S` — eller er de selvstendige feltteorier **inspirert av** EFC?

Det er ikke et spørsmål om hvilken som er riktig. Det er et spørsmål om hva som er koblet til hva.

P0b målte den matematiske strukturen. P0c skal måle **proveniensen**: hvor hvert objekt kommer fra, og hvilke koblinger som er påstått, demonstrert eller fraværende.

---

## 1. Utgangspunkt — det som alt er målt

| Funn | Kilde | Konsekvens for P0c |
|---|---|---|
| B1a og B1b har ingen materievirkning | målt i P0b, scopet til de to | «materie» er ikke gitt i kandidatene |
| `Γ` finnes i **to versjoner**: `ρ^{3/2}/(ρ+ρ_c)`, utledet, og `ρ/(ρ+ρ_c)`, effektiv | DOI `31942821` Eqs. (35)–(37), §5.1 | en identitet `Σ=Γ` er ikke veldefinert før det er avgjort *hvilken* `Γ` |
| `Γ_B` har residual `√[ρ]` | reconciliation:142 | samme sak som `3/2`-eksponenten |
| `Σ` betyr tre ting | B1b entropiproduksjon · B1a lensing `μ(1+η)/2` · disk overflatetetthet | tre semantiske objekter, ikke ett |
| `Γ ↔ B1a`s kildeledd er author-gated | reconciliation:142 | broen er ikke etablert, bare navngitt |
| Covariant EFT har `L_m` | `data/framework.json` Eq. 3 | eksisterende materie-plassholder i en **annen** virkning |
| `δK/δg` neglisjert i B1a §2.1 | uttalt | gyldighetsområde ikke bestemt |

---

## 2. Undersøkelsene

Seksten, gruppert. Hver skal ende i `DEMONSTRERT`, `PÅSTÅTT`, `FRAVÆRENDE` eller `IKKE AVGJØRBAR` — ikke i en ny stipulasjon.

### A. Materiens opphav

| # | Undersøkelse | Metode |
|---|---|---|
| 1 | Hvordan fremkommer `ρ` i EFC — som fri variabel, som emergent størrelse, eller som parameter i en effektiv beskrivelse? | Les `E_f`/`S`-kildene; søk etter tetthetsdefinisjoner |
| 2 | Finnes en massebegrep i EFC uavhengig av `ρ`? | Søk etter masse, hvilemasse, masseskala i primærkildene |
| 3 | Er materie (A) egen sektor, (B) emergent konfigurasjon av `E_f`,`S`, eller (C) effektiv regimereduksjon? | Kartlegg hva kildene faktisk sier; ikke velg |
| 4 | Hva er `L_m` i Covariant EFT — definert, eller plassholder? | Les `framework.json` + PDF Eq. (3) + omkringliggende tekst |
| 5 | Kan Covariant EFTs `S`-felt relateres til B1a/B1b-feltene? | Sammenlign virkninger, felt og koblinger |

### B. Entropiproduksjonen — `Γ` og `Σ`

| # | Undersøkelse | Metode |
|---|---|---|
| 6 | Full premisskontroll av utledningen i DOI `31942821`: hvilke antakelser bærer `S[n]`, `x s(x)`, `D_eff`? | Les hele utledningen, ikke resultatet |
| 7 | **Hvorfor gir utledningen `ρ^{3/2}` der den effektive formen gir `ρ`?** | Se §3 — dette er den skarpeste enkeltundersøkelsen |
| 8 | Hva er gyldighetsområdet for den rapporterte ~20 %-tilnærmingen — regime, kalibrering, feilmål? | Les §5.1 og §6.2; finn hvilken størrelse de 20 % gjelder |
| 9 | Dimensjoner og normalisering for begge `Γ`-former og for `Σ` | Dimensjonsanalyse på hvert ledd |
| 10 | Asymptotisk oppførsel: lav-`ρ`, høy-`ρ`, metning — for begge former og for `Σ` | Symbolsk grenseanalyse |
| 11 | Er `Σ ≥ 0` (B1b) og `Γ ≥ 0` (31942821) samme krav, eller to? | Sammenlign andrelovsargumentene |
| 12 | Registrer de tre `Σ`-betydningene som separate semantiske objekter med egen proveniens | Egen tabell; ikke slå sammen |

### C. Broene til `E_f`, `S`

| # | Undersøkelse | Metode |
|---|---|---|
| 13 | Hva sier MCP-00-kontrakten (`d8f9e570…`) om hvilke broer som er `UNMAPPED`, og hva som kreves for å lukke dem? | Les kontrakten; bruk den som målestokk |
| 14 | Hvilke av EFCs øvrige representasjoner kobler `E_f`/`S` til et felt med egen dynamikk? | Atlas + KG-søk; bruk `scripts/atlas_lesing.py` |
| 15 | Er `φ` i B1a og `S` i B1b samme type objekt som `S` i EFCs fundament, eller bare samme bokstav? | Semantisk provenienssjekk, ikke symbolmatch |
| 16 | Bruk MCP-04s regimeapparat: er en effektiv materievirkning en **regimereduksjon** av EFC, og i så fall i hvilket regime? | MCP-04-metodikk |

---

## 3. Den skarpeste enkeltundersøkelsen — #7

Dette er ikke en detalj. Det er stedet der EFCs egen utledning og EFCs egen effektive ansats ikke møtes.

Kilden skriver (Eq. 35):

> `Γ(ρ)|_{ρ≲ρcrit} ≈ Γ₀ · ρ/(ρ + ρ_crit)`

med begrunnelsen at `√(x·s(x))` «is approximately linear in `x` (and hence in `ρ`) for `x < x_c`».

Men Eq. (36) gir samtidig

> `Γ(ρ) ∝ ρ^{3/2}/(ρ + ρ_crit)`

**Disse to kan ikke begge være riktige i samme område.** Under felles normalisering ved `ρ = ρ_c` er forholdet

```
Γ_utledet / Γ_effektiv = √(ρ/ρ_c)
```

| `ρ/ρ_c` | Forhold |
|---|---|
| 0,01 | 0,1 |
| 0,1 | 0,316 |
| 1 | 1 |
| 10 | 3,16 |

Så en ~20 %-tilnærming kan ikke gjelde over hele det kosmologisk relevante området **med denne normaliseringen**.

**Men merk hva som er usikkert i min egen analyse:** normaliseringsvalget er mitt. Kilden definerer `Γ₀ = D₀x_c s(x_c)/(2ρ_crit)`, altså en normalisering ved `ρ = ρ_c` for den *effektive* formen. Om den utledede formen normaliseres annerledes, endres forholdet med en konstant faktor.

**Derfor skal #7 undersøke, ikke avgjøre:**

1. Er steget «`√(x·s(x))` er lineært i `x`» gyldig som skrevet? Hvis `x·s(x)` er lineært i `x`, er kvadratroten `∝ √x`, ikke `∝ x`.
2. Hvilken normalisering bruker kilden for de to formene?
3. Gjelder de 20 % funksjonen, eller en observerbart kalibrert størrelse?
4. Finnes en fysisk mekanisme som gir metning i den utledede formen?

**Fire lovlige utfall:** steget er gyldig og jeg har lest det feil · steget er ufullstendig begrunnet · de to formene måler forskjellige størrelser · spørsmålet kan ikke avgjøres fra kilden.

---

## 4. Leveransekrav

- Én rapport med de seksten undersøkelsene, hver med status, kilde og hva som ikke er demonstrert.
- Provenienstabell for `Σ` med de tre betydningene atskilt.
- Regimeanalyse av `Γ`-formene med eksplisitt normaliseringsvalg.
- Brostatus for `φ` og `S` mot MCP-00-kontrakten.
- Klassifisering av materie som A, B eller C — **eller `IKKE AVGJØRBAR`**.
- Uavhengig review.
- Anbefaling om hva P1a kan bygges på, uten å velge kandidat.

## 5. Lovlige utfall

1. Broene er demonstrerbare med eksisterende kilder.
2. Broene er delvis demonstrerbare; navngitt rest.
3. Broene er ikke demonstrerbare fra dagens kilder — EFC mangler et ledd.
4. Kildene er internt inkonsistente og må rekonsilieres først.
5. **Materie er emergent (B) eller effektiv (C), og en separat materievirkning er derfor feil spørsmål.**

**Utfall 5 er et fullverdig resultat.** Det er ikke et nederlag for P0c.

## 6. Stopp-punkt

Stopp etter ferdig P0c-rapport og uavhengig review. P1–P5 forblir ikke frigitt. Ingen ny funksjonsform, materievirkning eller identitet vedtas. Ingen endring av primærkilder, DOI-er, Atlas-status eller forseglede prediksjoner.

## 7. Forbehold

`E_f` og `S` er sidestilte primærstørrelser. Ingen kandidatvirkning gis automatisk fundamental status. ΛCDM er ikke underliggende ontologi og ikke mål for utledningen.
