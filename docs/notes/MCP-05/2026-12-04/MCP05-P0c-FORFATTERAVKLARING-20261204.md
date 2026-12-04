# MCP-05 · Forfatteravklaring — strukturert skjema

**Dato:** 2026-12-04 · **Kort:** `t_16b31076` · **Eier:** Morten
**Gjelder:** DOI `31942821` og `31942800`
**Grunnlag:** `MCP05-P0c-KILDEHENVENDELSE-20261204.md` v2 (`240c2678…`)

---

## 0. Regelen som gjelder hele skjemaet

En forfatteravklaring fastsetter **hva som var ment**. Den fastsetter ikke hva som følger matematisk, og den oppgraderer ikke påstandens epistemiske status.

| Spørsmål | Hvem kan svare | Hva svaret gir |
|---|---|---|
| Hva var intensjonen? | **forfatteren** | `SOURCE-STATED` om intensjonen |
| Hva følger av uttrykkene? | matematikken | uavhengig av svaret |
| Hva støtter fysikken? | data og utledning | uavhengig av svaret |

**Et svar på A1 gjør ikke `ρ^{3/2}` riktig.** Det avgjør hvilket objekt som var ment — og dermed hvilken av de tre uttrykte formene som skal etterprøves videre.

---

## 1. Skjemaet — ni spørsmål

For hvert spørsmål: hva matematikken avgjør alene, hva bare forfatteren kan svare på, og hva som forblir åpent uansett svar.

### A1 — Hvilket objekt er `Γ` i `31942821` Eq. (37)?

- **Matematikken avgjør:** at den viste formelen `D₀xs/(2(ρ+ρ_c))` med `x ∝ ρ^{1/2}` og `s ≈ 1−ln x` gir `∝ ρ^{1/2}s/(ρ+ρ_c)`, mens samme linje påstår `∝ ρ^{3/2}/(ρ+ρ_c)`.
- **Bare forfatteren kan svare:** om `Γ` er `dS/dρ` (Eq. 27) eller `dS/dt`.
- **Forblir åpent uansett svar:** om den valgte formen er fysisk riktig.

### A2 — Er `Γ₀` en amplitude eller verdien ved `ρ_crit`?

- **Matematikken avgjør:** at Eq. (35) gir `Γ(ρ_c)` = `Γ₀/2` når `Γ₀` settes inn som definert.
- **Bare forfatteren kan svare:** om «the value at `ρ_crit`» er løs prosa eller en definisjon — og om approksimasjonen i det hele tatt gjelder ved `ρ_c`.
- **Forblir åpent:** normaliseringens fysiske begrunnelse.

### A3 — Gjelder `ρ/(ρ+ρ_c)` eller `√ρ/(√ρ+√ρ_c)` i `31942800`?

- **Matematikken avgjør:** at de to ikke er samme funksjon (`∝ρ` mot `∝ρ^{1/2}` ved `ρ→0`), og at teksten sier den første mens Eq. (46) gir den andre.
- **Bare forfatteren kan svare:** hvilken som er den korrigerte modustetthetens resultat.
- **Forblir åpent:** om `D_eff`-utledningen holder uavhengig av hvilken form som velges.

### A4 — Hvilken faktor bærer `ρ̇`?

- **Matematikken avgjør:** at `D_eff` multiplisert på `dS/dρ` og på `dS/dt` gir ulike potenser, og at de trykte ligningene ikke avgjør hvilken sammensetning som er ment.
- **Bare forfatteren kan svare:** om `Γ_t = D_eff·(dS/dρ)·ρ̇` eller `Γ_t = D_eff · Γ_t^{flat}`, og hvilket regime som er tiltenkt.
- **Forblir åpent:** om `ρ̇ = −3Hρ` er antatt eller utledet i EFC.

### A5 — Er `λ → −λ` den tilsiktede konvensjonen i B1a og B1b?

- **Matematikken avgjør:** at byttet reparerer de trykte λ-leddene i B1a (8), (10) og B1b (6), lar constraintene stå, og **ikke** reparerer B1b (5).
- **Bare forfatteren kan svare:** om multiplikatorleddet i virkningen skal ha motsatt fortegn.
- **Forblir åpent:** om `T^(λ)`-ens Hessian-ledd er tilsiktet, og om rand-/initialbetingelser er konsistente.

### A6 — Er Hessian-leddet i `T^(λ)` tilsiktet?

- **Matematikken avgjør:** at formen med eksplisitte andrederiverte er et valg, og at noten etter Eq. (6) påberoper ekvivalens uten å demonstrere den.
- **Bare forfatteren kan svare:** om noten er ment som en avledning eller som en erklæring om hva som beholdes.
- **Forblir åpent:** om formen er konsistent når den settes inn i Eq. (7).

### A7 — Er `γ`-fortegnet i B1b Eq. (5) en egen sak?

- **Matematikken avgjør:** at variasjon av `+γ∇S·J` gir `−γ∇·J`, at `λ` ikke inngår i det leddet, og at A5 derfor ikke hjelper.
- **Bare forfatteren kan svare:** om (5) eller virkningens `γ`-ledd er feilskrevet.
- **Forblir åpent:** om `Σ` er feltavhengig, som ville absorbert avviket.

### A8 — Gjør EFC krav på `Σ ↔ Γ` som identitet?

- **Matematikken avgjør:** at `Σ`, `Γ_ρ` og `Γ_t` har ulike dimensjoner, og at ingen identitet er etablert i kildene.
- **Bare forfatteren kan svare:** om identitet, proporsjonalitet, regimeavhengig forbindelse eller ulike objekter er det som hevdes.
- **Forblir åpent:** alt fysisk — svaret er en erklæring om krav, ikke en utledning.

### A9 — Hvilken `Γ` arver `Σ` i så fall?

- **Matematikken avgjør:** at svaret avhenger av A1–A4, og at valget endrer potens.
- **Bare forfatteren kan svare:** hvilken versjon som er den tilsiktede.
- **Forblir åpent:** hele broen.

---

## 2. Hva et svar oppgraderer — og ikke

| Et svar gir | Et svar gir ikke |
|---|---|
| `SOURCE-STATED` om intensjonen | `DERIVED` om matematikken |
| en navngitt kandidat å etterprøve | at kandidaten er riktig |
| lukking av en A-kategori-post | lukking av en C-kategori-post |
| grunnlag for å velge hva P1a skal lese | grunnlag for å hevde fysisk gyldighet |

**Konkret:** svarer du at `Γ` i Eq. (37) er `dS/dt`, blir `ρ^{3/2}`-påstanden *konsistent med intensjonen*. Den blir ikke dermed *utledet*, fordi den viste formelen fortsatt er en tetthetsderivert. Det som endres er hvilken linje som skal rettes — ikke om matematikken holder.

---

## 3. Hva som skjer etter svarene

| Svar | Konsekvens |
|---|---|
| Entydige svar på A1–A4 | `Γ` blir veldefinert; `Σ ↔ Γ` kan undersøkes som C-oppgave |
| Motstridende eller «husker ikke» | `Γ` forblir `status ikke uttalt`; P1a kan ikke starte |
| A5–A7 besvares | λ-konvensjonen lukkes som redaksjonell sak; `T^(λ)` og (5) blir egne poster |
| A8 avvises (ingen identitet hevdes) | `Σ` er et nytt objekt og krever egen begrunnelse fra `E_f`, `S` |

**Ingen av disse konsekvensene er vedtatt nå.** Skjemaet er til utfylling, ikke til besvarelse av meg.
