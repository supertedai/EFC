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
> **Revisjon 4 (2026-12-17), etter runde 3 av det uavhengige reviewet: BLOCK på
> `6cd5f379`** (`review_PREREG_fase13_6cd5f379.md`). Reviewet anbefalte å gjøre
> de to blokkerende funnene til valg for Morten i stedet for å designe D1 om
> igjen. Det er gjort:
> - R1: konvensjonen E_full er selv en kandidat, **K7**. D0 har fått en
>   leseregel på begge konvensjonene, og RG kan ikke frikjenne randen på E_full
>   (§4.2, §4.3).
> - R2: styrken til D1-regelen mot vingling står nå i §3.2. Svak styrke er lagt
>   fram for Morten som V10 og V11.
> - Middels og lave funn: p-vinduet er FORSLAG, toleransen i D0 er 1e‑6,
>   triplettvalget er V12, den falske `FALLENDE` står ved reglene, og det er en
>   vakt på `rprobe`.
>
> **Revisjon 3 (2026-12-17), etter runde 2 av det uavhengige reviewet: BLOCK på
> `f82afb5b`** (`review_PREREG_fase13_f82afb5b.md`). Rettet:
> - N1: å nulle de ytre kantene gjør at den lineære delen ikke lenger er en
>   gradient. D1 og D3 regnes nå på grafen uten de ytre kantene (E_red, §3.1),
>   med en lineær kontroll som skal gi 0. En ny baseline, D0, gir f_red for
>   oppsettet fra fase 1.2.
> - N2: D1 dømmes nå med Richardson-ekstrapolasjon på to tripletter, med en
>   port for vingling. Regelen og hvordan den oppfører seg på syntetiske kurver,
>   står i `richardson13.py` og `richardson13.json` (§3.2).
> - N3: N = 81 og 101 er tatt ut. D1 bruker N ≤ 61.
> - Middels og lave funn: §7, §4.2 (rekkefølge og manglende e₆₁), V10 (bredden
>   på stoppregelen), §0 (V1-B), og tider og ordlyd.
>
> **Revisjon 2 (2026-12-17), etter uavhengig review: BLOCK på `c1c92e28`**
> (symbiose-reviewer, startet fra sesjonen «TDL fase 1.2»). Notatet med
> linjenumre ligger i sesjonsnotatene (`review_PREREG_fase13_c1c92e28.md`).
> Rettet:
> - B1 og B2: alle f i fase 1.3 regnes på kantmengden fra fase 1.2, med `j = 0` der
>   begge endene er Dirichlet (§3.1). D1u og D1t skiller seg da bare i hoppet ved
>   randen.
> - B3 og B4: `regel_full` gir feil dom på deterministiske kurver. Med sann c = 0
>   og et høyere-ordens ledd gir den `KONSTANT` i 18 av 36 tilfeller ved
>   ε = 1e‑3, og en helt flat kurve gir alltid `MODELLBRUDD`
>   (`styrke13.json`, `deterministisk`). D1 dømmes derfor med en modellfri
>   forholdstest over en dobling av oppløsningen (§3.2). `regel_full` og
>   p-diagnostikken står beskrivende.
> - M1–M6 og L1–L6 er behandlet: randgruppen, en fullstendig §4.3, marginer
>   knyttet til målt ε_R, hva `FORENLIG` betyr for K5, titting bare ved N = 11,
>   og spesifikasjonen av poolparametrene.
>
> Revisjon 1 rettet et internt review (BLOCK, 0.8).

---

## 0. Spørsmålet, og hva svaret kan og ikke kan være

I fase 1.2 ble kontrollarmen centred edge `KONSTANT`. Etter PREREG_fase12 §4.1
betyr det at **instrumentet eller premisset er galt**, og Q2 (dipolen) ble ikke
lest. Rapporten (§1, §8) lister fire mulige årsaker, og ingen av dem er testet.

**Fase 1.3 spør bare: hvilken av årsakene stemmer med målingene?** Den dømmer
ikke dipolen og spør ikke på nytt om resten går mot null. En ny dom over Q2 hører
i en egen forhåndsregistrering (fase 1.4), og den kan bare dømme dipolen når
kontrollen der er ren (§4.4, §6).

Utfallene er per kandidat, og de leses bare gjennom reglene i §4.2:

| Utfall | Betydning |
|---|---|
| `FORENLIG` | Testen ga det kandidaten forutsier. |
| `IKKE FORENLIG` | Testen ga det motsatte av det kandidaten forutsier. |
| `IKKE SKILT` | Testen kunne ikke skille, fordi presisjonen var for lav eller utfallet var i mellomsonen. |
| `IKKE TESTET` | En rad som trengs, mangler (§7), eller testen ble ikke kjørt etter V1 B. |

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
null-fluks på resten av kubeflaten; PREREG_fase12 §1.1 og §1.3). Verdiene ved
N = 61 er fra den tredje bestillingen, som var utenfor PREREG_fase12 §6
(RAPPORT_fase12 §6).

| Arm | N = 15 | 21 | 31 | 41 | 51 | 61 |
|---|---|---|---|---|---|---|
| centred edge | 9.609e‑4 | 3.477e‑4 | 2.982e‑4 | 2.466e‑4 | 2.100e‑4 | 1.841e‑4 |
| centred face | 1.236e‑3 | 1.513e‑3 | 1.445e‑3 | 1.250e‑3 | 1.090e‑3 | 9.689e‑4 |

**«R = 15»-domenet** (fase 1.1, kuben med hjørnene skåret av ved r = 15 og
null-fluks på resten av sideflatene), ved N = 15, 21 og 31:
- centred edge: 9.609e‑4, 3.870e‑4, 4.935e‑4;
- centred face: 1.236e‑3, 1.659e‑3, 1.870e‑3.

Begge stiger fra N = 21.

Det som skiller seg ut:

- Centred edge er **flat på ≈ 4.1e‑3 i kula**. I boksen er den **≈ 20 ganger
  lavere og fortsatt fallende**, og i boksen er face større enn edge. Jo mer av
  randen som er Dirichlet, desto høyere ligger centred edge (boks: 80 punkter;
  R = 15: skårne hjørner; kule: hele randen).
- Boksdataene taler mot en **ren bulk-K5** som forklaring på platået (§1.2).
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
  bredt. Her er det delt i to:
  - **K4i:** premisset feiler også for den isotrope operatoren (face) på et
    påtvunget, eksakt isotropt felt.
  - **K5:** edge-kjernens enkeltkomponent (under).

**K5 er laget etter at fase 1.2-dataene var sett (post hoc).** Den kom fra å lese
den pinnede løseren (`controlled_matrix.py`, sha256 `79b44572…`) mens fase 1.3
ble skrevet.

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
`F′(s) = 2|s|/a₀` er ikke konstant der heller. Med `M = 50`, `G = 1` og
`a₀ = 2` er `g_N/a₀` = 6.25 ved r = 2 og 0.31 ved r = 9. Det meste av kula
utenfor r ≈ 3 ligger altså i MOND- eller overgangsregimet. Face-operatoren har
den isotrope loven som formell grense.

**K5 er nesten sikker ved konstruksjon.** At edge-operatoren har en koeksakt del
som ikke forsvinner på et isotropt felt, følger av regningen over. Testen D1u
sjekker at regningen stemmer på gitteret. Et `FORENLIG` for K5 sier **ikke** at
K5 forklarer den feilede kontrollen i fase 1.2. Hvor mye av platået K5 kan bære,
er et spørsmål om størrelse, og det står beskrivende (§4.2).

**K6, rand × operator (også post hoc, fra det interne reviewet).** Der Dirichlet-
randen kutter gitteret, hopper Φ fra innsiden til 0. Når kjernen er ikke-lineær,
gir hoppet sirkulasjon i plakettene ved randen, i en sone som ikke krymper
relativt når h → 0. Face er også ikke-lineær. Derfor skiller ingen test i fase
1.3 K6 fra K1 eller K3. **K1, K3 og K6 behandles som én gruppe, «randgruppen»
(RG).**

**K7, kantmengdekonvensjonen (post hoc, fra runde 3 av reviewet).** I fase 1.2
ble f regnet på E_full. Kantene der begge endene ligger utenfor R, er med, og de
har nullfluks. Ved N = 11 kommer omtrent 80 % av centred edge-f fra den
konvensjonen (§1.3). Det er i seg selv en instrument- eller randeffekt. K7 sier
at en stor andel av f i fase 1.2 kommer fra konvensjonen: `κ = (f_full − f_red)/f_full`
er stor. Den sier ikke alene at platået ligger utenfor f_red. Om f_red faller
med N, og hvordan κ endrer seg over N = 21–61, rapporteres som beskrivelse ved
siden av (§3.4b).

K5 og K6 berører operatoren som `controlled_matrix.py` tilskriver DOI 31348411
eq. 4. Et utfall `FORENLIG` er et utsagn om kontinuumgrensen eller
randoppførselen til den diskrete representasjonen. Hva det betyr for modellen,
er Mortens vurdering.

### 1.3 Målinger og beregninger gjort før fila ble skrevet

- Ingen rad av D1–D5 (§3) er regnet ut. Ingen f-verdi for et påtvunget felt, en
  glattet rand eller en binær kilde i kula finnes.
- Tallene i §1.1 er fra fase 1.1 og 1.2.
- `fase13/styrke13.py` og `fase13/richardson13.py` er kjørt 2026-12-17
  (§3.2, §3.6). De bruker bare syntetiske kurver og ingen data.
- Reviewet i runde 2 regnet ut et leketøy, ikke en D-rad: w ≡ 1, Φ = r, N = 11
  og 15, med nullede ytre kanter. Det ga en koeksakt andel på 0.030 og 0.017.
  Det er grunnen til E_red i §3.1. I runde 3 løste reviewet konfigurasjonen fra
  fase 1.2 ved **N = 11**, som er utenfor stigen. Centred edge ga
  f = 4.98e‑3 på E_full og 1.00e‑3 på E_red. Centred face ga 4.05e‑4 og 1.78e‑4.
  Disse tallene var kjent før låsing, og de er grunnen til K7. Reviewet målte også tiden for
  `coexact_fraction`: 7.8 s ved N = 31, 37 s ved N = 41 og 211 s / 5.6 GB ved
  N = 51.

---

## 2. Pinner

| Størrelse | Verdi |
|---|---|
| EFC `main`-head ved utkast | `bcc82757b6c16f6680625492c8843e561854ce53` |
| `reports/mcp01-tdl/fase12/PREREG_fase12.md` | `db21ee71f8342b39bcfaf78faf9ee53cd73e4bcde55e491a43b17d888f128578` |
| `reports/mcp01-tdl/pool_fluks12.py` | `acb46b04e921cefcdc8a6b8f5c8192314283383172405c0b40dc3b411218bb26` |
| `reports/mcp01-tdl/fase12/analyse_fase12.py` | `221f3fae747591274976aa5f880cdb2001fdb52f8485fc4d321d345df290a44c` |
| `reports/mcp01-tdl/fase12/styrke_mc.py` | `431312947a1a345d466c7b6ee08a010e055307126cd85470d871808b75b65f59` |
| `reports/mcp01-tdl/fase11/lib_flux.py`, `lib_tdl.py`, `lib_chain.py` | som i PREREG_fase12 §2 |
| `pipelines/efc/native_v2_graph/reconciliation/harness/controlled_matrix.py`, `pipelines/efc/native_v2_graph/kernel/aqual.py` | som i PREREG_fase12 §2 |
| `reports/mcp01-tdl/fase13/styrke13.py`, `styrke13.json`, `richardson13.py`, `richardson13.json` | hashes ved låsing |

Faste parametre er de samme som i fase 1.2: `box_side = 20`, `M = 50`, `G = 1`,
`a₀ = 2.0`, `max_iter = 500`, `tol = 1e-4`, `damping = 0.3`, `R = 9.0` og
kildekule med radius 2.0. Primærmålet er `coexact_euclidean`. Det metriske målet
rapporteres ved siden av og dømmes ikke.

**Ny kode** skrives etter låsing og får uavhengig review før den merges (§7):

- `pool_fluks13.py` (D1–D4). Den importerer `build_kule`, `ball_weights` og
  `check_pins` fra den pinnede `pool_fluks12.py` i stedet for å kopiere dem.
  Den sjekker pinnene, og den har sine egne vakter for N og R (den pinnede
  `main()` nekter R-prober ved N ≥ 41).
- `fase13/analyse_fase13.py` (§4). Den importerer `dom` fra `richardson13.py` uendret.
- **Unntak:** D3 trenger Dirichlet-verdier ≠ 0, og `solve_field` setter
  `rhs[boundary] = 0` uten unntak. D3 bruker derfor en kopi av `solve_field`
  der den eneste endringen er `rhs[boundary] = Φ_b[boundary]`. Kopien skal vise
  med en test at den gir bit-like φ med originalen når `Φ_b = 0`. Det er det
  eneste stedet fase 1.3 bruker løserkode som ikke er pinnet, og det står i
  rapporten.

**Mot titting:** under utvikling og review kjøres koden **bare ved N = 11**.
Alle slike kjøringer logges med N, variant og tid.

---

## 3. Design

Alle testene bruker bare centred-kilden, med begge operatorene. Ingen dipole-rad
kjøres i fase 1.3.

### 3.1 Kantmengden og det analytiske potensialet

**To konvensjoner for kantmengden.**
- **E_full** er konvensjonen fra fase 1.2: alle kantene i kuben. Med Φ = 0
  utenfor R′ er `j = 0` av seg selv på kanter der begge endene har r > R′.
- **E_red** er grafen uten disse kantene, altså bare kanter med minst én ende
  der r ≤ R′. `coexact_fraction` regnes da med B1 og j begrenset til E_red.
  Noder uten kanter igjen faller ut.

Hvorfor (N1): når Φ ≠ 0 utenfor R′ og de ytre kantene bare nulles, er j ikke
lenger en gradient, selv med w ≡ 1. Det gir en koeksakt andel uten noen
ikke-linearitet. På E_red er j med w ≡ 1 en eksakt gradient, både med og uten
hopp. Den koeksakte andelen kommer da bare fra vektene.

- **D1, D3 og D0** dømmes på E_red.
- **D2 og D4** har Φ = 0 utenfor og sammenlignes på E_full direkte med fase 1.2.
- Alle løste rader rapporterer begge konvensjonene.
- **Lineær kontroll (kodetest, ikke en måling):** med w ≡ 1 skal D1u og D1t på
  E_red gi `f < 1e‑12` ved N = 11. Testen logges før første rad.

**Det analytiske potensialet.** `Φ_a(r)` er den analytiske isotrope
AQUAL-løsningen for en jevn kule med masse M = 50 og radius 2:

- `g_N(r) = G·M(<r)/r²`, med `M(<r) = M·(r/2)³` for r < 2 og M ellers.
- `y = g_N/a₀`, `x² = (y² + y√(y² + 4))/2` (løser `x·μ(x) = y` for
  `μ(x) = x/√(1+x²)`), og `g = a₀x`.
- `Φ_a(r; R′) = −∫_r^{R′} g(s) ds`. For r > R′ er `Φ_a > 0`, som fortsetter
  løsningen utenfor kula.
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
`solve_field`. `f = coexact_fraction` regnes på E_red (§3.1).

- **D1u (uten hopp):** `Φ = Φ_a(r; 9)` på alle nodene. Kantene som krysser
  randen, bærer den kontinuerlige verdien.
- **D1t (med hopp):** `Φ = Φ_a(r; 9)` for r ≤ 9 og Φ = 0 for r > 9, med samme
  Dirichlet-mengde som i fase 1.2.
- **Differansen** `Δ_t(N) = f_D1t(N) − f_D1u(N)`. På E_red er den lineære delen
  eksakt i begge variantene, så Δ_t er hoppets koeksakte bidrag **gjennom de
  ikke-lineære vektene**. Δ_t kan være negativ, fordi andelene ikke er additive.
- **Stige:** N ∈ {21, 25, 31, 37, 41, 46, 51, 55, 61}, begge variantene og begge
  modusene: 36 rader. Det er ingen R-prober i D1.

**Dom over D1 (modellfri, N2).** D1 er deterministisk. `regel_full` gir der feil
dom (`styrke13.json`, `deterministisk`): med sann c = 0 og et ledd `(1 + a·h)`
gir den `KONSTANT` i 18 av 36 tilfeller ved ε = 1e‑3. Dommen tas derfor med
funksjonen `dom` i `richardson13.py`, som er normativ og brukes uendret:

1. **Vinglingsporten.** Største relative avvik fra en ikke-stigende tilpasning
   over hele stigen. Er det over `W_max` (FORSLAG 0.02): `IKKE SKILT`.
2. **Flat.** Er `|f₁ − f₂| + |f₂ − f₃| ≤ G_flat·f₃` (FORSLAG 0.05) i begge
   trippletene: `KONSTANT`.
3. **Richardson** på trippletene T1 = (21, 31, 46) og T2 = (25, 37, 55). Begge
   har forholdet 1.5 i h. `p̂ = ln(d₁/d₂)/ln 1.5` og
   `ĉ = f₃ − d₂/(1.5^p̂ − 1)`.
   - Er en triplett ugyldig (`d₁/d₂ ≤ 1`, eller `p̂` utenfor [0.3, 6]):
     `IKKE SKILT`.
   - La `u_k = ĉ_k/f₃,k`. Er `|u₁ − u₂| > G_lo`: `IKKE SKILT`.
   - Er begge `u_k ≥ G_hi`: `KONSTANT`.
   - Ligger begge `u_k` i `[−G_lo, G_lo]`: `FALLENDE`.
   - ellers `IKKE SKILT`.

   FORSLAG: `G_lo = 0.10`, `G_hi = 0.50` (V6).

**Hvordan regelen oppfører seg** (`richardson13.json`). Det er 20 kurver per
celle: `f = c + (1 − c)(h/h₅₅)^p (1 + a·h)/(1 + a·h₅₅)`, med
p ∈ {0.5, 1, 1.5, 2, 3} og a ∈ {−0.5, 0, 0.5, 1}. Vinglingen er lagt på som
`1 + w·sin N`.

| sann c/f(55) | w = 0 | w = 0.01 | w = 0.03 |
|---|---|---|---|
| 0 | 9 F, 11 IS | 3 F, 17 IS | 20 IS |
| 0.05 | 6 F, 14 IS | 1 F, 19 IS | 20 IS |
| 0.10 | 4 F, 16 IS | 20 IS | 20 IS |
| 0.25 | 20 IS | 20 IS | **1 F**, 19 IS |
| 0.50 | 4 K, 16 IS | 7 K, 13 IS | 4 K, 16 IS |
| 0.75 | 13 K, 7 IS | 16 K, 4 IS | 9 K, 11 IS |
| 1.00 | 20 K | 20 K | 20 IS |

(F = `FALLENDE`, K = `KONSTANT`, IS = `IKKE SKILT`.)

Regelen er konservativ. Den gir aldri `KONSTANT` for c ≤ 0.25. Den gir én falsk
`FALLENDE` av 20 ved c = 0.25 og 3 % vingling. Vanligste utfall er `IKKE SKILT`.
`IKKE SKILT` er derfor et forventet utfall, ikke et funn.

**Styrke mot tilfeldig vingling (R2)** (`richardson13.json`, `styrke`). Det er
400 trekk per celle, med normalfordelt relativ vingling med standardavvik w på
hvert punkt, og frø 20261218. Hver celle viser andelen `KONSTANT` for edge ved
sann c/f = 0.75, 0.90 og 1.00, og andelen `FALLENDE` for face ved sann c = 0.
Verdiene står for a = 0 / a = 0.5.

| w | p | edge `KONSTANT`, c = 0.75 | c = 0.90 | c = 1.00 | face `FALLENDE`, c = 0 |
|---|---|---|---|---|---|
| 0.005 | 0.5 | 0.22 / 0.61 | 0.36 / 0.47 | 1.00 / 1.00 | 0.03 / 0.00 |
| 0.005 | 1 | 0.52 / 0.83 | 0.57 / 0.85 | 1.00 / 1.00 | 0.34 / 0.02 |
| 0.005 | 2 | 0.78 / 0.86 | 0.98 / 1.00 | 1.00 / 1.00 | 0.89 / 0.58 |
| 0.01 | 0.5 | 0.19 / 0.30 | 0.36 / 0.35 | 0.78 / 0.82 | 0.02 / 0.01 |
| 0.01 | 1 | 0.32 / 0.54 | 0.38 / 0.56 | 0.79 / 0.80 | 0.11 / 0.05 |
| 0.01 | 2 | 0.66 / 0.71 | 0.83 / 0.91 | 0.77 / 0.79 | 0.52 / 0.34 |
| 0.02 | 0.5 | 0.12 / 0.22 | 0.09 / 0.12 | 0.11 / 0.14 | 0.00 / 0.01 |
| 0.02 | 1 | 0.18 / 0.32 | 0.17 / 0.30 | 0.09 / 0.12 | 0.03 / 0.02 |
| 0.02 | 2 | 0.48 / 0.54 | 0.51 / 0.62 | 0.08 / 0.12 | 0.18 / 0.16 |

**Lesning:**
- `FALLENDE` i face er svært strengt. Ved sann c = 0 og 1 % vingling slår det
  bare til i 1–52 % av tilfellene, og nesten aldri ved p ≤ 1.
- K5 `FORENLIG` krever både edge `KONSTANT` og face `FALLENDE`. Ved 1 %
  vingling er sannsynligheten derfor omtrent 0.2–45 %, også når K5 er
  sann.
- K4i `IKKE FORENLIG` (face `FALLENDE`) er like svak.
- Ved 2 % vingling avviser vinglingsporten de flate kurvene, og
  edge `KONSTANT` faller til høyst 14 % ved c = 1.
- **D1 alene gir derfor stort sett `IKKE SKILT` for K5 og K4i.** Om
  stoppregelen under V10 A slår til, avhenger dermed i stor grad av K7 (og av RG
  og K2), ikke av D1. Det står her før låsing, og V10 og V11 velges med dette
  kjent.
- Regelen gir også **én falsk `FALLENDE` av 20 ved c = 0.25 og 3 % vingling**
  (tabellen over).

**Beskrivende, ingen dom:** `regel_full` på N = 21–61 med ε = 1e‑3 og 1e‑2, med
`p̂`, `6 − p̂` og `χ²(p = 6) − χ²_min` for hver modus og variant, og de to gitrene
fra D5.

D1 kjøres lokalt på Hermes, eller i poolen hvis en rad tar over 2 t (V5).

### 3.3 D2 — R-plasseringsfølsomhet over hele stigen (løst felt)

Avtar følsomheten for hvor randen ligger med N? I fase 1.2 ble den bare målt ved
N = 21 og 31 (mandatets «ε_R over hele stigen»).

- `build_kule` uendret (volumvektet kilde), centred, begge modusene,
  `R′ ∈ {9 − h/4, 9 + h/4}` ved `N ∈ {41, 51, 61}`: 12 pool-rader.
  Nominelle verdier og N = 21/31 er fra fase 1.2. f regnes på E_full,
  som i fase 1.2 (Φ = 0 utenfor), og rapporteres også på E_red.
- Måltall per modus: `ε_R(N)` for alle fem N. Det er **beskrivende**, og verdien
  ved N = 61 bestemmer marginene i §4.2 (M3).
- ε_R sier ikke om randen bidrar til ĉ. En trappefeil som ikke endrer seg når R
  flyttes, gir liten ε_R selv om randen er årsaken. Derfor dømmer D2 ingen
  kandidat. Den beskrives som «R-følsomhet høy / lav / mellom», med
  FORSLAG-terskler 0.05 og 0.02 ved N = 51 og 61 (V8).

### 3.4 D3 — glattet rand (løst felt, analytiske randdata)

Fjerner hoppet i randverdiene og ser om platået i centred edge forsvinner.

- Som `build_kule` (volumvektet kilde, R = 9, samme Dirichlet-mengde), men
  Dirichlet-verdiene er `Φ_b(r_i) = Φ_a(r_i; 9)` for r_i > 9 i stedet for 0. På
  randen er feltet da kontinuerlig og stemmer med den isotrope løsningen ved
  hver nodes egen radius. Løserkopien er beskrevet i §2.
- **f regnes på E_red (§3.1)**, og sammenlignes med f_red fra D0. På E_full ville
  64 % av nodene ved N = 61 bære fluks som fase 1.2 ikke hadde, og den lineære
  delen ville ikke vært en gradient.
- Centred, begge modusene, N ∈ {21, …, 61}: 10 rader. N = 21 og 31 kjøres
  lokalt, N = 41–61 i poolen.
- Måltall: `δ_B(N) = (f_red,D3 − f_red,D0)/f_red,D0` per modus.
- For edge-loven er de isotrope randdataene ikke eksakte. «Glattet» betyr her
  kontinuerlige og fysisk konsistente, ikke eksakte. D3 fjerner hoppet, men ikke
  bulk-anisotropien (K5).
- V3, alternativ B: en mer inngripende glattet rand med volumbrøk-vekter på
  kantene som krysser kula. Den er ikke med.
- Konvergenstiden for D3 edge med Dirichlet ≠ 0 er ukjent (§7).

### 3.4b D0 — baseline for E_red (løst felt)

- Oppsettet fra fase 1.2 uendret (`build_kule`, volumvektet kilde, R = 9,
  Φ = 0 utenfor), centred, begge modusene, N ∈ {21, …, 61}: 10 rader. N = 21 og 31
  kjøres lokalt, N = 41–61 i poolen.
- Gir `f_red,D0(N)`, baselinen for D3.
- **Reproduksjonssjekk:** `f_full,D0` skal være lik f fra fase 1.2. Avviker den med
  mer enn 1e‑6 relativt (FORSLAG; poolnodene er ulike), står det i rapporten, og
  D3 sammenlignes likevel bare med D0.
- **Leseregel (R1):** D0 rapporterer `f_full`, `f_red` og
  `κ(N) = (f_full − f_red)/f_full` per modus og N. κ(61) dømmer K7 (§4.2). Trenden
  i κ over N = 21–61, og om f_red faller med N, står som beskrivelse.

### 3.5 D4 — binær kilde i kula (løst felt)

- Som `build_kule`, men med den binære kilden fra fase 1.1
  (`lib_flux.sources("centred", …, r_source=2.0)`: alle noder med r < 2 får lik
  vekt), centred, begge modusene, N ∈ {21, …, 61}, R = 9: 10 rader. N = 21 og 31
  kjøres lokalt, N = 41–61 i poolen.
- Måltall: `δ_K(N) = (f_binær − f_fase12)/f_fase12` på E_full. Φ = 0 utenfor, så
  sammenligningen med fase 1.2 er direkte. f_red rapporteres også.
- Kildevolumet til den binære kula avviker fra den ideelle med −19.4 %, −7.2 %,
  −6.4 %, −6.2 % og +0.2 % ved N = 21–61. Derfor er δ_K ved N = 61 det
  skarpeste tallet.

### 3.6 Styrketabell for de målte ε (beregnet før låsing, syntetisk)

`fase13/styrke13.py` kjører regelen fra fase 1.2 uendret (`styrke_mc.regel_full`,
fem punkter) på syntetiske kurver `f(h) = c + (1 − c)(h/h₆₁)^p`, normert slik at
`f(61) = 1`. c > 1 gir en kurve som **stiger** mot c, slik platået i fase 1.2
gjorde (c/f(61) = 1.007). Støyen er uavhengig og relativ, ε, med 5000 trekk per
punkt og frø 20261217. Sann c/f(61) går fra 0 til 0.95 i steg på 0.05, og så
0.97, 0.99, 1.00, 1.01 og 1.03. ε-verdiene er de som ble målt i fase 1.2
(0.034, 0.074, 0.15), pluss 0.01 og 0.02. Tallene står i `fase13/styrke13.json`.

Per celle:
1. andel falsk `KONSTANT` / andel `NULL-FORENLIG` i prosent, når sann c = 0;
2. de c/f(61) som gir `KONSTANT` med minst 80 % sannsynlighet, som
   sammenhengende intervaller, fordi styrken ikke er monoton;
3. andel `KONSTANT` og andel `MODELLBRUDD` i prosent ved c/f(61) = 0.97, 1.00 og
   1.03.

| sann `p` | ε = 0.01 | 0.02 | 0.034 | 0.074 | 0.15 |
|---|---|---|---|---|---|
| 0.5 | 7.7/0.0; uoppn. (maks 61 % ved 0.90); 43 / 51 · 31 / 65 · 42 / 51 | 12.2/0.0; uoppn. (maks 53 % ved 0.80); 32 / 60 · 32 / 62 · 33 / 61 | 16.0/0.0; uoppn. (maks 48 % ved 0.75); 30 / 62 · 29 / 63 · 31 / 61 | 26.0/0.0; uoppn. (maks 37 % ved 0.55); 27 / 62 · 25 / 64 · 25 / 64 | 24.5/0.0; uoppn. (maks 27 % ved 0.25); 21 / 62 · 21 / 61 · 20 / 64 |
| 1.0 | 3.9/55.8; 0.35–0.90; 70 / 19 · 32 / 64 · 73 / 18 | 5.1/2.0; uoppn. (maks 73 % ved 0.75); 48 / 41 · 32 / 63 · 49 / 41 | 7.4/0.0; uoppn. (maks 60 % ved 0.85); 35 / 53 · 28 / 64 · 35 / 55 | 12.2/0.0; uoppn. (maks 44 % ved 0.75); 27 / 60 · 26 / 62 · 26 / 62 | 18.9/0.0; uoppn. (maks 31 % ved 0.70); 22 / 61 · 21 / 63 · 21 / 62 |
| 1.5 | 2.7/96.9; 0.20–0.97, 1.03; 93 / 2 · 31 / 65 · 96 / 2 | 3.7/43.7; 0.40–0.95; 72 / 14 · 30 / 64 · 76 / 14 | 5.4/7.1; 0.65–0.85; 51 / 33 · 30 / 62 · 54 / 33 | 8.2/0.0; uoppn. (maks 57 % ved 0.80); 32 / 51 · 25 / 63 · 30 / 56 | 12.7/0.0; uoppn. (maks 36 % ved 0.70); 23 / 58 · 21 / 62 · 20 / 63 |
| 2.0 | 2.9/96.7; 0.15–0.99, 1.01–1.03; 99 / 1 · 32 / 65 · 99 / 1 | 3.4/79.0; 0.25–0.97, 1.03; 94 / 2 · 30 / 64 · 98 / 1 | 4.0/26.7; 0.45–0.95, 1.03; 75 / 12 · 29 / 64 · 84 / 8 | 5.6/0.5; uoppn. (maks 74 % ved 0.80); 44 / 36 · 26 / 63 · 45 / 38 | 9.6/0.0; uoppn. (maks 47 % ved 0.80); 27 / 51 · 21 / 63 · 23 / 59 |
| 3.0 | 3.0/96.4; 0.10–0.99, 1.01–1.03; 99 / 0 · 31 / 65 · 100 / 0 | 2.6/97.0; 0.20–0.99, 1.01–1.03; 99 / 1 · 31 / 63 · 99 / 1 | 2.9/65.7; 0.30–0.99, 1.01–1.03; 99 / 1 · 29 / 63 · 99 / 1 | 4.9/10.3; 0.55–0.97, 1.03; 82 / 9 · 25 / 63 · 95 / 5 | 6.6/0.5; uoppn. (maks 71 % ved 0.90); 46 / 28 · 21 / 63 · 65 / 23 |
| 4.0 | 2.7/96.8; 0.10–0.99, 1.01–1.03; 100 / 0 · 33 / 63 · 100 / 0 | 2.3/97.1; 0.15–0.99, 1.01–1.03; 99 / 1 · 31 / 63 · 99 / 1 | 3.1/86.2; 0.25–0.99, 1.01–1.03; 99 / 1 · 29 / 64 · 99 / 0 | 3.8/21.2; 0.45–0.97, 1.01–1.03; 97 / 3 · 25 / 64 · 99 / 1 | 5.3/3.0; 0.75–0.95, 1.03; 76 / 15 · 22 / 61 · 94 / 6 |

Hver celle viser, skilt med semikolon:
1. falsk `KONSTANT` / `NULL-FORENLIG` i prosent ved c = 0;
2. de c/f(61) med minst 80 % `KONSTANT` («uoppn.» betyr at ingen c når 80 %;
   høyeste styrke og hvor den nås står i parentes);
3. `KONSTANT` / `MODELLBRUDD` i prosent ved c/f(61) = 0.97 · 1.00 · 1.03.

Monte Carlo-usikkerheten er omtrent ±0.7 prosentpoeng.

**En helt flat kurve (c/f(61) = 1.00, ingen h-avhengighet)** gir `KONSTANT` i
bare 21–33 % av trekkene og `MODELLBRUDD` i 61–65 %, uansett ε. Det skjer fordi
p ikke er bestemt når C = 0.

**Lesning:**
- Ved den ε fase 1.2 hadde i centred (0.15), gir regelen nesten aldri
  `NULL-FORENLIG`, og ingen konstant kan påvises med 80 % sannsynlighet i de
  fleste cellene.
- Andelen falsk `KONSTANT` per arm når c = 0, er 5–25 % ved ε = 0.15, avhengig
  av p. Styrketabellen i fase 1.2 regnet bare opp til ε = 1e‑2 og oppga
  2.4–7.8 % (PREREG_fase12 §3.5).
- Rundt platået (c/f(61) ≈ 1) er utfallet `MODELLBRUDD` vanlig. Er kurven helt
  flat, er `MODELLBRUDD` det mest sannsynlige utfallet (61–65 %), og `KONSTANT`
  gis bare i 21–33 %. Kontrollen i fase 1.2 havnet i det minst sannsynlige av
  de to, og det avhang av hvor gitterpunktene i p lå. Tabellen kvantifiserer det, men den endrer ingen dom.
- Tabellen er formatet for kravet om presisjon i fase 1.4 (§6). Den brukes ikke
  til dommer i fase 1.3.

### 3.7 D5 — tilpasningsfølsomhet (beskrivende, ingen ny kjøring)

`regel_full`-tilpasningen gjøres på nytt med ny kode og to pinnede gitre:
(a) 481 punkter jevnt fordelt fra 0.005 til 6.0, og (b) 641 punkter jevnt fordelt
fra 0.005 til 8.0. Begge bruker samme grenseregel (minimum på ytterpunkt ⇒
p-grense).

Det gjøres på fase 1.2-dataene for centred edge og face, og på D1u og D1t ved
N = 21–61 (B3). **Fase 1.2-dommen står uansett utfall.** D5 rapporterer bare
hvilken dom de to gitrene ville gitt. Den gir ingen dom og inngår ikke i §4.2.

---

## 4. Lesning

### 4.1 Hva hver kandidat forutsier

| Test | RG (K1/K3/K6) | K2 kilde | K4i isotropt premiss | K5 bulk-anisotropi |
|---|---|---|---|---|
| D1u edge | — | — | — | `KONSTANT` |
| D1u face | — | — | `KONSTANT` | `FALLENDE` |
| Δ_t(61) (D1t − D1u), edge | stor | — | — | — |
| D3 δ_B(61), edge | platået faller | — | — | platået står |
| D4 δ_K(61), edge | — | stor | — | — |
| D2 ε_R(N) | beskrivende | — | — | — |

K7 sier bare noe om D0: `κ(61)` er stor (platået ligger i `f_full − f_red`).

«—» betyr at kandidaten ikke sier noe om testen.

### 4.2 Regler

Alle tallgrenser merket FORSLAG velges av Morten (§9). Reglene gjelder centred
edge, med mindre noe annet står. Face rapporteres alltid ved siden av.

**Marginer knyttet til målt randfølsomhet (M3).** De regnes ut **først**, fra
D2, før noen regel for RG eller K2 brukes. La `e₆₁ = ε_R,edge(61)` fra D2.
Mangler D2-raden ved N = 61, brukes den største ε_R,edge av N = 41 og 51.
Mangler begge, brukes grunnverdiene, og rapporten sier det.
- `t_B = max(0.10, 2·e₆₁)`
- `T_B = max(0.50, 3·e₆₁)`
- `t_K = max(0.03, 2·e₆₁)`
- `T_K = max(0.10, 3·e₆₁)`

Grunnverdiene og faktorene er FORSLAG (V2, V4, V9). **Presisjonsport:** er
`2·e₆₁ ≥ 0.25`, er randfølsomheten så stor at RG og K2 begge blir `IKKE SKILT`
(FORSLAG, V9).

**K5 (bulk-anisotropi, D1u):**
- `FORENLIG` hvis D1u edge er `KONSTANT` og D1u face er `FALLENDE` (§3.2). Det betyr bare
  at edge-operatoren har en bulk-koeksakt del som ikke forsvinner på et isotropt
  felt (M4).
- `IKKE FORENLIG` hvis D1u edge er `FALLENDE`.
- ellers `IKKE SKILT`.
- **Størrelse (beskrivende, ingen dom):** `f_D1u,edge(61) / f_red,D0,edge(61)`, begge på E_red.
  Det påtvungne feltet er ikke løsningen av den anisotrope loven, så forholdet er
  ikke en test av hvor mye av platået K5 bærer.

**K4i (isotropt premiss, D1u face):**
- `FORENLIG` hvis D1u face er `KONSTANT`.
- `IKKE FORENLIG` hvis D1u face er `FALLENDE`.
- ellers `IKKE SKILT`.

**RG (randgruppen K1/K3/K6, D3 og D1):**
- `FORENLIG` hvis `δ_B(61) ≤ −T_B` **og** `Δ_t(61) ≥ T_B·f_D1t(61)` i edge.
  Den glattede randen fjerner minst T_B av platået, og hoppet bærer minst T_B av
  f med eksakt felt.
- `IKKE FORENLIG` hvis `|δ_B(61)| < t_B` **og** `|Δ_t(61)| < t_B·f_D1t(61)`.
- ellers `IKKE SKILT`.

**RG gjelder bare E_red (R1).** RG dømmes på f_red. `IKKE FORENLIG` for RG
frikjenner derfor bare trapperanden **på E_red**. Den sier ingenting om randen
med konvensjonen E_full; det er K7 som dekker den.

**K7 (kantmengdekonvensjonen, D0):**
- `FORENLIG` hvis `κ_edge(61) ≥ T_7` (FORSLAG 0.5: E_full-konvensjonen bærer
  minst halvparten av f).
- `IKKE FORENLIG` hvis `κ_edge(61) < t_7` (FORSLAG 0.10).
- ellers `IKKE SKILT`.

**K2 (kilde, D4):**
- `FORENLIG` hvis `|δ_K(61)| ≥ T_K`.
- `IKKE FORENLIG` hvis `|δ_K(61)| < t_K`.
- ellers `IKKE SKILT`.

### 4.3 Hva diagnosen fører til (bindende for fase 1.4)

**Trinn 1 — stoppregler. De går foran alt annet.**

| Utfall | Konsekvens |
|---|---|
| K4i `FORENLIG` | Instrumentet (`coexact_fraction` på gitteret) gir en rest også for den isotrope operatoren med eksakt felt. **Fase 1.4 skrives ikke** før dette er forstått. Det trengs en ny diagnose. |
| Ingen av K5, RG, K2 og K7 er `FORENLIG` (V10 A), eller alle er `IKKE FORENLIG` (V10 B) | Fase 1.3 finner ikke årsaken. Det rapporteres som utfallet. Ingen ny kandidat prøves på disse tallene, og fase 1.4 skrives ikke uten en ny diagnose. |

**Trinn 2 — krav til fase 1.4.** Gjelder bare når ingen stoppregel slo til.
Kravene er additive: alle som utløses, gjelder samtidig. `IKKE TESTET` behandles
som `IKKE SKILT`.

| Kandidat | `FORENLIG` | `IKKE SKILT` / `IKKE TESTET` | `IKKE FORENLIG` |
|---|---|---|---|
| K5 | Edge-armene dømmes ikke med den isotrope premissen. Fase 1.4 dømmer bare face, eller trekker fra en edge-baseline med en egen forhåndsregistrert metode. Mortens valg i fase 1.4. | Edge-armene dømmes ikke i fase 1.4. Face kan dømmes. | Ingen krav fra K5. |
| K4i | (stoppregel, trinn 1) | Fase 1.4 har en egen kontroll av face med påtvunget felt, i tillegg til centred face. | Ingen krav fra K4i. |
| RG | Fase 1.4 bruker den glattede randen fra D3, eller en annen forhåndsregistrert rand. Trapperanden brukes ikke. | Fase 1.4 kjører både trapperanden og den glattede randen. Dommen gjelder bare der de to stemmer. | Ingen krav fra RG. Trapperanden kan brukes **på E_red**. På E_full gjelder kravet fra K7. |
| K7 | Fase 1.4 dømmer på E_red, eller på begge konvensjonene, og sier i PREREG hvilken. En dom på E_full alene er ikke tillatt. | Fase 1.4 dømmer på begge konvensjonene. Dommen gjelder bare der de to stemmer. | Ingen krav fra K7. |
| K2 | Fase 1.4 kjører begge kildene. Dommen gjelder bare der de to stemmer. | Som `FORENLIG`. | Ingen krav fra K2. |

### 4.4 Hva en feilet kontroll utløser (skrevet inn på forhånd)

Dette er bindende for fase 1.4 og senere faser:

1. Kontrollen er centred-arma, eller -armene, av den operatoren som dømmes.
2. **Ren kontroll** krever det FORSLAG-et Morten velger (V7):
   - **A:** centred er `NULL-FORENLIG`.
   - **B:** centred er ikke `KONSTANT`, og presisjonen `2σ_c/f(61) < 0.25`.
3. **Dipolen dømmes bare når kontrollen er ren** i samme fase og med samme
   operator, rand, kilde og kantmengde.
4. Feiler kontrollen:
   - Dipole-dommene leses ikke, som i fase 1.2.
   - Ingen ny diagnose starter automatisk.
   - Rapporten lister kandidatene, og serien stopper til Morten bestemmer om den
     skal fortsette, med hvilken design, eller avsluttes.
5. En fase som ikke kan regne ut kontrollen, for eksempel fordi rader mangler,
   leses som en feilet kontroll.

### 4.5 Forfatterens prediksjoner, registrert før kjøring

Alle er **blinde** for D1–D5. Ingen av radene er regnet ut. R1–R3 bygger på K5
og K6, som er laget post hoc (§1.2).

- **R1.** D1u edge er `KONSTANT`, og D1u face er `FALLENDE` (K5 `FORENLIG`).
- **R2.** `f_D1u,edge(61) / f_red,D0,edge(61) < 1/3`. Bulk-anisotropien alene
  bærer ikke platået. Begrunnelsen er boksdataene i §1.1, men de er ikke rene.
- **R3.** RG er `FORENLIG`.
- **R4.** K2 er `IKKE FORENLIG`.
- **R5.** K4i er `IKKE FORENLIG`. Det er en svak prediksjon, fordi face
  `FALLENDE` har lav styrke (§3.2).
- **R6.** K7 er `FORENLIG`. Begrunnelsen er N = 11-tallene i §1.3, og de ligger
  utenfor stigen.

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
  randeffekten (μ(g(R)/a₀) endres), så den skiller ikke RG fra K5.

---

## 6. Forhold til fase 1.4

Q2 kan bare dømmes i en egen forhåndsregistrering, skrevet etter at
`RAPPORT_fase13.md` er lest. Den skal ha:
- stoppreglene og kravene i §4.3, og reglene i §4.4;
- ε fra målte verdier, med en styrketabell som dekker den ε-en, også rundt
  c/f ≈ 1 (§3.6 viser formatet);
- en kontroll som er ren etter §4.4 før dipolen leses.

---

## 7. Beregning

- **Låseorden.** Ingen D1–D4-rad kjøres, lokalt eller i poolen, før fila er
  låst og hashet i `MANIFEST.json` og koden har fått review `PASS`. Ingenting
  bestilles i poolen før det.
- **Review.** `pool_fluks13.py`, løserkopien og `analyse_fase13.py` skal ha
  uavhengig review `PASS` før de merges. Reviewer og verdikt står i rapporten.
- **Pooljobb `tdl13_diag`** i `regnepool/manifest.json` (M6):
  - Parametre: `n` (heltall; {21, 31, 41, 51, 61}, og for D1 også 25, 37, 46 og
    55), `variant` ∈ {`d0`, `d1u`, `d1t`, `d2`, `d3`, `d4`}, `mode` ∈ {`edge`,
    `face`} og `rprobe` ∈ {`nom`, `minus`, `plus`}. `rprobe` ≠ `nom` er bare
    tillatt for `d2`. Skriptet nekter alle andre kombinasjoner.
  - Alle navn skrives med små bokstaver, og ingen verdi er et desimaltall.
    Klienten gjør tallverdier om til heltall (EFC#738). R′ = 9 ± h/4 regnes derfor
    ut i skriptet fra `n` og `rprobe`.
  - Jobben står seks timer på main (ADR-132) før første bestilling.
  - Tidsgrensen er 14 400 s, som for `tdl12_fluks`.
- **Budsjett (L6).**
  - Pool-rader: D0 6 + D2 12 + D3 6 + D4 6 = 30. Ved hver av N = 41, 51 og 61
    er det 10 rader: D2 har 4 (2 moduser × 2 R′), og D0, D3 og D4 har 2 hver.
  - Kule-radene i fase 1.2 tok 102.3–3333.4 s: 430–850 s ved N = 51 og
    1700–3300 s ved N = 61. Det gir anslagsvis 6–12 nodetimer.
  - Køtaket er fem ventende jobber per bestiller, så det trengs minst fem bølger.
  - Konvergenstiden for D3 edge er ukjent.
  - D1 har ingen løser. Kostnaden er `coexact_fraction`, målt til 211 s og
    5.6 GB ved N = 51 på E_full. E_red har omtrent 40 % av kantene. N = 81 og 101
    er tatt ut (N3). D1 går til poolen hvis en rad tar over 2 t lokalt.
- **Lokale rader:** D1 (36) og D0/D3/D4 ved N = 21 og 31 (12). De kjøres på Hermes
  med samme kode og venv-pinne, og hver rad logges.
- **Manglende rader.**
  - Gjelder både lokale rader og pool-rader.
  - En rad med `converged = False` regnes som manglende.
  - Raden kjøres én gang til.
  - Mangler den fortsatt, blir hver kandidat som trenger den, `IKKE TESTET` (§0).
  - For D1 trengs alle tre punktene i begge trippletene. Mangler et punkt som
    ikke er i en triplett (41, 51, 61), regnes vinglingsporten på resten.
- **Avvik.** Alle avvik fra denne fila står i rapporten, med ordrett ordre fra
  Morten der det finnes en.

---

## 8. Rapporten (`RAPPORT_fase13.md`) og exit-check

Rekkefølge:

1. Stoppreglene i §4.3: slo noen til?
2. Kandidater som ble `IKKE FORENLIG`.
3. R1–R6 med utfall, også de som feilet.
4. D1: hele stigen, Richardson-tallene (`p̂`, `u_k`) og vinglingen, per modus og variant.
5. D0 (f_full, f_red, κ), D3 og D4: f og δ med kilde (pool-id eller loggsti).
6. Utfall per kandidat etter §4.2, og kravene fra §4.3.
7. Til slutt, beskrivende: D2, D5, og `regel_full` med p-diagnostikk for D1.

Exit-check:

- [ ] Fila var låst før første D1–D4-rad, og titteloggen (§2) viser bare N = 11.
- [ ] Alle FORSLAG og valgene i §9 er avgjort av Morten før låsing.
- [ ] Ny kode, også løserkopien, har uavhengig review `PASS`, og løserkopien
      har bestått bit-likhetstesten.
- [ ] Φ_a-sjekkene i §3.1 er logget for hver rad.
- [ ] D1 og D3 er regnet på E_red, og D2 og D4 på E_full (§3.1). Den lineære
      kontrollen ga `f < 1e‑12`, og reproduksjonssjekken i D0 står i rapporten.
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
- **B:** D1 og D0 først, og D2–D4 bare hvis K5 ikke blir `FORENLIG`. Det er
  billigere, men da blir RG og K2 `IKKE TESTET` hvis D1 avgjør, og det må stå på
  forhånd. D0 kjøres alltid, så K7 blir aldri `IKKE TESTET` av dette valget.

**V2 — grunnverdier for RG.**
- **A:** `t_B ≥ 0.10` og `T_B ≥ 0.50`.
- **B:** andre verdier.

**V3 — glattet rand.**
- **A:** analytiske randverdier (D3).
- **B:** i tillegg volumbrøk-vekter. Det krever mer ny løserkode.

**V4 — grunnverdier for K2.**
- **A:** `t_K ≥ 0.03` og `T_K ≥ 0.10`.
- **B:** andre verdier.

**V5 — hvor D1 kjøres.**
- **A:** lokalt på Hermes, og i poolen hvis en rad tar over 2 t.
- **B:** alt i poolen.

**V6 — Richardson-regelen i D1.**
- **A:** `W_max = 0.02`, `G_flat = 0.05`, `G_lo = 0.10`, `G_hi = 0.50`, og
  p-vinduet [0.3, 6].
- **B:** andre verdier. Tabellen i §3.2 må da regnes ut på nytt før låsing.
- V6 må bekreftes på nytt hvis V11 B eller V12 B velges, fordi tabellene og
  styrken i §3.2 da endres.

**V7 — «ren kontroll» i §4.4.**
- **A:** centred `NULL-FORENLIG`. Strengt.
- **B:** ikke `KONSTANT`, og `2σ_c/f(61) < 0.25`.

**V8 — grenser for D2-beskrivelsen.**
- **A:** 0.05 og 0.02.
- **B:** andre verdier.

**V9 — faktorene som knytter marginene til ε_R(61), og presisjonsporten.**
- **A:** 2 for de nedre grensene t og 3 for de øvre grensene T. Porten slår til
  når `2·e₆₁ ≥ 0.25`.
- **B:** andre faktorer eller en annen port.

**V10 — bredden på stoppregelen i §4.3.** D1 alene gir stort sett `IKKE SKILT`
(§3.2). Om stoppregelen slår til under A, avhenger derfor i stor grad av K7, RG
og K2.
- **A:** fase 1.4 skrives ikke når ingen av K5, RG, K2 og K7 er `FORENLIG`, også når
  noen er `IKKE SKILT`. Strengt, som i revisjon 1. Anbefalt.
- **B:** fase 1.4 skrives ikke bare når alle fire er `IKKE FORENLIG`. Da kan fase
  1.4 gå videre med kravene for `IKKE SKILT`.

**V11 — face-kriteriet i D1** (R2).
- **A:** som i §3.2. Svak styrke for `FALLENDE`, og det står åpent.
- **B:** et løsere kriterium for `FALLENDE` (for eksempel uten nedre grense på u
  og med `|u₁ − u₂| ≤ 2·G_lo`). Regelen og styrketabellen må da regnes ut på nytt
  og reviewes før låsing.

**V12 — trippletene.**
- **A:** (21, 31, 46) og (25, 37, 55). N = 46 er eneste partall i stigen, og har
  ingen node i origo og en annen trapp.
- **B:** (17, 25, 37) og (25, 37, 55), bare oddetall. De deler to punkter, så
  samsvarskravet blir svakere, og tabellene i §3.2 må regnes ut på nytt.

**V13 — tersklene for K7.**
- **A:** `T_7 = 0.5` og `t_7 = 0.10`.
- **B:** andre verdier.
