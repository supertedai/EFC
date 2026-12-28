# MCP-06 · `t_0009520b` — konflikten mellom klasse-E-prediksjonen (D1 = A) og JWST-overskuddet

**Dato:** 2026-12-19 · **Kort:** `t_0009520b` · **Klasse:** E — postulert effektiv modell.
**Status:** `INCOMPLETE` for prediksjonssiden (se §8), lukkingstype `betinget`.
**Ingen** Δχ², **ingen** pass/fail-dom, **ingen** parameterjustering mot JWST, **ingen** endring i
v4 / P2 / fortegn / DOI / atlas / forseglede prediksjoner, **ingen** konklusjon om EFCs ontologi.
Ingen bruk av `C = 2,32`, `C ≈ 1,16` eller `p = 0,18` som etablert fysisk størrelse.

**Rapporteringsregel:** «den forseglede effektive modellen (klasse E) forutsetter / gir X» — aldri «EFC forutsetter X».

---

## 0 · Konklusjon (seks setninger)

1. **Prediksjonen under A er en forseglet form, ikke tall.** v4 §2.5 forsegler kjeden og et
   6 × 6 × 3 = 108-raders grid (`z` 7–12; `log10(M*/M⊙)` 8,5–11,0; PS/ST/Tinker), men den
   deponerte PDF-en (`c3eba185…`) inneholder **ingen** talltabell og **ingen** Appendix A/hash:
   tallene forutsetter `(B, zt, n)` fra den ventende `vc 4ea464e38b5f` (v4 l.42: «not sealed in
   this document»). Tallene som finnes er **DRY_RUN med placeholders** `(0,04; 3,0; 4,0)`.
2. **Under A** (D1 låst 2026-12-02: samme σ8 i dag, `D(1)=1` for hver modell) er EFC/ΛCDM i det
   kumulative `n(>M*,z)` lik **1,1096–3,4825** for ST og **1,1096–5,7655** over alle tre
   preskripsjoner (108/108 rader > 1). Ved `log M* = 9,0`, `z = 8–9`: **1,2018–1,4192**
   (PS 1,2949–1,4192; ST 1,2018–1,2830; Tinker 1,2341–1,3321).
3. **Kilden til «3–10× ved log M*=9,0, z=8–9»** er EFC-arbeidsnotatet Magnusson 2026
   (DOI `10.6084/m9.figshare.31059964`), **ikke** den fagfellevurderte COSMOS-Web-SMF-en.
   Notatets tabell 1 gir `Ratio_H = 10,4×` ved z=8–9 (3,1–10,6× over z=5–10 — «3–10×» er
   hele z=5–10-spennet) og `Ratio_B = 259×` mot Behroozi+19 «upper envelope», fra **rå
   COSMOS2025-tellinger uten seleksjonsfunksjon**, i **deg⁻²**. Shuntov+2025 (A&A, DOI
   `10.1051/0004-6361/202452570`) rapporterer forhøyede abundanser av massive systemer kvalitativt ved `z > 7,5`
   og ved `log M* > 10,5`; ingen 3–10× ved log M*=9,0, z=8–9.
4. **Konflikten er i dag (iii): ikke dømmbar som spenning.** Venstre og høyre side er ikke
   samme størrelse (modellens EFC/ΛCDM-forhold i kjeden mot arbeidsnotatets telling mot to
   ulike referanser, i deg⁻²); den forseglede prediksjonstabellen er ikke instantierert; og
   det finnes ingen seleksjonskorrigert `n(>M*,z)` på det forseglede gridet. Retningen er
   felles (mer høy-z-struktur enn ΛCDM-referansen). En amplitude-dom kan bare formuleres mot
   rå-tall og er da ikke like-for-like; et «underskudd i modellamplituden» er ikke etablert.
5. **Fellen i referanseimplementasjonen er målt:** `src/jwst_hmf_prereg_v4.py:110–113`
   normaliserer begge modeller med ΛCDMs `D(1)` (`norm = D_lcdm[-1]`), dvs. felles
   normalisering (B), der EFC/ΛCDM < 1 i 108/108 (0,005669–0,5986; underskudd 1,67–176,4×).
   Kortets «0,076 ved z=7, log M*=11» og «3–4 størrelsesordener» er **ikke reprodusert**:
   målt 0,1061 (PS), 0,2012 (ST), 0,1560 (Tinker), dvs. 5,0–9,4×. Ingen publiserte tall i
   v4-deponatet finnes å påvirke; demoscriptet er påvirket.
6. **En senere B3-Δχ²** vil sammenligne `n_obs(>M*,z)` mot `n_EFC(>M*,z)` på det forseglede
   gridet med `Δχ² = χ²_EFC − χ²_ΛCDM` og `C` = data-kovariansen (v4 §4 l.184–198), men
   først når ti navngitte premisser er låst (§7). Dette er metode, ikke kjøring.

---

## 1 · Objekt og pinner

Objektene er (a) den forseglede pre-registreringen `jwst_hmf_prereg_v4_FINAL.pdf` (DOI
`10.6084/m9.figshare.32149654`, v4) med referanseimplementasjon og demo, (b) EFC-arbeidsnotatet
`Magnusson_2026_COSMOS_Galaxy_Excess.pdf` (DOI `10.6084/m9.figshare.31059964`), og (c) den
fagfellevurderte COSMOS-Web-SMF-en (Shuntov+2025) med COSMOS2025-katalogen, som er den
observasjonssiden litteraturen faktisk kan gi.

| Kilde | Sti / id | sha256 |
|---|---|---|
| v4-PDF | `docs/papers/efc/jwst_hmf_prereg_v4/jwst_hmf_prereg_v4_FINAL.pdf` | `c3eba1855d1fdee8aaeecef8867606982aaf4c5e478c04ccff1d4afcf308fe01` |
| v4-kode | `docs/papers/efc/jwst_hmf_prereg_v4/src/jwst_hmf_prereg_v4.py` | `f4f30417e724a02d4db29d1c1931939dd0a835f4dd7dffa026fc344e997b3f53` |
| v4-parametre | `docs/papers/efc/jwst_hmf_prereg_v4/data/parameters.json` | `3540cd046f83b0f56815090be183b39125c7e58eb574526bc540da8fd8c493c1` |
| v4-index | `docs/papers/efc/jwst_hmf_prereg_v4/index.json` | `a5448f27fadc76bcf57e25028808a122de71a8788f12838b27462beac9a23ca2` |
| Magnusson 2026 COSMOS | `docs/papers/efc/observed-galaxy-abundances-at-z-6-exceed-halo-limited-predictions-in-COSMOS-web/Magnusson_2026_COSMOS_Galaxy_Excess.pdf` | `bf884e64c26bb550cb545ef89a1b62793be8f35ce78ce0aef2ac771380388351` |
| Shuntov+2025 (SMF) | arXiv:2410.08290v1 (A&A DOI `10.1051/0004-6361/202452570`, publ. 2025-02-27) | `32c990d49914e6d40f01f9854a4e9834940012f7a45079501df33d85500a13f9` |
| COSMOS2025 (katalog) | arXiv:2506.03243v1 (A&A DOI `10.1051/0004-6361/202555799`, publ. 2025-12) | `6415895b642cd7cfb92992383bb70f1ceb7e7c62d94b523acfab1e1c51f5cc06` |
| N2-resultater | `BEVIS-t_403b712c-analyse.tar.gz` (`table_A_B_108.csv` `e7a45c5b…e450`) | `240428ef5e746a281b3c3e358ade590916df9f95a016aee45cce3c77cd72f2d8` |
| N3-resultater | `BEVIS-t_a07f431c-analyse.tar.gz` | `7ed35be7178b64da2509b7ea7939a2180da32ae7a89a5c88c4dcc7d1caaaca75` |

DOI-ene er slått opp via Crossref (A&A) og DataCite (figshare) 2026-12-19:
`10.1051/0004-6361/202452570` = «COSMOS-Web: Stellar mass assembly in relation to dark matter
halos across 0.2 < z < 12 of cosmic history», Shuntov et al., A&A 2025;
`10.1051/0004-6361/202555799` = «COSMOS2025: The COSMOS-Web galaxy catalog …», Shuntov, Akins
et al., A&A 2025; `10.6084/m9.figshare.31059964` = «Observed Galaxy Abundances at z > 6
Exceed Halo-Limited Predictions in COSMOS-Web», 2026;
`10.6084/m9.figshare.32149654` = v4-pre-registreringen, 2026.
51/51 pinner (linje + ordrett sitat) er verifisert mot tekstuttrekket/kildefila; se
`pins.json` og `build_pins.py` (kjør: 51/51 treff). For PDF-ene er linjenummeret
`pdftotext -layout`-uttrekkets linje, ikke sidetallet.

Arbeidstreet: `wt/t_0009520b` @ `dfa298ba`; filene over er uendrete siden `bbe78fc0`
(samme sha256 som N1–N3 brukte).

---

## 2 · Premissregister (før første tall)

| Felt | Innhold |
|---|---|
| **Forklaringsretning** | Klasse E: effektiv modell bygd på ΛCDM-bakgrunn `E(a)`, Planck-forankret `P_lin`, og en **pålagt** modifikator `µ(a) = 1 − B g(a)` i vekstligningen (v4 §2.1–2.3, l.71–91). Dette er **geometri-/masse-først** slik v4 forutsetter det — ikke EFCs kontraktfestede retning (EF og S co-primære → griddynamikk → kontinuumsgrense → effektiv metrikk). Ingenting her sier noe om EFCs ontologi. Kilde: v4 §1–§2, `index.json` `core_equations`. |
| **Variabelstatus** | `n(>M*,z)`: forseglet observabel (v4 l.143), kumulativ, men `log10(M*/M⊙)` (l.146) mens kjeden er en **halo-massefunksjon** (Eq. 7) og koden tar `M` i `h⁻¹ M⊙` (kode l.18–25, 129–153). `M*` i data = stjeremasse (inferert); `M_h` = halo-masse (utledet); **SMHM-mapping = `UNMAPPED`** i v4 (`identical mapping`, l.63, uten formel); `D(a)` = emergent fra `µ(a)`; `σ8` = normalisering (Plancks `0,8102`); `n_obs` i Magnusson 2026 = projisert telling i `deg⁻²` (Tabell 1), ikke komovolumtetthet `Mpc⁻³`. |
| **Regimegrense** | Forseglet grid `z ∈ {7,8,9,10,11,12}` (l.145), `log10(M*/M⊙) ∈ {8,5…11,0}` (l.146); `DERIVED` 6 × 6 × 3 = 108 celler (l.148). Datasidens egne grenser: COSMOS-Web-SMF 15 z-bin, `7,5 < z < 8,5` og `8,5 < z < 10,0` (Tabell G.1), massekompletthet ned til `logM* = 7,5–8,8` (l.29). Parametrene `(B, zt, n)` er `ASSUMED` placeholders `(0,04; 3,0; 4,0)` inntil `vc 4ea464e38b5f`. |
| **Hva artefaktet forutsetter** | (a) at `(B, zt, n)` blir fastsatt av den felles `S(z)`-tilpasningen (`vc 4ea464e38b5f`, «currently pending», l.42); (b) at en identisk SMHM-mapping finnes og brukes på begge modeller (l.63) — formelen er `UNMAPPED`; (c) at en `n(>M*,z)`-måling på gridet kan dannes av datasettene i §3 (N3: 0/5 §3-etiketter brukbare 1:1); (d) at `N` og `C` fastsettes ved «step 6» (l.186–190, 239); (e) for tallene som siteres her: at `(B, zt, n) = (0,04; 3,0; 4,0)` og konvensjon A (`D(1)=1` per modell) brukes. |

---

## 3 · P1 — Hva prediksjonen faktisk er under A

**Hva v4 forsegler (SOURCE-STATED, v4):** kjeden `g(a) → µ(a) → D(a) → σ(M,z) → n(M,z)`
(Eq. 5, l.106–115), gridet (l.143–147, `V4-01..03`), og den strukturelle forpliktelsen at den
fulle 108-raders tabellen er «the sealed prediction object» med SHA-256-hash «appended to
this document as Appendix A in the deposited version» (l.148–149, `V4-04..05`).

**Hva den deponerte PDF-en faktisk inneholder (VERIFIED):** ingen talltabell, ingen
Appendix A, ingen hash. Strengen «Appendix» forekommer **én** gang i uttrekket (l.149 — løftet).
v4 sier selv at tallene «are computed once the gate parameters (B, zt, n) are fixed … currently
pending; that step is not yet executed and is not sealed in this document» (l.40–44, `V4-06..07`).
`index.json` har `delta_chi2: null`, `significance_sigma: null`. **Den forseglede
prediksjonen er derfor en forseglet *form*, ikke forseglede tall.** Tallene som sirkulerer
er DRY_RUN med placeholders (N2; parameterene `B=0.04, zt=3.0, n=4.0`, `parameters.json`
`default_placeholder`).

**Under A (D1 låst 2026-12-02; eierord 2026-12-19: «samme σ8 i dag, D(1)=1 for begge modeller»):**
A = hver modell normaliseres til sin egen `D(1)=1`. N2 målte: `D_EFC^A(1) = D_LCDM^A(1) = 1,0`
(avvik 0,0), `σ8(0) = 0,8102` for begge (rundtur 4,1e-16), og
`D_EFC^A/D_LCDM = 1,0255` (z=7) → `1,0376` (z=12) (N2 `D_table`). Siden `σ(M,z) = D(z)·σ0(M)`
og masseterskelen er fast, blir `n(>M*,z)` større i EFC enn i ΛCDM når `D^A_EFC > D_LCDM`.

**Målte tall, DRY_RUN under A (kumulativ `n(>M*,z)`, EFC/ΛCDM; `results.json` K3 og N2
`table_A_B_108.csv`):**

| z | logM* | PS | ST | Tinker |
|---|---|---|---|---|
| 7 | 8,5 | 1,1581 | 1,1096 | 1,1246 |
| 7 | 9,0 | 1,1989 | 1,1375 | 1,1576 |
| 7 | 11,0 | 1,5865 | 1,3909 | 1,4645 |
| 8 | 9,0 | 1,2949 | 1,2018 | 1,2341 |
| 9 | 9,0 | 1,4192 | 1,2830 | 1,3321 |
| 12 | 11,0 | 5,7655 | 3,4825 | 4,3147 |

Omfang: z=7 over alle masser: PS 1,1581–1,5865, ST **1,1096–1,3909**, Tinker 1,1246–1,4645.
z=12: PS 1,8063–5,7655, ST 1,5233–3,4825, Tinker 1,6291–4,3147. Alle 108 rader: **1,1096–5,7655**
(108/108 > 1).

**Etterprøving av kortets tall (K3):**

| Kortet sier | Målt | Dom |
|---|---|---|
| «1,10–1,39 ved z=7 (log M*=11: 1,39)» | ST: 1,1096–1,3909; alle preskripsjoner: 1,1096–1,5865 | reprodusert **for ST**; «1,10–1,39» er ST-spesifikt |
| «opptil 3,47 ved z=12 (log M*=11)» | ST 3,4825; PS 5,7655; Tinker 4,3147 | reprodusert **for ST** (3,4825) |
| «ved log M*=9,0 er den 1,14–1,42 ved z=8–9» | z=8–9: 1,2018–1,4192 (ST/PS/Tinker). 1,1375 er ST ved **z=7**; over z=7–9: 1,1375–1,4192 | **delvis** — intervallet stemmer for z=7–9, ikke z=8–9 |
| «0,876» og «referanseimplementasjonen bruker felles norm (B)» | `compute_growth()` l.110–113; `D_EFC(1)=0,876095` | reprodusert (N2; K1) |
| `NORMALISERING-v4-20261202.md` §3b som kilde | filen finnes **ikke** i miljøet (søkt i arbeidstreet og `/opt/agent-work`, maks dybde 2) | kliden kan ikke løses opp (F7); tallene er reprodusert fra N2s egen kjøring |

---

## 4 · P2 — Hva observasjonene sier (eksakt kilde, ikke sammendrag)

### 4.1 Kilden til «3–10× ved log M*=9,0, z=8–9»

**Magnusson, M. (2026). Observed Galaxy Abundances at z > 6 Exceed Halo-Limited Predictions
in COSMOS-Web. figshare, DOI `10.6084/m9.figshare.31059964`** (PDF sha `bf884e64…`;
DataCite-tittel og år verifisert 2026-12-19). Dette er et **EFC-arbeidsnotat**, ikke en
fagfellevurdert artikkel.

- **Utvalg** (§2.2, l.56–59, `COS-04..05`): `26 288` galakser fra COSMOS2025-katalogen med
  `z_phot > 5`, gyldig `logM* > 0` og gyldig SFR; mengden `logM* > 9`; areal `0,54 deg²`;
  `n_obs = N_obs / 0,54 deg²`; ingen kompletthets- eller seleksjonsvekting («our counts are
  conservative lower limits»).
- **Halo-grensen** (§3.2, l.67–75, `COS-06`): `ε = 1`, `f_b = Ω_b/Ω_m = 0,16`, Sheth–Tormen
  (1999) HMF med Planck 2018 (`Ω_m=0,315, Ω_b=0,049, h=0,674, σ8=0,811`), `M_200c`.
- **Tabell 1** (l.90–102, `COS-07..10`): observabel «n in deg^-2», kolonner `z | N_obs | n_obs |
  n_Behr | Ratio_B | n_halo | Ratio_H`. Radene:
  - z=5–6: 2505 | 4639 | 200 | 23× | 1500 | 3,1×
  - z=6–7: 1720 | 3185 | 80 | 40× | 800 | 4,0×
  - z=7–8: 1673 | 3098 | 25 | 124× | 400 | 7,7×
  - **z=8–9: 1120 | 2074 | 8 | 259× | 200 | 10,4×**
  - z=9–10: 571 | 1057 | 2 | 529× | 100 | 10,6×
- **Abstrakt** (l.19–20, `COS-02..03`): «at z > 8, observations exceed even the unphysical
  epsilon = 1 halo limit by factors of 3-10x»; §4.1 (l.104–106, `COS-11`) gjentar «At z > 8,
  observations exceed even the unphysical epsilon = 1 limit by factors of 3-10x».

**Målt avvik i kilden (F2):** Tabell 1 gir `Ratio_H = 10,4×` (z=8–9) og `10,6×` (z=9–10), og
`3,1×`/`4,0×` ved z=5–7. Intervallet «3–10×» er altså tabellens `Ratio_H`-spenn over
**z=5–10** (3,1–10,6×), ikke over z>8; abstraktets «at z > 8 … 3-10x» strider mot kildens egen
tabell. `Ratio_H` er mot `ε = 1`-halogrensen (ikke ΛCDM); notatets ΛCDM-referanse (Behroozi+19
SMF «upper envelope») gir `Ratio_B = 259×` ved z=8–9. Observabelen er i **deg⁻²** (projisert),
ikke komovolumtetthet.

### 4.2 Den fagfellevurderte COSMOS-Web-SMF-en

**Shuntov, M. et al. (2025). COSMOS-Web: Stellar mass assembly in relation to dark matter
halos across 0.2 < z < 12 of cosmic history. A&A, DOI `10.1051/0004-6361/202452570`
(arXiv:2410.08290v1; Crossref verifisert 2025-02-27).** Katalog: **COSMOS2025** (Shuntov,
Akins, Paquereau et al. 2025, DOI `10.1051/0004-6361/202555799`).

- **Utvalg/seleksjon:** `0,53 deg²` (0,534; effektivt **0,431 deg²** etter stjernemasker, l.266),
  `m_F444W < 27,5` (~80 % kompletthet, l.268, 377), `M* > M_lim(z)`, `P(z) > 25 %` (l.348),
  AGN/LRD-fjerning, `1/Vmax`-estimator (l.366); 15 z-bin, massekompletthet ned til
  `log M*/M⊙ = 7,5–8,8` (l.29). Høy-z-binnene er **`7,5 < z < 8,5`** (704 galakser) og
  **`8,5 < z < 10,0`** (209) og `10,0 < z < 12,0` (27) (Tabell G.1, l.2668/2677), ikke z=8 og
  z=9 hver for seg.
- **Hva de rapporterer om overskudd:** abstrakt (l.31–32, `SMF-03`): «At z > 5, we find
  increased abundances of massive (log M⋆/M⊙ > 10.5) systems compared to predictions from
  semi-analytical models and hydrodynamical simulations». §6.5 (l.1332–1335, `SMF-09..10`):
  «Overall, there is a relatively good agreement … especially out to z ∼ 7. At z > 7.5 our
  measurements are consistently above the simulations.» §6.5 (l.1468–1472, `SMF-11..13`):
  «Out to z ∼ 7 our results agree with the no FFB regime; while at higher redshifts our SMF
  would be consistent with an evolving ε_max^FFB of ∼ 0,1 at z ∼ 8 to ∼ 0,2–0,5 at z > 8,5.»
  **Ingen** tallfestet 3–10× ved `log M* = 9,0`, `z = 8–9`; ingen trykt kumulativ `n(>M*)`-tabell
  for det forseglede gridet (bare SMF-parametre i Tabell G.1 og figurer).
- **Dom (F3):** Den fagfellevurderte litteraturen sier at det er et overskudd av massive
  systemer ved høy z, men (i) ved `log M* > 10,5` i abstraktet, (ii) kvalitativt ved `z > 7,5`,
  (iii) ikke ved `log M* = 9,0, z = 8–9` som tall. Det er arbeidsnotatet som bærer «3–10×».

---

## 5 · P3 — Hva konflikten består i

### 5.1 Port null: hvilket spørsmål svarer hver side på?

| # | Kontroll | Venstre side: v4-modellen (klasse E) | Høyre side: Magnusson 2026 Tabell 1 |
|---|---|---|---|
| 1 | Spørsmålsidentitet | Hva er `n_EFC(>M*,z) / n_ΛCDM(>M*,z)` for en **identisk** kjede (samme `P_lin`, HMF-preskripsjon og SMHM), i komovolum? | Hvor mye overstiger en **rå katalogtelling** to valgte referanser (`Behroozi+19 upper envelope`; `ε=1`-halogrensen)? |
| 2 | Ontologisk objekt | Halo-massefunksjonen i kjeden (halo-masser), via en `UNMAPPED` SMHM til stjeremasse | Stjeremasser (inferert fra SED), katalogutvalg `z_phot > 5`, uten kompletthetskorreksjon |
| 3 | Matematisk representasjon | `n(>M*,z)` = ∫ dn/dlnM dlnM, `h³ Mpc⁻³` (kode: `M` i `h⁻¹M⊙`, `RHO_M0` i `h²M⊙/Mpc³`) | `n_obs = N_obs/0,54 deg²`, `deg⁻²`; `Ratio_B`, `Ratio_H` er forhold til to ulike referanser |
| 4 | Regime | `z = 7–12`, `log M* = 8,5–11,0`, tre preskripsjoner, placeholders | `z = 5–10` i 1-dex-bin; `log M* > 9`; ingen massekompletthetsgrense |
| 5 | Sammenlignbarhet | — | **Ikke direkte sammenlignbare**: ulik observabel (volumtetthet vs projisert `deg⁻²`), ulik referanse (egen ΛCDM-kjede vs Behroozi+19/`ε=1`), ulik massekonvensjon (`M` vs `M*`; `h`), og modellens tall er placeholders |

Klassifisering (R30): dette er **ikke** en «reell motsetning» mellom to svar på samme spørsmål,
og ikke bare en «nivåforskjell»: sidene er delvis **ikke sammenlignbare** (observabel, enhet,
referanse, utvalg). Det som *er* sammenlignbart, er **retningen**: modellen gir `EFC > ΛCDM` i
108/108 rader, og observasjonene rapporterer mer enn referansene i alle bin (Magnusson 2026
Tabell 1; Shuntov+2025 kvalitativt ved `z > 7,5`). Retningen er felles.

### 5.2 De tre alternativene, med målbare størrelser

| Alternativ | Kriterium | Målt nå |
|---|---|---|
| **(i) Spenning** | Krever samme observabel, samme referanse og en avstand (f.eks. Δχ² eller σ) | **Ikke etablert.** Ingen like-for-like observabel finnes på det forseglede gridet; ingen Δχ² er kjørt (utenfor mandat); observasjonens tall er i `deg⁻²` mot en annen referanse. |
| **(ii) Underskudd i modellamplituden** | Krever at den observerte «overskuddsfaktoren» er definert mot modellens egen ΛCDM-referanse og samme terskel | **Ikke etablert.** Modelen under A gir 1,20–1,42 ved `logM*=9,0, z=8–9` (placeholders). Arbeidsnotatets `Ratio_B` på 259× og `Ratio_H` på 10,4× er andre forhold (mot Behroozi+19 hhv. `ε=1`, rå `deg⁻²`-telling). Å lese 259/1,3 ≈ 200× eller 10,4/1,3 ≈ 8× som «modellens underskudd» ville sammenligne ulike størrelser (Port null). |
| **(iii) For lite spesifisert i data til å dømmes** | Ingen seleksjonskorrigert `n(>M*,z)` finnes på det forseglede gridet; prediksjonen er ikke instantierert | **Dette er status.** Konkret: (a) v4 forsegler form, ikke tall (prediksjonen venter på `(B,zt,n)`); (b) den fagfellevurderte SMF-en har bin `7,5–8,5` og `8,5–10,0`, ikke `z=8` og `z=9`, og tersklene `8,5`/`9,0` ligger på/under massekompletthetsgrensen ved høy z (N3); (c) arbeidsnotatets tall er råtellinger uten seleksjonsfunksjon; (d) SMHM-mappingen er `UNMAPPED` i v4. |

**Målbare størrelser som styrer gapet (alle målt her):**

- Modellens radius i A: `EFC/ΛCDM` ved `logM*=9,0` er 1,1375 (z=7, ST) → 1,2830 (z=9, ST) →
  1,6664 (z=12, ST); ved `logM*=11,0` er den 1,3909 (z=7, ST) → 3,4825 (z=12, ST), og opptil
  5,7655 (PS, z=12).
- Terskelfølsomhet (K2, samme kumulative definisjon, A): en forskyvning av
  masseterskelen på `δ = 0,17 / 0,24 / 0,30 dex` endrer `n(>M*)` med faktorer
  `1/0,55 … 1/0,34` (ST, z=8) og `1/0,52 … 1/0,31` (ST, z=9); over preskripsjonene
  `1,8–4,0×`. En 0,17 dex `h`-konvensjon eller 0,24 dex IMF-konvertering er altså en faktor
  ~2–3, ikke to størrelsesordener.
- Observasjonens tall ved `z=8–9`: `n_obs = 2074 deg⁻²` (N=1120), `Ratio_H = 10,4×`,
  `Ratio_B = 259×` (Magnusson 2026 Tabell 1); `Shuntov+2025` ingen tallfestet faktor ved
  denne terskelen.

---

## 6 · P4 — Fellen i referanseimplementasjonen

**Koden (VERIFIED, fast pinnet):** `src/jwst_hmf_prereg_v4.py` l.97 lover «normalised so
D(a=1)=1 for LCDM»; l.106–113:

```
106    # Normalise: compute LCDM growth to get D_LCDM(1) for reference
107    sol_lcdm = solve_ivp(growth_ode, ln_a_span, y0, args=(0.0, zt, n_gate), ...)
109    D_lcdm = sol_lcdm.y[0]
110    # Normalise both so that LCDM D(1) = 1
111    norm = D_lcdm[-1]
112    D_arr = D_arr / norm
113    D_lcdm_normed = D_lcdm / norm
```

`compute_growth()` bruker altså ΛCDMs `D(1)` som felles norm for begge modeller. Målt:
`D_EFC(1) = 0,8760951576` (N2 M1/M4; gjentatt i K1). Under låst D1 = A skal hver modell ha
egen `D(1) = 1`; kodeveien kjører dermed **konvensjon B** (felles normalisering).
N2 viste at A og B gir **motsatt fortegn** i 108/108 rader (A: 1,1096–5,7655; B:
0,005669–0,5986) — skillet er operativt.

**Kortets tall etterprøvd (K1/K3):**

| Påstand i kortet | Målt | Kommentar |
|---|---|---|
| «EFC/ΛCDM er 0,076 ved z=7, log M*=11» | z=7, logM*=11 (kumulativ `n(>M*)`): PS 0,1061, ST **0,2012**, Tinker 0,1560; `dn/dlnM` samme punkt: 0,1234 / 0,2304 / 0,1803; demo-gridpunktet 10,9483: 0,1307 / 0,2399 / 0,1891 | **ikke reprodusert** som 0,076. (Tallet 0,07687 finnes i N2 som ΛCDM `n(>10^9)` ved z=9 — ingen påstand om sammenheng.) |
| «underskudd på 3–4 størrelsesordener» | maksimalt underskudd i 108 rader: **176,4× = 2,25 dex** (PS, z=12, logM*=11); ved z=7/logM*=11: 5,0–9,4× (0,70–0,98 dex) | **ikke reprodusert**; 3–4 dex krever faktor 10³–10⁴ |
| «motsatt fortegn» | B < 1 i 108/108; A > 1 i 108/108 | reprodusert |
| «falsifisert av JWST-overskuddet» | B-branen er retningsmessig motsatt av det observerte overskuddet; en falsifikasjonsdom etter v4 §4 (Δχ²/>3σ) er **ikke** kjørt og kan ikke kjøres uten datasett/prediksjon | «motsatt fortegn» er målt; «falsifisert» er ikke en kjørt dom |

**Kan feilen ha påvirket publiserte tall eller demonstrasjonsutskrifter? (K5)**

- **Deponert v4-PDF (`c3eba185…`):** inneholder ingen numeriske `n(M,z)`-verdier og ingen
  Appendix A/hash (målt: «Appendix» én forekomst, l.149; PDF-en er 7 sider). Ingen tall å påvirke.
- **`index.json` / `metadata.json` / `README.md` / `ai_manifest.json`:** ingen numeriske
  prediksjonsverdier; `index.json` `delta_chi2` og `significance_sigma` er `null`. README-ens
  «Key Result» er kvalitativ.
- **Ledger/evidence-register:** `docs/validation-ledger/data/ledger.json` l.3133 og
  `evidence-register.json` l.648 har DOI `32149654` med tittel/kategori, ingen tall.
  `docs/public/EFC_Validation_Ledger.html` l.2119 og `EFC_Changelog.html` l.340 har
  tittel/DOI og «sealed prediction, T2», ingen tall.
- **Demoscriptet `examples/demo_jwst_hmf_prereg_v4.py`:** kaller `compute_growth(B)` og
  `compute_growth(0.0)` (l.32–37) og skriver `EFC/LCDM=`-forhold (l.76–79) og plotter
  `hmf_efc_vs_lcdm.png` (l.105) fra den samme kodeveien. **Kjørt som levert gir det
  ratioer < 1** (opp til 0,24 for `dn/dlnM` ved z=7, logM=11; kumulativt 0,20 ST) og en figur
  der EFC ligger **under** ΛCDM — feil fortegn for A. Det er den eneste påvirkede utskriften.
  **Ingen** generert demo-utskrift eller `hmf_efc_vs_lcdm.png` er committet i repoet (målt søk
  i `docs/`, `reports/`, `scripts/`, `src/` og hele `jwst_hmf_prereg_v4/`-mappen — 0 treff
  utenom skriptet selv), og ingen git-oppføring inneholder en demo-utskrift.
- **Derfor:** ingen publisert tall fra v4-pakken er påvirket, fordi ingen publiserte tall
  finnes. Men referanseimplementasjonen og demoen er pakkens kjørbare flate; kjørt uendret
  produserer de konvensjon B (motsatt fortegn) og kan ikke brukes til å generere den forseglede
  108-raders tabellen under A.

**Hva som må merkes (ikke endret her — v4 er frosset, R11):**

1. **Addendum/errata på DOI `32149654` (eller på pakken, om eieren velger det):**
   `src/jwst_hmf_prereg_v4.py:110–113` implementerer felles normalisering (B); koden kjørt
   uendret kan ikke produsere D1 = A-tabellen; enhver 108-raders tabell generert fra den må
   merkes konvensjon B og ikke A. Rettelsen er å normalisere hver modell med sin egen `D(1)`
   (N2: A gir `D(1)=1` eksakt og `σ8=0,8102` for begge).
2. **`examples/demo_jwst_hmf_prereg_v4.py`:** utskrift/figuren er B-normalisert; markér i
   addendum at demoen viser felles normalisering og ikke den forseglede A-konvensjonen.
3. **Før en 108-raders tabell forsegles:** generér den med A-veien og bekreft `D(1)=1` for
   begge modeller og `σ8 = 0,8102`, og hashens den som v4 §2.5 lover. Den forseglede formen
   står uendret.

---

## 7 · P5 — Hva en senere B3-Δχ² vil sammenligne (metodebeskrivelse, ikke kjøring)

**Ikke kjørt her; ingen Δχ², ingen dom.**

**Definisjonen som allerede er forseglet (v4 §4, l.184–198):** `χ² = Δᵀ C⁻¹ Δ`, der
`Δ_i = n_obs(>M*, z_i) − n_EFC(>M*, z_i)` over `N` datapunkter; `C` = datakovariansen inkl.
katalogstatistikk og Poisson per z-bin; `k = 0` (ingen frie parametre på HMF-nivået); `DOF = N`;
`Δχ² ≡ χ²_EFC − χ²_ΛCDM`; aksept `Δχ² < 4` når minst to av tre preskripsjoner er konsistente;
falsifikasjon ved `>3σ` over z-gridet (kombinert χ² mot `DOF = N`) under alle tre, eller ved
at noen av `(B, zt, n)` må avvike mer enn 1σ fra felles-tilpasningsverdiene. `(B, zt, n)`
re-fittes ikke på HMF-nivået.

**Observabel:** kumulativ `n(>M*,z)` i **samme** enhet og definisjon på begge sider (komovolum
`h³ Mpc⁻³` for modellen; en `n_obs` må derfor være en volumtetthet, ikke `deg⁻²`), på det
forseglede gridet `z ∈ {7,…,12}`, `log10(M*/M⊙) ∈ {8,5…11,0}`, for PS, ST og Tinker.

**Utvalg og seleksjon:** et utvalg med dokumentert seleksjonsfunksjon og massekompletthet.
Per N3 er det bare COSMOS-Web-SMF-en (Shuntov+2025, `1/Vmax`, `m_F444W<27,5`, `M*>M_lim(z)`,
`P(z)>25 %`, AGN/LRD-fjerning) som har begge deler; dens bin er `7,5<z<8,5` og `8,5<z<10,0`
(og `10<z<12`, «likely incomplete» med 27 objekter), dvs. 12 av 36 celler + én samlet 10–12-bin
(N3-dekning). En B3 må enten innsnevre gridet til de cellene som dekkes 1:1 (og dokumentere
det), eller avtale en binning på forhånd. Tersklene `8,5` og `9,0` ligger på/under
massekompletthetsgrensen ved høy z (N3; l.29: kompletthet ned til 7,5–8,8).

**Data og kilder:** `COSMOS2025 DR1 v1.1` (versjon pinnet; v4 l.239 lover «catalog versions
current at the time of step 6»), med katalog-DOI `10.1051/0004-6361/202555799` og SMF-DOI
`10.1051/0004-6361/202452570`. v4 §3-etikettene (Labbé 2023, Harikane 2024, «CEERS-2024 public
catalog», Boylan-Kolchin 2023) er **ikke** brukbare 1:1 for gridet (N3: 0/5) og må erstattes
eller erkjenne at de ikke gir `n(>M*,z)`.

**Ti premisser som må være låst før en B3-Δχ² kjøres (ingen av dem er låst av dette kortet):**

| # | Premiss | Status nå |
|---|---|---|
| 1 | Den forseglede 108-raders tabellen under **A** eksisterer, med SHA-256-hash (v4 §2.5, l.148–149; l.232–233) | **mangler** — form forseglet, tall ikke generert |
| 2 | `(B, zt, n)` fra felles `S(z)`-tilpasning `vc 4ea464e38b5f` (v4 l.42; `index.json`) | **pending/blokkert** (B1, N3) |
| 3 | Konvensjon A i kodeveien: `D(1)=1` per modell, `σ8(0)=0,8102` for begge (D1 låst 2026-12-02; N2) | låst som beslutning; **referansekoden implementerer B** (§6) |
| 4 | SMHM-mapping: identisk for EFC og ΛCDM, eksplisitt formel med proveniens (v4 l.63; `index.json` l.94) | **`UNMAPPED`** i v4; bare operativ kandidat i materialet er Shuntovs abundance-matching (selv ΛCDM-utledet, N3) |
| 5 | Massekonvensjon: stjeremasse vs halo-masse; `M` i `h⁻¹M⊙` vs `M⊙`; `h=0,6766` vs `0,70` (0,17 dex); IMF (Chabrier vs Salpeter, 0,24 dex) | **åpen** (N3 F5; h- og IMF-forskjeller er målbare faktor ~2–3, K2) |
| 6 | Datasett + versjon + seleksjonsfunksjon + massekompletthet per bin; hvilken COSMOS-Web-måling | **åpen** — N3 fant 0/5 §3-etiketter brukbare; SMF-en er ikke navngitt i §3 |
| 7 | Tilpasningssett vs valideringssett atskilt (vilkår 14; N3: alle fire dataetiketter i tilpasningens `data_source` går igjen i v4 §3-valideringssettet) | **ikke atskilt som dokumentert** (N3) |
| 8 | `N` og kovariansen `C` (inkl. kosmisk varians, ikke bare «catalog statistical + Poisson», v4 l.186) | **åpen** — v4 utsetter til step 6; kosmisk varians mangler i v4s definisjon |
| 9 | ΛCDM-referansen på samme grid, samme `P_lin`, samme preskripsjon og samme mapping (for `Δχ² = χ²_EFC − χ²_ΛCDM`) | må spesifiseres (kjeden har den; ikke kjørt) |
| 10 | Ingen re-fit av `(B,zt,n)`; aksept/falsifikasjon som i v4 l.191–198; observabel uten blanding av `deg⁻²` og `Mpc⁻³` | låst i v4; må håndheves i kjøringen |

I tillegg: v4 l.145–146 kaller terskelen `log10(M*/M⊙)` mens kjeden er halo-massefunksjonen;
en B3 må si hvilken av de to `M*` er og hvordan mappingen går (premiss 4–5), ellers er
`Δ_i` ikke definert som samme størrelse på begge sider.

---

## 8 · Leveranseporten (Gate 0 §0.5) — seks punkter

| # | Krav | Status |
|---|---|---|
| 1 | Alle fem ledd dokumentert per tall | **ja** — kjeden for modellens tall: D1 (eierord 2026-12-02) → `D^A(1)=1`/`σ8=0,8102` (N2) → `compute_growth`/`sigma_M`/`dndlnM` → `n(>M*)` (N2, K1–K3) → reprodusert 108-rader (N2 CSV; `n4_measure.py`). Observasjonstallene: kildepinne (DOI + fil + linje + sitat) i `pins.json` (51/51) + tabellutdrag (Magnusson 2026 Tabell 1; Shuntov+2025 §6.5, Tabell G.1). **Unntak:** kilden `NORMALISERING-v4-20261202.md` finnes ikke i miljøet (F7); tallene hviler på N2s egen kjøring. |
| 2 | Hvert ledd har `U`/`A`/`T` | **ja** — §2 (premisser `A`), §3–§7 merker målt som `T`, utledet som `U`, antatt som `A`; statuskodene `SOURCE-STATED`/`DERIVED`/`VERIFIED`/`ASSUMED`/`UNMAPPED` er brukt gjennomgående. |
| 3 | Alle antakelser har kilde og begrunnelse | **ja** — D1 (eierord 2026-12-19 + N2/D1-spec), placeholders `(0,04;3,0;4,0)` (`parameters.json`), σ8=0,8102 (kode l.20), grid (v4 l.143–148), Magnusson-utvalget (§2.2, l.56–59), Shuntov-utvalget (l.266–377), SMHM mangler (l.63) — og er flagget som `UNMAPPED`. |
| 4 | Alle ligninger sporbare til kildelinje eller utledning | **ja** — v4 l.71–91 (Eq. 2–4), l.96–115 (Eq. 5–7), l.184–198 (§4); kode l.18–25, 72–91, 94–114, 129–153, 193–219; `n(>M*)`-integralet definert i N2 og `n4_measure.py` (trapes, lnM-grid 4001, øvre grense 1e16 `h⁻¹M⊙`). |
| 5 | Avvik fra rekkefølgen registrert | **ja** — §9 F1–F10. Merk: K1 (`check_bug_numbers.py`) ble kjørt før PREREG ble skrevet (lesekontroll); registrert i PREREG.md og her. |
| 6 | Eksplisitt lukkingstype | **`betinget`** (klasse E). Samlet leveransestatus **`INCOMPLETE`** for prediksjonssiden: kilden `NORMALISERING-v4-20261202.md` er ikke løselig, `(B,zt,n)` er placeholders, den forseglede 108-raders tabellen finnes ikke, og ingen seleksjonskorrigert `n(>M*,z)` på gridet finnes. `PASS` er reviewerens ord. |

---

## 9 · Funn og avvik (registrert, ikke rettet)

| ID | Funn | Type | Status |
|---|---|---|---|
| **F1** | Den deponerte v4-PDF-en (`c3eba185…`) inneholder ingen 108-raders talltabell, ingen Appendix A, ingen SHA-256-hash; «Appendix» forekommer én gang (l.149, et løfte). v4 sier selv at tallene ikke er forseglet (l.42). Den forseglede prediksjonen er en form, ikke tall. | forsegling / status | `VERIFIED` |
| **F2** | Kilden til «3–10×» er EFC-arbeidsnotatet Magnusson 2026 (DOI `10.6084/m9.figshare.31059964`), Tabell 1 (l.90–102) og abstrakt (l.19–20). Tabellen gir `Ratio_H = 10,4×` ved z=8–9 og `10,6×` ved z=9–10; «3–10×» er `Ratio_H`-spennet over z=5–10 (3,1–10,6×). Abstraktets «at z > 8 … 3-10x» strider mot tabellen. `Ratio_B` (mot Behroozi+19 «upper envelope») er 259×. Observabelen er rå `deg⁻²`-telling uten seleksjonsfunksjon. | kildefeil / tekstfeil (R10) + ikke-sammenlignbar enhet | `VERIFIED` |
| **F3** | Den fagfellevurderte COSMOS-Web-SMF-en (Shuntov+2025, DOI `10.1051/0004-6361/202452570`) rapporterer overskudd kvalitativt ved `z > 7,5` (l.1334–1335) og ved `log M* > 10,5` i abstraktet (l.31–32); høy-z-bin `7,5–8,5` og `8,5–10,0` (l.2668, 2677); ingen 3–10× ved `log M*=9,0, z=8–9`; ingen trykt kumulativ `n(>M*)` for gridet. | observasjonsgrunnlag | `VERIFIED` |
| **F4** | Kortets «EFC/ΛCDM = 0,076 ved z=7, log M*=11» og «underskudd på 3–4 størrelsesordener» er ikke reprodusert. Målt: PS 0,1061, ST 0,2012, Tinker 0,1560 (kumulativt) / 0,1234, 0,2304, 0,1803 (`dn/dlnM`); maks underskudd i 108 rader 176,4× (2,25 dex). | tallavvik i kortet | `VERIFIED` |
| **F5** | Kortets «1,14–1,42 ved log M*=9,0 ved z=8–9»: målt 1,2018–1,4192 for z=8–9 (PS/ST/Tinker); 1,1375 er ST ved z=7. Over z=7–9: 1,1375–1,4192. | tallavvik i kortet | `VERIFIED` |
| **F6** | «1,10–1,39 ved z=7» og «3,47 ved z=12» er ST-spesifikke; alle tre preskripsjoner gir 1,1096–1,5865 (z=7) og 1,5233–5,7655 (z=12). «1,11–3,47» = ST-omfanget (N2 F2). | omfangsavvik | `VERIFIED` |
| **F7** | `NORMALISERING-v4-20261202.md` (kortets kilde for 1,10–1,39 / 3,47 / 1,14–1,42) finnes ikke i arbeidstreet eller `/opt/agent-work` (søkt, maks dybde 2). Tallene er reprodusert fra N2s egen kjøring på pinnet kode. | manglende kilde (R21) | `VERIFIED` |
| **F8** | Modellens tall er `EFC/ΛCDM` i kjeden (identisk mapping, egen ΛCDM-referanse); arbeidsnotatets tall er telling/`Ratio_B` mot Behroozi+19 og `Ratio_H` mot `ε=1`. Å sammenligne 1,2–1,4 med 259 eller 10,4 er Port-null-brudd (ulikt spørsmål, ulik referanse). | sammenlignbarhet | `DERIVED` |
| **F9** | Enhets-/observabelbrudd: v4 `n(M,z)` er komovolumtetthet (`h³ Mpc⁻³`, Eq. 7 med `ρ̄/M`); Magnusson 2026 Tabell 1 er `deg⁻²` (`n_obs = N_obs/0,54 deg²`). | observabel/enhet | `VERIFIED`/`DERIVED` |
| **F10** | `compute_growth()` l.110–113 implementerer felles normalisering (B); demo-utskriften er den eneste påvirkede flaten (kjørt som levert: `EFC/LCDM < 1`). Ingen publiserte tall i v4-deponatet, index, README, ledger eller public-sider påvirket (K5). Må merkes i addendum — v4 er frosset. | kodefeil + påvirkningsomfang | `VERIFIED` |

**Ting som *ikke* er funn:** at modellen under A gir overskudd i riktig retning (108/108 > 1)
er ikke en konflikt; at den forseglede tabellen mangler er ikke en feil i v4 (v4 sier det selv),
men en betingelse for testen. F1/F2/F10 er funn om flatene, ikke om EFCs ontologi.

---

## 10 · Hva dette ikke sier

- **Ikke** at konflikten er løst til fordel for eller mot modellen; ingen Δχ², ingen σ, ingen
  pass/fail.
- **Ikke** at modellen har «underskudd» eller «overskudd» i en målt forstand: tallene under A
  er DRY_RUN med placeholders, ikke den forseglede tabellen.
- **Ikke** at Magnusson 2026 er feil som observasjon: notatet er en råtelling med egne forbehold;
  funnet er at «3–10×» er notatets eget `ε=1`-forhold, ikke den fagfellevurderte litteraturens
  tall ved `logM*=9,0, z=8–9`.
- **Ikke** noe om EFCs ontologi eller om EFC som rammeverk; alt her er klasse E, effektiv modell
  på ΛCDM-bakgrunn (v4 §2).
- **Ikke** endret: v4, P2, fortegn, DOI, atlas, forseglede prediksjoner.

---

## 11 · Filer og hasher

| Fil | Innhold |
|---|---|
| `PREREG.md` | målelås (skrevet 2026-12-19; K1 allerede kjørt og registrert) |
| `REPORT.md` | dette dokumentet |
| `pins.json` + `build_pins.py` | 51 pinner (kilde, sti, sha256, linje, ordrett sitat); 51/51 treff |
| `results.json` + `n4_measure.py` + `run.log` | K1–K3: B/A-normalisering, terskelfølsomhet, etterprøving av kortets tall |
| `table_A_B_108.csv` | N2s 108-raders tabell (inngangsdata, sha `e7a45c5b…e450`) |
| `check_bug_numbers.py` | K1s første lesekontroll (kjørt før PREREG) |
| `checks.log` | samlet sjekklogg (pinner, kjøringer, sha) |

**Miljø:** Python 3.11.15, numpy 2.4.6, scipy 1.17.1 (`/opt/venvs/t_eccc25ef`),
`pdftotext` (poppler). Kjøringene ligger i `run.log` og `checks.log`.
