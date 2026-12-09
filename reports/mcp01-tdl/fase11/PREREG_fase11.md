# PREREG — MCP-01/02 TDL fase 1.1

Kort: `t_3f251f83` · Forfatter: researcher (Opus-hatt) · Dato: 2026-12-08
Forgjenger: fase 1 (`t_ae885840`, PR #726, ikke fagfellekontrollert) og T1–T4
(`t_f1cfb3ee`, PR #725).

Denne fila er skrevet **før** noen måling i fase 1.1 er kjørt. Den er hashet
(`SHA256SUMS`, `MANIFEST.json`) og skal ikke endres etter at testene er kjørt.
Endres en terskel, en split eller en prediksjon etter at et resultat
foreligger, er det en **ny** forhåndsregistrering (v2) med egen hash — ikke en
retting i denne.

Hver prediksjon er merket `BLIND` eller `IKKE-BLIND` med det kjente tallet.
Det er ikke pynt: fase 1 leverte allerede fire tall, og en «prediksjon» som
bare gjentar dem er ikke en test.

---

## 0. Pinner og forutsetninger

| Størrelse | Verdi |
|---|---|
| EFC `main`-head ved start | `e45c777cfc759842d39b662684e174b29e925ff9` |
| Fase 1 `PREREG.md` sha256 | `bab1af4a41f823634d45953355ce0dbc0292a546d1597a2867ee2585122eb525` |
| Fase 1 `f1c_persistent.py` sha256 | `7e7f5de164705672a8f72216aa86ce9eb3ad6d88b25cf5d642fe281515d463cb` |
| Fase 1 `lib_chain.py` sha256 | `f517de54715c8c98bb5532d068c5f25d9d972d510e9769416505578e5a941390` |
| Pinnet felt `field_edge_N21.npz` sha256 (φ) | `cd436abaf5dc7dc25c88a61e2098c5f50cbf7c69a6530d66cbdce9941aef3cfb` |
| Pinnet felt `field_face_N21.npz` sha256 (φ) | `45e57e7d13648eb6ea02286da3fd3846b797c2d9267a495e5fbdac6e95709d7d` |
| Pinnet felt `field_edge_N31.npz` sha256 (φ) | `4d72cd32bdf927045357171ccd4f220782af7ee7f25df954bb0db2497d29ef94` |
| Pinnet felt `field_face_N31.npz` sha256 (φ) | `1d0b6b4465a1bd9454bd4535e72cabc53574b34259423b4b4fe372e8a5d8cb4a` |
| Løser | `pipelines/efc/native_v2_graph/reconciliation/harness/controlled_matrix.solve_field` |
| Konstitutiv lov | `kernel/aqual.py:15-25` — `μ(x) = x/√(1+x²)` |
| μ-gulv | `controlled_matrix.MU_FLOOR = 1e-6` |

**Premissregister (kort).** Objektet er *kandidatrepresentasjonen* «Graph-AQUAL
på kubisk gitter med løst potensial», ikke EFCs ontologi. Forklaringsretning:
kildens egen (EF og S co-primære over ett pre-geometrisk potensial) — men
arbeidet her er **ikke** en utledning fra den retningen; det er en
representasjonsanalyse av en låst diskret løser. Fluksen `j` er `DERIVED` fra
den dokumenterte konstitutive loven på det løste potensialet, **ikke** en målt
strøm og **ikke** en tidsserie. Regime: statisk, ikke-relativistisk, gitter med
dimensjonsløse kodeenheter; ingen SI-mapping påstås.

**Hva dette arbeidet ikke kan si noe om.** Om EFC er sann. Om
kontinuumsgrensen finnes. Om celleinferens virker på virkelige data. Alle
resultater er egenskaper ved representasjonen og instrumnentet, jf.
`efc-premise-default` («Når artefaktet ikke matcher ontologien»).

---

## 1. Punkt 1 — rett persistent homologi

### 1.1 Hva som er kjent før denne kjøringen

Fase 1 målte `longest_H1 = 0.396106` på den glatte negative kontrollen
(`gaussian_filter(N(0,1), σ=2.0)`, 64², seed 20261208, min-max-normalisert) mot
en forhåndsregistrert terskel `0.25`, og merket C3 `REJECT`. Det er et kjent
tall. Alt nedenfor er formulert for å avgjøre **årsak**, ikke å gjenta tallet.

### 1.2 H1.1 — implementasjonsriktighet (BLIND, dette er den blinde testen)

**Test.** For hvert felt og hvert nivå `t` i filtrasjonen: la `A(t)` være antall
levende H1-intervaller fra persistensalgoritmen, og la
`β₁(t) = β₀(t) − χ(t)` der `χ(t) = V(t) − E(t) + F(t)` telles på subnivåkomplekset
og `β₀(t)` finnes med union-find. (β₂ = 0 for alle ekte subnivåmengder av et
rektangel; begrunnelsen står i rapporten.)

**Kriterium.** `A(t) = β₁(t)` for **alle** nivåer, på alle felt, med
heltallslikhet. Ingen toleranse.

**Utfall.** `PASS` ⇒ persistensimplementasjonen er riktig på disse feltene, og
C3-avvisningen kan ikke skyldes koden. `FAIL` ⇒ implementasjonsfeil; da er
C3-avvisningen en reell defekt og alle persistensresultater i fase 1.1 er
u gyldige til feilen er rettet.

Dette er en *uavhengig algoritme* (Euler-karakteristikk + union-find), ikke en
andre implementasjon av samme reduksjon. Den deler ingen kodevei med
persistensreduksjonen.

**Prediksjon (BLIND):** PASS på alle fire felt. Begrunnelse: filtrasjonen er
lower-star med `F(cell) = max` over hjørnene, og den er allerede validert mot
kjent topologi i F1a (Betti 9/9). Feiler den, er det en ekte overraskelse og
skal rapporteres først.

### 1.3 H1.2 — hvorfor 0.396 ikke er en feil (mekanismetest, BLIND)

**Test.** To felt på samme 64²-rutenett, samme normalisering:

- `smooth` = GRF med σ = 2.0 (som i fase 1),
- `white`  = iid N(0,1), ingen glatting.

**Prediksjon (BLIND):** `longest_H1(white) < 0.10 < 0.25 < longest_H1(smooth)`.

**Mekanisme som prediksjonen bygger på (skrevet før måling).** For lower-star på
et 2D-rutenett blir en H1-klasse født i et sadelpunkt og drept når 2-cella
(flaten) inne i hullet fylles, dvs. ved maksimumsverdien innenfor hullet. I et
glatt korrelert felt ligger de to verdiene langt fra hverandre (sadel ~0.5,
topp ~1.0 i normaliserte enheter) — derfor er persistensen stor. I et
ukorrelert felt ligger de én node fra hverandre, og persistensen går mot null.
Altså: **en glatt flate skal gi *større* H1-persistens enn støy, ikke mindre.**
Terskelen 0.25 var formulert som om det motsatte gjaldt.

**Hva dette ikke er.** Dette er ikke en ny terskel som redder et resultat. Det
er en *retningstest* på mekanismen. Går den feil — dvs. hvit støy gir lengre
persistens enn glatt felt — er mekanismen over feil, og da er 0.396 et funn om
implementasjonen, ikke om kontrollen.

### 1.4 H1.3 — kalibrering mot ensemble (IKKE-BLIND for 0.396; BLIND for båndet)

**Test.** Bygg et ensemble på 32 glatte GRF-felt med σ = 2.0 og **andre seeds**
enn 20261208. Rapporter `mean`, `sd`, 5 %- og 95 %-kvantil for `longest_H1`.

**Prediksjon (BLIND):** `0.396` ligger innenfor `mean ± 2·sd`.
**Prediksjon (BLIND):** `mean ∈ [0.30, 0.48]`, `sd ∈ [0.02, 0.10]`.

**Status: kalibrering, ikke blind test.** 0.396 er kjent på forhånd; testen
spør om tallet er typisk for ensemblen sin, ikke om det er «sant». Det står
eksplisitt her fordi en terskel som flyttes etter et resultat er en ny
hypotese (R6), og denne fila er stedet der det skal stå.

**Ny kontrollformulering (erstatter fast terskel 0.25).** En detektor for
«struktur» skal ikke testes mot et fast tall på en normalisert skala, men mot
*ensemblen sin egen fordeling*: et felt regnes som strukturfritt når
`longest_H1` ligger innenfor ensemblets 5–95 %-bånd. Fast terskel er bare
gyldig når den er utledet fra ensemblet først.

### 1.5 H1.4 — gudhi (BLIND, men **blokkert** i denne kjøringen)

`gudhi` finnes ikke på Hermes, og fase 1.1 kan ikke bruke regnepoolen (se §6).
Sammenligningen er derfor skrevet som en pool-jobb
(`reports/mcp01-tdl/pool_persistens.py`, `krever: ["gudhi"]`) og er **ikke
kjørt**. Kravet når den kjøres:

- Konvensjonsmappingen skal være skrevet ned i skriptet: gudhi
  `CubicalComplex(top_dimensional_cells=·)` er **upper-star**, mens vi vil ha
  lower-star på nodeverdier. Mappingen er `−s` med `+inf`-kant, og
  celle-til-piksel-indekseringen skal dokumenteres eksplisitt (gudhis
  `dimensions`-argument teller celler, ikke noder — off-by-one er den klassiske
  fellen).
- Krav: `bottleneck(diagram_egen, diagram_gudhi) = 0` for H0 og H1 på alle
  felt. Avvik skal **forklares** (konvensjon, tie-break, dimensjonsrekkefølge),
  ikke bare måles.
- Inntil den er kjørt, er status for H1.4 `IKKE KJØRT` og persistensresultatene
  merkes `egen implementasjon, verifisert mot uavhengig algoritme (H1.1) — ikke
  mot gudhi`.

---

## 2. Punkt 2 — kantfluks-realiseringer

### 2.1 Operator og konstitutiv lov (med proveniens)

- Løser: `∇·(μ(|∇Φ|/a₀) ∇Φ) = 4πG ρ` diskretisert på kubisk gitter med
  dempet Picard, `controlled_matrix.solve_field` (uendret, gjenbrukt).
- Konstitutiv lov: `μ(x) = x/√(1+x²)`, `pipelines/efc/native_v2_graph/kernel/aqual.py:15-25`.
- To operatorer, som i den pinnede matrisen (`controlled_matrix.py:7-10`):
  - `edge`: `w_e = μ(|Φ_i−Φ_j|/(a₀h))` (DOI 31348411 eq. 4/6),
  - `face`: `w_e = μ(|½(grad_i+grad_j)|/a₀)` (KT6, sammenslått kjerne).
- Fluks: `j_e = w_e·(Φ_j−Φ_i)/h`. Dette er **den konstitutive loven anvendt på
  det løste potensialet**. Det er ikke et statisk potensial omdøpt til «målt
  strøm»: `j` er definert av `w`, som er definert av `∇Φ`; det er en 1-kokjede
  med retning, ikke en skalar. Men det er en **statisk** størrelse, og den
  merkes `DERIVED`, ikke `MEASURED`.

### 2.2 Realisasjonene (16 stk, låst split)

Felles: `box_side = 20.0`, `G_eff = 1.0`, `M = 50.0`, `N = 21`,
`boundary_margin = 1.5`, `max_iter = 500`, `tol = 1e-4`, `damping = 0.3`
(pinnede verdier).

| Akse | Verdier |
|---|---|
| Kilde | `centred` (kule i origo), `offcentre` (kule i (3.5,0,0)), `dipole` (to kuler ±4 langs x, masse M/2 hver), `eight` (åtte kuler, radius 6, masse M/8) |
| Regime | `a0 = 2.0` (dyp-MOND-side), `a0 = 0.5` (newtonsk side) |
| Operator | `edge`, `face` |

Kilder og regime krysses → 4·2·2 = **16 realisasjoner**.

**Split (låst, kildenavn-holdt-ut):**

- **Treningssett (8):** `centred` og `offcentre` × begge `a0` × begge operatorer.
- **Testsett (8):** `dipole` og `eight` × begge `a0` × begge operatorer.

Testsettet er låst: det brukes **én** gang, etter at modellvalget er ferdig, og
ingen parameter velges ved å se på det. Kildene i testsettet har en annen
symmetri enn treningssettet (dipol: `∇μ ∦ ∇Φ` overalt; åtte kuler: åtte
separatriser), så en modell som bare har lært kulegeometri skal feile der.

**Randeffekt-variantene (4, rapporteres separat, aldri brukt til tilpasning):**
`margin = 3.0` (Dirichlet-skall lenger inn) og `Neumann + énpunkts gauge`
(`boundary` = én node) × `centred`/`dipole` × `edge`. Disse er
*robusthetssjekker*, ikke treningsdata.

**Seed:** kildeposisjonene er deterministiske; ingen tilfeldighet i løseren.
`numpy`-seed 20261208 settes globalt for reproduksjon.

### 2.3 Prediksjoner (BLIND)

- **P2a.** Alle 16 realisasjoner konvergerer (`converged = True`) med
  `final_change < 1e-4` innen 500 iterasjoner.
- **P2b.** `dipole` og `eight` gir `mu_mean` lavere enn `centred` ved samme
  `a0` (mer masse nær hverandre ⇒ større gradienter ⇒ lavere μ i snitt)?
  **Nei — dette er ikke forutsigbart nok, og strykes som prediksjon.** Det
  rapporteres som måling. (Skrevet inn her fordi en halvgjettet prediksjon i et
  forhåndsregister er verre enn ingen.)
- **P2c.** Fluksen er ikke divergensfri: `max|∇·j|/max|j| > 0.5` i alle
  realisasjoner. (Fase 1: 1.70 og 1.69 ved N=21 — dette er en *kopi* av et
  kjent tall, merket IKKE-BLIND, men den testes på nye konfigurasjoner.)

---

## 3. Punkt 3 — den koeksakte resten

**Definisjon (låst).** `j` projiseres på `im(d0)` i det euklidske indreproduktet
med `grad_fit_sparse(B1, j, w=None)` (samme funksjon som fase 1).
`coexact_fraction = 1 − grad_fraction`. En andre projeksjon med vektet
indreprodukt `w = 1/w_e` rapporteres ved siden av, fordi den konstitutive
loven impliserer en metrikk der `j` er eksakt per konstruksjon — den
euklidske andelen er altså ikke en egenskap ved `j` alene, men ved `j` *og*
valg av indreprodukt. Det skal stå i hver tabell.

**Test.** `N ∈ {15, 21, 31}` ved fast `box_side = 20` (samme fysikk, `h`
varierer), `a₀ = 2.0`, `M = 50`, `r_source = max(2.0, 1.2h)`, begge operatorer,
både `centred` og `dipole`.

**Prediksjoner (BLIND):**

- **P3a (symmetrisk, går mot null).** `centred`: `f(N)` avtagende i `N` for
  begge operatorer, med tilpasset eksponent `p` i `f ∝ h^p`, `p ∈ [0.5, 3.0]`.
  Begrunnelse: ved sfærisk symmetri er `∇μ ∥ ∇Φ`, så `∇×(μ∇Φ) = ∇μ × ∇Φ = 0` i
  kontinuum. Resten er da ren diskretisering (gitteranisotropi + trunkert
  rand) og skal gå mot null.
- **P3b (asymmetrisk, stabil).** `dipole`: `f(N)` går mot en **ikke-null**
  konstant; relativ endring `|f(31)−f(21)|/f(21) < 0.30`. Begrunnelse: for en
  dipol er `∇μ ∦ ∇Φ`, så `∇μ × ∇Φ ≠ 0` også i kontinuum. Resten er da fysikk
  i representasjonen, ikke artefakt.
- **P3c.** `f_face > f_edge` ved samme `N` og samme kilde.
- **P3d (gulvet er ikke årsaken).** Andelen av fluksens L2-norm som ligger på
  kanter med `w = MU_FLOOR` er `< 1e-4`. Begrunnelse: `w = 1e-6` betyr
  `μ` klippet der `μ ≈ x < 1e-6`, og der er `|j| ≈ x²a₀h`, dvs. forsvinnende.

**Ingen fysisk tolkning** av `exact_fraction` gis før P3a/P3b er avgjort. Er
P3a sann og P3b sann, er «fluksen er ikke en gradient» et utsagn om
*asymmetriske konfigurasjoner*, ikke om EFC.

---

## 4. Punkt 4 — tidsserier

**Protokoll (ingen ny lov konstrueres).** Søk i korpuset etter en dokumentert
dynamisk lov for `Φ` eller `j` som gir en tidsserie:

1. `git grep -n -i -E "(∂_t|d/dt|\\bphi_?dot|time.?dependent|retard|wave equation|relaxation dynamics|evolution)"` i `pipelines/`, `src/`, `theory/`, `docs/notes/`.
2. `git grep -n -i "time_series\\|timeseries\\|trajectory\\|tidal.*step"`.
3. Les `reconciliation/00-PROTOCOL-FROZEN.md` og løserens docstringer: er
   Picard-iterasjonen en dynamikk eller en fikspunktiterasjon?

**Prediksjon (BLIND):** ingen dokumentert dynamisk lov i disse kildene.
Picard-iterasjonen er en fikspunktiterasjon mot `∇·(μ∇Φ)=4πGρ`, ikke en
tidsintegrasjon; iterasjonstellingen er ikke fysisk tid.

**Utfall:** finnes ingen lov, rapporteres punkt 4 som `BLOKKERT` med den
faktiske søkelisten og treffene — en måling av fravær i de inspiserte filene,
ikke en påstand om at loven ikke finnes i verden (R3). **Det oppfinnes ingen.**

---

## 5. Punkt 5 — F1d på realisasjonene

### 5.1 Oppgave (låst)

For hver realisasjon: velg **20 % av kantene** som hold-out (deterministisk,
`seed = 20261208 + realisasjonsindeks`). Modellene får de observerte 80 % og
skal forutsi `j` på de 20 %.

Armene, med **samme budsjett** der det er mulig:

| Arm | Basis |
|---|---|
| **G** (graf) | `im(d0)` — eksakt-gradient-basis (potensialet er ukjent, fitter på observerte kanter) |
| **C_all** (alle kandidatsykler) | `im(d0)` + hele 2-celle-rommet (tak, ikke et budsjett) |
| **C_K** (sparsomt inferert) | `im(d0)` + `K` 2-celler valgt ved greedy OMP på **treningsrealisasjonene** |
| **C_rand** (nullarm) | `im(d0)` + `K` tilfeldige 2-celler, `K` likt, seed låst |

`K ∈ {1, 4, 16}`. Utvalget i `C_K` gjøres **én gang** på treningssettet
(gjennomsnittlig `|⟨j_coex, φ_face⟩|` over de 8 treningsrealisasjonene), fryses,
og brukes uendret på testsettet.

**Metrikk:** relativ L2-feil på hold-out-kantene, midlet over realisasjoner.

### 5.2 Prediksjoner (BLIND)

- **D1 (nullarm).** `Δ_learned − Δ_random < 0.02` **og** `Δ_learned < 0.05` for
  `K = 4` og `K = 16`. (`Δ = (e_G − e_arm)/e_G`.)
- **D2 (positiv kontroll, instrumentet).** Med injisert sirkulasjon
  (`α = 0.5`, som i fase 1) skal `C_K` gi `Δ_learned ≥ 0.50`. Dette er
  kalibrering på syntetiske data og sier ingenting om EFC.
- **D3 (budsjett).** `C_K` legger til nøyaktig `K` frihetsgrader i forhold til
  `G`; rapporteres som rang-differanse.
- **D4 (transfer).** Hvis `Δ_learned − Δ_random > 0.05` på testsettet, bærer
  cellene overførbar informasjon og fase 1-konklusjonen «celler bærer null
  dynamisk informasjon» er falsifisert for denne representasjonen. Det skal
  da rapporteres som et positivt funn, ikke bortforklares.

**Hvorfor D1 kan feile ærlig.** Den koeksakte resten er dominert av
gitteranisotropi, som er *felles* for alle realisasjoner (samme akser). Det er
derfor mulig at `C_K` fanger en Overførbar artefakt-retning. Skjer det, er det
et funn om *artefakten*, ikke om fysikken, og skal merkes slik.

---

## 6. Beregning og hva som er blokkert

- **Poolen (ADR-132) kan ikke brukes i denne kjøringen.** En ny jobb må ligge
  på `main` i 6 timer etter merge, og merge er menneskeord. Kjøringen er
  derfor lokal på den lette skalaen, og de tunge jobbene er skrevet ferdig som
  `reports/mcp01-tdl/pool_*.py` + manifestoppføring, klar til bestilling når
  manifestet er merget og karantenen har gått.
- Det som **skal** kjøres i poolen og ikke er kjørt her:
  `tdl11_fluks` (N = 41, 51 og hele 16-realisasjonssettet), `tdl11_gudhi`
  (persistens mot gudhi på alle felt).
- Lokalt kjøres: persistens (sekunder), 16 realisasjoner ved N = 21
  (~2 min), N-sveipen til og med N = 31 (~3 min), F1d (minutter).

---

## 7. Rapporteringsrekkefølge

1. Falsifiserte prediksjoner rapporteres **først**, i sin egen tabell.
2. Deretter hver test med `PASS`/`FAIL` mot kriteriet i denne fila, med det
   målte tallet ved siden av.
3. Blokkeringer (`IKKE KJØRT`, `BLOKKERT`) rapporteres som egne rader — aldri
   som «delvis bestått».
4. Statuskodene `SOURCE-STATED`/`DERIVED`/`VERIFIED`/`ASSUMED`/`UNMAPPED`
   brukes gjennomgående; ingen `VERIFIED` uten at en uavhengig part har kjørt
   koden.

## 8. Exit-check for rapporten

- [ ] Er hver prediksjon over ført opp med utfall, også de som feilet?
- [ ] Er hvert tall merket med hvilken kjøring det kommer fra (loggsti + hash)?
- [ ] Står det eksplisitt at `j` er `DERIVED` og statisk, ikke `MEASURED`?
- [ ] Står det eksplisitt at gudhi-sammenligningen ikke er kjørt, og hvorfor?
- [ ] Er den koeksakte andelen merket som indreprodukt-avhengig?
- [ ] Er ingen ny fysikk, lov eller primitiv innført?
