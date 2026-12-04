# MCP-05 · Beslutningsgrunnlag for de fire åpne premissene

**Dato:** 2026-12-04 · **Kort:** `t_16b31076` · **Eier:** Morten
**Kilder:** `/home/morten/EFC` @ `bbe78fc0a9b66538b0df1bc006ec0e21371c0ab6`
**Status:** kartlegging, ikke anbefaling av nye former. Ingen premiss er vedtatt.

Formålet er å avgjøre om de manglende premissene allerede finnes i EFC-programmet, før noe nytt konstrueres.

---

## Premiss 1 — multiplikatorkonvensjonen

### Hva som finnes

| Kilde | Uttrykk | Merknad |
|---|---|---|
| B1a Eq. (1) | `−λ(□φ − Γ(ρ))` | virkningen |
| B1a Eq. (8) | `∇·(K∇φ) + □λ + ½M²F′R − V′ = 0` | `+□λ` |
| B1a Eq. (10) | `□λ = V′ − ½M²F′R − ∇·(K∇φ)` | følger av (8) |
| B1a Eq. (6) | `T^(λ)` med eksplisitte andrederiverte | se nedenfor |
| B1b Eq. (1) | `+λ(∇·J − Σ)` | virkningen |
| B1b Eq. (6) | `κ_J J_μ = γ∇_μS + ∇_μλ` | `+∇λ` |
| B1b Eq. (5) | `κ_S□S − V′ + γ∇·J = 0` | `+γ∇·J` |

### Hva som er målt

- `λ → −λ` gjør (8), (10) og (6) riktige og lar constraintene stå. Det er en **rekonsiliering**, ikke en utledning.
- Den reparerer **ikke** (5): `γ`-fortegnet er en egen sak.
- B1a sier selv om `T^(λ)`:

  > «We adopt the form where second-derivative terms are kept explicitly in `T^(λ)`; equivalent formulations obtained via integration by parts differ by boundary terms and redistribute contributions between the Einstein and ϕ-field equations without changing the physical content.»

  **Det er kildens eget motargument mot å lese `λ(∇_μ∇_νφ − g_μν□φ)` som en feil.** Spørsmålet er om den eksplisitte andrederivert-formen er konsistent med den trykte virkningen — ikke om den er «feil».

### Hva som mangler

- Ingen kilde definerer hvilken av de to formene som er den primære.
- Rand- og initialbetingelser er ikke undersøkt i noen av papirene.

### Hva en eierbeslutelse faktisk gjelder

Ikke «hvilken konvensjon liker vi», men: **skal `λ → −λ` vedtas som arbeidskonvensjon for begge kandidater, med (5) og `T^(λ)` som åpne separate saker?** Det er en redaksjonell beslutning om hva programmet bygger videre på, ikke en fysikkbeslutning.

---

## Premiss 2 — `δK/δg^{μν}`

### Hva som finnes

| Kilde | Utsagn |
|---|---|
| B1a §2.1 | `∂K/∂ρ · δρ/δg` «enter at higher order in `δρ/ρ` and are neglected at leading order» |
| B1a §2.1 | «`K(ρ̄)` is treated as a known function of time» |
| B1a README P4 | `K(ρ) → ∞` når `ρ → ρ_crit` gir automatisk screening og GR-gjenvinning lokalt |

### Hva som er målt

Neglisjeringen er **uttalt og begrunnet** i kilden, ikke skjult. Det som ikke er gjort, er å bestemme gyldighetsområdet: hvor stor må `δρ/ρ` være før leddet er sammenlignbart med de beholdte leddene?

### Hva som mangler

Ingen kilde oppgir en tallfestet grense. Det er en **beregning**, ikke en beslutning: `δK/δg` kan estimeres mot de beholdte leddene for en gitt `ρ`-profil, og grensen kan følges av det.

**Anbefalt behandling: dette er ikke en eierbeslutelse før beregningen er gjort.** Hvis den ikke kan gjøres uten materievirkning, blir den det — men det er ikke avgjort ennå.

---

## Premiss 3 — materievirkning

### Hva som finnes

**Ikke i B1a eller B1b.** Ingen av de to kandidatvirkningene har `S_m`, ingen utledning av `T^(m)_μν`, og ingen definisjon av `ρ(g, ψ)`. `ρ` er en input.

**Men `docs/` er ikke tomt.** `Covariant_EFT_for_Entropy_Driven_Gravitational_Modification_Construction_Constraints` har en materievirkning i sin aksjon (`data/framework.json`, Eq. 3):

```
S = ∫d⁴x √−g [ R/16πG_N + ½∂_μS∂^μS − V(S) − β|∂S|_ε S² + L_m ]
```

Det er en **annen teori** (17-iterasjons konstruksjonsprogram), ikke B1a. `L_m` der er ikke spesifisert som funksjon av `ρ` eller `ψ`, og den er ikke importerbar til B1a uten å velge en ontologi.

### Konsekvens for kartleggingen

Presisert negativt resultat: **B1a og B1b har ingen materievirkning.** Det som finnes i EFC er en `L_m`-plassholder i en beslektet, men ikke identisk, virkning.

En materievirkning for B1a er derfor **ny fysikk** — eller en import fra Covariant EFT, som i så fall er en ontologisk beslutning, ikke en gjenfinning.

Det er derfor dette premisset ikke kan avgjøres ved å velge en standard kosmologisk ansats — det ville være å konstruere en ny teori mens vi tror vi analyserer den eksisterende.

### Hva en eierbeslutelse gjelder

Om EFC skal ha en materievirkning i det hele tatt, og i så fall om den skal utledes fra `E_f`, `S` eller legges inn som ekstern ansats. **Det er en ontologisk beslutning, ikke en bekvemmelighet.**

---

## Premiss 4 — `Σ`

### Hva som finnes — og det er mer enn ventet

| Kilde | Objekt | Status |
|---|---|---|
| `Derivation_of_the_Entropy_Production`, DOI `31942821`, Eqs. (36)–(37) | `Γ(ρ) ∝ ρ^{3/2}/(ρ + ρ_crit)` — **den utledede formen** | utledet |
| samme, §5.1 tabell 1 | R1 lav-`ρ`: `Γ ∝ ρ^{3/2}` — **Partial** (mål var `Γ ∝ ρ`). R2 høy-`ρ`: `Γ ∝ ρ^{1/2}` — **Partial** (mål var metning) | **delvis oppfylt, av kilden selv** |
| samme, §5.1 | `Γ = Γ₀·ρ/(ρ + ρ_crit)` er «an effective approximation to the exact form, valid to ∼20% accuracy … **not the unique output of the microphysics**» | **effektiv tilnærming, ikke utledet** |
| `EFC_Model_Family_Reconciliation.tex:142` | `Γ = dS/dρ`, `Γ` i `□φ = Γ(ρ)`, grid-`Γ` er **tre representasjoner** | identifikasjonen er **author-gated** |
| `EFC_Model_Family_Reconciliation.tex:142` | `Γ_B` har residual dimensjon `√[ρ]` | forklares av `ρ^{3/2}`-eksponenten — samme sak som R1, ikke en separat feil |
| B1b, innledning | `Σ ≥ 0` «consistent with the second law» | **eneste fortegnsinformasjon i B1b** |

### Overlastingen av `Σ` — egen sak

| Betydning | Hvor |
|---|---|
| entropiproduksjon (B1b) | `∇·J = Σ`, `Σ ≥ 0` |
| lensing-parameter `Σ(k,z) = μ(1+η)/2` | B1a, `efc_relativistic.py` |
| overflatetetthet | disk-papirene |

**Tre objekter med samme symbol i samme program.** Det er ikke en matematisk feil, men det er en proveniensrisiko: en leser som søker `Σ` i EFC får tre svar.

### Hva som mangler

En form for B1bs `Σ`. Men spørsmålet er ikke først og fremst hvilken funksjonsform — det er om `Σ` **er** `Γ`, og det er nettopp identifikasjonen reconciliationen sier er author-gated.

**Korrigert:** jeg skrev først at `Γ₀ρ/(ρ+ρ_crit)` er «allerede utledet». Det er feil. Kilden utleder `ρ^{3/2}/(ρ+ρ_crit)`, oppgir selv at både lav- og høy-`ρ`-kravet bare er **delvis** oppfylt, og kaller den saturerende formen en effektiv tilnærming gyldig til ~20 % — «not the unique output of the microphysics».

Det er en viktigere situasjon enn om formen var utledet: **EFC har to versjoner av samme funksjon, og kilden sier selv at de ikke er like.**

**Rettelse (2026-12-04):** jeg formulerte dette som et valg mellom to `Γ`-versjoner. **Det er feil** — det ville gjøre et uavklart forskningsspørsmål til en eierbeslutning, som er nettopp den premissfeilen programmet har ryddet i. Spørsmålet er ikke hvilken versjon vi velger, men **hvorfor de er forskjellige**. Se `MCP05-P0c-SPESIFIKASJON-20261204.md` §3.

**Anbefalt rekkefølge:** avgjør om `Σ ↔ Γ` er en identifikasjon EFC gjør krav på. Hvis ja, må det også undersøkes **hvilken** `Γ`-versjon `Σ` arver — den utledede `ρ^{3/2}` eller den effektive `ρ`. Det valget påvirker alle tall som er kalibrert med `Γ ∝ ρ`, noe kilden selv påpeker i §6.2(a). Hvis nei, er `Σ` et nytt objekt og krever egen begrunnelse fra `E_f`, `S`.

---

## Oppsummering

| Premiss | Finnes i EFC? | Type beslutning |
|---|---|---|
| 1 λ-konvensjon | ja, men selvmotsigende | redaksjonell — hva bygger vi videre på |
| 2 `δK/δg` | uttalt neglisjert | **beregning først**, ikke beslutning |
| 3 materievirkning | **nei** | ontologisk — ny fysikk |
| 4 `Σ` | delvis — to `Γ`-versjoner, broen author-gated | **forskningsspørsmål, ikke eierbeslutning** |

**Alle fire er forskningsspørsmål, ikke modellvalg.** 1 er redaksjonell rekonsiliering, 2 er en beregning, 3 er en kartlegging av materiens opphav, 4 er en undersøkelse av hvorfor `Γ`-formene er forskjellige. Eieren skal ikke be om å velge et fysisk resultat forskningen ennå ikke har etablert.

---

## Avgrensning

Ingen ny funksjonsform er foreslått. Ingen materievirkning er skissert. Ingen premiss er vedtatt. Alle tall og sitater er fra `bbe78fc0a` eller fra DOI-ene som er navngitt.
