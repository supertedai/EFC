# PREREG — TDL instrumentdiagnose (I1)

| | |
|---|---|
| Kort | `t_4d3c3e13` — instrumentdiagnose I1 (denne forhåndsregistreringen). I2 = `t_50065875` (gjennomføring), I3 = `t_e5b4ef41` (premisskontroll, akse 6) |
| Forfatter | researcher (Opus-hatt) |
| Dato | 2026-12-19 |
| Mandat | Morten, eierord 2026-12-19 (kortets body) |
| Bygger på | `reports/mcp01-tdl/RAPPORT_fase12.md` @ main `4f4742e7` (sha256 `821117de…`); `fase12/PREREG_fase12.md` låst (sha256 `db21ee71…`) |
| Status | Forhåndsregistrering. Hash i `INSTRUMENTDIAGNOSE-PREREG.sha256` i denne katalogen. Fila endres ikke etter låsing; en retting er et datert tillegg med egen hash. |

---

## 0. Mandatet, og hva denne fila ikke er

Morten, ordrett (kortets body):

> Instrumentets gyldighet og hypotesenes gyldighet skal holdes fra hverandre. Vi har
> ikke grunnlag for å forkaste eller støtte H_mek. EFC har ingen ny evidens for eller
> mot. Instrumentet krever diagnose. Fire utfall må kunne representeres hver for seg:
> evidens for hypotesen, evidens mot hypotesen, utilstrekkelig evidens,
> ugyldig/utilstrekkelig måleinstrument — og det siste må aldri forveksles med de to
> første.

Denne fila forhåndsregistrerer **instrumentdiagnosen** av TDL-instrumentet etter
fase 1.2 (`RAPPORT_fase12.md`, rettet i `4f4742e7`). Den er en forhåndsregistrering
for I2 (gjennomføring av de seks aksene) og I3 (uavhengig kontroll av det
matematiske premisset, akse 6).

**Ikke en ny hypotese-dom.** Ingenting i denne fila, og ingenting i diagnosen den
beskriver, leser H_mek, H_disk eller EFC som støttet eller svekket. Diagnosen
avgjør bare om fase 1.2s *måling* — nærmere bestemt funnet «Q1 falsifisert på
centred edge» (`KONSTANT`, `ĉ = 0.004133`) og følgen av det — er et gyldig
instrumentresultat eller en instrumentfeil/premissfeil. Den er ikke fase 1.3: ingen
ny hypotesekjøring, ingen nye N utover det §5.2–§5.3 lister, ingen nye dommer.

**Ingen endring i kanon, schema eller DOI-er; ingen fase 1.3-kort og ingen
fase 1.3-kjøring.** Fase 1.2s frosne filer
(`fase12/PREREG_fase12.md`, `fase12/PREREG_fase12.sha256`, `fase12/styrke_mc.py`,
`fase12/analyse_fase12.py`, `pool_fluks12.py`, `RAPPORT_fase12.md`) røres ikke.
Alt som lages i diagnosen er tillegg under `reports/mcp01-tdl/instrumentdiagnose/`.
Fase 1.2s dommer står som de lå (det er den låste regelen som ga dem); diagnosen
sier hva de er verdt som målinger. Boks-raden N = 61 dipole edge blir stående som
beskrivende rad uten dom (RAPPORT_fase12 §6); den er ikke en del av diagnosen.

### 0.1 Utfallsrommet: fire utfall som skal holdes fra hverandre

| # | Utfall | Kode | Kan denne diagnosen utstede det? |
|---|---|---|---|
| 1 | evidens **for** hypotesen | `E+` | **Nei.** Krever en gyldig, forhåndsregistrert måling med styrke; diagnosen måler bare instrumentets gyldighet. |
| 2 | evidens **mot** hypotesen | `E−` | **Nei.** Samme. |
| 3 | **utilstrekkelig** evidens | `U` | **Ja** — når diagnostikken ikke er fullstendig eller ikke kan lukkes (uavklarte akser, manglende styrke, manglende rader). |
| 4 | **ugyldig/utilstrekkelig måleinstrument** | `I` | **Ja** — når en forhåndsregistrert akseterskel i §3 brytes. Aldri forvekslet med `E+`/`E−`. |

Konsekvens for lesningen, fastlagt før data: faller en akse, er funnet `I`, ikke
`E−`. Q1s hypotese-forventning (`centred`, begge operatorer: ikke `KONSTANT`) ble
i fase 1.2 merket *falsifisert* på centred edge. Hvis diagnosen gir `I`, er den
falsifikasjonen en **instrumentfeil** (eller premissfeil), og da er det verken
evidens for eller mot noen hypotese — begge hypoteser forutsier `c = 0` i
centred-armene (PREREG_fase12 §4.1). Hvis diagnosen består (alle akser `BESTÅTT`),
står fase 1.2s måling som en måling av kandidatrepresentasjonen; den blir ikke
evidens om EFCs ontologi eller om kontinuumsgrensen av det.

---

## 1. Utgangspunktet: hva som er målt og låst

Alle tall i §§1.1–1.3 er `DERIVED` fra den låste fase 1.2-kjøringen og står i
`RAPPORT_fase12.md` (sha256 `821117de…`), med ett unntak: den binære kildens
volumserie i §1.3 punkt 6 er fra den låste `fase12/PREREG_fase12.md` §3.1.
De er gjengitt her fordi diagnose-kriteriene i §3 refererer til dem; de er ikke
nye målinger. §1.4 er **ikke** målinger: det er instrumentbeskrivelsen utledet
av de pinnede kildefilene i §7.

### 1.1 Den euklidske andelen `f` per arm og N (RAPPORT_fase12 §3)

| Arm | N=21 | N=31 | N=41 | N=51 | N=61 |
|---|---|---|---|---|---|
| centred edge | 0.005084 | 0.004179 | 0.004323 | 0.004046 | 0.004106 |
| centred face | 1.324e‑4 | 8.359e‑5 | 6.099e‑5 | 4.525e‑5 | 3.815e‑5 |
| dipole edge | 0.01469 | 0.01282 | 0.01228 | 0.01208 | 0.01221 |
| dipole face | 0.005338 | 0.005068 | 0.005046 | 0.005012 | 0.005022 |

### 1.2 Dommene og støygulvet (RAPPORT_fase12 §2–§3)

| Arm | Dom (§3.3) | ĉ | σ_c | p̂ | χ² | c_max/f(61) | 2σ_c/f(61) | ε | ε_tol N=21 / N=31 | ε_R N=21 / N=31 |
|---|---|---|---|---|---|---|---|---|---|---|
| centred edge | **KONSTANT** | 0.004133 | 0.0004262 | 5.987 | 0.101 | 1.214 | 0.208 | 0.1503 | 2.43e‑4 / 2.39e‑4 | **0.1503** / 0.01721 |
| centred face | UAVKLART | −7.19e‑8 | 5.58e‑5 | 1.145 | 0.049 | 2.926 | 2.928 | 0.1515 | 2.42e‑4 / 2.40e‑4 | 0.07777 / **0.1515** |
| dipole edge | **KONSTANT** | 0.01202 | 0.001077 | 3.115 | 0.030 | 1.161 | 0.176 | 0.07446 | 1.75e‑4 / 1.65e‑4 | **0.07446** / 0.01467 |
| dipole face | **KONSTANT** | 0.005017 | 0.0001419 | 4.354 | 0.011 | 1.056 | 0.057 | 0.03377 | 2.26e‑4 / 2.63e‑4 | **0.03377** / 0.02852 |

`ε = max(ε_tol, ε_R, 1e‑3)` over N = 21 og 31, per arm (låst §3.2).

### 1.3 Frosne fakta diagnosekriteriene bygger på

1. **Q1-falsifikasjonen hviler på én arm og én margin.** centred edge er
   `KONSTANT` (fem punkters tilpasning, `ĉ − 2σ_c > 0`); centred face er
   `UAVKLART` med `2σ_c/f(61) = 2.928 ≥ 0.25` og teller som «ikke testet»
   (låst §4.2-vakt, V1 = A). χ²-minimumet for centred edge lå på gitterpunkt 239
   (`p = 5.975`), ikke på grensepunktet 240 (`p = 6`); differansen
   χ²(6.0) − χ²(5.975) = **1.36e‑8**. På grensen ville trinn 2 gitt `p-grense`,
   `DROPP-21` gitt `p → 0.005`, og armen `MODELLBRUDD` — og Q1 ikke falsifisert.
2. **Kontrollen feilet etter låst §4.1** (en centred-arm er `KONSTANT` →
   «instrumentet eller premisset er galt» → dipole-dommene leses ikke som funn).
   Begge dipole-armer er `KONSTANT` som måling (`ĉ/f(61) = 0.984` og `0.999`).
3. **`ε_R` (randtrappen) dominerer `ε` i alle fire armer**: per-celle-faktoren er
   72–632× `ε_tol`, per-arm-maksimum 150–632×. `ε_tol` er ~2e‑4 overalt.
4. **Alle fire armer ligger utenfor den låste styrketabellen** (§3.5 dekker
   `ε ≤ 1e‑2`; målt `ε` er 0.034–0.152). Låst PREREG har **ingen** styrke- eller
   falsk-alarm-utsagn for `ε > 1e‑2`.
5. **§3.2-forutsetningen «randfølsomheten vokser ikke med N» er brutt i
   centred face** (0.07777 → 0.1515); i tre av fire armer faller `ε_R` fra N = 21
   til N = 31.
6. **Kildens volum hopper med N for den binære kula** (fase 1.1-kilden):
   −19.4 %, −7.2 %, −6.4 %, −6.2 %, +0.2 % mot ideell kule ved N = 21…61
   (PREREG_fase12 §3.1). Den volumvektede kilden i fase 1.2 har massa nøyaktig
   M og er ny kode skrevet etter fase 1.2-låsing.
7. **`σ_c` er nominell** (låst §3.3): uavhengig støy; trappefeilen er deterministisk
   og kan være korrelert mellom N. Vernet er χ²-testen i trinn 2.

### 1.4 Hva «instrumentet» er (pinnede komponenter)

| Komponent | Definisjon (låst) |
|---|---|
| Gitter | `controlled_matrix.Lattice(N, h)`, `N³` noder, boks 20, `h = 20/(N−1)`, `N ∈ {21,31,41,51,61}` |
| Løser | `controlled_matrix.solve_field(lat, rho, bnd, G_eff=1.0, a0=2.0, mode, max_iter=500, tol=1e−4, damping=0.3)`; `μ(x) = x/√(1+x²)` (`kernel.aqual.mu_standard`), gulv `MU_FLOOR = 1e−6` |
| Domene | `boundary_kind="sphere_r"`, Dirichlet-maske `r > R`, **R = 9.0**, `φ = 0` på Dirichlet-nodene |
| Kilde | volumvektet kule radius 2.0 (`pool_fluks12.ball_weights`, 8³ delpunkter), `M = 50`, `G = 1`; dipol: to kuler i `(±4,0,0)` med `M/2` hver; `ρ = M·v/(Σv·h³)` |
| Fluks | `j_e = w_e (φ_j − φ_i)/h`; `w` fra `edge_weights` (edge) eller `face_weights` + `gradient_centered` (face) |
| Observabel | `f = coexact_fraction(B1, j, w_metric=None)` = `1 − grad_fraction` (euklidsk indreprodukt). Den metriske (`w_metric = 1/w`) rapporteres udømt |
| Dommeregel | `fase12/styrke_mc.py: regel_full` uendret, på fempunktsstigen med `ε = max(ε_tol, ε_R, 1e−3)` over N = 21, 31 (`ε_tol = |f(tol=1e−5) − f(tol=1e−4)|/f(tol=1e−4)`, `ε_R = max_{±} |f(R±h/4) − f(R)|/f(R)`) |
| Feilmodell | uavhengig relativ støy på hvert punkt, `σ_f = ε·f_i`, faste vekter `1/(ε·f_i)²` |

**De fire armene:** `centred`/`dipole` × `edge`/`face`. Referanser til «S0» betyr
instrumentet slik det er låst over.

### 1.5 Hva diagnosen skal forklare (de seks aksene)

Kortets seks akser, med hver sin kandidatmekanisme fra RAPPORT_fase12 §1:

| Akse | Kandidatmekanisme | Kort spørsmål |
|---|---|---|
| 1 | den trappeformede kuleranden (`sphere_r`-masken) | kan en jevnere rand gi et annet svar? |
| 2 | den volumvektede kilden (ny kode etter låsing) | gir den binære kilda (fase 1.1) et annet svar? |
| 3 | korrelert, deterministisk trappefeil vs nominell `σ_c` | kan en felles forskyvning forklare `KONSTANT` uten at χ² ser det? |
| 4 | `ε_R = 0.15` ved N = 21 | er den en N = 21-effekt eller en systematikk som overlever forfiningen? |
| 5 | feilmodellen utenfor tabellen (`ε = 0.034–0.152`) | hva er falsk alarm og styrke i det målte området? |
| 6 | det matematiske premisset i låst §4.1 | holder premisset Q1-forventningen bygger på? |

---

## 2. Felles regler for alle aksene

R1. **Ingen terskel flyttes etter at et resultat foreligger** (låst §3.2-regel).
    Alle grenser under er satt her, før første diagnosekjøring.
R2. **Verdikt-nivå bruker den låste regelen uendret.** Når en variant gir en
    komplett fempunktsstige (N = 21…61), dømmes den med
    `fase12/styrke_mc.py: regel_full` uendret og med variantens egen `ε` målt
    etter låst §3.2. Ingen ny dommeregel, ingen nye domskategorier.
R3. **Lokale målinger (N = 21, 31) gir aldri en §3.3-dom.** De rapporteres som
    observabler mot de frosne S0-verdiene. En akse kan bare lukkes på
    verdikt-nivå når stigen finnes (§5.2).
R4. **Deltakelse fra frosne rader er lov, ny kjøring er det ikke** for de radene
    som allerede finnes: S0-verdiene og `ε`-probene ved N = 21, 31 (32 rader i
    `fase12/out/rader.jsonl`) leses direkte og kjøres ikke på nytt.
R5. **Statuskoder** følger `efc-premise-default`: utgangstallene er `DERIVED` fra
    fase 1.2; premisset i akse 6 er `SOURCE-STATED` (sitert med pin); designvalgene
    i denne fila er `ASSUMED` (med begrunnelse); alt som ikke er funnet er
    `UNMAPPED`. Ingen `VERIFIED` (ingen uavhengig part har kjørt koden).
R6. **Manglende evne eller uforutsett situasjon:** stopp og rapporter gapet; ikke
    improviser en regel (I2s ramme). Et gap er et funn om PREREG-en, ikke en
    anledning til å velge.
R7. **Syntetisk kurvemodell for Monte Carlo-ene (akse 3 og 5).** Med `F = f(61) ≡ 1`
    (skalert; `regel_full` er enhetsuavhengig) og relativ konstant `ρ = c/F`
    (`ρ ∈ [0, 1]`):
    `f_sann(h) = ρ·F + (1−ρ)·F·(h/h_61)^p`, `h_61 = 20/60`.
    Dette er samme familie som den låste `styrke_mc.py` (`f = c + C h^p` med
    `C = F(1−ρ)/h_61^p ≥ 0`), skalert til `f(61) = F`; for `ρ < 1` er
    `f_sann(h) ≥ F > 0` for alle N i stigen, og for `ρ = 1` er kurven konstant
    `F`. Generatoren i diagnoseskriptet er `f_i = f_sann(h_i)·(1 + ε z_i)` med
    `z_i ~ N(0,1)` uavhengig på de fem punktene. For akse 3 legges `+ δ` til
    (additivt, i enheter av `F`, perfekt korrelert mellom de fem punktene),
    `δ ~ Uniform(−b, b)`. Trekk telles per **forsøk**: `n = 20 000` forsøk per
    celle; et trekk der noen `f_i ≤ 0` forkastes og telles. Andelen måles og
    rapporteres per celle og er **ikke antatt liten** (den kan bli stor når `b`
    er stor, f.eks. i celler med `b = 2`). De rapporterte sannsynlighetene er
    andeler av de **aksepterte** trekkene (nevner = antall aksepterte; både
    antall forkastede og antall aksepterte står i utdata). Er mer enn 5 % av
    trekkene i en celle forkastet, merkes cellen `UAVKLART`; verdien rapporteres
    da som beskrivende og kan ikke bære en `BESTÅTT`. `regel_full` brukes uendret
    på de fem `f_i`.
    **Den målte `ĉ/f(61) = 1.007` (centred edge) ligger over grid-ets toppunkt
    `ρ = 1.00`** (den er et tilpasningsestimat som kan overstige 1 når den
    tilpassede kurven ved N = 61 ligger over den målte `f(61)`). Den leses derfor
    ved gridets toppunkt `ρ = 1.00` (konstant kurve) og merkes «ved gridets
    topp»; grid-et utvides ikke til `ρ > 1` fordi `f_sann` da blir negativ ved
    grove N for store `p`.

---

## 3. Diagnose per akse

For hver akse: **spørsmål**, **inngrep/definisjon**, **observabler**, **forutsigelse
(registrert før data)**, **stoppregel**, **kriterium (bestått / ikke bestått /
uavklart)**. Konsekvensene for Q1/Q2 står samlet i §4.

### 3.1 Akse 1 — jevnere randbetingelser (kutt-kant mot trapp)

**Spørsmål.** Er det flate restnivået (centred edge `KONSTANT`, `ĉ ≈ f(61)`) og
den store `ε_R` forårsaket av at randbetingelsen er en *trapp*: Dirichlet-masken
`r > R` legger veggen på nabonodene, ikke på kula `|x| = R`?

**Inngrep S1 — kutt-kant (sub-celle Dirichlet).** Ny kode; alt annet enn randens
plassering er som S0 (samme gitter, samme node- og kantliste, samme kilder, samme
μ, samme løser og parametre).

- Dirichlet-mengden er `D₁ = {v : r_v ≥ R}` (i S0: `r > R`), interiøret er
  `{r_v < R}`. Noder som ligger nøyaktig på kula (`r = R`) er på veggen og har
  `φ = 0`.
- For hver kant `e = (i, j)` med `r_i < R ≤ r_j`: la `s_e ∈ (0, 1]` være
  brøkdelen av kanten fra `i` til skjæringspunktet med `|x| = R`, løst eksakt av
  andregradsligningen `|x_i + t(x_j − x_i)|² = R²` (minste rot i `(0,1]`).
  For kanter med begge endepunkter i interiøret er `s_e = 1`.
- Effektiv kantlengde `ℓ_e = s_e·h`. Konduktansen for en interiør–Dirichlet-kant
  blir `w_e / s_e` (veggen ligger `s_e h` unna, ikke `h`); interiør–interiør-kant
  som i S0 (`w_e`). Systemet for interiøret har samme fortegnskonvensjon som
  `solve_field`: `Σ_e (w_e/s_e)(φ_i − φ_j) = rhs_i` med
  `rhs_i = −4πG ρ_i h²` og `rhs = 0` på veggen.
- Vekten `w_e`: **edge-mode** `w_e = max(μ(|φ_j − φ_i| / (a0 · s_e h)), MU_FLOOR)`
  (kantens faktiske gradient over `ℓ_e`, med samme gulv `MU_FLOOR = 1e−6` som
  S0); **face-mode** uendret fra S0 (`gradient_centered` på `φ` med `φ = 0` i
  `D₁`, `face_weights` som i S0, gulv som i S0), bare konduktansen får `1/s_e`.
- Fluks, med samme orientering som i S0 (`j_e = w_e(φ_j − φ_i)/h`):
  `j_e = (w_e/s_e)(φ_j − φ_i)/h` på kutt-kanter, ellers `w_e(φ_j − φ_i)/h`.
  Med definisjonen av `div_j` som i S0 (`div_j[i] += j_e`, `div_j[j] −= j_e`)
  gir da `h·div_j = −(A_{w,s}φ)` ledd for ledd.
- Løseren er den samme dempede Picard-iterasjonen med samme parametre og samme
  startgjetting (lineær Poisson med `w = 1` på samme kutt-operator og `D₁`).

**Kontroll S1b (vektkonvensjonen).** Samme S1, men med S0s vektformel også på
kutt-kanter (`w_e = max(μ(|Δφ|/(a0 h)), MU_FLOOR)`, konduktans `w_e/s_e`). Bare for
`centred edge` ved N = 21 og 31 (2 lokale rader), for å vise at valget av
vektformel på kutt-kanten ikke driver resultatet. Rapporteres; inngår ikke i
kriteriet.

**Observabler.**
- `f_S1(N, arm)` for N = 21, 31 (alle fire armer) og, hvis Nivå B er autorisert,
  hele stigen N = 21…61.
- `ε_R^{S1}(N, arm)` for N = 21, 31 (samme definisjon som låst §3.2:
  `R = 9 ± h/4`), og `ε_tol^{S1}(N, arm)` fra et nominell-radius-kjøring ved
  `tol = 1e−5` for N = 21, 31 (samme formel som låst §3.2). `ε_S1` per arm blir
  `max(ε_tol, ε_R, 1e−3)` over N = 21, 31 — de 8 `tol=1e−5`-radene
  (4 armer × 2 N) er derfor med i radelisten under.
- `Δ1(N, arm) = f_S1(N, arm) − f_S0(N, arm)`, og relativ `Δ1/f_S0`.
- **Konvensjonssjekk (må kjøres, ikke en fysikkpåstand).** To separate ledd:
  (a) **algebraisk identitet:** med `div_j` definert som i S0 og
  `(A_{w,s}φ)_i = Σ_e (w_e/s_e)(φ_i − φ_j)` krev
  `max_interiør |h·div_j + (A_{w,s}φ)_i| / max|rhs| ≤ 1e−10` (maskinpresisjon
  relativt `rhs`-skalaen); feiler den, skrives ingen rad (`exit ≠ 0`).
  (b) **ikke-lineært residu:** `r = max_interiør |(A_{w,s}φ)_i − rhs_i| /
  max|rhs|` **rapporteres per rad uten egen terskel** — det er `O(tol)`, som i
  S0, siden løseren stopper på iterasjonsendring og rekomponerer vektene etter
  løkka. `converged` er `True` bare ved samme stoppkriterium som S0
  (`max|Δφ| / (max|φ| + 1e−10) < tol`); en rad med `converged = False` regnes
  som manglende (låst §3.3).
  Dessuten: `s_e ∈ (0, 1]` for alle kutt-kanter; antall kutt-kanter og `min s_e`
  rapporteres; `D₁ ∩ kilde = ∅` sjekkes som i S0.

**Forutsigelse (registrert før data, symmetrisk).**
- *Hvis trappe-randen er kilden* til det flate nivået eller til `ε_R`:
  `|Δ1|` vil være av samme størrelse som signalet (`≥ 0.5·|ĉ_a|`) ved N = 21
  eller 31, og/eller `ε_R^{S1}` vil falle klart (faktor ≥ 3), og/eller
  S1-stigens verdikt for centred edge vil ikke lenger være `KONSTANT`.
- *Hvis trappe-randen ikke er kilden*: `|Δ1|` ligger innenfor den låste
  rand-båndbredden (`|Δ1| ≤ ε_R^{S0}(N)·f_S0(N)` ved N = 21 og 31 for
  centred-armene), `ε_R^{S1}` er av samme størrelsesorden som `ε_R^{S0}`, og
  S1-stigens verdikt er `KONSTANT` som for S0.

**Stoppregel.** Nivå A: nøyaktig 32 lokale rader for S1
(4 armer × 2 N × {nominell, R−h/4, R+h/4, tol=1e−5}) pluss 2 S1b-rader. Nivå B:
nøyaktig 12 pool-rader (N = 41, 51, 61 × 4 armer), bare etter Mortens ord (§6,
M2). Ingen ekstra rader, ingen bytte av N, ingen nye varianter etter at første
rad er sett.

**Kriterium.**
- *Verdikt-nivå (Nivå B komplett for armen, jf. §5.2):* `BESTÅTT` hvis S1-stigen, dømt av `regel_full`
  uendret med `ε_S1`, gir `KONSTANT` for centred edge. `IKKE BESTÅTT` hvis
  verdikten for centred edge er en annen (`NULL-FORENLIG`, `UAVKLART`,
  `MODELLBRUDD`). `ĉ_S1`, `σ_c,S1`, `p̂_S1`, `χ²_S1` rapporteres for alle armer.
  Merk: `IKKE BESTÅTT` betyr at funnet ikke er robust mot inngrepet — ikke at
  trappe-randen er bevist som årsak (se §4.1).
- *Uten Nivå B:* aksen er `UAVKLART` (lokale tall rapporteres, men en §3.3-dom
  krever stigen, R3). «Lokalt signal» merkes som `materialsk` hvis
  `max_N |Δ1| ≥ 0.5·|ĉ_a|` for en arm, ellers `lite`.
- *Sekundær observabel (ingen egen dom):* forholdet `ε_R^{S1}/ε_R^{S0}` ved
  N = 21 og 31. Er det ≤ 1/3 ved begge N, rapporterer teksten at randfølsomheten
  avtar med en faktor ≥ 3 under inngrepet S1 (en målt reduksjon under inngrepet,
  ikke en identifikasjon av årsak; gjelder `ε`, ikke nødvendigvis `ĉ`).

### 3.2 Akse 2 — binær kontra volumvektet kilde

**Spørsmål.** Er det flate restnivået forårsaket av den **volumvektede kilden** —
den ene delen av instrumentet som er ny kode skrevet etter fase 1.2-låsing (§3.1
i låst PREREG) — eller gir den **binære kilden** fra fase 1.1 samme svar?

**Inngrep B0 — binær kilde.** Samme domene (`sphere_r`, R = 9.0), samme rand,
samme løser og parametre som S0, men kilden erstattes av den låste fase 1.1-kilda:
noder med `r < 2.0` får lik masse `M/n_src` hver (`lib_flux.sources` med
`r_source = 2.0`; `r_source = max(2.0, 1.2h) = 2.0` for alle N i stigen), dvs.
`ρ = M/(n_src h³)` på de nodene. M = 50, dipol som to kuler i `(±4,0,0)` med
`M/2` hver. Ingen annen forskjell fra S0.

**Observabler.**
- `f_B0(N, arm)` for N = 21, 31 (alle fire armer) og, hvis Nivå B, hele stigen.
- `Δ2(N, arm) = f_B0(N, arm) − f_S0(N, arm)` (relativ og absolutt).
- Kildens volumforhold `vol_B0/ideal` og `vol_S0/ideal` per N (kildens formfeil;
  fra radene).
- `ε_R^{B0}` og `ε_tol^{B0}` ved N = 21, 31 (samme definisjon som §3.2) — trengs
  hvis Nivå B kjøres; `tol = 1e−5`-radene (4 armer × 2 N = 8) er derfor med i
  radelisten.
- Konvensjonssjekk: `Σρ·h³ = M` innen 1e−12; ingen kildenode i `D`.

**Forutsigelse (registrert før data).**
- *Hvis den volumvektede kilden (koden/diskretiseringen) er kilden* til funnet:
  B0 vil gi en annen `f` av samme størrelsesorden som signalet, og/eller
  B0-stigens verdikt for centred edge vil ikke være `KONSTANT`.
- *Hvis den ikke er kilden*: B0 og S0 gir samme verdikt (`KONSTANT` for
  centred edge) og `|Δ2|` innenfor stigens `ε`. Merk: forventningen om at den
  binære kildens volumfeil (opptil −19.4 % ved N = 21) gir en større
  diskretiseringsfeil, er *ikke* en del av kriteriet; det er den målte verdikten
  som avgjør.

**Stoppregel.** Nivå A: 32 lokale rader (4 armer × 2 N × {nominell, R±h/4,
tol=1e−5}). Nivå B: 12 pool-rader (N = 41, 51, 61 × 4 armer) etter Mortens ord
(§6, M2). Ingen ekstra rader eller varianter.

**Kriterium.**
- *Verdikt-nivå (Nivå B komplett for armen, jf. §5.2):* `BESTÅTT` hvis B0-stigen gir `KONSTANT` for centred
  edge (samme regel, `ε_B0`); `IKKE BESTÅTT` ellers. Som i §3.1: `IKKE BESTÅTT`
  betyr at funnet ikke er robust mot inngrepet, ikke at kilden er bevist som årsak.
- *Uten Nivå B:* `UAVKLART`; lokal `Δ2` rapporteres (merket `materialsk` hvis
  `max_N |Δ2| ≥ 0.5·|ĉ_a|`, ellers `lite`).

### 3.3 Akse 3 — korrelert kontra ukorrelert trappefeil

**Spørsmål.** `σ_c` er nominell og antar uavhengig støy; trappefeilen er
deterministisk og kan være korrelert mellom N (samme fortegn og størrelse på
alle fem punktene). Kan en slik felles forskyvning forklare eller velte en
`KONSTANT`-verdikt uten at χ²-testen ser det?

**Ingen nye gitternoder i akse 3.** Den bruker (a) de frosne `R ± h/4`-radene
ved N = 21, 31, (b) R-skanne-radene fra akse 4 (lokal), (c) `f_S1 − f_S0` fra
akse 1 hvis den finnes, og (d) en ny Monte Carlo på syntetiske kurver.

**Definisjoner.**
- `b*_a` — den minste **absolutte felles forskyvningen** `|δ|` (i enheter av
  armens `f_0(61,a)`) der funnet slutter å være robust: en tosidig
  **skift-og-tilpass-test**. For hver `δ` på det låste, tosidige grid-et
  `δ ∈ {−2.000, −1.9975, …, 0, …, +1.9975, +2.000}` (1601 verdier, trinn
  0.0025) evalueres `regel_full` uendret på de fem frosne verdiene
  `f_0(N,a) + δ·f_0(61,a)` med armens låste `ε_a` (uendret); `b*_a` er den
  minste `|δ|` der verdikten ikke lenger er `KONSTANT` (ved `δ = 0` er den
  `KONSTANT` for de tre armer det gjelder). Både positiv og negativ `δ` inngår,
  slik at fortegnet i den symmetriske MC-forskyvningen `δ ~ Uniform(−b, b)`
  dekkes. Ugyldige skift er bare negative: et skiftet punkt blir ≤ 0 når
  `δ ≤ δ_min,a := −min_N f_0(N,a)/f_0(61,a)` (for centred edge ≈ −0.985);
  skift med `δ ≤ δ_min,a` merkes `ugyldig` og telles verken som treff eller
  ikke-treff. `b*_a` er den minste `|δ|` med et gyldig skift der verdikten ikke
  lenger er `KONSTANT`; finner ingen gyldig `|δ| ≤ 2` et skifte, skrives
  `b*_a > 2`. *Den nominelle marginen `ĉ_a − 2σ_c,a` er ikke
  lenger terskelen*: den forutsetter at tilpasningen og vektene holdes faste,
  mens skift-og-tilpass-testen regner `σ_c`, `p̂` og tilpasningsgrenen på nytt
  på de skiftede dataene (slik regelen faktisk gjør). Marginen rapporteres som
  beskrivelse ved siden av.
- `B_a` — den målte trappe-båndbredden: `max` over `k ∈ {−2,−1,1,2}` (R-skanne,
  §3.4) og over N = 21, 31 av `|f_S0(9 + k·h/4, arm) − f_S0(9, arm)|`.
  R-skanne-radene (`k = ±2`) er en forutsetning: er de ikke kjørt, er `b_målt`
  for den armen ikke målt (input utilgjengelig for armen). Det er
  §3.3-kriteriets ordnede punkter som avgjør aksen, og bare rader for
  `K_set`-armene kan gjøre `b_målt` utilgjengelig for en nødvendig arm. Ingen
  fallback til `k = ±1`.
- `E_a = max` over **N = 21 og 31** (akse 1, Nivå A) av
  `|f_S1(N, arm) − f_S0(N, arm)|` — trappefeilens direkte anslag. Er S1-radene
  ikke målt, er `E_a` **ikke satt til 0**: for en `K_set`-arm er da `b_målt`
  ikke målt, og **det fulle ordnede kriteriet i §3.3** avgjør aksen (et gyldig
  avvik i en annen `K_set`-arm har forrang).
- `b_målt,a = max(B_a, E_a)` (med S1 bare fra N = 21, 31; Nivå B-rader endrer
  ikke `b_målt`).
- **Korrelert Monte Carlo:** modellen i R7, med felles additivt ledd
  `δ ~ Uniform(−b, b)` i enheter av `F` (`F = f(61)` i den syntetiske kurven;
  i cellevalget under er `b = b_målt,a/f_0(61,a)` den relative målte bredden).
  `n = 20 000` forsøk per celle (aksepterte og forkastede telles, jf. R7), frø
  20261219. Med `ρ̂_a = clip(ĉ_a/f_0(61,a), 0.00, 1.00)` (nedre klipp for
  centred face, der `ĉ ≈ −7.2e−8` gir `ρ̂ = 0.00`; øvre klipp for centred edge,
  der `ĉ/f_0(61) = 1.007` gir `ρ̂ = 1.00`, «ved gridets topp», jf. R7) er cellene
  for hver av de fire armene: `p` = nærmeste tabellerte `p` til `p̂_a` i
  §3.5-grid-et (ved midtpunkt: den minste), `ε = ε_a` (armens målte `ε` fra
  §1.2), og `(b, ρ)` i mengden
  `{(b_g, 0) : b_g ∈ {0, 0.01, 0.02, 0.05, 0.10, 0.15, 0.20, 0.30, 0.50}} ∪
  {(0, ρ̂_a), (b_målt,a/f_0(61,a), 0), (b_målt,a/f_0(61,a), ρ̂_a)}`.
  Sammenfaltende par (f.eks. når `b_målt,a/f_0(61,a)` er lik en `b_g`) kjøres
  **én gang** (mengde-unionen); antall celler per arm er derfor 12 med mindre
  noe sammenfaller, i så fall færre, og det som sammenfalt skal stå i
  rapporten. Nabocelle i `p` rapporteres **ikke** som egen celle i akse 3
  (bare i akse 5).

**Observabler.** `b*_a`; `B_a`; `E_a`; `b_målt,a`; for hver arm med `KONSTANT`
i fase 1.2: `P_fa^{korr} = P(KONSTANT | c = 0, b = b_målt,a/f_0(61,a))` og den
ukorrelerte referansen `P_fa^{ind}` (samme celle, `b = 0`), samt `P(KONSTANT)`
ved `ρ = ρ̂_a` med og uten korrelert ledd.

**Forutsigelse.**
- *Hvis en korrelert feil av målt størrelse kan veltet verdikten:* `b*_a ≤
  b_målt,a/f_0(61,a)` for minst én `KONSTANT`-arm, og/eller `P_fa^{korr}`
  overstiger 5 % i cellen.
- *Hvis ikke:* `b*_a > b_målt,a/f_0(61,a)` for alle `KONSTANT`-armer, og
  `P_fa^{korr}` er av samme størrelsesorden som `P_fa^{ind}` (≤ 5 %).

**Stoppregel.** MC-en kjøres nøyaktig på grid-et over, med `n = 20 000` og frø
20261219, én gang. Ingen utvidelse av grid-et eller n etter at tallene er sett.
Ingen nye gitternoder. (Skift-og-tilpass-testen for `b*_a` er ren tallknusing på
de frosne `f`-verdiene og kjøres én gang på det låste `δ`-grid-et.)

**Kriterium (avgjøres i denne rekkefølgen; nødvendige armer er `K_set` = de tre
armer med `KONSTANT` i fase 1.2: centred edge, dipole edge, dipole face).**
1. `IKKE BESTÅTT` hvis minst én `K_set`-arm har et **gyldig** avvik:
   `P_fa^{korr} > 0.05` i en R7-gyldig celle, eller `b_målt,a/f_0(61,a) ≥ b*_a`
   med begge målt og `b*_a` kjent (innenfor gyldige skift).
2. `BESTÅTT` hvis for **alle** `K_set`-armer: `b_målt,a/f_0(61,a) < b*_a` (med
   sensureringen under: `b*_a > 2` og `b_målt,a/f_0(61,a) < 2` teller som oppfylt)
   **og** `P_fa^{korr}(b = b_målt,a/f_0(61,a)) ≤ 0.05` i en R7-gyldig celle.
3. `UAVKLART` ellers — det vil si: `b_målt` ikke kan måles for en `K_set`-arm
   (S1- eller R-skanne-rad mangler), den **nødvendige målbredde-cellen** for
   armen er R7-ugyldig (en gyldig referansecelle kan ikke erstatte den), eller
   sammenligningen er sensurert uten kjent `b*`-side. Et gyldig avvik (punkt 1)
   har forrang over `UAVKLART`.
- **Sensurering:** er `b*_a > 2` (ingen gyldig forskyvning `|δ| ≤ 2` veltet
  verdikten), regnes `b_målt,a/f_0(61,a) < b*_a` som oppfylt når
  `b_målt,a/f_0(61,a) < 2`; er `b_målt,a/f_0(61,a) ≥ 2`, er sammenligningen
  `UAVKLART` med mindre `P_fa^{korr} > 0.05` i en **R7-gyldig** celle alene gir
  `IKKE BESTÅTT`.
- **Gyldige skift:** skift med `δ ≤ δ_min,a` er ugyldige (se over); `b*_a` er
  allerede definert over gyldige skift, og sammenligningen
  `b_målt,a/f_0(61,a) < b*_a` gjelder de gyldige skiftene
  (`δ ∈ (δ_min,a, 2]`); det står i rapporten.
- **Celler merket `UAVKLART` av R7** (mer enn 5 % forkastede trekk) kan verken
  bære `BESTÅTT` eller levere beslutningsgrunnlag for `IKKE BESTÅTT`; de
  rapporteres som beskrivende. `IKKE BESTÅTT` kan da bare gis gjennom en annen
  betingelse i dette kriteriet som er avgjort med gyldige tall (f.eks.
  `b_målt,a/f_0(61,a) ≥ b*_a` med begge målt og `b*_a` kjent); ellers er aksen
  `UAVKLART`.

### 3.4 Akse 4 — konvergens mot høyere oppløsning

**Spørsmål.** Er `ε_R = 0.15` ved N = 21 en **N = 21-effekt** (en enkelttreff ved
den grove oppløsningen, eller en spiss i R) eller en **systematikk som overlever
forfiningen**? Og: ser stigen `ε_R(N)` ut til å dø mot tabellgrensen `1e−2`?

**Observabler (lokal R-skanne, Nivå A).**
- R-skanne ved N = 21 og 31, fire armer:
  `R ∈ {9 + k·h/4 : k = −2,−1,0,+1,+2}` (`k = 0, ±1` er de frosne radene og
  kjøres ikke på nytt; `k = ±2` er 16 nye lokale rader: 4 armer × 2 N × 2).
- `B_R(N, arm) = max_k f(9 + k h/4) − min_k f(9 + k h/4)` (båndbredden over
  ±h/2), rapportert som breddefordeling.
- **Spiss-test (kan slå ut):** `B_ytre(N, arm) = max_{k∈{±2}} |f(9 + k h/4) −
  f(9)| / f(9)`, og `ε_R^{låst}(N, arm)` (definert av `k = ±1`). En *spiss* er
  `ε_R^{låst} > 2·B_ytre` (den lokale følsomheten ved `|δR| = h/4` er mer enn
  dobbelt av avviket ved `±h/2`). Merk: `ε_R^{låst} ≤ B_R/f(9)` alltid, fordi
  den bredere skannen inneholder de tre punktene som definerer `ε_R`; forholdet
  `ε_R^{låst}/(B_R/f(9))` kan derfor ikke brukes som spiss-test og rapporteres
  bare som tall.
- Skanneformen: `f(9 + k h/4)/f(9) − 1` for k = −2…2 (fortegn og krumning).

**Observabler (N-dependens, Nivå B).**
- `ε_R(N, arm)` for N = 41 og 51 (samme definisjon som låst §3.2: `R = 9 ± h/4`)
  for alle fire armer: 4 armer × 2 N × 2 prober = **16 pool-rader**.
  N = 61-prober er ikke med i Nivå B (kostnad; se §5.3 og §6 M4).
- `log ε_R` mot `log h`: minste-kvadraters helning (eksponent `q`) over de målte
  N for hver arm, og `ε_R`-verdiene selv. Er den beregnede `ε_R(N)` (maksimum
  over begge prober) nøyaktig 0 ved et N som inngår i tilpasningen, er `log ε_R`
  ikke definert: da skrives «`q` ikke definert (`ε_R = 0` ved N = …)», og
  kriteriet leses uansett på `ε_R`-verdiene og `N_fin` som før.
- Hvis N > 61 er autorisert (Nivå C, §5.3): `ε_R(N)` og `f(N)` på samme måte for
  de autoriserte N.
- **Sjekkpunkt for kriteriet:** `N_fin = 51` hvis Nivå B er komplett for alle
  fire armer (N = 41 og 51 for alle fire); ellers `N_fin = 41` hvis N = 41 er
  målt for alle fire armer; ellers er aksen `UAVKLART`. Nivå C-rader (N > 61)
  rapporteres separat og inngår **ikke** i `N_fin`.

**Forutsigelse (registrert før data).**
- *N = 21-effekt:* `ε_R` faller videre fra N = 31 til N = 41/51; spiss-testen
  slår ikke ut ved N = 21 (`ε_R^{låst} ≤ 2·B_ytre`, dvs. den låste `ε_R` er en
  representativ bredde for båndet, ikke en enkelttreffspiss); eksponenten `q > 0`.
- *Systematikk som overlever forfiningen:* `ε_R(41)` eller `ε_R(51)` er ≥
  `ε_R(31)` for minst én arm, og `ε_R` blir ikke under `1e−2`; eller
  spiss-testen slår ut ved N = 21 (`ε_R^{låst} > 2·B_ytre`) uten at `ε_R` faller
  ved Nivå B.

**Stoppregel.** Nivå A: 16 lokale rader (`k = ±2`). Nivå B: 16 pool-rader
(N = 41, 51 × 2 prober × 4 armer) etter Mortens ord (§6, M3). Ingen prober ved
N = 61 eller høyere uten at Morten har autorisert Nivå C (§6, M1/M4).

**Kriterium** (lest ved `N_fin`; likhet `<`/`≤` er avgjort her: `ε_R = 1e−2`
teller som innenfor):
- `BESTÅTT` hvis for **alle fire armer** `ε_R(N_fin) ≤ 1e−2` og `ε_R` ikke
  vokser fra N = 31 til `N_fin` (dvs. `ε_R(N_fin) ≤ ε_R(31)`).
- `IKKE BESTÅTT` hvis minst én arm har `ε_R(N_fin) > 1e−2`, eller `ε_R(N_fin)
  > ε_R(31)` (systematikk som overlever forfiningen).
- `UAVKLART` hvis Nivå B-probene ikke er kjørt (bare lokale tall finnes).
- Merk: kriteriet gjelder randfølsomhetens oppførsel under forfining. Det endrer
  ikke den historiske `ε` for fase 1.2 (`ε` er låst til maks over N = 21 og 31);
  en lavere `ε_R` ved N ≥ 41 flytter ikke den låste verdikten inn i den låste
  styrketabellen.
- Den lokale R-skannen rapporteres alltid: slår spiss-testen ut ved N = 21
  (`ε_R^{låst} > 2·B_ytre`), skrives det at den låste `ε_R` er en spiss, ikke en
  representativ bredde (gjelder som forklaring på `ε`, ikke som dom).

### 3.5 Akse 5 — falsk alarm og styrke for `ε` i det målte området 0.03–0.15

**Spørsmål.** Den låste styrketabellen (§3.5) dekker bare `ε ≤ 1e−2`; målt `ε`
er 0.034–0.152. Hva er falsk-alarm-sannsynligheten og styrken til den låste
regelen i det området som faktisk er målt — og har en `KONSTANT`-verdikt ved
målt `ε` statistisk innhold?

**Ingen gitternoder.** Ny Monte Carlo på syntetiske kurver, som låst §3.5,
med `regel_full` importert uendret fra `fase12/styrke_mc.py` (hash sjekket mot
§7).

**Design (låst her).**
- Modell: R7 (skalert `F = f(61) ≡ 1`, `ρ = c/F ∈ [0, 1]`; samme familie som
  låst `styrke_mc.py` for `ρ < 1`, med `ρ = 1` som konstant kurve; den målte
  centred-edge-verdien `ĉ/f(61) = 1.007` leses ved gridets topp `ρ = 1.00`, jf.
  R7). Fem punkter N = 21…61, uavhengig relativ støy `ε` på hvert
  punkt, vekter `1/(ε f_i)²` med målt `f_i`.
- Grid: `p ∈ {0.5, 1.0, 1.5, 2.0, 3.0, 4.0, 6.0}`;
  `ε ∈ {0.03, 0.05, 0.075, 0.10, 0.15, 0.175}`;
  `ρ = c/f(61) ∈ {0.00, 0.01, …, 0.95} ∪ {1.00}` (97 punkter; `ρ ≤ 1` som i R7).
  7 × 6 = 42 `(p, ε)`-kurvefamilier, hver med 97 `ρ`-punkter = 4074 simulerings-
  celler.
- `n = 20 000` forsøk per simuleringscelle; frø 20261219 (SeedSequence.spawn per
  `(p, ε)`-kurvefamilie, samme mor og prinsipp som i den låste `styrke_mc.py`).
- Utdata: `<katalog>/out/styrke_mc_diag.json` med samme kolonner som den låste
  (KONSTANT, NULL-FORENLIG, UAVKLART, MODELLBRUDD, DROPP-21 brukt, negativ
  grense) per celle og kurve.

**Observabler og lesning (fastlagt før tallene).**
- For hver arm: les cellen med `ε_tab` = minste tabellerte `ε ≥ ε_målt` og
  `p_tab` = nærmeste tabellerte `p` til `p̂` (ved midtpunkt: den minste av de to;
  nabocellen rapporteres også). `P_fa,a` og `P_fa,ctrl` **rapporteres ved den
  valgte cellen `(ε_tab, p_tab)`** — ikke som tall ved det eksakte
  `(ε_målt, p̂)`-paret.
  - `P_fa,a = P(KONSTANT | c = 0)` i cellen.
  - **Kontrollens falske alarm (to armer):**
    `P_fa,ctrl = 1 − Π_{a ∈ {centred edge, centred face}} (1 − P_fa,a)` — dvs.
    under modellen at begge de to centred-armene har sine målte celler og
    uavhengig støy, sannsynligheten for at **minst én** centred-arm leser
    `KONSTANT` når `c = 0`. Dette er samme hendelse som låst §4.1 kaller
    «kontrollen feiler»; i fase 1.2 var den 5–7 % ved `ε ≤ 3e−3` og `p ≥ 0.7`.
  - Styrke: minste `c/f(61)` som gir 50 % og 80 % `P(KONSTANT)` i cellen (samme
    konvensjon som låst §3.5: «fra x», «x–y», «uoppnåelig (maks …)»); grid-et
    slutter på `ρ = 1.00` (konstant kurve), og en styrketerskel som ikke nås
    innenfor grid-et skrives «ikke nådd i grid-et (ρ ≤ 1.00)» — ikke som
    «uoppnåelig». For centred edge ligger den målte `ĉ/f(61) = 1.007` over
    gridets toppunkt; styrken leses ved `ρ = 1.00` og merkes «ved gridets topp»
    (jf. R7).
  - `2σ_c/f(61)` og `c_max/f(61)` fra den låste dommen står ved siden av.
- **Terskel `α_stat = 0.05`** (konvensjon, låst her): en `KONSTANT`-verdikt regnes
  som statistisk lesbar bare når `P_fa,a ≤ α_stat` i armens målte celle, og
  kontrollen bare når `P_fa,ctrl ≤ α_stat`.
  (Forankring: den låste tabellen C ga 2.4–3.1 % falsk alarm per arm ved
  designets tiltenkte `ε`; 5 % er et deklarert tak over det.)
  **Hva tallene er og ikke er:** `P_fa,a` er modellbetinget — verdien i den
  valgte cellen `(ε_tab, p_tab)` for den nominelle, uavhengige støymodellen —
  og en kalibrering for kontrollens to-arm-hendelse, ikke en
  fordelingsoverlevelse utenfor cellen. For `P_fa,ctrl` oppgis **begge** de
  valgte parene `(ε_tab, p_tab)` for centred edge og centred face sammen med
  tallene. Den korrelerte feilmodellen er akse 3s oppgave. Ved `n = 20 000`
  har et estimat nær 0.05 en binomial standardfeil på `√(0.05·0.95/20 000) ≈
  0.0015` (±0.003 ved 2σ); beslutningen tas på råestimatet, og CI-en rapporteres
  ved siden av.
- **Følsomhetssjekk for dommerregelens gitter (K0):** evaluer `regel_full` med
  `P_GRID` byttet fra `np.linspace(0.005, 6.0, 241)` til
  `np.linspace(0.005, 6.0, 961)` (samme endepunkter, samme gyldne snitt) på de
  frosne `f`-verdiene og `ε` for de fire armene. Rapporter om en arm bytter
  verdiktkategori. Dette er en numerisk robusthetssjekk av regelen, ikke en ny
  dom: den låste verdikten (241 punkter) står som låst.

**Forutsigelse.** *Hvis regelen er kalibrert i det målte området:* `P_fa,a ≤ 0.05`
for hver arm som har `KONSTANT` i fase 1.2, `P_fa,ctrl ≤ 0.05`, og `K0` endrer
ingen armkategori; `P_fa` vokser med `ε` omtrent som den låste tabell C antydet
for `ε ≤ 1e−2`. *Hvis ikke:* `P_fa,a > 0.05` for minst én `KONSTANT`-arm, eller
`P_fa,ctrl > 0.05`, eller `K0` endrer kategorien for minst én arm.

**Stoppregel.** MC-en kjøres nøyaktig én gang på grid-et, `n`, frøet og
konvensjonene over. Tidsbruk måles på én celle først og rapporteres; `n` eller
grid-et reduseres ikke etter at tallene er sett. Ingen nye gitternoder.

**Kriterium.** `BESTÅTT` hvis `P_fa,a ≤ 0.05` for hver arm som har `KONSTANT` i
fase 1.2, `P_fa,ctrl ≤ 0.05`, og `K0` ikke endrer verdiktkategorien for **noen**
arm. `IKKE BESTÅTT` hvis `P_fa,a > 0.05` for minst én slik arm, eller
`P_fa,ctrl > 0.05`, eller `K0` endrer kategorien for minst én arm. `UAVKLART`
hvis cellen ikke er dekket av grid-et.
- **R7-gyldighet:** en celle merket `UAVKLART` av R7 (mer enn 5 % forkastede
  trekk) kan ikke levere en beslutningsrate — verken direkte (`P_fa,a`) eller
  gjennom `P_fa,ctrl`. Et annet gyldig brudd (f.eks. K0-kategoriendring, eller
  `P_fa,a > 0.05` i en R7-gyldig celle) kan fortsatt gi `IKKE BESTÅTT`; ellers er
  aksen `UAVKLART`.

### 3.6 Akse 6 — uavhengig kontroll av det matematiske premisset

**Spørsmål.** Holder premisset som den låste §4.1-begrunnelsen for Q1 bygger på:
«kule, sfærisk rand og sfærisk kilde gir `∇μ ∥ ∇Φ` i kontinuum» — og følger
Q1-forventningen («centred, begge operatorer: ikke `KONSTANT`») av det?

**Kilden, ordrett (SOURCE-STATED, låst `fase12/PREREG_fase12.md`).**
- §4.2 Q1: «Centred, begge operatorer: ikke `KONSTANT`. Begrunnelse: kule,
  sfærisk rand og sfærisk kilde gir `∇μ ∥ ∇Φ` i kontinuum.»
- §4.1: H_mek/H_disk-tabellen sier at både H_mek og H_disk forutsier `c = 0` i
  centred-armene, og at en `KONSTANT` der betyr at «instrumentet eller premisset
  er galt».
- Fase 1.1 (`fase11/PREREG_fase11.md` §3, P3a): «ved sfærisk symmetri er
  `∇μ ∥ ∇Φ`, så `∇×(μ∇Φ) = ∇μ × ∇Φ = 0` i kontinuum. Resten er da ren
  diskretisering (gitteranisotropi + trunkert rand) og skal gå mot null.»

**Dette er I3s oppgave (`t_e5b4ef41`) — uavhengig av I2-koden og uten å lese
H_mek/EFC/Q2.** I3 skal levere en eksplisitt premissliste og én av tre dommer:
premisset holder / premisset holder ikke / uavklart. Diagnosen stiller disse fire
delkontrollene (K1–K4) som premisslisten skal svare på:

- **K1 (kontinuum).** For en sfærisk symmetrisk kilde `ρ(r)` og den kontinuerlige
  operatoren `∇·(μ(|∇Φ|/a0) ∇Φ) = 4πG ρ` med sfærisk rand: fører sfærisk symmetri
  til `∇μ ∥ ∇Φ` og dermed `∇×(μ∇Φ) = 0`? (Ren analyse; hva er antakelsene om
  regularitet og monotonitet i `Φ(r)`?)
- **K2 (konsistens for kjernene).** De to låste diskretiseringene — edge-kjernen
  `w_ij = μ(|φ_i − φ_j|/(a0 h))` per kant og face-kjernen `w_ij = μ(|0,5(grad_i +
  grad_j)|/a0)` med sentrert gradient — konvergerer de, anvendt på et glatt
  radialfelt, mot den samme kontinuerlige operatoren som K1 gjelder? Hvis en
  kjerne har en annen kontinuumsgrense (f.eks. fordi `μ` evalueres på den
  retningsavhengige differansen i stedet for `|∇Φ|`), gjelder ikke K1-premisset
  for den kjernen uten en egen begrunnelse.
- **K3 (diskret symmetri).** Gitteret (kubisk, `O_h`) bryter `SO(3)`; finnes det
  en «diskret kulesymmetri» som gjør at den diskrete fluksen `j` har `∇μ ∥ ∇Φ`
  eksakt, eller krever overføringen fra K1 til Q1-forventningen et ekstra
  konvergens-/konsistensargument som ikke står i den låste teksten? Skriv i så
  fall eksplisitt hvilket.
- **K4 (inferensen).** Følger «Q1: centred, begge operatorer: ikke `KONSTANT`»
  av det låste premisset for **begge** operatorer, eller bare for den ene?

**Tillatt hjelpemiddel for I3 (forhåndsregistrert).** Ren analyse og eksakt
algebra. Som numerisk kontroll av K2 er det tillatt å evaluere de låste kjernene
på det **frosne testfeltet** `φ_t(r) = −1/(r² + 1)` (radialt, glatt; G = M = 1)
ved N ∈ {21, 31, 41}: over alle interiøre punkter med `r < 7` (randen er R = 9;
en ren operator-evaluering bruker ingen kilde) sammenlignes
`L_h φ_t := −Σ_e w_e (φ_i − φ_j)/h²` med fortegn slik at den tilnærmer
divergensen, mot den kontinuerlige operatoren for det samme feltet:
`L_cont φ_t = Σ_n ∂_n(μ(|∂_n φ_t|/a0) ∂_n φ_t)` for edge-kjernen og
`L_cont φ_t = ∇·(μ(|∇φ_t|/a0) ∇φ_t)` for face-kjernen, med `a0 = 2.0` og samme
gulv `MU_FLOOR = 1e−6` som i de låste kjernene (`w_e = max(μ(...), MU_FLOOR)`).
Rapportér den maksimale relative feilen
`E(N) = max |L_h φ_t − L_cont φ_t| / max|L_cont φ_t|` over de punktene og
forholdene `E(31)/E(41)`. Dette er en **konsistenssjekk**, ikke et
konvergensbevis. Ingen løser, ingen pool, ingen nye grid. Alt annet krever nytt
ord.

**Observabler.** Premisslisten (hver linje: påstand, hjemmel med `fil:linje` og
sha256, status); for hvert K1–K4 en dom `holder` / `holder ikke` / `uavklart`;
hvis testfeltet brukes: `E(N)` for begge kjerner; eventuelt moteksempel med
eksplisitt regnestykke eller liten-lattice-konfigurasjon som kan reproduseres
uten løseren.

**Krav til notatet: tre nivåer holdt fra hverandre.** Premisslisten og dommen
skal skille (i) den **asymptotiske** påstanden (K1/K2: hva kontinuumsgrensen
gir), (ii) overføringen til den **diskrete** euklidske koeksakte projeksjonen
(K3), og (iii) hva som følger for den **endelige fem-punkts
`KONSTANT`-klassifikatoren** i låst §3.3. Et bevis for asymptotisk `f → 0` er
ikke et bevis for at den endelige klassifikatoren aldri kan returnere `KONSTANT`
på et endelig gitter. Notatet skal si hvilket av de tre nivåene dommen dekker,
og hvor den eventuelt stopper.

**Forutsigelse (symmetrisk).** *Hvis premisset holder:* K1–K4 kan føres uten nye
antakelser, og Q1-forventningen følger for begge operatorer. *Hvis ikke:*
minst én av K2–K4 feiler, eller en nødvendig mellomantakelse står ubeskrevet
(«holder ikke» eller «uavklart» med navngitt mellomledd).

**Stoppregel.** Ingen kjøringer utover den forhåndsregistrerte evalueringen i
N ∈ {21,31,41}. Ingen nye hypoteser; ingen konklusjon om H_mek eller EFC.

**Kriterium.** Diagnoseaksen får:

- `BESTÅTT` hvis I3-dommen er «premisset holder», K1–K4 er besvart med bevis, og
  notatet skiller de tre nivåene (asymptotisk / diskret projeksjon / endelig
  klassifikator).
- `IKKE BESTÅTT` hvis I3-dom = «premisset holder ikke» (minst én av K1–K4 er
  motbevist med eksplisitt moteksempel eller nøyaktig resonnement).
- `UAVKLART` hvis I3-dom = «uavklart» eller premisslisten ikke svarer på alle
  fire.

Det er ikke nok at K1 holder isolert; K2–K4 må også svare for at Q1-forventningen
er forankret i premisset. Premissbrudd er et **instrument-/premissfunn**, aldri
hypoteseevidens (I3s ramme).

---

## 4. Samlet diagnoseverdikt og lesning av Q1/Q2 (fastlagt før data)

### 4.1 Aggregering

| Aksestatus | Betydning |
|---|---|
| `BESTÅTT` | den forhåndsregistrerte robusthetstesten for aksen passerte: funnet overlevde inngrepet (eller terskelen for aksen ble ikke brutt) |
| `IKKE BESTÅTT` | funnet er ikke robust mot inngrepet: den forhåndsregistrerte terskelen er brutt, og funnet kan ikke leses som et gyldig instrumentresultat. Dette identifiserer **ikke** en årsak — det måler at funnet ikke tåler den forhåndsregistrerte endringen |
| `UAVKLART` | aksen kunne ikke lukkes (mangler Nivå B/C eller bærende rad) |

**Instrumentverdikt (deterministisk):**

- `I` — **ugyldig/utilstrekkelig måleinstrument** — hvis **minst én** akse er
  `IKKE BESTÅTT`.
- `GYLDIG` — hvis **alle seks** akser er `BESTÅTT`.
- `U` — **utilstrekkelig** — ellers (ingen `IKKE BESTÅTT`, minst én `UAVKLART`).

Ingen annen utgang finnes. Et `GYLDIG` gir ikke `E+` eller `E−`; et `I` gir ikke
`E−`. Preferanse: **`I` har forrang over `U`** — én `IKKE BESTÅTT` avgjør samlet
verdikt selv om andre akser er `UAVKLART`.

**Hva aksene ikke gjør:** ingen akse identifiserer en mekanisme eller årsak.
`IKKE BESTÅTT` betyr «funnet består ikke denne forhåndsregistrerte testen»;
`BESTÅTT` betyr «funnet bestod testen», ikke at defekten er utelukket utover det
som faktisk ble målt.

### 4.2 Hvilke diagnoseutfall gjør instrumentet ugyldig, og hvilke styrker Q1-falsifikasjonen

Q1-falsifikasjonen = funnet i RAPPORT_fase12 §0/§1: centred edge er `KONSTANT`
(`ĉ = 0.004133`, `ĉ − 2σ_c = 0.00328`, χ² = 0.101, fem punkters tilpasning), og
Q1 er dermed «falsifisert» på den ene arma mens centred face er «ikke testet»
(`2σ_c/f = 2.928 ≥ 0.25`).

**Hva en aksestatus betyr her.** `IKKE BESTÅTT` på en akse sier at funnet ikke
tåler den forhåndsregistrerte testen (inngrepet eller sjekken) og derfor ikke kan
leses som et gyldig instrumentresultat; det sier **ikke** at mekanismen er bevist
som årsak. `BESTÅTT` sier at funnet overlevde testen, ikke at defekten er
utelukket utenfor det som ble målt.

**Gjør instrumentet ugyldig (`I`) og gjør Q1-falsifikasjonen til en instrumentfeil
— utfall fastlagt her, før data:**

| # | Utfall | Aksestatus |
|---|---|---|
| A1 | S1-stigen (jevnere rand) gir en annen verdikt enn `KONSTANT` for centred edge | 1 `IKKE BESTÅTT` |
| A2 | B0-stigen (binær kilde) gir en annen verdikt enn `KONSTANT` for centred edge | 2 `IKKE BESTÅTT` |
| A3 | §3.3-kriteriet gir `IKKE BESTÅTT` | 3 `IKKE BESTÅTT` |
| A4 | `ε_R(N_fin) > 1e−2` eller `ε_R(N_fin) > ε_R(31)` for minst én arm | 4 `IKKE BESTÅTT` |
| A5 | §3.5-kriteriet gir `IKKE BESTÅTT` | 5 `IKKE BESTÅTT` |
| A6 | premisset holder ikke (I3: K1–K4, minst én feiler) | 6 `IKKE BESTÅTT` |
| A7 | premisset er `uavklart` (I3) | 6 `UAVKLART` (bidrar til samlet `U`; en annen `IKKE BESTÅTT` har forrang, §4.1) |

**Står Q1-falsifikasjonen, og blir den styrket (`GYLDIG`), når:**

| # | Utfall | Aksestatus |
|---|---|---|
| B1 | S1-stigen gir fortsatt `KONSTANT` for centred edge | 1 `BESTÅTT` |
| B2 | B0-stigen gir fortsatt `KONSTANT` for centred edge | 2 `BESTÅTT` |
| B3 | §3.3-kriteriet gir `BESTÅTT` | 3 `BESTÅTT` |
| B4 | `ε_R(N_fin) ≤ 1e−2` og `ε_R(N_fin) ≤ ε_R(31)` for alle fire armer | 4 `BESTÅTT` |
| B5 | §3.5-kriteriet gir `BESTÅTT` | 5 `BESTÅTT` |
| B6 | premisset holder (I3: K1–K4 besvart med bevis, tre nivåer skilt) | 6 `BESTÅTT` |

`GYLDIG` **styrker** Q1-falsifikasjonen bare i denne presise forstand: den viser
at den forhåndsregistrerte listen av instrumentforklaringer (A1–A6) ble testet
uten at noen terskel ble brutt. Den oppgraderer ikke funningen til noe om EFC,
H_mek eller kontinuumsgrensen; den holder seg til kandidatrepresentasjonen.

**Er noe aksestatus `UAVKLART` uten at noen er `IKKE BESTÅTT`:** samlet `U` —
verken styrket eller omklassifisert; gapet står som funn om diagnostikken selv
(f.eks. «Nivå B ikke autorisert»).

### 4.3 Lesningen av Q1 og Q2 i hvert samlet utfall

| Samlet instrumentverdikt | Lesning av Q1-falsifikasjonen (centred edge `KONSTANT`) | Lesning av Q2 |
|---|---|---|
| `I` — ugyldig/utilstrekkelig måleinstrument | **Omklassifisert til instrumentfeil/premissfeil.** Den er ikke evidens mot Q1s forventning og ikke evidens for noe; «kontrollen feilet» er ikke et funn om hypotesene. Q1 står da som ikke avgjort (verken falsifisert eller bekreftet). | Q2 leses ikke — i **noe** utfall. Låst §4.1 gjelder uendret. |
| `GYLDIG` — alle seks akser bestått | Falsifikasjonen står som den låste regelen ga den (med margin-caveatet i §1.3 punkt 1), nå med de forhåndsregistrerte instrumentforklaringene A1–A6 testet, uten at noen terskel ble brutt. Fortsatt et utsagn om kandidatrepresentasjonen, ikke om EFC. | Q2 leses ikke. |
| `U` — utilstrekkelig | Verken styrket eller omklassifisert. Rapportér hvilke akser som mangler og hva som kreves for å lukke dem. | Q2 leses ikke. |

**Q2 i noe utfall:** Q2 (dipole) er ikke lest som funn i fase 1.2 fordi kontrollen
feilet (§4.1). Diagnosen endrer ikke det: den leser ikke Q2, og ingen diagnoseutfall
kan gjøre Q2 til et funn. Utfallet «instrumentet er ugyldig» opphever heller ikke
§4.1-konsekvensen.

### 4.4 Hva diagnosen aldri kan si

- Aldri `E+` eller `E−` om H_mek, H_disk eller EFC.
- Aldri at `f` «går mot null»; `NULL-FORENLIG` er en grense, ikke en påstand om null.
- Aldri en ny verdi for Q1/Q2-dommen utover det §4.3 sier; den låste verdikten
  står som låst.
- Aldri en påstand om at instrumentet er gyldig utover det aksene dekker (f.eks.
  sier `GYLDIG` ikke at `c + C·h^p` er riktig modellform utover de aksene som er
  målt).

---

## 5. Kode, kjøringer og rekkefølge

### 5.1 Nivå A — lokalt, uten pool-ordering (I2 gjør dette etter låsing)

Alle rader under `reports/mcp01-tdl/instrumentdiagnose/out/` som
`RESULTAT_JSON`-linjer (samme form som `pool_fluks12.py`), med `prereg_sha256`,
`script_sha256`, `pins_ok` og `seconds` per rad.

| Rad | Antall | Estimat |
|---|---|---|
| Akse 1: S1 (kutt-kant) N = 21, 31 × 4 armer × {nominell, R−h/4, R+h/4, tol=1e−5} | 32 | N=21 ~2.5 s/rad, N=31 ~30 s/rad → ~9 min |
| Akse 1: S1b-kontroll (centred edge, N = 21, 31) | 2 | <1 min |
| Akse 2: B0 (binær kilde) N = 21, 31 × 4 armer × {nominell, R±h/4, tol=1e−5} | 32 | ~9 min |
| Akse 4: R-skanne `k = ±2` (N = 21, 31 × 4 armer) | 16 | ~5 min |
| Akse 3: korrelert MC (grid i §3.3) | — | CPU-minutter–timer, lokalt |
| Akse 5: styrke/falsk-alarm MC (grid i §3.5) | — | ~3× den låste `styrke_mc.py`-kjøringen; tid måles på én celle |
| Akse 5: K0 gitterfølsomhet (961 punkter) | — | sekunder |
| Akse 6: I3 notat (egen kort) | — | ren analyse |

`k = 0, ±1` i R-skannen og alle S0-verdier hentes fra de frosne radene
(`fase12/out/rader.jsonl`, `fase12/out/pool/*.json`) og kjøres ikke på nytt (R4).

Monte Carlo-kjøringene (akse 3 og 5) kjøres lokalt hvis målt tid på én celle
tilsier under ~30 min totalt (parallelt som i låst `styrke_mc.py`); ellers krever
de en pool-jobb (samme registrering som M1). Tidsbruken måles på én celle først
og rapporteres.

### 5.2 Nivå B — pool, **krever Mortens ord** (ny jobb i `regnepool/manifest.json`)

Den låste jobben `tdl12_fluks` kjører `pool_fluks12.py` med `PREREG_SHA256 =
db21ee71…` og `n ∈ [21, 61]`, `R = 9.0`; den kan ikke brukes til diagnosekoden.
Nivå B forutsetter derfor at Morten godtar (i) en ny jobbregistrering i
`regnepool/manifest.json` for det nye diagnoseskriptet og (ii) budsjettet:

| Rad | Antall | Estimat (fra fase 1.2s målte radtider) |
|---|---|---|
| Akse 1: S1-stige N = 41, 51, 61 × 4 armer | 12 | N41 ~150 s, N51 ~600 s, N61 ~2500 s per rad → ~1–2 t vegg på fire noder |
| Akse 2: B0-stige N = 41, 51, 61 × 4 armer | 12 | samme |
| Akse 4: `ε_R`-prober N = 41, 51 × 2 (R±h/4) × 4 armer | 16 | N41 ~150 s/rad, N51 ~600 s/rad → ~100 min CPU; ~25 min vegg på fire noder |

Nivå B bestilles bare med Mortens ord, og i det omfanget han godtar (alt, deler
eller ingenting). Uten Nivå B er aksene 1, 2 og 4 `UAVKLART` (R3). Tidligere
radtider (RAPPORT_fase12 §7): kule N=41 103–222 s, N=51 429–846 s, N=61
1708–3333 s (fire noder i poolen).

**Delvis Nivå B — hvilke armer som kreves, og hva som ikke er tillatt.**
- **Akse 1 og 2:** aksen dømmes av **centred edge**-armen (funnet den gjelder).
  Kravet for å dømme aksen på verdikt-nivå er at **centred edge** har alle fem
  punktene N = 21…61 med `converged = True` og `ε`-radene (`tol=1e−5` og
  `R ± h/4`) til stede. Mangler en av disse radene (ikke bestilt, tidsavbrudd,
  ikke konvergert), er aksen `UAVKLART` (ikke et klassifikatorutfall). Radene for
  de andre tre armene rapporteres i det omfanget de finnes; mangler de, står det
  i rapporten uten å endre aksens verdikt.
- **Akse 4:** krever begge `R ± h/4`-probene ved `N_fin` for **alle fire armer**
  (jf. §3.4: `N_fin = 51` hvis komplett, ellers 41 hvis komplett, ellers
  `UAVKLART`).
- **`RESERVE` er utelatt, `DROPP-21` er med:** den låste `RESERVE`-regelen (fire
  punkter, N = 21–51) brukes **ikke** — en akse får ikke verdikt fra en
  firepunktsstige som mangler N = 61. Den låste `DROPP-21`-grenen ligger derimot
  inne i den låste `regel_full` og forutsetter at alle fem punktene er levert;
  den kjøres uendret som en del av regelen.

**Null nominell (`f = 0`) — forhåndsregistrert regel.** En rad kan være konvergert
og likevel gi `f_0(N,arm) = 0` (null er tillatt av den pinnede observabelen,
`lib_tdl.py:342` — `coexact_fraction = 1.0 − grad_fraction`, uten klipping), og
en hvilken som helst `f_i` i en stige kan være 0. Da er
relative størrelser udefinerte: `f/f(9)`, `ε_R`, `b_målt/f_0(61)`, klassifikatorens
vekter `1/(ε f_i)²` og normaliseringen i `regel_full` (`styrke_mc.py:68–70`).
`regel_full` endres **ikke**. Regelen:
- En slik rad rapporteres som den er, merket `NULL` (observasjonspunkt), og er
  ikke et klassifikatorutfall.
- En akse blir `UAVKLART` **bare når nullen gjør et nødvendig beslutningsgrunnlag
  for aksen udefinert**: for aksene 1–2 er det verdiene for den avgjørende armen
  (centred edge, jf. §5.2); for akse 4 begge prober ved `N_fin`; for akse 3
  `b_målt` og den nødvendige cellen for en `K_set`-arm. En null i en rapport-only
  rad (f.eks. en dipole-arm som ikke avgjør aksene 1–2) endrer ikke en gyldig
  passering. En null i en teller der nevneren ikke er null (f.eks. en probe
  `f(R) − f(9) = 0` med `f(9) > 0`) gir verdien 0, som er definert, ikke et
  udefinert forhold; raden kan brukes.
- Unntaket er §4.1: en annen gyldig betingelse i aksens eget kriterium kan gi
  `IKKE BESTÅTT` (gyldig brudd har forrang over `UAVKLART`).
- Raden erstattes ikke og kjøres ikke på nytt for å unngå `f = 0`.

### 5.3 Nivå C — høyere oppløsning (N > 61) eller N = 61-prober: **krever Mortens ord**

- `n` i `tdl12_fluks` er låst til `int 21–61`; N = 71, 81 er ikke en gyldig
  parameterverdi og krever en ny jobbdefinisjon, lengre tidsavbrudd og budsjett.
  N = 61 tok 1.7–3.3 ks per rad; N = 81 har 2.34× så mange noder (og løserens
  kostnad vokser raskere enn lineært), så Nivå C er usikkert innenfor dagens
  4-timers tak.
- Hvis Morten autoriserer Nivå C, er den forhåndsregistrerte stigen
  **N ∈ {71, 81}** med samme instrument (S0, volumvektede kilde, R = 9.0),
  samme observabel og `ε_R`-prober ved N = 71 og 81 (om mulig). Ingen andre N.
- N = 61-prober for `ε_R` (8 rader à ~1 t) regnes som Nivå C, ikke Nivå B.
- Nivå C er ikke en forutsetning for å lukke noen akse og inngår ikke i `N_fin`
  (sjekkpunktet i §3.4 bruker Nivå B: N = 51 hvis komplett for alle fire armer,
  ellers N = 41 hvis komplett; Nivå C-rader rapporteres separat).

### 5.4 Kodekrav (for I2, før første rad)

- Alle nye skript ligger under `reports/mcp01-tdl/instrumentdiagnose/`; ingenting
  i frosne filer endres.
- Hvert skript leser og verifiserer denne filas sha256 (fra
  `INSTRUMENTDIAGNOSE-PREREG.sha256`) og pinnene i §7 — både kode-pinnene og
  inndata-pinnene (radér-fila og pool-manifestet); avviker en hash, avslutter
  skriptet (`exit ≠ 0`) uten å skrive rad.
- Analysen importerer `regel_full` fra `fase12/styrke_mc.py` uendret (som låst
  §6), og `ε` regnes med samme formel som låst §3.2.
- **Uavhengig review-port:** hvert diagnoseskript og analyseskriptet skal ha en
  uavhengig review `PASS` (en reviewer som ikke skrev det, som leser det mot
  denne fila) før første kjøring. Reviewer og verdikt står i rapporten.
- Hver rad bærer `prereg_sha256`, `script_sha256` og `pins_ok`; konvensjons-
  sjekkene i §3.1/§3.2 kjøres som assertions i skriptet og resultatene skrives i
  raden.
- All output hashes i `instrumentdiagnose/SHA256SUMS`.

### 5.5 Rekkefølge for I2

1. Lås er bekreftet (denne filas sha256 i `.sha256`-fila, committet).
2. Skriv koden, få uavhengig review PASS (§5.4).
3. Nivå A: akse 1, akse 2, akse 4 (lokale rader), deretter akse 3 og 5 (MC),
   K0.
4. Rapporter per akse (rekkefølge §8). Ber om Mortens ord til Nivå B i det
   omfanget §5.2 lister (med Nivå A-tallene).
5. Hvis Nivå B er autorisert: kjør de forhåndsregistrerte radene, døm på
   verdikt-nivå.
6. I3 (akse 6) leverer sitt notat uavhengig; diagnosen fører dommen inn.
7. Samlet instrumentverdikt og lesning av Q1/Q2 etter §4.

---

## 6. Valg som krever Mortens ord

Disse valgene kan I2 **ikke** ta selv; de står som forhåndsregistrerte forslag
(uendret av hva Nivå A måler), og Morten avgjør omfang:

| # | Valg | Hva som kreves |
|---|---|---|
| M1 | **Nivå B: ny pool-jobb** for diagnosekoden (`regnepool/manifest.json`-oppføring; `tdl12_fluks` er låst til `pool_fluks12.py` og gjenskjennbare hasher) | ja/nei + budsjett (radtall i §5.2) |
| M2 | **Omfang av Nivå B**: full stige for S1 (12 rader), for B0 (12 rader), eller begge | delvis/alt/ingenting |
| M3 | **`ε_R`-prober N = 41, 51** (16 rader) for akse 4 | ja/nei |
| M4 | **Nivå C: N > 61** (ny jobbdefinisjon, tidsavbrudd, budsjett) og N = 61-prober for `ε_R` | ja/nei |
| M5 | **Eventuell endring av det låste instrumentet** (R = 9.0, kilderadius 2.0, M = 50, a0 = 2.0, boks 20, løserparametre). Diagnosen foreslår ingen slike endringer; en endring ville være en ny forhåndsregistrering | ja/nei |
| M6 | **Endelig omlesning av Q1/Q2** etter at diagnosen forelå. §4.3 er et forslag til lesning, ikke et vedtak: Morten avgjør hva som står på kort og i eventuell fase 1.3 | eierord |

Ikke til Morten (dette kortets eget mandat): selve låsingen av denne fila etter
uavhengig review PASS, og at I2/I3 frigis når låsen er registrert på kortet.

---

## 7. Pinner

Hashes regnet på main `dfa298ba072eca810bee1929805f9f4aeeb8d570` (samme innhold
som 4f4742e7 for disse stiene). Hvert diagnoseskript skal verifisere dem.

| Sti | sha256 |
|---|---|
| `reports/mcp01-tdl/RAPPORT_fase12.md` | `821117de0cf37518d375200f7571fa7e9aefefdc9c80110ecc962b666367140e` |
| `reports/mcp01-tdl/fase12/PREREG_fase12.md` | `db21ee71f8342b39bcfaf78faf9ee53cd73e4bcde55e491a43b17d888f128578` |
| `reports/mcp01-tdl/fase12/PREREG_fase12.sha256` | `48ebe929f2ca6c123423cbf02017ef1f0c1b2db4ed6bdf7f70b6ef6194e24cb8` |
| `reports/mcp01-tdl/fase12/styrke_mc.py` | `431312947a1a345d466c7b6ee08a010e055307126cd85470d871808b75b65f59` |
| `reports/mcp01-tdl/fase12/styrke_mc.json` | `9c88185353b029c4e10c390be5866792be41c3fdf0d94f478958f1cd4e288dfe` |
| `reports/mcp01-tdl/fase12/styrke.py` | `0e9d182040692a5c303ce501cedf2640b056f5aebefb2186086c485f0df6777c` |
| `reports/mcp01-tdl/fase12/analyse_fase12.py` | `221f3fae747591274976aa5f880cdb2001fdb52f8485fc4d321d345df290a44c` |
| `reports/mcp01-tdl/pool_fluks12.py` | `acb46b04e921cefcdc8a6b8f5c8192314283383172405c0b40dc3b411218bb26` |
| `reports/mcp01-tdl/fase11/lib_flux.py` | `d0f47d4ec70b25766d22bb780e479987c7fd387af2e26f521265248338a73914` |
| `reports/mcp01-tdl/fase11/lib_tdl.py` | `58e4614e2b5f35755560f3688daeb11a98b13a171e95700e5451ac4a391ef892` |
| `reports/mcp01-tdl/fase11/lib_chain.py` | `f517de54715c8c98bb5532d068c5f25d9d972d510e9769416505578e5a941390` |
| `pipelines/efc/native_v2_graph/reconciliation/harness/controlled_matrix.py` | `79b44572d56f47247d1d286dfbef78664f318ced82664bc1ea539c2713ca07a4` |
| `pipelines/efc/native_v2_graph/kernel/aqual.py` | `a68997ce25d76e008d91cd9552f8bccb271b4bab28d90f09e2fa311bb83c0444` |
| `reports/mcp01-tdl/fase11/PREREG_fase11.md` | `5432d82d603bc42b38a17f44e7718b052fa83a7b8c3fae9bd1859e26b4f2265f` |
| `reports/mcp01-tdl/fase12/out/rader.jsonl` | `f3c898d32f73879e5c3a61cdd7e84a7a83dc5d11b36fc42df66d124750a1412d` |

**Inndata (frosne rader) — to pinner til.** I tillegg til tabellen over pinnes
radene diagnosen leser: `fase12/out/rader.jsonl` (raden over) og en
**manifest-hash for de 16 `fase12/out/pool/*.json`**: sha256 av teksten som
består av linjene `«<sha256>  <basename>\n»` for de 16 filene sortert etter
basename, er `31813ee71b4bf2f8bba9fe6268d3a8632a2014c594c093dd187ae671397b6acc`.
Disse to pinnene dekker S0-verdiene og `R ± h/4`-probene ved N = 21, 31 som
diagnosen sammenligner mot (R4); skriptene verifiserer dem sammen med
kode-pinnene over.

Egne filer (denne forhåndsregistreringen): `INSTRUMENTDIAGNOSE-PREREG.md`,
`INSTRUMENTDIAGNOSE-PREREG.sha256`.

---

## 8. Rapporteringsrekkefølge for I2, og exit-check

1. Aksetabell: for hver av de seks aksene — status (`BESTÅTT` / `IKKE BESTÅTT` /
   `UAVKLART`), tallet som avgjør den, og kilden (rad-id / fil:linje).
2. Konvensjonssjekkene (§3.1/§3.2), med tallet.
3. Observabelltabellene per akse (S1/S1b, B0, R-skanne, MC-tabeller,
   `b*`/`b_målt`, `P_fa`, K0).
4. Samlet instrumentverdikt (§4.1) og lesningen av Q1/Q2 etter §4.3.
5. Hvert `IKKE BESTÅTT` og hvert `UAVKLART` som egen rad, aldri som «delvis».
6. Hva som ikke ble gjort (Nivå B/C uten Mortens ord), og hva som ville lukket det.
7. Avvik fra denne fila, med hvilken regel som ikke dekket situasjonen.

Exit-check (I1, før låsing):

- [ ] Fila er låst med sha256 i `INSTRUMENTDIAGNOSE-PREREG.sha256` før første
      diagnosekjøring (lokal eller pool).
- [ ] Uavhengig review har gitt `PASS` på denne fila (reviewer, modell/kanal og
      verdikt står på kortet).
- [ ] Hver akse har spørsmål, observabel, forutsigelse, stoppregel og kriterium
      (BESTÅTT / IKKE BESTÅTT / UAVKLART).
- [ ] §4 sier, for hvert samlet utfall, hva det betyr for Q1/Q2, med `I` aldri
      forvekslet med `E+`/`E−`.
- [ ] §6 lister valgene som krever Mortens ord.
- [ ] Ingen frosne filer er rørt; alt nytt er tillegg.
- [ ] Ingen kjøring, ingen pool-bestilling og ingen nye rader er gjort i denne
      runden.
- [ ] Tallene i §§1.1–1.3 er hentet fra `RAPPORT_fase12.md` uten endring (med
      unntaket i §1: volumserien i §1.3 punkt 6 er fra `PREREG_fase12.md` §3.1),
      og pinnene i §7 er kontrollert med `sha256sum` mot main. §1.4 er
      instrumentbeskrivelsen fra de pinnede kildefilene.
