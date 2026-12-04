# MCP-05 · E4.1–E4.2 og implementasjonskontrollen — status ved første beslutningspunkt

**Dato:** 2026-12-04 · **Kort:** `t_833613c8` (E4) · `t_223c16c5` (Γ-sensitivitet) · **Eier:** Morten
**Agent:** `deleg_c3a80418` (to oppgaver, begge fullført)
**E4-rapport:** `MCP05-E4-1-2-RAPPORT-20261204.md`, sha256 `076f3f5a05246dc695996dc8b951c8e55bc85f4bae8238aac5a17a5d107d3884`

---

## Del A — E4.2 er nådd. Resultatet er negativt, og det er et fullverdig utfall

### Hva agenten utledet

Fra `31941465` §3.2 Eq. (7), den trykte gitterdispersjonen:

```
ω_h²(k,g) = [(κ₀+αg)/m_eff] · (4/h²)·sin²(kh/2)
```

Taylor ved `q = kh`:

```
(4/h²)sin²(kh/2) = k² − k⁴h²/12 + k⁶h⁴/360 + O(h⁶)
```

Ved fast fysisk `k` og `h = l_g → 0`:

```
ω_h² → [(κ₀+αg)/m_eff]·k²        ledende relativ feil: −k²h²/12
```

### Verifisert uavhengig av meg

| `h` | `(4/h²)sin²(kh/2)` | relativ feil | `−k²h²/12` |
|---|---|---|---|
| 0,2 | 3,9469502999 | −1,3262e−02 | −1,3333e−02 |
| 0,1 | 3,9866844318 | −3,3289e−03 | −3,3333e−03 |
| 0,05 | 3,9966677776 | −8,3306e−04 | −8,3333e−04 |
| 0,025 | 3,9991667361 | −2,0832e−04 | −2,0833e−04 |

Tallene reproduserer eksakt, og `O(h²)`-påstanden holder.

### Hva grensen gir — og ikke gir

```
continuum limit for scalar dispersion : BETINGET UTLEDET
effective metric                      : IKKE UTLEDET
```

Grensen gir et **skalarbølgefelt `ξ`** på forutgitte `t,x`-koordinater, med `Φ` og `g` som bakgrunn. Den gir ingen `g_μν`, ingen metrisk komponent fra gridtilstandene, intet `√−g`, ingen `R`, ingen feltligning for metrikken.

**MCP-00s `ukjent` for ledd 3 står uendret.**

### Det skarpeste enkeltfunnet

`efc_formal_spec/src/efc_formal.py:215–225` sier:

> «Averaging over grid cells on scales >> l_grid yields smooth `g_mu nu`»

Det er en **deklarert betingelse**, ikke en konstruksjon. `l_grid` er ikke en felt/parameter i beregningen, det finnes ingen averaging-operator, ingen konstruksjon `state → g_μν`, ingen grensevariabel, ingen feilkontroll og ingen bevis.

Det er samme mønster som README-mot-PDF i P0c: en avledet flate som erklærer noe primærkilden ikke har ført — her en *spesifikasjonsfil* som erklærer en utledning som ikke finnes.

### Fem nye premisser, deklarert separat

Agenten førte dem i egen seksjon og foreslo dem **ikke** som EFC-ontologi. De er betingelser for regnestykket: den trykte sinusformen, `h→0` med fast `k` og fast område, glatthetsantakelsen, konvergensvilkårene som nødvendige men ikke antatt oppfylt, og `Φ` holdt eksternt.

**Det er riktig håndverk.** Premissene er ikke smuglet inn som steg.

---

## Del B — Implementasjonskontrollen: to funn som må føres videre

### B1 — Rotvalget er ikke det docstringen sier

`efc_inference/engine/efc_background.py:336` sier:

> «The physical root (E > 0) is chosen.»

`…:353` gjør:

```python
return (b + np.sqrt(disk)) / (2.0 * F)
```

Det er **plussgrenen**, ikke et rotvalg testet mot `E > 0`. Målt med kodens egen formel:

| `F` | `b` | `X` | koden returnerer | begge røtter | `E>0`? |
|---|---|---|---|---|---|
| 1 | −1 | −0,1 | **−0,112702** | −0,887298, −0,112702 | **nei** |
| 1 | 1 | −0,1 | 0,887298 | 0,112702, 0,887298 | ja |
| 1 | −2 | 0,1 | 0,048809 | −2,048809, 0,048809 | ja |

**Koden kan returnere negativ `E = H/H₀`.** Det er en dokumentasjonsfeil der flaten lover en fysikalsk kriterium implementasjonen ikke har.

**Og dette retter min egen registrering.** I P0c førte jeg «the physical root (`E > 0`) is chosen» som et funn — det kom fra en reviewer som siterte docstringen, ikke koden. Jeg arvet overdrivelsen videre uten å lese linjen.

### B2 — `Γ`-dimensjonen er ikke avstemt mellom kode og papir

Koden definerer `Γ/H₀²` som dimensjonsløs (`:149–152`). Papiret kaller `γ₀` en rate med dimensjon tid⁻¹ (tekstuttrekk 386–389). Med kodens enheter krever Eq. (13) at `Γ` har tid⁻².

**Konverteringen eller feltnormaliseringen er ikke dokumentert.** Det er en dimensjonal spesifikasjonsmangel — ikke nødvendigvis en feil, men den må avklares før en sensitivitetskjøring kan rapporteres som fysisk meningsfull.

### B3 — Hva som faktisk brukes til hva

| Ligning | Bruk |
|---|---|
| Eq. (12) | setter initial `E`, **sjekkes** som residual langs løsningen |
| Eq. (13) | **brukes til å evolvere** `φ̇` — sjekkes ikke etterpå |
| Eq. (10) | brukes til å evolvere `λ` |

**Eq. (13) er en evolusjonsrelasjon, ikke en uavhengig constraint-verifikasjon.** Det er ikke det samme som at den er sjekket.

### B4 — ΛCDM-baselinen er bygget inn, ikke påtvunget

`V0 = None` håndhever flat closure `E(0)=1`; for statisk `φ` gir det en Λ-lignende konstant. Det er et **bevisst valg**, ikke en skjult bias — men det betyr at «ΛCDM-grensen» er konstruert inn i initialbetingelsen, og det må stå i rapporten når sensitiviteten kjøres.

Ingen `g(a)`-gate finnes i denne solveren (`hubble.py` er en annen modell).

### B5 — Hva som ikke er implementert

Perturbasjoner, CMB, EFCLASS/Boltzmann, stråling. Stopper ved `ρ_m = ρ_crit`. Ingen `δK/δg` (som P0b/P0c allerede har målt som neglisjert i kilden).

**Dom: egnet for en kode-nivå sensitivitetsstudie av sitt eget ODE-system, med navngitte forbehold. Ikke verifisert som løsning av begge deklarerte ligningene, og ikke et fysisk EFC-resultat.**

**Kjøringen kunne ikke utføres:** `pytest` og `scipy` er utilgjengelige i agentens miljø. Det må ordnes før Γ-sensitiviteten faktisk kjøres.

---

## Del C — Hva jeg trenger fra deg

| # | Beslutning |
|---|---|
| C1 | **E4.2-beslutningspunktet:** skal E4.3 frigis på det negative metrikkresultatet, eller skal E4.2 først utvides (f.eks. coarse-graining-operatoren)? |
| C2 | Skal `efc_formal.py:215–225` registreres som en **defekt** (deklarert utledning som ikke finnes), eller bare som en betingelse? |
| C3 | Skal docstring-feilen i `efc_background.py:336` rettes av meg som en avgrenset kodeendring, eller spores som eget kort? |
| C4 | Skal `scipy`/`pytest`-miljøet ordnes før Γ-sensitivitet kjøres? |

**Ingen av disse er avgjort av meg.** P1–P5 er ikke frigitt. Ingen primærkilde, DOI eller Atlas-status er endret.
