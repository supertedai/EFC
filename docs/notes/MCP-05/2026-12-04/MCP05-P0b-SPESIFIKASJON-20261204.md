# MCP-05 · P0b — Spesifikasjon: matematisk sammenheng mellom B1a og B1b

**Dato:** 2026-12-04 · **Til:** eiergodkjenning · **Kort:** `t_16b31076`
**Status:** **spesifikasjon, ikke frigitt.** Utvidet 2026-12-04 med den samlede kinetiske matrisen og eierens feltomdefinisjon `χ = λ − γS`. Ingen del av P0b er startet.

---

## 1. Formål

Avgjøre om B1a og B1b har en matematisk sammenheng på **handlingsnivå** — ikke bare på constraint-nivå — og hva den i så fall består i.

P0 etablerte at `□Ψ = Σ` og `□φ = Γ(ρ)` har samme form. Det er en likhet mellom to ligninger. P0b skal undersøke om modellene bak ligningene kan avbildes på hverandre, og hva som i så fall går tapt eller legges til.

## 2. Utgangspunkt (det som er etablert)

| Etablert | Status |
|---|---|
| `J_μ = ∇_μΨ` følger av B1bs Eq. (6) | `SOURCE-STATED` som ligning; betinget av `κ_J ≠ 0`, konstante koblinger |
| `□Ψ = Σ` følger av Eq. (7) | formell konsekvens |
| Eliminering av `J` gir `L_J^red = (γ∇S − ∇λ)²/(2κ_J) − λΣ` | **eierens betingede utledning**, algebraisk kontrollert |
| `L_J^red` inneholder kinetisk ledd for `λ` | konsekvens av forrige rad |
| Redusert J-sektor har **rang 1** (isolert) | `ALGEBRA` |
| **Samlet** skalar kinetisk matrise har `det = −κ_S/κ_J`, **rang 2** når `κ_S, κ_J ≠ 0` | `ALGEBRA` — verifisert numerisk |
| Med `κ_S > 0`, `κ_J > 0` er `det < 0` → indefinitt kinetisk blokk → **ghost-kandidat** | observasjon, **ikke dom** |
| B1bs Eq. (5) og (6) har fortegn som ikke følger av Eq. (1) | betinget av at `Σ` er feltuavhengig |
| Broen til `E_f`, `S` | `UNMAPPED` for begge kandidater |
| `B1c` (B1a ↔ B1b) | `UNMAPPED` |

## 2b. Arbeidsbasis: `χ = λ − γS`

Eierens feltomdefinisjon fjerner kryssleddet eksakt. Med `λ = χ + γS` er `γ∇S − ∇λ = −∇χ`, så

```
L_kin = −(κ_S/2)(∇S)² + (1/2κ_J)(∇χ)²
```

**Kontrollert:** innsettingen er verifisert numerisk for seks tilfeldige `(κ_S, κ_J, γ)` og tilfeldige gradientkomponenter; `L_orig` og `L_χ` stemmer til maskinpresisjon. Kryssleddet kansellerer eksakt.

**Konsekvens 1 — ingen diagonalisering nødvendig.** Fortegnsstrukturen leses direkte av de to koeffisientene.

| Regime | Kinetisk struktur |
|---|---|
| `κ_S > 0, κ_J > 0` | motsatte fortegn |
| `κ_S > 0, κ_J < 0` | begge negative |
| `κ_S < 0, κ_J > 0` | begge positive |
| `κ_S < 0, κ_J < 0` | motsatte fortegn |
| `κ_S = 0` | degenerert (bare `χ`-ledd) |
| `κ_J = 0` | elimineringen er ikke gyldig |

**Konsekvens 2 — `γ` bestemmer ikke signaturen.** Koblingen forsvinner fra den kinetiske formen, men ikke fra virkningen: `−λΣ = −(χ + γS)Σ`. **Derfor må P0b undersøke hele den transformerte virkningen, ikke bare den kinetiske blokken.**

**Konsekvens 3 — kilden begrenser ikke fortegnene.** Målt: B1b-PDF-en har **null treff** på `positive`, `> 0` og `sign`. Den sier bare at `κ_S`, `κ_J`, `γ` er dimensjonsløse. Hvilke fortegn som er fysisk tillatt må derfor følge av metrisk signatur, gravitasjonssektor og full dynamisk analyse — ikke av kilden.

---

## 3. Undersøkelsene

| # | Spørsmål | Metode | Krever |
|---|---|---|---|
| **1** | Hva gir direkte variasjon av B1bs **fullstendige** virkning, med `Σ = Σ(S,J)` og uten? | Variasjon med eksplisitte randledd og konvensjoner | kilde |
| **2** | Kan `J` elimineres under eksplisitte forutsetninger? Hva er forutsetningene? | Innsetting av `δL/δJ = 0`; kontroll av at løsningen er entydig | algebra |
| **3** | Hva er den reduserte virkningens kinetiske struktur? | Kinetisk matrise i `(S, λ)`; fortegnsbestemmelse | algebra |
| **4** | Finnes det feltomdefinisjoner mellom B1a og B1b? | `λ → −λ`, `φ ↔ Ψ`, skaleringer; test om virkningen er invariant | algebra |
| **5** | Hva blir constraint-strukturen og frihetsgradene etter reduksjon? | Constraint-analyse på den reduserte virkningen | analyse |
| **6** | Hva er forholdet mellom `Γ(ρ)` og `Σ`? | Sammenlign funksjonsform, dimensjon, fortegn, avhengighet | kilde + algebra |
| **7** | Hvilke forbindelser krever fortsatt en **ontologisk** bro til `E_f`/`S`? | Skill matematisk korrespondanse fra ontologisk mapping | vurdering |
| **8** | Hva er den **fulle** kinetiske matrisen etter eliminering av `J`, med alle opprinnelige ledd? | Matrise i `(S, λ)`, determinant, rang | algebra |
| **9** | Hva er egenverdiene, og hva er fortegnene deres som funksjon av `κ_S`, `κ_J`, `γ`? | Egenverdianalyse; hvilke parameterområder gir indefinitt blokk | algebra |
| **10** | Er en indefinitt kinetisk blokk en **fysisk ghost** her? Hvilke premisser avgjør det? | Principal symbol, ADM/Dirac, redusert fase-rom | analyse |
| **11** | Hva er den fysiske DOF-tellingen etter full reduksjon? | Constraint-analyse; ikke les av ligningstelling | analyse |
| **12** | Finnes **invertible feltomdefinisjoner** mellom kandidatvirkningene som bevarer fysikken? | Omparametrisering; sjekk invertibilitet og at fysikken er bevart | algebra |
| **13** | Hvordan ser **B1as** kinetiske struktur ut, sammenlignet med B1bs? | Samme matriseanalyse på B1a | algebra |
| **14** | Hva er konsekvensene av `χ = λ − γS` for **hele** den transformerte virkningen, inkludert kildeleddet `−(χ+γS)Σ`? | Transformer virkningen fullt ut; ikke bare den kinetiske blokken | algebra |
| **15** | Hvilke parameterfortegn **tillater primærkilden**? | Les kilden; der den tier, si det og navngi hva som må avgjøre det | kilde |
| **16** | Er den samlede analysen gjort **symmetrisk** på B1a og B1b? | Samme krav, samme trinn, ingen forrang | prosedyre |

## 4. Metodekrav

1. **Direkte variasjon først.** Ingen konklusjon om fortegn før hele virkningen er variert med eksplisitte randledd.
2. **Minst to konvensjoner testes** for hvert fortegnsspørsmål, og det skal stå hvilke som kan redde den trykte formen.
3. **Kildens egne konvensjoner** brukes der de er uttalt; der de ikke er, navngis valget.
4. **Algebra kontrolleres numerisk** der det er mulig (tilfeldige parametervalg, maskinpresisjon).
5. **Ingen primærkilde endres**, ingen DOI-er, ingen forseglede resultater, ingen Atlas-status.
6. **Gjenbruk metodikken fra MCP-03** (kinetisk blokk → principal symbol → ADM/Dirac → DOF), men **importer ingen konklusjoner derfra**. MCP-03s funn gjaldt en annen virkning.
7. En indefinitt kinetisk blokk er en **kandidat**. Ghost-dom krever full reduksjon; ingen dom uten den.
8. **Symmetrisk behandling:** B1a og B1b gjennomgår nøyaktig samme trinn — variasjon, eliminering, kinetisk matrise, omdefinisjoner, principal symbol, ADM/Dirac, DOF, stabilitet. Ingen kandidat får forrang fordi den er eldre, mer utviklet, kjørbar eller bedre dokumentert.
9. **Tre ekvivalensnivåer holdes atskilt:** lokal matematisk ekvivalens (omdefinisjoner) · dynamisk ekvivalens (samme ligningssystem) · fysisk ekvivalens (samme fysikk og observabler).
6. Resultatene klassifiseres etter `SOURCE-STATED` / `DERIVED` / `VERIFIED` / `ASSUMED` / `UNMAPPED`.

## 5. Lovlige utfall — ingen forventet

| Utfall | Konsekvens |
|---|---|
| **Handlingsnivå-korrespondanse etablert** med navngitte vilkår | `B1c` kan flyttes fra `UNMAPPED` til `DERIVED` under vilkår |
| **Korrespondanse bare under tilleggsvilkår** som ikke er oppfylt i kildene | betinget; vilkårene føres |
| **Ingen korrespondanse** fordi den kinetiske strukturen er uforklignelig | `B1c` lukkes som `UNMAPPED` med vist grunn |
| **Utilstrekkelig grunnlag** fordi `Σ` ikke har gitt form | spørsmålet returneres til eieren av B1b |
| **Indefinitt kinetisk blokk som overlever reduksjon** (ghost-kandidat bekreftet) | alvorlig funn om B1b; rapporteres, rettes ikke |
| **Indefinitt blokk som forsvinner** under constraint-analyse | kandidaten var en artefakt av å lese matrisen uten constraints |
| **Ingen av kandidatene gir en konsistent kinetisk sektor** for de fortegn kilden tillater | strukturell begrensning; rapporteres for begge |
| **Kilden tillater ikke å avgjøre fortegnene** | spørsmålet returneres; ingen fysisk konklusjon trekkes |

**Verken ekvivalens, forskjell eller en bestemt reduksjon er et forventet utfall.**

## 6. Hva P0b ikke skal gjøre

- Ikke hevde dynamisk eller fysisk ekvivalens.
- Ikke bruke ΛCDM eller B2 som referanse eller mål.
- Ikke velge kandidat for P1a.
- Ikke kjøre kosmologiske beregninger.
- Ikke rette B1bs kilde — en kildedefekt rapporteres, den repareres ikke.

## 7. Leveranse

Én rapport med de seksten undersøkelsene, hver med status og kilde, pluss en kort anbefaling om hva P1a kan bygges på — **uten å velge kandidat**.

Deretter uavhengig review, og stopp for eierens beslutning.

---

**P0b er ikke frigitt.** Spesifikasjonen legges fram for eiergodkjenning sammen med P0 v4.
