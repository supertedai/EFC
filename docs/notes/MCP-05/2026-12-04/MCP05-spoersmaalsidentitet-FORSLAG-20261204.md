# Metodisk forslag: spørsmålsidentitet som forutsetning for objektidentitet

**Dato:** 2026-12-04 · **Status:** forslag, ikke vedtatt · **Ikke anvendt i noen skill**
**Avledet av:** MCP-05, P0b–P0c. Fire feil av samme klasse i én kjede.

---

## 1. Problemet, målt

Fire ganger i samme kjede sammenlignet jeg to størrelser som ikke var samme objekt:

| # | Hendelse | Hva jeg blandet |
|---|---|---|
| 1 | P0b, kinetisk matrise | Jordan-ramme og Einstein-ramme |
| 2 | P0b, treghetsargumentet | basisavhengig egenskap og invariant egenskap |
| 3 | P0b, Legendre | kinetisk matrise `G` og hastighets-Hessian `H = −G` |
| 4 | P0c, `Γ`-kjeden | `dS/dρ` og `dS/dt` |
| 5 | P0c, materie | likhet i **emne** og likhet i **objekt** |

Fem hendelser, ikke fire — den femte ble fanget av review etter at jeg hadde kalt den et hovedfunn.

**Fellesnevneren er ikke slurv. Den er at to ting delte et ord.** Ramme, basis, matrise, derivasjonsvariabel, «materie». Jeg behandlet likheten i ordet som likhet i tingen.

---

## 2. Forslaget: fem kontroller, i denne rekkefølgen

Før to utsagn sammenlignes:

| # | Kontroll | Spørsmål | Hva som må stå |
|---|---|---|---|
| 1 | **Spørsmålsidentitet** | Hvilket spørsmål besvarer kilden? | spørsmålet, formulert |
| 2 | **Ontologisk identitet** | Hvilket fysisk objekt beskrives? | objektet, navngitt — eller «ukjent» |
| 3 | **Matematisk identitet** | Hvordan representeres det? | ramme, feltbasis, derivasjonsvariabel, normalisering |
| 4 | **Regimeidentitet** | Under hvilke betingelser gjelder det? | gyldighetsområde |
| 5 | **Sammenligning** | Er de sammenlignbare, og gjennom hvilken forbindelse? | forbindelsen, utledet eller merket hypotetisk |

**Rekkefølgen er ikke vilkårlig.** Kontroll 1 må komme først: hvis to kilder svarer på ulike spørsmål, er både enighet og uenighet meningsløs, og kontroll 2–4 blir arbeid uten mål.

Det er nettopp feilen i hendelse 5: jeg hoppet til kontroll 3 (hva står i kildene) og 5 (er de enige), uten 1 (hva spør de om) og 2 (hva beskriver de).

---

## 3. Den konkrete testen

**Om to utsagn inneholder samme ord:** spør først hvilket spørsmål hvert utsagn besvarer, og på hvilket nivå — **før** du spør om de er enige.

**Klassifiser deretter uenigheten:**

| Type | Betydning |
|---|---|
| **Reell motsetning** | samme spørsmål, samme objekt, samme regime, ulike svar |
| **Nivåforskjell** | ulike spørsmål eller ulike objekter — ikke en motsetning |
| **Regimeforskjell** | samme objekt, ulike gyldighetsområder |
| **Ikke sammenlignbart** | ingen felles forbindelse er etablert |

Bare den første er en motsetning. De tre andre er **ikke** svakheter ved kilden.

**Og den motsatte feilen:** fravær av en definisjon er ikke fravær av en posisjon — men tilstedeværelse av et ord er heller ikke tilstedeværelse av en posisjon.

---

## 4. Hvor det hører hjemme

| Skill | Hva som foreslås | Status |
|---|---|---|
| `efc-review-lens` | de fem kontrollene som obligatorisk forhåndssjekk ved sammenligning på tvers av kilder | **forslag** |
| `efc-premise-default` | «nivåforskjell» som lovlig utfall side om side med «motsetning» | **forslag** |

**Ingen av skillene er endret.** Dette dokumentet er et forslag til eieren; endring av reviewer- eller premissregler krever menneskeord.

---

## 5. Hvorfor dette ikke er det samme som objektidentitetskontrollen

Objektidentitetskontrollen (innført i P0c) spør: *er dette samme objekt?*

Spørsmålsidentitet spør: *er dette samme spørsmål?*

Det andre er strengere og kommer før det første. Et objekt kan være identisk og spørsmålene ulike — da er svarene ikke sammenlignbare selv om objektet er det samme.

Eksempel fra P0c: `Γ_ρ` og `Γ_t` beskriver **samme fysiske prosess** (entropi i et volum), men svarer på **ulike spørsmål** (respons på tetthetsendring mot tidsutvikling). Objektidentitet alene ville ikke fanget det.

---

## 6. Hva som ikke er påstått

- Ikke at de fem kontrollene er tilstrekkelige.
- Ikke at de ville fanget alle fem hendelsene — de ville fanget 4 og 5, kanskje 2.
- Ikke at `efc-review-lens` eller `efc-premise-default` bør endres nå.

**Forslaget er et forslag. Endringen er eierens.**
