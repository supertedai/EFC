# PREREG — MCP-01/02 TDL fase 1.2 · UTKAST

Kort: `t_6f7ae030` · Forfatter: claude-code (researcher-hatt) · Dato: 2026-12-10
Forgjenger: fase 1.1 (`t_3f251f83`; rapporten oppdatert i EFC#732)

> **Status: UTKAST, IKKE LÅST.** Fila er ikke hashet og står ikke i
> `SHA256SUMS`. Reglene i §3 og §4 er et forslag. Låsing er menneskeord:
> Morten leser, retter eller godtar, og først da hashes fila og legges i
> `MANIFEST.json`. Ingen måling av det fase 1.2 dømmer er kjørt; det som er
> målt før fila ble skrevet, står i §1.4. Endres en regel etter at et tall
> foreligger, er det en ny forhåndsregistrering med egen hash, ikke en
> retting i denne.

---

## 0. Spørsmålet, og hva svaret kan og ikke kan være

**Kortet fra fase 1.1 spør:** går den koeksakte resten `f(N)` av den
konstitutive fluksen `j` mot null når gitteret forfines, eller mot en
ikke-null konstant?

Ingen endelig måling kan *bevise* at `f → 0`. Utfallene er derfor formulert
innenfor modellen `f = c + C·h^p` med konstant `p` (§3.3), og bare der:

| Utfall | Betydning |
|---|---|
| `KONSTANT` | Den tilpassede konstanten `ĉ` er signifikant positiv. Størrelsen `ĉ/f(61)` rapporteres. |
| `NULL-FORENLIG` | Ikke `KONSTANT`, og en konstant på minst en fjerdedel av `f(61)` er utelukket (øvre grense `c_max`, §3.4). *Ikke* «f går mot null». |
| `UAVKLART` | Ingen av de to. |
| `MODELLBRUDD` | Modellen beskriver ikke punktene (§3.3, trinn 2). `ĉ` rapporteres, men dømmes ikke. |
| `IKKE EVALUERBAR` | For få rader (§3.3, trinn 1). |

Status på alt som kommer ut: `DERIVED` fra den pinnede løseren. Ingen
`VERIFIED` (ingen uavhengig part kjører koden). Ingenting her er et utsagn om
EFCs ontologi eller om teoriens kontinuumsgrense; det er egenskaper ved
kandidatrepresentasjonen «Graph-AQUAL på kubisk gitter med løst potensial».

---

## 1. Kjent før denne fila

### 1.1 Boks-domenet (`a₀ = 2`, euklidsk indreprodukt)

`h = 20/(N−1)`. Kilde: `fase11/out/p3.json` (N ≤ 31) og pool-postene
`ff0ee38c6190` (N = 41, mini14) og `a04c62b80632` (N = 51, cpu11, stoppet på
tidsbudsjettet før dipole face).

| Arm | N=15 | 21 | 31 | 41 | 51 |
|---|---|---|---|---|---|
| centred edge | 9.609e‑4 | 3.477e‑4 | 2.982e‑4 | 2.466e‑4 | 2.100e‑4 |
| centred face | 1.236e‑3 | 1.513e‑3 | 1.445e‑3 | 1.250e‑3 | 1.090e‑3 |
| dipole edge | 3.902e‑3 | 3.154e‑3 | 2.503e‑3 | 1.943e‑3 | 1.577e‑3 |
| dipole face | 4.175e‑3 | 3.543e‑3 | 2.909e‑3 | 2.341e‑3 | — |

Alle armene faller fra N = 31, og den lokale eksponenten øker med N.

### 1.2 «Kuletesten» R = 15 (`fase11/out/p3b.json`)

| Arm | N=15 | 21 | 31 |
|---|---|---|---|
| centred edge | 9.609e‑4 | 3.870e‑4 | 4.935e‑4 |
| centred face | 1.236e‑3 | 1.659e‑3 | 1.870e‑3 |

Fra N = 21 *stiger* `f` her, og den ligger over boks-verdiene ved samme N.

### 1.3 Domenene i fase 1.1 er ikke det rapporten beskriver (målt 2026-12-10)

Funnet mens utkastet ble skrevet. Det endrer designet.

- **Det pinnede «Dirichlet-skallet» er 80 noder.** `boundary_mask("dirichlet_shell")`
  setter `r > r_max − 1.5h` med `r_max = 17.32` (hjørneavstanden). Målt:
  80 noder for hver N fra 21 til 61, alle i de åtte hjørnene (minste `r`
  16.56 ved N = 31, 16.86 ved N = 51). Resten av kubeflaten er ikke pinnet,
  og siden assembleringen bare bruker kanter som finnes, får den grafens
  naturlige null-fluks-betingelse.
- **Boks-rekka forfines ikke mot ett fast problem.** Antallet er fast, så
  hjørneflekkene krymper med `h` (radius omtrent 1.13 ved N = 21, 0.57 ved
  N = 41, 0.38 ved N = 61). Grensen er en null-fluks-kube som drenerer
  gjennom åtte punkter, og den er singulær. Det som endrer seg mellom
  boks-punktene er problemet, ikke bare oppløsningen.
- **R = 15-testen var ikke en kule.** Kuben har halv sidelengde 10, og noden
  ved `r = 10` (midt på en sideflate) er ikke pinnet (målt). Domenet var
  kuben med hjørnene skåret av ved `r = 15`, med null-fluks på resten av
  sideflatene. Kommentaren i `lib_flux.boundary_mask` stemmer for `R < 10`.
  Feilen lå i kallet med `R = 15` i `p3b_boundary.py`. Konklusjonen i
  RAPPORT_fase11 §3.4 («randeffekten var ikke forklaringen») er dermed ikke
  testet.
- **Konsekvens for P3a i fase 1.1.** P3a bygde på at en sentrert kilde gir
  `∇μ ∥ ∇Φ` og dermed `∇×(μ∇Φ) = 0` i kontinuum. Det gjelder i en kule med
  sfærisk rand, ikke i noen av domenene fase 1.1 brukte.

Rettelsen av RAPPORT_fase11 §3.4 hører i et eget tillegg (kort `t_3164a874`).

### 1.4 Målinger gjort før fila ble skrevet

1. Geometrien over (Dirichlet-noder, minste `r`), N = 21–61. Ingen løsning.
2. Røyktest av et ekte kuledomene: `sphere_r`, `R = 9`, `N = 11` (ikke i
   stigen), centred edge. Konvergerte på 14 iterasjoner; største aktive `r` er
   8.94. **`coexact_fraction` ble ikke regnet ut.**
3. Styrkeberegningen i §3.5 (`fase12/styrke.py`). Den er regnet på syntetiske
   kurver, ikke på data.
4. Kildevolumet til den binære kula med `r < 2` ved N = 21–61 (§3.1), talt
   på gitteret. Ingen løsning.
5. Fil-hasher (§2).

---

## 2. Pinner

| Størrelse | Verdi |
|---|---|
| EFC `main`-head ved utkast | `4d8163724611f4f0711fc4481e3b1f06ba6dd6c1` |
| `reports/mcp01-tdl/fase11/lib_flux.py` | `d0f47d4ec70b25766d22bb780e479987c7fd387af2e26f521265248338a73914` |
| `reports/mcp01-tdl/fase11/lib_tdl.py` | `58e4614e2b5f35755560f3688daeb11a98b13a171e95700e5451ac4a391ef892` |
| `reports/mcp01-tdl/fase11/lib_chain.py` | `f517de54715c8c98bb5532d068c5f25d9d972d510e9769416505578e5a941390` |
| `pipelines/efc/native_v2_graph/reconciliation/harness/controlled_matrix.py` | `79b44572d56f47247d1d286dfbef78664f318ced82664bc1ea539c2713ca07a4` |
| `pipelines/efc/native_v2_graph/kernel/aqual.py` | `a68997ce25d76e008d91cd9552f8bccb271b4bab28d90f09e2fa311bb83c0444` |
| `reports/mcp01-tdl/fase12/styrke.py` | hashes ved låsing, sammen med denne fila |
| `reports/mcp01-tdl/fase11/PREREG_fase11.md` | `5432d82d603bc42b38a17f44e7718b052fa83a7b8c3fae9bd1859e26b4f2265f` |

Faste parametre, som i fase 1.1: `box_side = 20`, `M = 50`, `G = 1`,
`a₀ = 2.0`, `max_iter = 500`, `tol = 1e-4`, `damping = 0.3`. Løserens
stoppkriterium er den relative endringen `max|Δφ|/max|φ|` i den dempede
iterasjonen, ikke avstanden til fikspunktet.

Primærmål: `coexact_euclidean` (`lib_tdl.coexact_fraction`, `w_metric=None`).
`coexact_metric_1_over_w` rapporteres ved siden av og dømmes ikke.

Endres en pinnet fil før kjøringen, er pinnen brutt og kjøringen ugyldig mot
denne fila.

---

## 3. Design

### 3.1 Kuledomenet er det som dømmes

| | |
|---|---|
| Rand | `boundary_kind="sphere_r"`, `R = 9.0`. `R < 10`, så hele randen er Dirichlet, og domenet går mot en kule med fast radius. |
| Kilde | **Volumvektet kule**, radius 2.0, fast. Hver node får vekten `v` = andelen av cella `[x ± h/2]³` som ligger inne i kula, estimert med 8³ delpunkter. `ρ = M·v / (Σv·h³)`, så massen er nøyaktig `M` (dipolen: to kuler i `(±4, 0, 0)`, `M/2` hver). Den binære kula fra fase 1.1 er byttet ut fordi volumet hopper med N (−19.4 %, −7.2 %, −6.4 %, −6.2 % og +0.2 % mot en ideell kule ved N = 21, 31, 41, 51, 61; målt ved å telle noder med `r < 2`). Kontinuumproblemet er det samme: en jevn kule med masse M. |
| Armer | `centred` og `dipole` × `edge` og `face` |
| Stige | `N ∈ {21, 31, 41, 51, 61}`, `h` = 1.0, 0.667, 0.5, 0.4, 0.333 |

Med fast R og fast, volumvektet kilde forfines rekka mot ett problem.

Kilden krever ny kode. Den skrives i det nye pool-skriptet (§6), ikke i
`lib_flux.py`, slik at pinnene over står.

### 3.2 Støygulvet ε (måles før pool-radene, lokalt)

Per arm, ved N = 21 og N = 31:

- `ε_tol` = `|f(tol=1e-5) − f(tol=1e-4)| / f(tol=1e-4)`;
- `ε_R` = største relative avvik fra nominell når `R ∈ {9 − h/4, 9 + h/4}`.
  Det måler hvor følsom resten er for den trappeformede randen. Forskyvningen
  er under en halv celle og går mot null med `h`.

`ε = max(ε_tol, ε_R, 1e-3)` per arm, største verdi over N = 21 og 31. Den
brukes som relativ usikkerhet `σ_f = ε·f` på hvert punkt ved N = 21–61.

Antakelsen er at trappefølsomheten ikke vokser med N. Holder den ikke, er ε for
lav. Da fanger χ²-testen i §3.3 det som et `MODELLBRUDD`, og det skal stå i
rapporten.

### 3.3 Dommen per arm

Vektet minste kvadraters tilpasning av `f = c + C·h^p` (tre parametre) til
punktene ved N = 21–61, med vekt `1/(ε·f)²`. Usikkerheten `σ_c` på `ĉ` tas fra
den lineariserte kovariansen (jakobianen `[1, h^p, C·h^p·ln h]` i optimum).

En rad med `converged = False` regnes som manglende.

1. **Rader.** Krever alle fem punktene. Mangler bare N = 61 etter én ny
   bestilling, brukes `RESERVE`: samme tilpasning på N = 21–51, med den lavere
   styrken i §3.5, og `f(51)` i stedet for `f(61)` i trinn 4. Mangler mer:
   `IKKE EVALUERBAR`.
2. **Modelltest.** `χ² = Σ((f − f̂)/(ε·f))²` med `n − 3` frihetsgrader.
   1 %-grensen brukes: 9.21 for fem punkter, 6.63 for fire. Over grensen går
   arma til trinn 3.
3. **Ett reservetrinn ved modellbrudd.** N = 21 er grovest (kildens radius er
   to celler der), og det er der en eksponent som endrer seg vil slå ut først.
   Feiler trinn 2 på N = 21–61, tilpasses N = 31–61 én gang, merket
   `DROPP-21` (1 frihetsgrad, grense 6.63). Feiler også den, eller er N = 61
   borte: `MODELLBRUDD`. Reserven og `DROPP-21` kombineres ikke.
4. **Dom**, i denne rekkefølgen:
   - `KONSTANT` hvis `ĉ − 2σ_c > 0`.
   - ellers `NULL-FORENLIG` hvis `ĉ + 2σ_c < 0.25·f(fineste)`.
   - ellers `UAVKLART`.

`σ_c` er nominell. Den antar uavhengig støy, men trappefeilen er deterministisk
og kan være korrelert mellom N. Vernet mot det er χ²-testen i trinn 2, ikke
`σ_c`.

Startverdier for tilpasningen: `c = 0`, `p` fra de to groveste punktene, `C`
deretter. `p` begrenses til `(0, 6]`. Konvergerer tilpasningen ikke, eller
treffer `p` en grense, behandles det som at trinn 2 feilet.

### 3.4 Deteksjonsgrensen rapporteres alltid

`c_max = max(ĉ + 2σ_c, 0)` og `c_max/f(fineste)` står for hver arm, også de
som ikke blir `NULL-FORENLIG`. En konstant under `c_max` kan designet ikke se.

### 3.5 Styrke (regnet på syntetiske kurver før måling)

`fase12/styrke.py`: linearisert vektet tilpasning, uavhengig relativ støy ε.
Grensene er skalert mot det fineste punktet i tilpasningen.

**A. Minste `c_max/f(fineste)`**, altså `2σ_c` når den sanne konstanten er 0:

| sann `p` | ε = 1e‑3 | 3e‑3 | 1e‑2 | `RESERVE` (/f(51)), ε = 3e‑3 | `DROPP-21`, ε = 3e‑3 |
|---|---|---|---|---|---|
| 0.5 | 0.074 | 0.222 | 0.740 | 0.325 | 0.535 |
| 0.7 | 0.042 | 0.125 | 0.418 | 0.180 | 0.292 |
| 1.0 | 0.024 | 0.071 | 0.237 | 0.100 | 0.157 |
| 1.5 | 0.013 | 0.040 | 0.133 | 0.054 | 0.082 |
| 2.0 | 0.009 | 0.028 | 0.093 | 0.037 | 0.053 |

**B. Minste sanne `c/f(61)` som gir `KONSTANT`**, fem punkter. «50 %» er
`c > 2σ_c` i forventning; «80 %» er `c > 2.84σ_c`.

| sann `p` | 50 %, ε = 1e‑3 | 3e‑3 | 1e‑2 | 80 %, ε = 1e‑3 | 3e‑3 | 1e‑2 |
|---|---|---|---|---|---|---|
| 0.5 | 0.08 | 0.22 | 0.64 | 0.11 | 0.30 | 0.86 |
| 0.7 | 0.05 | 0.13 | 0.38 | 0.06 | 0.17 | 0.52 |
| 1.0 | 0.03 | 0.07 | 0.22 | 0.04 | 0.10 | 0.31 |
| 1.5 | 0.02 | 0.04 | 0.13 | 0.02 | 0.06 | 0.18 |
| 2.0 | 0.01 | 0.03 | 0.09 | 0.02 | 0.04 | 0.13 |

Lesning: ved ε = 3e‑3 og `p = 0.7` finner designet en konstant på 17 % av
`f(61)` med omtrent 75–80 % sannsynlighet (en Monte Carlo-sjekk av regelen
ga 75 %; lineariseringen overvurderer litt), og det utelukker en på 25 % når den
sanne er null. Ved ε = 1e‑2 og `p ≤ 0.7` kan det ingen av delene, og
`UAVKLART` er da det forventede utfallet, ikke et funn. Hvilken rad som
gjelder, avgjøres av ε i §3.2 og skal stå i rapporten før dommene.

**Falsk alarm.** Ved `c = 0` gir `ĉ − 2σ_c > 0` omtrent 2.5 % falsk
`KONSTANT` per arm i femtpunktstilpasningen (`DROPP-21` ga 4.4 % i samme
sjekk). Med to centred-armer er sjansen omtrent 5 % for at
kontrollen i §4.1 feiler av tilfeldighet alene.

Beregningen antar at modellen holder over hele `h ∈ [0.33, 1]`. Boks-rekka
(§1.1) hadde en lokal eksponent som steg med N. Gjør kule-rekka det samme, skal
χ²-testen se det.

### 3.6 Boks-rekka er beskrivende

Boksen forfines ikke mot ett problem (§1.3), så den får ingen dom. De fem
manglende boks-radene (N = 61 × 4 og N = 51 dipole face, pinnet kode, binær
kilde som i fase 1.1) bestilles sist. De rapporteres som en forlengelse av
tabellen i §1.1, uten tilpasning og uten hypotese.

---

## 4. Hypoteser og prediksjoner

### 4.1 To hypoteser, og hva hver av dem forutsier i kula

- **H_mek (mekanismen fra RAPPORT_fase11 §3.2):** i kontinuum er
  `∇×(μ∇Φ) = ∇μ × ∇Φ`. Den er null bare når `μ` er konstant på
  ekvipotensialflatene. Resten er diskretisering der symmetrien holder, og en
  ekte størrelse `c > 0` der den ikke holder.
- **H_disk:** resten er ren diskretisering i alle armer, og `c = 0` overalt.

| Arm (kule) | H_mek | H_disk |
|---|---|---|
| centred, edge og face | `c = 0` → `NULL-FORENLIG` eller `UAVKLART` | `c = 0` → `NULL-FORENLIG` eller `UAVKLART` |
| dipole, edge og face | `c > 0` → `KONSTANT` hvis `c` er over grensen i §3.5, ellers `UAVKLART` eller `NULL-FORENLIG` med `c_max ≥ c` | `c = 0` → `NULL-FORENLIG` eller `UAVKLART` |

`KONSTANT` i en dipole-arm passer bare med H_mek. `NULL-FORENLIG` i en
dipole-arm utelukker H_mek med `c ≥ c_max`, men ikke H_mek med en mindre
konstant. Centred-armene skiller ikke hypotesene. De er kontrollen: begge sier
`c = 0`, og blir en centred-arm `KONSTANT`, er instrumentet eller premisset
galt. Da leses ikke dipole-dommene som funn.

### 4.2 Forfatterens prediksjoner, registrert før kjøring

Alle gjelder kula og er **BLINDE**: ingen kule-rekke er noen gang regnet ut.

Q1 og Q2 vinner begge på `UAVKLART`. De regnes derfor som **ikke testet** for
en arm der dens egen tilpassede `2σ_c/f(fineste)` (rapportert i §3.4) er
`≥ 0.25`. Da kan designet ikke skille, og en «bekreftelse» er
mangel på styrke, ikke data.

- **Q1.** Centred, begge operatorer: ikke `KONSTANT`.
  Begrunnelse: kule, sfærisk rand og sfærisk kilde gir `∇μ ∥ ∇Φ` i kontinuum.
  Kjent data som trekker andre veien: i R = 15-domenet (§1.2) steg `f` med N.
  Det domenet var ikke sfærisk, så det motsier ikke Q1, men det viser at en
  rand kan gi en rest som ikke avtar.
- **Q2.** Dipole, begge operatorer: ikke `NULL-FORENLIG`.
  Begrunnelse: H_mek gir `c > 0`. Prediksjonen er at `c` er stor nok til at
  designet ikke kan utelukke den på 25 %-nivået. Falsifiseres den, er H_mek
  med `c ≥ c_max` utelukket for denne representasjonen.
- **Q3.** Ingen arm trenger `DROPP-21` eller får `MODELLBRUDD`. Det er en
  prediksjon om at `c + C·h^p` beskriver kule-rekka fra N = 21. Feiler den,
  gjelder ikke tabellene i §3.5 for den arma.

**Hva som ikke kan leses ut, uansett utfall:** `NULL-FORENLIG` i alle armer
skiller ikke H_disk fra H_mek med en konstant under `c_max`. Det er designets
grense, og den skal stå i rapporten med tallet.

---

## 5. Hva som ikke er med

- **Kortets øvrige punkter** (celleinferens F1d, tidsserier) er utenfor.
  F1d trenger ny design med styrkeberegning; tidsserier er blokkert av teori
  (RAPPORT_fase11 §4).
- **P3c** (`f_face > f_edge`) dømmes ikke på nytt. Verdiene rapporteres.
- **`a₀ = 0.5`, `offcentre`, `eight`, Neumann-varianten** kjøres ikke.

---

## 6. Beregning

- **Lokalt på Hermes (minutter):** støygulvet (§3.2) og kula ved N = 21 og 31.
  N ≤ 31 tok under et minutt per rad i fase 1.1.
- **Regnepoolen (ADR-132), én rad per jobb:** kula N = 41, 51, 61 × 4 armer
  (12 jobber, bestilles først), så boksen (5 jobber). Målt radtid:
  N = 41 ≈ 380 s (mini14), N = 51 ≈ 1600 s (cpu11). N = 61 har 3.3 ganger så
  mange noder som N = 41 og er umålt; på cpu11 kan en rad nærme seg poolens
  grense på 6600 s.
- **Tidsavbrudd.** En rad som ikke blir ferdig, bestilles én gang til med samme
  kode. Hvilken node den lander på, avgjør køen (ADR-132); fila styrer
  ikke det. Feiler den igjen, gjelder §3.3 trinn 1.
  Ingen terskel flyttes for å få plass.
- **Skript og manifest skrives etter låsing:** et nytt `pool_fluks12.py`
  (én rad: `--N --source --mode --domene {kule,boks} --R --tol`, med den
  volumvektede kilden for kula, og med samme vern som `lib_flux.build_case`
  mot at kilden overlapper Dirichlet-randen) og en manifestoppføring. Begge pinnes med hash
  i rapporten og står seks timer i karantene etter merge før første
  bestilling. Ingen rad bestilles før denne fila er låst.

---

## 7. Rapporteringsrekkefølge

1. Falsifiserte prediksjoner først, i egen tabell (Q1–Q3).
2. Støygulvet ε per arm, med de målte variasjonene, og hvilken styrkerad i
   §3.5 det gir.
3. Dommen per arm i §3.3, med `ĉ`, `σ_c`, `p̂`, `χ²`, `c_max` og
   `c_max/f(61)`.
4. Mønsteret i §4.1: hvilken hypotese det passer med, eller at det ikke passer
   med noen.
5. `IKKE EVALUERBAR`, `MODELLBRUDD`, `RESERVE` og `DROPP-21` som egne rader, aldri som
   «delvis».
6. Boks-forlengelsen til slutt, uten dom.

## 8. Exit-check for rapporten

- [ ] Fila er låst (hash i `MANIFEST.json`) før første pool-rad er bestilt.
- [ ] ε er målt og rapportert før dommene.
- [ ] Hver kule-arm har dom etter §3.3, og `c_max` står for alle.
- [ ] Q1–Q3 står med utfall, også de som feilet.
- [ ] Hvert tall har kjøring (pool-id eller loggsti) og hash.
- [ ] Ingen utsagn om at `f` «går mot null»; bare `NULL-FORENLIG` med grense.
- [ ] Boks-rekka har ingen dom.
- [ ] Ingen ny fysikk, lov eller primitiv er innført. (Den volumvektede kilden
      er en ny diskretisering av den samme kula, ikke ny fysikk.)
