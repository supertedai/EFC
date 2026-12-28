### Steg 2 — referansekontroll R1–R7 kjørt: alle bestått, én tekstmerknad

**Status: fortsatt `blocked`. Ingen Δχ², ingen forseglet tabell, ingen endring i v4/P2/DOI. Repo `/home/morten/EFC` @ `bbe78fc0`, rent tre.**

Kjørt utenfor v4-grenen, read-only import av pakken, etter spesifikasjonen §4
(SHA-256 `7c315cdc…4a59553`).

| # | Kontroll | Referanse | Resultat |
|---|---|---|---|
| R1 | ΛCDM-vekst | lukket form D ∝ E(a)∫da′/(a′E)³ | PASS — 3,1e-7 |
| R2 | EFC-vekst | uavhengig D″-ligning i a, DOP853 | PASS — 3,1e-7 |
| R2b | felles-norm-forhold | — | D_EFC(1)/D_LCDM(1) = 0,8761 (B-artefakt) |
| R3 | gate-grenser | Eq. (2) | PASS |
| R4 | σ8-rundtur | σ(R=8)=0,8102 | PASS — 4,1e-16 |
| R5 | HMF-identitet | (ρ̄/M)·f(ν)·\|dlnν/dlnM\|, 3×3 | PASS — alle innen 1e-3 |
| R6 | preskripsjonssunnehet | positiv, monotont fallende | PASS |
| R7 | finitt diff vs sentral derivert | h=1e-5 | PASS — 1,6e-6 |

**Tekstmerknad (R3), ikke en fortegnsfeil:** Eq. (2) gir g **avtagende i a** (voksende i z). Sign-lemmaet §2.1 sier «monotonically increasing in a», og P2 sier «g(a) monotonic in a». Ordvalget motsier Eq. (2). Konklusjonen ∆E² = A[g(a)−g(0)] ≤ 0 er upåvirket. Dette hører i et **addendum** — ikke i v4.

**To feil i kontrollen selv, rapportert fordi de er lærerike:** R5 «feilet» først med 21 % (integrert bare fra ln 1e5, mistet ν→0-halen), deretter med 83–96 % (sammenlignet mot en «lukket form» som utelater |dlnσ/dlnM|). Begge var mine, ikke pakkens. Tredje formulering består. Normalisering er lett å bomme på — også i kontrollen.

**Hva dette beviser:** kjeden regner det den sier, og D-formuleringen er ekvivalent med den uavhengige D″-formen. **Hva det ikke beviser:** at premissene er fysikk. R5 er en identitetskontroll mot pakkens egen formel; de eksterne referansene er R1, R2, R4, R6, R7.

Artefakter (utenfor repoet):
- `…/steg2/referansekontroll.py` — `c0c13cfdeeda0fee5e4d1d61f51b2c0ae8ca0698bfe1e99152338e093a715dfb`
- `…/steg2/RESULTAT-referansekontroll-20261202.md` — `6d00e7cfbf062e7d43766b2a5c7d422265b2a9526129d697dc75fa4b168eb16e`

**Neste steg, ikke utført:** A-tabellen som **tørrkjøring** med placeholder-parametrene, merket «ikke forseglet, ikke en prediksjon». Ekte forsegling venter på at (B, zt, n) fastsettes av joint S(z)-fit (vc 4ea464e38b5f).