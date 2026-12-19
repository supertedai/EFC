# I3 — uavhengig kontroll av det matematiske premisset bak Q1-kontrollen

| | |
|---|---|
| Kort | `t_e5b4ef41` (I3). I1 = `t_4d3c3e13`, I2 = `t_50065875` |
| Forfatter | researcher (Opus-hatten) |
| Dato | 2026-12-19 |
| Mandat | Akse 6 i Mortens mandat 2026-12-19 (kortets body); uavhengig av I2-koden og uten å lese H_mek/Q2 |
| Bygger på | `reports/mcp01-tdl/instrumentdiagnose/INSTRUMENTDIAGNOSE-PREREG.md` @ sha256 `d3b70c4e…`; `fase12/PREREG_fase12.md` @ `db21ee71…`; `fase11/PREREG_fase11.md` @ `5432d82d…`; pinnede kodefiler i §9. Arbeidstre `wt/t_e5b4ef41` @ `ce8d5a36` (main `dfa298ba` + I1s 10 commits) |
| Dom | **premisset holder ikke** (K1 holder; K2 holder ikke for edge-kjernen; K3: ingen eksakt diskret kulesymmetri — overføringen mangler argument; K4: inferensen følger ikke) |
| Status | Notat for uavhengig review. Ikke merget. Ingen frosne filer rørt; alle tillegg under `reports/mcp01-tdl/instrumentdiagnose/` |

---

## 0. Dommen, og hva den ikke sier

Dommen gjelder **bare** det låste premisset som Q1-forventningen hviler på
(akse 6 i `INSTRUMENTDIAGNOSE-PREREG.md` §3.6). Den er et **instrument-/premissfunn**.

| Delkontroll | Dom | Én linje |
|---|---|---|
| **K1** kontinuum | **holder** | For den isotrope kontinuumsoperatoren `∇·(μ(|∇Φ|/a0)∇Φ) = 4πGρ` i en kule med `Φ = 0` på `r = R` og radial `ρ(r)`: streng monotonitet gir entydig svak løsning, rotasjonsinvarianse gir `Φ = Φ(r)`, og da er `∇μ ∥ ∇Φ`, `∇×(μ∇Φ) = 0`, kontinuums-koeksaktfraksjon `= 0`. Antakelsene står i §3. |
| **K2** konsistens | **face: holder. edge: holder ikke** | Face-kjernen har kontinuumsgrense lik den isotrope operatoren i K1. Edge-kjernen har en **annen** kontinuumsgrense, `L_aniso φ = Σ_n ∂_n(μ(|∂_n φ|/a0) ∂_n φ)`; på et glatt radialfelt er dens grensefluka **ikke** curl-fri (eksakt formel + tall i §4.2). K1-premisset gjelder derfor ikke for edge-kjernen uten en egen begrunnelse (det er nettopp tilfellet K2 selv navngir). |
| **K3** diskret symmetri | **holder ikke** (som begrunnelse) | Det finnes ingen «diskret kulesymmetri» ut over den endelige gruppa `O_h`; den diskrete fluksen er ikke en gradient eksakt ved endelig `h` (navngitt kriterium: ikke-null plakkett-sirkulasjon, målt for begge kjerner). Overføringen fra K1 til Q1 krever et ekstra konvergens-/konsistensargument, som **ikke** står i den låste teksten; de manglende leddene er navngitt i §5. |
| **K4** inferensen | **holder ikke** | «Q1: centred, begge operatorer: ikke `KONSTANT`» følger ikke av det låste premisset. På kontinuumsoperatør-nivå gjelder premisset bare face-kjernen (K2). På det endelige klassifikator-nivået følger «ikke `KONSTANT`» ikke engang for face uten et rate-/støyargument; den låste styrketabellen dekker `ε ≤ 1e−2`, mens målt `ε` er 0.034–0.152. Q1 er (riktig) registrert som en **prediksjon**, ikke utledet. |

**Hva dommen ikke sier.** Ingenting om H_mek, H_disk, EFC, ΛCDM eller Q2. Den endrer
ikke Q1-dommen og foreslår ingen ny lesning av Q1/Q2. Den navngir ingen årsak til de
målte `f`-verdiene i noen arm. Den sier ikke at face-kjernen er feil — den sier at
premisset ikke bærer Q1-forventningen for **begge** operatorer.

Forhåndsregistrert konsekvens finnes i `INSTRUMENTDIAGNOSE-PREREG.md` §3.6/§4.2
(A6: akse 6 `IKKE BESTÅTT` når I3-dom = «premisset holder ikke»). Selve aggregeringen
og lesningen av Q1/Q2 er I2/syntesens, ikke denne notatens.

---

## 1. Spørsmålsidentitet og objekt (Port null, første port)

**Spørsmålet** (låst, `INSTRUMENTDIAGNOSE-PREREG.md:612–614`): holder premisset som
den låste §4.1-begrunnelsen for Q1 bygger på — «kule, sfærisk rand og sfærisk kilde
gir `∇μ ∥ ∇Φ` i kontinuum» — og følger Q1-forventningen («centred, begge operatorer:
ikke `KONSTANT`») av det?

**Objektet.** To låste diskretiseringer på et kubisk gitter av en *klassisk
AQUAL-type* feltligning,
`∇·(μ(|∇Φ|/a0) ∇Φ) = 4πGρ` i kula `r < R` med `Φ = 0` på `r > R`
(`controlled_matrix.py`; `lib_flux.boundary_mask(..., "sphere_r")`), med to
konstitutive vekter (`edge`, `face`), fluxen `j_e = w_e(φ_j−φ_i)/h`, og observabelen
`f = 1 − grad_fraction` (euklidsk projeksjon av `j` på `im(B1ᵀ)`). Objektet er en
**kandidatrepresentasjon**, ikke teorien selv: notatet sier ingenting om EFCs ontologi,
ΛCDM eller noen kontinuumsgrense av EFC. Forklaringsretningen i denne saken er ikke
EFCs (`EF`/`S`-retningen i `efc-premise-default` er ikke anvendt og ikke berørt);
det er en ren angrepsmåte på en diskretisering og en dommerregel.

**Port null — klassifisering før sammenligningen** (underveis i §4–§6):

| Uenighet mellom | Klassifisering |
|---|---|
| K1-premisset (om den isotrope operatoren) og edge-kjernens kontinuumsgrense `L_aniso` | **ikke samme objekt**: premisset handler om en annen operatør enn den edge-kjernen diskretiserer. Det er en reell manglende kobling for den operative bruken («begge operatorer»), ikke en selvmotsigelse i K1. |
| PREREG_fase12 §1.3 (P3a gjelder bare i kule, ikke i fase 1.1-domenene) og fase 1.1 P3a | **nivå-/regimeforskjell**: fase 1.2 korrigerer domenet; ingen motsetning. |
| Q1 (5-punkts klassifikator, endelig `N`) og K1 (kontinuumserklæring) | **nivåforskjell** (asymptotisk vs endelig `h`): kan ikke leses som samme påstand. |

---

## 2. Premissliste

Hver linje: påstand, hjemmel (`fil:linje`, sha256-førsteprefiks), status
(`SOURCE-STATED` / `DERIVED` / `ASSUMED` / `UNMAPPED`; se `efc-premise-default` R2).
`Sxx` er sitat-ID-ene i §9 (alle 42 er linje-verifisert).

| ID | Påstand | Hjemmel | Status |
|---|---|---|---|
| P1 | Q1: «Centred, begge operatorer: ikke `KONSTANT`. Begrunnelse: kule, sfærisk rand og sfærisk kilde gir `∇μ ∥ ∇Φ` i kontinuum.» | `fase12/PREREG_fase12.md:457–458`, `db21ee71…` (S07–S08) | `SOURCE-STATED` |
| P2 | H_mek: i kontinuum `∇×(μ∇Φ) = ∇μ × ∇Φ`, null bare når `μ` er konstant på ekvipotensialflatene; resten er diskretisering der symmetrien holder og en ekte `c > 0` der den ikke holder | `:409–412`, `db21ee71…` (S03–S04) | `SOURCE-STATED` (ikke evaluert her) |
| P3 | Centred-armene er kontrollen: `c = 0` for begge hypoteser; blir en centred-arm `KONSTANT`, er «instrumentet eller premisset galt» | `:439–441` (S05–S06) | `SOURCE-STATED` |
| P4 | P3a bygde på at sentrert kilde gir `∇μ ∥ ∇Φ` og `∇×(μ∇Φ) = 0` i kontinuum; «Det gjelder i en kule med sfærisk rand, ikke i noen av domenene fase 1.1 brukte» | `:110–112` (S01–S02) | `SOURCE-STATED` |
| P5 | Fase 1.1 P3a: «ved sfærisk symmetri er `∇μ ∥ ∇Φ`, så `∇×(μ∇Φ) = ∇μ × ∇Φ = 0` i kontinuum. Resten er da ren diskretisering (gitteranisotropi + trunkert rand) og skal gå mot null» | `fase11/PREREG_fase11.md:228–232`, `5432d82d…` (S14–S16) | `SOURCE-STATED` |
| P6 | Edge-kjernen: `w_ij = μ(|φ_i − φ_j|/(a0 h))` per kant | `controlled_matrix.py:7–8, 169–172`, `79b44572…` (S29, S32) | `SOURCE-STATED` (kode) |
| P7 | Face-kjernen: `w_ij = μ(|0,5(grad_i + grad_j)|/a0)` med sentrert gradient | `controlled_matrix.py:9, 112–132, 162–166` (S30–S31, S33) | `SOURCE-STATED` (kode) |
| P8 | Løseren: `rhs = −4πG ρ h²`, `A φ = rhs` ⇒ `(1/h²)Σ_j w_ij(φ_i − φ_j) → 4πGρ`, dvs. `(1/h²)Σ_j w_ij(φ_j − φ_i) → ∇·(μ∇φ)` | `controlled_matrix.py:209–244` (S34), `pool_fluks12.py:143–145` (S35) | `SOURCE-STATED` (kode); fortegnslesningen er `DERIVED` |
| P9 | Fluksen: `j_e = w_e (φ_j − φ_i)/h` | `pool_fluks12.py:145` (S35) | `SOURCE-STATED` (kode) |
| P10 | Observabelen: `coexact_fraction = 1 − grad_fraction`, euklidsk minste-kvadrat-projeksjon av `j` på `im(B1ᵀ)` (løser `(B1 W B1ᵀ)ψ = B1 W j`, én gauge-node pinnet, `w = 1` som standard) | `lib_tdl.py:326–345` (S37–S38), `lib_chain.py:350–385` (S39–S40), `pool_fluks12.py:241–243` (S36) | `SOURCE-STATED` (kode) |
| P11 | Klassifikatoren: `KONSTANT` hvis `ĉ − 2σ_c > 0`; ellers `NULL-FORENLIG` hvis `ĉ + 2σ_c < 0,25·f(fineste)`; ellers `UAVKLART` (fra fempunkts vektet tilpasning `f = c + C h^p`, `p ∈ (0, 6]`) | `fase12/PREREG_fase12.md:194–237`, særlig `:234–235` (S10–S11) | `SOURCE-STATED` |
| P12 | `ε = max(ε_tol, ε_R, 1e-3)` per arm, største verdi over N = 21 og 31 | `:187` (S13) | `SOURCE-STATED` |
| P13 | Målt `ε` er 0.034–0.152, utenfor den låste styrketabellen (`ε ≤ 1e−2`); låst PREREG har ingen styrke-/falsk-alarm-utsagn for `ε > 1e−2` | `instrumentdiagnose/INSTRUMENTDIAGNOSE-PREREG.md:109–111` (S28, S41–S42) | `SOURCE-STATED` (fra frosne rader) |
| P14 | Ved sann `c = 0` har den låste regelen ikke-null sannsynlighet for avvik (negativ grense 0–2,5 % av armene; og styrketabellen har falsk KONSTANT ved `c = 0`) | `fase12/PREREG_fase12.md:274–275` (S12) | `SOURCE-STATED` |
| P15 | I3s delkontroller K1–K4 og tre-nivå-kravet | `INSTRUMENTDIAGNOSE-PREREG.md:631–648, 672–679` (S17–S22, S26) | `SOURCE-STATED` |
| P16 | Tillatt hjelpemiddel: ren analyse og eksakt algebra; evaluere de låste kjernene på frosset testfelt `φ_t(r) = −1/(r²+1)` ved `N ∈ {21, 31, 41}`, `r < 7`, mot `L_cont` (anisotrop for edge, isotrop for face), `E(N)` og `E(31)/E(41)`; ingen løser, ingen pool, ingen nye grid | `:650–664` (S23–S25) | `SOURCE-STATED` |
| P17 | Parameterne: `μ_std(x) = x/√(1+x²)`, `MU_FLOOR = 1e−6`, `a0 = 2.0`, boks 20, `h = 20/(N−1)`, `R = 9`, Dirichlet `r > R`; volumvektet kulekilde (8³ delpunkter) | `aqual.py:15–25` (`a68997ce…`); `controlled_matrix.py:40`; `lib_flux.py:80–93`; `pool_fluks12.py:79, 101–124` | `SOURCE-STATED` (kode) |
| A1 | Kontinuumsrammen: svak løsning i `H¹_0(B_R)`; `μ` utvidet med gulvet `max(μ, 1e−6)` (positiv, jevnt elliptisk); `ρ ∈ L^∞` radial | ikke i kilden; standard elliptisk teori | `ASSUMED` (begrunnelse §3) |

**Ikke funnet (`UNMAPPED`)**: en begrunnelse i den låste teksten for at edge-kjernen
har samme kontinuumsgrense som K1-operatoren, eller et rate-/konsistensargument som
kobler kontinuumserklæringen til den endelige `KONSTANT`-klassifikatoren (§5–§6).

---

## 3. K1 — kontinuum

**Påstand (K1).** For sfærisk symmetrisk `ρ(r)` og operatoren
`∇·(μ(|∇Φ|/a0)∇Φ) = 4πGρ` i `B_R` med sfærisk rand `Φ = 0`: fører sfærisk symmetri
til `∇μ ∥ ∇Φ` og dermed `∇×(μ∇Φ) = 0`?

**Svar: ja**, under følgende uttalte antakelser:

1. `ρ ∈ L^∞(B_R)` og `ρ = ρ(r)`, `ρ ≥ 0`; `a0 > 0`; `Φ ∈ H¹_0(B_R)` er svak løsning.
2. `μ_std(t) = t/√(1+t²)` (eller den låste utvidelsen `μ̃(t) = max(μ_std(t), 1e−6)`),
   `A(ξ) := μ̃(|ξ|/a0) ξ`. Funksjonen `t ↦ t·μ̃(t)` er strengt voksende for `t ≥ 0`
   (for `μ_std`: `t²/√(1+t²)`; med gulv: maksimum av to strengt voksende funksjoner),
   så `A` er **strengt monoton**:
   `⟨A(ξ) − A(η), ξ − η⟩ ≥ (f(|ξ|) − f(|η|))(|ξ| − |η|) ≥ 0`, med likhet bare for `ξ = η`.
3. Entydighet: en strengt monoton Lipschitz-operator `−div A(∇Φ)` på `H¹_0(B_R)` har
   høyst én svak løsning for gitt `4πGρ`; eksistens følger av monoton operatorteori
   (Browder–Minty) fordi `|A(ξ)| ≤ |ξ|` (opp til gulvkonstanten). (Den presise
   funksjonalanalyse-detaljen er standard og føres ikke ut her; det som brukes i
   resten er bare **entydighet**.)
4. Rotasjonsinvarianse: for `g ∈ SO(3)` er `x ↦ Φ(gx)` også en svak løsning (ballen,
   `Φ = 0` på `∂B_R`, `ρ(|gx|) = ρ(|x|)`, og `div`/`|∇·|` er rotasjonsinvariante).
   Entydighet ⇒ `Φ(gx) = Φ(x)` for alle `g`, dvs. `Φ = Φ(r)`.
5. Punktvis kjerneregel: på mengden der `Φ` er `C¹` og `∇Φ ≠ 0` (jevn elliptisk
   regularitet: `μ̃ ≥ 1e−6 > 0` gjør operatoren uniformt elliptisk, så `Φ` er glatt
   der kilden er glatt) er `∇Φ = Φ'(r) r̂`, `|∇Φ| = |Φ'(r)|` radial, `μ̃ = m(r)`,
   `∇μ̃ = m'(r) r̂ ∥ ∇Φ` (når `Φ' ≠ 0`), og `μ̃∇Φ = m(r)Φ'(r) r̂ = ∇Ψ` med
   `Ψ(r) = ∫ m(r)Φ'(r) dr`. Derfor `∇×(μ̃∇Φ) = 0` og kontinuums-koeksaktfraksjonen
   er `0`. Der `∇Φ = 0` er fluksen `0` og utsagnet tomt.

**Dom K1: holder** (for den isotrope kontinuumsoperatoren, med antakelsene over).
Merk at beviset hviler på **rotasjonsinvarianse + entydighet**; begge deler er
egenskaper ved `L_iso` og overføres ikke automatisk til en annen operatør (§4.2).

---

## 4. K2 — konsistens for kjernene

### 4.1 Face-kjernen: kontinuumsgrensen er `L_iso`

For glatt `φ` er den sentrerte gradienten `grad_i = ∇φ(x_i) + O(h²)`
(`controlled_matrix.gradient_centered`, `controlled_matrix.py:112–132`), så for
kanten `i–j` med midtpunkt `x + (h/2)e_n`:
`0,5(grad_i + grad_j) = ∇φ(mid) + O(h²)`, og
`w_ij = μ(|∇φ|(mid)/a0) + O(h²)`.
Med `F_n := μ(|∇φ|/a0)∂_n φ` (fortegnskonvensjonen i koden: `j_e = w_e(φ_j−φ_i)/h → +μ∂_n φ`)
gir midtpunktsdifferansen

```
L_h φ(x) = (1/h) [F_n(x+h/2 e_n) − F_n(x−h/2 e_n)] + O(h²)
         = ∂_n F_n(x) + O(h²) = L_iso φ(x) + O(h²),   L_iso = ∇·(μ(|∇φ|/a0)∇φ).
```

Andre ordens så lenge `φ ∈ C⁴` og `|∇φ| ≠ 0` (der `∇φ = 0` er `μ(|ξ|)ξ ~ |ξ|ξ` bare
`C¹` — gulvet `1e−6` ligger langt under testfeltets `|∇φ|`-verdier der det teller — og
orden faller lokalt til `O(h)`; det er nettopp det som skjer i `r = 0` i §4.3).
Face-kjernen konvergerer altså mot **den operatoren K1 gjelder**.

### 4.2 Edge-kjernen: kontinuumsgrensen er `L_aniso ≠ L_iso`

La `s = ∂_n φ(x)` og `p(u) := μ(|u|/a0) u` (odde, strengt voksende). For kanten langs
`+e_n` og `−e_n`:

```
d_+ = (φ(x+he_n) − φ(x))/h =  s + (h/2)∂_n s + O(h²)
d_- = (φ(x−he_n) − φ(x))/h = −s + (h/2)∂_n s + O(h²)
```

Bidraget til `L_h` ved `x` er `(1/h)[p(d_+) + p(d_-)]`; siden `p` er odde,

```
(1/h)[ p(s + (h/2)s') − p(s − (h/2)s') ] + O(h²) = s' p'(s) + O(h²)
                                                  = ∂_n( p(∂_n φ) ) + O(h²).
```

Summert over `n`:

```
L_h^edge φ → L_aniso φ := Σ_n ∂_n( μ(|∂_n φ|/a0) ∂_n φ ).
```

Dette er **ikke** `L_iso`: i `L_iso` står `μ(|∇φ|/a0)`, i `L_aniso` står `μ(|∂_n φ|/a0)`
per akse. De er like bare når alle `|∂_n φ|` er like (eller `μ ≡ const`).
For et radialfelt ved et generelt punkt er `|∂_n φ| = |Φ'(r)| |x_n|/r` ulike for
`n = 1, 2, 3`, så operatorene er forskjellige allerede på ledende orden.
(Den låste PREREG-en skriver selv `L_cont = Σ_n ∂_n(μ(|∂_n φ_t|/a0) ∂_n φ_t)` for
edge-kjernen, `:657` (S23) — så testoppsettet er selvkonsistent; det som mangler er
at Q1-begrunnelsen i PREREG_fase12 §4.2 (`:458`, S08) ikke skiller de to operatorene.)

**Eksakt moteksempel (K2).** Det frosne, radiale testfeltet `φ_t = −1/(r²+1)`
(`a0 = 2`, `μ(x) = x/√(1+x²)`):

- `∂_n φ_t = 2x_n/R²`, `R = r² + 1`; `L_aniso`-fluksen er
  `p_n = f(Φ'(r) x_n/r)` med `f(u) = u|u|/√(a0² + u²)`, `Φ' = 2r/R²`.
- For et radialt felt gir kjerneregelen den eksakte formelen (komponent 1;
  syklisk for 2, 3):

  ```
  (∇×p)_1 = (x_2 x_3 / r) (Φ''/r − Φ'/r²) [f'(u_3) − f'(u_2)],
  u_n = Φ'(r) x_n/r,   f'(u) = (2a0²|u| + |u|³)/(a0² + u²)^{3/2}.
  ```

  Den er generelt ikke null: ved `x = (1,2,3)` er
  `(∇×p)_1 = −1.26372e−4` (formelen og 4.-ordens differanse er enige til `2.2e−14`),
  `|∇×p| = 1.83627e−4`, `|p| = 3.91060e−4`, forhold `0.470`;
  ved `(0.3, 0.7, 1.1)` er forholdet `0.886`, ved `(2, 1, 0.5)` `0.776`.
  (På akser, koordinatplan og speilplan `|x_i| = |x_j|` er den enkelte komponenten null
  ved symmetri — derfor «generelt punkt».)
- Til sammenligning: den isotrope grensefluksen `q = μ(|∇φ_t|/a0)∇φ_t`, som er radial,
  har `|∇×q| ≤ 4.4e−14` (numerisk null) i de samme punktene.
- **Symmetribrudd:** på kuleflaten `r = 3` er (to `O_h`-baner)
  `L_aniso φ_t(3,0,0) = −3.11719e−3`, `L_aniso φ_t(1,2,2) = −7.19640e−4`
  (forhold `4.33`), mens `L_iso φ_t = −1.91773e−3` i begge. `L_aniso` avbilder altså
  radiale funksjoner på ikke-radiale; K1s rotasjonsinvarianse + entydighet finnes
  ikke for `L_aniso`, og en sfærisk symmetrisk løsning av `L_aniso φ = 4πGρ(r)` kan
  ikke tas for gitt.

**Konsekvens for K2.** K1-premisset er en setning om `L_iso`. Edge-kjernen er ikke en
diskretisering av `L_iso`, men av `L_aniso`; altså gjelder ikke K1-premisset for
edge-kjernen uten en egen begrunnelse — nøyaktig tilfellet K2 selv navngir
(`INSTRUMENTDIAGNOSE-PREREG.md:638–641`, S20). Dette er en **objektforskjell**
(Port null), ikke en selvmotsigelse i K1.

### 4.3 Den forhåndsregistrerte numeriske kontrollen (`E(N)`)

Kjørt som forhåndsregistrert (`INSTRUMENTDIAGNOSE-PREREG.md:650–664`): de låste
kjernene evaluert på `φ_t = −1/(r²+1)`, `a0 = 2`, `MU_FLOOR = 1e−6`, ved
`N ∈ {21, 31, 41}`, over alle indre noder med `r < 7`, mot `L_cont` (anisotrop for
edge, isotrop for face). Ingen løser, ingen kilder. Tallene står i
`I3-premisskontroll-out.json`.

| `N` | `h` | noder `r<7` | `E_edge` (mot `L_aniso`) | `E_face` (mot `L_iso`) | `E_edge` (mot `L_iso`) |
|---|---|---|---|---|---|
| 21 | 1.0 | 1365 | 3.0909 | 6.6918 | 16.3109 |
| 31 | 0.6667 | 4945 | 6.8827 | 1.0875 | 2.0524 |
| 41 | 0.5 | 11459 | 3.5247 | 0.64085 | 1.0133 |

`E(31)/E(41)`: edge `1.9527` (mot `L_aniso`), face `1.6969` (mot `L_iso`).

**Hva tallene faktisk måler (funn).** Maksimum ligger i **`r = 0`-noden** for begge
kjerner ved alle tre `N`:

| `N` | edge `L_h(0)` | face `L_h(0)` | `L_cont(0)` | `max|L_cont|` edge / face |
|---|---|---|---|---|
| 21 | 0.72761 | 0.29851 | 0 | 0.23540 / 0.04461 |
| 31 | 0.93403 | 0.49491 | 0 | 0.13571 / 0.45510 |
| 41 | 0.94136 | 0.59537 | 0 | 0.26708 / 0.92902 |

I origo er `L_cont(0) = 0` ved symmetri (`∇φ_t(0) = 0`, fluksen `~O(r²)`), mens
`L_h(0) = O(h)` fordi vekten ved origo er `μ(Δφ/(a0h)) = O(h)` (for edge-kjernen er
den eksakt `6h / [a0(1+h²)² √(1 + h²/(a0²(1+h²)²))]`). Dermed er den
forhåndsregistrerte `E(N)` — med nevner `max|L_cont|`, som også avhenger av
nodeplasseringen (0.236 → 0.136 → 0.267) — dominert av én node der sann operatør er
null, og `E(N)`/`E(31)/E(41)` måler **ikke** kjernenes konsistens rent. Dette er et
**funn om den forhåndsregistrerte sjekken** (§8.3), rapportert som definert og ikke
justert.

**Supplerende beskrivelse (ikke forhåndsregistrert måltall; samme frosne testfelt,
samme låste projeksjon; ingen løser).** Begrenset til `2 ≤ r < 7` (noder unna origo)
og normalisert med RMS av samme kontinuumsoperator på samme punkter:

| `N` | edge→`L_aniso` | edge→`L_iso` | face→`L_iso` | face→`L_aniso` |
|---|---|---|---|---|
| 21 | 0.2730 | 0.8501 | 0.4628 | 0.1187 |
| 31 | 0.1180 | 0.6065 | 0.2972 | 0.2863 |
| 41 | 0.0745 | 0.5443 | 0.1694 | 0.3842 |

(relativ RMS-feil; nedadgående i den tiltenkte kolonnen og ikke i den andre).
For `2 ≤ r < 7` med PREREG-ens nevner (`max|L_cont|`, `r < 7`):
edge→`L_aniso` 0.0395 / 0.0236 / 0.00514; face→`L_iso` 0.2636 / 0.0224 / 0.00648.
Samme bilde: hver kjerne nærmer seg **sin** grenseoperator; face mot `L_iso`, edge mot
`L_aniso` — og edge holder seg langt fra `L_iso`.

**Supplerende illustrasjon: koeksaktfraksjonen av testfeltfluksen** (låst
observabel og projeksjon, men på `φ_t`, som *ikke* er en løsning av ligningen — ingen
måling av noen arm):

| `N` | `f_edge(φ_t)` | `f_face(φ_t)` |
|---|---|---|
| 21 | 0.014503 | 0.005908 |
| 31 | 0.042211 | 0.002892 |
| 41 | 0.037328 | 0.001100 |

Face synker mot null med `N` (~×2–3 per steg); edge gjør det ikke (0.0145 → 0.0422 →
0.0373), konsistent med en positiv kontinuumsgrense fra det ikke-gradientdelen i
`p` har.

**Dom K2: face holder; edge holder ikke.**

---

## 5. K3 — diskret symmetri

**Spørsmål (K3).** Gitteret (kubisk, `O_h`) bryter `SO(3)`; finnes det en «diskret
kulesymmetri» som gjør at den diskrete fluksen `j` har `∇μ ∥ ∇Φ` eksakt, eller krever
overføringen fra K1 til Q1-forventningen et ekstra konvergens-/konsistensargument som
ikke står i den låste teksten? Skriv i så fall eksplisitt hvilket.

**Svar.**

1. **Ingen eksakt diskret kulesymmetri finnes.** Symmetrigruppen til gitteret, kulemasken
   `r > R` og den volumvektede kilden (8³ delpunkter per celle) er `O_h` (48
   elementer, inkl. refleksjoner). `O_h` er ikke transitiv på gittersfærer: for `h = 1`
   har `r = 1` 6 punkter, `r = √2` 12, `r = √3` 8, `r = 2` 6, `r = √5` 24, `r = √6` 24,
   … . En `O_h`-invariant løsning er derfor orbit-vis, ikke radial: kubisk anisotropi
   er til stede ved endelig `h` (og kildekvadraturen er selv bare `O_h`-invariant).
2. **Den diskrete fluksen er ikke eksakt en gradient.** På boksen (et kontraktibelt
   kubisk kompleks) gjelder `j ∈ im(B1ᵀ)` ⇔ alle plakett-sirkulasjoner er null
   (`B2ᵀ j = 0`). For de låste kjernene er `j = w ⊙ dφ` med kanteavhengig `w`, og på det
   frosne radiale testfeltet er plakett-sirkulasjonen ikke null (maks over plaketter,
   relativt til `max|j|`):

   | `N` (`h`) | edge | face |
   |---|---|---|
   | 5 (5.0) | 3.56e−4 | 1.06e−2 |
   | 7 (10/3) | 1.78e−3 | 2.19e−2 |
   | 21 (1.0) | 0.1433 | 0.1615 |
   | 31 (2/3) | 0.3352 | 0.1144 |
   | 41 (0.5) | 0.2721 | 0.0730 |

   (`N = 3, h = 10`: begge 0 til `2e−17` — oppløsningen er for grov til å gi en
   sirkulasjon.) Face-sirkulasjonen avtar med `N` (0.161 → 0.114 → 0.073), edge gjør
   det ikke (0.143 → 0.335 → 0.272) — samme bilde som i §4. En eksakt «diskret
   kulesymmetri» som gjorde `j` til en gradient ved endelig `h` finnes altså ikke for
   noen av kjernene; en slik egenskap måtte i så fall komme fra en annen
   strukturegenskap enn symmetri.
3. **Derfor krever overføringen et ekstra argument, og det mangler.** Eksplisitt hva
   som måtte stå i den låste teksten og ikke gjør det:
   - **(a) konsistens per kjerne:** `L_h^{(k)} → L_cont^{(k)}`;
     gjelder for face mot `L_iso` (vist i §4.1) og for edge mot `L_aniso` (vist i
     §4.2) — men det er **ikke** K1-operatoren for edge;
   - **(b) konvergens av det diskrete problemet** til kontinuumsproblemet for kjernens
     *egen* grenseoperator (monoton operatorteori; for edge: `L_aniso`, ikke `L_iso`);
   - **(c) konvergens av den diskrete euklidske projeksjonen** (koeksaktfraksjonen på
     gitteret) mot `L²(B_R)`-projeksjonen av kontinuumsfluksen når `h → 0`, inkludert
     randlaget fra den trappeformede Dirichlettmengden (ikke analysert her);
   - **(d) en rate-/skalaerklæring** for `f_h(N)` (f.eks. `f_h ≤ C h^p` eller eksakt
     skalering) og dens kobling til tilpasningsvinduet `N = 21…61`;
   - **(e) klassifikatorleddet:** at den endelige regelen i §3.3 ikke returnerer
     `KONSTANT` gitt (d), støynivået `ε` og de faste vektene (§6).

**Dom K3: holder ikke som begrunnelse.** Spørsmålet er besvart: ingen slik eksakt
diskret symmetri finnes, og overføringen mangler argumentene (a)–(e). Dommen dekker
dermed ikke overføringen til den diskrete projeksjonen; den stopper ved navngitt
manglende mellomledd.

---

## 6. K4 — inferensen

**Spørsmål (K4).** Følger «Q1: centred, begge operatorer: ikke `KONSTANT`» av det
låste premisset for begge operatorer, eller bare for den ene?

**Svar.**

1. **På kontinuumsoperatør-nivå:** premisset («kule, sfærisk rand og sfærisk kilde gir
   `∇μ ∥ ∇Φ` i kontinuum») gjelder **bare face-kjernen** — den er en setning om `L_iso`
   (§3–§4). For edge-kjernen gjelder den ikke, fordi kjernens kontinuumsgrense er den
   anisotrope `L_aniso` (§4.2). Altså: **ikke for begge**.
2. **På det endelige klassifikator-nivået følger «ikke `KONSTANT`» ikke engang for
   face av premisset.** `KONSTANT` er en utsagn om den tilpassede `ĉ` og `σ_c` fra en
   fempunkts vektet tilpasning av `f = c + C h^p` (`p ∈ (0, 6]`, vekter
   `1/(ε f_i)²`), med `ĉ − 2σ_c > 0` som kriterium (§2, P11). Fra «kontinuumsfluksen er
   en gradient» (⇒ `f_h → 0` asymptotisk) til «klassifikatoren returnerer ikke
   `KONSTANT`» kreves minst:
   - en rate og amplitude for `f_h → 0` (form/eksponent `p` innenfor `(0, 6]`, ellers
     `p`-grense/`MODELLBRUDD`);
   - at `χ²`-porten i trinn 2 ikke slår ut på de fem punktene;
   - støyforutsetningen og `ε`: `σ_c` og `χ²`-porten avhenger av `ε`, og den låste
     styrke-/falsk-alarm-tabellen dekker bare `ε ≤ 1e−2` (P12), mens målt `ε` i de
     fire armene er 0.034–0.152 (P13), utenfor tabellen;
   - og selv for den sanne `c = 0`-kurven har den låste regelen ikke-null
     feilsannsynlighet (P14: 0–2,5 % negativ grense; falsk `KONSTANT` i
     styrketabellen ved `c = 0`). Q1 kan derfor i beste fall være en
     høy-sannsynlighetsforventning under en støy- og ratemodell — aldri en logisk
     følge av det låste premisset.
3. Den låste teksten registrerer da også Q1 som en **prediksjon** («Forfatterens
   prediksjoner, registrert før kjøring», `fase12/PREREG_fase12.md:443`, S09), ikke som
   en utledning. Det er riktig bokføring; notatet sier bare at premisset i §4.2 ikke
   bærer den som utledning, og at det for edge-kjernen ikke er om riktig objekt.

**Dom K4: holder ikke.** (Kontinuumsnivå: bare face. Endelig klassifikator: ingen av
dem, og for face bare under uuttalte tilleggsantakelser.)

---

## 7. Tre nivåer — hva dommen dekker, og hvor den stopper

Kravet i `INSTRUMENTDIAGNOSE-PREREG.md:672–679` (S26): skill (i) asymptotisk påstand,
(ii) overføringen til den diskrete euklidske koeksakte projeksjonen, og (iii) hva som
følger for den endelige fempunkts `KONSTANT`-klassifikatoren.

| Nivå | Hva som er avgjort i dette notatet | Status |
|---|---|---|
| **(i) asymptotisk (K1/K2)** | `L_iso`: radial data ⇒ `∇μ ∥ ∇Φ`, `curl = 0`, koeksaktfraksjon `0` (K1, `DERIVED`). Face-kjerne → `L_iso` (K2, `DERIVED`). Edge-kjerne → `L_aniso ≠ L_iso`; på radialt testfelt er grensefluksen generelt ikke curl-fri og `L_aniso` bryter rotasjonssymmetrien (K2, `DERIVED` med eksakt moteksempel + numerisk kontroll). | **Dommen står her.** |
| **(ii) diskret projeksjon (K3)** | Ingen eksakt diskret kulesymmetri; plakkett-sirkulasjon ikke null ved endelig `h` for begge kjerner. Nødvendige mellomledd (a)–(e) er navngitt og står ikke i den låste teksten. Testfeltet: face-`f` avtar med `N`, edge-`f` gjør det ikke (illustrasjon, ikke løsning). | **Stopper**: overføringen er ikke ført, og mangler navngitt argument. |
| **(iii) endelig 5-punkts klassifikator** | Ingenting følger av det låste premisset (K4). Låst styrketabell dekker ikke målt `ε`; `σ_c`/`χ²` avhenger av `ε` og raten. | **Stopper**: ikke avgjort her; navngir hva som mangler. |

Dommen «premisset holder ikke» er en dom på nivå (i) om at forutsetningen ikke er sann
for begge operatorer, og på (ii)/(iii) om at den manglende overføringen ikke er gjort.
Den er ikke en dom om instrumentets samlede gyldighet eller om hypotesene.

---

## 8. Kjøringer og hva som ble gjort

### 8.1 Kommando og miljø

```
env -u PYTHONPATH /opt/venvs/t_123ed6d9/bin/python \
    reports/mcp01-tdl/instrumentdiagnose/I3-premisskontroll.py
```

Python 3.12.13, numpy 2.5.3, scipy 1.18.1; vegg ~88 s. Skriptet verifiserer og
skriver sha256 for alle pinner (§9), og skriver
`I3-premisskontroll-out.json` (alle tall i §4 og §5).

### 8.2 Hva som ble kjørt — og hva som ikke ble kjørt

- **Forhåndsregistrert (tillatt):** evaluering av de to låste kjernene på det frosne
  testfeltet `φ_t = −1/(r²+1)` ved `N ∈ {21, 31, 41}` over noder `r < 7`, mot de to
  kontinuumsoperatorene `L_aniso` (edge) og `L_iso` (face); `E(N)`, `E(31)/E(41)`.
- **Supplerende, utenfor det forhåndsregistrerte måltallet, men innenfor tillatt
  hjelpemiddel (ren algebra / samme frosne felt / smågitre uten løser):** lukkede
  former for `L_aniso` og `L_iso` på `φ_t` (krysskontrollert mot numerisk differens
  av fluksen til `< 1e−10`), eksakt curl-formel (mot 4.-ordens differanse til
  `2.2e−14`), symmetribrudd ved `r = 3`, koeksaktfraksjonen av testfeltfluksen,
  plakkett-sirkulasjon ved `N = 21, 31, 41` og smågitrene `N = 3, 5, 7`
  («liten-lattice-konfigurasjon som kan reproduseres uten løseren»,
  `INSTRUMENTDIAGNOSE-PREREG.md:668–670`).
- **Ikke gjort:** ingen løser, ingen pool, ingen nye produksjonsgrid (stigen
  `N ∈ {21, 31, 41}` er ikke utvidet; `N = 3, 5, 7` er rene operator-evalueringer på
  smågitre uten løser), ingen endring av frosne filer, ingen lesning av H_mek/Q2-
  resultater, ingen ny tolkning av Q1/Q2-dommene.

### 8.3 Funn om den forhåndsregistrerte sjekken (R6: gap er et funn om PREREG-en)

Den forhåndsregistrerte `E(N)` (nevner `max|L_cont|` over `r < 7`) er dominert av
`r = 0`-noden, der `L_cont = 0` og `L_h(0) = O(h)` (seksjon 4.3). Konsekvens: `E(N)`
blir stor og ikke-monoton (edge 3.09 → 6.88 → 3.52; face 6.69 → 1.09 → 0.64), og
`E(31)/E(41)` (1.95 / 1.70) måler nodeplassering og origo-leddet mer enn kjernenes
konsistens. Tallene er rapportert som definert; den supplerende `r ≥ 2`-tallen
(§4.3) er beskrivende og ikke en ny dommerregel. Et oppfølgingsarbeid ville vært en
ny forhåndsregistrering med et fast evalueringspunktsett og et testfelt hvis skala
følger `h`; det er ikke gjort her, og ingen regel er endret.

---

## 9. Pinner og sitatkontroll

### 9.1 Pinner (alle verifisert av skriptet, og av `sha256sum`)

| Fil | sha256 | linjer |
|---|---|---|
| `reports/mcp01-tdl/instrumentdiagnose/INSTRUMENTDIAGNOSE-PREREG.md` | `d3b70c4e3026e04d75714d8194197d890bf179ac7acf134b28e463ca2d7c0757` | 1018 |
| `reports/mcp01-tdl/fase12/PREREG_fase12.md` | `db21ee71f8342b39bcfaf78faf9ee53cd73e4bcde55e491a43b17d888f128578` | 623 |
| `reports/mcp01-tdl/fase11/PREREG_fase11.md` | `5432d82d603bc42b38a17f44e7718b052fa83a7b8c3fae9bd1859e26b4f2265f` | 345 |
| `pipelines/efc/native_v2_graph/reconciliation/harness/controlled_matrix.py` | `79b44572d56f47247d1d286dfbef78664f318ced82664bc1ea539c2713ca07a4` | 682 |
| `pipelines/efc/native_v2_graph/kernel/aqual.py` | `a68997ce25d76e008d91cd9552f8bccb271b4bab28d90f09e2fa311bb83c0444` | 59 |
| `reports/mcp01-tdl/pool_fluks12.py` | `acb46b04e921cefcdc8a6b8f5c8192314283383172405c0b40dc3b411218bb26` | 274 |
| `reports/mcp01-tdl/fase11/lib_tdl.py` | `58e4614e2b5f35755560f3688daeb11a98b13a171e95700e5451ac4a391ef892` | 365 |
| `reports/mcp01-tdl/fase11/lib_chain.py` | `f517de54715c8c98bb5532d068c5f25d9d972d510e9769416505578e5a941390` | 457 |
| `reports/mcp01-tdl/fase11/lib_flux.py` | `d0f47d4ec70b25766d22bb780e479987c7fd387af2e26f521265248338a73914` | 240 |
| `reports/mcp01-tdl/fase12/styrke_mc.py` | `431312947a1a345d466c7b6ee08a010e055307126cd85470d871808b75b65f59` | 250 |
| `reports/mcp01-tdl/RAPPORT_fase12.md` | `821117de0cf37518d375200f7571fa7e9aefefdc9c80110ecc962b666367140e` | 406 |

De ti kildefilene er identiske med I1-pinnene (§7 i `INSTRUMENTDIAGNOSE-PREREG.md`); `INSTRUMENTDIAGNOSE-PREREG.md` er I1-fila selv. Regnet på
main `dfa298ba` og verifisert i arbeidstreet `wt/t_e5b4ef41` @ `ce8d5a36`.
Egne nye filer: `I3-PREMISSKONTROLL.md` (denne),
`I3-premisskontroll.py`, `I3-premisskontroll-out.json`, `I3-PREMISSKONTROLL.sha256`.

### 9.2 Sitatkontroll (R19)

**42/42 siterte linjer** er spot-sjekket ved å lese nøyaktig linje (Python-substreng
mot filens linje; tilsvarer `sed -n '<N>p'`). Av dem er **30** linjer fra de tre låste
PREREG-dokumentene (`S01–S28`, `S41–S42`) og **12** kodelinjer (`S29–S40`). Sitat-ID-ene
under er de som brukes i §2–§6; `fil` og `linje` står i tabellen:

| ID | fil:linje | ID | fil:linje | ID | fil:linje | ID | fil:linje |
|---|---|---|---|---|---|---|---|
| S01 | `PREREG_fase12.md:110` | S11 | `:235` | S21 | `INSTRUMENTDIAGNOSE-PREREG.md:642` | S31 | `controlled_matrix.py:163` |
| S02 | `:111` | S12 | `:274` | S22 | `:647` | S32 | `:170` |
| S03 | `:409` | S13 | `:187` | S23 | `:657` | S33 | `:241` |
| S04 | `:410` | S14 | `PREREG_fase11.md:228` | S24 | `:658` | S34 | `:222` |
| S05 | `:440` | S15 | `:230` | S25 | `:663` | S35 | `pool_fluks12.py:145` |
| S06 | `:441` | S16 | `:232` | S26 | `:672` | S36 | `:242` |
| S07 | `:457` | S17 | `INSTRUMENTDIAGNOSE-PREREG.md:612` | S27 | `:694` | S37 | `lib_tdl.py:326` |
| S08 | `:458` | S18 | `:631` | S28 | `:109` | S38 | `:342` |
| S09 | `:443` | S19 | `:635` | S29 | `controlled_matrix.py:7` | S39 | `lib_chain.py:350` |
| S10 | `:234` | S20 | `:638` | S30 | `:9` | S40 | `lib_chain.py:351` |
| — | — | — | — | S41 | `INSTRUMENTDIAGNOSE-PREREG.md:110` | S42 | `:111` |

**Motprøver (der to kilder kan stride), holdt atskilt fra påstandssjekkene:**
én, og den er intern i `PREREG_fase12.md`: Q1-begrunnelsen (`:457–458`) taler om den
isotrope setningen for «begge operatorer», mens testdefinisjonen for edge-kjernen
(`:657` i `INSTRUMENTDIAGNOSE-PREREG.md`) bruker den anisotrope `L_cont`. De to er
ikke i konflikt som matematiske utsagn; konflikten er mellom premissets
**anvendelsesområde** og det objektet det brukes på (§4.2). Ellers ingen
kildemotsetninger funnet.

---

## 10. Exit-check (`efc-premise-default`)

1. **Forklaringsretning navngitt med kilde og dato?** Ja — objektet er en klassisk
   AQUAL-type diskretisering, ikke en EFC-ontologi; EFCs `EF`/`S`-retning er ikke
   anvendt (ikke relevant for en diskretiserings-/dommerregel). Kildene er datert
   (`fase12/PREREG_fase12.md` @ `db21ee71…`, `INSTRUMENTDIAGNOSE-PREREG.md` @
   `d3b70c4e…`, 2026-12-19).
2. **Artefaktets forutsatte retning skrevet ned?** Ja — `A φ = −4πGρh²` med
   `A φ = Σ w(φ_i−φ_j)` ⇒ `∇·(μ∇Φ) = 4πGρ` (kodefortegn, DERIVED i P8).
3. **Hver sentral variabel klassifisert?** Ja — `Φ`, `μ`, `j`, `w`, `f`, `c`, `σ_c`,
   `ε`: fundamental/emergent-proxy er ikke aktuelt; de er henholdsvis felt,
   konstitutiv vekt, fluks, tilpasningsparameter og støy (kjerneproxy for
   instrumentet). Klassifiseringen står i §2 og §4–§6.
4. **Regimegrensen klassifisert etter proveniens?** Ja — `ASSUMED` A1 for
   kontinuumsrammen, `DERIVED` for konsistensgrensene, `UNMAPPED` for den manglende
   koblingen edge↔`L_iso` og for rate-/klassifikatorkoblingen.
5. **Sier konklusjonen hvilken modell, bakgrunn og regime den gjelder?** Ja —
   `φ_t = −1/(r²+1)` på `N³`-gitre med `a0 = 2`, `R = 9`, `MU_FLOOR = 1e−6`, og
   skillet mellom `L_iso` og `L_aniso`; ingen uttalelse ut over det.
6. **`SOURCE-STATED` og `DERIVED` holdt atskilt?** Ja — §2-skjemaet og
   statuskodene i §4–§6; ingen `VERIFIED` (uavhengig review og reprodusering er
   utenfor denne runden).
7. **Alle fire aksene (ONT/MAT/REG/EMP) gitt dekningsstatus?** ONT: ikke relevant
   (ingen EFC-ontologi påstått); MAT: dekket (eksakt algebra, fortegn, normalisering);
   REG: dekket (kula, `h`, `a0`, gulv, `r < 7`); EMP: ingen måling — ren
   operator-/modellkontroll (`≠ E+`/`E−`).

**Dom (gjentatt): premisset holder ikke.** (K1 holder; K2 holder ikke for
edge-kjernen; K3 holder ikke som begrunnelse; K4 holder ikke.)
