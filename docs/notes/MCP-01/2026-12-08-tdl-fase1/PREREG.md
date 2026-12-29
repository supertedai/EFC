# PREREGISTRERING — MCP-01/02 TDL fase 1

**Kort:** `t_ae885840` (board `morten`) · **Utføres av:** researcher
**Skrevet:** 2026-12-08T21:24Z, **før** noen test i denne omgangen er kjørt.
**Kildepinner:** se §7. Denne filas egen sha256 føres i `MANIFEST.json` og i rapporten,
slik at rekkefølgen preregistrering → test kan etterprøves.

Dette dokumentet låser terskler, seeds, datadeling, nullarmer og ablasjoner. Det skal
**ikke** redigeres etter at `f1a`/`f1b`/`f1c`/`f1d` er kjørt. Avvik rapporteres som avvik,
ikke ved å skrive om kriteriet.

---

## 0. Objekt, ramme og hva som ikke er tillatt å påstå

**Objekt:** representasjonsspråket for EFC-gridet — kjede-komplekser over det kubiske
gitteret, Hodge-dekomponering av kantstrømmer, persistenthomologi av et skalarfelt, og
celleinferens. **Ikke** EFC-fysikk, ikke nye lover, ikke nye primitiver.

**Forklaringsretning:** `efc-premise-default` — EF og S co-primære, gridet er
modell-primitiv (ikke ontologisk primær). Ingen geometri-først-ramme brukes.

**Statusvokabular:** `SOURCE-STATED` / `DERIVED` / `ASSUMED` / `UNMAPPED`. `VERIFIED`
brukes ikke: ingen ekstern part har kjørt koden i denne omgangen.

**Absolutt forbudt i konklusjonene:**

- «målt strøm», «målt fluks» eller «fysisk sirkulasjon» om noe som er avledet fra et
  potensial eller fra en aggregatrapport;
- fysisk hulroms-, fase- eller regimeidentifikasjon fra Betti-tall eller
  persistensdiagram alene;
- at forbedret kompresjon av data er bevis for ny fysisk dynamikk;
- at en matematisk forskjell mellom to operatorer er et utsagn om EFC-ontologien.

P4d.3 / E2 / E3 / Gate 1 og MCP-fysikkportene forblir lukket. Ingen ny rate, lov,
metrikk eller kobling frigis.

---

## 1. Hva som kjøres, og på hvilken maskin

- **Kjøring:** lokal docker-sandkasse, `/opt/venvs/t_123ed6d9/bin/python`
  (CPython 3.12.13, numpy 2.5.3, scipy 1.18.1) — samme miljø som produserte de pinnede
  EFC-artefaktene (manifestet i `reconciliation/raw/matrix/manifest.json`).
- **Poolen (ADR-132) brukes ikke.** En pool-jobb krever at jobbfila ligger uendret på
  `main` i 6 timer, og manifestet har i dag bare `mcp05_robusthet`. En ny jobb kan derfor
  ikke bestilles i denne omgangen uten merge (menneskeord) + 6 t karantene. Det noteres som
  en begrensning, ikke som en omgåelse: kjøringen er lett (sekunder–minutter per ledd) og
  ligger innenfor «lett analyse»-regelen.
- **Ingen installasjon:** gudhi/ripser er **ikke** brukt. Persistenthomologi er implementert
  eksplisitt i `f1c_persistent.py` (GF(2)-reduksjon med heltalls-bitmasker), nettopp fordi
  filtreringskartet skal være eksplisitt og reviderbart. Pakkene finnes på .14/.11/.12, men
  en ekstra avhengighet ville gjøre filtreringsvalget mindre gjennomsiktig, ikke mer.
- **Ingen skriving til `/opt/agent-work/EFC`.** Repoet leses; alle utdata går til
  arbeidsområdet. `git -C /opt/agent-work/EFC status --porcelain -uall` skal være tom
  før og etter.

---

## 2. F1a — kjede-kompleks og Hodge: forhåndsregistrerte tester

### 2.1 Kompleksbatteri (fast, ikke valgt etter utfall)

| id | kompleks | kjent topologi |
|---|---|---|
| `tree4` | sti med 4 noder | β=(1,0,0) |
| `ring4` | C4 uten fylte celler | β=(1,1,0) |
| `filled_c4` | C4 + én firkant | β=(1,0,0) |
| `two_cells` | to firkanter som deler én kant (6 noder, 7 kanter, 2 flater) | β=(1,0,0) |
| `grid_4x4_filled` | 4×4 noder, alle 9 ruter fylt | β=(1,0,0) |
| `grid_4x4_hole` | samme, én rute fjernet | β=(1,1,0) |
| `torus_4x4` | 4×4 periodisk rutenett, alle ruter fylt | β=(1,2,1) |
| `box_4x4x4` | 4³ noder, alle kuber fylt | β=(1,0,0,0) |
| `box_5x5x5_cavity` | 5³ noder, midterste kube fjernet | β=(1,0,1,0) |
| `box_21_struct` | 21³ noder, alle kuber fylt (bare ∂∂-sjekk, ikke rang) | β=(1,0,0,0) |

### 2.2 Tester og terskler

| id | test | terskel | dom |
|---|---|---|---|
| A1 | `B1·B2 = 0` og `B2·B3 = 0` eksakt (heltall) | maks \|element\| = 0 | ACCEPT/REJECT |
| A2 | Betti fra rang (GF(p), p=2³¹−1, og float-SVD som kryssjekk) mot kjent topologi | eksakt likhet i alle dimensjoner | ACCEPT/REJECT |
| A3 | Euler: `Σ(−1)^k n_k = Σ(−1)^k β_k` | eksakt | ACCEPT/REJECT |
| A4 | Hodge-rekonstruksjon `f = g + c + h` | relativ residual `‖f−(g+c+h)‖/‖f‖ ≤ 1e-9` | ACCEPT/REJECT |
| A5 | Ortogonalitet `⟨g,c⟩, ⟨g,h⟩, ⟨c,h⟩` (veldefinert indreprodukt) | `\|⟨x,y⟩\|/(‖x‖‖y‖) ≤ 1e-10` | ACCEPT/REJECT |
| A6 | `dim H = β1` (nullrommet til Hodge-Laplace-operatoren) | eksakt lik β1 | ACCEPT/REJECT |
| A7 | Ren gradient (nullkontroll): `f = B1ᵀφ` | θ_curl ≤ 1e-9 **og** θ_harm ≤ 1e-9, der θ = andel av `‖f‖²` | ACCEPT/REJECT |
| A8 | Injisert sirkulasjon på `ring4` og `grid_4x4_hole` (syntetisk positiv kontroll) | θ_harm ≥ 1 − 1e-9 | ACCEPT/REJECT |
| A9 | Blanding `f = B1ᵀφ + k·c` | gjenvinner begge amplitude med relativ feil ≤ 1e-9 | ACCEPT/REJECT |
| A10 | Representasjonsskillet: samme kantstrøm på `ring4` mot `filled_c4` | på `ring4` er sirkulasjonen 100 % harmonisk; på `filled_c4` er den 100 % eksakt (curl). Begge ≤1e-9 residual. | ACCEPT/REJECT |
| A11 | Relabeling + orienteringsflipping (5 faste seeds) | Betti uendret eksakt; komponentnormer relativt avvik ≤ 1e-10; dekomponeringen transformerer ekvivariant (residual ≤ 1e-10) | ACCEPT/REJECT |
| A12 | Vektet indreprodukt `G1 = diag(w)`, `w>0`, på `ring4` med ikke-uniform `w` | dekomponeringen er ortogonal (A5) og rekonstruerer (A4), **men** andelen av en ren sirkulasjon som klassifiseres som gradient er ≠ 0. Rapportert som tall, ikke som feil. | måling |

**Beslutningsregel F1a:** A1–A11 er strukturelle/korrekthetstester. Feiler én, er
implementasjonen eller den matematiske påstanden feil → `REJECT` for den påstanden.
A12 er en måling som skal rapporteres med tall og tolkes som «indreprodukt-valget er en
dokumentert representasjonsbeslutning», ikke som en feil.

**Feilsøkingsregel:** en feil i min egen kode er ikke et funn om EFC. Den rettes, kjøres på
nytt, og rettelsen føres i loggen. Bare feil som overlever en korrekt implementasjon telles.

### 2.3 Seeds

`numpy.random.default_rng(20261208)`. Permutasjons/orienteringsseeds: 1, 2, 3, 4, 5
(hver seed gir en uavhengig vertex-permutasjon + uavhengig kantorientering).

---

## 3. F1b — hva EFC-gridartefaktene faktisk inneholder

### 3.1 Kartlegging (ingen terskel; dette er en inventar- og provenance-test)

For hvert artefakt: sti, git-commit, sha256, størrelse, hva det inneholder (per-node felt
eller bare radialt aggregat), enheter, operator, randvilkår, grid, og om det finnes
**retningsbestemte kantflukser**.

| id | test | dom |
|---|---|---|
| B1 | Per-node potensial `Φ` finnes committet i git | JA/NEI (målt) |
| B2 | Retningsbestemt kantfluks finnes committet | JA/NEI (målt) |
| B3 | Tidsdata / flere uavhengige realiseringer finnes | JA/NEI (målt) |
| B4 | Potensialet kan regenereres fra pinnet kode og gi samme `field_sha256` som det pinnede manifestet | eksakt match, ellers BLOCKER |

### 3.2 Nullarm for avledet gradient (forhåndsregistrert)

Dersom bare potensial finnes (forventet), analyseres `j = w ⊙ (B1ᵀΦ)` som **avledet**
størrelse, ikke målt:

| id | test | terskel | dom |
|---|---|---|---|
| B5 | `j` ligger i `im(B1ᵀ)` (ren gradient) | relativ projeksjonsresidual ≤ 1e-8 | ACCEPT/REJECT |
| B6 | Komplekset til det fylte boksen er kontraktilt, så `H = {0}`: ingen harmonisk 1-form er representerbar | β1 = β2 = 0 | ACCEPT/REJECT |
| B7 | Konsekvens: andelen «sirkulasjon» i de pinnede EFC-feltene | θ_harm = 0 og θ_curl = 0 innen 1e-8 | ACCEPT/REJECT |
| B8 | Indreprodukt-konsistens: samme strøm dekomponert med `G1=I` og `G1=diag(w)` | begge rekonstruerer; forskjellen i komponentandeler rapporteres som tall | måling |

**Tolkning som er låst på forhånd:** B5–B7 sier at de pinnede EFC-feltene **ikke kan bære**
en ikke-gradient komponent. Det er et representasjonsutsagn om dataene, ikke et fysisk
utsagn om EFC. Det er heller ikke et bevis for at fysisk sirkulasjon er umulig — bare at
den ikke er i disse artefaktene.

**Blokker-regel:** kan B4 ikke oppnås (hash-mismatch eller manglende kjøremiljø), er hele
F1b/F1c på EFC-data `BLOCKED` og rapporteres som manglende rådata — ikke erstattet av
syntetiske data i den rollen.

---

## 4. F1c — persistenthomologi

### 4.1 Filtreringskart (låst)

**Cubical lower-star** på skalaradata `s`:

```
F(σ) = max_{v ∈ vertices(σ)} s(v)
```

Tie-break: stigende `F`, deretter dimensjon stigende (randceller **før** eller samtidig med
cellen), deretter leksikografisk celleindeks. Dette er et monotont filtreringskart:
`τ ⊆ σ ⇒ F(τ) ≤ F(σ)`.

Skalarer som brukes, i denne rekkefølgen:

1. **Primær:** pinnet `Φ` fra `f1b` (snitt `z = z_mid` for 2D; hele 3D-feltet subsamplet
   med steg 2 for H2).
2. **Syntetisk positiv kontroll:** ringformet skalar (`s = |r − r0|` på grid) — skal gi
   én langlivet H1-klasse.
3. **Syntetisk negativ kontroll:** glatt tilfeldig felt (seed 20261208, Gaussian-filter
   σ=2 celler) — skal gi få/ingen langlivede H1-klasser.

### 4.2 Tester og terskler

| id | test | terskel | dom |
|---|---|---|---|
| C1 | Implementasjonskontroll: persistensdiagrammet er invariant under tie-break-permutasjon (5 seeds) | bottleneck-avstand = 0 (eksakt) for H0 og H1 | ACCEPT/REJECT |
| C2 | Syntetisk ring: H1-klasse med persistens ≥ 0,5 × ringamplituden, fødsel/død ved forventet nivå (±10 % av amplitude) | oppfylt/ikke | ACCEPT/REJECT |
| C3 | Syntetisk tilfeldig felt: ingen H1-klasse med persistens > 0,25 × feltets totale variasjonsbredde | oppfylt/ikke | ACCEPT/REJECT |
| C4 | EFC-felt, oppløsning N=21 mot N=31 (2D-snitt, normalisert filtreringsverdi `(F−min)/(max−min)`) | bottleneck ≤ 0,05 for H0 og H1 → «STABIL»; ellers «SENSITIV» | måling |
| C5 | EFC-felt, randvilkår: full boks (Dirichlet-ring inkludert) mot indre beskjæring (80 %) | bottleneck ≤ 0,05 → «STABIL»; ellers «SENSITIV» | måling |
| C6 | EFC-felt, topologisk randvilkår: åpen skive mot periodisk torus (samme skalarer, ulikt kompleks) | β1 rapporteres for begge; ingen terskel — dette er en demonstrationsmåling av at BC endrer topologien | måling |
| C7 | 3D: H0/H1/H2 på subsamplet `Φ` (11³) | rapporteres; H2-klasser tolkes **ikke** som fysiske hulrom | måling |

**Låst tolkning:** C4–C7 er sensitivitetsmålinger. De kan ikke brukes til fysisk
hulroms-, fase- eller regimeidentifikasjon. C2/C3 er instrumentkalibrering: de viser at
metoden *kan* oppdage et hull når et slikt finnes i skalarfeltet, og at den *ikke* finner
ett i et glatt felt. Uten C2 ville en tom C4 ikke være informativ.

---

## 5. F1d — celleinferens

### 5.1 Forhåndsregistrert blokker-regel

F1d krever **flere selvstendige kantstrøm-realiseringer**. Kriteriet for «selvstendig» er
låst her: realiseringene må komme fra forskjellige datasett, tidsvinduer eller dynamiske
baner — ikke fra deterministiske varianter av samme solver på samme topologi.

Er kriteriet ikke oppfylt: **F1d = BLOCKED (mangler rådata)**, med presis angivelse av
hvilke data som mangler. Det skal **ikke** erstattes av syntetiske realiseringer i rollen
som EFC-evidens.

### 5.2 Syntetisk instrumentkalibrering (tillatt, men merket som kalibrering)

Kjøres bare for å kalibrere måleinstrumentet, på 6×6-grid, 5 trenings- og 5 hold-out-
topologier, samme parameterbudsjett for alle basiser:

| id | krav | terskel |
|---|---|---|
| D1 | Ren gradient: cellebasis vs sterk graf/moment-baseline, hold-out rekonstruksjonsfeil | relativ forbedring ≤ 10 % (ellers er cellene ren overtilpasning) |
| D2 | Gradient + injisert sirkulasjon: samme sammenligning | relativ forbedring ≥ 50 % (ellers har instrumentet ikke kraft) |
| D3 | Kompleksitetspåslag: cellebasis får ikke flere frie parametre enn baseline | likt budsjett, dokumentert |

**Dom for F1d:** `BLOCKED` for EFC-delen; D1–D3 rapporteres som kalibrering og inngår
**ikke** i evidensgrunnlaget for EFC.

---

## 6. Aggregering og domsformat

For hver test: `ACCEPT`, `REVISE`, `REJECT`, `BLOCKED` eller `MÅLING`.
Rapporten skal inneholde:

1. en tabell med alle test-id-er, målt verdi og dom;
2. hvilke kilder som er pinnet (sti + commit + sha256);
3. hva som ikke ble avklart, og hvorfor;
4. en eksplisitt liste over hva resultatet **ikke** sier.

Maskinlesbare resultater skrives til `out/f1a.json`, `out/f1b.json`, `out/f1c.json`,
`out/f1d.json`, og alle råutskrifter til `logs/`.

---

## 7. Kildepinner

| Kilde | Sti | sha256 / id |
|---|---|---|
| EFC-repo | `/opt/agent-work/EFC` | HEAD `e45c777cfc759842d39b662684e174b29e925ff9` |
| Steg 9 | `opus-filer/morten/MCP01-EFC-NATIVE-STEG9-2026-12-06.md` | `e6f52751…fe025c` |
| P4d.2c | `opus-filer/morten/MCP01-EFC-NATIVE-P4D2C-2026-12-08.md` | `d30a043e…7ab318` |
| P4d.2c add. 2 | `opus-filer/morten/MCP01-EFC-NATIVE-P4D2C-ADDENDUM-2-2026-12-08.md` | `c7cd1a4e…f8ee8e` |
| Gjennomstrømming-survey | `opus-filer/morten/MCP01-EFC-GJENNOMSTROMMING-SURVEY-2026-12-08.md` | `898b1d70…b749e6` |
| EFC-bank (GPT, moment/celle) | `efc` dokument | `f47a552a-72db-4c16-adb7-2fd1f8cab62e`, hash `89935fa7…5726c9` |
| EFC-bank (GPT, syntese) | `efc` dokument | `db1ca85b-277b-415c-927e-0665f658f559`, hash `63ee1cba…2aff58` |
| Reconciliation-rapport | `pipelines/efc/native_v2_graph/reconciliation/REPORT.md` | `0df8d17c…566359` |
| Feltløsning edge N=21 | `…/raw/matrix/matrix_edge_N21.json` | `75261659…152cca` |
| Feltløsning face N=21 | `…/raw/matrix/matrix_face_N21.json` | `fbe982c5…bf91787` |

Eksterne referanser (lest som *kilder til problemstillingen*, ikke som evidens for EFC):

- Hoppe & Schaub 2024, *Cell inference from edge flows* (NP-hard/approksimasjon),
  `https://proceedings.mlr.press/v231/hoppe24a.html`
- Bodnar et al. 2021, CW Networks, NeurIPS,
  `https://proceedings.neurips.cc/paper_files/paper/2021/hash/157792e4abb490f99dbd738483e0d2d4-Abstract.html`

Nyhet er **ikke** vurdert i denne omgangen; ingen litteraturgjennomgang utover de to
referansene kortet oppgir er gjort.
