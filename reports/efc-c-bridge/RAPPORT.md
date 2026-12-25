# RAPPORT — EFC-C Bridge: hysterese og hukommelse i regnepoolen

Kort: `t_51b21d23` (Hetzner, brett `energy-flow-cosmology`) · Skrevet: 2026-12-25 ·
Forfatter: claude-code (Opus 5.5) i Mortens samtale, på hans ord «ja, gjenåpne og
skriv sammendraget»

| | |
|---|---|
| Modellkilde | `docs/drafts/EFC_C_Ontological_Clarification_Ef_is_Consciousness_DRAFT_2026-12-21.md` §7.2–8 |
| Referanseskript | `docs/drafts/verify_efc_c_bridge.py`, sha256 `1bb4539ef7d79b04cb55b8ccef9ebc7d1522d0bb081c45450fabb80fa8df8135` (likt på `9ac309c27` og `22ad71d36`) |
| Pooljobb | `efc_c_bridge` i `regnepool/manifest.json` (EFC#777), skript `reports/efc-c-bridge/pool_bridge.py` |
| EFC-revisjoner | `9ac309c27e4b4a1de29f97be12a796706a680d0b` for ti jobber; `22ad71d3617298e215e686f51e739ecffa8b4f75` (med retting fra EFC#778) for omkjøringen `0f342262a47b` |
| Miljø | cpu11: x86_64 Linux, NumPy 2.5.5 (bare reproduksjonen `9b93361638e9`). mini14: arm64 Darwin 25.5.0, NumPy 2.5.2 (de ti andre). SciPy 1.18.1 på begge. Reproduksjonen er kjørt på begge noder (`8820ac22315b` på mini14); de andre modusene bare på mini14 |
| Rådata | `pool/<jobb-id>.json` — hele statusposten fra `regnepool.py status <id> --json`, med `proveniens` og `resultat_sha256` |

**Status på evidensnivå.** Alt her er `DERIVED`: regnet ut i en
illustrerende 0D-modell uten enheter. Ingen tall er målt i naturen, og ingen
uavhengig part har kjørt koden. Simuleringene avgjør ikke den ontologiske
påstanden i utkastet. At modellvariablene `w`, `k`, `z` og `x` er det samme som
et fysisk felt, er en påstand modellen ikke tester (§7.2 sier det selv).

**Kildeforbehold, åpent.** Kortet krever at kilden avstemmes mot vedlegget
Morten la ved 2026-12-21. Det vedlegget er ikke tilgjengelig. Det som finnes, er
teksten slik den står i samtalen (melding 689450, §7.2–8) og utkastet i repoet.
Om de tre er byte-like, er ikke målt. Ligningene i `pool_bridge.py` er tatt fra
referanseskriptet, ikke fra vedlegget.

---

## 1. Modellen

Forsinket, mettende retur (§7.2), som i referanseskriptet:

```
dw/dt  = 0.50 + 0.40 u − w                   μ(u) = 1.04 − 0.08 u
dk/dt  = 0.01 + 0.04 u + a z − μ(u) w k      x    = w k
2 dz/dt = H(x) − z                           H(x) = x² / (0.20² + x²)
```

`u` er styringen, `a` er returstyrken. En likevekt i `x` er stabil når
`μ(u) − a H′(x) > 0`. En fold er der en stabil og en ustabil likevekt møtes,
altså der `F = 0` og `a H′(x) = μ(u)` samtidig.

## 2. Hva som er kjørt

Elleve pooljobber, alle med exit 0. Alle står på kortet. Fire av dem (`46b6ca1caa5e`, `717b91b90b80`, `acdd45c42a14`, `e4a5c9449776`) manglet i action-ledgeren og ble etterregistrert 2026-12-25 21:32Z.

| Jobb | Tid (UTC) | Node | Modus og parametre | EFC |
|---|---|---|---|---|
| `9b93361638e9` | 24.12 13:40 | cpu11 | reproduser | `9ac309c27` |
| `2209535411d8` | 24.12 15:04 | mini14 | sveip a=0.36, T=300, LSODA, rtol 1e-10 | `9ac309c27` |
| `8820ac22315b` | 24.12 15:04 | mini14 | feilbestilt, kjørte reproduser (§6) | `9ac309c27` |
| `eff00199e438` | 24.12 15:15 | mini14 | hukommelse a_lokal=0.12, a_ekstern=0.24, hold 3000 | `9ac309c27` |
| `8dc5272cad37` | 24.12 22:06 | mini14 | folder a∈[0.30, 0.40], 41 verdier | `9ac309c27` |
| `41cd3bdcc763` | 24.12 22:06 | mini14 | historikk a=0.36, u=0.4, hold 1000 | `9ac309c27` |
| `46b6ca1caa5e` | 25.12 12:14 | mini14 | folder a∈[0.30, 0.31], 41 verdier | `9ac309c27` |
| `717b91b90b80` | 25.12 12:14 | mini14 | folder a∈[0.39, 0.40], 41 verdier | `9ac309c27` |
| `acdd45c42a14` | 25.12 12:14 | mini14 | historikk a=0.34, u=0.5, hold 3000 — likevektslista feil (§6) | `9ac309c27` |
| `e4a5c9449776` | 25.12 12:15 | mini14 | historikk a=0.38, u=0.4, hold 3000 | `9ac309c27` |
| `0f342262a47b` | 25.12 20:18 | mini14 | historikk a=0.34, u=0.5, hold 3000, omkjørt etter EFC#778 | `22ad71d36` |

Parametre som ikke står i tabellen, har standardverdiene i manifestet. Hver
post i `pool/` har de faktiske verdiene i `resultat.parametre`.

## 3. Resultater

### 3.1 Reproduksjon

`9b93361638e9`: referanseskriptet kjørt uendret, bare med `np.trapz =
np.trapezoid` fordi NumPy 2 har fjernet `trapz`. Skriptets egne 47 kontroller:
**47 OK, 0 avvik.** Resultat-sha256 `025cea6b…`. `8820ac22315b` ga det samme.

Dette sier at skriptet gjengir tallene det selv sjekker. Det sier ikke at
tallene i utkastet er riktige utover det skriptet sjekker.

### 3.2 Hysteresesløyfa (sveip)

`2209535411d8`, a=0.36: `u` sveipes 0 → 1 og tilbake på T=300 hver vei.

| | |
|---|---|
| Areal mellom banene | 0.110884 |
| Statiske folder | u = 0.2943 og 0.5156 |
| Største avstand | 0.2027, ved u = 0.516 |
| Ved u = 0.4 | x = 0.0365 opp, 0.2322 ned |

Overgangene i den dynamiske sløyfa kommer etter de statiske foldene: opp-banen
stiger mest mellom u=0.65 og 0.75, ned-banen faller mest mellom u=0.10 og 0.05.
Arealet gjelder derfor bare denne sveipetiden. Hvor mye det endrer seg med T, er
ikke målt.

### 3.3 Hvor finnes hysterese? (folder)

Foldene er gitt som verdier av `u`, for hver verdi av `a`. Tre kjøringer:

| a | Folder i u | Tolkning |
|---|---|---|
| ≤ 0.30300 | ingen | ingen folder, altså ingen hysterese; én likevekt er vist ved u = 0.4, og at det gjelder alle u, er sluttet fra at foldene mangler |
| 0.30325 | 0.69612 og 0.69616 | sløyfa oppstår, smal (bredde 0.00004 i u) |
| 0.36 | 0.2943 og 0.5156 | sløyfe midt i styringsområdet |
| 0.39525 | 0.00185 og 0.44122 | nedre fold rett over u = 0 |
| ≥ 0.39550 | −0.00029 og 0.44075 | nedre fold under u = 0 |

Alle grensene er gridpunkter med steg 0.00025, ikke løste grenser.

Over a ≈ 0.3955 ligger den nedre folden utenfor styringsområdet [0, 1]. Har
systemet først gått til den høye grenen, bringer ikke `u = 0` det tilbake.
Hysteresen blir da irreversibel innenfor området.

**Rettelse av en formulering i samtalen 2026-12-25.** Der ble vinduet
0.30325–0.3953 kalt «ved u=0.4». Det er feil. Vinduet er der det finnes to folder
innenfor u ∈ (0, 1). Ved den faste verdien u = 0.4 er modellen bistabil fra
a = 0.3475 (ikke ved 0.345, `8dc5272cad37`) og ut grovgriddet til a = 0.40. Løst
lokalt med den rettede koden (der nedre fold er u = 0.4) ligger terskelen ved
a ≈ 0.3465. Det er en lokal utregning, ikke en pooljobb.

### 3.4 Samme u, ulik historie (historikk)

`u` nås nedenfra (fra den lave grenen ved u=0) og ovenfra (fra den høye grenen
ved u=1), lineært på `300 · |u − u_fra|`: 120 opp og 180 ned ved u = 0.4, 150
hver vei ved u = 0.5. Deretter holdes `u` fast.

| a | u | hold | Nedenfra: ankomst → slutt | Ovenfra: ankomst → slutt | Avstand |
|---|---|---|---|---|---|
| 0.36 | 0.4 | 1000 | 0.036545 → 0.038653 | 0.232234 → 0.226367 | 0.1877 |
| 0.38 | 0.4 | 3000 | 0.037986 → 0.040991 | 0.269731 → 0.267798 | 0.2268 |
| 0.34 | 0.5 | 3000 | 0.046046 → 0.050000 | 0.210785 → 0.200000 | 0.1500 |

I alle tre ender begge banene på en stabil likevekt. Likevektene er:

- a=0.36, u=0.4: 0.0387 stabil, 0.1179 ustabil, 0.2264 stabil.
- a=0.38, u=0.4: 0.0410 stabil, 0.0940 ustabil, 0.2678 stabil.
- a=0.34, u=0.5: 0.05 stabil, 0.12 ustabil, 0.20 stabil (`0f342262a47b`).

Forskjellen mellom historiene består gjennom hele holdetiden. I modellen er den
ikke en forsinkelse som forsvinner, men to ulike likevekter.

### 3.5 Lokal og ekstern hukommelse (§8)

`eff00199e438`: den holdte tilstanden `z` er delt i en lokal buffer `z_l` og en
ekstern retur `z_e`. Kildeleddet er `a_l z_l + a_e z_e`, og begge har
tidskonstant 2. Fire preparater (z = 0.2 eller 0.8 for hver), u = 0.4, start i
x = 0.12, hold 3000.

| Oppsett | Kontrast i startstigning | x etter hold | Kontrast etter hold |
|---|---|---|---|
| bare lokal (a_l=0.12) | 0.072 (lokal) | 0.028098 for alle fire | 0 |
| bare ekstern (a_e=0.24) | 0.144 (ekstern) | 0.031589 for alle fire | 0 |
| begge (0.12 + 0.24) | 0.072 / 0.144 | 0.038653 for lav/lav, 0.226367 for de tre andre | 0.0939 for begge kilder |

Hver kilde alene endrer bare starten. Etter holdetiden er alt glemt.

Kombinert er det ikke slik at begge må være høye. Én høy kilde er nok: tre av
fire preparater ender på den høye grenen (0.226367), og bare lav/lav ender lavt
(0.038653). Kontrasten 0.0939 er snittet av 0.1877 og 0 over de to parene.

**Kjøringen tester ikke samspill mellom kildene.** I modellen er bufrene
additive (`a_l z_l + a_e z_e`), med samme mål `H(x)` og her lik tidskonstant. At
de bare skilles ved størrelsen på `a`, er derfor en egenskap ved modellen, ikke
et funn. Summen 0.12 + 0.24 = 0.36 er en verdi der modellen er bistabil ved
u = 0.4 (§3.3). Hver for seg, 0.12 og 0.24, ligger de under terskelen på
a ≈ 0.3465. Resultatet stemmer med at det er den samlede returen som avgjør. Det
er ikke testet ved å holde summen fast og endre fordelingen, eller ved å kjøre
én buffer alene på 0.36.

## 4. Moteksempler og grenser i modellen

- **Ingen hysterese under a ≈ 0.303.** Modellen viser ikke hysterese for alle
  returstyrker. Under terskelen er det én likevekt og ingen hukommelse av
  historien.
- **Lokal og ekstern kan ikke skilles på mekanisme.** De to bufrene er like i
  alt unntatt `a` (og `τ`, som her var lik). Spørsmålet på kortet om «separate
  bidrag» besvares derfor bare som et spørsmål om størrelse.
- **Ett punkt i rommet av tidskonstanter og fordelinger.** `τ_lokal =
  τ_ekstern = 2` og fordelingen 0.12 + 0.24 er det eneste som er kjørt. Ulike
  tidskonstanter, andre fordelinger av samme sum og én buffer alene på 0.36 er
  ikke målt.
- **Én sveipetid.** Arealet i §3.2 gjelder T = 300.
- **Bistabilitet ved fast u er bare listet for u = 0.4.** Foldposisjonene i u
  er regnet for hver a, men likevektslistene i folderkjøringene står ved u = 0.4.
- **0D.** Ingen romlig struktur, ingen støy og ingen enheter.

## 5. Mislykkede, feilbestilte og blokkerte steg

- **`cf585fcfe0c1`** (sandkasse, 21.12): nattkontrollen krasjet på gpu12 etter
  1.6 s med exit 1, fordi NumPy 2 mangler `np.trapz`. Ingen resultater.
- **`0769620c8500`, `585da34c757c` og `6b524845875e`** (sandkasse, 21.–22.12):
  likevekter ved u=0.4, a=0.36, et kjent integral og en kort T=5-regresjon.
  Likevektene stemmer med §3.4. T=5-regresjonen kan ikke sammenlignes med
  arealet i §3.2. Alle tre er annen kode enn poolskriptet og er ikke tatt med i
  `pool/`.
- **Blokkert 22.12:** det fantes ingen godkjent Bridge-jobbtype i poolen. Det ble
  løst med EFC#777.
- **`8820ac22315b`** var feilbestilt. `--param` ble gitt flere ganger, så bare
  `hold=3000` kom med, og jobben kjørte reproduser. Bestilt på nytt som
  `eff00199e438`.

## 6. Feil i poolskriptet, rettet

`acdd45c42a14` (a=0.34, u=0.5) ga to gyldige baner som endte på 0.05 og 0.20.
Likevektslista viste likevel bare 0.12.

Ved u = 0.5 er μ = 1, og røttene 0.05, 0.12 og 0.20 faller eksakt på
gridpunkter. Der er F = 0, og testen `v[i]·v[i+1] < 0` hoppet over dem.

EFC#778 (`d4f4f2e67`) innførte `roetter()`, som teller eksakte nuller én gang.
Den brukes av både `likevekter()` og `folder_u()`. Omkjøringen `0f342262a47b`
viser alle tre likevektene.

Foldkjøringene i §3.3 er gjort før rettingen. Grenseverdiene i §3.3 og
a = 0.36 er regnet om lokalt med den rettede koden (NumPy 1.26.4), og ga de samme
verdiene. Den uavhengige reviewen regnet om alle radene i de tre foldkjøringene
med den rettede koden og fikk de samme foldene. Begge er kryssjekker, ikke nye
pooljobber.

## 7. Åpent

1. Originalvedlegget fra 2026-12-21 (kildeforbeholdet øverst). Kortet står
   `blocked` på dette.
2. Ikke målt: hvordan arealet avhenger av sveipetiden, ulike tidskonstanter for
   lokal og ekstern hukommelse, andre fordelinger av samme sum, og
   bistabilitet ved andre u enn 0.4.
