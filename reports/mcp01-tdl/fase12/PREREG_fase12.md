# PREREG — MCP-01/02 TDL fase 1.2

Kort: `t_6f7ae030` · Forfatter: claude-code (researcher-hatt) · Dato: 2026-12-10
Forgjenger: fase 1.1 (`t_3f251f83`; rapporten oppdatert i EFC#732)

> **Status: LÅST 2026-12-10 på Mortens ord, ordrett «lås fila».** Fila er
> hashet i `fase12/PREREG_fase12.sha256`, i `SHA256SUMS` og i `MANIFEST.json`
> (`prereg_fase12`), sammen med `styrke.py`, `styrke_mc.py` og
> `styrke_mc.json`. Den skal ikke endres. Ingen måling av det fase 1.2 dømmer
> er kjørt før låsing; det som er målt før fila ble skrevet, står i §1.4.
> Endres en regel etter dette, er det en ny forhåndsregistrering med egen hash,
> ikke en retting i denne.
>
> Revisjonsnotatene under beskriver hvordan utkastet ble til før låsing.
>
> **Revisjon 2 (2026-12-10, etter Opus-review `t_3c701cbc`, BLOCK).** To
> blokkerende funn rettet, fortsatt ulåst: (1) §3.3 trinn 4 navngir nå
> tilpasningen som gir dommen etter en godkjent `DROPP-21`, og tilpasningen er
> definert som det globale χ²-minimum med faste vekter fra de målte verdiene,
> med `styrke_mc.py` (`tilpass`, `regel`) som normativ implementasjon, så ett
> datasett gir én dom; (2) §3.5 tabell B og C er regnet på nytt med en
> Monte Carlo av hele regelen (`styrke_mc.py`) i stedet for lineariseringen, og
> cellene der 80 % styrke ikke kan nås, er merket uoppnåelig. Morten valgte
> 2026-12-10 at `DROPP-21` dømmer.
>
> **Revisjon 3 (2026-12-10).** Funn 3–12 i det samme reviewet er behandlet:
> §4.2-vakten (3), Q3 som forutsetning (4), 25 %-linja (5), årsakskoder for
> `MODELLBRUDD` (6), falsk bekreftelse (7, allerede i revisjon 2), uklippet
> `c_max` med formflagg (8), `margin=9.0` i kallet (9), låseorden (10),
> review-port for `pool_fluks12.py` (11), indreproduktet (12), og konsekvensen
> av §1.3 (reviewets orienteringspunkt 13). `RESERVE` har fått egen Monte Carlo (§3.5, tabell D). **Fire av
> rettingene er vitenskapelige valg; de står med alternativer i §9 og må
> avgjøres av Morten før låsing.** Morten valgte A på alle fire 2026-12-10
> (§9). Fila er fortsatt ikke låst.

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
| `NULL-FORENLIG` | Ikke `KONSTANT`, og en konstant på minst en fjerdedel av `f(61)` er utelukket (øvre grense `c_max`, §3.4; med formflagget `NEGATIV GRENSE` bare `c ≥ 0.25·f(61)`). *Ikke* «f går mot null». |
| `UAVKLART` | Ingen av de to. |
| `MODELLBRUDD` | Ingen tilpasning besto trinn 2 (§3.3). Årsaken for hver tilpasning står alltid ved siden av: `chi2` (χ² over grensen), `p-grense` (globalt minimum på `p → 0` eller `p = 6`) eller `singulær` (kovariansen kan ikke regnes ut). Årsakene betyr ulike ting: `chi2` kan være feil modell *eller* for lav ε (§3.2); `p-grense` kan i de svake cellene komme av en stor konstant (§3.5). `ĉ` fra en forkastet tilpasning kan stå som beskrivelse, merket forkastet, men dømmes ikke. |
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
3. Styrkeberegningen i §3.5 (`fase12/styrke.py` og `fase12/styrke_mc.py`).
   Den er regnet på syntetiske kurver, ikke på data.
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
| `reports/mcp01-tdl/fase12/styrke.py` | `0e9d182040692a5c303ce501cedf2640b056f5aebefb2186086c485f0df6777c` |
| `reports/mcp01-tdl/fase12/styrke_mc.py` | `431312947a1a345d466c7b6ee08a010e055307126cd85470d871808b75b65f59` |
| `reports/mcp01-tdl/fase12/styrke_mc.json` | `9c88185353b029c4e10c390be5866792be41c3fdf0d94f478958f1cd4e288dfe` |
| `reports/mcp01-tdl/fase11/PREREG_fase11.md` | `5432d82d603bc42b38a17f44e7718b052fa83a7b8c3fae9bd1859e26b4f2265f` |

Faste parametre, som i fase 1.1: `box_side = 20`, `M = 50`, `G = 1`,
`a₀ = 2.0`, `max_iter = 500`, `tol = 1e-4`, `damping = 0.3`. Løserens
stoppkriterium er den relative endringen `max|Δφ|/max|φ|` i den dempede
iterasjonen, ikke avstanden til fikspunktet.

Primærmål: `coexact_euclidean` (`lib_tdl.coexact_fraction`, `w_metric=None`).
`coexact_metric_1_over_w` rapporteres ved siden av og dømmes ikke. Grunnen er
den samme som i `PREREG_fase11.md` §3: den konstitutive loven gir en metrikk
der `j` er eksakt per konstruksjon, så den euklidske andelen er en egenskap ved
`j` *og* valget av indreprodukt, ikke ved `j` alene. Dommene i §3.3 gjelder
derfor bare det euklidske indreproduktet, og det skal stå i hver tabell (§7).

Endres en pinnet fil før kjøringen, er pinnen brutt og kjøringen ugyldig mot
denne fila.

---

## 3. Design

### 3.1 Kuledomenet er det som dømmes

| | |
|---|---|
| Rand | `boundary_kind="sphere_r", margin=9.0`, altså `R = 9.0`. `R < 10`, så hele randen er Dirichlet, og domenet går mot en kule med fast radius. I `lib_flux` er `margin` *radien* når `boundary_kind="sphere_r"` (`boundary_mask`: `lat.r > margin`), og standardverdien er `MARGIN = 1.5`. Et kall uten `margin=9.0` gir derfor en kule med radius 1.5, samme feilklasse som `R = 15`-kallet i §1.3. Pool-skriptet skal sende `margin=9.0` eksplisitt, kreve `9.0 < box_side/2` og sjekke at `boundary_margin == 9.0` i hver rads utdata, ellers er raden ugyldig. |
| Kilde | **Volumvektet kule**, radius 2.0, fast. Hver node får vekten `v` = andelen av cella `[x ± h/2]³` som ligger inne i kula, estimert med 8³ delpunkter. `ρ = M·v / (Σv·h³)`, så massen er nøyaktig `M` (dipolen: to kuler i `(±4, 0, 0)`, `M/2` hver). Den binære kula fra fase 1.1 er byttet ut fordi volumet hopper med N (−19.4 %, −7.2 %, −6.4 %, −6.2 % og +0.2 % mot en ideell kule ved N = 21, 31, 41, 51, 61; målt ved å telle noder med `r < 2`). Kontinuumproblemet er det samme: en jevn kule med masse M. |
| Armer | `centred` og `dipole` × `edge` og `face` |
| Stige | `N ∈ {21, 31, 41, 51, 61}`, `h` = 1.0, 0.667, 0.5, 0.4, 0.333 |

Med fast R og fast, volumvektet kilde forfines rekka mot ett problem.

Kilden krever ny kode. Den skrives i det nye pool-skriptet (§6), ikke i
`lib_flux.py`, slik at pinnene over står.

### 3.2 Støygulvet ε (måles lokalt, etter låsing og før pool-radene)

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
punktene ved N = 21–61, med vekt `1/(ε·f_i)²`, der `f_i` er den målte verdien
(vektene er faste og itereres ikke). Tilpasningen er det **globale** minimum av
χ² over `p ∈ (0, 6]`: for fast `p` er `c` og `C` lineære og løses eksakt, så
χ² profileres over `p` på 241 jevnt fordelte punkter fra 0.005 til 6.0
(begge med), og minimum etterpoleres med gyllent snitt i intervallet mellom
nabopunktene til beste gitterpunkt, 30 iterasjoner. Usikkerheten `σ_c` på `ĉ`
tas fra den lineariserte kovariansen (jakobianen `[1, h^p, C·h^p·ln h]` i
optimum), uten skalering med χ².

**Normativ implementasjon.** Funksjonene `tilpass_full` og `regel_full` (med
kortformene `tilpass` og `regel`) i `fase12/styrke_mc.py` er regelen i dette
avsnittet, også `RESERVE` (fire punkter) og årsakskodene for `MODELLBRUDD`, og analyseskriptet (§6)
skal importere og bruke dem uendret. Fila er hashet i §2. Er teksten og
koden uenige, gjelder koden, og uenigheten skal stå i rapporten. Dermed
avhenger dommen ikke av startverdier, optimeringsrutine eller
implementasjonsvalg.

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
4. **Dom**, fra **den tilpasningen som besto trinn 2**: femtpunktstilpasningen
   (eller `RESERVE`), eller `DROPP-21`-tilpasningen når trinn 3 ble brukt og
   besto. En tilpasning som har feilet trinn 2, brukes aldri til dom, til
   `c_max` (§3.4) eller til de dømte tallene i §7 (bare som merket beskrivelse); `ĉ`, `σ_c`, `p̂` og χ² kommer alltid
   fra den samme, godkjente tilpasningen. `f(fineste)` er den **målte**
   `f(61)`, også etter `DROPP-21`, og den målte `f(51)` i `RESERVE`. Reglene, i denne rekkefølgen:
   - `KONSTANT` hvis `ĉ − 2σ_c > 0`.
   - ellers `NULL-FORENLIG` hvis `ĉ + 2σ_c < 0.25·f(fineste)`.
   - ellers `UAVKLART`.

`σ_c` er nominell. Den antar uavhengig støy, men trappefeilen er deterministisk
og kan være korrelert mellom N. Vernet mot det er χ²-testen i trinn 2, ikke
`σ_c`.

`p` begrenses til `(0, 6]`. Ligger det beste gitterpunktet på et av
ytterpunktene (`p = 6.0` eller `p = 0.005`, det vil si `p → 0`), eller er
`JᵀWJ` singulær (kondisjonstall over 1e12, eller ikke-endelige tall), behandles
det som at trinn 2 feilet for den tilpasningen.

Hele tilpasningen regnes på `f / f(fineste, målt)`, og `ĉ` og `σ_c` skaleres
tilbake etterpå. Dermed er dommen, χ², `p̂` og singulærregelen uavhengige av
enheten til `f` (kontrollert: å gange alle `f` med 1e‑4, 1e‑3, 100 eller 1e3
endrer dommen i høyst 3 av 20 000 trekk, bare der avrunding i siste siffer
flytter et datasett som ligger på en domsgrense).

Hvorfor trinn 4 må navngi tilpasningen: etter en godkjent `DROPP-21` finnes to
tilpasninger, og de kan gi motsatt dom. Eksempel uten støy (`c = 0`, `p = 1`,
ε = 3e‑3, N = 21-punktet 90 % for høyt): femtpunktstilpasningen feiler trinn 2
med χ² ≈ 1.6·10³ og ville gitt `KONSTANT`, fordi det dårlige grove punktet tvinger
en stor `p̂` og en kunstig liten `σ_c`; `DROPP-21` gir χ² = 0 og
`NULL-FORENLIG`. Regelen over gir `NULL-FORENLIG` (tallene i
`fase12/styrke_mc.json`, `demo_dropp21`).

### 3.4 Deteksjonsgrensen rapporteres alltid

For hver arm, også de som ikke blir `NULL-FORENLIG`, står:

- `c_max = ĉ + 2σ_c`, **uklippet**, og `c_max/f(fineste)`. En konstant under
  `c_max` kan designet ikke se.
- `2σ_c/f(fineste)`, designets presisjon i arma. Den avhenger ikke av `ĉ` og
  brukes av vakten i §4.2.

**Formflagget `NEGATIV GRENSE`.** Er `c_max < 0`, er `ĉ` signifikant negativ,
noe `f ≥ 0` ikke tillater i grensen. Modellformen er da tvilsom selv om χ²
består. Arma får dommen etter §3.3 med flagget ved siden av, og en
`NULL-FORENLIG` leses da bare som at `c ≥ 0.25·f(fineste)` er utelukket, ikke
`c ≥ c_max` (§4.1). Ved sann `c = 0` skjer det i 0–2.5 % av armene (fem
punkter, `styrke_mc.json`, siste kolonne). Valget er V4 i §9.

### 3.5 Styrke (regnet på syntetiske kurver før måling)

To beregninger, begge på syntetiske kurver `f = c + C·h^p` med uavhengig
relativ støy ε på hvert punkt, ingen data. Grensene er skalert mot det fineste
punktet i tilpasningen.

- `fase12/styrke.py`: linearisert kovarians. Gir bare tabell A. `DROPP-21`-
  kolonnen der er bare linearisert og dermed optimistisk i den svake enden;
  `RESERVE` er regnet med Monte Carlo i tabell D.
- `fase12/styrke_mc.py`: Monte Carlo av **hele regelen i §3.3** (global
  tilpasning, χ²-port, `DROPP-21`, dom fra den godkjente tilpasningen),
  20 000 trekk per punkt, sann `c/f(61)` i steg på 0.01 fra 0 til 0.95, frø
  20261210. Tallene står i `fase12/styrke_mc.json`. Tabell B og C og alle
  sannsynligheter i teksten kommer herfra, ikke fra lineariseringen.

**A. Minste `c_max/f(fineste)`**, altså `2σ_c` når den sanne konstanten er 0
(linearisert):

| sann `p` | ε = 1e‑3 | 3e‑3 | 1e‑2 | `RESERVE` (/f(51)), ε = 3e‑3 | `DROPP-21`, ε = 3e‑3 |
|---|---|---|---|---|---|
| 0.5 | 0.074 | 0.222 | 0.740 | 0.325 | 0.535 |
| 0.7 | 0.042 | 0.125 | 0.418 | 0.180 | 0.292 |
| 1.0 | 0.024 | 0.071 | 0.237 | 0.100 | 0.157 |
| 1.5 | 0.013 | 0.040 | 0.133 | 0.054 | 0.082 |
| 2.0 | 0.009 | 0.028 | 0.093 | 0.037 | 0.053 |

**B. Sanne `c/f(61)` som gir `KONSTANT` med minst 50 % og minst 80 %
sannsynlighet** (Monte Carlo, fem punkter). «fra x» betyr fra x og opp til
0.95, det øverste som er regnet. «x–y» betyr at styrken faller under grensen
igjen over y. «uoppnåelig» betyr at **ingen** `c` gir den styrken; største
målte styrke og hvor den ligger står i parentes.

| sann `p` | 50 %, ε = 1e‑3 | 3e‑3 | 1e‑2 | 80 %, ε = 1e‑3 | 3e‑3 | 1e‑2 |
|---|---|---|---|---|---|---|
| 0.5 | fra 0.08 | fra 0.22 | fra 0.64 | fra 0.11 | 0.36–0.89 | **uoppnåelig** (maks 61 % ved 0.90) |
| 0.7 | fra 0.05 | fra 0.13 | fra 0.38 | fra 0.06 | fra 0.19 | **uoppnåelig** (maks 73 % ved 0.73) |
| 1.0 | fra 0.03 | fra 0.07 | fra 0.22 | fra 0.04 | fra 0.11 | 0.35–0.94 |
| 1.5 | fra 0.02 | fra 0.04 | fra 0.13 | fra 0.02 | fra 0.06 | fra 0.19 |
| 2.0 | fra 0.01 | fra 0.03 | fra 0.09 | fra 0.02 | fra 0.04 | fra 0.13 |

Styrken er ikke monoton i `c`. Når `c` vokser, blir den målte kurven flatere
i forhold til støyen, og `p̂` blir dårlig bestemt. I de svake cellene havner
da det globale minimum ofte på en `p`-grense, oftest `p → 0`, og regelen
sender arma til `MODELLBRUDD` (§3.3). Styrken topper seg derfor og faller
igjen. «Minste `c`» betyr
derfor ikke «alle `c` over». 50 %-kolonnene stemmer med lineariseringen
(`c > 2σ_c`); 80 %-kolonnene ligger høyere enn lineariseringen (`c > 2.84σ_c`)
ga i den svake enden (ε = 1e‑2, eller `p = 0.5`), og i de to cellene som er
merket uoppnåelig, finnes ikke noe designpunkt med 80 % styrke.

**C. Når den sanne konstanten er 0** (Monte Carlo, fem punkter): andelen
falsk `KONSTANT` / andelen `NULL-FORENLIG`, i prosent per arm.

| sann `p` | ε = 1e‑3 | 3e‑3 | 1e‑2 |
|---|---|---|---|
| 0.5 | 3.1 / 96.4 | 4.4 / 64.9 | 7.8 / 0.0 |
| 0.7 | 2.9 / 96.7 | 3.4 / 96.1 | 5.4 / 2.8 |
| 1.0 | 2.6 / 97.0 | 3.1 / 96.5 | 4.1 / 55.0 |
| 1.5 | 2.4 / 97.1 | 2.6 / 96.9 | 3.3 / 96.2 |
| 2.0 | 2.6 / 96.9 | 2.7 / 96.9 | 3.2 / 96.3 |

Når den sanne konstanten er 0, går 0.3–0.6 % av trekkene via `DROPP-21`, og
0.4–0.8 % ender som `MODELLBRUDD`. Ved stor `c` er andelene langt høyere selv
om modellen holder: ved `c/f(61) = 0.95` er `MODELLBRUDD` 38 %, 24 % og 15 %
(og `DROPP-21` 13 %, 11 % og 10 %) for `p = 0.5`/ε = 1e‑2, `p = 0.7`/ε = 1e‑2
og `p = 0.5`/ε = 3e‑3, og under 1 % i cellene med `p ≥ 1.5`. Et `MODELLBRUDD`
eller en `DROPP-21` betyr altså ikke alene at `c + C·h^p` er feil modell; i de
svake cellene kan det være en stor konstant (dette gjelder også Q3, §4.2).

Lesning: ved ε = 3e‑3 og `p = 0.7` finner designet en konstant på 19 % av
`f(61)` eller mer med minst 80 % sannsynlighet (på 17 %: 75 %), og når den
sanne konstanten er null, blir arma `NULL-FORENLIG` i 96 % av tilfellene. Ved
ε = 1e‑2 og `p ≤ 0.7` finnes det ingen konstant designet finner med 80 %
sannsynlighet, og en null-konstant blir `NULL-FORENLIG` i høyst 3 % av
tilfellene. `UAVKLART` er da det forventede utfallet, ikke et funn. Hvilken
celle som gjelder, avgjøres av ε i §3.2 og den tilpassede `p̂`, og skal stå i
rapporten før dommene. Ligger den i en celle merket uoppnåelig, skal
rapporten si at designet ikke hadde 80 % styrke for noen `c` i den arma.

**Falsk alarm.** Andelen falsk `KONSTANT` per arm er ikke fast. Den er
2.4–3.1 % ved ε = 1e‑3, men vokser når ε vokser og `p` minker, opp til 7.8 %
(tabell C). Med to centred-armer er sjansen for at kontrollen i §4.1 feiler av
tilfeldighet alene derfor omtrent 5–7 % ved ε ≤ 3e‑3 og `p ≥ 0.7`, og opp mot
15 % i den svakeste cellen. Den samme andelen gjelder en falsk `KONSTANT` i en
dipole-arm, altså i den retningen som støtter H_mek.

**D. `RESERVE`** (N = 21–51, fire punkter, én frihetsgrad, skala `f(51)`;
Monte Carlo, eget frø 20261211). Sanne `c/f(51)` som gir `KONSTANT` med minst
80 % sannsynlighet, og ved `c = 0` andelen falsk `KONSTANT` / `NULL-FORENLIG`
i prosent:

| sann `p` | 80 %, ε = 1e‑3 | 3e‑3 | 1e‑2 | `c = 0`, ε = 1e‑3 | 3e‑3 | 1e‑2 |
|---|---|---|---|---|---|---|
| 0.5 | fra 0.17 | **uoppnåelig** (maks 78 % ved 0.67) | **uoppnåelig** (maks 49 % ved 0.82) | 3.1 / 96.0 | 4.9 / 17.7 | 9.9 / 0.0 |
| 0.7 | fra 0.09 | 0.28–0.92 | **uoppnåelig** (maks 59 % ved 0.77) | 2.6 / 96.4 | 3.9 / 85.4 | 6.3 / 0.0 |
| 1.0 | fra 0.05 | fra 0.15 | 0.55–0.82 | 2.5 / 96.4 | 3.1 / 95.9 | 4.5 / 20.0 |
| 1.5 | fra 0.03 | fra 0.08 | fra 0.26 | 2.3 / 96.6 | 2.7 / 96.2 | 3.4 / 82.9 |
| 2.0 | fra 0.02 | fra 0.06 | fra 0.18 | 2.1 / 96.8 | 2.6 / 96.4 | 2.8 / 96.1 |

`RESERVE` er altså klart svakere enn femtpunktstilpasningen, og ved ε = 3e‑3
og `p = 0.5` når den ikke 80 % for noen `c`. En arm som ender i `RESERVE`, skal
rapporteres med cellen fra tabell D, ikke fra B.

Beregningen antar at modellen holder over hele `h ∈ [0.33, 1]`. Boks-rekka
(§1.1) hadde en lokal eksponent som steg med N. Gjør kule-rekka det samme, skal
χ²-testen se det. Regelen brukt på de tre målte boks-armene (N = 21–51, som
`RESERVE`) gir `MODELLBRUDD` med årsak `p-grense` (minimum på `p → 0`, `ĉ`
mellom −88 og −220 ganger `f(51)`) i alle tre, uansett om ε er 3e‑3, 1e‑2
eller 3e‑2. Det er ikke en test av kula (boksen forfines ikke mot ett problem,
§1.3), men det er den eneste målte stigen, og formen `c + C·h^p` har aldri
passet en stige i dette programmet. Se Q3 i §4.2.

### 3.6 Boks-rekka er beskrivende

Boksen forfines ikke mot ett problem (§1.3), så den får ingen dom. De fem
manglende boks-radene (N = 61 × 4 og N = 51 dipole face, pinnet kode, binær
kilde som i fase 1.1) bestilles sist. De rapporteres som en forlengelse av
tabellen i §1.1, uten tilpasning og uten hypotese.

Konsekvensen skal stå åpent: §1.3 ble funnet mens utkastet ble skrevet, etter
at N = 41- og 51-tallene for boksen forelå. Flyttingen av dommen fra boks til
kule holder dermed den eneste målte trenden i programmet (alle boks-armer
faller fra N = 31, og den lokale eksponenten stiger, §1.1) utenfor dommen.
Flyttingen er begrunnet i geometrien (§1.3), ikke i tallene, men leseren skal
vite at den har den virkningen.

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
dipole-arm utelukker H_mek med `c ≥ c_max` (med flagget `NEGATIV GRENSE`:
`c ≥ 0.25·f(61)`, §3.4), men ikke H_mek med en mindre konstant.

**25 %-linja er en konvensjon, ikke et estimat.** Ingen har regnet ut hvor stor
den koeksakte andelen i en dipol under `μ = x/√(1+x²)` er i kontinuum, så
linja er ikke forankret i H_mek. Som illustrasjon (modellverdier, uten `2σ_c`,
for gitt `p`): `c < 0.25·f(fineste)` er det samme som at hele fallet
`f(21)/f(fineste)` er større enn `0.25 + 0.75·(h₂₁/h_fineste)^p`:

| `p` | 0.5 | 0.7 | 1.0 |
|---|---|---|---|
| `f(21)/f(61)` må være over (h-forhold 3) | 1.55 | 1.87 | 2.50 |
| `f(21)/f(51)` må være over (h-forhold 2.5) | 1.44 | 1.67 | 2.13 |

De målte boks-stigene har `f(21)/f(51)` = 2.00 (dipole edge) og 1.66 (centred
edge), altså nær den nederste raden. Selve regelen bruker `ĉ + 2σ_c` og målte
verdier, så tabellen viser størrelsesordenen, ikke en presis grense. Om en dipole-arm havner på den ene eller andre siden,
kan derfor avgjøres av tredje siffer i fallet, ikke av mekanismen. Valget er V3
i §9. Centred-armene skiller ikke hypotesene. De er kontrollen: begge sier
`c = 0`, og blir en centred-arm `KONSTANT`, er instrumentet eller premisset
galt. Da leses ikke dipole-dommene som funn.

### 4.2 Forfatterens prediksjoner, registrert før kjøring

Alle gjelder kula og er **BLINDE**: ingen kule-rekke er noen gang regnet ut.

Q1 og Q2 bekreftes begge av `UAVKLART`. En bekreftelse **via `UAVKLART`**
regnes derfor som **ikke testet** for en arm der presisjonen `2σ_c/f(fineste)`
(§3.4) er `≥ 0.25`. Da kunne designet ikke ha gitt det motsatte utfallet, og
«bekreftelsen» er mangel på styrke, ikke data. En dom `KONSTANT` eller
`NULL-FORENLIG` leses alltid, både som bekreftelse og som falsifisering, fordi
den er en avgjørelse og ikke et fravær av en. Vakten og §3.4 måler dermed den
samme størrelsen, og en arm kan ikke være «ikke testet» og samtidig
`NULL-FORENLIG`. Følgen er at Q2 er en **betinget** prediksjon: den kan bare
bekreftes av `UAVKLART` når dataene er presise nok. Valget er V1 i §9.

- **Q1.** Centred, begge operatorer: ikke `KONSTANT`.
  Begrunnelse: kule, sfærisk rand og sfærisk kilde gir `∇μ ∥ ∇Φ` i kontinuum.
  Kjent data som trekker andre veien: i R = 15-domenet (§1.2) steg `f` med N.
  Det domenet var ikke sfærisk, så det motsier ikke Q1, men det viser at en
  rand kan gi en rest som ikke avtar.
- **Q2.** Dipole, begge operatorer: ikke `NULL-FORENLIG`.
  Begrunnelse: H_mek gir `c > 0`. Prediksjonen er at `c` er stor nok til at
  designet ikke kan utelukke den på 25 %-nivået. Falsifiseres den, er H_mek
  med `c ≥ c_max` utelukket for denne representasjonen (med flagget
  `NEGATIV GRENSE`: bare `c ≥ 0.25·f(61)`, §3.4).
- **Q3 (forutsetning, ikke prediksjon).** Ingen arm trenger `DROPP-21` eller
  får `MODELLBRUDD`. Den sier at `c + C·h^p` beskriver kule-rekka fra N = 21.
  Den har ingen målt støtte: på den eneste målte stigen (boksen) gir regelen
  `MODELLBRUDD` i alle armer (§3.5, siste avsnitt), og porten tillater bare en
  misfit på omtrent `1.36·ε` i RMS. Den registreres derfor som en forutsetning
  for de andre dommene, ikke som en prediksjon med evidens bak. Feiler den i en
  arm, gjelder ikke tabellene i §3.5 for den arma, og arma rapporteres med
  årsaken (§0). **Feiler den i alle fire armer, svarer fase 1.2 ikke på
  kortets spørsmål.** Det står da i rapporten som utfallet, ikke som et delvis
  svar, og ingen ny modellform prøves etter at tallene foreligger. I de svake
  cellene kan `MODELLBRUDD` også komme av en stor konstant (§3.5), så et
  brudd er ikke alene et bevis mot formen. Valget om en forhåndsregistrert
  reserveform er V2 i §9.

**Hva som ikke kan leses ut, uansett utfall:** `NULL-FORENLIG` i alle armer
skiller ikke H_disk fra H_mek med en konstant under `c_max` (under
`0.25·f(61)` i en arm med flagget `NEGATIV GRENSE`, §3.4). Det er designets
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

- **Låseorden.** Ingen kule-rad, verken lokal eller i poolen, og ingen
  ε-probe (§3.2) kjøres før fila er låst. Lokale rader er to av de fem
  punktene dommen hviler på, og står under samme regel som pool-radene.
- **Lokalt på Hermes (minutter), etter låsing:** støygulvet (§3.2) og kula ved
  N = 21 og 31. N ≤ 31 tok under et minutt per rad i fase 1.1.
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
  mot at kilden overlapper Dirichlet-randen, og med kontrollen av `margin` i
  §3.1) og en manifestoppføring. Begge pinnes med hash i rapporten og står seks
  timer i karantene etter merge før første bestilling. Ingen rad bestilles før
  denne fila er låst.
- **Review-port for analysekoden.** `pool_fluks12.py` og analyseskriptet
  regner ut det som dømmes, og er den mest konsekvensrike koden i oppsettet.
  Forfatter er claude-code. Analyseskriptet skal importere `regel_full` fra
  `styrke_mc.py` og sjekke filens hash mot §2 ved oppstart. Begge skriptene
  skal ha et uavhengig review (en reviewer som ikke skrev dem, som leser dem
  mot denne fila) med `PASS` før karantenen begynner. Reviewer og verdikt står
  i rapporten.

---

## 7. Rapporteringsrekkefølge

1. Falsifiserte prediksjoner først, i egen tabell (Q1–Q3).
2. Støygulvet ε per arm, med de målte variasjonene, og hvilken styrkerad i
   §3.5 det gir.
3. Dommen per arm i §3.3, med `ĉ`, `σ_c`, `p̂`, `χ²`, hvilken tilpasning
   dommen kom fra, `c_max` (uklippet), `c_max/f(61)`, `2σ_c/f(61)`, formflagget
   og årsakskoden for hver tilpasning. Hver tabell merkes med indreproduktet
   (euklidsk; det metriske rapporteres udømt, §2).
4. Mønsteret i §4.1: hvilken hypotese det passer med, eller at det ikke passer
   med noen.
5. `IKKE EVALUERBAR`, `MODELLBRUDD`, `RESERVE` og `DROPP-21` som egne rader, aldri som
   «delvis».
6. Boks-forlengelsen til slutt, uten dom.

## 8. Exit-check for rapporten

- [ ] Fila er låst (hash i `MANIFEST.json`) før første kule-rad, lokal eller i
      poolen, og før første ε-probe.
- [ ] Valgene V1–V4 i §9 er avgjort av Morten og står i fila før låsing.
- [ ] `pool_fluks12.py` og analyseskriptet har uavhengig review `PASS`.
- [ ] ε er målt og rapportert før dommene.
- [ ] Hver kule-arm har dom etter §3.3, og `c_max` står for alle.
- [ ] Hvert `MODELLBRUDD` har årsakskode for hver tilpasning.
- [ ] Q1–Q3 står med utfall, også de som feilet.
- [ ] Hvert tall har kjøring (pool-id eller loggsti) og hash.
- [ ] Ingen utsagn om at `f` «går mot null»; bare `NULL-FORENLIG` med grense.
- [ ] Boks-rekka har ingen dom.
- [ ] Ingen ny fysikk, lov eller primitiv er innført. (Den volumvektede kilden
      er en ny diskretisering av den samme kula, ikke ny fysikk.)

---

## 9. Valg som Morten tar før låsing

Revisjon 3 rettet funn 3–12 i Opus-reviewet `t_3c701cbc`. Fire av rettingene
er vitenskapelige valg.

**Avgjort 2026-12-10 av Morten, ordrett: «Ja, A på alle».** V1, V2, V3 og V4
er dermed alternativ A, som er det teksten i §3–§4 allerede sier.
Alternativene står under for sporbarhet. Valget er ikke en låsing: fila
hashes først når Morten sier at den skal låses.

**V1 — vakten i §4.2 (funn 3).** To ting skal velges: *når* vakten gjelder
(bare for en bekreftelse via `UAVKLART`, eller for alle utfall) og *hva* den
måler. Det som fjerner motsigelsen reviewet fant, er å la vakten gjelde bare
`UAVKLART`; `KONSTANT` og `NULL-FORENLIG` leses da alltid. Innenfor det:
- **A (utkastet, anbefalt):** en bekreftelse via `UAVKLART` er «ikke testet»
  når presisjonen `2σ_c/f(fineste) ≥ 0.25`. Da teller `UAVKLART` som
  bekreftelse bare når designet var presist nok til å ha gitt det motsatte.
  Vakten og §3.4 rapporterer samme tall.
- **B′ (reviewerens mål, med samme virkeområde):** vakten bruker
  `c_max/f(fineste)`. Siden `UAVKLART` per definisjon har `c_max/f ≥ 0.25`,
  er det det samme som at **`UAVKLART` aldri teller som bekreftelse** av Q1
  eller Q2. Enkelt og strengt: Q1 bekreftes bare av `NULL-FORENLIG`, Q2 bare
  av `KONSTANT`. Ulempe: en `UAVKLART` med høy presisjon (`ĉ` mellom de to
  grensene) teller ikke, selv om den skiller.
- **C:** vakten bruker styrken fra §3.5 ved målt ε og `p̂` (under 80 % ⇒
  ikke testet). Avhenger av en modellberegning i tillegg til dataene.

(Reviewerens forslag slik det sto, `c_max/f` brukt på *alle* utfall, ville
gjort en klar `KONSTANT` i en dipole-arm «ikke testet» for Q2, fordi stor `ĉ`
gir `c_max/f ≥ 0.25`. Det er virkeområdet, ikke målet, som gir den ulempen.)

**V2 — reserveform når Q3 feiler (funn 4).**
- **A (utkastet, anbefalt):** ingen reserveform. Q3 er en forutsetning; fire
  `MODELLBRUDD` betyr at fase 1.2 ikke svarer, og det rapporteres som utfallet.
  Kostnad: den eneste målte stigen (boksen) gir `MODELLBRUDD` i alle armer
  (§3.5), så «ikke noe svar» etter 12 pool-jobber er et realistisk utfall.
- **B:** forhåndsregistrer `c + C₁·h^p + C₂·h^{2p}` med samme domsregel når
  begge tilpasningene i §3.3 feiler. Ulempe: fire parametre på fem punkter gir
  én frihetsgrad (null etter `DROPP-21`), så χ²-porten blir nesten tannløs;
  formen velges etter at boks-misfiten er sett; og den krever en ny
  styrkeberegning før låsing.

**V3 — 25 %-linja i `NULL-FORENLIG` (funn 5).**
- **A (utkastet, anbefalt nå):** behold 25 % og skriv at den er en konvensjon
  (§4.1, med tabellen over hvilket fall den svarer til).
- **B:** regn ut kontinuumverdien av den koeksakte andelen for dipolen før
  låsing, analytisk eller numerisk på et kontinuumproblem, og sett linja ut
  fra den. Eget kort; en boks-kjøring ved N = 81/101 ville være en måling av
  en beslektet størrelse før låsing og bør i så fall avklares eksplisitt.

**V4 — lesning av `NULL-FORENLIG` når `c_max < 0` (funn 8).**
- **A (utkastet, anbefalt):** dommen står, flagget `NEGATIV GRENSE` står ved
  siden av, og bare `c ≥ 0.25·f(fineste)` regnes som utelukket.
- **B:** en arm med flagget regnes som `UAVKLART`. Strengere, men kaster en
  χ²-godkjent tilpasning fordi den er for presis i feil retning.

De øvrige rettingene i revisjon 3 er presiseringer uten faglig valg:
årsakskoder for `MODELLBRUDD` (funn 6), `margin=9.0` (9), låseorden (10),
review-port (11), indreproduktet (12), konsekvensen av §1.3 (reviewets
orienteringspunkt 13) og tabell D.
