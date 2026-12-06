# MCP-05 pilot · B1b: kovariant materievariasjon og aktiv FLRW

**Dato:** 2026-12-06 · **Kort:** `t_13cb395f` · **Issue:** supertedai/EFC#719
**Pinnet kilde:** `docs/papers/efc/efc-weak-lensing-phenomenology/docs/efc_weak_lensing_paper.tex:73–100`,
EFC @ `bbe78fc0`. Korrigerte feltligninger (5′),(6′) jf. `MCP05-BIANCHI-rev3-20261206.md`.
**Ingen** nye EFC-premisser, ingen A3-vedtak, ingen endring av frosset/DOI/sealed/main.
Støv er en **betinget testfixture**, ikke EFC-ontologi.

**Reproduksjon:** `b1b_pilot_test.py` (sympy + numpy/scipy), 20 assertions, `0 FAIL`.
Logg: `b1b_pilot_test.log`. Kjøres med en vilkårlig venv som har sympy/numpy/scipy;
testen ble kjørt på sympy 1.14.0 / numpy 2.5.5 / scipy 1.18.1 (Python 3.12).

---

## 0 · Dom — fem punkter, hver med en kjørt test

| # | Påstand | Status | Test |
|---|---|---|---|
| 1 | Det finnes en **standard kovariant støvhandling** som duger som fixture, og `δρ_m/δg^{μν} = ½ρ_m(g_{μν}+u_μu_ν)` | **utledet** | A6, A7 |
| 2 | Det **trykte** `T^{(S,J)}` er ikke den metriske variasjonen av den trykte handlingen (κ_J- og γ-sektorene) | **utledet — avvik kvantifisert** | A2, A4, A5 |
| 3 | `ρ_tot` fra to uavhengige ruter er **identisk**, og `λΓ`-leddene faller **ut** av Friedmann | **utledet, to ruter enige** | B3, B4 |
| 4 | **Opus' Q-utveksling i `MCP05-STROMKOBLING-Q §7` følger IKKE — den må tilbakekalles** | **utledet + målt** | C1, C2 |
| 5 | Den aktive FLRW-grenen **lukker seg ikke** for `Σ ≠ 0`: Hamilton-skranken propagerer ikke | **målt** | D1–D4 |

Punkt 4 er pilotens hovedspørsmål, og svaret er negativt med en navngitt grunn.
Punkt 5 er en **konkret motsigelse med ligningsreferanse**, ikke en statusrapport.

---

## 1 · Fixturen (betinget, ikke ontologi)

**Navngitt støvhandling:** 3-labels Lagrangian dust (irrotasjonell støv i
Lagrange-koordinater; samme objekt som i Buchert-backreaction-litteraturen og som
Brown–Kuchař-støvet uten tidsfeltet):

```
S_dust = -∫d⁴x √-g ρ_m ,     ρ_m = m √det( g^{μν} ∂_μψ^a ∂_νψ^b ),   a,b = 1,2,3
ψ^a = x^a   ⇒   ρ_m = m / a³
```

**Verifisert (A6, A7):**

```
T^m_μν = ρ_m u_μ u_ν                          (A6: eksakt)
δρ_m/δg^{μν} = ½ ρ_m (g_μν + u_μ u_ν)         (A7: eksakt)
```

Merknad: ½ρ_m(**g − uu**) er **feil** (A8). Det er formelen som står i
`MCP05-STROMKOBLING-Q §7`, og feilen forplanter seg til hele `T^{λΓ}` og
`ρ_EFC/p_EFC` der.

**Kontroll av at fixturen ikke er tom:** en enkelt skalar `L = -m√(-X)` er **ikke**
støv (`ρ = 0`, `p = -mn`); det er derfor labels trengs. Fixturen er valgt fordi den
gir de tre definerende egenskapene (T = ρuu, kontinuitet, geodesikk) uten nye
antakelser.

---

## 2 · Full `T_μν` fra den samlede handlingen

Handlingen som er pinnet (linje 73–84), med `J^μ` som feltvariabel (kontravariant —
det er den som står i `λ∇_μJ^μ` og i `J^μ = q u^μ`):

```
L = R/16πG − (κ_S/2)(∇S)² − V(S) − (κ_J/2)J_μJ^μ + γ∇_μS J^μ + λ(∇_μJ^μ − Σ) − ρ_m
```

`T_μν = g_μν L − 2∂L/∂g^{μν}` (1. orden om `η`). FLRW-projeksjon (`u^μ=(1,0,0,0)`,
`∇_μS=(Ṡ,0,0,0)`, `J^μ=(q,0,0,0)`):

| sektor | handlingen gir | artikkelen trykker | avvik |
|---|---|---|---|
| `S` | `ρ = ½κ_SṠ²+V` , `p = ½κ_SṠ²−V` | identisk | **0** (A1) |
| `J` | `ρ = −(3/2)κ_Jq²` , `p = +½κ_Jq²` | `ρ = +½κ_Jq²` , `p = +½κ_Jq²` | `Δρ = 2κ_Jq²` (A2) |
| `γ` | `ρ = −γqṠ` , `p = +γqṠ` | `ρ = −½γqṠ` , `p = −½γqṠ` | `Δρ = +½γqṠ` , `Δp = −(3/2)γqṠ` (A4,A5) |

**Konsekvens 1 — den trykte `J`-sektoren har feil `ρ`.** `p` stemmer, `ρ` ikke.
Handlingen gir `ρ_J = −3p_J` (w = −1/3; den ikke-propagende, constraints-håndhevede
vektoren). Artikkelen trykker `ρ_J = p_J` (w = +1). Forskjellen er 2κ_Jq² i `H²`.

**Konsekvens 2 — energipositivitet peker samme vei.** Med de påkrevde
`κ_J < 0` gir handlingen `ρ_J = −(3/2)κ_Jq² > 0` (positiv energi, w = −1/3).
Den trykte formelen gir `ρ_J = ½κ_Jq² < 0`. De to kan ikke begge være riktige,
og det er den handlingsavledede som er forenlig med `κ_J<0`. (Målt i numerikken:
seksjon 5.)

**Konsekvens 3 — den trykte γ-sektoren er feil i både fortegn og faktor.**
`T^×_μν = g_μν γ(∇S·J)` når `J^μ` er feltvariabel; den trykte symmetriserte formen
`γ[∇_(μS J_ν) − ½g_μν∇S·J]` er ikke variasjonen av `γ∇S·J` med noe konsistent valg
av fundamental variabel (med `J_μ` fundamental blir κ_J-sektoren feil i stedet).

> Klassifisering: **utledet, avvik kvantifisert**. Dette er ikke «jeg fikk en annen
> form» — differansene er eksakte algebraiske uttrykk som testen sjekker.

---

## 3 · Bakgrunnsligningene, og hva som faller ut

Redusert FLRW-virkning med lapse `N` beholdt (så Hamilton-skranken ikke går tapt i
reduksjonen), Euler–Lagrange i `(N, a, S, q, λ)`, med `Γ̄(a) ≡ Γ(ρ_m(a))`:

```
[N]      H² = (8πG/3)[ ρ_m + ½κ_SṠ² + V − (3/2)κ_Jq² − γṠq ]              (F)
[λ]      q̇ + 3Hq = Γ(ρ_m)                                                  (7)
[q]      λ̇ = γṠ + κ_J q                                                    (6′)
[S]      κ_S(S̈+3HṠ) + V′(S) + γΓ(ρ_m) = 0     ⇔  κ_S□S − V′ − γ∇·J = 0     (5′)
[a]      Raychaudhuri; se p nedenfor
```

**To uavhengige ruter er enige om `ρ` (B3):** kovariant `T_00` og `δ/δN` gir samme
uttrykk, eksakt. **`λΓ` og `λΓ′ρ_m` faller ut av Friedmann (B4)** — de kanselleres
mot `λ∇·J`-leddet via skranken (7). Det er en direkte konsekvens av at
`[λ]`-ligningen er `q̇+3Hq = Γ`, ikke en tilpasning.

### Hva det betyr for `ρ_EFC` i forrige dokument

`MCP05-STROMKOBLING-Q §7` trykker

```
ρ_EFC = (κ_S/2)Ṡ² + V − (κ_J/2)q² + λΓ + 2λΓ′ρ_m          (forrige)
p_EFC = (κ_S/2)Ṡ² − V − (κ_J/2)q² − λΓ − λΓ′ρ_m
```

Korrigert fra handlingen:

```
ρ     = ρ_m + ½κ_SṠ² + V − (3/2)κ_Jq² − γṠq               (ingen λ-ledd)
p_A   = ½κ_SṠ² − V + ½κ_Jq² + γṠq + λΓ′(ρ_m)ρ_m
p_B   = p_A − (λ̇q + λΓ) = p_A − (1/a³) d/dt(a³λq)         (se §4)
```

Tre separate feil i den forrige formelen: κ_J-koeffisienten, det manglende `γṠq`
i `ρ`, og `λΓ`/`λΓ′ρ_m`-leddene som ikke skal være der.

### Hva som faktisk avhenger av A3 (`Σ = Γ(ρ_m)`)

| Resultat | A3-avhengig? |
|---|---|
| Friedmann (F) | **nei** — `Γ` faller ut |
| `q`-ligningen (7) | **ja** — A3 fikser `∇·J` |
| `S`-ligningen (5′) | **ja** — `γΓ` er kilden |
| Bevaring av støv | **nei** — `ρ_m` er geometrisk |
| Effektivt trykk / `Ḣ` | **ja, men UDEFINERT** — se §4 |

Det er den siste raden som er problemet, og den er også stedet den påståtte
Q-utvekslingen skulle ha levd.

---

## 4 · Den påståtte Q-utvekslingen — svaret er nei

Kravet (`MCP05-STROMKOBLING-Q §7`, funn 2):

```
ρ̇_m + 3H(ρ_m + p_m) = −λ Γ′(ρ_m) ρ̇_m
```

**Med den navngitte støvfixturen er venstresiden identisk null:** `ρ_m = m/a³` er
bestemt av metrikken og labels, så `ρ̇_m + 3Hρ_m ≡ 0` (C1). Ligningen reduseres til

```
0 = −λ Γ′(ρ_m) ρ̇_m        ⇔        λ Γ′(ρ_m) = 0        ⇔        λ = 0   (C2)
```

`λ` er multiplikatoren; dens ligning er `λ̇ = γṠ + κ_Jq`, og initialverdien er fri.
Kravet ville altså **pålegge `λ ≡ 0` som en ekstra, uavledet skranke**. Det er ikke
en konsekvens av handlingen — det er en ny betingelse, og den er ikke oppfylt i en
generisk aktiv løsning (målt: `λ` driver fra 0 til −0,023 allerede ved `a = 3`).

**Og strukturen er feil, ikke bare fortegnene.** Siden `ρ_m` bare opptrer gjennom
`ρ_m + λΓ(ρ_m)` i materiesektoren, er den korrekte konsekvensen en **multiplikativ**
faktor på den konserverte strømmen (`∇_μ[(1+λΓ′)ρ_m u^μ] = 0`), ikke et **additivt**
kildeledd proporsjonalt med `λΓ′ρ̇_m`. De to har ikke samme form og kan ikke
avstemmes med et fortegnsvalg.

### Hva handlingen faktisk sier om utveksling

Ingen energiutveksling med støvet. Virkningen av `Σ = Γ(ρ_m)` ligger i
(i) at `∇·J` blir fiksert, og (ii) et `λ`-avhengig trykkbidrag — og dét bidraget er
**ikke entydig bestemt**:

```
p_B − p_A = −(λ̇q + λΓ̄) = −(1/a³) d/dt(a³λq)                     (B5, B6)
```

Forskjellen er en **totalderivert**, dvs. nøyaktig den vilkårligheten man får ved å
integrere `λ∇·J` delvis (`+λ∇·J  vs  −J·∇λ`). Den gir samme feltligninger, men
**ulik `T_μν`, og dermed ulik `Ḣ`**. Den trykte handlingen fikser ikke hvilken som
gjelder.

> **Klassifisering:** `ρ` er **utledet og verifisert to veier**. `p` er
> **betinget av en konvensjon som kilden ikke oppgir** — det er en defekt i
> formuleringen, ikke i utledningen, og den må navngis av eieren av B1b.

---

## 5 · Numerisk aktiv FLRW-løsning

Tilstand `(a, H, S, Ṡ, q, λ)`; `H` er **dynamisk** (Raychaudhuri), og
Hamilton-skranken `H² = ρ` pålegges **bare ved `t₀`** og **måles** deretter.
Det er hele poenget: en `H` løst fra Friedmann ville gjort restleddet til en
identitet og testet ingenting.

Enheter `8πG/3 = 1`, `ρ_c = 1`, `Γ(ρ) = Γ₀x^{3/2}/(1+x)`, `x = ρ/ρ_c`.
Parametre: `κ_S=1, κ_J=−1, γ=0.5, m_S=1, S₀=0.5, V₀=0.5, Γ₀=0.2, ρ_m(a=1)=0.3`,
`S(1)=0.6, Ṡ=0, q=0`.

| kjøring | `\|H²−ρ\|` maks | relativ |
|---|---|---|
| `Σ = 0` | **1,2·10⁻¹¹** | 2,4·10⁻¹¹ |
| `Σ = Γ(ρ_m)` (A3) | **8,1·10⁻⁵** | 1,4·10⁻⁴ |
| `Σ = konst` (ikke-A3) | **1,1·10⁻³** | 2,3·10⁻³ |

Forhold brudd/rent: **6,7·10⁶** (D4). Samme kode, samme toleranser — så det er
ikke solver-feil. Toleransesveip `rtol` 10⁻⁶…10⁻¹² gir identiske tall (endring
`< 10⁻¹⁰` i `S`, `q`, `λ`), så det er ikke numerisk støy.

**Tolkning.** Med `Σ = 0` propagerer skranken til maskinpresisjon: reduksjonen er
riktig. Med `Σ ≠ 0` gjør den **ikke** det, og bruddet er større for `Σ = konst` enn
for A3 — altså er det ikke A3s `ρ_m`-avhengighet som sådan som er problemet, men at
**`Σ ≠ 0` ikke kan absorberes** når støvet er geometrisk. Tre kandidater for
`λ`-sektorens trykk er prøvd (`0`, `λΓ′ρ_m`, `p_B`); **ingen** gir propagasjon.

**Dette er den konkrete motsigelsen:** den aktive grenen (`∇·J = Γ > 0`) er
overbestemt. Kombinasjonen *geometrisk støv* + *`Σ ≠ 0`* + *`λ`-sektorens
udefinerte `T_μν`* lukker ikke bakgrunnssystemet. Den ene tingen som kunne lukket
det — en reell energiutveksling med materien — er nettopp det §7 påstod, og den
påstanden er tilbakekalt i §4.

**Energipositivitet (målt):** `ρ_tot > 0` langs hele banen (`min ρ = 0,513`), og
`ρ_J = −(3/2)κ_Jq² > 0` for `κ_J = −1`. Med `κ_J = +1` blir `ρ_J < 0`. Altså:
`κ_J<0` er nødvendig for energipositivitet i J-sektoren — og det er den
handlingsavledede `T_μν` som gir det, ikke den trykte.

---

## 6 · Hva som er åpent (merket, ikke beregnet)

- **DOF og perturbasjoner:** ikke beregnet her. MCP-05 E2 har allerede vist at `J^μ`
  ikke propagerer i den isolerte sektoren (alle fire komponenter auxiliære, `J_μ` en
  ren gradient på skall). Om det holder **koblet til metrikken** er ikke avgjort, og
  en homogen analyse kan ikke avgjøre bracket-rang. **Åpent.**
- **`λ`-sektorens `T_μν`:** totalderivativ-udefinert (§4). Krever et vedtak fra
  eieren av B1b om hvilken form som gjelder, eller en formulering med randledd
  spesifisert. **Blokkert på eier, ikke på regnekraft.**
- **Om noen annen `p` lukker systemet:** tre kandidater prøvd, ingen virket. Det er
  ikke bevist at ingen finnes — men det er ikke en åpen dør man kan gå gjennom uten
  å navngi hvor `T_μν` skal komme fra.
- **`m_S² ≥ 0`, `κ_S > 0`:** brukt som forutsatt; ikke testet som egen påstand her
  (de er stabilitetsbetingelser på perturbasjonsnivå, som ikke er beregnet).

---

## 7 · Hva dette ikke er

- Ikke et vedtak om A3. A3 er brukt som en *betinget* gren og er ikke gjort kanonisk.
- Ikke et nytt fysisk premiss. Støvet er en fixture, ikke EFC-ontologi.
- Ikke en endring av frosset tekst, DOI, sealed predictions eller `main`.
- Ikke en påstand om at B1b er død. Påstanden er avgrenset: **den aktive grenen med
  geometrisk støv lukker seg ikke, og Q-utvekslingen i §7 følger ikke.**

---

## 8 · Leveranse

| fil | innhold |
|---|---|
| `b1b_pilot_test.py` | 20 assertions; `0 FAIL`; exit 0 |
| `b1b_pilot_test.log` | kjørt logg |
| `b1b_dust_flrw.py` | full symbolsk utledning (alle ligninger printet) |
| `b1b_flrw_numerikk2.py` | numerisk aktiv FLRW, toleransesveip |
| `b1b_flrw_numerikk.json` | maskinlesbare tall |

Kjøring: `<venv>/bin/python b1b_pilot_test.py` (sympy ≥1.13, numpy, scipy).
Ingen repo-tilstand kreves utover den pinnede `.tex`-linjen som er sitert i
toppen av testen.
