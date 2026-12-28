# MCP-06 · `t_c0435b9a` — R7: hva den er, hvilken toleranse og hvilket objekt

**Dato:** 2026-12-19 · **Kort:** `t_c0435b9a` · **Klasse:** E — postulert effektiv modell.
**Eierord Morten 2026-12-19:** «R7 – Avklar spesifikasjonen».
**Type:** datert avklaring + beslutningsgrunnlag. **Ingen** endring i mandat v1/v2, v4, P2, fortegn,
DOI, atlas eller forseglede prediksjoner. **Ingen** Δχ². **Ingen** nye beregninger av kjeden.
Ingen bruk av `C = 2,32`, `C ≈ 1,16` eller `p = 0,18` som etablert fysisk størrelse.

---

## 0 · Svar i seks setninger

1. **R7 er definert — men bare én gang og bare i en kortkommentar.** På kort `t_7fdc436f`,
   kommentar **3606** (2026-12-02 20:54:54), står raden
   `| R7 | finitt diff vs sentral derivert | h=1e-5 | PASS — 1,6e-6 |`.
2. **Spesifikasjonen definerer den ikke.** `EFC-MCP06-SPESIFIKASJON-20261202.md` (`7c315cdc…4a59553`)
   §4 l.77–84 lister **R1–R6** og l.98 sier «Referansekontroll **R1–R6** for A og B». Samme-dags
   kortkommentar 3599 sier selv «R1–R6 i spesifikasjonen §4». R7 ble lagt til i selve
   rapporten fra kjøringen, ikke i forskriften.
3. **Objekt og toleranse er ikke oppgitt.** Kortkommentaren gir en steglengde (`h=1e-5`) og et
   målt avvik (`1,6e-6`), men navngir ikke hvilken funksjon/derivert som er differensiert og
   oppgir ingen kriterium for «PASS». Ingen annen kilde har dem.
4. **Kjøringen kan ikke verifiseres i dette miljøet.** Artefaktene lå utenfor repoet i
   `/home/morten/.hermes/projects/EFC - MCP-06/steg2/`, som ikke finnes her; de finnes ikke i
   EFC-repoet eller dets historikk, ikke i `hermes-filer`, ikke i `/opt/agent-work` og ikke i
   tavlas arkiv. Skript-hashen er konsistent i to kilder (`c0c13cfd…a715dfb`), men
   resultatfila har **to ulike hasher** i to kilder (`6d00e7cf…` i kommentar 3606 mot
   `342a19c1…67e8ab` «rev2» i arbeidskort v2).
5. **Mandatraden holder ikke som oppsummering.** «Referansekontroll **R1–R7** | **PASS** |
   3,1e-7 til 4,1e-16» (mandat v1 l.31 / v2 l.40 i den kanoniske 147-linjers kopien) oppgir et
   måleområde som **ikke rommer R7s eget avvik** `1,6e-6` (5,2× over 3,1e-7). Den summerer
   altså ikke kontrollen den viser til.
6. **Konsekvensen:** «R1–R7 PASS» kan **ikke reproduseres i sin helhet**. R1–R4 og R6 består
   i N1 (`t_c39c59df`) på spesifikasjonens kriterier (R6 i representerbart område);
   spesifikasjonens **R5 faller** i N1 (21,87 / 41,68 / 35,81 % mot < 2 %); og **R7 er ikke
   kjørbar som spesifisert** fordi objekt og toleranse mangler.

---

## 1 · Søket — hvor det ble lett, og hva som er målt

| Kilde | Hva ble gjort | Resultat |
|---|---|---|
| EFC-repoet + hele historikken | `git log --all --name-only \| grep -i referansekontroll`, `git log --all -S referansekontroll`, `git grep -I` ved `bbe78fc0` og `HEAD` etter `referansekontroll`, `sentral derivert`, `finitt diff`, `steg2` | **0 treff.** Ingen fil `steg2/*` har noen gang vært i repoet. `R7` finnes ikke i v4-pakken (tekst eller PDF) ved `bbe78fc0`. |
| v4-pakken ved `bbe78fc0` | `src/jwst_hmf_prereg_v4.py` sha256 `f4f30417…7b3f53`; `data/parameters.json` sha256 `3540cd04…c493c1`; uendret til `HEAD` (`git diff bbe78fc0 HEAD` = tom) | Bekreftet; ingen R7 der. |
| `hermes-filer` (MCP-06-mappa) | `ls`, `sha256sum`, `grep -n` i spek, mandat v1/v2, premissrevisjoner rev1–rev5, arbeidskort v1/v2, kortspesifikasjon, Addendum 01, DRY_RUN | R7 nevnes **ikke** i noen av disse. Addendum 01 l.34 refererer `steg2/referansekontroll.py` **R3** (ikke R7). |
| Prosjektmappa `…/EFC - MCP-06/steg2/` | Søkt etter katalogen og etter filene/hashene (`c0c13cfd…`, `6d00e7cf…`, `342a19c1…`) i alle monterte stier | **Finnes ikke i dette miljøet.** `/home/morten/.hermes` har bare `profiles/` og `tools/`. Stien er navngitt utenfor repoet i kortkommentar 3606 og DRY_RUN-headeren. |
| Tavla (kanban) | Søk i backup-DB `kanban_boards_energy-flow-cosmology_kanban-20261219-184000.db` i `tasks`, `task_comments`, `task_events`, `task_body_revisions` for `R7`, `referansekontroll`, `sentral derivert`, `finitt diff`, `steg2` | R7-referansekontrollen finnes **kun** i `t_7fdc436f`: kommentar **3606** (definisjonen), **3608** (forbehold), og eierrekkefølgen 2026-12-19. Se også §5 om andre R7-symboler. |
| N1 (`t_c39c59df`) | Lest `REPORT.md` (sha `cae27f03…`) fra `BEVIS-t_c39c59df-analyse.tar.gz` (sha `1744420a…`) | N1 målte R7 som `UNMAPPED` **innenfor sine tillatte premisser** (spec, kode, stdlib). Korttråden var ikke blant dem. F1 i N1 presiseres derfor, ikke avvises: se §2 og §4. |

---

## 2 · Definisjonen — ordrett og med proveniens

**Kilde:** kort `t_7fdc436f`, kommentar **3606**, forfatter `default`, opprettet 2026-12-02
20:54:54 (lokal tid), 2 285 tegn, sha256 av kommentarteksten
`3b61bce116226f7d1cae6549ef4d0bdaf3f2d73ba47ce1a17ed2a4470b21a33b`.
Hele teksten ordrett i `KILDE-kortkommentar-3606.md` (samme hash).

Raden som definerer R7:

> `| R7 | finitt diff vs sentral derivert | h=1e-5 | PASS — 1,6e-6 |`

Rammen den står i:

> «Kjørt utenfor v4-grenen, read-only import av pakken, etter spesifikasjonen §4 (SHA-256 `7c315cdc…4a59553`).»
>
> «**Hva dette beviser:** kjeden regner det den sier, og D-formuleringen er ekvivalent med den
> uavhengige D″-formen. **Hva det ikke beviser:** at premissene er fysikk. R5 er en
> identitetskontroll mot pakkens egen formel; de eksterne referansene er R1, R2, R4, R6, R7.»
>
> «Artefakter (utenfor repoet):
> - `…/steg2/referansekontroll.py` — `c0c13cfdeeda0fee5e4d1d61f51b2c0ae8ca0698bfe1e99152338e093a715dfb`
> - `…/steg2/RESULTAT-referansekontroll-20261202.md` — `6d00e7cfbf062e7d43766b2a5c7d422265b2a9526129d697dc75fa4b168eb16e`»

Forbeholdet i neste kommentar (3608, 2026-12-02 20:56:02, sha `583128d7…`):

> «R1–R7 er bestått som *tekniske kontroller*; leveransen er ikke lukket.»

**Dette er hele spesifikasjonen av R7.** Den er én tabellrad i en kortkommentar. Den er ikke en
frosset forskrift, og den definerer verken objekt eller kriterium.

### 2.1 Spesifikasjonen sier selv R1–R6

`EFC-MCP06-SPESIFIKASJON-20261202.md` (105 linjer, sha256
`7c315cdce8d0a878cdad7cf0cc32ed31851ad7bed9ea83787f30f884f4a59553`):

- l.72: `## 4. Krav før noen Δχ²: uavhengige numeriske referanser`
- l.77–84: tabellen med **R1–R6** og deres kriterier:
  R1 < 1e-4, R2 < 1e-4, R3 eksakt/monoton, R4 < 1e-6, R5 < 2 %, R6 «ingen brudd»
- l.86: `Alle seks kjøres for **både** A og B. Består de, er beregningen reprodusert.`
- l.98: `2. Referansekontroll R1–R6 for A og B, utenfor v4-grenen.`

At dette var forstått likt samme kveld bekreftes av kortkommentar 3599 (2026-12-02 20:48:56, sha
`f35a87fb…`):

> «Begge implementasjoner testes mot uavhengige numeriske referanser før JWST-sammenligning —
> R1–R6 i spesifikasjonen §4 (…), alle med kriterier.»

Seks minutter senere rapporterte kommentar 3606 «R1–R7». R7 oppstod altså i kjøringsrapporten,
ikke i forskriften.

### 2.2 Hvor mandatet fikk «R1–R7» fra

Mandat v1 (2026-12-05) og v2 (2026-12-05) fører raden:

- `MCP06-MANDAT-v1-20261205.md` l.31 (sha `084d33aa…`, 127 linjer):
  `| Referansekontroll **R1–R7** | **PASS** | 3,1e-7 til 4,1e-16 |`
- Mandat v2, **kanonisk** (147 linjer, sha `d0d0a1ff…`; i `hermes-filer` under navnet
  `EFC-MCP06-MANDAT-v2-20261205.md`), l.40: samme rad.
- Den eldre v2-kopien på 144 linjer (`MCP06-MANDAT-v2-20261205.md`, sha `d7f65c57…`) har
  samme rad på l.37, men er **erstattet**: kortkommentar 3884 (2026-12-05 16:17:58) sier
  «`d7f65c57…` er ugyldig … aldri signert, aldri lest av eieren» og peker på `d0d0a1ff…`
  (147 linjer) som gjeldende. `diff` viser at bare endringslisten i hodet er ulik.

Raden er en gjengivelse av kortkommentar 3606, ikke av spesifikasjonen: «R1–R7» fantes ikke i
spec. Samtidig er det dette som gjør R7 til et krav i praksis, fordi mandatet er det arbeiderne
leser.

---

## 3 · Toleranse og objekt — hva som er oppgitt, og hva som mangler

### 3.1 Toleranse

- **Ikke oppgitt.** Spec §4 har kriterier bare for R1–R6. Kortkommentar 3606 oppgir en
  **steglengde** (`h=1e-5`) og et **målt avvik** (`1,6e-6`) — ikke en grense (f.eks. `< x`)
  og ikke en norm (absolutt/relativ).
- Mandatets eneste tallspenn er `3,1e-7 til 4,1e-16`. Det er **lavere** enn R7s eget avvik
  `1,6e-6` (1,6e-6 / 3,1e-7 = 5,2×). Spennet kan dermed ikke være en oppsummering av
  R1–R7 slik raden hevder; det ser ut til å være min/maks av R1/R2 og R4 (3,1e-7 og
  4,1e-16). Det er en målt inkonsistens i mandatraden, ikke en tolkningssak.
- **Status:** toleranse `UNMAPPED`; målt avvik `SOURCE-STATED` (kortkommentar 3606).

### 3.2 Objekt

- **Ikke navngitt.** «finitt diff vs sentral derivert» sier at en finitt-differanse og en
  sentral derivert er sammenlignet, men ikke **hvilken størrelse** (funksjon/variabel/domene)
  og ikke i hvilken norm. «h=1e-5» er steglengden.
- **Kandidater i v4-koden** (ved `bbe78fc0`, sha `f4f30417…`) — oppført som muligheter, **ikke**
  som identifikasjon:
  - (a) analytisk `dE²/d ln a = −3 Ω_m a⁻³` (l.86–87) mot sentral differens i `ln a`;
  - (b) kodens `d ln σ⁻¹/d ln M` med sentral differens `eps = 0.01` (l.207–210) mot en
    sentral derivert med `h = 1e-5`;
  - (c) ODE-tilstanden `f = d ln D/d ln a` (l.89–90) mot finitt differens av `ln D`;
  - (d) derivert av gate `g` eller `μ(a)` (ingen analytisk derivert finnes i koden).
- **Ingen av dem står i kilden.** Å navngi én av dem ut fra at avviket er `1,6e-6` ville være
  baklengs identifikasjon (post-diksjon). **Status:** objekt `UNMAPPED`.

### 3.3 Ble R7 kjørt?

| Ledd | Observasjon | Status |
|---|---|---|
| Kjøring hevdet | 2026-12-02 mot `/home/morten/EFC` @ `bbe78fc0`, rent tre, read-only import, utenfor v4-grenen | `SOURCE-STATED` |
| Skript | `steg2/referansekontroll.py` `c0c13cfdeeda0fee5e4d1d61f51b2c0ae8ca0698bfe1e99152338e093a715dfb` — **identisk** i kommentar 3606 og arbeidskort v2 l.45 | `SOURCE-STATED` (hash konsistent; fila finnes ikke her) |
| Resultatfil | kommentar 3606: `6d00e7cf…eb16e`; arbeidskort v2 l.45: «rev2 (`342a19c1…67e8ab`)» | **to ulike hasher**; fila finnes ikke her → `UNMAPPED` |
| Kjøringsbarhet nå | objekt og toleranse mangler; resultat/script ikke i miljøet | `UNMAPPED` — kan ikke verifiseres eller gjentas |

At to kilder oppgir to ulike hasher for samme navngitte resultatfil er et eget funn: enten
finnes en revidert versjon etter kommentar 3606, eller arbeidskortet viser til en annen fil.
Ingen av dem kan løses opp i dette miljøet.

---

## 4 · Statusregister (fem koder)

| # | Påstand | Status | Belegg |
|---|---|---|---|
| S1 | Spec §4 definerer R1–R6 (seks kontroller), ikke R7 | `SOURCE-STATED` (verifisert mot fil) | spec l.77–84, l.86, l.98; sha `7c315cdc…` |
| S2 | Samme-dags kortkommentar 3599 sier «R1–R6 i spesifikasjonen §4» | `SOURCE-STATED` | kommentar 3599 sha `f35a87fb…` |
| S3 | R7 er rapportert som «finitt diff vs sentral derivert», `h=1e-5`, PASS — `1,6e-6` | `SOURCE-STATED` | kommentar 3606 sha `3b61bce1…` |
| S4 | Toleranse/kriterium for R7 finnes i noen kilde | `UNMAPPED` | ikke i spec, mandat v1/v2, arbeidskort, korttråd, repo |
| S5 | R7 har navngitt objekt | `UNMAPPED` | ikke funnet; kandidatene i §3.2 er ikke identifikasjon |
| S6 | Kjøringen av R7 er verifiserbar (hash/kjørbar) | `UNMAPPED` | `steg2`-filene finnes ikke; to ulike RESULTAT-hasher |
| S7 | Mandat v1/v2: «Referansekontroll R1–R7 \| PASS \| 3,1e-7 til 4,1e-16» | `SOURCE-STATED` i mandatet; **ikke reproduserbar** | mandat v1 l.31, v2 (kanonisk 147 l) l.40; spennet utelater R7s `1,6e-6` |
| S8 | N1: «R7 er ikke definert i tillatte kilder» | `DERIVED` innen N1s premisser; **presisert her** | N1 REPORT l.236–238, 279; korttråden var ikke i N1s tillatte kilder |
| S9 | Spec-R5 faller på N1s forhåndsregistrerte vindu: PS 21,87 / ST 41,68 / Tinker 35,81 % mot < 2 % | `VERIFIED` (målt av N1; ikke etterprøvd her) | N1 REPORT + `results.json` i `BEVIS-t_c39c59df-analyse.tar.gz` |
| S10 | R7-registeret er overlastet (andre R7 = andre objekter) | `DERIVED` (målt i korpus) | §5 |

Statusen «R1–R7 PASS» i mandatraden: **`INCOMPLETE`/ikke reproduserbar** — aldri `PASS`.
Presisering av N1s F1: R7 er ikke «udefinert overalt»; den er udefinert i **forskriften**,
definert i **korttråden**, men uten objekt og toleranse, og uten verifiserbart artefakt.

---

## 5 · Port null — R7 er et overlastet symbol

`R7` brukes i minst sju andre registre i samme korpus, om andre spørsmål og andre objekter:

| Sted | Hva R7 er der |
|---|---|
| `MCP05-PREMISS-FROZEN-20261204.md` l.22 | MCP-05-revisjonspunkt R7 (P1a var utfallsstyrt) |
| `MCP05-K1-SPESIFIKASJON-20261206.md` l.29 | klassen `K1` = R1–R6 samlet |
| `MCP04-02_navneromsmigrasjon_v0.2.md` l.115 | regel R7: «alt er additivt» |
| `MCP04-C_beviskjeder_og_leveranseport_v0.9.md` l.131 | «mapping + regler R1–R7» |
| `D3_D2_VARIATIONAL_CONSEQUENCE_MATRIX_v2.md` l.100 | R7: observerens energitetthet `rho_E = T_ab u^a u^b` |
| kort `t_8af23960` (kommentarer) | R7 = `W_ss^phys` (fysisk ghost) |
| kort `t_866dd5f3` (kommentarer) | R7 = forkastelsesregel i Monte Carlo-kriteriet |

Dette er **symboloverlap** (nivå/symbol), ikke motsetninger. Bare den første radens slektning
i denne noten — MCP-06 referansekontroll R7 i `t_7fdc436f#3606` — er objektet her. Ingen av de
andre må forveksles med den; «deler ord ≠ deler objekt».

---

## 6 · Beslutningsgrunnlag for Morten (forslag — ikke anvendt)

**Fakta som veier:**

1. Mandat v2 kan ikke redigeres (frosset record 2026-12-05, kanonisk hash `d0d0a1ff…`,
   147 linjer); en rettelse må være et datert tillegg.
2. Mandatraden `R1–R7 | PASS | 3,1e-7 til 4,1e-16` har tre defekter: (i) R7 er ikke i spec;
   (ii) definisjonen mangler objekt og toleranse; (iii) tallspennet utelater R7s eget avvik.
3. Spesifikasjonens rekkefølge (§6 l.97–100) krever bare **R1–R6**: «Referansekontroll R1–R6
   for A og B». R7 er ikke nødvendig for å gå videre etter forskriften.
4. N1 har allerede målt de spesifiserte kontrollene: R1–R4 og R6 består; spec-R5 faller
   (21,87 / 41,68 / 35,81 %). Det er en egen sak (HMF-diagnosen), ikke R7.

### Alternativ A — datert tillegg som omskriver mandatraden (ingen ny kjøring)

Forslag til tidfestet tillegg (ordlyd; **ikke anvendt**):

> **Tillegg 2026-12-19 til MCP-06 mandat v2 §2, raden «Referansekontroll R1–R7».**
> Raden var en gjengivelse av kortkommentar `t_7fdc436f#3606` (2026-12-02). Spesifikasjonen
> `7c315cdc…` §4 definerer **R1–R6**; R7 er ikke definert i forskriften og har verken navngitt
> objekt eller oppgitt toleranse. Kortkommentarens eneste opplysning om R7 er «finitt diff vs
> sentral derivert, h=1e-5, PASS — 1,6e-6»; det målte avviket ligger utenfor radens tallspenn
> (3,1e-7 til 4,1e-16). Artefaktene (`steg2/referansekontroll.py`,
> `steg2/RESULTAT-referansekontroll-20261202.md`) finnes ikke i miljøet, og resultatfila har
> to ulike hasher i to kilder. **Korrigert lesning:** «Referansekontroll R1–R6 (spec §4)» er
> kontrollen mandatet kan vise til; R7 er en udokumentert ekstrakontroll og telles verken som
> bestått eller feilet. Uendret: v4, P2, DOI, forseglede prediksjoner og mandatets øvrige
> punkter. Reproduksjonsstatus for R1–R6: N1 (`t_c39c59df`) — R1–R4 og R6 består; spec-R5
> faller på forhåndsregistrert vindu.

Konsekvens: mandatets «R1–R7 PASS» står som historikk, men kan ikke siteres som PASS for R7;
en hver oppfølging bruker «R1–R6», og resultatet avhenger av N1s målte dommer (ikke PASS).

### Alternativ B — definer R7 på nytt som egen oppgave (nytt arbeid)

Hvis en sjuende kontroll ønskes, må den spesifiseres **før** kjøring, i egen frosset mini-spec:

| Felt | Krav |
|---|---|
| Objekt | navngitt funksjon `f(x)`, variabel, domene, norm (relativ/absolutt) |
| Referanse | navngitt metode (f.eks. sentral differens med `h` og `h/2`, vise avtagende feil) |
| Kriterium | tallfestet toleranse og `h`/vindu, frosset før kjøring |
| Omfang | A og B separat; «utenfor v4-kodeveien» som §4 |
| Kjøring | skript + utdata i repo eller hash-arkiv; kommando, miljø, bibliotekversjoner |
| Forbud | ingen definisjon baklengs fra `1,6e-6`; en toleranse satt etter at tallet er målt er ikke et kriterium |

**Det viktige varselet:** R7 kan ikke «reddes» ved å lese den ut av tallet. Defineres den på
nytt, er det en ny kontroll med eget kort, egen forhåndsregistrering og eget resultat — den kan
ikke gjøre den 2026-12-02-kjøringen til en reprodusert PASS.

### Alternativ C — stryk R7 fra omtalen (bare R1–R6 gjelder)

Enkleste form hvis R7 bare var en ad hoc ekstrakontroll: alle omtaler bruker «R1–R6» og
mandatraden korrigeres som i A. Fordelen er at en udokumentert rad ikke blir en varig
påstand; ulempen er at den opprinnelige intensjonen med en sjuende kontroll ikke blir
arkivert.

**Anbefaling (råd, ikke beslutning):** Alternativ A nå (retting av den frosne radens innhold via
datert tillegg), og Alternativ B som eget kort **bare** hvis Morten vil ha en sjuende kontroll.
Valget er eierens; dette notatet anvender ingenting.

---

## 7 · Hva dette ikke er

- Ikke en påstand om EFCs ontologi eller fysikk; ingen Δχ²; ingen måling; ingen nye
  beregninger av kjeden.
- Ikke en endring i v4, P2, fortegn, DOI, atlas, mandat v1/v2 eller forseglede prediksjoner.
- Ikke en reprodusering av kjøringen 2026-12-02; den kan ikke reproduseres med kildene som
  finnes i miljøet.

---

## 8 · Aksekontroll

| Akse | Dekning |
|---|---|
| **ONT** | ikke relevant: R7 er en numerisk referansekontroll, ingen ontologisk påstand |
| **MAT** | objekt `UNMAPPED`; toleranse `UNMAPPED`; målt avvik `1,6e-6` er `SOURCE-STATED`; spesifikasjonen dekker bare R1–R6 |
| **REG** | ikke angitt for R7 (`h=1e-5` er steglengde); spec §4 sier «utenfor v4-kodeveien» for R1–R6 |
| **EMP** | ingen data; numerisk konsistenskontroll, ikke måling |

---

## 9 · Pinner

Alle pinner og hasher ligger i `pins.json`; `build_pins.py` verifiserer sitatene mot filene og
mot sha256. Kjørt 2026-12-19: **33 pinner, 33/33 treff, 0 bom** (repo-kode, spesifikasjon,
mandat v1/v2, arbeidskort v2, Addendum 01, N1-arkivets `REPORT.md`, og ordrett kopi av
kortkommentarene 3599, 3606, 3608 og 3884 — `KILDE-kortkommentar-*.md`).
`hermes-filer`-filene ligger utenfor repoet; deres hasher er målt og pinnet i `pins.json`.
