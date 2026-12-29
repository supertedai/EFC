# MCP-05 · Samlet beslutningsgrunnlag

**Dato:** 2026-12-04 · **Kort:** `t_16b31076` · **Eier:** Morten
**Grunnlag:** P0 fryst · P0b fryst (`94e10fe2…`) · P0c rapport 4 (`e832e294…`) + kildehenvendelse v2 (`240c2678…`)
**Status:** beslutningsgrunnlag, ikke beslutninger. Ingen premiss er vedtatt.

Formålet er å skille **hvem** som kan svare på hva — ikke å foreslå svar.

---

## 1. Kategori A — krever kildeeierens intensjon

Dette er spørsmål der matematikken ikke kan avgjøre hva som var ment, bare hva som følger.

| # | Spørsmål | Hvorfor bare eieren kan svare |
|---|---|---|
| A1 | Representerer `Γ` i `31942821` Eq. (37) `dS/dρ` eller `dS/dt`? | Begge er matematisk mulige; definisjonen i Eq. (27) sier det ene, asymptotikken i Eq. (37) det andre |
| A2 | Er `Γ₀` en amplitude eller verdien ved `ρ_crit`? | Eq. (35) er merket approksimativ, så begge kan være forsvarlige |
| A3 | Gjelder `ρ/(ρ+ρ_c)` eller `√ρ/(√ρ+√ρ_c)` i `31942800`? | Tekst og Eq. (46) gir ulike funksjoner |
| A4 | Hvilken faktor bærer `ρ̇` i `31942800`? | De trykte ligningene avgjør det ikke; min egen lesning kan være feil |
| A5 | Er `λ → −λ` den tilsiktede konvensjonen i B1a og B1b? | Reparerer de trykte λ-leddene, men er ikke kontrollert mot `T^(λ)`, rand- og initialbetingelser |
| A6 | Er `T^(λ)`-ens Hessian-ledd tilsiktet? | Kilden har en Note som påberoper ekvivalens uten å demonstrere den |
| A7 | Er `γ`-fortegnet i B1b Eq. (5) en egen feil? | `λ`-byttet reparerer den ikke |
| A8 | Gjør EFC krav på `Σ ↔ Γ` som identitet? | Author-gated i reconciliation:142 |
| A9 | Hvilken `Γ`-versjon arver `Σ` i så fall? | Avhenger av A1–A4 |

**Ingen av disse er stilt som krav om et bestemt svar.** Kildehenvendelsen ber om *hvilket objekt* hver størrelse representerer.

---

## 2. Kategori B — kan avgjøres matematisk nå

Dette er spørsmål der svaret følger av uttrykkene, uavhengig av hva som var ment. Flere er allerede avgjort.

| # | Spørsmål | Status |
|---|---|---|
| B1 | Gir `D₀xs(2(ρ+ρ_c))` med `x ∝ ρ^{1/2}` og `s ≈ 1−ln x` eksponent `1/2` eller `3/2`? | **avgjort: `1/2`** (symbolsk verifisert) |
| B2 | Er `Γ₀` som definert lik `Γ(ρ_crit)` under Eq. (35)? | **avgjort: nei** (`Γ₀/2`) |
| B3 | Er `√ρ/(√ρ+√ρ_c)` lik `ρ/(ρ+ρ_c)`? | **avgjort: nei** |
| B4 | Kansellerer `β` i `x/x_c`? Og avhenger `s(x)` av `r*`? | **avgjort: ja / ja** |
| B5 | Utelukker Sylvester avbildning mellom blandet og definit kinetisk signatur? | **avgjort: ja**, for regulære, reelle, invertible punktomdefinisjoner |
| B6 | Er B1as kinetiske blokk indefinitt for alle parametere? | **avgjort: ja** (`det = −1/F²`) |
| B7 | Har B1b en positiv-definit kinetisk gren? | **avgjort: ja**, `κ_S>0, κ_J<0` |
| B8 | Kan «~20 % over det kosmologisk relevante området» holde uten spesifisert regime og feilmål? | **avgjort: nei** — men *hvilket* regime som menes er A1-avhengig |
| B9 | Er `Σ = ṡ + 3Hs` og `Σ = (1/V)dS_tot/dt` korrekt for `J = s u^μ` i FRW? | **avgjort: ja** (betinget av identifikasjonen) |
| B10 | Følger `r*`-avhengighet med inn i `Γ₀`, eller forsvinner den? | **avgjort: delvis absorbert i `Γ₀`, fortsatt i `s(x)`** |

**B-kategorien er den eneste der arbeid kan fullføres uten eierord.**

---

## 3. Kategori C — krever ny fysisk utledning

Her finnes ingen snarvei: svaret må utledes, ikke velges.

| # | Spørsmål | Hva som mangler |
|---|---|---|
| C1 | Er materie en egen sektor (A), emergent (B) eller effektiv reduksjon (C)? | ingen av de tre er demonstrert |
| C2 | Er `J^μ = s u^μ`? | B1b gir en strøm, ikke en entropistrøm |
| C3 | Er `Σ ↔ Γ` identitet, proporsjonalitet, regimeavhengig eller ulike objekter? | krever C1 og C2 |
| C4 | Er `φ` ↔ `S` en bro? | ingen transformasjon ført |
| C5 | Full ADM/Dirac med materie | B1a mangler `S_m` og `ρ(g,ψ)` |
| C6 | Er en effektiv materievirkning en regimereduksjon? | krever kontraktens ledd 3 (grid → kontinuum), som er `ukjent` |
| C7 | Full fysisk stabilitet | krever C5 og løsninger |

**C-kategorien kan ikke løses ved å velge. Det er hele poenget med MCP-programmet.**

---

## 4. Kategori D — krever empirisk undersøkelse

| # | Spørsmål | Merknad |
|---|---|---|
| D1 | Er noen av B1as forutsagte avvik målbare? | EMP er ikke vurdert i P0b eller P0c |
| D2 | Betyr `Γ`-valget noe observerbart? | avhenger av B8 og A1 |
| D3 | Kan de tre `Σ`-betydningene skilles i data? | ikke undersøkt |

**Ingen av disse er startet, og ingen er påstått vurdert.**

---

## 5. Kategori E — kan fortsette uavhengig av `Γ`-avklaringen

Dette er arbeid som ikke venter på kildehenvendelsen:

| Arbeid | Hvorfor uavhengig |
|---|---|
| Bromatrisen for `φ` og `S` mot `E_f`, `S` | handler ikke om `Γ` |
| Gjenbruk av MCP-03s DOF-metodikk på B1b i `χ`-basis | `χ = λ − γS` er eksakt og uavhengig av `Γ` |
| B1bs parameterrom og Sylvester-begrensningen | avsluttet i P0b, kan brukes |
| Kontraktens ledd 3 (grid → kontinuum) | er den strukturelt svake lenken, og blokkerer C6 |
| `t_bb62f112` (28 DOI-titler i `CITATION.cff`) | egen sak, eier Morten |
| PR #704 landing | venter på menneskeord, ikke på `Γ` |

---

## 6. Den korteste forsvarlige veien til en testbar prediksjon

Morten satte dette som neste milepæl. Her er hva den krever, uten at noe er valgt:

```
E_f, S
  │  ① hvilket objekt er materie?            → C1
  ▼
ρ, materiedynamikk
  │  ② hvilket objekt er Γ?                  → A1 + B1
  ▼
Γ_ρ eller Γ_t
  │  ③ er Σ en entropistrøm?                 → C2
  ▼
Σ
  │  ④ bakgrunnsdynamikk                    → P1a (ikke frigitt)
  ▼
H(a), μ, Σ, η
  │  ⑤ perturbasjoner                       → P5 (ikke frigitt)
  ▼
observabel
```

**Tre av fem ledd er blokkert av C- eller A-spørsmål.** Det er derfor P1a ikke kan starte: ledd ④ hviler på ①–③.

**Men ledd ⑤ og observabelmappingen kan kartlegges uavhengig** — det er rent metodisk arbeid.

---

## 7. Hva dette grunnlaget ikke er

- Ikke en anbefaling om hvilken `Γ`-versjon som er riktig.
- Ikke en avgjørelse av A/B/C.
- Ikke et forslag om en materievirkning.
- Ikke en endring av noe premiss.

**Det er en sortering etter hvem som kan svare.**

---

## 8. Avgrensning

`E_f` og `S` er sidestilte primærstørrelser. ΛCDM er ikke mål. P1–P5 er ikke frigitt. Ingen endring av primærkilder, DOI-er, Atlas-status eller forseglede prediksjoner.
