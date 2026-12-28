# MCP-06 · t_0009520b — konfliktavklaring: metode og målelås (PREREG)

**Dato:** 2026-12-19 · **Kort:** `t_0009520b` · **Klasse:** E — postulert effektiv modell.
**Status:** intern målelås for denne kortleveransen; ikke en forseglet prediksjon, ikke en DOI.

## Objekt

Spørsmålet kortet stiller: hva består konflikten mellom klasse-E-modellens prediksjon
under låst D1 = A og JWST-observasjonene i? Kortet ber om dokumentasjon og avklaring,
**uten** Δχ², **uten** pass/fail-dom og **uten** parameterjustering.

Pinner (verifisert mot arbeidstreet `wt/t_0009520b` @ `dfa298ba`):

| Kilde | Sti | sha256 |
|---|---|---|
| v4 (forseglet pre-registrering) | `docs/papers/efc/jwst_hmf_prereg_v4/jwst_hmf_prereg_v4_FINAL.pdf` | `c3eba1855d1fdee8aaeecef8867606982aaf4c5e478c04ccff1d4afcf308fe01` |
| v4 referanseimplementasjon | `docs/papers/efc/jwst_hmf_prereg_v4/src/jwst_hmf_prereg_v4.py` | `f4f30417e724a02d4db29d1c1931939dd0a835f4dd7dffa026fc344e997b3f53` |
| v4 parametre (placeholders) | `docs/papers/efc/jwst_hmf_prereg_v4/data/parameters.json` | `3540cd046f83b0f56815090be183b39125c7e58eb574526bc540da8fd8c493c1` |
| v4 index | `docs/papers/efc/jwst_hmf_prereg_v4/index.json` | `a5448f27fadc76bcf57e25028808a122de71a8788f12838b27462beac9a23ca2` |
| Magnusson 2026 COSMOS | `docs/papers/efc/observed-galaxy-abundances-at-z-6-exceed-halo-limited-predictions-in-COSMOS-web/Magnusson_2026_COSMOS_Galaxy_Excess.pdf` | `bf884e64c26bb550cb545ef89a1b62793be8f35ce78ce0aef2ac771380388351` |
| Shuntov+2025 SMF (arXiv v1) | `arXiv:2410.08290v1` (hentet 2026-12-19) | `32c990d49914e6d40f01f9854a4e9834940012f7a45079501df33d85500a13f9` |
| COSMOS2025-katalog (arXiv v1) | `arXiv:2506.03243v1` (hentet 2026-12-19) | `6415895b642cd7cfb92992383bb70f1ceb7e7c62d94b523acfab1e1c51f5cc06` |

N1/N2/N3-artefaktene ligger i `/opt/agent-work/BEVIS-t_c39c59df-analyse.tar.gz`,
`BEVIS-t_403b712c-analyse.tar.gz`, `BEVIS-t_a07f431c-analyse.tar.gz`.

## Allerede utført før denne låsen (lesekontroll, reprodusering — ikke ny test)

`check_bug_numbers.py` (K1) ble kjørt 2026-12-19 kl. 15:57 UTC mens N2-tallene ble lest,
før denne PREREG-en ble skrevet. Det er en reprodusering av N2s måling på den pinnede
v4-modulen (sha `f4f30417…`), ikke en ny hypotese. Resultatet rapporteres som målt.

## Hva denne leveransen måler (låst her)

| ID | Måling | Definisjon |
|---|---|---|
| K1 | B-normaliseringen i referanseimplementasjonen | `compute_growth()` (l.94–114) gir `D_EFC(1)=0,876095`; løkke-kumulativ `n(>M*)` = ∫ dn/dlnM dlnM fra ln(10^logM*) til ln(10^16 h⁻¹M⊙), trapes på tett lnM-grid; rapportér EFC/ΛCDM ved z=7, logM*=11 for PS/ST/Tinker, og ved demoscriptets nærmeste gridpunkt (`logM_arr = linspace(9.5,13,30)` → 10,9483). Test av kortets tall «0,076» og «3–4 størrelsesordener». |
| K2 | Terskelfølsomhet ved logM*=9,0 | I den samme kumulative definisjonen: `n(>10^{9+δ}) / n(>10^9)` for δ = 0,17 (h-konvensjon), 0,24 (IMF Salpeter→Chabrier), 0,30 (SED-systematikk), ved z=8 og z=9, for EFC_A og ΛCDM, ST (og PS/Tinker). Rapporteres som faktor. Ingen ny fysikk. |
| K3 | Tallene kortet siterer fra N2 | Eksakt min/maks av `ratio_A` og `ratio_B` over alle 108 rader; per-preskripsjon ved z=7, z=8, z=9, z=12 (logM*=8,5; 9,0; 11,0); om «1,10–1,39 ved z=7», «3,47 ved z=12», «1,14–1,42 ved log M*=9,0 ved z=8–9» og «0,076 ved z=7, log M*=11» reproduseres. |
| K4 | Observasjonspinnene | Magnusson 2026 PDF (sha `bf884e64…`) tabell 1 og abstrakt tekstlinje = `pdftotext -layout`-uttrekkets linjer; Shuntov+2025 (sha `32c990d4…`) §6.5/§6.6 og tabell G.1; DOI-er via Crossref/DataCite. Sjekk om «3–10× ved log M*=9,0, z=8–9» står i en primærkilde, og hva tabellen faktisk sier. |
| K5 | Om feilen kan ha påvirket publiserte tall | Søk i `docs/papers/efc/jwst_hmf_prereg_v4/` (alle filer), `docs/validation-ledger/data/{ledger,evidence-register}.json`, `docs/public/` og `docs/notes/` etter numeriske n(M,z)-verdier eller EFC/LCDM-forhold fra v4-kodeveien; søk i git-historikken etter genererte demo-utskrifter. Resultatet er et målt søkeomfang, ikke en garanti. |

## Hva som ikke gjøres

Ingen Δχ², ingen pass/fail-dom, ingen parameterjustering mot JWST, ingen endring i
v4 / P2 / fortegn / DOI / atlas / forseglede prediksjoner, ingen konklusjon om EFCs ontologi.
Ingen bruk av `C = 2,32`, `C ≈ 1,16` eller `p = 0,18` som etablert fysisk størrelse.

## Rapportering

Hvert tall føres med kjeden Premiss → Utledning → Mellomledd → Prediksjon → Test og med
`U`/`A`/`T` per ledd. Leveranseporten (seks punkter) står i REPORT.md §8. Samlet status er
`INCOMPLETE` dersom ett punkt mangler; `PASS` er reviewerens ord.
