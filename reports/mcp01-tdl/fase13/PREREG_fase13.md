# PREREG — MCP-01/02 TDL fase 1.3: diagnose av den feilede kontrollen

Kort: `t_fdfaf6f3` · Forfatter: claude-code (Opus 5.5) · Dato: 2026-12-17
Forgjenger: fase 1.2 (`t_6f7ae030`; rapporten `RAPPORT_fase12.md`, EFC#755)
Mandat: Morten, 2026-12-17, ordrett «ja, skriv fase 1.3 med diagnose først»
(videresendt fra sesjonen «Topologisk dyp læring for EFC»).

> **Status: UTKAST, ULÅST.** Fila låses først på Mortens ord. Da hashes den i
> `fase13/PREREG_fase13.sha256`, `SHA256SUMS` og `MANIFEST.json`, sammen med
> `fase13/styrke13.py` og `fase13/styrke13.json`. Ingen måling av noe fase 1.3
> spør om, er gjort. Det som var kjent før fila ble skrevet, står i §1. **Alle
> terskler som ikke følger av fase 1.2-protokollen, er merket FORSLAG og avgjøres
> av Morten før låsing (§9).**
>
> **Revisjon 1 (2026-12-17), etter internt review: BLOCK, 0.8.** Fem
> blokkerende funn er rettet:
> - B1: kjente data som trekker mot K5 står nå i §1.1.
> - B2: D1 har fått en variant uten rand, slik at operatoren skilles fra randen.
> - B3: feilen om dypt MOND-regime i §1.2 er rettet.
> - B4: §4.3 er gjort fullstendig og additiv.
> - B5: R-probene bærer ikke lenger utfallet `IKKE FORENLIG` for K1.
>
> I tillegg er de tolv lave funnene behandlet, og kravene fra mandatet er lagt
> inn: glattet rand, styrketabell for målt ε, hva en feilet kontroll utløser,
> dipolen først etter ren kontroll, og ingen fjerde boks-bestilling.

---

## 0. Spørsmålet, og hva svaret kan og ikke kan være

I fase 1.2 ble kontrollarmen centred edge `KONSTANT`. Etter PREREG_fase12 §4.1
betyr det at **instrumentet eller premisset er galt**, og Q2 (dipolen) ble ikke
lest. Rapporten (§1, §8) lister fire mulige årsaker, og ingen av dem er testet.

**Fase 1.3 spør bare: hvilken av årsakene stemmer med målingene?** Den dømmer
ikke dipolen og spør ikke på nytt om resten går mot null. En ny dom over Q2 hører
i en egen forhåndsregistrering (fase 1.4), og den kan bare dømme dipolen når
kontrollen der er ren (§6).

Utfallene er per kandidat, og de leses bare gjennom reglene i §4.2:

| Utfall | Betydning |
|---|---|
| `FORENLIG` | Testen ga det kandidaten forutsier. |
| `IKKE FORENLIG` | Testen ga det motsatte av det kandidaten forutsier. |
| `IKKE SKILT` | Testen kunne ikke skille, fordi presisjonen var for lav eller utfallet var i mellomsonen. |
| `IKKE TESTET` | Ingen test i fase 1.3 retter seg mot kandidaten, eller en rad som trengs, mangler (§7). |

Flere kandidater kan være `FORENLIG` samtidig, og ingen rangeres over en annen.
Ingen kandidat blir «bevist». Status på alt: `DERIVED`, ikke `VERIFIED`.
Ingenting her er et utsagn om EFC, om ontologien eller om teoriens
kontinuumsgrense. Det gjelder kandidatrepresentasjonen «Graph-AQUAL på kubisk
gitter», og bare den.

---

## 1. Kjent før denne fila

### 1.1 Data fra fase 1.1 og 1.2

**Kule R = 9** (fase 1.2, volumvektet kilde, Dirichlet Φ = 0 for r > 9):

| Arm | Dom | ĉ | ĉ/f(61) | p̂ | ε |
|---|---|---|---|---|---|
| centred edge | `KONSTANT` | 4.133e‑3 | 1.007 | 5.99 | 0.150 |
| centred face | `UAVKLART` | −7.2e‑8 | −0.002 | 1.15 | 0.151 |
| dipole edge | `KONSTANT` (ikke lest) | 1.202e‑2 | 0.984 | 3.12 | 0.074 |
| dipole face | `KONSTANT` (ikke lest) | 5.017e‑3 | 0.999 | 4.35 | 0.034 |

Målt `f` for centred, euklidsk indreprodukt:

| Arm | N = 21 | 31 | 41 | 51 | 61 |
|---|---|---|---|---|---|
| centred edge | 5.084e‑3 | 4.179e‑3 | 4.323e‑3 | 4.046e‑3 | 4.106e‑3 |
| centred face | 1.324e‑4 | 8.359e‑5 | 6.099e‑5 | 4.525e‑5 | 3.815e‑5 |

Dommen i centred edge står på en χ²-margin på 1.36e‑8 mellom gitterpunktene
`p = 5.975` og `p = 6` (rapporten §0).

ε-probene som relativt avvik fra nominell (`fase12/out/rader.jsonl`):

| Arm | ε_R ved N = 21 (R − h/4, R + h/4) | ε_R ved N = 31 | ε_tol |
|---|---|---|---|
| centred edge | −10.0 %, **−15.0 %** | +1.7 %, +1.6 % | ≤ 2.4e‑4 |
| centred face | +6.3 %, −7.8 % | −8.2 %, **−15.1 %** | ≤ 2.4e‑4 |

**Boksen** (fase 1.1 og 1.2, binær kilde, Dirichlet bare i 80 hjørnenoder,
null-fluks på resten av kubeflaten; PREREG_fase12 §1.1 og §1.3):

| Arm | N = 15 | 21 | 31 | 41 | 51 | 61 |
|---|---|---|---|---|---|---|
| centred edge | 9.609e‑4 | 3.477e‑4 | 2.982e‑4 | 2.466e‑4 | 2.100e‑4 | 1.841e‑4 |
| centred face | 1.236e‑3 | 1.513e‑3 | 1.445e‑3 | 1.250e‑3 | 1.090e‑3 | 9.689e‑4 |

**«R = 15»-domenet** (fase 1.1, kuben med hjørnene skåret av ved r = 15 og
null-fluks på resten av sideflatene): centred edge 9.609e‑4, 3.870e‑4 og
4.935e‑4 ved N = 15, 21 og 31. Den stiger fra N = 21.

Det som skiller seg ut:

- Centred edge er **flat på ≈ 4.1e‑3 i kula**. I boksen er den **≈ 20 ganger
  lavere og fortsatt fallende**, og i boksen er face større enn edge. Jo mer av
  randen som er Dirichlet (boks: 80 punkter; R = 15: skårne hjørner; kule: hele
  randen), desto høyere ligger centred edge.
- Sammenligningen er ikke ren. Boksen har en annen kilde (binær), en annen rand og
  en singulær drenering gjennom åtte punkter. Fluksen nær hjørnene kan dominere
  `‖j‖²` i nevneren til `coexact_fraction`, og det er ikke målt.
- Disse dataene ble sett før kandidatene i §1.2 ble skrevet.

### 1.2 Kandidatene

Fra rapporten for fase 1.2:
- **K1, randen.** Den trappeformede kuleranden gir en rest som ikke forsvinner
  med N.
- **K2, kilden.** Den volumvektede kilden, som er ny kode i fase 1.2.
- **K3, korrelert trappefeil.** Den løfter alle punktene i stigen sammen.
- **K4, premisset.** Premisset om symmetri er galt. Rapporten formulerer det
  bredt. Her deles det i to:
  - **K4i, isotropt premiss på gitteret:** premisset feiler også for den isotrope
    loven når feltet regnes på gitteret.
  - **K5, edge-kjernens enkeltkomponent** (under).

**K5 er laget etter at fase 1.2-dataene var sett (post hoc).** Den kom fra å lese
den pinnede løseren (`controlled_matrix.py`, sha256 `79b44572…`) mens fase 1.3
ble skrevet. Ingen kode er kjørt for å sjekke den.

- `edge`: `w_e = μ(|Φ_i − Φ_j| / (a₀h))`, altså μ av **én** gradientkomponent,
  den langs kanten (`edge_weights`, «DOI eq. 4»).
- `face`: `w_e = μ(|½(∇Φ_i + ∇Φ_j)| / a₀)`, altså μ av **hele**
  gradientnormen (`face_weights`, «KT6»).
- Fluksen er i begge modusene `j_e = w_e·(Φ_j − Φ_i)/h`.

Når h → 0 for et glatt Φ, går edge-fluksen langs akse i mot `j_i = F(∂_iΦ)`
med `F(s) = μ(|s|/a₀)·s`. Det er en anisotrop konstitutiv lov, ikke den
isotrope `j = μ(|∇Φ|/a₀)∇Φ`. For den er

  `(∇×j)_z = [F′(∂_yΦ) − F′(∂_xΦ)]·∂_x∂_yΦ`,

og det er generelt ikke null for et radialt Φ. F′ er konstant bare i det dypt
Newtonske regimet (μ → 1). I dypt MOND-regime er `μ(x) ≈ x`, så
`F′(s) = 2|s|/a₀` er ikke konstant, og resten er ikke null der heller. Med
`M = 50`, `G = 1` og `a₀ = 2` er `g_N/a₀` = 6.25 ved r = 2 og 0.31 ved r = 9.
Det meste av kula utenfor r ≈ 3 ligger altså i MOND- eller overgangsregimet.
Face-operatoren har den isotrope loven som formell grense. Der gjelder
premisset i PREREG_fase12 §4.1, `∇μ ∥ ∇Φ`.

**K6, rand × operator (også post hoc, fra det interne reviewet).** Der Dirichlet-
randen kutter gitteret, bærer kantene som krysser randen `F(ΔΦ/h)`, mens
kantene langs randen bærer 0. Med en ikke-lineær F gir det sirkulasjon i
plakettene ved randen, i en sone som ikke krymper relativt når h → 0. K6 er en
spesialisering av K1 som bare gjelder når kjernen er ikke-lineær. §1.1 trekker
mot en ren bulk-K5 og mot K6: kula med full Dirichlet-rand ligger høyest.

K5 og K6 berører operatoren som `controlled_matrix.py` tilskriver DOI 31348411
eq. 4. Et utfall `FORENLIG` er et utsagn om kontinuumgrensen eller
randoppførselen til den diskrete representasjonen. Hva det betyr for modellen,
er Mortens vurdering.

### 1.3 Målinger og beregninger gjort før fila ble skrevet

- Ingen rad av D1–D5 (§3) er regnet ut. Ingen f-verdi for et påtvunget felt, en
  glattet rand eller en binær kilde i kula finnes.
- Tallene i §1.1 er fra fase 1.1 og 1.2.
- `fase13/styrke13.py` er kjørt (§3.6), 2026-12-17. Den bruker bare
  syntetiske kurver og ingen data.

---

## 2. Pinner

| Størrelse | Verdi |
|---|---|
| EFC `main`-head ved utkast | `bcc82757b6c16f6680625492c8843e561854ce53` |
| `fase12/PREREG_fase12.md` | `db21ee71f8342b39bcfaf78faf9ee53cd73e4bcde55e491a43b17d888f128578` |
| `pool_fluks12.py` | `acb46b04e921cefcdc8a6b8f5c8192314283383172405c0b40dc3b411218bb26` |
| `fase12/analyse_fase12.py` | `221f3fae747591274976aa5f880cdb2001fdb52f8485fc4d321d345df290a44c` |
| `fase12/styrke_mc.py` | `431312947a1a345d466c7b6ee08a010e055307126cd85470d871808b75b65f59` |
| `fase11/lib_flux.py`, `lib_tdl.py`, `lib_chain.py`, `controlled_matrix.py`, `aqual.py` | som i PREREG_fase12 §2 |
| `fase13/styrke13.py`, `fase13/styrke13.json` | hashes ved låsing |

Faste parametre er de samme som i fase 1.2: `box_side = 20`, `M = 50`, `G = 1`,
`a₀ = 2.0`, `max_iter = 500`, `tol = 1e-4`, `damping = 0.3`, `R = 9.0` og
kildekule med radius 2.0. Primærmålet er `coexact_euclidean`. Det metriske målet
rapporteres ved siden av og dømmes ikke.

**Ny kode** skrives etter låsing og får uavhengig review før den merges (§7):

- `pool_fluks13.py` (D1–D4). Den importerer `build_kule`, `ball_weights` og
  `check_pins` fra den pinnede `pool_fluks12.py` i stedet for å kopiere dem.
  Den sjekker pinnene, og den har sine egne vakter for N og R (den pinnede
  `main()` nekter R-prober ved N ≥ 41).
- `fase13/analyse_fase13.py` (§4). Den bruker `styrke_mc.regel_full` uendret.
- **Unntak:** D3 trenger Dirichlet-verdier ≠ 0, og `solve_field` setter
  `rhs[boundary] = 0` uten unntak. D3 bruker derfor en kopi av `solve_field`
  der den eneste endringen er `rhs[boundary] = Φ_b[boundary]`. Kopien skal vise
  med en test at den gir bit-like φ med originalen når `Φ_b = 0`. Det er det
  eneste stedet fase 1.3 bruker løserkode som ikke er pinnet, og det står i
  rapporten.

**Mot titting:** under utvikling og review kjøres koden bare ved N = 11 eller
ved en R utenfor {9, 9 ± h/4}. Alle slike kjøringer logges med N, R og tid.

---

## 3. Design

Alle testene bruker bare centred-kilden, med begge operatorene. Ingen dipole-rad
kjøres i fase 1.3.

### 3.1 Det analytiske potensialet

`Φ_a(r)` er den analytiske isotrope AQUAL-løsningen for en jevn kule med masse
M = 50 og radius 2:

- `g_N(r) = G·M(<r)/r²`, med `M(<r) = M·(r/2)³` for r < 2 og M ellers.
- `y = g_N/a₀`, `x² = (y² + y√(y² + 4))/2` (løser `x·μ(x) = y` for
  `μ(x) = x/√(1+x²)`), og `g = a₀x`.
- `Φ_a(r; R′) = −∫_r^{R′} g(s) ds`. For r > R′ blir integralet negativt, så
  `Φ_a(r; R′) > 0`. Det fortsetter løsningen utenfor kula.
- Fortegnet stemmer med løseren: `L_wφ = −4πGρh²` med Φ = 0 på randen gir
  Φ′ = g > 0.
- Integralet regnes ut med `scipy.integrate.quad` (relativ toleranse 1e‑12) for
  hver node, og **på nytt for hver R′** ∈ {9, 9 − h/4, 9 + h/4}.
- **Sjekker uten måling, påkrevd i koden og logget per rad:**
  `max|x·μ(x) − y| < 1e‑10` over nodene, og `Φ_a(R′; R′) = 0`.

### 3.2 D1 — operatortesten (påtvunget felt, ingen løser)

Begge operatorene brukes på det **samme påtvungne, eksakt isotrope**
potensialet. Fluksen regnes med de pinnede funksjonene `edge_weights` og
`face_weights` (med `gradient_centered`) og `j_e = w_e·(Φ_j − Φ_i)/h`, som i
`solve_field`. `f = coexact_fraction(B1, j)` regnes som i `pool_fluks12.py`.

- **D1u (uten rand):** `Φ = Φ_a(r; 9)` på **alle** nodene i kuben, også for
  r > 9. Ingen Dirichlet-kutt. Det måler bulk-anisotropien (K5), uten rand.
  N ∈ {21, 31, 41, 51, 61} × 2 moduser = 10 rader.
- **D1t (med trappekutt):** `Φ = Φ_a(r; R′)` for r ≤ R′ og Φ = 0 for r > R′, med
  samme Dirichlet-mengde som i fase 1.2, for R′ ∈ {9, 9 − h/4, 9 + h/4}.
  N ∈ {21, …, 61} × 2 moduser × 3 R′ = 30 rader.
- **Differansen** `Δ_t(N) = f_D1t(N; 9) − f_D1u(N)` per modus. Den er
  beskrivende og måler randens bidrag når feltet er eksakt.

Alle 40 radene kjøres lokalt på Hermes, eller i poolen hvis én rad tar over 2 t
(V5).

**Dom over D1u per modus:** regelen fra fase 1.2 brukes uendret
(`styrke_mc.regel_full` på N = 21–61; fallbacken DROPP‑21 i regelen er tillatt,
som i fase 1.2). D1u er deterministisk og har ingen målt støy. ε i χ² er derfor
**en konvensjon, ikke støy**: FORSLAG `ε = 1e‑3`, gulvet fra PREREG_fase12 §3.2
(V6). Med så lav ε kan rest-ledd av høyere orden gi `MODELLBRUDD`. Det står da
som utfallet.

**Dom over D1t per modus:** som for D1u, med `ε = max(ε_R, 1e‑3)`. ε_R er
største relative avvik ved R′ = 9 ± h/4 over N = 21 og 31, som i fase 1.2. Her
er ε et mål på randfølsomheten, også det en konvensjon.

### 3.3 D2 — R-plasseringsfølsomhet over hele stigen (løst felt)

Avtar følsomheten for hvor randen ligger med N? I fase 1.2 ble den bare målt ved
N = 21 og 31 (mandatets «ε_R over hele stigen»).

- `build_kule` uendret (volumvektet kilde), centred, begge modusene,
  `R′ ∈ {9 − h/4, 9 + h/4}` ved `N ∈ {41, 51, 61}`. Det er 12 pool-rader.
  Nominelle verdier og N = 21/31 er fra fase 1.2.
- Måltall per modus: `ε_R(N)` for alle fem N. Det er **beskrivende**.
- ε_R sier ikke om randen bidrar til ĉ. En trappefeil som ikke endrer seg når R
  flyttes (K3), gir liten ε_R selv om randen er årsaken. Derfor bærer D2 ikke
  `IKKE FORENLIG` for K1 (§4.2). Utfallet heter «R-følsomhet høy / lav /
  mellom», med FORSLAG-terskler 0.05 og 0.02 ved N = 51 og 61.

### 3.4 D3 — glattet rand (løst felt, analytiske randdata)

Fjerner hoppet i randverdiene og ser om platået i centred edge forsvinner.

- Som `build_kule` (volumvektet kilde, R = 9, samme Dirichlet-mengde), men
  Dirichlet-verdiene er `Φ_b(r_i) = Φ_a(r_i; 9)` for r_i > 9 i stedet for 0. På
  randen er feltet da kontinuerlig og stemmer med den isotrope løsningen ved
  hver nodes egen radius. Løserkopien er beskrevet i §2.
- Centred, begge modusene, N ∈ {21, …, 61}. Det er 10 rader: N = 21 og 31
  lokalt, N = 41–61 i poolen.
- Måltall: `δ_B(N) = (f_D3 − f_fase12)/f_fase12` per modus.
- For edge-loven er de isotrope randdataene ikke eksakte. «Glattet» betyr her
  kontinuerlige og fysisk konsistente, ikke eksakte. Dermed fjerner D3 hoppet
  ved randen (K1, K6), men ikke bulk-anisotropien (K5).
- FORSLAG (V3), `A_rand`: en mer inngripende glattet rand, med volumbrøk-vekter
  på kantene som krysser kula, er ikke med.

### 3.5 D4 — binær kilde i kula (løst felt)

- Som `build_kule`, men med den binære kilden fra fase 1.1
  (`lib_flux.sources("centred", …, r_source=2.0)`: alle noder med r < 2 får lik
  vekt), centred, begge modusene, N ∈ {21, …, 61}, R = 9. Det er 10 rader:
  N = 21 og 31 lokalt, N = 41–61 i poolen.
- Måltall: `δ_K(N) = (f_binær − f_fase12)/f_fase12`.
- Kildevolumet til den binære kula avviker fra den ideelle med −19.4 %, −7.2 %,
  −6.4 %, −6.2 % og +0.2 % ved N = 21–61. Derfor er δ_K ved N = 61 det
  skarpeste tallet.

### 3.6 Styrketabell for de målte ε (beregnet før låsing, syntetisk)

`fase13/styrke13.py` kjører regelen fra fase 1.2 uendret (`styrke_mc.kjoer` →
`regel_full`, fem punkter) på syntetiske kurver `f = c + C·h^p` med uavhengig
relativ støy ε. Det er 5000 trekk per punkt, frø 20261217, og sann `c/f(61)` går
fra 0 til 0.95 i steg på 0.05. ε-verdiene er de som ble målt i fase 1.2
(0.034, 0.074, 0.15), pluss 0.01 og 0.02. Tallene står i `fase13/styrke13.json`.

Per celle: andel falsk `KONSTANT` / andel `NULL-FORENLIG` (i %) når sann c = 0,
og hvilke `c/f(61)` som gir `KONSTANT` med minst 80 % sannsynlighet.

| sann `p` | ε = 0.01 | 0.02 | 0.034 | 0.074 | 0.15 |
|---|---|---|---|---|---|
| 0.5 | 7.7 / 0.0; uoppn. (maks 61 % ved 0.90) | 12.2 / 0.0; uoppn. (53 % ved 0.80) | 16.0 / 0.0; uoppn. (48 % ved 0.75) | 26.0 / 0.0; uoppn. (37 % ved 0.55) | 24.5 / 0.0; uoppn. (27 % ved 0.25) |
| 1.0 | 3.9 / 55.8; fra 0.35 | 5.1 / 2.0; uoppn. (73 % ved 0.75) | 7.4 / 0.0; uoppn. (60 % ved 0.85) | 12.2 / 0.0; uoppn. (44 % ved 0.75) | 18.9 / 0.0; uoppn. (31 % ved 0.70) |
| 1.5 | 2.7 / 96.9; fra 0.20 | 3.7 / 43.7; fra 0.40 | 5.4 / 7.1; fra 0.65 | 8.2 / 0.0; uoppn. (57 % ved 0.80) | 12.7 / 0.0; uoppn. (36 % ved 0.70) |
| 2.0 | 2.9 / 96.7; fra 0.15 | 3.4 / 79.0; fra 0.25 | 4.0 / 26.7; fra 0.45 | 5.6 / 0.5; uoppn. (74 % ved 0.80) | 9.6 / 0.0; uoppn. (47 % ved 0.80) |
| 3.0 | 3.0 / 96.4; fra 0.10 | 2.6 / 97.0; fra 0.20 | 2.9 / 65.7; fra 0.30 | 4.9 / 10.3; fra 0.55 | 6.6 / 0.5; uoppn. (71 % ved 0.90) |
| 4.0 | 2.7 / 96.8; fra 0.10 | 2.3 / 97.1; fra 0.15 | 3.1 / 86.2; fra 0.25 | 3.8 / 21.2; fra 0.45 | 5.3 / 3.0; fra 0.75 |

«fra x» betyr fra x og opp til 0.95, det høyeste som er regnet ut. «uoppn.»
betyr at ingen c gir 80 %; høyeste styrke og hvor den nås står i parentes.
Monte Carlo-usikkerheten er omtrent ±0.5 prosentpoeng ved 5000 trekk.

**Lesning:**
- Ved den ε fase 1.2 faktisk hadde i centred (0.15), gir regelen nesten aldri
  `NULL-FORENLIG` (0–3 %), og ingen konstant under 0.75·f(61) finnes med 80 %
  sannsynlighet.
- Andelen falsk `KONSTANT` per arm når c = 0, er 5–25 % ved ε = 0.15, avhengig av
  p. Det er langt over de 2–3 % som styrketabellen i fase 1.2 oppga for
  ε ≤ 1e‑2. **Kontrollen i fase 1.2 kunne derfor feile av støy alene
  med en sannsynlighet som ikke var beregnet.** Tabellen kvantifiserer det, men
  den endrer ingen dom.
- Den samme tabellen er grunnlaget for kravet om presisjon i fase 1.4 (§6).

### 3.7 D5 — tilpasningsfølsomhet (beskrivende, ingen ny kjøring)

Fase 1.2-dataene for centred edge tilpasses på nytt, med ny kode og to pinnede
gitre: (a) 481 punkter jevnt fordelt fra 0.005 til 6.0, og (b) 641 punkter jevnt
fordelt fra 0.005 til 8.0. Begge bruker samme grenseregel som `regel_full`
(minimum på ytterpunkt ⇒ p-grense). **Fase 1.2-dommen står uansett utfall.**
D5 rapporterer bare hvilken dom de to gitrene ville gitt. Den gir ingen dom og
inngår ikke i §4.2. K3 berøres, men testes ikke.

---

## 4. Lesning

### 4.1 Hva hver kandidat forutsier

| Test | K1/K6 rand | K2 kilde | K3 korrelert trappefeil | K4i isotropt premiss på gitteret | K5 bulk-anisotropi |
|---|---|---|---|---|---|
| D1u edge | — | — | — | — | `KONSTANT` |
| D1u face | — | — | — | `KONSTANT` | `NULL-FORENLIG` |
| D1t − D1u (Δ_t), edge | stor (K6) | — | — | — | — |
| D2 ε_R(N) | (beskrivende) | — | — | — | — |
| D3 δ_B(61), edge | platået faller | — | — | — | platået står |
| D4 δ_K(61), edge | — | stor | — | — | — |

«—» betyr at kandidaten ikke sier noe om testen.

### 4.2 Regler

Alle tallgrenser merket FORSLAG velges av Morten (§9). Alle regler gjelder
centred edge, med mindre noe annet står. Face rapporteres alltid ved siden av.

**K5 (bulk-anisotropi, D1u):**
- `FORENLIG` hvis D1u edge er `KONSTANT` **og** D1u face er `NULL-FORENLIG`.
- `IKKE FORENLIG` hvis D1u edge er `NULL-FORENLIG`.
- ellers `IKKE SKILT`. `MODELLBRUDD` i en av modusene teller aldri for K5.
- **Størrelse (beskrivende, ingen dom):** `ĉ_D1u,edge / ĉ_fase12,edge`
  rapporteres med `c_max` for begge. Det påtvungne feltet er ikke løsningen av
  den anisotrope loven, så forholdet er ikke en test.

**K4i (isotropt premiss på gitteret, D1u face):**
- `FORENLIG` hvis D1u face er `KONSTANT`.
- `IKKE FORENLIG` hvis D1u face er `NULL-FORENLIG`.
- ellers `IKKE SKILT`.

**K1/K6 (rand, D3 og D1t):**
- `FORENLIG` hvis `δ_B(61) ≤ −T_B` (FORSLAG `T_B = 0.5`: den glattede randen
  fjerner minst halvparten av f(61)) **og** `Δ_t(61) ≥ T_B·f_D1t(61; 9)` i edge.
- `IKKE FORENLIG` hvis `|δ_B(61)| < t_B` (FORSLAG `t_B = 0.10`) **og**
  `|Δ_t(61)| < t_B·f_D1t(61; 9)`.
- ellers `IKKE SKILT`.
- K6 skilles fra ren K1 bare beskrivende: et stort Δ_t i edge og et lite Δ_t i
  face peker mot K6.

**K2 (kilde, D4):**
- `FORENLIG` hvis `|δ_K(61)| ≥ T_K` (FORSLAG `T_K = 0.10`).
- `IKKE FORENLIG` hvis `|δ_K(61)| < t_K` (FORSLAG `t_K = 0.03`).
- ellers `IKKE SKILT`.

**K3 (korrelert trappefeil):** `IKKE TESTET`. D2 og D5 står som beskrivelse.

### 4.3 Hva diagnosen fører til (bindende for fase 1.4)

Konsekvensene er **additive**. Hver kandidat som blir `FORENLIG`, legger sitt
krav på fase 1.4, og alle kravene gjelder samtidig. Ingen kandidat rangeres.

| Utfall | Krav til fase 1.4 |
|---|---|
| K5 `FORENLIG` | Edge-armene kan ikke dømmes med den isotrope premissen. Fase 1.4 dømmer bare face, eller trekker fra en edge-baseline med en egen forhåndsregistrert metode. Valget er Mortens og tas i fase 1.4. |
| K5 `IKKE SKILT` | Edge-armene dømmes ikke i fase 1.4 før K5 er avgjort. Face kan dømmes. |
| K5 `IKKE FORENLIG` | Ingen begrensning fra K5. |
| K4i `FORENLIG` | Instrumentet (`coexact_fraction` på gitteret) gir en rest også for den isotrope loven med eksakt felt. **Fase 1.4 skrives ikke** før dette er forstått. Det er en ny diagnose, ikke en del av fase 1.4. |
| K4i `IKKE SKILT` | Fase 1.4 må ha en egen kontroll av face med påtvunget felt. |
| K1/K6 `FORENLIG` | Fase 1.4 bruker den glattede randen fra D3, eller en annen rand som er forhåndsregistrert. Trapperanden fra fase 1.2 brukes ikke. |
| K1/K6 `IKKE SKILT` | Fase 1.4 kjører både trapperanden og den glattede randen og rapporterer begge. Dommen gjelder bare der de to stemmer. |
| K2 `FORENLIG` | Fase 1.4 kjører begge kildene. Dommen gjelder bare der de to stemmer. |
| Ingen `FORENLIG`, og K5 og K1/K6 ikke `IKKE SKILT` | Fase 1.3 finner ikke årsaken. Det rapporteres som utfallet. Ingen ny kandidat prøves på disse tallene, og fase 1.4 skrives ikke uten en ny diagnose. |

### 4.4 Hva en feilet kontroll utløser (skrevet inn på forhånd)

Dette er bindende for fase 1.4 og senere faser:

1. Kontrollen er centred-arma, eller -armene, av den operatoren som dømmes.
2. **Ren kontroll** krever det FORSLAG-et Morten velger (V7):
   - **A:** centred er `NULL-FORENLIG`.
   - **B:** centred er ikke `KONSTANT`, og presisjonen `2σ_c/f(61) < 0.25`.
3. **Dipolen dømmes bare når kontrollen er ren** i samme fase og med samme
   operator, rand og kilde.
4. Feiler kontrollen:
   - Dipole-dommene leses ikke, som i fase 1.2.
   - Ingen ny diagnose starter automatisk.
   - Rapporten lister kandidatene, og serien stopper til Morten bestemmer om den
     skal fortsette, med hvilken design, eller avsluttes.
5. En fase som ikke kan regne ut kontrollen, for eksempel fordi rader mangler,
   leses som en feilet kontroll.

### 4.5 Forfatterens prediksjoner, registrert før kjøring

Alle er **blinde** for D1–D5. Ingen av radene er regnet ut. R1 og R2 bygger på
K5 og K6, som er laget post hoc (§1.2).

- **R1.** D1u edge er `KONSTANT`, og D1u face er `NULL-FORENLIG` (K5
  `FORENLIG`).
- **R2.** `ĉ_D1u,edge / ĉ_fase12,edge < 1/3`. Bulk-anisotropien alene bærer ikke
  platået. Begrunnelsen er boksdataene i §1.1, men de er ikke rene.
- **R3.** K1/K6 er `FORENLIG` (den glattede randen fjerner minst halvparten av
  f(61) i edge).
- **R4.** K2 er `IKKE FORENLIG`.

**Ikke testet uansett utfall:** dipolen, H_mek og om resten går mot null.

---

## 5. Hva som ikke er med

- Ingen dipole-rad, ingen dom over Q2 og ingen ny dom over Q1.
- Ingen ny modellform, ingen ny lov og ingen ny primitiv. De analytiske
  randdataene i D3 er en annen diskretisering av samme Dirichlet-problem, ikke ny
  fysikk.
- **Boks N = 61 dipole edge bestilles ikke en fjerde gang.** Den er beskrivende
  og utenfor spørsmålet.
- `a₀ = 0.5` er ikke med. Den ville flyttet både bulk-anisotropien og
  randeffekten (μ(g(R)/a₀) endres), så den skiller ikke K1/K6 fra K5.

---

## 6. Forhold til fase 1.4

Q2 kan bare dømmes i en egen forhåndsregistrering, skrevet etter at
`RAPPORT_fase13.md` er lest. Den skal ha:

- kravene fra §4.3 og §4.4;
- ε fra målte verdier, med en styrketabell som dekker den ε-en (§3.6 viser
  formatet);
- en kontroll som er ren etter §4.4 før dipolen leses.

---

## 7. Beregning

- **Låseorden.** Ingen D1–D4-rad kjøres, lokalt eller i poolen, før fila er
  låst og hashet i `MANIFEST.json` og koden har fått review `PASS`. Ingenting
  bestilles i poolen før det.
- **Review.** `pool_fluks13.py`, løserkopien og `analyse_fase13.py` skal ha
  uavhengig review `PASS` før de merges. Reviewer og verdikt står i rapporten.
- **Pool.** En ny jobb `tdl13_diag` registreres i `regnepool/manifest.json`, med
  parameternavn i små bokstaver (EFC#738). Den står seks timer på main (ADR-132)
  før første bestilling. Det gir 24 pool-rader (D2: 12, D3: 6, D4: 6), og 64 hvis
  D1 også må i poolen. Tidsgrensen er 14 400 s, som for `tdl12_fluks`. Til
  sammenligning tok kule-radene i fase 1.2 430–850 s ved N = 51 og 1700–3300 s
  ved N = 61. Køtaket er fem ventende jobber per bestiller.
- **Lokale rader:** D1 (40), D3 og D4 ved N = 21 og 31 (8). De kjøres på Hermes
  med samme kode og venv-pinne, og hver rad logges.
- **Manglende rader.** Én ny kjøring per rad som feiler eller tidsavbryter,
  lokalt eller i poolen. Mangler raden fortsatt, blir hver kandidat som trenger
  den, `IKKE TESTET` (§0).
- **Avvik.** Alle avvik fra denne fila står i rapporten, med ordrett ordre fra
  Morten der det finnes en.

---

## 8. Rapporten (`RAPPORT_fase13.md`) og exit-check

Rekkefølge:

1. Kandidater som ble `IKKE FORENLIG`, først.
2. R1–R4 med utfall, også de som feilet.
3. ε og konvensjonene for D1u og D1t.
4. D1–D4 med tall og kilde (pool-id eller loggsti).
5. Utfallene per kandidat etter §4.2, og kravene fra §4.3.
6. D2 og D5 til slutt, beskrivende.

Exit-check:

- [ ] Fila var låst før første D1–D4-rad, og titteloggen (§2) viser bare N = 11
      eller R utenfor stigen.
- [ ] Alle FORSLAG og valgene i §9 er avgjort av Morten før låsing.
- [ ] Ny kode, også løserkopien, har uavhengig review `PASS`, og løserkopien
      har bestått bit-likhetstesten.
- [ ] Φ_a-sjekkene i §3.1 er logget for hver rad.
- [ ] Hver kandidat har et utfall fra §4.2, også `IKKE TESTET`.
- [ ] Ingen dom over dipolen og ingen ny dom over Q1. D5 endrer ingen dom.
- [ ] Hvert tall har kjøring og hash.
- [ ] Ingen utsagn om EFC.

---

## 9. Valg som Morten tar før låsing

Terskler og valg som ikke følger av fase 1.2-protokollen. Utkastets forslag er A.

**V1 — omfang og rekkefølge.**
- **A:** D1–D4 kjøres alle, uansett utfall av D1. Det hindrer at det som ble sett
  i D1, styrer hva som kjøres etterpå. Anbefalt.
- **B:** D1 først, og D2–D4 bare hvis K5 ikke blir `FORENLIG`. Det er billigere.
  Da må det stå på forhånd at K1/K6 og K2 blir `IKKE TESTET` hvis D1 avgjør.

**V2 — `T_B` og `t_B` for K1/K6.**
- **A:** `T_B = 0.5`, `t_B = 0.10`.
- **B:** andre verdier.

**V3 — glattet rand.**
- **A:** analytiske randverdier (D3 som beskrevet).
- **B:** i tillegg volumbrøk-vekter på kantene som krysser kula. Det krever mer ny
  løserkode.

**V4 — `T_K` og `t_K` for K2.**
- **A:** `T_K = 0.10`, `t_K = 0.03`.
- **B:** andre verdier.

**V5 — hvor D1 kjøres.**
- **A:** lokalt på Hermes, som ε-probene i fase 1.2.
- **B:** i poolen.

**V6 — konvensjonell ε for D1u**, som er deterministisk.
- **A:** `ε = 1e‑3`, gulvet fra fase 1.2.
- **B:** `ε = 1e‑2`. Det er mer tolerant for rest-ledd av høyere orden, men har
  lavere styrke (§3.6).

**V7 — «ren kontroll» i §4.4.**
- **A:** centred `NULL-FORENLIG`. Strengt.
- **B:** ikke `KONSTANT`, og `2σ_c/f(61) < 0.25`.

**V8 — grenser for D2-beskrivelsen** («R-følsomhet høy / lav»).
- **A:** 0.05 og 0.02.
- **B:** andre verdier.
