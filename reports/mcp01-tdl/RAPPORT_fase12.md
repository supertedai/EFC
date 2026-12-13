# RAPPORT — MCP-01/02 TDL fase 1.2

Kort: `t_386fae78` (rapport) · kjede-kort `t_6f7ae030` (lås, pool, analyse) · Utført: 2026-12-13 · Forfatter: researcher (Opus-hatt)
Forgjenger: fase 1.1 (`t_3f251f83`, `RAPPORT_fase11.md`)

| | |
|---|---|
| Forhåndsregistrering | `fase12/PREREG_fase12.md`, sha256 `db21ee71f8342b39bcfaf78faf9ee53cd73e4bcde55e491a43b17d888f128578`. **LÅST** 2026-12-10 på Mortens ord («lås fila»); valg V1–V4 = A («Ja, A på alle»), DROPP-21 dømmer («Ja, DROPP-21 dømmer»). Merget i EFC#733 (`9f6288ec`). |
| EFC `main`-head ved analyse | `7cf802d5e7b391383164283def24323873cf81f2` (EFC#748 merget) |
| Analysekode | `fase12/analyse_fase12.py` sha256 `221f3fae747591274976aa5f880cdb2001fdb52f8485fc4d321d345df290a44c`; `pool_fluks12.py` sha256 `acb46b04e921cefcdc8a6b8f5c8192314283383172405c0b40dc3b411218bb26`. Begge med uavhengig review PASS (PR #736, runde 2, 0.85) før karantenen (PREREG §6). |
| Kjøringer | 32 ε-prober + kule N = 21/31 lokalt (`fase12/out/rader.jsonl`), 16 av 17 bestilte pool-rader (12 kule + 4 boks). Én rad mangler: boks N = 61 dipole edge — beskrivende, ingen dom (§3.6) — tidsavbrudd tre ganger (6600 s, 6600 s, 14400 s). |
| Miljø | Pool: mini14 / cpu11; postene bærer `proveniens` (efc_commit, `kode_blob_sha1`, `pins_ok`). Lokal analyse: venv `/opt/venvs/t_6f7ae030`, kommandoen står i `fase12/analyse/kjoring.txt`. |
| Rådata | `fase12/out/pool/*.json` (16 gyldige), `fase12/out/pool_feilet/*.json` (9 tidsavbrudd), `fase12/out/rader.jsonl` (32 ε-prober + kule N = 21/31) |
| Analyseutdata | `fase12/analyse/analyse_fase12.md` / `.json` — kilder per tall står i JSON-en (`kilder`, `eps_detalj.kilder`, `boks_kilder`) |

**Status på evidensnivå.** Alt her er `DERIVED` fra den pinnede løseren
(`controlled_matrix.solve_field`, `μ(x) = x/√(1+x²)`, `a₀ = 2.0`) og regnet
av den normative regelen (`styrke_mc.py` `regel_full`, hashet i PREREG §2).
Ingen `VERIFIED`: ingen uavhengig part har kjørt koden, og ingen fagfelle har
sett dette. Dommene er foreløpige.

**Premiss (kort, jf. `efc-premise-default`).** Objektet er
*kandidatrepresentasjonen* «Graph-AQUAL på kubisk gitter med løst potensial,
kuledomene `R = 9` med trappeformet rand, volumvektet kulekilde». Fluksen `j`
er `DERIVED` fra den konstitutive loven på det løste potensialet — ikke en
målt strøm, ikke en tidsserie. Ingenting her er et utsagn om EFCs ontologi
eller om teoriens kontinuumsgrense.

---

## 0. Falsifiserte prediksjoner — først

| Q | Prediksjon (PREREG §4.2) | Målt | Utfall |
|---|---|---|---|
| **Q1** | Centred, begge operatorer: ikke `KONSTANT` | centred edge: `KONSTANT` (ĉ = 4.13e‑3, `ĉ − 2σ_c > 0`, χ² = 0.101, fem punkter) | **FALSIFISERT** (centred edge) |

`centred face` ble `UAVKLART` med presisjon `2σ_c/f(61) = 2.928 ≥ 0.25`, så
den arma teller som **ikke testet** for Q1 (§4.2-vakten, V1 = A). Q1s
falsifikasjon hviler dermed på **én** arm: centred edge.

Det er ikke en liten ting å falsifisere Q1. Q1 var kontrollarmen — se §1 og §4.

---

## 1. Q2 ble ikke lest: kontrollen FEILET (§4.1) — det vitenskapelige hovedfunnet

PREREG §4.1 låste lesningen på forhånd: begge hypotesene sier `c = 0` i
centred-armene, og *«blir en centred-arm `KONSTANT`, er instrumentet eller
premisset galt. Da leses ikke dipole-dommene som funn.»*

Målingen gir nøyaktig det utfallet:

- **centred edge er `KONSTANT`** (ĉ = 0.004133, `σ_c` = 0.0004262, fem
  punkter, χ² = 0.101 — tilpasningen besto trinn 2).
- Kontrollen **FEILET**.
- **Q2 leses derfor ikke.** Dipole-armene er begge `KONSTANT` (dipole edge
  ĉ = 0.01202, dipole face ĉ = 0.005017) — et mønster som etter §4.1s tabell
  «passer bare med H_mek» — men nettopp fordi en centred-arm er `KONSTANT`,
  forbyr den låste regelen å lese dem som funn. De står som målinger, ikke som
  evidens for H_mek.

| Q | Prediksjon | Utfall | Per arm |
|---|---|---|---|
| Q2 | Dipole, begge operatorer: ikke `NULL-FORENLIG` | **ikke lest (kontrollen feilet, §4.1)** | dipole edge: ikke lest (KONSTANT; en centred-arm er KONSTANT); dipole face: ikke lest (KONSTANT; en centred-arm er KONSTANT) |
| Q3 (forutsetning) | Ingen arm trenger DROPP-21 eller får MODELLBRUDD | **bekreftet** | alle fire armer dømt fra femtpunktstilpasningen; ingen DROPP-21, ingen MODELLBRUDD, ingen RESERVE, ingen IKKE EVALUERBAR |

**Hva Q1-falsifikasjonen betyr, innenfor det fila selv sier.** «Instrumentet
eller premisset er galt.» Denne rapporten peker ikke ut én årsak — det er
ikke målt. Kandidatene, som hypoteser og ikke som funn:

1. **Den trappeformede kuleranden.** ε i §2 er dominert av `ε_R` (følsomhet
   for å flytte randen `±h/4`) i alle fire armer. Fase 1.2 flyttet dommen fra
   boks til kule nettopp for å unnslippe en singulær rand (§1.3 i PREREG) —
   og den nye kuleranden er selv den største målte støykilden. En systematisk
   randfeil som ikke forsvinner med `N` er en instrumentfeil av akkurat den
   typen §4.1 navngir.
2. **Den volumvektede kilden.** Ny kode, skrevet etter låsing (PREREG §3.1).
   Den er den eneste delen av instrumentet som ikke var med i fase 1.1.
3. **`σ_c` er nominell** (PREREG §3.3): trappefeilen er deterministisk og kan
   være korrelert mellom N. Vakten mot det er χ²-testen, og den besto — men
   en korrelert feil kan løfte alle fem punktene sammen uten at χ² ser det.
4. **Et premiss kan være galt** — f.eks. at diskret kulesymmetri gir
   `∇μ ∥ ∇Φ` i grensen (§4.1s begrunnelse for Q1).

Ingen av disse er avklart. De står som åpne punkter i §8.

---

## 2. Støygulvet ε per arm (§3.2) og styrkecelle (§3.5)

| Arm | ε | ε_tol, ε_R ved N=21 | ved N=31 | Celle (§3.5) |
|---|---|---|---|---|
| centred edge | 0.1503 | 2.43e‑4, **0.1503** | 2.39e‑4, 0.01721 | **utenfor tabellen** (ε = 0.15, p̂ = 5.99) |
| centred face | 0.1515 | 2.42e‑4, 0.07777 | 2.40e‑4, **0.1515** | **utenfor tabellen** (ε = 0.151, p̂ = 1.15) |
| dipole edge | 0.07446 | 1.75e‑4, **0.07446** | 1.65e‑4, 0.01467 | **utenfor tabellen** (ε = 0.0745, p̂ = 3.12) |
| dipole face | 0.03377 | 2.26e‑4, **0.03377** | 2.63e‑4, 0.02852 | **utenfor tabellen** (ε = 0.0338, p̂ = 4.35) |

Tre ting må stå rett ut:

- **ε_tol er liten overalt (~2e‑4)** — løsertoleransen bidrar nesten
  ingenting. **ε_R dominerer ε i alle fire armer** (per-celle-faktoren er
  72–632× ε_tol; per-arm-maksimum 150–632×). Resten er altså sterkt følsom
  for den trappeformede randen; ved
  N = 21 flytter `R ± h/4` resten med 3–15 %. Ved N = 31 faller ε_R i tre av
  fire armer (0.015–0.029), men stiger i centred face (0.1515).
- **Alle fire armer ligger utenfor styrketabellen i §3.5.** Tabellen dekker
  ε ≤ 1e‑2; målt ε er 0.034–0.152. Konsekvensen er skrevet inn i PREREG selv:
  *«Ligger den i en celle merket uoppnåelig, skal rapporten si at designet
  ikke hadde 80 % styrke for noen c i den arma.»* Her gjelder det alle fire:
  **designet hadde ingen tabulert 80 %-styrkekarakteristikk i noen arm.**
  Designets faktiske presisjon leses i stedet av `2σ_c/f` (§3.4): 0.057
  (dipole face), 0.176 (dipole edge), 0.208 (centred edge) og 2.93 (centred
  face).
- **Falsk-alarm-tallene i §3.5 tabell C dekker ikke disse ε-ene.** De
  tabulerte 2.4–7.8 % gjelder ε ≤ 1e‑2. Sannsynligheten for at centred-edge-
  `KONSTANT` er en falsk alarm er derfor **ikke kvantifisert** av den
  forhåndsregistrerte tabellen, og rapporten påstår ingen slik sannsynlighet.

---

## 3. Dom per arm (§3.3) — euklidsk indreprodukt

Det metriske indreproduktet rapporteres udømt (PREREG §2) i tabellen under
dommene.

| Arm | Dom | Tilpasning | ĉ | σ_c | p̂ | χ² | c_max (uklippet) | c_max/f(61) | 2σ_c/f(61) | NEGATIV GRENSE | Årsak per tilpasning |
|---|---|---|---|---|---|---|---|---|---|---|---|
| centred edge | **KONSTANT** | fem | 0.004133 | 0.0004262 | 5.987 | 0.101 | 0.004986 | 1.214 | 0.208 | nei | fem: ok; dropp21: ikke regnet |
| centred face | **UAVKLART** | fem | −7.19e‑8 | 5.58e‑5 | 1.145 | 0.049 | 1.116e‑4 | 2.926 | 2.928 | nei | fem: ok; dropp21: ikke regnet |
| dipole edge | **KONSTANT** | fem | 0.01202 | 0.001077 | 3.115 | 0.030 | 0.01417 | 1.161 | 0.176 | nei | fem: ok; dropp21: ikke regnet |
| dipole face | **KONSTANT** | fem | 0.005017 | 0.0001419 | 4.354 | 0.011 | 0.005301 | 1.056 | 0.057 | nei | fem: ok; dropp21: ikke regnet |

`f` (euklidsk) per N, med kilde (detalj i `fase12/analyse/analyse_fase12.json`):

| Arm | N=21 | N=31 | N=41 | N=51 | N=61 |
|---|---|---|---|---|---|
| centred edge | 0.005084 | 0.004179 | 0.004323 | 0.004046 | 0.004106 |
| centred face | 1.324e‑4 | 8.359e‑5 | 6.099e‑5 | 4.525e‑5 | 3.815e‑5 |
| dipole edge | 0.01469 | 0.01282 | 0.01228 | 0.01208 | 0.01221 |
| dipole face | 0.005338 | 0.005068 | 0.005046 | 0.005012 | 0.005022 |

`f` (metrisk, `1/w`) — **udømt** (§2), rapportert for fullstendighet:

| Arm | N=21 | N=31 | N=41 | N=51 | N=61 |
|---|---|---|---|---|---|
| centred edge | 0.01239 | 0.01090 | 0.01142 | 0.01101 | 0.01126 |
| centred face | 2.694e‑4 | 1.900e‑4 | 1.380e‑4 | 1.058e‑4 | 8.856e‑5 |
| dipole edge | 0.02785 | 0.02515 | 0.02503 | 0.02466 | 0.02516 |
| dipole face | 0.007494 | 0.007265 | 0.007294 | 0.007280 | 0.007330 |

To observasjoner, uten dom (de flytter ingen terskel):

- **centred edge er flat.** Verdiene ligger mellom 0.0040 og 0.0051 over hele
  stigen — en endring på ~20 % fra N = 21 til N = 61, mens `h` faller med en
  faktor 3. Tilpasningen leser det som `KONSTANT` med `ĉ/f(61) ≈ 1.007`.
- **`p̂` for centred edge ligger på 5.987** — 0.013 fra øvre grense `p = 6`
  i §3.3. Regelen (den normative `regel_full`) godkjente tilpasningen
  (`fem: ok`), og dommen står. Men leseren skal vite at arma ligger i
  kanten av parameterrommet: en flat kurve beskrives best av en stor
  eksponent, og ved `p = 6` ville trinn 2 ha feilet med årsak `p-grense`.

`ĉ/f(61)` for KONSTANT-armene: centred edge **1.007**, dipole edge **0.984**,
dipole face **0.999** (dipole-verdiene er målinger; de leses ikke som funn,
§1).

---

## 4. Mønsteret (§4.1)

**Kontroll (centred): FEILET.** En centred-arm er `KONSTANT`; begge
hypotesene sier `c = 0` der. Etter den låste regelen er instrumentet eller
premisset galt, og **dipole-dommene leses ikke som funn**. Det målte
mønsteret — fire `KONSTANT`/`UAVKLART`-armer, der tre av fire armer er
`KONSTANT` — passer dermed ikke med noen av hypotesene som *lesning*:
H_mek krever at kontrollen er ren, og det er den ikke.

Den ene armen som skiller seg ut, er **centred face**: den faller monotont
(1.324e‑4 → 3.815e‑5, lokal `p ≈ 0.5`) og er `UAVKLART` — men med
`2σ_c/f = 2.928` er den «ikke testet» for Q1/Q2 (§4.2-vakten). Face-resten
er i sin helhet ~30× mindre enn edge-resten, som i fase 1.1.

**Konsekvensen for kortets spørsmål.** Kortet fra fase 1.1 spør om resten går
mot null eller mot en konstant. Fase 1.2s svar er: **målingen kunne ikke
leses.** Q1 (kontrollen) feilet, Q2 ble ikke lest, og bare Q3 — forutsetningen
om at modellformen passer — ble bekreftet. Ingen arm ble `NULL-FORENLIG`, så
det står ingen påstand om at `f` «går mot null» i denne rapporten.

---

## 5. Rader uten vanlig dom (§7.5)

- `MODELLBRUDD`: **ingen**. `RESERVE`: **ingen**. `DROPP-21`: **ingen**.
  `IKKE EVALUERBAR`: **ingen**. Alle fire kule-armer ble dømt fra
  femtpunktstilpasningen med `fem: ok`.
- **Q2-lesningen** for dipole-armene er «ikke lest» (§4.1) — det er en
  Q-lesning, ikke en arm uten §3.3-dom. Armene HAR dommer: `KONSTANT` begge.
- **centred face** har dommen `UAVKLART`, men teller som «ikke testet» for Q1
  og Q2 (§4.2-vakten).

**Avvik fra PREREG (regler den ikke fastsatte): ingen.**

---

## 6. Boks-rekka (beskrivende, ingen dom, §3.6)

Forlengelse av tabellen i PREREG §1.1 (de eldre verdiene står der):

| Arm | N=51 | N=61 |
|---|---|---|
| centred edge | — | 0.0001841 |
| centred face | — | 0.0009689 |
| dipole edge | — | **— (tidsavbrudd 3×)** |
| dipole face | 0.001957 | 0.001686 |

Alle tall er uten tilpasning og uten dom (§3.6). Kilder per rad står i
`analyse_fase12.json` (`boks_kilder`).

**Den manglende raden.** Boks N = 61 dipole edge gikk over tidsbudsjettet tre
ganger: forsøk 1 og 2 på 6600 s (poolens daværende tak), forsøk 3 på 14400 s
etter at Morten hevet taket («Ja, hev til 4 t», EFC#748). De tre andre
boks N = 61-radene lyktes i forsøk 3 (8130.8 s, 9278.2 s, 8412.3 s). De ni
tidsavbruddene ligger i `fase12/out/pool_feilet/`.

Kontraktsmessig: PREREG §6 krever **én** ny bestilling av en feilet rad.
Forsøk 2 var den; forsøk 3 var utenfor §6 og ble kjørt på Mortens eksplisitte
ord (`fase12/logs/bestill_tredje.sh` sier det selv i headeren). Raden er beskrivende og
bærer ingen dom, og §3.3 trinn 1 (RESERVE/IKKE EVALUERBAR) gjelder
kule-stigen, som er komplett (5 av 5 punkter × 4 armer).

**Vurdering (forskerens, til Morten):** 16 av 17 rader er
kontraktsfullstendig for denne rapporten, og rapporten skrives på 16 rader.
En fjerde bestilling av boks N = 61 dipole edge er et åpent valg for Morten —
den endrer ingen dom, og den blokkerer ikke rapporten. Gjennomføres den
senere, hører verdien hjemme som et tillegg til §6-tabellen (f.eks. i
Changelog-steget), ikke som en endring av denne rapportens dommer.

---

## 7. Beregning: hva som er kjørt hvor, med hasher

- **Låseorden (§6):** EFC#733 (PREREG, låst og hashet) ble merget
  (`9f6288ec`) 2026-12-10. Første ε-probe kjørte 2026-12-11 00:57 UTC, første
  pool-bestilling 2026-12-11 13:35 UTC. Ingen kule-rad eller ε-probe er kjørt
  før lås.
- **ε-prober + kule N = 21/31 (§3.2, §6):** lokalt, 32 rader i
  `fase12/out/rader.jsonl` (4 armer × 2 N × nominell/tol 1e‑5/R±h/4; de
  nominelle radene er stigens N = 21/31-punkter).
- **Pool (ADR-132, én rad per jobb):** 17 bestilt i to bølger 2026-12-11
  (12 kule, 5 boks; `fase12/logs/bestill.log`). 16 vellykket: 12 kule
  (N = 41/51/61 × 4) + 4 boks. Hver post bærer `pins_ok: true`,
  `prereg_sha256 = db21ee71…`, `script_sha256 = acb46b04…` og
  `boundary_margin = 9.0` (§3.1s krav). Postene viser to `efc_commit`-er:
  `4ae148de` (første bølge) og `7cf802d5` (tredje boks-forsøk).
- **Analysen:** `analyse_fase12.py` (sha256 `221f3fae…`) kjørt 2026-12-12
  09:50 fra venv `/opt/venvs/t_6f7ae030` på 16 pool-rader + 32 lokale rader
  (48 rader totalt; `fase12/analyse/kjoring.txt`). Skriptet importerer
  `regel_full` fra den hashede `styrke_mc.py` og sjekker §2-hashen ved
  oppstart (§6).
- **Kopiforhold:** `analyse_fase12.json` sine `kilder` peker på
  analysevertens stier (`/opt/agent-work/tdl12-eps/…:linje`). Linjenumrene
  mapper én-til-én på de committede kopiene (`fase12/out/rader.jsonl`,
  `fase12/out/pool/*.json`); innholdet er bit-identisk med vertsfilene
  (sha256 står i `SHA256SUMS`).
- **Pinnene, etterprøvd 2026-12-13:** alle §2-pinner matcher dagens main
  (sha256: lib_flux `d0f47d4e…`, lib_tdl `58e4614e…`, lib_chain `f517de54…`,
  controlled_matrix `79b44572…`, aqual `a68997ce…`, styrke `0e9d1820…`/
  `43131294…`/`9c881853…`, pool_fluks12 `acb46b04…`, analyse `221f3fae…`).
  Spot-sjekk i fire pool-poster (tre vellykkede, én feilet): postenes
  `kode_blob_sha1` er identiske med dagens main for de sjekkede filene
  (lib_flux, lib_tdl, lib_chain, controlled_matrix, pool_fluks12,
  regnepool/manifest.json). Unntaket er manifest-bloben mellom bølgene
  (`ec54d474` → `4ddf2d80`): EFC#748 hevet tidsavbruddet — manifestet er
  ikke pinnet i §2, og endringen var Mortens ord. **Ingen pinne er brutt.**
- **Review-portene (§6, §8):** pool_fluks12.py og analyse_fase12.py har
  uavhengig review PASS (PR #736, runde 2, 0.85) før karantene.
  V1–V4 avgjort av Morten («A på alle») og står i den låste filas §9.

---

## 8. Hva dette ikke sier, og hva som er uavklart

**Ikke sagt:**

- Ingenting om EFC som teori, om ontologien eller om kontinuumsgrensen. Alt er
  egenskaper ved en diskret representasjon med trappeformet kulerand.
- Ingenting om at `f` «går mot null». Ingen arm ble `NULL-FORENLIG`.
- Ingenting om H_mek fra dipole-armene: de er `KONSTANT`, men §4.1 forbyr
  lesningen fordi kontrollen feilet. Det er det eneste lesbare funnet i fase
  1.2, og det er et funn om instrumentet/premisset, ikke om hypotesene.
- Ingen `VERIFIED`: ingen uavhengig part har kjørt koden.

**Uavklart (åpne punkter, ikke funn):**

1. **Hvorfor kontrollen feilet.** Kandidatene står i §1 (randtrappen, den
   volumvektede kilden, korrelert trappefeil, et galt premiss). Ingen er
   testet.
2. **Hva ε_R = 0.15 ved N = 21 betyr.** Resten flytter seg 15 % når randen
   flyttes en kvart celle. Om det er en ren N = 21-effekt eller en
   systematikk som overlever forfiningen, er umålt — og det er nettopp det
   spørsmålet kontrollen ville svart på.
3. **Om boks N = 61 dipole edge bestilles en fjerde gang.** Beskrivende rad,
   ingen dom, Mortens valg (§6).
4. **Hva som skal til for at Q2 kan leses.** Designet krever en ren kontroll
   først. En diagnose av §1-kandidatene (f.eks. røyk-test med jevnere rand
   eller med den binære kilden) er ikke forhåndsregistrert og er ikke kjørt.

**Tre ting jeg ville gjort annerledes i en fase 1.3:**

- Målt ε_R **før** doms-designet ble låst, ikke som del av det. Da ville
  styrketabellen ha dekket det ε-et designet faktisk har.
- Gitt randens følsomhet en egen pre-låst diagnose (f.eks. én kule-rad med
  glattet rand som kontroll på trappe-effekten).
- Skrevet inn i PREREG hva en feilet kontroll skal utløse av diagnose — i dag
  stopper protokollen korrekt, men uten å si hva som kommer etter.

---

## 9. Exit-check (PREREG §8)

- [x] Fila er låst (hash i `MANIFEST.json`, `SHA256SUMS`,
      `PREREG_fase12.sha256`) før første kule-rad og første ε-probe (§7).
- [x] V1–V4 avgjort av Morten og står i fila før låsing (§9 i PREREG:
      «Ja, A på alle»).
- [x] `pool_fluks12.py` og analyseskriptet har uavhengig review PASS
      (PR #736, runde 2, 0.85).
- [x] ε er målt og rapportert før dommene (§2).
- [x] Hver kule-arm har dom etter §3.3, og `c_max` står for alle (§3).
- [x] Hvert `MODELLBRUDD` har årsakskode: ingen `MODELLBRUDD` forekom (Q3
      bekreftet); årsakskoder for de regnede tilpasningene står i §3-tabellen.
- [x] Q1–Q3 står med utfall, også de som feilet (§0, §1).
- [x] Hvert tall har kjøring (pool-id eller `rader.jsonl`-linje) og hash
      (§7; kilder per tall i `fase12/analyse/analyse_fase12.json`).
- [x] Ingen utsagn om at `f` «går mot null»; bare `NULL-FORENLIG` med grense
      — og ingen arm ble `NULL-FORENLIG` (§4).
- [x] Boks-rekka har ingen dom (§6).
- [x] Ingen ny fysikk, lov eller primitiv er innført. Den volumvektede kilden
      er en ny diskretisering av den samme kula, ikke ny fysikk.
