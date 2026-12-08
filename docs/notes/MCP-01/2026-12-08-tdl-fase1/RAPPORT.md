# MCP-01/02 — TDL fase 1: Hodge, persistenthomologi og celleinferens

**Kort:** `t_ae885840` (board `morten`) · **Utført av:** researcher · **Dato:** 2026-12-08
**Type:** avgrenset CPU-forskningskort. Matematisk representasjonsanalyse på EFC-gridartefaktene.
**Preregistrering:** `PREREG.md`, sha256 `bab1af4a…eb525`, skrevet **før** noen test i denne omgangen.
**Statusvokabular:** `SOURCE-STATED` / `DERIVED` / `ASSUMED` / `UNMAPPED`. `VERIFIED` brukes ikke —
ingen ekstern part har kjørt koden.

> **Ingen ny lov, intet nytt primitiv, ingen metrikk, ingen ratekobling, ingen endring av frosset
> `W`/ontologi.** P4d.3 / E2 / E3 / Gate 1 og MCP-fysikkportene er ikke berørt. Repoet er ikke
> skrevet til: `git -C /opt/agent-work/EFC status --porcelain -uall` er tom etter kjøring.
> Poolen (ADR-132) er **ikke** brukt, og hvorfor står i §1.3.

---

## 0. Svar i én del

| Del | Resultat |
|---|---|
| **F1a** | Kjede-kompleksene er bygd og verifisert: `∂∂ = 0` eksakt i alle ledd, også på 21³ (9 261 noder, 26 460 kanter, 25 200 flater, 8 000 kuber). Betti-tallene treffer kjent topologi i alle 9 komplekser, også torus `(1,2,1)` og kuben med hulrom `(1,0,1)`. Hodge-dekomponeringen rekonstruerer til ≤1e-16 og er ortogonal til ≤1e-16 (absolutt normalisert). **11 ACCEPT, 1 REJECT, 1 MÅLING.** Rejecten er min egen forhåndsregistrerte forventning, ikke koden: en divergensfri sykel er **ikke** automatisk harmonisk når komplekset har 2-celler. |
| **F1b** | De pinnede EFC-artefaktene inneholder **bare skalarpotensial og radiale aggregater**. Det finnes **ingen** committet per-node-felt, **ingen** retningsbestemt kantfluks, **ingen** tidsserie og **ingen** uavhengige realiseringer. Potensialet kan derimot **regenereres eksakt**: alle fire feltløsningene (N=21/31 × edge/face) gir samme `field_sha256` som det pinnede manifestet. Den avledede fluksen `j = w⊙dΦ` er **ikke** en eksakt 1-form: den har en divergensfri koeksakt del på **0,035 % (edge) / 0,15 % (face)** av energien ved N=21, og 0,030 %/0,145 % ved N=31. |
| **F1c** | Persistenthomologi med eksplisitt cubical lower-star er implementert og kalibrert. Den sintetiske ringen gir H1-persistens 0,517 (terskel 0,50) → ACCEPT. **Den glatte negative kontrollen feiler**: et Gaussian-filterert tilfeldig felt gir H1-persistens 0,396 > 0,25 → metoden finner langlivede hull også i glatt støy. På de pinnede EFC-feltene er **alle** persistensintervaller null: potensialet har én eneste komponent, så hvert subnivå er kontraktilt. Stabilitetssammenligningene er derfor **vakuøse**, og det sies eksplisitt. |
| **F1d** | **BLOCKED** for EFC: det finnes ingen selvstendige kantstrøm-realiseringer. Instrumentkalibreringen (syntetisk) består: ren gradient gir 0,9 % gevinst (terskel ≤10 %), injisert sirkulasjon gir 73,3 % (terskel ≥50 %), og en tilfeldig like stor celle gir 0,13 %. |

**Samlet dom til GPT-review:** mekanikken i F1a og F1c er `ACCEPT`; F1b-inventaret og
regenereringen er `ACCEPT`; fire forhåndsregistrerte *forventninger* er `REJECT` (A8, B5, B7, C3)
og skal leses som funn, ikke som feil; F1d er `BLOCKED` på manglende rådata.

---

## 1. Hva som ble kjørt

### 1.1 Miljø og pinner

| | |
|---|---|
| Python | 3.12.13, `/opt/venvs/t_123ed6d9/bin/python` (samme venv som produserte de pinnede artefaktene) |
| numpy / scipy | 2.5.3 / 1.18.1 |
| gudhi / ripser | **ikke brukt** (se §1.2) |
| EFC-repo | HEAD `e45c777cfc759842d39b662684e174b29e925ff9`, `git status` tom før og etter |
| Steg 9 | `MCP01-EFC-NATIVE-STEG9-2026-12-06.md`, sha256 `e6f52751…fe025c` |
| P4d.2c + addendum 2 | sha256 `d30a043e…7ab318` / `c7cd1a4e…f8ee8e` |
| EFC-bank | `f47a552a…cab62e` (hash `89935fa7…5726c9`), `db1ca85b…f658f559` (hash `63ee1cba…2aff58`) |
| Reconciliation-rapporten | sha256 `0df8d17c…566359` |

`MCP01-EFC-NATIVE-STEG9-2026-12-06.md` ble funnet i `/opt/agent-work/opus-filer/morten/`, ikke i
repoets main-tre — det stemmer med forrige workers måling. §§1–3 er lest.

### 1.2 Hvorfor persistenthomologien er egen kode

Kortet krever et **eksplisitt valgt monotont filtreringskart**. gudhi/ripser ville skjule
filtreringsvalget bak et API. Implementasjonen her er derfor en eksplisitt GF(2)-reduksjon med
heltalls-bitmasker (`f1c_persistent.py`), med filtreringskartet skrevet ned i både `PREREG.md` §4.1
og i koden. Det er også grunnen til at pakkene som ble installert på .14/.11/.12 ikke er brukt her.
Ingen ny installasjon er gjort.

### 1.3 Hvorfor poolen ikke er brukt

ADR-132 krever at jobbfila har stått uendret på `main` i **6 timer**, og manifestet har i dag bare
`mcp05_robusthet`. En ny jobb kunne derfor ikke bestilles i denne omgangen uten merge
(menneskeord) + karantene. Kjøringen er lett — 2,5 s (F1a), 3 s (F1c), 0,1 s (F1d), og 6,6/6,9/
86,6/95,1 s for de fire solver-kjøringene i F1b — og faller innenfor «lett analyse»-regelen.
Det er en **begrensning**, ikke en omgåelse: tallene kunne vært kjørt i poolen, men ikke i dag.

### 1.4 Kommandoer

```bash
cd <arbeidsområde>
/opt/venvs/t_123ed6d9/bin/python f1a_chain_complex.py     # skriver out/f1a.json
/opt/venvs/t_123ed6d9/bin/python f1b_efc_artifacts.py     # skriver out/f1b.json + out/fields/*.npz
/opt/venvs/t_123ed6d9/bin/python f1c_persistent.py        # skriver out/f1c.json
/opt/venvs/t_123ed6d9/bin/python f1d_inference.py         # skriver out/f1d.json
/opt/venvs/t_123ed6d9/bin/python make_manifest.py         # skriver MANIFEST.json
```

---

## 2. F1a — kjede-kompleks og Hodge

### 2.1 Batteriet og de strukturelle testene

| Kompleks | `n` (V,E,F,C) | Betti målt | Betti kjent | `max|B1B2|` | `max|B2B3|` |
|---|---|---|---|---|---|
| `tree4` | 4,3,0,0 | 1,0,0,0 | 1,0,0,0 | 0 | 0 |
| `ring4` | 4,4,0,0 | 1,1,0,0 | 1,1,0,0 | 0 | 0 |
| `filled_c4` | 4,4,1,0 | 1,0,0,0 | 1,0,0,0 | 0 | 0 |
| `two_cells` | 6,7,2,0 | 1,0,0,0 | 1,0,0,0 | 0 | 0 |
| `grid_4x4_filled` | 16,24,9,0 | 1,0,0,0 | 1,0,0,0 | 0 | 0 |
| `grid_4x4_hole` | 16,24,8,0 | 1,1,0,0 | 1,1,0,0 | 0 | 0 |
| `torus_4x4` | 16,32,16,0 | 1,2,1,0 | 1,2,1,0 | 0 | 0 |
| `box_4x4x4` | 64,144,108,27 | 1,0,0,0 | 1,0,0,0 | 0 | 0 |
| `box_5x5x5_cavity` | 125,300,240,63 | 1,0,1,0 | 1,0,1,0 | 0 | 0 |
| `box_21_struct` | 9261,26460,25200,8000 | — (ikke rang) | 1,0,0,0 | 0 | 0 |

Rangene er regnet over `GF(2³¹−1)` og krysset mot float-SVD; Euler-identiteten
`Σ(−1)^k n_k = Σ(−1)^k β_k` holder i alle ni. 21³-sjekken tok 2,0 s og er bare `∂∂ = 0`.

### 2.2 Hodge: rekonstruksjon, ortogonalitet, harmonisk dimensjon

| Kompleks | rekon. residual | `dim H` numerisk | β1 |
|---|---|---|---|
| `ring4` | 0,0 | 1 | 1 |
| `filled_c4` | 1,0e-16 | 0 | 0 |
| `two_cells` | 9,0e-17 | 0 | 0 |
| `grid_4x4_hole` | 3,7e-17 | 1 | 1 |
| `torus_4x4` | 7,1e-17 | 2 | 2 |
| `box_4x4x4` | 6,6e-17 | 0 | 0 |
| `box_5x5x5_cavity` | 8,7e-17 | 0 | 0 |

Ortogonaliteten er målt på to måter, fordi forholdet `|<a,b>|/(‖a‖‖b‖)` er **udefinert** når én
komponent er ren avrundingsstøy (f.eks. `harm = 1e-32` når β1 = 0). Den absolutte normaliseringen
`|<a,b>|/‖f‖²` er velkondisjonert og **strengere** enn forholdet når `‖a‖,‖b‖ ≤ ‖f‖`. Målt maks:
`≤ 2,4e-16` absolutt i alle komplekser. Forholdstallene som ser store ut (0,89 for `filled_c4`,
0,44 for `two_cells`) er nøyaktig de degenererte parene der `harm` er avrundingsstøy; det er
dokumentert som en **tilstramming**, ikke en lemping (se §8.2).

### 2.3 Kontroller

| Test | Måling | Dom |
|---|---|---|
| **A7** ren gradient `f = B1ᵀφ` (5 komplekser) | grad 1,000000, curl 0,0, harm 0,0 i alle | **ACCEPT** |
| **A8** injisert sykel på `ring4` | harm 1,000000, divergens 0,0 | **ACCEPT** |
| **A8** injisert sykel rundt hullet i `grid_4x4_hole` | harm **0,667**, curl **0,333**, divergens 0,0 | **REJECT** (min forventning) |
| **A9** blanding `f = B1ᵀφ + 0,7·c` | relativ feil 2,4e-16 (grad) og 7,3e-15 (sykel) | **ACCEPT** |
| **A10** samme kantvektor, to komplekser | `ring4`: harm 1,000000; `filled_c4`: curl 1,000000 | **ACCEPT** |
| **A11** relabeling + orienteringsflipping, 5 seeds × 3 komplekser | Betti uendret; maks normavvik 1,2e-15 | **ACCEPT** |

**A8-rejecten er det viktigste resultatet i F1a.** En divergensfri sykel er ikke automatisk
harmonisk. Det riktige utsagnet er

```
ker(div) = im(d1) ⊕ H
```

og projeksjonen av en gitt sykel på de to delene avhenger av komplekset og av indreproduktet.
På en ren graf (ingen 2-celler) faller `im(d1)` bort, og Steg 9s «sirkulasjon = ker(div) = harmonisk»
er riktig. På et gitter med fylte flater er den **feil**: en sykel rundt et hull er 2/3 harmonisk og
1/3 koeksakt i det konkrete tilfellet. Det er en korreksjon til den intuitive lesningen av Steg 9
§2, ikke til regnestykket der (som var på en trekant uten flater).

### 2.4 Indreproduktet er en reell representasjonsbeslutning

`ring4` med `w = (1,2,3,4)` på kantene, samme sykel `c = (1,1,1,1)` i kanonisk orientering:

| indreprodukt | grad | curl | harm |
|---|---|---|---|
| `G1 = I` | 3,7e-32 | 0,0 | **1,000000** |
| `G1 = diag(w)` | **0,232** | 0,0 | **0,768** |

Begge dekomponerer eksakt og er ortogonale (residual 0,0; ortogonalitet 1,6e-16). Men *andelen* som
klassifiseres som gradient vs. harmonisk endres med 23 prosentpoeng. Utsagnet «denne strømmen er ren
sirkulasjon» er altså ikke veldefinert før indreproduktet er valgt. Det er nøyaktig det kortet
etterspør i F1b («vektet AQUAL-fluks må ha konsistent konstitutiv lov/vektet indreprodukt»).

---

## 3. F1b — hva EFC-gridartefaktene faktisk inneholder

### 3.1 Inventar (31 filer, pinnet)

| Spørsmål | Svar | Bevis |
|---|---|---|
| Per-node potensial `Φ` committet? | **NEI** | ingen `phi`-nøkkel i `matrix_*.json`; ingen `.npz`/`.npy` i treet; `field_sha256` er det eneste sporet av feltet |
| Retningsbestemt kantfluks committet? | **NEI** | bare radiale binned-størrelser (`C`, `g1/g2`, fluks per skall) |
| Tidsserie? | **NEI** | én stasjonær løsning per konfigurasjon |
| Uavhengige realiseringer? | **NEI** | N=21/31/41 × edge/face × normalized/legacy er deterministiske varianter av samme solver på samme topologi |
| Kan potensialet regenereres? | **JA, eksakt** | se §3.2 |

**Grid, enheter, operator, rand** (fra den pinnede posten og `REPORT.md` §2):

- Gitter: kubisk, `N = 21/31/41` noder per akse; `h = 20/(N−1)` i armen (fast fysisk domene 20).
- Enheter: **dimensionløse kodeenheter**; ingen SI-mapping er påstått noe sted.
- Operator, `edge`: `w_ij = μ(|Φ_i − Φ_j|/(a0·h))` — kant-retningsbestemt argument.
- Operator, `face`: `w_ij = μ(|½(∇Φ_i + ∇Φ_j)|/a0)` — **per kant**, fra node-sentrerte gradienter.
- Rand: Dirichlet-skall `Φ = 0` for `r > r_max − 1,5h`; ytterflatene er avkuttet, ikke pinnet.
- `μ`-gulv: `1e-6` (numerisk, fra `MU_FLOOR`); målt `w ∈ [1e-6, 0,99]`.

**Skillet kortet ba om:** de «numeriske face-stensilene» i KT6-operatoren er **ikke** topologiske
2-celler. `face`-modus regner en kantvekt fra gjennomsnittet av to node-gradienter; den bruker
ingen flate som integrasjonscelle. Topologisk er gitteret likevel et kubisk CW-kompleks med
25 200 flater og 8 000 kuber ved N=21 — men operatoren rører bare kanter.

### 3.2 Regenerering: potensialet er reproduserbart

| N | modus | `field_sha256` | lik pinnet | tid |
|---|---|---|---|---|
| 21 | edge | `cd436aba…` | **JA** | 6,6 s |
| 21 | face | `45e57e7d…` | **JA** | 6,9 s |
| 31 | edge | `4d72cd32…` | **JA** | 86,6 s |
| 31 | face | `1d0b6b44…` | **JA** | 95,1 s |

Dette er en byte-nivå-identitet mot det pinnede manifestet, ikke en «ligner». Det er det som gjør
F1c mulig uten å committe feltet til repoet.

### 3.3 Nullarm: avledet fluks, ikke målt strøm

Fluksen er definert som `j_e = w_e·(Φ_head − Φ_tail)` i kanonisk orientering. Den er **avledet**;
den er ikke målt, ikke en tidsserie, og ikke en uavhengig observabel.

| Størrelse | N=21 edge | N=21 face | N=31 edge | N=31 face |
|---|---|---|---|---|
| `max|j − w⊙dΦ|` | 0,0 | 0,0 | 0,0 | 0,0 |
| grad-andel, `G1 = I` | 0,9996523 | 0,9984873 | 0,9997018 | 0,9985547 |
| **koeksakt andel, `G1 = I`** | **3,48e-4** | **1,51e-3** | **2,98e-4** | **1,45e-3** |
| koeksakt andel, `G1 = diag(1/w)` | 4,21e-4 | 2,48e-3 | 3,68e-4 | 2,43e-3 |
| ren-gradient-kontroll (`dΦ`) | 1,000000 | 1,000000 | 1,000000 | 1,000000 |
| `div` av koeksakt del | **0,0** | **0,0** | **0,0** | **0,0** |
| `div` av gradient-del | 23,27 | 23,27 | 22,17 | 22,30 |

**B5 og B7 er REJECT.** Den forhåndsregistrerte forventningen var at AQUAL-fluksen er en ren
gradient (`j ∈ im(B1ᵀ)` innen 1e-8) og at både curl- og harm-andelen er null. Målt:
harm-andelen er **null** (som topologien krever, se nedenfor), men den koeksakte andelen er
**ikke** null — relativ norm 1,9 % (edge) / 3,9 % (face), altså 0,035 %/0,15 % av energien.

**Hva som faktisk gjelder (post-hoc, merket DERIVED):** den ikke-lineære konduktansen gjør at
`j = w⊙dΦ` ikke er en eksakt 1-form. Det er den diskrete motsvarigheten til at
`∇×(μ(|∇Φ|/a0)∇Φ) ≠ 0`. Den koeksakte delen er per konstruksjon divergensfri, så hele kildeleddets
divergens ligger i gradient-delen. Fluksen er en **metrisk gradient** — `♯_G` av den eksakte formen
`dΦ` med `G = diag(1/w)` — ikke et eksakt vektorfelt. Det er en strukturell identitet, ikke en
ny fysisk størrelse.

**Ingen harmonisk kanal:** det fylte boksen er kontraktil (`β1 = β2 = 0`, målt i F1a både på 4³ og
21³). Derfor er `H = {0}` og den harmoniske andelen er eksakt null ved alle N og begge operatorer.
De pinnede EFC-feltene **kan ikke bære** en ikke-gradient komponent av harmonisk type. Det er et
representasjonsutsagn om dataene — ikke et utsagn om hva som er fysisk mulig.

### 3.4 Hva som mangler, og hva det blokkerer

Manglende rådata, navngitt:

1. **Per-node `Φ` er ikke committet.** Reproduserbart fra pinnet kode (verifisert), men ikke
   tilgjengelig uten å kjøre solveren.
2. **Ingen retningsbestemte kantflukser som data.** De finnes bare som avledning fra `Φ`.
3. **Ingen tidsserier.** Ingen `Φ(t)`, ingen `j(t)`.
4. **Ingen uavhengige realiseringer.** N/operator/kilde-kombinasjonene er varianter av én
   deterministisk løsning.

Konsekvens: F1d kan ikke kjøres på EFC-data. F1c kan kjøres på `Φ`, men bare som en
skalarfelt-filtrering — se §4.

---

## 4. F1c — persistenthomologi

### 4.1 Filtreringskartet

```
F(σ) = max over hjørnene i σ av skalaren s
rekkefølge: F stigende → dimensjon stigende → deterministisk nøkkel
```

Cubical lower-star. Randceller kommer før eller samtidig med cellen, så kartet er monotont.
Alle tall under er på skalarer normalisert til `[0,1]` innenfor hvert felt.

### 4.2 Kalibrering

| Test | Måling | Terskel | Dom |
|---|---|---|---|
| **C1** tie-break-permutasjon (5 seeds, pinnet N=21-snitt) | bottleneck H0 = 0,0, H1 = 0,0 i alle | 0 | **ACCEPT** |
| **C2** syntetisk ring, 64² | lengste H1 = **0,517** | ≥ 0,50 | **ACCEPT** |
| **C3** glatt tilfeldig felt (Gaussian σ=2), 64² | lengste H1 = **0,396** | ≤ 0,25 | **REJECT** |

**C3-rejecten er viktig og skal ikke bortforklares.** Subnivåmengdene til et glatt tilfeldig felt
danner mange lukkede nivåkurver, og de gir langlivede H1-klasser. En «tom» H1 i et EFC-felt ville
derfor *ikke* i seg selv være informativ, med mindre feltet er glattere enn støyen. Det er en direkte
begrunnelse for kortets eget forbud mot hulroms-/faseidentifikasjon fra Betti alene.

### 4.3 De pinnede EFC-feltene

| Test | Måling | Dom |
|---|---|---|
| **C4** N=21 mot N=31 (samme fysiske domene) | H0 bottleneck 0,0; H1 bottleneck 0,0; **begge H1-diagrammer har 0 positive intervaller** | `STABIL (VAKUØS)` |
| **C5** full boks mot 80 % beskjæring | H0 0,0; H1 0,0; begge trivielle | `STABIL (VAKUØS)` |
| **C6** åpen skive mot periodisk torus, samme skalarer | åpen: 400 H1-intervaller, 0 essensielle; torus: 442 intervaller, **2 essensielle** (β1 = 2) | `MÅLING` |
| **C7** 3D, 11³ subsample | H0: 1 331 intervaller, 0 positive; H1: 2 300, 0 positive; H2: 1 000, 0 positive | `MÅLING` |

**Lesningen er ikke «stabilt». Den er «tomt».** Potensialet har nøyaktig én komponent: hvert
subnivå er kontraktilt, ved begge oppløsninger, både i 2D og i 3D. Det er den ærlige grunnen til at
C4 og C5 gir avstand 0 — ikke at metoden er robust. En vakuøs sammenligning er ikke evidens for
stabilitet, og den er merket som sådan i `out/f1c.json`.

C6 viser det andre poenget: **randvilkåret endrer topologien**. Samme skalarfelt på en åpen skive
gir β1 = 0; på en torus gir det β1 = 2. Ethvert Betti-tall er derfor BC-avhengig, og kan ikke
rapporteres uten å oppgi komplekset.

---

## 5. F1d — celleinferens

**EFC-delen: BLOCKED.** Kriteriet i `PREREG.md` §5.1 var minst to *selvstendige*
kantstrøm-realiseringer (ulike datasett, tidsvinduer eller dynamiske baner). Inventaret i §3.1
viser at det ikke finnes noen. Det erstattes ikke av syntetiske realiseringer i den rollen.

**Instrumentkalibrering (syntetisk, 6×6-grid, 5 hold-out-topologier, likt budsjett):**

| Arm | M0 gradient | M1 sann celle | M2 tilfeldig celle | M1-gevinst | Dom |
|---|---|---|---|---|---|
| ren gradient (α = 0) | 0,03295 | 0,03264 | 0,03267 | **0,93 %** | **ACCEPT** (≤10 %) |
| gradient + sirkulasjon (α = 0,5) | 0,10363 | 0,02770 | 0,10349 | **73,3 %** | **ACCEPT** (≥50 %) |

Parameterbudsjett: M0 = 35, M1 = 36, M2 = 36 → cellen legger til **nøyaktig én** parameter.
Den tilfeldige cellen gir 0,13 % gevinst, altså er gevinsten i M1 knyttet til den *riktige* cellen,
ikke til den ekstra parameteren.

Kalibreringen sier hva instrumentet kan: det skiller en ekte sirkulasjon fra en ren gradient med
ett parameters påslag. Den sier **ingenting** om EFC, og den kan ikke brukes som evidens for at
celler «finnes» i EFC.

---

## 6. Domtabell

| Id | Test | Målt | Dom |
|---|---|---|---|
| A1 | `∂∂ = 0` eksakt, 9 komplekser | 0 | ACCEPT |
| A1b | `∂∂ = 0` eksakt, 21³ | 0 | ACCEPT |
| A2 | Betti mot kjent topologi | 9/9 | ACCEPT |
| A3 | Euler-identitet | 9/9 | ACCEPT |
| A4 | Hodge-rekonstruksjon | ≤ 1,0e-16 | ACCEPT |
| A5 | Ortogonalitet | ≤ 2,4e-16 (abs.) | ACCEPT |
| A6 | `dim H = β1` | 7/7 | ACCEPT |
| A7 | Ren gradient (nullkontroll) | curl = harm = 0 | ACCEPT |
| A8 | Injisert sykel | ring 1,000; gitter m/ hull 0,667 | **REJECT** |
| A8b | Sykel vs. harmonisk | 1/3 koeksakt på gitter m/ hull | MÅLING |
| A9 | Blanding | feil ≤ 7,3e-15 | ACCEPT |
| A10 | Representasjonsskillet | 100 %/100 % | ACCEPT |
| A11 | Relabeling/orientering | 5×3, avvik ≤ 1,2e-15 | ACCEPT |
| A12 | Vektet indreprodukt | 23/77 mot 0/100 | MÅLING |
| B1 | Per-node `Φ` i git | NEI | funn |
| B2 | Kantfluks i git | NEI | funn |
| B3 | Tidsserie / uavhengige realiseringer | NEI | funn |
| B4 | Regenerering mot pinnet hash | 4/4 eksakt | ACCEPT |
| B5 | Fluks i `im(B1ᵀ)` | nei: 1,9 %/3,9 % relativ | **REJECT** |
| B6 | `β1 = β2 = 0` for boksen | ja | ACCEPT |
| B7 | `θ_harm = θ_curl = 0` | harm 0; koeksakt ≠ 0 | **REJECT** |
| B8 | To indreprodukter | se §3.3 | MÅLING |
| C1 | Tie-break-invarians | 0,0 | ACCEPT |
| C2 | Syntetisk ring | 0,517 | ACCEPT |
| C3 | Syntetisk glatt felt | 0,396 | **REJECT** |
| C4 | Oppløsning N=21/31 | 0,0 — vakuøs | STABIL (VAKUØS) |
| C5 | Randbeskjæring | 0,0 — vakuøs | STABIL (VAKUØS) |
| C6 | Skive mot torus | β1 0 mot 2 | MÅLING |
| C7 | 3D, H0/H1/H2 | alle 0 positive | MÅLING |
| D1 | Kalibrering, ren gradient | 0,93 % | ACCEPT |
| D2 | Kalibrering, sirkulasjon | 73,3 % | ACCEPT |
| D3 | Budsjett | +1 parameter | ACCEPT |
| F1d | EFC-celleinferens | ingen realiseringer | **BLOCKED** |

---

## 7. Hva dette ikke sier

- Det sier **ikke** at EFC har eller ikke har sirkulasjon. Det sier at de pinnede artefaktene ikke
  kan bære en harmonisk komponent, og at den avledede AQUAL-fluksen har en liten koeksakt del.
- Det sier **ikke** at celler er nødvendige eller unødvendige i EFC. F1d er blokkert.
- Det sier **ikke** at Betti-tall er stabile. C6 viser at de avhenger av randvilkåret, og C3 viser
  at glatt støy gir langlivede H1-klasser.
- Det sier **ikke** at den koeksakte andelen er fysisk. Den er en egenskap ved den diskretiserte
  effektive operatoren, målt under to indreprodukter.
- Det sier **ikke** noe om EFC-ontologien. Gridet er modell-primitiv; alle utsagn her er om
  representasjonen.
- **Nyhet er ikke vurdert.** Bare de to referansene kortet oppgir (Hoppe/Schaub 2024, Bodnar et al.
  2021) er lest, og ingen av dem er sammenlignet med resultatene her. «Kjent Hodge-splitt på graf
  er baseline» er tatt som gitt.

---

## 8. Begrensninger, avvik og rettelser

### 8.1 Begrensninger

1. `VERIFIED` er ikke brukt: ingen ekstern part har kjørt koden.
2. Poolen er ikke brukt (se §1.3); kjøringen er lokal og lett.
3. Ingen commit: kortet har scratch-arbeidsområde, og `/opt/agent-work/EFC` er lesekopien som ikke
   skal skrives til. Leveransen er filene i dette arbeidsområdet + `MANIFEST.json`.
4. Persistensreduksjonen bruker GF(2). Det er standard for paring og gir riktig diagram; det er
   ikke en homologiberegning over ℤ.
5. `μ`-gulvet (`1e-6`) påvirker vektene og dermed de vektede normene i B8.
6. F1b/F1c hviler på at solveren er deterministisk. Det er verifisert for fire konfigurasjoner
   (hash-identitet), ikke for alle.

### 8.2 Rettelser underveis (alle før noen dom ble satt)

| # | Feil | Rettelse | Effekt på terskler |
|---|---|---|---|
| 1 | Testvektorene i A8/A10 var `(1,1,1,1)` på kanter som var kanonisert til `(min,max)`; det er ikke en sykel (`B1c = (−2,0,0,2)`) | bygget sykler fra vertex-lister med fortegn | ingen — testen ble rettet, ikke terskelen |
| 2 | Ortogonalitetsforholdet er udefinert når én komponent er avrundingsstøy (gav 0,89) | la til absolutt normalisering `|<a,b>|/‖f‖²`, som er **strengere**, og krevde begge der begge er velkondisjonerte | tilstramming, ikke lemping |
| 3 | Bottleneck-matcingen krevde at også hjørnepunktene til D2 ble matchet, så essensielle punkter gjorde avstanden ∞ | riktig formulering: match alle D1-punkter, krev at umatchede D2-punkter kan gå til diagonalen | ingen |
| 4 | Bitmaske-kolonner ble `numpy.int64` og overflowet ved skift > 63 | eksplisitt `int(...)` | ingen |

Ingen forhåndsregistrert terskel er endret. A8b, B8 og «VAKUØS»-merkingen er **tilleggsmålinger**
skrevet etter at tallene forelå, og er merket som sådanne.

### 8.3 Avvik fra kortteksten

- Kortet sier «ingen installasjon». Ingen installasjon er gjort i denne omgangen (gudhi/ripser ble
  installert på .14/.11/.12 **før** dette kortet ble tatt ut av triage, på Mortens ord; de er ikke
  brukt her).
- Kortet sier «.14 foretrukket via eksisterende scheduler». Poolen kunne ikke brukes i dag, se §1.3.
- Kortet ba om commit/hash. Det finnes ingen commit; hash av alle leverte filer ligger i
  `MANIFEST.json`, og kildepinnene er git-commit + sha256.

---

## 9. Filer

| Fil | Innhold |
|---|---|
| `PREREG.md` | forhåndsregistrering, skrevet før kjøring |
| `lib_chain.py` | kjede-komplekser, GF(p)-rang, Hodge, transformasjoner |
| `f1a_chain_complex.py` | F1a-batteriet |
| `f1b_efc_artifacts.py` | inventar, regenerering, avledet fluks |
| `f1c_persistent.py` | cubical lower-star, GF(2)-reduksjon, bottleneck |
| `f1d_inference.py` | blokkering + instrumentkalibrering |
| `make_manifest.py` | hasher, pinner, miljø, ressursbruk |
| `out/f1a.json`, `out/f1b.json`, `out/f1c.json`, `out/f1d.json` | maskinlesbare resultater |
| `out/fields/*.npz`, `out/fields/matrix_*.json` | regenererte, hash-verifiserte felt |
| `MANIFEST.json` | alle fil-hasher, kildepinner, ressursbruk |
