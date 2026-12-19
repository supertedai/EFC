### D1 avgjort — konvensjon A låst som v4s primære tolkning, B som separat kontrollgren

**Beslutningseier:** Morten, 2026-12-02. **Registrert av:** Opus. **Status på kortet:** fortsatt `blocked` — dette er en fortolkning ført inn, ikke en spesifikasjonsendring av v4.

**Beslutningen**

| Premiss | Beslutning |
|---|---|
| Primær normalisering for v4-testen | **A — samme σ8 i dag** |
| ΛCDM | D(1) = 1 |
| EFC under A | **D(1) = 1** (egen normalisering) |
| P_lin | Planck-forankret ved z=0, uendret |
| σ8 | 0,8102 som felles z=0-referanse |
| Konvensjon B | separat modellgren, egen pre-registrering |
| P2, fortegn, parametre, DOI | forseglet, ingen endring |

**Begrunnelse:** §2.4 og Eq. (6) definerer P_lin ved z=0; rekombinasjonsbetingelsene beskriver spekterets opprinnelse, ikke en alternativ normalisering av vekstfaktoren.

**Presisering som retter rad i beslutningstabellen:** 0,876 er ikke EFCs D(1) under A. Det er `D_EFC(1)/D_LCDM(1)` i den felles normaliseringen referanseimplementasjonen bruker — altså en egenskap ved B. Under A har begge D(1)=1, og forskjellen ligger i z-formen. Dette skillet står eksplisitt i spesifikasjonen §1.

**D1 var ikke eksplisitt fastsatt i teksten.** §2.3 uttaler ikke D(a)s normalisering. A er en operasjonell tolkning av Eq. (6) + KC2, ikke et opprinnelig uttalt krav. Antakelsen oppgraderes ikke til krav i ettertid — den står som `A` i beviskjeden, ikke som `U`.

**De fire kravene, status**

1. Original v4-pre-registrering uendret — ja, `/home/morten/EFC` @ `bbe78fc0`, rent tre; ingen filer i pakken rørt.
2. D1 registrert som additiv fortolkning med §2.4/Eq. (6)-begrunnelsen — denne kommentaren + spesifikasjonen.
3. B får egen pre-registrering, egne parametre, egne resultater — spesifisert som `EFC-JWST-HMF-B-2026-12-02` (utkast-id) med egen 108-raders tabell og egen konklusjon; B kan ikke arve (B,zt,n) fra A uten at det står eksplisitt.
4. Begge implementasjoner testes mot uavhengige numeriske referanser før JWST-sammenligning — R1–R6 i spesifikasjonen §4 (ΛCDM lukket form, uavhengig EFC-formulering, gate-grenser, σ8-rundtur, HMF-normering mot ρ̄_m, preskripsjonssunnehet), alle med kriterier.

**Frosset spesifikasjon**

`/home/morten/.hermes/projects/EFC - MCP-06/SPESIFIKASJON-normaliseringsgrener-20261202.md`
SHA-256: `7c315cdce8d0a878cdad7cf0cc32ed31851ad7bed9ea83787f30f884f4a59553` (verifisert med `sha256sum -c`).
Normaliseringsnotatet: `…/NORMALISERING-v4-20261202.md`, SHA-256 `9ee0c277927174b7825d29ee438e8c619cd0503359e05f0fd3825e461db5bc1d`.

**Hva resultatene faktisk sier (uendret av D1):** A gir riktig retning; overskuddet er betydelig ved høye masseterskler (1,4–3,5× ved log₁₀M*=11) og ligger under observasjonene ved log₁₀M*=9,0 (1,14–1,42 mot 3–10×). Det er ikke dokumentert at v4 forklarer JWST-observasjonene kvantitativt. Under B er samme kjede falsifisert som forklaring med 2,4–370× underskudd.

**Reproduksjon ≠ validering:** at kjeden regner riktig viser at tallene følger av premissene, ikke at premissene er fysikk. Validering krever forseglet tabell som møter data og kan tape.

**Ikke gjort:** ingen Δχ², ingen endring i P2/fortegn/parametre/DOI, ingen dispatch, ingen endring i v4-fila. Steg 2 starter utenfor v4-grenen når denne spesifikasjonen er frosset — den er nå frosset.