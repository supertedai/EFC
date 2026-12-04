# MCP-05 · Anbefaling: bør P0b (matematisk korrespondanse) komme før P1a?

**Dato:** 2026-12-04 · **Til:** eier · **Kort:** `t_16b31076`
**Status:** anbefaling, ikke en frigitt oppgave. P0b er ikke startet. Revidert 2026-12-04 etter at egen kontroll viste at jeg hadde feil fortegn i første versjon.

---

## 1. Hva som er endret siden forrige vurdering

Korrespondansen mellom B1a og B1b er ikke lenger en fri gradientansats. Den følger av B1bs trykte feltligning:

```
(6)  κ_J J_μ = γ∇_μS + ∇_μλ        [som trykt]
(7)  ∇·J = Σ

⇒ J_μ = ∇_μ[(γS + λ)/κ_J]  ≡  ∇_μΨ
⇒ □Ψ = Σ
```

mot B1as `□φ = Γ(ρ)`. Det er en **formell korrespondanse på constraint-nivå**, med `φ ↔ Ψ` og `Γ(ρ) ↔ Σ`.

Det er en annen type utsagn enn «begge er strømbegrensede». Den er skrevet ned, den er testbar, og den kan avgjøres med algebra.

## 2. Anbefaling

**Ja — P0b bør komme før P1a.** Fire grunner, og én motgrunn som ikke holder.

**For:**

1. **Fortegnet må avgjøres før noe bygges på korrespondansen.** Egen variasjon av den trykte virkningen gir `κ_J J_μ = γ∇_μS − ∇_μλ`, mens Eq. (6) trykker pluss. **Rettelse 2026-12-04:** jeg skrev først at Eq. (5) var konsistent — det var feil. Variasjon gir `κ_S□S − V′(S) − γ∇·J = 0`, mens (5) trykker **pluss**. Begge de trykte ligningene har altså motsatt fortegn for sitt koblingsledd, og **ingen enkelt konvensjon reparerer begge**: snur man multiplikatoren blir (6) riktig men (5) står feil; snur man `γ` blir (5) riktig men (6)'s `γ`-ledd feil. Uten svar er `Ψ = (γS + λ)/κ_J` eller `(γS − λ)/κ_J` — to forskjellige korrespondanser.
2. **Det er billig og avgrenset.** Ren algebra mot to trykte kilder. Ingen numerikk, ingen nye data, ingen nye DOI-er.
3. **Det avgjør om P1a i det hele tatt kan velge kandidat på faglig grunnlag.** Hvis B1a og B1b er formelt korresponderende, må valget av hvilken som skal gi `H(a)` begrunnes med noe annet enn at den ene har en motor. Det er nøyaktig faren du pekte på: *implementasjonsmodenhet er ikke ontologisk gyldighet.*
4. **Det gir et negativt resultat verdi.** Viser det seg at korrespondansen bare holder under vilkår som ikke er oppfylt, er det et funn om begge kandidater — ikke et null-resultat.

**Motgrunn som ikke holder:** «korrespondansen er triviell, for enhver gradientstrøm gir `□Ψ = Σ`». Det er sant som algebra, men det er ikke trivielt *her*: det som er ikke-trivielt er at `J` faktisk er en gradient **på shell** i B1b, og at det er `λ` som inngår i potensialet. Hadde `J` vært et fritt vektorfelt uten Eq. (6), ville korrespondansen ikke eksistert.

## 3. Avgrensning

P0b skal svare på nøyaktig dette, og ikke mer:

| # | Spørsmål |
|---|---|
| 1 | Hva er fortegnet foran `∇λ` i Eq. (6), utledet av den fulle virkningen med kildens egne konvensjoner? Hvilken alternativ konvensjon ville gjøre det trykte paret konsistent? |
| 2 | Avhenger `Σ` av `J^μ`? Hvis ja, hvordan endres variasjonen? |
| 3 | Hva er `Ψ` presist, og hvilke vilkår på `γ` og `κ_J` kreves (konstant, `κ_J ≠ 0`, fortegn)? |
| 4 | Svarer B1bs Eq. (5) til B1as `φ`-ligning under `S ↔ φ`, og hva følger for `λ`? |
| 5 | Hva ville falsifisere korrespondansen? |

**P0b skal ikke:** hevde dynamisk eller fysisk ekvivalens, bruke B2 eller ΛCDM, kjøre numerikk, eller velge kandidat.

## 4. Mulige utfall, ingen favorisert

| Utfall | Konsekvens |
|---|---|
| **Eksakt formell korrespondanse** med `Ψ = (γS ± λ)/κ_J` og `Σ ↔ Γ` | P0b lukkes som `DERIVED` på constraint-nivå; P1a kan velge kandidat på faglig grunnlag |
| **Korrespondanse bare under tilleggsvilkår** (f.eks. `Σ` uavhengig av `J`, `γ` konstant) | Korrespondansen er betinget; vilkårene føres som `ASSUMED` |
| **Ingen korrespondanse** fordi strukturen er ulik (`φ` ikke-dynamisk vs `S` dynamisk) | B1c lukkes som `UNMAPPED` med vist grunn — et fullverdig resultat |
| **Utilstrekkelig grunnlag** fordi `Σ` ikke har gitt form | P0b leverer spørsmålet tilbake til eieren av B1b |

## 5. Hvorfor ikke bare gå til P1a

P1a skal utlede bakgrunnsdynamikk fra kandidatene. Gjør man det først, blir valget av kandidat tatt av hvem som kan kjøres — og da har implementasjonen bestemt hva EFC er, som er den ene feilen hele MCP-00-kontrakten finnes for å hindre.

P0b koster lite og fjerner den beslutningen fra implementasjonen.

---

**Ingen del av dette er frigitt.** Anbefalingen legges fram sammen med P0 v2 etter at reviewen er tilbake.
