# MCP-01 — Type- og broavklaring for `E_f`

**Dato:** 2026-12-06 · **Kort:** `t_4c08d877` · **Rolle:** researcher
**Kortets målbasis:** `bbe78fc0a9b66538b0df1bc006ec0e21371c0ab6`
**Målt utgangspunkt (origin/main):** `e45c777cfc759842d39b662684e174b29e925ff9`
(= `origin/main`; de to har identiske versjoner av **alle** siterte filer — verifisert
med `git diff --numstat bbe78fc0..HEAD -- <hver sitert sti>`, alle tomme)
**Instrument:** `maal_type_og_bro.py` · **Råutskrift:** `raautskrift-Ef-type-20261206.txt`
**Omfang:** type- og broavklaring. Ingen nye ligninger, ingen nye postulater, ingen
endring av frosne kilder, ingen DOI. Gate 1 uendret.

---

## Dommen i én linje

Broen `E_f^ont ⟹ (Φ_E^eff, J_E^eff, ρ)` er **`UNMAPPED`**: `E_f^ont` har ingen
matematisk type i korpuset, mens det effektive nivået bærer **tre** innbyrdes
uforenlige typer for samme symbol — og de to effektive representasjonene kan ikke
utledes fra den koprimære strukturen slik de står, fordi begge forutsetter `ρ`, og
`ρ` forutsetter volum.

Det som **kan** utledes er *hvorfor* den ene er skalar og den andre bærer retning
(lemma L2, §4.2). Det som **ikke** kan utledes er at de er representasjoner av
`E_f^ont`, og heller ikke deres konkrete former.

---

## 0. Metode — hva instrumentet måler, og hva det ikke måler

`maal_type_og_bro.py` kjører sju seksjoner (A–G) og skriver 434 linjer råutskrift
(sha256 `7fd6e60ed84f9fba…`):

| Seksjon | Måler |
|---|---|
| A | hver sitering, linje for linje: `fil:linje` + verbatim linje + sha256 per dokument |
| B | hvilken **type** hvert av de 8 utsagnene om `E_f` tvinger frem |
| C | rang-algebra: kan `E_f · ∇S` være velformet, og kan en skalar reparere rangen? |
| D | dimensjons-algebra: `[E_f]`, `[∇S]`, kravet til `κ`, og kandidatene |
| E | par av utsagn som ikke kan gjelde samtidig |
| F | oppdateringskjeden: numerisk eller kausal formulering, telt |
| G | er `[I_0]` og `[γ]` erklaert noe sted? |

Instrumentet **avsier dom**. Det teller, regner og siterer; dommene står i dette
dokumentet, og de er mine, ikke instrumentets.

Målt: **62/62 siteringer verifisert**, **13 dokumenter hashet**, alle avvik tomme.
Kjørt to ganger med bit-identisk utskrift (§9).

---

## 1. Beviset — og hvorfor rad 5 ikke er et bevis

Kortets utgangstabell hadde fem rader. Den sterkeste raden er ikke en av dem; det
er **seksjonshodet over definisjonen**. Katalogen plasserer selv `E_f` i sin egen
katalog over skalarfelt:

```
theory/formal/notation/index.tex:15   \subsection*{2. Core Scalar Fields}
theory/formal/notation/index.tex:21   E_f(\mathbf{x},t) &:& \text{energy–flow potential}
```

Det er den notasjonelle spesifikasjonen som typér `E_f` — ikke en slutning fra en
operator, og ikke en tolkning av prosa. `E_f` står i seksjonen for skalarfelt, sammen
med `S`, `ρ`, `R`, `C` og `I_0` (`notation:19–24`), og definisjonen i §3 er et
punktvis produkt av to av dem (`notation:32`).

**Rad 5 (`∇E_f` finnes ⇒ skalar) trekkes som bevis og står igjen som observasjon.**
Gradienten av et vektorfelt er også definerbar — den blir et tensorobjekt av rang 2.
At operatoren forekommer sier ingenting om rangen til operanden. Linjen er siterbar
(`notation:54`), men den bærer ingen dom.

Etter denne korreksjonen står følgende belegg:

| # | Belegg | Fil:linje | Type det tvinger |
|---|---|---|---|
| 1 | katalogens seksjonshode «Core Scalar Fields» | `notation:15–21` | skalar (0-jet) |
| 2 | `E_f = ρ(1−S)` | `notation:32`; `spec:72`; `master_v1.py:31`; `sparc:12` | skalar (0-jet) |
| 3 | `Φ_I = E_f · ∇S` og `I_0 = γ|E_f · ∇S|` | `notation:47`; `c0:41,52`; `spec:87,233`; `flow:61`; `params:47` | vektor som prikkoperand (1-jet) |
| 4 | `E_f ∝ −∇S` | `efc_master/index.json:30` | gradient/proporsjonal (1-jet) |
| 5 | `∇E_f` forekommer | `notation:54` | **observasjon — ikke belegg** |

---

## 2. Typeinventar — åtte utsagn, tre hovedtyper

Målt i seksjon B. Klassen er hva utsagnet **bruker** `E_f` som; kilden sier hva den
**kaller** den. Uoverensstemmelsen mellom de to kolonnene er hele funnet.

| ID | Type som tvinges frem | Hvor | Hva som tvinger den |
|---|---|---|---|
| T1 | skalar (0-jet) | `notation:15–21` | katalogens seksjon «Core Scalar Fields» |
| T2 | skalar (0-jet) | `notation:32`; `spec:72`; `master_v1.py:31`; `sparc:12` | `ρ(1−S)`: punktvis produkt av to skalarer |
| T3 | skalar med `ρ`-enhet | `master_v1.py:57`; `sparc:76` | «units of rho», «effective density» |
| T4 | vektor, prikkoperand (1-jet) | `notation:47`; `c0:41,52`; `spec:87,233`; `flow:61`; `params:47` | prikkprodukt mot `∇S` |
| T5 | vektor, fluks (1-jet) | `fundamental_dynamic.py:17–18` | «vector field with units W/m^2 … energy current density» |
| T6 | vektor, prikkoperand (1-jet) | `homo_fluxus…py:92` | «dot product of vector fields» |
| T7 | proporsjonal med gradient | `efc_master/index.json:30` | `E_f ∝ −∇S` |
| T8 | skalar som argument | `spec:168`; `h-model:134`; `d-model:51` | `F(E_f, ∇E_f)` tar både verdi og gradient |

Tre hovedtyper er innbyrdes utelukkende: **0-jet skalar**, **1-jet vektor**, og
**proporsjonal-med-gradient**. Koden legger til en fjerde opplysning som ingen av
dem deler: i `fundamental_dynamic.py:17` har `E_f` enheten `W/m²`, som er `M/T³` —
ikke `M/L³`. Samme symbol bærer altså to forskjellige fysiske dimensjoner i korpuset,
ikke bare to forskjellige ranger.

---

## 3. De to problemene er uavhengige — og bare ett av dem kan repareres

### 3.1 Rang kan ikke repareres med en konstant

Rang-algebraen (seksjon C) gir:

```
Lesning R1: «·» = punktvis produkt (skalar ganget med ∇S), |·| = norm av vektor
            -> VELFORMET, rang 0   (|E_f ∇S| = |E_f||∇S|; vinkelen forsvinner)
Lesning R2: «·» = prikkprodukt og E_f vektor (katalogen overstyrt)
            -> VELFORMET, rang 0   (beholder vinkelen)
Lesning R3: «·» = prikkprodukt med E_f skalar, slik formelen står skrevet
            -> IKKE VELFORMET: prikk krever vektor på BEGGE sider
```

**Lemma L1.** Skalarmultiplikasjon bevarer rang: `mul(κ, 0) = 0` og `mul(κ, 1) = 1`
for alle skalarer `κ`. Utømt over begge tilfeller i seksjon C.

Følge: `dot(mul(κ, E_f), ∇S)` er **ikke velformet** når `E_f` har rang 0 — uansett
hvilken skalar `κ` er. En **rang-1-koeffisient** ville gjort uttrykket velformet,
men da er koeffisienten selv en vektor, altså en ny premiss og ikke en konstant.
Dette er det presise svaret på om en dimensjonsbærende kobling løser typeproblemet:
**nei.** Den løser dimensjonen, ikke rangen. De to problemene er uavhengige.

### 3.2 Dimensjon kan repareres — men korpuset gjør det ikke

`E_f = κ(−∇S)` krever `[κ] = [E_f]/[∇S] = M/L²` (seksjon D). Av kandidatene som kan
bygges av symboler korpuset faktisk har, er tre admissible:

```
ρ / |∇S|               = M/L²     ADMISSIBEL   (singular der |∇S| = 0)
(1−S) · ρ / |∇S|       = M/L²     ADMISSIBEL
ρ · ℓ  (ℓ = lengde)    = M/L²     ADMISSIBEL   (ℓ finnes ikke i korpuset)
```

Familien er **ikke entydig**: korpuset oppgir ingen regel som velger ledd. De to
kandidatene som bare bruker symboler som faktisk finnes (`ρ/|∇S|` og `ρ(1−S)/|∇S|`) er
dessuten begge **singulære** der `|∇S| = 0` — altså i det homogene regimet, som er
nettopp der proporsjonaliteten `E_f ∝ −∇S` selv sier at `E_f = 0`. Reparasjonen er
degenerert i det regimet den skulle forklare. Det er ikke en reparasjon; det er et valg
som må tas av eieren.

---

## 4. Det utvidede spørsmålet: `E_f^ont ⟹? (Φ_E^eff, J_E^eff, ρ)`

Eierens utvidelse 2026-12-05 setter `ρ` på høyresiden, fordi `E_f = ρ(1−S)` bruker
den. Det er riktig, og det gjør dommen klarere, ikke svakere.

### 4.1 `ρ`: definisjonen bruker det den skulle forklare

`ρ` er strukturell tetthet, `ρ = m/V`. Uttrykket forutsetter dermed et **volumbegrep**
— en måle-struktur — allerede i definisjonen. Det kan fungere som effektiv modell,
men det kan ikke direkte forklare hvordan rom og volum emergerer fra en
pre-geometrisk basis. Dette er samme klasse som metrikk-problemet: definisjonen
bruker det den skulle forklare.

Korpuset har ingen avbildning fra `E_f^ont` til `ρ`. Manglende avbildning er
`UNMAPPED` — **ikke** «umulig».

Klassen er allerede dokumentert i kontrakten: §1.3 fører en virkning som forutsetter
`√−g` og `R` som «dokumentert premisskonflikt», med begrunnelsen at «en virkning som
forutsetter metrikken kan ikke være leddet som viser at metrikken er emergent»
(`MCP00_ontologisk_kontrakt_v1.3.md:75, 87`). `ρ = m/V` er samme klasse: definisjonen
bruker en måle-struktur den skulle forklare.

### 4.2 Hvorfor den ene er skalar og den andre bærer retning — dette kan utledes

**Lemma L2.** En naturlig (differomorfisme-ekvivariant) rang-1-konstruksjon fra bare
0-jet av `S` og `ρ` finnes ikke: en vektor som avhenger punktvis av skalarene alene
transformeres ikke som vektor. Retning må komme fra minst ett av

1. `∇S`,
2. `∇ρ`,
3. en ekstern deklarert vektor — katalogen har `û` (`notation:73`) og
   `v = c_eff û` (`notation:78`).

Katalogen har alle tre tilgjengelige, og oppgir ikke hvilken `I_0` bruker.

Dette er svaret på «hvorfor»: skillet mellom den ene og den andre representasjonen
er nøyaktig skillet mellom **0-jet** og **1-jet**. Den som er skalar er en punktvis
funksjon av feltverdiene; den som bærer retning må ta et derivat eller låne en
deklarert vektor. Det er ikke et valg — det er hva en vektor *er*. Men det er en
**type-forklaring**, ikke en **bro**: den sier hvorfor to objekter må ha ulik rang,
ikke at de to objektene er representasjoner av samme ontologiske aspekt.

### 4.3 `Φ_E^eff`

Krever `ρ` (uavbildet, §4.1) og deretter formen `ρ(1−S)`. Formen er ikke utledet av
noe prinsipp i korpuset — ingen virkning, ingen bevaringslov, ingen variasjonsregel
gir `ρ(1−S)` fremfor `ρ(1−S)²` eller `ρe^{−S}`. Den er **definert** på effektivt
nivå, og det er alt den er.

### 4.4 `J_E^eff`

Krever (i) en retning, som per L2 må være 1-jet eller ekstern, og (ii) en
konstitutiv koeffisient med `[κ] = M/L²`, som korpuset ikke har. Den vektoren
`I_0`-formelen forutsetter er aldri deklarert — den oppstår bare som en konsekvens
av at prikkoperatoren er brukt.

### 4.5 Svar på det ene spørsmålet

```
E_f^ont  ⟹?  (Φ_E^eff, J_E^eff, ρ)      NEI — UNMAPPED på alle tre ledd
```

Ikke fordi det er vist umulig, men fordi ingen avbildning er dokumentert, og fordi
den ene halvparten av det som skulle avbildes (`ρ`) forutsetter en struktur
(volum) som det pre-geometriske nivået ikke har. Det er en dom om dokumentasjonen.

---

## 5. `E_f ∝ −∇S`: konstitutiv lov på effektivt nivå — ikke fundamental

**Dom: konstitutiv/effektiv.** Fem grunner, alle målbare i korpuset:

1. **`∇` krever differensiell struktur.** Operatoren forutsetter en glatt
   mangfoldighet og — for prikk, norm og `|·|` — en metrikk. Kontrakten sier at
   romtid, metrikk og gravitasjon er emergente beskrivelser (§1.3,
   `MCP00_ontologisk_kontrakt_v1.3.md:75`), og den dokumenterer selv at en
   formulering som forutsetter metrikken ikke kan være leddet som viser at
   metrikken er emergent (`:87`). En relasjon som bruker `∇` står derfor på det
   effektive nivået — samme klasse som `ρ = m/V` (§4.1).
2. **Dimensjonen krever en koeffisient som ikke finnes.** `[κ] = M/L²` (§3.2), og
   ingen slik størrelse er innført eller navngitt.
3. **Den er motsagt av en annen modell i samme korpus.** EFC–H sier at i det
   utvidede halo-regimet er `∇S ≠ 0` (`h-model:82`) *samtidig* som
   `E_f ≈ konstant` (`h-model:90`). Er `E_f` proporsjonal med gradienten, kan den
   ikke være konstant når gradienten ikke er null. Konflikt **E5**.
4. **Fortegnet er motsagt av C0-modellen.** Master sier `−∇S` (mot gradienten,
   `efc_master/index.json:30`), mens C0 sier at «regions with strong energy–flow
   **aligned with** entropy gradients carry the highest informational flux»
   (`c0:44`). Alignment er med gradienten, ikke mot. Konflikt **E4**.
5. **Kilden kaller den selv en tilnærming.** «aligns **to leading order** with the
   negative entropy gradient» (`efc_master/index.json:31`) er EFT-språk, ikke
   fundamentutsagn.

**Presisering som må stå:** som skrevet er relasjonen ikke velformet i det hele tatt
(§3.1). Den blander to påstander med hver sin type: en **retningspåstand** (hvilken
vei strømmen går) og en **størrelsespåstand** (skalaren `ρ(1−S)`). Retningspåstanden
er `ASSUMED` — det finnes ingen deklarert lov og ingen koeffisient. Størrelsespåstanden
er `DEFINED` (`notation:32`). Ingen av dem er `DERIVED`.

---

## 6. Oppdateringsrekken `S → ρ → E_f → R → c_eff`: numerisk sekvens

**Dom: numerisk sekvens — ikke ontologisk rangordning.**

Målt i seksjon F brukes kjeden i **begge** modi: 3 entydig numeriske formuleringer,
4 entydig kausale, og 1 som sier begge deler og derfor ikke telles i noen av bunkene.

| Numerisk (3) | Kausal/ontologisk (4) |
|---|---|
| `notation:81` «6. Canonical Update Ordering» | `flow:9` «causally ordered relationships» |
| `flow:84` «imposes this update order in simulations» | `flow:20` «The causal structure of EFC is:» |
| `flow:120` «update sequence for numerical solvers» | `spec:246` «Primary causal chain:» |
| | `flow:121` «conceptual map for all formal models» |

**Begge (1, ikke talt):** `flow:14` «canonical dependency and update ordering» —
«dependency» kan leses kausalt, «update ordering» numerisk.

Det er ikke en lesefeil: korpuset sier begge deler, på forskjellige steder, om samme
pilrekke.

Som **numerisk sekvens** er kjeden legitim og nødvendig: `E_f = ρ(1−S)` krever `ρ`
og `S` beregnet først, `c_eff = (1+R)^{-1}` krever `R`. Som **ontologisk
rangordning** kolliderer den med kontraktens koprimaritet: kontrakten sier at `S` og
energistrøm er «co-primary, differentiated aspects of a single pre-geometric
potential», og at «neither is primary»
(`MCP00_ontologisk_kontrakt_v1.3.md:40–46, 57`). En rangordning `S → ρ → E_f` setter
`S` foran `E_f`. Det er en annen påstand enn kontraktens, og ingen av dem er utledet
av den andre her.

**Én presisering til, målt:** koblingen `S → ρ` er bare utledet **under
likevektslukkingen** `∇E_f = 0` (`s-model:33,45`; `h-model:62`), som gir
`ρ = E_0/(1−S)`. Uten den lukkingen er `S → ρ` en antakelse, ikke en konsekvens.

---

## 7. Domtabeller

### 7.1 Objekter (eierens dom, gjengitt og presisert)

| Objekt | Status | Hva som bærer status |
|---|---|---|
| `E_f^ont` | **type ikke matematisk fastlagt** | `MCP05-REGELTEST-OG-TYPEREGISTER:42` («åpen»); `MCP00_ontologisk_kontrakt_v1.3.md:57` sier «aspekter», ikke «skalar» |
| `Φ_E^eff` | **definert i eksisterende formalisme** | `notation:32` = `ρ(1−S)` |
| `J_E^eff` | **brukt i flere modeller, ikke utledet fra `E_f^ont`** | T4, T5, T6 — ingen av dem deklarerer vektoren |
| `ρ` | **definert på effektivt nivå; forutsetter volum** | `ρ = m/V`; `notation:32` bruker den |
| `I_0 = γ|E_f·∇S|` | **typefeil under katalogens skalardefinisjon** | `c0:41,52` mot `notation:15–32` |
| Broen mellom de fire | **`UNMAPPED`** | §4 |

### 7.2 Domstabell per forbindelse — én dom per rad

| # | Forbindelse | Dom | Grunnlag (fil:linje) |
|---|---|---|---|
| B1 | `E_f` er skalar i katalogen | `DEFINED` | `notation:15–21` |
| B2 | `E_f = ρ(1−S)` | `DEFINED` | `notation:32`; `spec:72` |
| B3 | `[E_f] = [ρ] = ML⁻³` | `DERIVED` | B2 + `[ρ]`, `[S]=1` |
| B4 | `E_f` som operand i `E_f · ∇S` | `UNMAPPED` | `notation:47`; `c0:41,52` — ingen typet tolkning under B1 |
| B5 | prosakravet om «alignment» (vinkel) i `I_0` | `ASSUMED` | `c0:44,58` — bare prosa, ingen formel |
| B6 | `E_f ∝ −∇S` | `ASSUMED` | `efc_master/index.json:30` — konstitutiv, effektivt nivå |
| B7 | kjeden som numerisk sekvens | `DEFINED` | `notation:81`; `flow:84` |
| B8 | kjeden som ontologisk rangordning | `ASSUMED` | `flow:9,20`; `spec:246` — kolliderer med koprimariteten |
| B9 | `E_f^ont ⟹ ρ` | `UNMAPPED` | §4.1 |
| B10 | `E_f^ont ⟹ Φ_E^eff` | `UNMAPPED` | §4.3 |
| B11 | `E_f^ont ⟹ J_E^eff` | `UNMAPPED` | §4.4 |
| B12 | `Φ_E^eff ⟹ J_E^eff` (internt, effektivt nivå) | `ASSUMED` | ingen konstitutiv lov deklarert |
| B13 | `I_0` som fysisk bro (kognisjon) | `UNMAPPED` | B4 + `[γ]`/`[I_0]` ikke erklært (§8) |

**Fravær av avbildning er en dom om dokumentasjonen, ikke om naturen.** `UNMAPPED`
betyr «ingen avbildning er ført i det inspiserte korpuset». Det betyr ikke at
avbildningen er umulig, og det er ikke en påstand om fysikken.

---

## 8. `I_0`, `γ` og kognisjonsbroen

`I_0` er den eneste størrelsen i korpuset som brukes som bro ut av fysikken — mot
kognisjon (`c0:59`: «foundational measure used for consciousness and cognition
mappings»). Derfor er typefeilen ikke en notasjonsdetalj.

Målt i seksjon G:

- `[I_0]` og `[γ]` er **ikke erklært** i noen av de 22 `.tex`-filene under
  `theory/formal`. `parameters:52` oppgir bare `γ > 0` (fortegn, ikke enhet).
- Høyresiden har **ulik dimensjon avhengig av lesning**: `M/L⁴` i R1 (skalar
  multiplisert med gradient) og `M/(L T³)` i R2 (fluks prikket med gradient).
- `I_0` forekommer i **0** `.py`-filer: formelen har ingen kjørende implementasjon å
  kontrollere mot.

Konsekvensen er ikke at `I_0` er feil i betydningen «motbevist». Konsekvensen er at
`I_0` **ikke kan få `DERIVED`** før operandene, dimensjonene og gyldighetsregimet er
spesifisert — og at den ikke kan dimensjonskontrolleres i det hele tatt slik den står,
fordi `[γ]` og `[I_0]` mangler. Det er en annen dom enn «feil dimensjon», og de to
skal ikke blandes.

**Om kognisjonsbroen:** i `Homo Fluxus`-implementasjonen er `E_f` en **vektor** —
koden sier uttrykkelig «pointwise dot product of vector fields»
(`homo_fluxus…py:92`), og ulikheten er `E_f · ∇Φ_coh > 0` (`:9`). Den broen arver
altså **ikke** katalogens skalartype; den bruker den vektortypen katalogen mangler.
Den er derfor `ASSUMED` som fysisk bro, ikke `DERIVED` — og dette dokumentet sier
ingen ting om kognisjon ut over at operandene ikke er typet.

---

## 9. Reproduksjon

```bash
cd docs/notes/MCP-01/2026-12-06
python3 maal_type_og_bro.py > raautskrift-1.txt
python3 maal_type_og_bro.py > raautskrift-2.txt
sha256sum raautskrift-1.txt raautskrift-2.txt   # identiske
```

Målt: begge kjøringer gir bit-identisk utskrift
(`sha256 7fd6e60ed84f9fba2996cd09469468b8afc8a7362199d6b1985affe0ec1d8bcc`, 434
linjer, `exit=0`); 62/62 siteringer verifisert; ingen avvik. Instrumentet bruker
`git rev-parse --show-toplevel` for å probe roten (stien gjettes ikke), leser ingen
nettressurser, og har ingen tilfeldighet.

Siterte dokumenter med sha256: se `SHA256SUMS.txt` (13 filer, alle reproduserbare fra
`e45c777c`; de to eksterne MCP-dokumentene er hashet med absolutt sti).

**Proveniens for arbeidstreet.** Lesekopien `/opt/agent-work/EFC` sto 3 commits bak
`origin/main` da arbeidet startet (`02afbcac` mot `e45c777c`). Avgrening-vakta nektet
derfor ny gren, som den skal. Overstyringen ble brukt eksplisitt (`VAKT_OVERSTYR=1`,
målt tilstand `0 foran, 0 bak` i det nye treet), og arbeidstreet ble basert på
`origin/main` — ikke på den eldre `HEAD`. De tre mellomliggende commitene rører bare
`docs/notes/MCP-05/2026-12-06/`; ingen av de siterte filene er endret i dem
(`git diff --name-only 02afbcac..e45c777c`).

---

## 10. Hva dette dokumentet ikke sier

- Det sier **ikke** at `E_f` ikke kan typés. Ny fundamental type for `P`, `E_f` og `S`
  krever eierens vedtak (`MCP05-REGELTEST-OG-TYPEREGISTER-20261206.md:105`).
- Det sier **ikke** at `S` ikke er en tilstandsvariabel på EFC-nivå. Det som er målt
  er at ingen avbildning er dokumentert — `UNMAPPED`, ikke «umulig».
- Det foreslår **ingen** nye ligninger, ingen ny koeffisient og ingen ny type.
  Kandidatene i §3.2 er regnet for å vise at familien ikke er entydig; ingen av dem
  er adoptert.
- Det endrer **ingen** frosne kilder. `E_f^ont`, `Φ_E^eff` og `J_E^eff` er
  arbeidsnavn og føres ikke inn i korpuset.
- Det sier ingen ting om hvorvidt EFC er riktig eller gal. En formel kan ikke få
  `DERIVED` før den er matematisk velformet, og `I_0` er ikke det i den katalogen
  den står i.

---

## Vedlegg A — siterte filer med sha256

| Fil (repo, `e45c777c`) | sha256 |
|---|---|
| `theory/formal/notation/index.tex` | `bf8f8c618748c35b…` |
| `theory/formal/efc-c0-model/index.tex` | `8f69dc2e4ed51089…` |
| `theory/formal/efc-formal-spec/index.tex` | `c9dd0e449e625e64…` |
| `theory/formal/efc-h-model/index.tex` | `79e45459f305afd4…` |
| `theory/formal/efc-flow-diagram/index.tex` | `562fa8fda1c3f6fc…` |
| `theory/formal/parameters/index.tex` | `3f381bfe905990c9…` |
| `docs/papers/efc/efc_master/index.json` | `64175ead9e1ea52e…` |
| `docs/papers/efc/efc_master_v1/src/efc_master_v1.py` | `aad9f4992c597fe6…` |
| `docs/papers/efc/EFC-R-SPARC/src/efc_r_sparc.py` | `14590c7c5e45adf4…` |
| `…/EFC-Energy-Flow-as-the-Fundamental-Dynamic-of-the-Universe/src/fundamental_dynamic.py` | `d1796fe1db976f2e…` |
| `…/Homo Fluxus A Thermodynamic Framework/src/homo_fluxus_a_thermodynamic_framework.py` | `2ac966f38146b2ad…` |
| `MCP00_ontologisk_kontrakt_v1.3.md` (ekstern, frosset) | `d8f9e5709e73799c…` |
| `MCP05-REGELTEST-OG-TYPEREGISTER-20261206.md` (ekstern) | `bffef7d2793e78eb…` |

Fullstendige hasher, verbatim linjer og verifiseringsstatus per sitering:
`raautskrift-Ef-type-20261206.txt`, seksjon A.

---

## Vedlegg B — de sju konfliktparene (målt, seksjon E)

| # | Slag | A | B |
|---|---|---|---|
| E1 | TYPE | `notation:32` skalar | `c0:41` prikkoperand |
| E2 | TYPE | `notation:32` skalar | `efc_master:30` proporsjonal med gradient |
| E3 | TYPE+DIM | `efc_master:31` «scalar … field» | `fundamental_dynamic.py:17` vektor, `W/m²` |
| E4 | TEGN | `efc_master:30` `−∇S` (mot) | `c0:44` «aligned with» (med) |
| E5 | STRUKTUR | `efc_master:30` proporsjonal | `h-model:82,90` `E_f ≈ konst` ved `∇S ≠ 0` |
| E6 | DIM | `spec:197` `E_f > R` | `notation:42` `R` dimensjonsløs (`ML⁻³` mot `1`) |
| E7 | DIM | `spec:172` `dρ/dt ∝ E_f − R` | `notation:42` `R` dimensjonsløs |

E5 er en konflikt mellom to modellutsagn, ikke en måling. E6/E7 rammer det effektive
nivået selv: de sier ikke noe om ontologien, men de viser at heller ikke det effektive
nivået er entydig typet slik det står.
