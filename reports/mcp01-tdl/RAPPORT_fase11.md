# RAPPORT — MCP-01/02 TDL fase 1.1

Kort: `t_3f251f83` · Utført: 2026-12-08 · Forfatter: researcher (Opus-hatt)
Forgjenger: fase 1 (`t_ae885840`, PR #726) og T1–T4 (`t_f1cfb3ee`, PR #725)

| | |
|---|---|
| Forhåndsregistrering | `fase11/PREREG_fase11.md`, sha256 `5432d82d603bc42b38a17f44e7718b052fa83a7b8c3fae9bd1859e26b4f2265f`. Tidsstempelet `2026-12-08T22:10:58Z` er **selvrapportert** (fra skrivetidspunktet); det finnes ingen ekstern tidsstempling. Hashen ligger i `MANIFEST.json` og er committet sammen med resultatene, så rekkefølgen «hashet før første måling» er ikke uavhengig bevist — den er dokumentert, ikke attestert. |
| EFC `main`-head | `e45c777cfc759842d39b662684e174b29e925ff9` |
| Miljø | `docker`, `/opt/venvs/t_123ed6d9` (CPython 3.12.13, numpy 2.5.3, scipy 1.18.1); **ingen gudhi**, **ingen pool** |
| Råresultater | `fase11/out/*.json`, logger i `fase11/logs/`, feltcaser i `fase11/out/cases/` |
| Pool-kjøringer (tillegg 2026-12-10) | `fase11/out/pool/<id>.json`: `1bd56625cef4` og `70374b9be322` (gudhi, §1.3), `ff0ee38c6190` (N = 41) og `a04c62b80632` (N = 51, avbrutt på tidsbudsjett), §3.2 og §6. Alt annet i tabellen over gjelder den opprinnelige kjøringen 2026-12-08. |

**Status på evidensnivå.** Alt her er `DERIVED` fra den pinnede løseren eller
`VERIFIED` kun mot en uavhengig algoritme jeg selv har skrevet og kjørt — og den
`VERIFIED`-en gjelder Betti-kurven, ikke fødsel–død-paringen (§1.1).
*Tillegg 2026-12-10:* paringen er siden kryssjekket mot gudhi 3.13.0 i poolen
for de tre testfeltene ved 64² (§1.3). Det er en uavhengig implementasjon, men
kjørt av samme part.
**Ingen `VERIFIED` i betydningen «en uavhengig part har kjørt koden».** Ingen
fagfelle har sett dette. Fase 1- og fase 1.1-tallene er foreløpige.

**Premiss (kort, jf. `efc-premise-default`).** Objektet er
*kandidatrepresentasjonen* «Graph-AQUAL på kubisk gitter med løst potensial».
Fluksen `j` er `DERIVED` fra den konstitutive loven på det løste potensialet —
**ikke** en målt strøm, **ikke** en tidsserie, og uten SI-mapping. Ingenting her
er en uttalelse om EFCs ontologi eller om kontinuumsgrensen.

---

## 0. Falsifiserte prediksjoner — først

Fire av de forhåndsregistrerte prediksjonene holdt ikke. De står først fordi de
er de mest informative resultatene i kjøringen.

| # | Prediksjon (PREREG) | Målt | Utfall |
|---|---|---|---|
| **H1.2** | `longest_H1(hvit støy) < 0.10 < 0.25 < longest_H1(glatt felt)` | hvit **0.4748** > glatt **0.3961** | **FALSIFISERT** |
| **P2c** | `max|∇·j|/max|j| > 0.5` i *alle* realisasjoner | `eight`: **0.385** og **0.388** | **FALSIFISERT** |
| **P3a-face** | symmetrisk sak: `f(N)` monotont avtagende, eksponent `p ∈ [0.5, 3.0]` | 1.236e‑3 → **1.513e‑3** → 1.445e‑3, `p = −0.20` | **FALSIFISERT** |
| **P3c-generalitet** | `f_face > f_edge` ved samme `N` og kilde | holder i alle 6 sveip-konfigurasjoner, men **brytes** for `eight` ved `a₀ = 0.5` (1.77e‑3 < 2.31e‑3) | **DELVIS FALSIFISERT** |

I tillegg er en **resonnementfeil i min egen forhåndsregistrering** avdekket:
§3 sier at den konstitutive loven «impliserer en metrikk der `j` er eksakt per
konstruksjon». Det er feil, og målingen viser det (tabell 3.1: den metriske
armen er ikke null, og er attpåtil *større* enn den euklidske). `j = μ·dΦ` er en
punktvis reskalering av en eksakt kokjede; den er bare eksakt når `μ` er
konstant. Rettingen står i §3.3, ikke gjort om i PREREG (den er hashet).

**Hvorfor H1.2 er den viktigste.** Jeg forhåndsregistrerte at glatthet gir
*større* H1-persistens enn støy, med begrunnelsen at sadel og topp ligger lenger
fra hverandre i et korrelert felt. Målingen gir det motsatte: hvit støy gir
0.4748, glatt gir 0.3961. Forklaringen som holder etter målingen er en annen: i
hvit støy er en enkeltpiksel et isolert maksimum med «voll» rundt, og
høydeforskjellen voll–piksel er stor; i et glatt felt stiger hele nabolaget
sammen, så hullet fødes nær toppen. Konsekvensen for fase 1 er likevel den
samme, og sterkere: **en fast terskel på 0.25 på en min-max-normalisert skala
er ikke en gyldig negativ kontroll for noe tilfeldig felt** — verken korrelert
eller ukorrelert. Det er ikke en detalj om C3: det er grunnen til at
C3-*kriteriet* ikke kan brukes som negativ kontroll, uavhengig av om paringen i
implementasjonen er riktig (den var ikke uavhengig verifisert da dette ble
skrevet, §1.1; tillegget i §1.3 viser at gudhi gir samme diagram, også
`longest_H1` = 0.4748 for hvit støy og 0.3961 for glatt felt).

---

## 1. Punkt 1 — rett persistent homologi (F1c)

### 1.1 H1.1 — Betti-kurven stemmer med en uavhengig algoritme: PASS

Sammenlignet med en **uavhengig algoritme**: `β₁(t) = β₀(t) − χ(t)` med
`χ = V − E + F` på subnivåkomplekset og `β₀` fra union-find. Ingen delt kodevei
med GF(2)-reduksjonen. (β₂ = 0 for alle ekte subnivåmengder av et rektangel: en
2-syklus krever en lukket flate, som et plant kubisk kompleks ikke kan inneholde.)

| Felt | Nivåer | `max|A(t) − β₁(t)|` | H1-positive | `longest_H1` |
|---|---|---|---|---|
| ring (positiv kontroll) | 399 | **0** | 1 | 0.5171 |
| glatt GRF, seed 20261208 | 4 096 | **0** | 41 | 0.3961 |
| hvit støy | 4 096 | **0** | 436 | 0.4748 |
| EFC-potensial, snitt N=21 | 213 | **0** | 0 | 0.0 |
| EFC-potensial, snitt N=31 | 879 | **0** | 0 | 0.0 |

**9 683 filtrasjonsnivåer, null avvik, heltallslikhet.**

**Hva dette viser, og hva det ikke viser.** Det som er verifisert er *antallet
levende H1-intervaller på hvert nivå* — Betti-kurven. Det som **ikke** er
verifisert er fødsel–død-paringen: `longest_H1`, og dermed C3-kriteriet i fase 1,
avhenger av hvilke intervaller som hører sammen, ikke bare av hvor mange som er
levende. En likhet i den første er ikke en likhet i den andre. Testen deler ingen
kodevei med GF(2)-reduksjonen, men den er ikke uavhengig av implementasjonen i
den forstand som betyr noe her — H1.3 (§1.2) kjørte på samme kode som C3 gjorde.

**Status er derfor:** «Betti-kurvene stemmer med en uavhengig algoritme; paringen
er ikke uavhengig verifisert.» Påstanden i commit `c4f33792` om at C3-avvisningen
var «terskelen, ikke koden» er **trukket tilbake**: den kan ikke avgjøres før en
full persistensimplementasjon (gudhi, §1.3) har kjørt på de samme feltene. Det
som *er* vist er at terskelen 0.25 er ugyldig som negativ kontroll (§1.2); det
som *ikke* er vist er at paringen er riktig.

*Tillegg 2026-12-10:* gudhi har nå kjørt på ring, glatt felt og hvit støy ved 64²
(§1.3), og diagrammene er like, par for par (`max_dev` 0.0). For disse tre
feltene er paringen dermed kryssjekket mot en uavhengig implementasjon.
Sammenligningen var ikke blind (§1.2), og den dekker ikke EFC-potensialet eller
fase-1-feltene. Tilbaketrekningen av «terskelen, ikke koden» står fortsatt: det
som nå er vist, er at koden gir samme diagram som gudhi på disse feltene, ikke at
C3-avvisningen i fase 1 skyldtes terskelen.

Bemerk også: EFC-potensialet gir **nøyaktig null** positive H1-intervaller ved
begge oppløsninger. Subnivåmengdene er kontraktible, som forventet for et
sfærisk symmetrisk potensial — detektoren rapporterer ingen falske H1-trekk der.

### 1.2 H1.3 kalibrering: PASS

32 glatte GRF-felt, σ = 2.0, 64², seeds 1001–1032 (ingen lik fase-1-seeden):

| mean | sd | 5 % | median | 95 % |
|---|---|---|---|---|
| 0.3554 | 0.0631 | **0.2520** | 0.3638 | 0.4361 |

Fase-1-verdien 0.3961 ligger innenfor `mean ± 2sd` og innenfor 5–95 %-båndet.
**31 av 32 seeds gir `longest_H1 > 0.25`.** Terskelen 0.25 ligger praktisk talt
på 5-persentilen til sin egen nullfamilie: den ville avvist 97 % av rene glatte
felt. Det er den kvantitative grunnen til at 0.25 ikke kan brukes som negativ
kontroll for noe tilfeldig felt — **ikke** til at paringen er riktig. H1.3 kjørte
på samme implementasjon som C3, så den kalibrerer terskelen og er ikke en
uavhengig kontroll av koden.

**Status: kalibrering, ikke blind test.** 0.396 var kjent på forhånd. Det som er
blindt er H1.1 (over — og bare for Betti-kurven). gudhi-sammenligningen (under)
var ment som blind, men er **ikke lenger det**: den ble rettet etter at første
pool-kjøring ga FAIL, og utfallet av den rettede versjonen er kjent fra en
forhåndskjøring på .12. Pool-kjøringen 2026-12-10 ga det samme utfallet (§1.3).

### 1.3 H1.4 gudhi: PASS i poolen (rettet jobb, 2026-12-10); første pool-kjøring FAIL var en sammenligningsfeil

*Opprinnelig tilstand, erstattet av tillegget under:* `gudhi` finnes ikke på denne verten, og regnepoolen kan ikke ta nye jobber i
denne kjøringen (§6). Sammenligningen er skrevet ferdig som pool-jobb
(`reports/mcp01-tdl/pool_persistens.py`, `krever: ["gudhi"]`) og er **ikke
kjørt**. Jobben er testet lokalt så langt det går: den avviser manglende gudhi
med en gyldig `RESULTAT_JSON` i stedet for å krasje.

Den prøvde opprinnelig fire konvensjonsmappinger (`f` og `−f`, med og uten
`+inf`-kant) og rapporterte hvilken som gir eksakt likt diagram. **RETTET
2026-12-09:** begrunnelsen som sto her — at det ikke finnes noen direkte
en-array-koding av lower-star — var feil. `gudhi.CubicalComplex(vertices=f)` gir
hver celle **maksimum** over hjørnene sine, som er nøyaktig lower-star-filtreringen
på det 4-sammenhengende rutenettet `lib_tdl.cubical_cells` bygger. De fire
`top_dimensional_cells`-kodingene legger verdiene på rutene og filtrerer et dualt
kompleks; ingen av dem er lower-star.

**Konsekvens for status (erstattet av tillegget 2026-12-10 under):** persistensresultatene i denne rapporten er merket
`egen implementasjon, verifisert mot uavhengig algoritme på Betti-kurven (H1.1) —
paringen er ikke verifisert, og ikke mot gudhi`.

**Tillegg 2026-12-09 — første pool-kjøring og retting.** Jobben kjørte i poolen
(`18f97ce52260`, mini14, gudhi 3.13.0, EFC `217edd30`) og ga **FAIL**: ingen av de
fire kodingene stemte. To feil i sammenligningen, ikke i implementasjonen:

1. Ingen av kodingene var lower-star (over).
2. Antallene kunne aldri bli like. `lib_tdl.persistence` returnerer alle par,
   også de med null lengde (av 4096 par i H0 ved 64² har 3235–4060 null lengde,
avhengig av feltet); gudhi utelater par med
   persistens 0. `max_dev` ble derfor aldri regnet ut.

`pool_persistens.py` sammenligner nå bare endelige par med persistens > 1e-10
pluss essensielle par (på fødsel), rapporterer hvor mange nullpar hver side
mistet, og lar `vertices` alene avgjøre dommen; de fire gamle kodingene står igjen
som diagnostikk. Forhåndskjørt med samme gudhi 3.13.0 på .12 (ikke i poolen):
`vertices` stemmer **eksakt** (`max_dev` 0.0) for ring, smooth og white i H0 og
H1 ved 32², 64² og 128²; de fire andre stemmer ikke. **Den autoritative
pool-kjøringen av den rettede jobben er ikke gjort.** Til den er det, gjelder
statusen over uendret.

**Tillegg 2026-12-10 — den rettede jobben i poolen: PASS.** Kjøring
`1bd56625cef4` (mini14, gudhi 3.13.0, EFC `8372b03a`, `pool_persistens.py` blob
`5d3122eb`, `n_grid` 64, 3.5 s). Hele posten står i
`fase11/out/pool/1bd56625cef4.json`.

| Felt | H0: vår = gudhi | H1: vår = gudhi | `max_dev` | nullpar droppet hos oss (H0 / H1) |
|---|---|---|---|---|
| ring | 36 = 36 | 1 = 1 | 0.0 / 0.0 | 4060 / 3968 |
| smooth | 68 = 68 | 41 = 41 | 0.0 / 0.0 | 4028 / 3928 |
| white | 861 = 861 | 436 = 436 | 0.0 / 0.0 | 3235 / 3533 |

Antallene er par etter at nullparene er tatt bort; gudhi mistet ingen. Bare
`vertices`-kodingen treffer; de fire diagnostiske kodingene treffer ikke, som i
forhåndskjøringen. Utfallet er det samme som forhåndskjøringen på .12, så det er
ikke et blindt resultat (§1.2).

**Status nå:** `egen implementasjon; Betti-kurven verifisert mot uavhengig
algoritme (H1.1); fødsel–død-diagrammet identisk med gudhi 3.13.0 for ring, glatt
felt og hvit støy ved 64²`. Det sier ingenting om EFC-potensialet eller om andre
oppløsninger i poolen. 32² og 128² er bare kjørt på .12, utenfor poolen.

To tidligere bestillinger av samme jobb samme kveld (`185544e2c2c3` og
`e141cf7f391e`) kjørte den **gamle** sammenligningen ved EFC `217edd30`. Grunnen
var at 6-timerskarantenen gjelder hele filsettet, også `regnepool/manifest.json`,
som PR #730 endret. De to kjøringene er ugyldige og siteres ikke.

**Tillegg 2026-12-10 (kveld) — de diagnostiske kodingene klassifisert.** Kort
`t_cf84613a` (pool-jobb `6d07df88cde4`, mini14, `n_grid` 32; posten ligger på kortet, ikke i `fase11/out/pool/`) ba om en avgjørelse for hver koding
som fortsatt avvek fra gudhi: feil i vår kode (a) eller reell matematisk forskjell (b).

| Koding (gammel) | Klasse | Hva det er | Nå i jobben |
|---|---|---|---|
| `f` (`top_dimensional_cells=f`) | (b) | T-konstruksjonen: verdier på rutene, lavere celler får **minimum** av kofasene, 8-sammenheng. Et annet kompleks enn lower-star på hjørnene (V). | `direct_T(f)`, forventet `expected_difference` |
| `-f` | (b), pluss (a) i sammenligningen | T-konstruksjon av superlevel-mengdene, i enheter av −f. Ble sammenlignet direkte med V(f), uten fortegnsbytte og uten H0↔H1-bytte — meningsløst slik. | `direct_T(-f)`, forventet `expected_difference`; den meningsfulle varianten er dual-sjekken under |
| `f_padinf`, `-f_padinf` | (a) | `+inf`-kanten er en no-op: en topp-celle med +∞ kommer aldri inn i filtreringen, så utdata var bit for bit lik den upaddede (selvtesten slår det fast). Kanten som gir dualitet, er **−∞**. | Fjernet |

Rettingen av (a): to nye **bindende** sjekker bygger på Alexander-dualitet
(jf. Bleile, Garin, Heiss, Maggs & Robins 2022). Komplementet til
sublevel-mengden av V(f) er den duale T-konstruksjonen av −f, pluss den ubegrensede
utsiden, som er en kant som er til stede fra start (−∞). Da skal
V(f) H0 (b, d) ↔ T(−f) H1 (−d, −b) og V(f) H1 ↔ T(−f) H0 endelig (−d, −b). Den
essensielle H0-klassen i V, (min f, ∞), har partner i T(−f) H1, (−∞, −min f):
kantringen omslutter det indre fra start og fylles når den siste pikselen kommer
inn. Bare T sin egen essensielle H0-klasse (født ved −∞, utsiden) er uten partner. `dual_T(-f)_pad-inf` tester dette mot vår V(f); `dual_T(f)_pad-inf`
tester det samme mot vår V(−f) (superlevel). Dommen krever nå at `vertices` og
begge dual-sjekkene stemmer, og at selvtesten passerer; de to direkte
T-sammenligningene rapporteres som `expected_difference` og teller ikke som avvik.

Ny `--selftest` (håndregnede 2×2- og 3×3-tilfeller der V og T skal skille seg, inkludert partneren til den essensielle klassen,
at +∞-kant er no-op, og alle sjekker på små tilfeldige felt med og uten bånd i
verdiene og med tilfeldig tie-break). Mutasjonsprøver (kjørt for hånd, ikke lagt i repoet): en forskjøvet død, +∞ i
stedet for −∞ i dual-sjekken og manglende H0↔H1-bytte gir alle FAIL.

Kjørt **lokalt** med gudhi 3.13.0 (ikke i poolen, ikke blindt), 32², 64², 128²:
`vertices`, `dual_T(-f)_pad-inf` og `dual_T(f)_pad-inf` stemmer eksakt
(`max_dev` 0.0) i H0 og H1 for ring, glatt felt og hvit støy; ingen `DEVIATION`.
Utdata: `fase11/out/lokal_gudhi/n{32,64,128}.json`. Ingen feil i
`lib_tdl.persistence` ble funnet; alle (a)-feilene lå i diagnostikken i
`pool_persistens.py`. Den endrede jobben brukes av poolen først når filsettet har
stått uendret på main i 6 timer.

**Tillegg 2026-12-11 — den endrede jobben i poolen: PASS.** Kjøring
`70374b9be322` (bestilt 2026-12-11 00:45 UTC, mini14, arm64 Darwin 25.5.0,
gudhi 3.13.0, EFC `fdfa126f`, `pool_persistens.py` blob `21791705`, `lib_tdl.py`
blob `8976d3cf`, `n_grid` 64, 5.2 s, exit 0). Hele posten står i
`fase11/out/pool/70374b9be322.json`. Verdict `PASS`, selvtest `pass` (alle ni
punktene sanne), ingen `DEVIATION`.

| Sjekk | Avgjør dommen | ring | smooth | white |
|---|---|---|---|---|
| `vertices` | ja | match | match | match |
| `dual_T(-f)_pad-inf` | ja | match | match | match |
| `dual_T(f)_pad-inf` | ja | match | match | match |
| `direct_T(f)` | nei | expected_difference | expected_difference | expected_difference |
| `direct_T(-f)` | nei | expected_difference | expected_difference | expected_difference |

Alle `match` har `max_dev` 0.0 i både H0 og H1, med samme antall par og samme
antall essensielle klasser på begge sider. `vertices`-tallene er de samme som i
`1bd56625cef4`. Utfallet var kjent fra de lokale kjøringene, så kjøringen er
**ikke blind**. Den sier bare at sammenligningen med gudhi går i poolen slik den
gikk lokalt. Den sier ingenting om EFC.

Første bestilling samme natt (`9264e382f19c`, EFC `4d816372`) kjørte den gamle
bloben `5d3122eb` fordi karantenen ikke var ute. Den er ugyldig og siteres ikke.

### 1.4 Hva kontrollen nå er

Fast terskel 0.25 er erstattet av en ensembleformulering som ble skrevet før
målingen: et felt regnes som strukturfritt når `longest_H1` ligger innenfor
5–95 %-båndet til sin egen feltfamilie. Den formuleringen kan ikke «flyttes etter
resultatet», fordi den ikke har et tall å flytte.

---

## 2. Punkt 2 — kantfluks-realiseringer

### 2.1 Hva som faktisk ble generert

Operatoren og den konstitutive loven er **uendret** fra repoet:
`controlled_matrix.solve_field` løser `∇·(μ(|∇Φ|/a₀)∇Φ) = 4πGρ`, `μ(x) = x/√(1+x²)`
(`kernel/aqual.py:15-25`), og fluksen er `j_e = w_e·(Φ_j−Φ_i)/h` med `w` fra
`edge_weights`/`face_weights`. Det som varieres er **konfigurasjonen**: kilde,
MOND-regime og randbetingelse.

20 realisasjoner à N = 21 (16 i den låste train/test-splitten + 4
randeffekt-varianter). Alle konvergerte (`final_change < 1e‑4`, ≤ 14
Picard-iterasjoner), P2a **PASS**.

| Kilde | a₀ | modus | split | `max|∇·j|/max|j|` | koeksakt (eukl.) | koeksakt (metrisk) | gulv-kanter |
|---|---|---|---|---|---|---|---|
| centred | 2.0 | edge | train | 1.699 | 3.477e‑4 | 4.211e‑4 | 96 |
| centred | 2.0 | face | train | 1.691 | 1.513e‑3 | 2.484e‑3 | 24 |
| centred | 0.5 | edge | train | 1.694 | 1.891e‑5 | 1.986e‑5 | 96 |
| centred | 0.5 | face | train | 1.690 | 3.059e‑4 | 3.796e‑4 | 24 |
| offcentre | 2.0 | edge | train | 1.714 | 9.968e‑4 | 1.615e‑3 | 96 |
| offcentre | 2.0 | face | train | 1.704 | 1.852e‑3 | 2.867e‑3 | 24 |
| offcentre | 0.5 | edge | train | 1.709 | 2.021e‑4 | 2.881e‑4 | 96 |
| offcentre | 0.5 | face | train | 1.705 | 3.236e‑4 | 3.998e‑4 | 24 |
| dipole | 2.0 | edge | test | 1.612 | 3.154e‑3 | 4.254e‑3 | 96 |
| dipole | 2.0 | face | test | 1.645 | 3.543e‑3 | 5.046e‑3 | 24 |
| dipole | 0.5 | edge | test | 1.649 | 4.810e‑4 | 6.128e‑4 | 96 |
| dipole | 0.5 | face | test | 1.650 | 5.563e‑4 | 6.781e‑4 | 24 |
| eight | 2.0 | edge | test | **0.388** | 8.884e‑3 | 1.405e‑2 | 102 |
| eight | 2.0 | face | test | **0.385** | 9.113e‑3 | 1.362e‑2 | 24 |
| eight | 0.5 | edge | test | **0.390** | 2.311e‑3 | 3.221e‑3 | 102 |
| eight | 0.5 | face | test | **0.388** | 1.772e‑3 | 2.224e‑3 | 24 |
| *variant* centred, margin 3.0h | 2.0 | edge | – | 1.699 | 9.069e‑4 | 2.803e‑3 | 984 |
| *variant* dipole, margin 3.0h | 2.0 | edge | – | 1.610 | 5.508e‑3 | 9.262e‑3 | 984 |
| *variant* centred, Neumann+gauge | 2.0 | edge | – | 0.111 | 1.664e‑3 | 3.420e‑3 | 3 |
| *variant* dipole, Neumann+gauge | 2.0 | edge | – | 0.056 | 1.346e‑3 | 2.944e‑3 | 0 |

Den pinnede konfigurasjonen (centred, a₀ = 2, edge) reproduseres til
3.4767e‑4 mot fase 1s 3.4767e‑4 — som den skal, siden ingenting i løseren er
endret.

**P2b — `mu_mean`, rapportert som måling (PREREG §2.3 strøk den som prediksjon).**
Verdiene lå bare i `out/p2.json`; de hører i rapporten:

| kilde | a₀ = 2, edge | a₀ = 2, face | a₀ = 0.5, edge | a₀ = 0.5, face |
|---|---|---|---|---|
| centred | 0.4496 | 0.5805 | 0.7244 | 0.8567 |
| offcentre | 0.4369 | 0.5758 | 0.7066 | 0.8542 |
| dipole | 0.4278 | 0.5694 | 0.6987 | 0.8500 |
| eight | 0.3769 | 0.5120 | 0.6378 | 0.8040 |

`mu_mean` faller monotont med hvor kompakt kilden er (centred → offcentre →
dipole → eight) og er høyere på den newtonske siden (`a₀ = 0.5`), som forventet
av `μ(x) = x/√(1+x²)`. Gjetningen som ble strøket i PREREG §2.3 — at `dipole` og
`eight` gir lavere `mu_mean` enn `centred` — ville altså ha holdt, men den var
ikke forhåndsregistrert og teller ikke som en prediksjon.

**P2c FALSIFISERT:** `eight` gir 0.385–0.390, under terskelen 0.5. Åtte
separate kilder fordeler fluksen over flere kanter, så `max|j|` faller relativt
til divergensen ved kildene. Prediksjonen var formulert som en universal, og den
er ikke det.

**P3d PASS:** andelen av fluksens L2-norm som ligger på kanter med
`w = MU_FLOOR` er **2.1e‑44** (dvs. numerisk null), selv der 102 kanter står på
gulvet. μ-gulvet er altså ikke årsaken til den koeksakte resten. Det var verdt å
måle: 96 kanter (edge), 24 (face) og 102 (`eight`) står på gulvet i hver
realisasjon, og det ser ille ut til man regner på det.

---

## 3. Punkt 3 — den koeksakte resten: artefakt eller stabil størrelse?

### 3.1 Målingen (fast `box_side = 20`, `a₀ = 2`, tre oppløsninger)

| N | h | kilde | modus | koeksakt (eukl.) | koeksakt (metrisk) | `max|∇·j|/max|j|` |
|---|---|---|---|---|---|---|
| 15 | 1.429 | centred | edge | 9.609e‑4 | 2.141e‑3 | 3.33 |
| 15 | 1.429 | centred | face | 1.236e‑3 | 1.891e‑3 | 3.30 |
| 15 | 1.429 | dipole | edge | 3.902e‑3 | 6.196e‑3 | 2.63 |
| 15 | 1.429 | dipole | face | 4.175e‑3 | 5.291e‑3 | 2.62 |
| 21 | 1.000 | centred | edge | 3.477e‑4 | 4.211e‑4 | 1.70 |
| 21 | 1.000 | centred | face | 1.513e‑3 | 2.484e‑3 | 1.69 |
| 21 | 1.000 | dipole | edge | 3.154e‑3 | 4.254e‑3 | 1.61 |
| 21 | 1.000 | dipole | face | 3.543e‑3 | 5.046e‑3 | 1.64 |
| 31 | 0.667 | centred | edge | 2.982e‑4 | 3.680e‑4 | 0.95 |
| 31 | 0.667 | centred | face | 1.445e‑3 | 2.430e‑3 | 0.94 |
| 31 | 0.667 | dipole | edge | 2.503e‑3 | 3.594e‑3 | 0.47 |
| 31 | 0.667 | dipole | face | 2.909e‑3 | 4.376e‑3 | 0.47 |

- **P3a-edge PASS:** `p = 1.51`, `r² = 0.82`, monotont avtagende.
- **P3a-face FALSIFISERT:** ikke monotont, `p = −0.20`. Resten *stiger* fra
  N = 15 til N = 21 (1.236e‑3 → 1.513e‑3) og faller så knapt (→ 1.445e‑3).
- **P3b PASS, men svakt:** relativ endring 20.6 % (edge) og 17.9 % (face) fra
  N = 21 til N = 31, begge `< 0.30`. Kriteriet er oppfylt, men det skiller ikke
  en rest som konvergerer mot null fra en som konvergerer mot en konstant
  (se §3.2).
- **P3c PASS** i sveip-konfigurasjonene, men **ikke universelt** (se §0).

### 3.2 Svar på spørsmålet kortet stilte: uavklart

**Kortet spurte om resten er et diskretiseringsartefakt som går mot null, eller
en stabil størrelse. Med tre punkter (N = 15, 21, 31) kan jeg ikke avgjøre det,
og jeg oppgir det ikke som avgjort.**

Den tidligere formuleringen i dette avsnittet — «ikke et diskretiseringsartefakt
… en kontinuumverdi mellom 3e‑4 og 9e‑3» — er **trukket tilbake**. Den motsier
P3a-edge (PASS, `p = 1.51`, monotont avtagende, jf. PREREG §3), den motsier
målingen i tabellen over, og den motsier uavklart-listen i §7. Commit-kroppen
til `c4f33792` («the coexact residual does not vanish with resolution … a stable
configuration- and operator-dependent quantity») inneholder den samme
overpåstanden og er trukket tilbake her; en commit-melding kan ikke rettes uten
å skrive om grenen, så rettelsen står i dette avsnittet i stedet.

Det som faktisk er målt, arm for arm (euklidisk indreprodukt, `a₀ = 2`):

| Arm | f(15) | f(21) | f(31) | monoton | endring 21→31 | lokal `p` |
|---|---|---|---|---|---|---|
| centred edge | 9.609e‑4 | 3.477e‑4 | 2.982e‑4 | ja | 14.2 % | 0.38 |
| centred face | 1.236e‑3 | 1.513e‑3 | 1.445e‑3 | **nei** | 4.5 % | 0.11 |
| dipole edge | 3.902e‑3 | 3.154e‑3 | 2.503e‑3 | ja | 20.6 % | 0.57 |
| dipole face | 4.175e‑3 | 3.543e‑3 | 2.909e‑3 | ja | 17.9 % | 0.49 |

- **centred edge** faller monotont med `p = 1.51`. Det er forenlig med at resten
  går mot null som `h^1.5` — det er P3a-prediksjonen, og den holdt.
- **dipole edge og dipole face** faller også monotont, med 21 % og 18 % over
  `h`-forholdet 1.5 (lokal `p` ≈ 0.57 og 0.49). P3b-kriteriet (`< 0.30`) er
  oppfylt, men det kriteriet **forbyr ikke** at resten går mot null: en lov som
  `h^0.5` gir samme tall. P3b er derfor ikke et argument for en ikke-null
  kontinuumsverdi, slik det ble framstilt.
- **centred face** er ikke monoton (P3a-face FALSIFISERT), og det er den ene
  armen som ikke lar seg beskrive som en avtagende potenslaw.

Det eneste som peker mot en rest som ikke forsvinner, er den *post hoc*
sfæriske domene-testen (§3.4): der vokser face-armen monotont (`p = −0.54`,
`r² = 0.93`). Den var ikke forhåndsregistrert, den har tre punkter, og edge-armen
i samme test er ikke monoton — så den bærer ikke alene en konklusjon om en
kontinuumsverdi.

**Hva som ville avgjort spørsmålet:** N = 41 og 51 med samme låste operator og
randbetingelse (`tdl11_fluks` i poolen, ikke kjørt, §6). En rest som går mot null
skal fortsette å falle med `h`; en konstant rest skal flate ut. Med tre punkter
og N ≤ 31 kan de to ikke skilles, og ingen av dem er i dag avvist.

**Tillegg 2026-12-10 — N = 41 og N = 51 fra poolen.** To separate pool-jobber,
samme `box_side = 20`, `a₀ = 2.0`, samme randbetingelse. Radene regnes av
`pool_fluks.py` med samme `lib_flux.py`, `lib_tdl.py` og `kernel/aqual.py`
(blobene står i postenes `proveniens` og er identiske i de to jobbene). Selve
`pool_fluks.py` er **ikke** samme blob (`857beb90` mot `70046cec`): N = 51-jobben
har driveren fra PR #729, med tidsbudsjett og delresultat. Radberegningen
(`compute_row`) er den samme kodeveien i begge. Det er de
samme bibliotekene som ga N ≤ 31 over, men gjennom en annen driver, og N ≤ 31 er
ikke kjørt om i poolen.

- `ff0ee38c6190`: N = 41, mini14, EFC `b256f9d4`, 1518 s, alle fire rader.
- `a04c62b80632`: N = 51, cpu11, EFC `8372b03a`. Den ble **avbrutt** på skriptets
  eget tidsbudsjett (6300 s) etter tre rader. Den fjerde raden, dipole face, ble
  ikke ferdig (≈ 1600 s per rad). Radene som er levert, er hele og konvergerte.

| N | h | kilde | modus | koeksakt (eukl.) | koeksakt (metrisk) | `max|∇·j|/max|j|` | iter. |
|---|---|---|---|---|---|---|---|
| 41 | 0.500 | centred | edge | 2.466e‑4 | 3.125e‑4 | 0.397 | 13 |
| 41 | 0.500 | centred | face | 1.250e‑3 | 2.147e‑3 | 0.394 | 13 |
| 41 | 0.500 | dipole | edge | 1.943e‑3 | 2.924e‑3 | 0.198 | 13 |
| 41 | 0.500 | dipole | face | 2.341e‑3 | 3.651e‑3 | 0.197 | 13 |
| 51 | 0.400 | centred | edge | 2.100e‑4 | 2.718e‑4 | 0.202 | 13 |
| 51 | 0.400 | centred | face | 1.090e‑3 | 1.899e‑3 | 0.202 | 13 |
| 51 | 0.400 | dipole | edge | 1.577e‑3 | 2.462e‑3 | 0.101 | 13 |
| 51 | 0.400 | dipole | face | — ikke ferdig (avbrutt) | — | — | — |

Armene videreført (euklidisk; lokal `p = ln(f₁/f₂)/ln(h₁/h₂)` mellom nabopunkter):

| Arm | f(21) | f(31) | f(41) | f(51) | 31→41: endring, `p` | 41→51: endring, `p` |
|---|---|---|---|---|---|---|
| centred edge | 3.477e‑4 | 2.982e‑4 | 2.466e‑4 | 2.100e‑4 | 17.3 %, 0.66 | 14.9 %, 0.72 |
| centred face | 1.513e‑3 | 1.445e‑3 | 1.250e‑3 | 1.090e‑3 | 13.5 %, 0.50 | 12.8 %, 0.62 |
| dipole edge | 3.154e‑3 | 2.503e‑3 | 1.943e‑3 | 1.577e‑3 | 22.4 %, 0.88 | 18.9 %, 0.94 |
| dipole face | 3.543e‑3 | 2.909e‑3 | 2.341e‑3 | — | 19.5 %, 0.75 | — |

Hva tallene viser, uten dom:

- Alle fire armene faller monotont fra N = 21 til det siste målte punktet. Det
  gjelder også centred face, som var ikke-monoton bare på steget 15 → 21.
- Den lokale `p` **øker** med N i alle armene som har tre steg (centred edge
  0.38 → 0.66 → 0.72, dipole edge 0.57 → 0.88 → 0.94). En rest som nærmer seg en
  konstant, skulle gitt `p` som synker mot null. Det er ikke observert i dette
  vinduet.
- P3a-face ble falsifisert på stigen 15–31, og den dommen står (§0). PREREG
  definerer P3a på hele stigen, og ingen pool-jobb har kjørt 21–51 i én kjøring.
  N = 51-posten (`a04c62b80632`) setter selv `IKKE EVALUERBAR` på P3a–c.
  **N = 41-posten (`ff0ee38c6190`) inneholder derimot `FAIL` på P3a-edge og
  P3a-face og `PASS` på P3c.** Den eldre driveren regnet P3a på ett enkelt punkt
  (`exponent_p` 3.89 med `fit_r2` 1.0, og `fit_r2` −7.9e269 for face). Det er
  ikke målinger, og de to P3a-dommene er ugyldige. Det var nettopp denne feilen
  PR #729 rettet. P3c er definert ved én N og kan formelt regnes ved N = 41, men
  den regnes heller ikke her. **Ingen ny forhåndsregistrert dom er satt her.** Om tallene over endrer
  svaret på kortets spørsmål, er forskerens vurdering, ikke denne rapportens.
- `max|∇·j|/max|j|` fortsetter å falle med N (centred edge 0.95 → 0.397 →
  0.202 for N = 31, 41, 51). Det er en egen størrelse og ikke den koeksakte
  resten (§3.2, under).

Mekanismen som setter størrelsesordenen er den kontinuerlige identiteten
`∇×(μ∇Φ) = ∇μ × ∇Φ`. Den er null når `μ` er konstant langs ekvipotensialene
(sfærisk symmetri, eller `μ → 1`), og ikke-null ellers. Målingene følger den:

- `a₀ = 0.5` (newtonsk side, `μ ≈ 1`) gir 18× lavere rest enn `a₀ = 2.0` i den
  sentrerte saken (1.89e‑5 mot 3.48e‑4);
- økende asymmetri gir monotont større rest: centred 3.48e‑4 → offcentre 9.97e‑4
  → dipole 3.15e‑3 → eight 8.88e‑3 (edge, a₀ = 2);
- Neumann+gauge-randen gjør fluksen nesten divergensfri (`max|∇·j|/max|j|` =
  0.056 for dipolen og 0.111 for den sentrerte saken, mot 1.610 og 1.699 med
  Dirichlet), men den koeksakte resten beveger seg **motsatt vei for de to
  kildene**: den faller for dipolen (3.154e‑3 → 1.346e‑3) og øker for den
  sentrerte saken (3.477e‑4 → 1.664e‑3). Den tidligere formuleringen her sa at
  resten «øker» i begge tilfeller; det er feil og er rettet.

**Divergensfrihet og «ren gradient» er ikke samme egenskap** — en fluks kan være
nesten divergensfri og samtidig ha en koeksakt del, fordi den harmoniske delen
ikke er med i denne projeksjonen. Men forholdet er heller ikke envegs: to nesten
divergensfrie armer har rest på 1.3e‑3 og 1.7e‑3, og fortegnet på endringen fra
Dirichlet til Neumann er ulikt for de to kildene. Jeg har ingen mekanisme for
det, og oppgir det ikke som funn — det står i §7. (Fase 1 fant det samme fra den
andre siden, A8.)

### 3.3 Korreksjon av egen forhåndsregistrering

PREREG §3 sier at «den konstitutive loven impliserer en metrikk der `j` er
eksakt per konstruksjon». Målingen viser at den metriske armen (indreprodukt
`w = 1/μ`) **ikke** er null, og er systematisk *større* enn den euklidske
(4.211e‑4 mot 3.477e‑4 ved N = 21, edge). Grunnen er enkel: `j = μ⊙dΦ` er en
punktvis reskalering av en eksakt kokjede. Den ligger i `im(d0)` bare når `μ` er
konstant; valg av indreprodukt endrer hvilken *andel* som projiseres bort, men
kan ikke gjøre en vektor eksakt. Påstanden i PREREG var altså feil, og det står
her i stedet for å bli rettet i en hashet fil (R11/R26).

Konsekvensen for formuleringen «fluksen er ikke en ren gradient»: den er sann i
*begge* indreproduktene, og den er en egenskap ved `j` og `μ`, ikke et
artefakt av projeksjonsvalget.

### 3.4 Post-hoc mekanismetest: er platået en randeffekt? Nei.

PREREG §3 låste randbetingelsen til det pinned Dirichlet-skallet
`r > r_max − 1.5h`. I kontinuumgrensen går det mot kulen `r = r_max`
(*hjørneavstanden*), så det fysiske domenet er kuben med de åtte hjørnene skåret
av — ikke en kule. Det bryter den sfæriske symmetrien P3a hviler på, og var min
hypotese for platået.

Test (`fase11/p3b_boundary.py`, **ikke** forhåndsregistrert, endrer ingen
terskel): samme løser, samme operator, men Dirichlet-flaten er en fast fysisk
radius `R = 15.0`, så domenet går mot en kule.

| N | edge | face |
|---|---|---|
| 15 | 9.609e‑4 | 1.236e‑3 |
| 21 | 3.870e‑4 | 1.659e‑3 |
| 31 | 4.934e‑4 | 1.870e‑3 |

**Hypotesen er avvist.** Edge er fortsatt ikke monoton, og face *vokser* nå
monotont (`p = −0.54`, `r² = 0.93`). Randeffekten var altså ikke forklaringen;
den sfæriske testen gjør tvert imot bildet klarere: face-resten er en
kontinuumstørrelse som den grove oppløsningen *under*-oppløser. Jeg har ikke en
mekanisme for hvorfor edge-armen ikke er monoton, og jeg oppgir den ikke som
funnet — den står som uavklart i §7.

---

## 4. Punkt 4 — tidsserier: BLOKKERT, med en navngitt delvis lov

Søket er kjørt mekanisk (`fase11/p4_dynamikk.py`, 11 mønstre over
`pipelines/`, `src/`, `theory/`, `efc_inference/`, `docs/notes/` og
MCP-05-reportene; treff med fil:linje i `out/p4.json`).

**Det finnes en dokumentert dynamisk lov, men den er ikke brukbar her.**
`efc_inference/engine/efc_background.py` implementerer likning (13) fra DOI
`10.6084/m9.figshare.31876324`:

```
phi_ddot + 3 H phi_dot = Gamma(rho)
```

Det er en ekte tidsdynamikk, og den er løsbar (bakgrunnsintegrasjon i z). Men:

1. den er **homogen** — én frihetsgrad `φ(z)`, ingen romlig avhengighet. Med
   `∇φ = 0` er kantfluksen `j = μ∇Φ` identisk null. Loven kan derfor ikke gi en
   fluks-tidsserie på gitteret, uansett hvor mange tidspunkter man sampler;
2. den gjelder **`φ` fra virkningspapiret**, ikke `Φ` fra `native_v2_graph`-løseren.
   Koblingen mellom de to er ikke vist i de inspiserte filene — `UNMAPPED`
   (jf. R3/R4: at symbolet er i bruk, er ikke en identitet).

**Picard-iterasjonen er ikke tid.** Søket gir åtte treff på «relaxation», alle om
løseren: `s4_convergence.py` kaller metoden «damped nonlinear relaxation» og
MCP-05-rapporten siterer protokollen som «damped Picard … `||ΔΦ||_∞ < 1e-4`».
Iterasjonstellingen er en konvergensmåling, ikke fysisk tid.

**Verdikt: `BLOKKERT`.** Det oppfinnes ingen lov. Rapportert som måling av fravær
i de inspiserte filene, ikke som påstand om at loven ikke finnes (R3). Det som
ville åpnet punktet er en dokumentert *romlig* evolusjonslikning for `Φ` eller
`j`, eller en vist kobling `φ ↔ Φ` kombinert med perturbasjonssektoren.

---

## 5. Punkt 5 — F1d på realisasjonene

### 5.1 Oppsett

20 % av kantene skjules; modellen tilpasses de observerte 80 % og skal forutsi
fluksen på de skjulte. Treningssett = `centred` + `offcentre`; testsett =
`dipole` + `eight`, låst før feltene fantes. Cellene velges med greedy OMP på
**treningsrealisasjonene** og fryses før testsettet brukes.

To ting måtte rettes underveis, begge dokumentert i koden:

- **Skjult 20 % tilfeldig fragmenterer den observerte grafen** i mange
  komponenter, og potentialet er ikke identifiserbart mellom dem. Det ga
  `e_G = 0.155` på den syntetiske kontrollen — tre ganger støynivået — altså en
  artefakt av splitten, ikke av modellen. Splitten holder derfor et
  spenntre observert (20 % av *ikke-tre*-kantene skjules).
- **`L − C·D⁻¹·Cᵀ` er en 9 261² tett matrise (686 MB)** og drepte prosessen med
  SIGKILL. Elimineringen gjøres nå med Woodbury-identiteten (K+1 tynne løsninger
  i stedet for én tett blokk). At omskrivingen gir samme løsning er **målt**:
  `fase11/verify_woodbury.py` (`logs/woodbury_dense_check.txt`) løser samme
  system med begge veier ved n = 10 og n = 40, for K = 4, 8 og 16, og største
  avvik er 7.5e‑14 relativt i `φ`, 1.5e‑14 i `a` og 1.3e‑15 i hold-out-feilen.
  Det er **ikke** bit-identisk; den tidligere formuleringen «bit-identisk» er
  svekket til disse tallene.

### 5.2 Resultat

`G` = gradientarm alene. `Δ = (e_G − e_arm)/e_G`.

| K | `e_G` | `e_C_K` | `e_C_rand` | Δ_learned (test) | Δ_random (test) | Δ_learned − Δ_random |
|---|---|---|---|---|---|---|
| 1 | 0.06543 | 0.06546 | 0.06543 | −0.074 % | −0.006 % | −0.067 % |
| 4 | 0.06543 | 0.06553 | 0.06544 | −0.162 % | −0.020 % | −0.143 % |
| 16 | 0.06543 | 0.06589 | 0.06561 | −0.595 % | −0.248 % | −0.347 % |

På `eight`, a₀ = 2, edge — koeksakt energiandel **0.89 %**, den nest største i
settet (den største er face-varianten av samme kilde, **0.91 %**) — er hold-out-feilen identisk i de to armene ved
**K = 1 og K = 4** (`0.154454017404` i begge), og ved **K = 16** skiller de seg
først i femte siffer (`C_K` **0.154498686** mot `G` **0.154454017**, Δ = 4.5e‑5).
Det er **ikke** evidens for at cellene «bommer på» den koeksakte delen. Identiteten
ved K = 1 og 4 er strukturell, ikke en egenskap ved dette ene feltet:

`C = B1oᵀ Qo` (`fase11/p5_celler.py:121-129`) er divergensen av hver valgt
flatesyklus begrenset til de **observerte** kantene. Er alle fire kantene i flata
observert, er syklusen divergensfri (∂∂ = 0), så kolonnen er *eksakt* null:
potensialblokken flytter seg ikke, og flatekolonnen er null på de skjulte kantene
— prediksjonen der er da nøyaktig G-armens. `fase11/p5b_structural.py`
(`logs/p5b_structural.txt`) måler dette på alle 16 realisasjoner: **0** flater
uten skjult kant har en ikke-null `C`-kolonne, og **0** flater med skjult kant har
en eksakt null-kolonne. For `eight` a₀ = 2 edge er 0 av de 16 valgte flatene
skjult ved K = 1 og K = 4, og 9 av 16 ved K = 16 — det er hele forskjellen mellom
«identisk» og «ulik i femte siffer». Face-varianten er ikke identisk ved noe K
(2 av de 4 valgte flatene har skjult kant ved K = 4: 0.1608732 → 0.1610817).

- **D1 PASS:** `Δ_learned − Δ_random < 0.02` og `Δ_learned < 0.05` for K = 4 og 16.
  Et PASS her viser ikke overføring (se underpowered-avsnittet).
- **D2 PASS (instrument):** med injisert sirkulasjon (α = 0.5) forbedrer
  cellebasisen hold-out-rekonstruksjonen med **82.9 %** (α = 0: −4.4 %;
  `â = 0.238` mot injisert 0.25). Instrumentet kan altså bruke en celle det ser.
- **D3 PASS:** nøyaktig `K` ekstra frihetsgrader, ortonormale og uavhengige av
  `im(d0)`.
- **D4 ikke utløst:** `Δ_learned − Δ_random = −0.35 %`, ikke `> +5 %`.

**Styrke — og hvorfor punkt 5 er underpowered.** Den største koeksakte andelen i
hele settet er **0.91 %** av fluksenergien (`eight`, a₀ = 2, face), fulgt av
**0.89 %** (samme kilde, edge); de øvrige ligger på 0.002–0.35 %. Andelen er en andel
av *kvadrert* norm (`fase11/lib_chain.py:384`), så 0.9 % av energien er omtrent
9.5 % av fluksnormen. Den sier derfor ikke hvor mye en cellebasis *kunne*
forbedre hold-out-feilen, og den sammenlignes ikke med noen deteksjonsgrense her:
en deteksjonsgrense er **ikke målt**. (En tidligere versjon av denne rapporten
sammenlignet energiandelen med et anslått «~1 %» og konkluderte med at D1 ikke
kunne feile; det sammenlignet ulike enheter og er trukket.) To ting viser
likevel at testen har lite styrke:

- **Ved K = 1 og K = 4 kan de fleste valgte flatene ikke flytte prediksjonen.** En
  flate uten skjult kant gir en eksakt null-kolonne (over). Summert over de 16
  realisasjonene har 7 av 16 (K = 1) og 25 av 64 (K = 4) valgte flater skjult kant
  (`logs/p5b_structural.txt`), så 9/16 og 39/64 kan ikke flytte prediksjonen. For
  `eight` a₀ = 2 edge har 0 av de valgte flatene skjult kant ved K = 1 og K = 4. Et
  D1-PASS ved disse K er da ikke en test av overføring, bare en kontroll av at
  ingenting gikk galt. **Ved K = 16 gjelder dette ikke:** 138 av 256 valgte flater
  har skjult kant (over halvparten i 11 av 16 realisasjoner), og der gir cellene
  ingen gevinst (Δ_learned − Δ_random = −0.35 %). Argumentet for lav styrke ved
  K = 16 hviler bare på utvelgelsen (neste punkt).
- **Overføringen er nesten utelukket av design.** Flatene ble valgt av greedy OMP
  på gjennomsnittlig `|⟨j_coex, φ_face⟩|` over **treningsrealisasjonene**
  (`centred`, `offcentre`) og brukt uendret på testkildene (`dipole`, `eight`),
  som sitter på andre posisjoner. Utvalget er altså gjort der den koeksakte
  strukturen er i treningsfeltene, ikke der den er i testfeltene. At det ikke
  overfører, er nesten gitt av konstruksjonen.

**Påstanden er derfor avgrenset, og testen er underpowered:** for *denne
utvelgelsen* (K ≤ 16 flater valgt på treningskildene), *denne splitten*
(kildenavn-holdt-ut) og *disse 16 realisasjonene* finnes ingen målbar gevinst, og
`Δ_learned − Δ_random` er negativ (−0.07 % til −0.35 %) — cellene gjør det litt
verre, som et ekstra frihetsgrader-budsjett uten signal skal. Det er **ikke**
evidens for at celler ikke bærer informasjon i alminnelighet, og ikke en
falsifikasjon av fase 1s påstand ut over det designet dekker. Formuleringen i
commit `c4f33792` («cells carry no transferable information») er trukket tilbake
til denne avgrensede formen.

**`C_all` (alle kandidatsykler) er ikke en budsjettarm.** 24 000 2-celler mot
21 168 observerte kanter gir et underbestemt system; minimumsnorm-løsningen
forutsier 0 på de skjulte kantene, så hold-out-feilen er 1 per konstruksjon.
«Alle kandidatsykler» er fraværet av et budsjett, ikke en modell — det bør stå
slik i fase 2.

---

## 6. Beregning: hva som er kjørt hvor, og hva som er blokkert

**Tillegg 2026-12-10 — poolen er brukt.** Manifestet er merget (PR #728–#730).
Tre gyldige kjøringer står i `fase11/out/pool/`: `1bd56625cef4` (gudhi, §1.3),
`ff0ee38c6190` (N = 41) og `a04c62b80632` (N = 51, tre av fire rader, §3.2). Den
fulle N-sveipen 21–51 i én jobb (`tdl11_fluks` med `nmax=51`) er **ikke** kjørt.
N = 51-jobben ble stoppet av skriptets eget budsjett på 6300 s, på cpu11, med
≈ 1600 s per rad. På cpu11 tok tre rader 4814 s, så fire rader alene
blir ≈ 6400 s. Det er under poolens grense på 6600 s, men over skriptets budsjett
på 6300 s, og derfor ble kjøringen stoppet. Den fulle sveipen får ikke plass der. På mini14 tok en N = 41-rad ≈ 380 s. Hvor lang tid en
N = 51-rad tar der, er ikke målt, så om den fulle sveipen får plass innenfor
poolens grense på 6600 s på den noden, er uavklart. Teksten under beskriver
tilstanden 2026-12-08 og står uendret.

**Poolen er ikke brukt.** ADR-132 krever merge til `main` + 6 timers karantene,
og merge er menneskeord. `regnepool/manifest.json` er utvidet med to jobber
(`tdl11_fluks`, `tdl11_gudhi`), ferdig skrevet og testet så langt det går uten
gudhi og uten pool (`RESULTAT_JSON`-kontrakten holder, også på feilstien).
Manifestendringen er **ikke** merget.

| Kjørt lokalt (lett) | Skal kjøres i poolen (tungt), ikke kjørt |
|---|---|
| persistens, 9 683 nivåer (~20 s) | `tdl11_fluks`: N = 41, 51 — den autoritative N-sveipen |
| 20 realisasjoner à N = 21 (~150 s) | `tdl11_gudhi`: gudhi-sammenligningen |
| N-sveip N = 15, 21, 31, 12 løsninger (~270 s: p3 52.7 s + p3b 216.0 s) | hele 16-realisasjonssettet ved høyere N |
| F1d, 16 realisasjoner × 4 armer × 3 K (~280 s) | |

**Loggene er rå og blir stående rå.** Den siste linja i `logs/p3_stdout.txt` er
en løs `5.29` som ikke kommer fra programmet: `p3_residual.py`s siste utskrift er
`print("seconds", …)`, og en ny kjøring (2026-12-09) reproduserer `out/p3.json`
felt for felt bortsett fra tidsfeltene og slutter på `seconds 49.86` uten noen
ekstra linje. Sjekken og forklaringen står i `fase11/logs/p3_stdout_note.md`; den
committede loggen er ikke redigert, fordi en redigert rålogg ikke er evidens.

**Pooljobben dømmer mot de forhåndsregistrerte kriteriene.** `pool_fluks.py`
bygger stigen av odde oppløsninger (21, 31, 41, 51; PREREG §6 navngir N = 41 og
51, ikke 32), og evaluerer P3a som monotonisk avtagende **og** `p ∈ [0.5, 3.0]`,
P3b som `|f(31)−f(21)|/f(21) < 0.30` på de to førregistrerte punktene, og P3c som
`f_face > f_edge` ved samme `N` og kilde. Den tidligere versjonen brukte
`round(N·1.5)` (som ga 21, 32, 41 — partall, og aldri 51), utelot monotonisjekken
i P3a og brukte første-til-siste i P3b. Skriptet og manifestets `nmax`-standard
(41 → 51) er rettet, og `selvplan.valider_manifest` gir `{}` som feilliste.
Jobben er fortsatt **ikke kjørt**, og ingen av disse kriteriene er dermed avgjort
ved N = 41 eller 51.

**Poolen er også stengt fra denne arbeidskvernen.** Et bestillingsforsøk gir
`[regnepool] «pn» er ikke en bestiller (morten, joakim).` Køen krever altså en
autorisert bestiller-identitet i tillegg til at jobben står på `main` i seks
timer. Det er to uavhengige porter, og begge er lukket her. Det er målt, ikke
antatt.

**Bestilling etter at manifestet er merget og karantenen har gått:**

```
python3 /opt/hermes-opus/efc-arbeid/regnepool.py bestill tdl11_gudhi --param n_grid=64
python3 /opt/hermes-opus/efc-arbeid/regnepool.py bestill tdl11_fluks --param nmax=51 --param nmin=21 --param a0=2.0
```

---

## 7. Hva dette ikke sier, og hva som er uavklart

**Ikke sagt:**

- Ingenting om EFC som teori. Alt er egenskaper ved en diskret representasjon.
- Ingenting om kontinuumsgrensen. `N = 31` er ikke en kontinuumgrense, og
  `p`-ene er tilpasset tre punkter. *Tillegg 2026-12-10:* det gjelder også
  N = 51; de lokale `p`-ene i §3.2 er mellom nabopunkter, ikke tilpasninger.
- Ingenting om at fluksen er «målt». Den er `DERIVED` og statisk.
- Ingen `VERIFIED`: ingen uavhengig part har kjørt koden. gudhi-kryssen er
  kjørt (§1.3, tillegg 2026-12-10), men av samme part og ikke blindt. Fase 1- og
  1.1-tallene er foreløpige og ikke fagfellevurdert.

**Uavklart (oppgitt som uavklart, ikke som funn):**

1. Hvorfor edge-armen i den sfæriske domene-testen ikke er monoton
   (9.61e‑4 → 3.87e‑4 → 4.93e‑4). Jeg har ingen mekanisme, og jeg oppgir ingen.
2. Om face-restens vekst med `N` fortsetter, eller metter. Krever N = 41+ — pool.
   *Tillegg 2026-12-10:* veksten gjelder den sfæriske domene-testen (§3.4), og
   den er ikke kjørt i poolen. I boks-domenet faller face-armen fra N = 21 til
   N = 51 (§3.2). Spørsmålet om den sfæriske testen er fortsatt åpent.
3. Om H1.2-mekanismen (hvorfor hvit støy gir *større* persistens enn glatt) kan
   gjøres kvantitativ. Jeg har en kvalitativ forklaring som stemmer med målingen,
   men jeg har ikke testet den; den står som hypotese.
4. Om celleinferens har noe å hente i det hele tatt i dette settet: alle 16
   realisasjonene ble testet med lite styrke (ved K = 1 og 4 hadde de fleste valgte
   flatene ingen skjult kant; ved K = 16 hadde 138 av 256 det, men utvalget ble
   gjort på andre kildeposisjoner enn testen).
   Spørsmålet er ikke besvart, bare ikke testet.
5. Hvorfor Neumann+gauge flytter den koeksakte resten i motsatt retning for de
   to kildene (dipol 3.154e‑3 → 1.346e‑3, sentrert 3.477e‑4 → 1.664e‑3). Ingen
   mekanisme er foreslått, og ingen påstand er gjort.
6. Om den koeksakte resten går mot null eller mot en konstant. Tre punkter
   (N ≤ 31) skiller ikke `h^p` fra `konstant + h^p`; P3a-edge er forenlig med
   null, P3b er forenlig med begge. Krever N = 41 og 51 — pool.
   *Tillegg 2026-12-10:* N = 41 og 51 er målt (§3.2, N = 51 uten dipole face).
   Ingen arm flater ut, og den lokale `p` øker med N. Ingen forhåndsregistrert
   dom er satt på de nye punktene. De to P3a-`FAIL` i N = 41-posten kommer fra
   en ugyldig ettpunkts-evaluering (§3.2). P3c-`PASS` i samme post er riktig
   regnet (face > edge ved N = 41 for begge kilder), men er ikke satt som
   forhåndsregistrert dom her. Vurderingen er forskerens.

**Fire ting jeg ville gjort annerledes i en fase 2:**

- Formulert P2c og P3c som *betingede* utsagn med navngitt unntak, ikke som
  universaler. Begge feilet på samme måte: en regel som holder i 6 av 8
  konfigurasjoner er ikke en lov.
- Kalibrert persistens-terskelen mot ensemblet **før** fase 1, ikke etter. Det
  var den ene feilen som kostet en hel deltest.
- Definert F1d-oppgaven med en *målbar* effektstørrelse først (den koeksakte
  andelen), og valgt `K`, budsjett og utvelgelse ut fra den. Nå hadde testen lite
  styrke: deteksjonsgrensen ble aldri målt, ved K = 1 og 4 hadde de fleste valgte
  flatene ingen skjult kant, og flatene ble valgt på andre kildeposisjoner enn testen — det så jeg
  først etterpå.
- Kjørt gudhi på en node med pakken fra start. Uavhengig implementasjon er ikke
  en luksus når ens egen kontroll nettopp har feilet.

---

## 7b. Form på leveransen (og hvorfor ingest ikke er kjørt)

Settet ligger **repo-resident** under `reports/mcp01-tdl/`, med `SHA256SUMS` i
verktøyets egen manifestformat (én `sha256␠␠sti` per linje) og `MANIFEST.json`
med miljø, pinner, verdicts og de fire falsifiserte prediksjonene. Alle stiene i
`SHA256SUMS` er relative til denne katalogen — også `../../regnepool/manifest.json`
— så `sha256sum -c SHA256SUMS` går grønt i én kommando herfra (35 av 35 rader,
også de tre nye scriptene og de tre nye loggene). *Tillegg 2026-12-10:* med de tre pool-postene i
`fase11/out/pool/` er det 38 rader.

`scripts/ingest_deliverables.py` er **ikke** kjørt, og skal ikke kjøres for dette
settet: verktøyet henter *eksterne* arbeidskataloger inn i git, og dette settet
er allerede i git med hasher. Kjøres det likevel, avvises stiene under `fase11/`
fordi verktøyet bare tar flate filnavn (`safe_name` krever `len(parts) == 1`) og
bare skriver under `docs/notes/` eller `pipelines/`. Det er en egenskap ved
verktøyet, ikke en mangel i settet — men det betyr at en flat kopi må lages først
om noen vil ha settet speilet i `docs/notes/MCP-01/2026-12-08/`. Det er ikke gjort
her, og det står her i stedet for å se ut som om det er gjort.

## 8. Exit-check (PREREG §8)

- [x] Hver prediksjon er ført opp med utfall, også de fire som feilet (§0).
- [x] Hvert tall har kjøring: `out/p1.json`, `p2.json`, `p3.json`, `p3b.json`,
      `p4.json`, `p5.json` + logger i `logs/`, hasher i `MANIFEST.json`.
- [x] `j` er merket `DERIVED` og statisk, ikke `MEASURED` (§2.1, forside).
- [x] gudhi-sammenligningen er merket `IKKE KJØRT` med grunn (§1.3).
      *Tillegg 2026-12-10:* nå kjørt i poolen, PASS (`1bd56625cef4`, §1.3).
- [x] Pool-tallene har kjøring: `fase11/out/pool/<id>.json`, med EFC-commit og
      kodeblober i `proveniens` (tillegg 2026-12-10).
- [x] Den koeksakte andelen er merket indreprodukt-avhengig (§3.1, §3.3).
- [x] Ingen ny fysikk, lov eller primitiv innført; punkt 4 er `BLOKKERT` (§4).
