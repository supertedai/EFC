# MCP-01/02 — T1–T4: uavhengig kontroll av høyereordens relasjoner, looper og celler

**Kort:** `t_f1cfb3ee` (board `morten`) · **Utført av:** researcher · **Dato:** 2026-12-08
**Type:** uavhengig reproduksjon + proof-check + eksakt rasjonell regning. **Ingen** ny lov,
intet nytt primitiv, ingen metrikk, ingen ratekobling, ingen endring av frosset `W` i noen bane,
ingen repo-skriving, ingen kanonendring. P4d.3, E2/E3 og Gate 1 forblir lukket; MCP02/03/04 er
ikke frigitt.

**Statusord:** `SOURCE-STATED` / `DERIVED` / `MÅLT` / `ASSUMED` / `UNMAPPED` / `REPRESENTASJONSVALG`.
`VERIFIED` brukes **ikke** (R34): ingen ekstern part har kjørt koden min i denne økten.

---

## 0. Kilder (pinnet) og domsoversikt

| Kilde | Identifikator | Hash |
|---|---|---|
| GPT-tests + mandat (DATA) | efc-bank rådok `f47a552a-72db-4c16-adb7-2fd1f8cab62e` | `content_hash` `89935fa7e38040b92b16fe9059be8977014c710e7d3fbac7d34161007b5726c9` |
| Syntese (DATA) | efc-bank rådok `db1ca85b-277b-415c-927e-0665f658f559` | `content_hash` `63ee1cbabe6e342e249f1df07c17c3ca4632ea74089622e0cdb8fbe73e2aff58` |
| Arkivert P4d.2c-tekst | `/home/morten/hermes-filer/MCP01-EFC-NATIVE-P4D2C-2026-12-08.md`, 251 linjer, 25 285 B | `d30a043e953bd6aada1a38e315c0db28e978874765ccf5f81302e503b47ab318` |
| Addendum 2 (synkron lov, KL-identitet) | `MCP01-EFC-NATIVE-P4D2C-ADDENDUM-2-2026-12-08.md`, 118 linjer | `c7cd1a4e1001ddcad8914cca2bb494b6c045227424ecfe86e2b4b75739f8ee8e` |
| P4d.2e-teksten (nådd via søsterkortets kildeoppgave) | `MCP01-EFC-NATIVE-P4D2D-ADDENDUM-2026-12-08.md` | `37a8854dc205513bd355d47f4eb7a6b4173de51be342a6190c9f5c4cdc046a15` |

Alle fire innhold er **lest**, ikke referert. Linjehenvisningene i mandatet (§§1,3; linje 56, 159, 251)
ble slått opp med `read_file` mot filen over: linje 56 = «Ett steg»-avsnittet om `Cov q`, linje 159 =
punkt 1 i lukkedommen om minimal sufficient statistikk, linje 251 = sammendraget. De stemmer (R19).

**Dom per påstand** (detaljer i §2–§5):

| # | Påstand | Dom |
|---|---|---|
| T1-1 | familien `W_b=(b_1..b_m,1)`, `q0`, `p0^±` er veldefinert | **ACCEPT** |
| T1-2 | frosset **synkron** oppdatering | **ACCEPT** (samsvarer med addendum 2 §2) |
| T1-3 | ved `n=0` er alle momenter av grad `< m` like, fullt moment ulikt | **ACCEPT** |
| T1-4 | eksakt test for alle `I`, `n`, null avvik, `m=2..5` | **ACCEPT** (utvidet: `m=2..5` med `n≤2m+2`, `m=6` med `n≤6`) |
| T1-5 | første forskjell i `W_eff` ved `n=m−1` | **ACCEPT** |
| T1-6 | første forskjell i `q` ved `n=m` | **ACCEPT** |
| T1-7 | parentesen «(m2:1/2; m3:2/3; m4:3/4; m5:4/5)» | **REVISE** — ingen identifiserbar referent |
| T1-8 | m=3-tallene `n=0..4` | **ACCEPT** — alle reprodusert eksakt |
| T1-9 | «pairs 7/24 vs 23/72» ved `n=1`, m=3 | **ACCEPT** (eksakt) |
| T1-10 | q-notasjonen skifter betydning mellom `n=2` og `n=3` | **REVISE** (presentasjon) |
| T1-11 | analytisk kandidat for vilkårlig `m` | **REVISE** på skissen; konklusjonen **ACCEPT** med eget bevis + lukket form |
| T1-12 | ingen påstand om fysiske flater/emergens | **ACCEPT** |
| T2-1 | uniform stasjonær, escape 2, kanttrafikk 1/2 | **ACCEPT** (eksakt) |
| T2-2 | netto strøm 0 mot 1/4 | **ACCEPT** (eksakt) |
| T2-3 | entropiproduksjon 0 mot `ln 3` | **ACCEPT** (målt til 1e-59 fra `ln 3`) |
| T2-4 | «ulike rettede lover, ikke same-law-moteksempel» | **ACCEPT** — og det er den avgjørende innrammingen |
| T3-1 | C4 mot fylt 2-celle: samme 1-skjelett, `β₁=1` mot 0 | **ACCEPT** (eksakt) |
| T3-2 | `B1 B2 = 0` | **ACCEPT** (eksakt) |
| T3-3 | `B1` ≠ `W_inc` | **ACCEPT**, koblingen er `UNMAPPED` |
| T3-4 | `j=k·c` og `j=0` gir samme nodalbalanse | **ACCEPT** (eksakt, alle `k`) |
| T3-5 | gradientstrøm `j=B1^Tφ` har null sirkulasjon | **ACCEPT** (eksakt) |
| T3-6 | frosset lov tillater ikke sirkulasjon rundt sykler i støtten (0/1-`W`) | **DERIVED** (min tilføyelse; målt på referansen) |
| T3-7 | celleobservabel: avledbar eller informativ? | **ikke avledbar** = ACCEPT; **null dynamisk informasjon** = MÅLT; «kreves som bærer» = **REJECT** |
| T4-1 | `A`, `B`, `A+B`, kansellering av felles kant | **ACCEPT** (eksakt) |
| T4-2 | `B1A=B1B=B1(A+B)=0` | **ACCEPT** (eksakt) |
| T4-3 | rapportert feilmodus (håndkodet kant vendt) | **ACCEPT** — reprodusert som mutasjonstest |
| T4-4 | algebraisk komposisjon, ikke fysisk bevaring/makrolukking | **ACCEPT**, skjerpet |

---

## 1. Port null — hva dette er, og hva det ikke er

**Spørsmålet:** reproduserer de fire GPT-testene eksakt, og holder resonnementene for vilkårlig `m`?

**Objektene, tre atskilte:**
1. **`U_mod`-algebraen** `p,q,W` med den frosne bindingsloven (T1). Ingen fysikk, ingen geometri.
2. **En CTMC-referansefiksering** (T2) — en *annen* modell, valgt fordi den viser en
   ikke-identifiserbarhet, ikke fordi den er EFC.
3. **Kjedekompleksalgebra** (T3, T4) — `B1`, `B2`, homologi. Ren lineær algebra over `Z`.

**Forklaringsretning:** EFC-native (`efc-premise-default`, MCP-00 v1.3). EF og S er co-primære;
ingen geometri-først-ramme, ingen ΛCDM-sammenligning, og **ingen** av de tre objektene gir en
fysisk identifikasjon. Det er ikke fordi det ville være uønsket, men fordi ingen av dem har en
dokumentert kobling til EFCs mekanisme (`UNMAPPED`, R3/R4).

**Hva dette ikke er:** ikke en ny lov, ikke et nytt primitiv, ikke en metrikk, ikke en ratekobling,
ikke en frigivelse av P4d.3/E2/E3/Gate1/MCP02-04, ikke en endring av frosset `W`, ikke en
litteraturdom (nyhet er **ikke** vurdert — ingen litteratur er konsultert, jf. mandatet).

---

## 2. T1 — paritetsfamilien

### 2.1 Objektet, slik det er definert i kilden

```
W_b = (b_1,...,b_m,1),  b ∈ {0,1}^m          (2^m × (m+1), binær, siste kolonne universal)
q0  = (1/(2m),...,1/(2m),1/2)                 (m+1 komponenter)
p0^±(b) = 2^{-m}(1 ± ½(-1)^{|b|})             (full støtte, strengt positiv)
frosset SYNKRON lov:  Φ = pᵀWq ,  p'_i = p_i (Wq)_i/Φ ,  q'_j = q_j (W^Tp)_j/Φ
                      (begge fra GAMMEL p,q, samme Φ)
```

At loven er synkron er ikke en detalj: addendum 2 §2 viser at det arkiverte monotonibeviset i §3.1
brukte en **sekvensiell** (Gauss–Seidel) komposisjon. Jeg har derfor implementert den synkrone
loven, med `Φ = p_nᵀWq_n` og begge oppdateringene fra `(p_n,q_n)`.

### 2.2 Resultat, eksakt (`m=2..6`)

`D8` i koden: monomibasis av grad `≤ m` har rang `2^m` for alle testede `m` (4, 8, 16, 32, 64) —
dvs. momenttårnet lukker først ved **hele fordelingen**. Det er en egenskap ved familien (radene
er hele kuben), ikke et resultat om dynamikk.

Første `n` der momenter av grad `k` skiller de to armene (`+` mot `−`):

| `m` | k=1 | k=2 | k=3 | k=4 | k=5 | k=6 | `q` først | `Φ` først |
|---|---|---|---|---|---|---|---|---|
| 2 | 1 | 0 | – | – | – | – | 2 | 1 |
| 3 | 2 | 1 | 0 | – | – | – | 3 | 2 |
| 4 | 3 | 2 | 1 | 0 | – | – | 4 | 3 |
| 5 | 4 | 3 | 2 | 1 | 0 | – | 5 | 4 |
| 6 | 5 | 4 | 3 | 2 | 1 | 0 | 6 | 5 |

Mønsteret er **diagonalen `k+n=m`**, uten unntak: `D3`-brudd (likevel ulik når `k+n<m`) = **0**
i alle celler — for `m=2..5` med `n ≤ 2m+2`, for `m=6` med `n ≤ 6`, alle delmengder `I`, begge armer.

Verdier ved første forskjell (eksakt, `t1d_output.txt`):

| `m` | `W_eff` ved `n=m−1`: `+` / `−` | `Φ_{m−1}`: `+` / `−` | `q_1` ved `n=m`: `+` / `−` |
|---|---|---|---|
| 2 | `5/8` / `13/24` | `7/8` / `61/72` | `5/42` / `13/122` |
| 3 | `7/12` / `163/276` | `251/276` / `5783/6348` | `35/753` / `815/17349` |
| 4 | `41763/72032` / `41737/72032` | `153093601/162144032` / `153085827/162144032` | `12487137/612374404` / `12479363/612343308` |
| 5 | `1599241/2803860` / `1599269/2803860` | `760250530651/786163089960` / `760251132959/786163089960` | `34401273151/3801252653255` / `34401875459/3801255664795` |

Fortegnet på `W_eff`-differansen ved `n=m−1` alternerer: `+1/12`, `−1/138`, `+13/36016`, `−7/700965`
for `m=2,3,4,5` og er positiv for `m=6` — dvs. `(−1)^m`, som følger av teoremet i §2.4.

### 2.3 GPT-tallene for `m=3` — alle reprodusert eksakt

| `n` | størrelse | kildens verdi | min verdi | lik |
|---|---|---|---|---|
| 0 | førstemoment | `1/2` / `1/2` | `1/2` / `1/2` | ✓ |
| 0 | parmoment | `1/4` / `1/4` | `1/4` / `1/4` | ✓ |
| 0 | trippelmoment | `1/16` / `3/16` | `1/16` / `3/16` | ✓ |
| 0 | `Φ` | `3/4` / `3/4` | `3/4` / `3/4` | ✓ |
| 1 | førstemoment | `5/9` / `5/9` | `5/9` / `5/9` | ✓ |
| 1 | parmoment | `7/24` / `23/72` | `7/24` / `23/72` | ✓ |
| 1 | `q_1`, `q_U` | `1/9`, `2/3` | `1/9`, `2/3` | ✓ |
| 1 | `Φ` | `23/27` / `23/27` | `23/27` / `23/27` | ✓ |
| 2 | førstemoment | `7/12` / `163/276` | `7/12` / `163/276` | ✓ |
| 2 | `q_1`, `q_U` | `5/69`, `18/23` | `5/69`, `18/23` | ✓ |
| 2 | `Φ` | `251/276` / `5783/6348` | `251/276` / `5783/6348` | ✓ |
| 3 | førstemoment | `10369/17319` / `10627/17349` | `10369/17319` / `10627/17349` | ✓ |
| 3 | `q_1` begge armer | `35/753` / `815/17349` | `35/753` / `815/17349` | ✓ |
| 4 | førstemoment | `7481237/12311457` / `178242283/284552511` | samme | ✓ |

**Ingen av tallene er feil.** To presiseringer (REVISE, ikke feil):

* **T1-10 (notasjon).** Ved `n=1,2` er q-paret `(q_1, q_U)` i `+`-armen; ved `n=3` er det
  `(q_1^{+}, q_1^{-})`. Notasjonen skifter uten at kilden sier det. Tallene er riktige i begge
  lesninger; det er merkelappen som må skilles.
* **T1-7 (parentesen).** «(m2:1/2; m3:2/3; m4:3/4; m5:4/5)» = `(m−1)/m` har **ingen entydig
  referent**. Jeg søkte uttømmende over `Φ_n`, `q_1`, `q_U`, `1−Φ_n` og førstemomentet, begge
  armer, `n ≤ m+1`, for `m=2..5`: treffene er innbyrdes ulike størrelser (`q_U` ved `n=0`,
  `q_U` ved `n=1`, `Φ_0`), og for `m=5` finnes **ingen** treff. Parentesen må enten strykes eller
  få en definisjon. Den bærer ingen av konklusjonene.

### 2.4 Uavhengig bevis for vilkårlig `m`

Kildens skisse er **ikke gyldig som skrevet** (T1-11, REVISE). Den sier at paritetsperturbasjonen
er ortogonal mot hvert multilineære monom av grad `<m`, og slutter induktivt. Men den objektive
mengden er `h·R_n`, ikke `h`: `R_n = Π_{t<n} r_t` er av grad `n`, og `h·m_I·R_n` er ikke null for
`|I|<m` bare fordi `⟨h m_I⟩=0`. Beviset må føres på karakterene. Her er det, uavhengig:

**Lemma 1 (ortogonalitet).** La `f` være multilineær av grad `≤ n` på `{0,1}^m`, og `I ⊆ [m]` med
`|I| = k`, `k+n < m`. Da er

```
Σ_{b∈{0,1}^m} (-1)^{|b|} f(b) Π_{i∈I} b_i = 0.
```

*Bevis.* Sett `y_i = 1−2b_i ∈ {±1}`, så `b_i = (1−y_i)/2` og `(-1)^{|b|} = Π_i y_i`. Skriv
`g(y) = Π_{i∉I} y_i · Π_{i∈I}(y_i−1)/2 · f((1−y)/2)`, multilineær i `y` (bruk `y_i²=1`).
Over `{±1}^m` er `Σ_y Π_{i∈S} y_i = 2^m` når `S=∅` og `0` ellers, så summen er `2^m` ganger
konstantleddet i `y`-basisen. Konstantleddet krever at alle `i∉I` (som tvinger lineærleddet `y_i`)
nulles av `f`, altså at `f` bidrar med minst `m−k` faktorer av grad `1` — umulig når `n < m−k`. ∎

**Lemma 2 (toppkoeffisienten).** `R_n = Π_{t<n}(q_{U,t} + Σ_j b_j q_{j,t})`. Med `χ_j = 1−2b_j` er
`r_t = (q_{U,t} + ½Σ_j q_{j,t}) − ½Σ_j q_{j,t}χ_j`. For `|S| = n` er koeffisienten

```
R̂_n(S) = (-½)^n · P_n(S),      P_n(S) = Σ_{σ: bijeksjon {0..n−1}→S} Π_t q_{σ(t),t} > 0
```

(all `q>0`), så `R̂_n(S) ≠ 0` med fortegn `(−1)^n`.

**Teorem.** For `p_n^σ = p_0^σ R_n/Z_n`, `Z_n = Π_{t<n}Φ_t` (felles for `σ=±` når `n ≤ m−1`):
for `1 ≤ k ≤ m`, `n = m−k`, `|I| = k`:

```
E_+[Π_{i∈I} b_i] − E_-[Π_{i∈I} b_i] = 2ε · (−1)^m · P_n([m]\\I) / Z_n ,   ε = 2^{-(m+1)}.
```

*Bevis.* `p_0^+ − p_0^- = 2ε·h`. Lemma 1 + 2 gir `Σ_b h m_I R_n = 2^n(−1)^k R̂_n([m]\\I)
= (−1)^{k+n}P_n([m]\\I) = (−1)^m P_n([m]\\I)`. Divider med `Z_n`. ∎

**Konsekvenser, alle målt eksakt (`t1e_output.txt`):**

* `D ≠ 0` for **alle** `k≥1`, `n=m−k`: differansen er ikke bare «en forskjell», den er strengt
  ulik null, med fortegn `(−1)^m` felles for alle `I` av samme grad. Kildens «signs equal across
  coordinates» er **riktig**.
* `|D|` er **ikke** generelt lik over `I`: den er `P_n([m]\\I)`, som avhenger av `S`. Likheten
  inntreffer fordi `q_t` er koordinatsymmetrisk (initialbetingelsen er symmetrisk under
  permutasjon av de `m` kolonnene, og loven bevarer den). Målt: med standard `q0` er `|D|` felles
  for alle `I` i alle grader (`m=2..6`); med asymmetrisk `q0` for `m=4` varierer `|D|`
  (`1/20, 1/40, 1/80` ved `k=3`) mens fortegnet er entydig. **Dette er en skjerpelse, ikke en
  innvending:** kildens påstand om fortegn står; en påstand om likt belegg ville ikke stått uten
  symmetrien.
* `q` er felles for `n ≤ m−1` og skiller seg først ved `n=m`; `Φ` er felles for `n ≤ m−2` og
  skiller seg ved `n=m−1`. Kildens «normalization histories common through `n≤m−2`» er riktig for
  `Φ`; for `q` er grensen `n≤m−1`.
* Robusthet mot `q0` (T1c): mønsteret `k+n=m`, `q` ved `n=m`, `Φ` ved `n=m−1` holder for
  `q0=(1/2m,…,1/2)`, `q0` uniform `1/(m+1)` og en asymmetrisk `q0`, for `m=2,3,4`. Teoremet
  krever bare `q>0`.

### 2.5 Kjent resultat mot faktisk tillegg

**Kjent (og reprodusert her, ikke tillegg):**

* Paritet er ortogonal mot monomier av lavere grad på kuben — elementær Fourier/karakter-fakta.
* `m=2` i familien **er** det arkiverte 4-atom-tilfellet (P4d.2c §1.1–1.2): monomibasis
  `{1,x,y,xy}` har rang **4**, og momentkartet er en bijeksjon (rekonstruksjon eksakt, begge
  testfordelinger). Det er samme objektfamilie, ikke et nytt et.
* `Φ`-monotonien for den synkrone loven (addendum 2 §3, KL-identitet) er ikke testet på nytt her;
  jeg bruker den bare som bakgrunn for at `Z_n` er veldefinert og positiv.

**Tillegg (relativt til den arkiverte teksten; nyhet mot litteraturen er IKKE vurdert):**

1. **Diagonalloven `k+n=m`** som *dynamisk* utsagn, med `q`/`Φ`-etterslepet (`n=m` / `n=m−1`),
   verifisert eksakt for `m=2..6` og bevist i §2.4.
2. **Den lukkede formen** `D = 2ε(−1)^m P_n([m]\\I)/Z_n` med `P_n(S)>0`. Kilden gir ingen form;
   den gir en kvalitativ skisse. Formen er verifisert eksakt for alle `I` og alle `n≤m−1`, `m≤6`.
3. **Skjerpelsen om `|D|`:** likt belegg over `I` er en *symmetri*-konsekvens, ikke en generell
   egenskap. Det er en presisering som gjør påstanden testbar der den ellers ville blitt lest som
   generell.
4. **Momenthierarkiet sammenholdt:** i denne familien lukker momenttårnet ved grad `m` (rang `2^m`),
   altså ved *hele* fordelingen — det er en bijeksjon, ikke en reduksjon. P4d.2c §1.2s konklusjon
   («momentkartet er en re-parameterisering») generaliserer dermed til alle `m`, og den interessante
   strukturen er ikke dimensjonen, men *når* paritetsforskjellen blir synlig. Det er samme
   konklusjon som den frosne linjen, anvendt på en ny familie — ikke et brudd med den.

---

## 3. T2 — fire-noders ring-CTMC (referanse, ikke EFC)

```
Q: 0→1 og 1→2 og 2→3 og 3→0 med rate c ;  motsatt vei med rate cc ;  escape = c+cc
```

| Størrelse | `(c,cc)=(1,1)` | `(c,cc)=(3/2,1/2)` | lik? |
|---|---|---|---|
| stasjonær `π` | `(1/4,1/4,1/4,1/4)` | `(1/4,1/4,1/4,1/4)` | **ja** |
| escape per node | 2 | 2 | **ja** |
| udempet kanttrafikk | `1/2` per kant | `1/2` per kant | **ja** |
| netto strøm per kant | `0` | `1/4` | **nei** |
| entropiproduksjon `σ` | `0` | `1.098612288668109691…` | **nei** |

`σ` er regnet med eksakt `π` og `Decimal`-`ln` (60 sifre): målt verdi avviker fra `ln 3` med
`1e-59`, og fra den lukkede formen `(c−cc)·ln(c/cc)` med `1e-59`. Syklusaffiniteten per kant er
`ln(c/cc) = ln 3`, og `σ = Σ_e J_e A_e = 4·(1/4)·ln 3 = ln 3` — den affine dekomposisjonen holder
eksakt. Enheter: `k_B` per enhet modelltid, stokastisk-termodynamisk konvensjon (**ikke** EFCs `S`).

**Dom: ACCEPT.** Og innrammingen er den viktige: de to kjedesystemene har **ulike generatorer**.
Det som vises er at *opphold + udempet trafikk ikke identifiserer sirkulasjon* — ikke at to like
lover gir ulik atferd. Kilden sier dette selv, og det er den eneste lesningen som er holdbar.
Kjent stoff (Kolmogorov-kriteriet, syklusaffinitet; Altaner et al. er nevnt i syntesen, ikke
kontrollert her). **Ingen** rate, fluks eller kobling kan leses ut av dette for EFC.

---

## 4. T3 — C4 mot fylt 2-celle

### 4.1 Det eksakte objektet

Alle `B`-matriser er bygget **programmatisk fra kantlister** (ikke håndkodet), med `−1` ved hale og
`+1` ved hode. For C4 (`e = 0→1, 1→2, 2→3, 3→0`):

```
B1 = [[-1,0,0,1],[1,-1,0,0],[0,1,-1,0],[0,0,1,-1]]       rang 3, dim ker = 1
c  = (1,1,1,1):  B1 c = 0                                 (sykkelrommet)
B2 = (1,1,1,1)ᵀ for den fylte cellen:  B1 B2 = 0          (∂∂ = 0, eksakt)
β₁(C4) = 1 ;  β₁(fylt) = 0 ;  χ = 4−4+0 = 0 mot 4−4+1 = 1
```

**T3-1 ACCEPT:** 1-skjelettet er identisk (samme hjørner, kanter, `B1`) og `β₁` er likevel ulik.
Derfor er `β₁`/`H₁` **ikke** en funksjon av 1-skjelettet.

### 4.2 `B1` er ikke `W_inc`

`B1` er `4×4`, har negative innganger, radene er **geometriske hjørner**, og den er orientert.
`W_inc` er `5×3`, ikke-negativ, radene er **modellmønstre** i bindingsloven. Ingen mapping er gitt
mellom dem — verken i den frosne teksten eller i kilden. **Koblingen er `UNMAPPED`** (R3/R14), og
det er et funn om de inspiserte kildene, ikke en påstand om at koblingen er umulig.

### 4.3 Topologisk sykel mot dynamisk feedback

* `j = k·c` gir `B1 j = 0` for **alle** `k` (målt for `k = 0, 1, 5, −3/7`). Nodalbalanse alene
  skiller altså ikke en ren sirkulasjon fra null strøm. **ACCEPT.**
* `j = B1^Tφ` gir `cᵀj = (B1c)ᵀφ = 0` eksakt for alle `φ` (målt for `φ=(3,−2,5,1)`). En
  gradientstrøm har null sirkulasjon. **ACCEPT.**
* **Min tilføyelse (T3-6, DERIVED + MÅLT).** For den frosne loven er koblingen
  `J_ij = p_i q_j W_ij/Φ`, og for en alternerende 4-sykel `(i,j,k,l)` er

  ```
  (J_ij J_kl)/(J_il J_kj) = (W_ij W_kl)/(W_il W_kj)
  ```

  `p, q, Φ` kansellerer **eksakt**. For `0/1-W` er alle fire faktorene `1` når sykelen finnes i
  støtten, så affiniteten er `0` (Kolmogorov). Målt på den frosne 5×3-referansen: **7 sykler i
  støtten, 0 med affinitet ≠ 1.** Den frigitte loven (0/1-`W`) bærer altså **ingen** sirkulasjon
  rundt sykler i sin egen koblingsstruktur. Sirkulasjon ville krevd enten en kontinuerlig `W` med
  multiplikativ ubalanse (som ikke er begrunnet noe sted) eller en egen strøm-/ratelov (E2/E3,
  ikke frigitt). Dette er det presise innholdet i «topologisk sykel ≠ dynamisk feedback».

### 4.4 Er celleobservabelen avledbar, eller tilfører den informasjon?

Tre svar, som må holdes atskilt (R35):

1. **Avledbar fra 1-skjelettet: NEI** (bevist av paret i §4.1, eksakt). Det er en strukturell
   observabel som ikke er en funksjon av grafdataene.
2. **Informasjon om dynamikken: NULL** (MÅLT). Den frosne lovens tilstand er `(p,q,W)`; for de to
   kompleksene er `(p,q,W)` identisk når 1-skjelettet er identisk. Da er `C∘T` identisk, og
   cellevariabelen endrer ingen bane. Det finnes ingen projeksjon `C` og ingen redusert dynamikk
   `T̄` å commutere med, fordi ingen av dem er definert på celler — spørsmålet er `UNMAPPED`,
   ikke falsifisert.
3. **Strukturell informasjon: JA, men bare som foreskrevet input.** `β₁` er først bestemt når
   *hvilke* sykler som er fylte er valgt; valget er ikke utledet av noe i den frigitte strukturen.

**Dom:** «celleobservabel er ikke avledbar» = **ACCEPT**. «celleobservabel kreves som selvstendig
bærer» = **REJECT** — den er ikke demonstrert, og under den frigitte loven er den dynamisk inert.
Mandalens null («tilsynelatende forbedring krever foreskrevet topologi») **bekreftes**, og det er
et negativt resultat om representasjonen, ikke om EFC-ontologien (R13).

---

## 5. T4 — to orienterte naboceller

Kanter i rekkefølge `0→1, 1→2, 2→3, 3→0, 1→4, 4→5, 5→2`; `B1` er `6×7` og bygget fra kantlisten:

```
A    = (1, 1, 1, 1, 0, 0, 0)          celle 1: 0-1-2-3
B    = (0,-1, 0, 0, 1, 1, 1)          celle 2: 2-1-4-5-2  (felles kant 1→2 motsatt)
A+B  = (1, 0, 1, 1, 1, 1, 1)          felles kant kansellerer
B1 A = B1 B = B1(A+B) = 0             eksakt, alle komponenter 0
rang B1 = 5, dim ker B1 = 2, rang B2 = 2, H₁ = 0
```

**T4-1/T4-2 ACCEPT** (eksakt). **T4-3 ACCEPT:** mutasjonskontrollen — å vende siste kant i `B1` —
gir `B1B = (0,0,−2,0,0,2) ≠ 0`. Divergenssjekken har altså tenner, og kildens rapporterte feilmodus
(«håndkodet insidens med siste kant vendt, avslørt av ikke-null divergens») er reprodusert som
*positiv* kontroll på at testen virker.

**T4-4 (skjerpet).** `B1B2 = 0` holder for **vilkårlige** koeffisienter på cellene (målt for
`λ = (0,0)`, `(7,−13/5)`, `(1,1)`) — det er identiteten `∂∂=0`, ikke en bevaringslov. Den sier
ingenting om hvilke cellestrømmer som er fysisk tillatt, og gir ingen autonom makrolov. To
presiseringer:

* I det fylte to-celle-komplekset er `H₁=0`, så **enhver** divergensfri strøm er en cellestrøm, og
  dekomposisjonen er entydig. I C4 er `H₁=1`, så dekomposisjonen er **ikke** entydig — en
  harmonisk komponent kan legges til uten å endre nodalbalansen.
* Ingen av delene er en makrolukking. Autonomi krever `C∘T = T̄∘C` med `dim C < dim X` (P4d.2c §1),
  og det er ikke vist — og kan ikke vises uten en rate-/strømlov som ikke er frigitt.

---

## 6. Kjøremiljø og reproduserbarhet

| | |
|---|---|
| Miljø | docker-backend for Hermes, `Linux 7.0.0-44-generic #44-Ubuntu x86_64` |
| Python | `3.11.15 (GCC 14.2.0)` |
| Biblioteker | **kun stdlib** (`fractions`, `decimal`, `itertools`) — `numpy` finnes men er **ikke** brukt, `sympy` finnes ikke |
| Determinisme | ingen RNG, ingen klokke, ingen nettverk, ingen miljøavhengighet |
| Kjøretid | T1 2,17 s · T1b 0,18 s · T1c 0,18 s · T1d 0,28 s · T1e 0,80 s · T2–T4 0,05 s |
| Repo | `/opt/agent-work/EFC` urørt: `git status --porcelain -uall` tom etter kjøring |
| Data ut av bankene | ingen — bare lesing fra `efc`-banken og lokale filer |

Filer (alle i kortets arbeidsområde, `sha256` i `hashes.txt`):

| Fil | Innhold |
|---|---|
| `t1_paritet.py` | T1: familien, eksakt oppdatering, D1–D8, GPT-tallene |
| `t1b_oppklaring.py` | T1: parentesen `(m−1)/m` + arkivert m=2-algebra |
| `t1c_q0_robusthet.py` | T1: `q0`-robusthet |
| `t1d_tabell.py` | T1: eksakte verdier ved første forskjell |
| `t1e_lukket_form.py` | T1: lukket form + asymmetrisk `q0` |
| `t2_t3_t4.py` | T2, T3, T4 |
| `*_output.txt` | rå utskrift fra hver kjøring |

Kjør: `python3 <fil>.py` i arbeidsområdet. Ingen argumenter, ingen seeds, ingen tilstand.

---

## 7. Blokkeringer og forbehold

1. **Ingen blokkering for T1–T4.** Mandatet krevde ingen ny fysikk og ingen tilgang jeg mangler.
2. **Koblingskortene er ikke nåbare herfra.** `kanban_show` på `t_0af63cc2` (P4d.2c) og
   `t_09583a33` (P4d.2e) svarer «task not found» fra denne pinnede tavlen
   (`/opt/hermes-tavle/kanban/boards/morten/kanban.db`). Resultatet er derfor knyttet til dem
   **ved referanse** i dette dokumentet og i kommentaren på eget kort, uten at deres status er
   endret — jeg kan ikke skrive i en tråd jeg ikke når.
3. **Ingen litteratur er konsultert.** Nyhet er ikke vurdert, i tråd med mandatet. DEC/Hirani og
   Altaner et al. er oppgitt i kilden; jeg har ikke kontrollert DOI-ene og gjør ingen påstand om
   dem utover at de er oppgitt.
4. **`Φ`-monotonien er ikke re-testet.** Jeg bruker den bare som bakgrunn (`Z_n` veldefinert).
   Søsterkortet `t_02e7e49f` håndterer tellelemmaet/konvergensen; ingen duplisering er gjort.
5. **`VERIFIED` brukes ikke.** Ingen ekstern part har kjørt koden. Alt er `DERIVED`/`MÅLT` i denne
   økten eller kildeklassifisert.

---

## 8. Statusklassifisering

| Element | Status |
|---|---|
| Familien `W_b`, `p0^±`, `q0` veldefinert (sum 1, positiv) | `DERIVED` (målt eksakt) |
| Diagonalloven `k+n=m`, `m=2..6` | `DERIVED` + `MÅLT` |
| Lemma 1, Lemma 2, teoremet, lukket form | `DERIVED` (bevis i §2.4; eksakt verifisert) |
| `|D|` likt over `I` kun ved koordinatsymmetri | `DERIVED` + `MÅLT` (asymmetrisk `q0`) |
| GPT-tallene for m=3 | `MÅLT` — alle reprodusert eksakt |
| Parentesen `(m−1)/m` | `UNMAPPED` — ingen referent funnet |
| CTMC: `π`, trafikk, strøm, `σ` | `MÅLT` (eksakt, `σ = ln3` til 1e-59) |
| `β₁=1/0`, `B1B2=0`, kansellering | `DERIVED` + `MÅLT` (eksakt heltallsregning) |
| `B1` vs `W_inc` | `UNMAPPED` — ingen mapping gitt |
| Frosset lovs syklusaffinitet = 0 for 0/1-`W` | `DERIVED` + `MÅLT` (7/7 sykler) |
| Celleobservabel: ikke avledbar / null dynamisk info | `DERIVED` / `MÅLT` |
| «Celleprimitiv kreves» | **REJECT** — ikke demonstrert, dynamisk inert under frigitt lov |
| Ny fysikk, primitiv, metrikk, ratekobling, `W`-endring | **ikke gjort** |
| P4d.3, E2/E3, Gate 1, MCP02/03/04 | **fortsatt lukket** |

**Samlet dom.** T1 holder eksakt, også utover `m=5`, og beviset kan føres for vilkårlig `m` — men
ikke med kildens skisse; den må erstattes av karakterargumentet i §2.4. To tekstlige forhold må
rettes før notatet kan siteres (parentesen og q-notasjonen), og én skjerpelse bør inn (likt belegg
krever symmetri). T2 holder eksakt, og innrammingen «ulike lover» er riktig og nødvendig. T3 og T4
holder eksakt som **algebra**, og begge steder er konklusjonen negativ for den sterkere lesningen:
verken celler eller orientert randkomposisjon gir en dynamisk bærer eller en makrolov under den
frigitte loven. Ingen av delene endrer P4d.2-linjens dom, og ingen av dem frigir noe.
