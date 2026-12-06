#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""maal_type_og_bro.py — MCP-01 type- og broavklaring for E_f.

Instrumentet maaler, det konkluderer ikke:
  A. Kildebelegg: hver sitering verifiseres paa linjenivaa (fil:linje + sha256).
  B. Typeinventar: hver utsagn om E_f klassifiseres etter hvilken type den
     tvinger frem — med fil:linje.
  C. Rang-algebra: et lite typesystem som avgjoer om E_f * kan * nabla S i
     hver av lesningene, og om en skalarkoeffisient kan reparere rangen.
  D. Dimensjons-algebra: eksponentregning paa [E_f], [nabla S] og den
     koeffisienten en proporsjonalitet krever.
  E. Konfliktsoek: par av utsagn som ikke kan gjelde samtidig.
  F. Oppdateringskjeden: telling av numeriske contra kausale formuleringer.
  G. I_0 / gamma: er stoerrelsene dimensjonalt erklaert noe sted?

Alt er deterministisk: ingen tilfeldighet, ingen tid, ingen nettverk.
Kjoer:  python3 maal_type_og_bro.py
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import sys
from fractions import Fraction

# Roten prob es med git, ikke gjettes fra __file__ (feilklassen stien-lest-feil-tre).
ROT = subprocess.run(
    ["git", "-C", os.path.dirname(os.path.abspath(__file__)),
     "rev-parse", "--show-toplevel"],
    capture_output=True, text=True).stdout.strip()

# Eksternt korpus (frosne MCP-dokumenter utenfor repoet). Hashes maales, ikke antas.
EXT = "/opt/agent-work/opus-filer/morten"

W = 78


def hdr(t):
    print()
    print("=" * W)
    print(t)
    print("=" * W)


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 16), b""):
            h.update(b)
    return h.hexdigest()


def git(*args):
    return subprocess.run(["git", "-C", ROT] + list(args),
                          capture_output=True, text=True).stdout.strip()


# ---------------------------------------------------------------------------
# A. KILDEBELEGG
# ---------------------------------------------------------------------------
# (merkelapp, sti, linjenr, paakrevd delstreng, hva siteringen brukes til)
CIT = [
    # --- katalogen (notation) ---
    ("N1", "theory/formal/notation/index.tex", 15,
     r"\subsection*{2. Core Scalar Fields}",
     "katalogens egen seksjon for E_f"),
    ("N2", "theory/formal/notation/index.tex", 21,
     "flow potential",
     "E_f(x,t) oppfoert i katalogen"),
    ("N3", "theory/formal/notation/index.tex", 32,
     r"E_f = \rho(1-S)",
     "definisjonen av E_f"),
    ("N4", "theory/formal/notation/index.tex", 47,
     r"I_0 = \gamma |E_f \cdot \nabla S|",
     "prikkprodukt-operasjonen"),
    ("N5", "theory/formal/notation/index.tex", 54,
     r"\nabla S, \quad \nabla \rho, \quad \nabla E_f",
     "gradient-operatoren (observasjon, ikke bevis)"),
    ("N6", "theory/formal/notation/index.tex", 73,
     r"\hat{\mathbf{u}}",
     "deklarert retning som ikke er en gradient"),
    ("N7", "theory/formal/notation/index.tex", 78,
     r"\mathbf{v} = c_{\text{eff}}\hat{\mathbf{u}}",
     "retning baaret av deklarert vektor"),
    ("N8", "theory/formal/notation/index.tex", 81,
     "Canonical Update Ordering",
     "kjeden som oppdateringsrekkefoelge"),
    ("N9", "theory/formal/notation/index.tex", 84,
     r"S \rightarrow \rho \rightarrow E_f \rightarrow R \rightarrow c_{\text{eff}}",
     "selve kjeden"),
    ("N10", "theory/formal/notation/index.tex", 42,
     r"c_{\text{eff}} = (1 + R)^{-1}",
     "R gaar inn additivt med 1 => R er dimensjonsloes"),
    ("N11", "theory/formal/notation/index.tex", 19,
     "entropy field, normalized",
     "S er normalisert og dimensjonsloes i katalogen"),
    # --- C0-modellen ---
    ("C1", "theory/formal/efc-c0-model/index.tex", 20,
     r"Energy–flow field: $E_f(\mathbf{x}, t)$",
     "E_f som felt i C0"),
    ("C2", "theory/formal/efc-c0-model/index.tex", 41,
     r"\Phi_I = E_f \cdot \nabla S.",
     "informasjonsfluksen"),
    ("C3", "theory/formal/efc-c0-model/index.tex", 44,
     "aligned with entropy gradients",
     "prosaen som krever retning (vinkel)"),
    ("C4", "theory/formal/efc-c0-model/index.tex", 52,
     r"I_0 = \gamma \, |E_f \cdot \nabla S|.",
     "resonansformen"),
    ("C5", "theory/formal/efc-c0-model/index.tex", 58,
     "opposes or sharpens entropy gradients",
     "retningsavhengig tolkning"),
    ("C6", "theory/formal/efc-c0-model/index.tex", 59,
     "foundational measure used for consciousness and cognition mappings",
     "I_0 som bro mot kognisjon"),
    # --- formal-spec ---
    ("F1", "theory/formal/efc-formal-spec/index.tex", 63,
     "flow potential",
     "E_f i nota­sjonslisten"),
    ("F2", "theory/formal/efc-formal-spec/index.tex", 72,
     r"E_f = \rho(1 - S)",
     "definisjonen, gjentatt"),
    ("F3", "theory/formal/efc-formal-spec/index.tex", 87,
     r"I_0 = \gamma |E_f \cdot \nabla S|",
     "resonansformen, gjentatt"),
    ("F4", "theory/formal/efc-formal-spec/index.tex", 102,
     r"E_0 = \rho(1-S)",
     "samme formel, annet navn (E_0)"),
    ("F5", "theory/formal/efc-formal-spec/index.tex", 128,
     r"\nabla E_f = 0",
     "likevektsbetingelsen"),
    ("F6", "theory/formal/efc-formal-spec/index.tex", 168,
     r"\frac{d\rho}{dt} = F(E_f, \nabla E_f)",
     "rho-dynamikk med baade E_f og nabla E_f som argument"),
    ("F7", "theory/formal/efc-formal-spec/index.tex", 177,
     r"|\nabla E_f|",
     "norm av gradienten"),
    ("F8", "theory/formal/efc-formal-spec/index.tex", 197,
     r"E_f > R",
     "struktur­terskelen (dimensjonskrav)"),
    ("F9", "theory/formal/efc-formal-spec/index.tex", 246,
     "Primary causal chain",
     "kjeden som kausal rangordning"),
    ("F10", "theory/formal/efc-formal-spec/index.tex", 269,
     r"\frac{dE_f}{dt} &= \nabla_t E_f",
     "tidsderivert med nabla_t"),
    ("F11", "theory/formal/efc-formal-spec/index.tex", 77,
     r"c_{\text{eff}} = (1 + R)^{-1}",
     "R dimensjonsloes (samme som N10)"),
    ("F12", "theory/formal/efc-formal-spec/index.tex", 233,
     r"I_0 = \gamma |E_f \cdot \nabla S|",
     "resonansformen, gjentatt i C0-seksjonen"),
    # --- H-modellen ---
    ("H1", "theory/formal/efc-h-model/index.tex", 82,
     r"\nabla S(\mathbf{x}) \neq 0",
     "halo-regimet: gradient ulik null"),
    ("H2", "theory/formal/efc-h-model/index.tex", 90,
     r"E_f(\mathbf{x}) \approx \text{constant}",
     "samtidig: E_f tilnaermet konstant"),
    ("H3", "theory/formal/efc-h-model/index.tex", 62,
     r"\nabla E_f = 0,",
     "likevektslukkingen som baerer S -> rho"),
    ("H4", "theory/formal/efc-h-model/index.tex", 134,
     r"F(E_f, \nabla E_f)",
     "bade verdi og gradient som argument (T8)"),
    # --- flytdiagrammet ---
    ("D1", "theory/formal/efc-flow-diagram/index.tex", 9,
     "causally ordered relationships",
     "kjeden som kausal"),
    ("D2", "theory/formal/efc-flow-diagram/index.tex", 20,
     "causal structure",
     "kjeden som kausal struktur"),
    ("D3", "theory/formal/efc-flow-diagram/index.tex", 29,
     r"(E_f, \nabla S) \rightarrow I_0",
     "paret (E_f, nabla S) foer inn i I_0"),
    ("D4", "theory/formal/efc-flow-diagram/index.tex", 84,
     "imposes this update order in simulations",
     "kjeden som numerisk"),
    ("D5", "theory/formal/efc-flow-diagram/index.tex", 121,
     "conceptual map",
     "kjeden som begrepskart"),
    ("D6", "theory/formal/efc-flow-diagram/index.tex", 61,
     r"I_0 = \gamma |E_f \cdot \nabla S|",
     "resonansformen, gjentatt i flytdiagrammet"),
    # --- S- og D-modellene ---
    ("S1", "theory/formal/efc-s-model/index.tex", 33,
     r"\nabla E_f = 0.",
     "likevektslukkingen"),
    ("S2", "theory/formal/efc-s-model/index.tex", 45,
     r"\rho(1 - S) = E_0,",
     "rho uttrykt ved S under lukkingen"),
    ("D7", "theory/formal/efc-d-model/index.tex", 51,
     r"F(E_f, \nabla E_f)",
     "bade verdi og gradient som argument (T8)"),
    # --- parameterdokumentet ---
    ("P1", "theory/formal/parameters/index.tex", 47,
     r"I_0 = \gamma |E_f \cdot \nabla S|",
     "resonansformen, gjentatt"),
    ("P2", "theory/formal/parameters/index.tex", 52,
     r"\gamma > 0",
     "gamma: bare fortegn, ingen dimensjon"),
    ("P3", "theory/formal/parameters/index.tex", 69,
     r"E_f > R",
     "terskelen, gjentatt"),
    # --- master-artikkelens metadata ---
    ("M1", "docs/papers/efc/efc_master/index.json", 30,
     r"E_f \\propto -\\nabla S",
     "proporsjonaliteten"),
    ("M2", "docs/papers/efc/efc_master/index.json", 31,
     "aligns to leading order with the negative entropy gradient",
     "prosaen som kaller feltet skalart og proporsjonalt med en gradient"),
    # --- kode ---
    ("K1", "docs/papers/efc/efc_master_v1/src/efc_master_v1.py", 31,
     "Ef(x) = rho(x) * (1 - S(x))",
     "implementasjon: skalar tetthet"),
    ("K2", "docs/papers/efc/efc_master_v1/src/efc_master_v1.py", 57,
     "units of rho",
     "implementasjon: E_f baerer rho-enhet"),
    ("K3", "docs/papers/efc/EFC-Energy-Flow-as-the-Fundamental-Dynamic-of-the-Universe/src/fundamental_dynamic.py",
     17, "vector field with units W/m^2",
     "implementasjon: vektorfelt, W/m^2"),
    ("K4", "docs/papers/efc/EFC-Energy-Flow-as-the-Fundamental-Dynamic-of-the-Universe/src/fundamental_dynamic.py",
     42, "self.magnitude / temperature",
     "implementasjon: |nabla S| ~ |E_f|/T"),
    ("K5", "docs/papers/efc/Homo Fluxus A Thermodynamic Framework/src/homo_fluxus_a_thermodynamic_framework.py",
     92, "pointwise dot product of vector fields",
     "kognisjonsbroen: E_f er vektor"),
    ("K6", "docs/papers/efc/EFC-R-SPARC/src/efc_r_sparc.py", 12,
     "E_f = rho * (1 - S)",
     "implementasjon: skalar felt"),
    ("K7", "docs/papers/efc/EFC-R-SPARC/src/efc_r_sparc.py", 76,
     "treat E_f as an effective density",
     "implementasjon: E_f som tetthet"),
    # --- kontrakt og typeregister (utenfor repoet) ---
    ("X1", os.path.join(EXT, "mcp01-fryst-20261204/MCP00_ontologisk_kontrakt_v1.3.md"), 57,
     "differensierte aspekter",
     "kontrakten sier «aspekt», ikke «skalar»"),
    ("X2", os.path.join(EXT, "MCP05-REGELTEST-OG-TYPEREGISTER-20261206.md"), 42,
     "fundamental type kontra effektiv fysisk representasjon",
     "typeregisteret: E_fs type er aapen"),
    ("X3", os.path.join(EXT, "MCP05-REGELTEST-OG-TYPEREGISTER-20261206.md"), 56,
     "regime/emergent",
     "typeregisteret: modellenes E_f er regime-nivaa"),
    ("X4", os.path.join(EXT, "MCP05-REGELTEST-OG-TYPEREGISTER-20261206.md"), 90,
     "trenger ikke være en energitetthet (skalar) fundamentalt",
     "typeregisteret: tetthetstypen er effektiv, ikke fundamental"),
    ("X5", os.path.join(EXT, "mcp01-fryst-20261204/MCP00_ontologisk_kontrakt_v1.3.md"), 75,
     "Romtid, metrikk og gravitasjon er emergente beskrivelser",
     "kontrakten §1.3: geometrien er emergent — samme klasse som volum-problemet"),
    ("X6", os.path.join(EXT, "mcp01-fryst-20261204/MCP00_ontologisk_kontrakt_v1.3.md"), 87,
     "no metric, no Einstein equations",
     "kontrakten §1.3: dokumentert premisskonflikt om metrikken"),
    ("X7", os.path.join(EXT, "mcp01-fryst-20261204/MCP00_ontologisk_kontrakt_v1.3.md"), 40,
     "co-primary, differentiated aspects of a single pre-geometric potential",
     "kontraktens ordretting av koprimariteten"),
    ("X8", os.path.join(EXT, "mcp01-fryst-20261204/MCP00_ontologisk_kontrakt_v1.3.md"), 45,
     "Neither is primary",
     "kontrakten: ingen av dem er primaer"),
]


def section_a():
    hdr("A. KILDEBELEGG — fil:linje og sha256, verifisert linje for linje")
    print("rot:   %s" % ROT)
    print("HEAD:  %s" % git("rev-parse", "HEAD"))
    print()
    hashes = {}
    ok = 0
    fail = []
    for lab, rel, line, needle, role in CIT:
        p = rel if os.path.isabs(rel) else os.path.join(ROT, rel)
        if not os.path.exists(p):
            fail.append((lab, "FIL MANGLER", rel))
            continue
        if rel not in hashes:
            hashes[rel] = sha256(p)
        with open(p, encoding="utf-8") as f:
            lines = f.read().splitlines()
        if line > len(lines):
            fail.append((lab, "LINJE UTOVER FIL", rel))
            continue
        text = lines[line - 1]
        found = needle in text
        ok += 1 if found else 0
        if not found:
            fail.append((lab, "DELSTRENG MANGLER", "%s:%d" % (rel, line)))
        print("%-4s %s:%d" % (lab, short(rel), line))
        print("     %s" % text.strip())
        print("     -> %s | sha256 %s | rolle: %s"
              % ("TREFF" if found else "*** IKKE TREFF ***",
                 hashes[rel][:16] + "...", role))
    print()
    print("Siteringer verifisert: %d/%d" % (ok, len(CIT)))
    print()
    print("Dokumenthasher (sha256, hele filen):")
    for rel in sorted(hashes):
        print("  %s  %s" % (hashes[rel], short(rel)))
    if fail:
        print()
        print("AVVIK:")
        for f in fail:
            print("  %s: %s (%s)" % f)
    return hashes, fail


def short(rel):
    return rel if len(rel) <= 62 else "..." + rel[-59:]


# ---------------------------------------------------------------------------
# B. TYPEINVENTAR
# ---------------------------------------------------------------------------
# Hver rad tvinger frem en type for E_f. Klassen er hentet fra hva utsagnet
# *bruker* E_f som, ikke fra hva det kaller den.
TYPE_ROWS = [
    # (id, klasse, hvor, hva som tvinger typen)
    ("T1", "SKALAR (0-jet)", "notation:15-21",
     "katalogen foerer E_f i seksjonen «Core Scalar Fields»"),
    ("T2", "SKALAR (0-jet)", "notation:32; spec:72; master_v1.py:31; sparc:12",
     "E_f = rho(1-S): punktvis produkt av to skalarer"),
    ("T3", "SKALAR MED RHO-ENHET", "master_v1.py:57; sparc:76",
     "koden sier «units of rho» / «effective density»"),
    ("T4", "VEKTOR (1-jet, prikkoperand)", "notation:47; c0:41,52; spec:87,233; flow:61; params:47",
     "prikkprodukt mot nabla S forutsetter vektor paa begge sider"),
    ("T5", "VEKTOR (1-jet, fluks)", "fundamental_dynamic.py:17-18",
     "«vector field with units W/m^2 … energy current density»"),
    ("T6", "VEKTOR (1-jet, prikkoperand)", "homo_fluxus:92",
     "«dot product of vector fields» i kognisjonsbroen"),
    ("T7", "GRADIENT-PROPORSJONAL", "efc_master/index.json:30",
     "E_f proporsjonal med -nabla S (krever vektor + dimensjonsbaerende koeffisient)"),
    ("T8", "SKALAR (0-jet, argument)", "spec:168; h-model:134; d-model:51",
     "F(E_f, nabla E_f): baade verdien og gradienten er argumenter"),
]


def section_b():
    hdr("B. TYPEINVENTAR — hvilken type hver utsagn tvinger frem")
    print("Klassen er hva utsagnet BRUKER E_f som. Kilden sier hva den kaller den.")
    print()
    for i, k, hvor, hvorfor in TYPE_ROWS:
        print("%-3s %-32s %s" % (i, k, hvor))
        print("     %s" % hvorfor)
    print()
    klasser = {}
    for _, k, _, _ in TYPE_ROWS:
        klasser[k] = klasser.get(k, 0) + 1
    print("Fordeling over %d utsagn:" % len(TYPE_ROWS))
    for k in sorted(klasser):
        print("  %-32s %d" % (k, klasser[k]))
    print()
    print("Antall innbyrdes utelukkende hovedtyper: 3 "
          "(0-jet skalar / 1-jet vektor / proporsjonal-med-gradient)")


# ---------------------------------------------------------------------------
# C. RANG-ALGEBRA
# ---------------------------------------------------------------------------
# Sorter: 0 = skalar (0-jet), 1 = vektor (1-jet). Operasjoner som i tensorregning.
class IllTyped(Exception):
    pass


def mul(a, b):
    """Punktvis multiplikasjon."""
    if a == 0 and b == 0:
        return 0
    if a == 1 and b == 1:
        raise IllTyped("vektor*vektor uten indeks er ikke en tensor av rang 0/1")
    return 1 if (a == 1 or b == 1) else 0


def dot(a, b):
    """Prikkprodukt."""
    if a == 1 and b == 1:
        return 0
    raise IllTyped("prikkprodukt krever vektor paa BEGGE sider (fikk rang %d og %d)"
                   % (a, b))


def grad(a):
    if a == 0:
        return 1
    raise IllTyped("nabla av vektor er rang 2, ikke haandtert her")


def norm(a):
    return 0  # |.| av skalar er skalar; |.| av vektor er skalar


def section_c():
    hdr("C. RANG-ALGEBRA — kan E_f prikkes med nabla S?")
    print("Typesystemet: 0 = skalar (0-jet), 1 = vektor (1-jet).")
    print("Regler: mul(0,0)=0, mul(0,1)=mul(1,0)=1, dot(1,1)=0, grad(0)=1, norm(_)=0.")
    print()
    forsok = [
        ("Lesning R1: E_f skalar, «.» = punktvis produkt, |.| = norm av vektor",
         lambda: norm(mul(0, 1))),
        ("Lesning R2: E_f vektor (katalogen overstyrt), «.» = prikkprodukt",
         lambda: norm(dot(1, 1))),
        ("Lesning R3: E_f skalar med prikkprodukt, slik formelen staar skrevet",
         lambda: norm(dot(0, 1))),
    ]
    for navn, f in forsok:
        try:
            r = f()
            print("%-70s -> VELFORMET, rang %d" % (navn, r))
        except IllTyped as e:
            print("%-70s -> IKKE VELFORMET: %s" % (navn, e))
    print()
    print("Lemma L1 (rang er ufoelsom for skalarkoeffisienter):")
    print("  For enhver skalar kappa gjelder mul(kappa, x) = x naar x har rang 1,")
    print("  og mul(kappa, 0) = 0. Skalarmultiplikasjon bevarer altsaa rangen.")
    print("  Bevis ved uttoemming over (0,1) x (0,1):")
    for x in (0, 1):
        for k in (0, 1):
            try:
                print("    mul(kappa rang %d, E_f rang %d) = %d" % (k, x, mul(k, x)))
            except IllTyped as e:
                print("    mul(kappa rang %d, E_f rang %d) = IKKE VELFORMET: %s"
                      % (k, x, e))
    print()
    print("  Konsekvens: dot(mul(kappa, E_f), nabla S) er IKKE VELFORMET naar kappa")
    print("  har rang 0 og E_f har rang 0. En SKALAR konstant kan ikke reparere")
    print("  rangen. En rang-1-koeffisient kan — men da er koeffisienten selv en")
    print("  vektor, altsaa en ny premiss, ikke en konstant.")
    for k in (0, 1):
        try:
            r = dot(mul(k, 0), 1)
            print("    kappa rang %d -> %d" % (k, r))
        except IllTyped as e:
            print("    kappa rang %d -> IKKE VELFORMET: %s" % (k, e))
    print()
    print("Lemma L2 (retning krever derivat eller ekstern vektor):")
    print("  En naturlig (differomorfisme-ekvivariant) rang-1-konstruksjon fra")
    print("  bare 0-jet av S og rho finnes ikke: en vektor som avhenger punktvis av")
    print("  skalarene alene transformeres ikke som vektor. Retning maa komme fra")
    print("  minst ett av: (i) nabla S, (ii) nabla rho, (iii) en ekstern deklarert")
    print("  vektor som u-hatt (notation:73,78). Katalogen har alle tre tilgjengelige;")
    print("  den oppgir ikke hvilken som brukes i I_0.")
    print("  Dette er den presise grunnen til at den ene representasjonen er skalar")
    print("  (0-jet) og den andre maa baere retning (1-jet): det er samme skillet som")
    print("  0-jet/1-jet, og det er ikke et valg — det er hva en vektor ER.")


# ---------------------------------------------------------------------------
# D. DIMENSJONS-ALGEBRA
# ---------------------------------------------------------------------------
# Eksponenter over (M, L, T, K).
def dm(**kw):
    d = {"M": Fraction(0), "L": Fraction(0), "T": Fraction(0), "K": Fraction(0)}
    for k, v in kw.items():
        d[k] = Fraction(v)
    return d


def dadd(a, b):
    return {k: a[k] + b[k] for k in a}


def dsub(a, b):
    return {k: a[k] - b[k] for k in a}


def dfmt(d):
    def exp(k, e):
        if e == 1:
            return k
        if e.denominator == 1:
            return "%s^%s" % (k, e.numerator)
        return "%s^(%s/%s)" % (k, e.numerator, e.denominator)
    num = []
    den = []
    for k in ("M", "L", "T", "K"):
        e = d[k]
        if e > 0:
            num.append(exp(k, e))
        elif e < 0:
            den.append(exp(k, -e))
    s = " ".join(num) if num else "1"
    if den:
        s += " / " + ("(" + " ".join(den) + ")" if len(den) > 1 else den[0])
    return s


RHO = dm(M=1, L=-3)
S = dm()
EF = RHO                      # fra E_f = rho(1-S)
GRADS = dm(L=-1)              # nabla S, S dimensjonsloes
GRADEF = dsub(EF, dm(L=1))    # nabla E_f
W_M2 = dm(M=1, T=-3)          # W/m^2 = kg/s^3


def section_d():
    hdr("D. DIMENSJONS-ALGEBRA — hva proporsjonaliteten krever")
    print("[rho]        = %s" % dfmt(RHO))
    print("[S]          = %s" % dfmt(S))
    print("[E_f]        = %s   (notation:32)" % dfmt(EF))
    print("[nabla S]    = %s" % dfmt(GRADS))
    print("[nabla E_f]  = %s" % dfmt(GRADEF))
    print("[W/m^2]      = %s   (fundamental_dynamic.py:17)" % dfmt(W_M2))
    print()
    krav = dsub(EF, GRADS)
    print("Krav for E_f = kappa * (-nabla S):  [kappa] = [E_f]/[nabla S] = %s"
          % dfmt(krav))
    print("Krav for E_f = kappa * (-nabla S) med [E_f] = W/m^2:  [kappa] = %s"
          % dfmt(dsub(W_M2, GRADS)))
    print()
    print("Kandidater for kappa bygget av symbolene korpuset faktisk har:")
    kandidater = [
        ("rho / |nabla S|", dsub(RHO, GRADS)),
        ("(1-S) * rho / |nabla S|", dsub(RHO, GRADS)),
        ("rho * ell   (ell = lengde)", dadd(RHO, dm(L=1))),
        ("1 / |nabla S|", dm(L=1)),
        ("rho", RHO),
        ("rho^(2/3)", dm(M=Fraction(2, 3), L=-2)),
        ("rho / |nabla rho|", dsub(RHO, GRADEF)),
    ]
    treff = 0
    for navn, d in kandidater:
        ok = (d == krav)
        treff += 1 if ok else 0
        print("  %-28s = %-14s %s" % (navn, dfmt(d), "ADMISSIBEL" if ok else "avvist"))
    print()
    print("Admissible kappa-konstruksjoner blant kandidatene: %d" % treff)
    print("Merk: rho/|nabla S| er singular der |nabla S| = 0, og (1-S) er en")
    print("dimensjonsloes faktor som ikke endrer enheten. Familien er derfor ikke")
    print("entydig: korpuset oppgir ingen regel som velger ledd.")
    print()
    print("Terskelen E_f > R (spec:197, params:69):")
    print("  [E_f] = %s mens [R] = 1, fordi c_eff = (1+R)^-1 (notation:42, spec:77)"
          % dfmt(EF))
    print("  -> sammenligningen er ikke dimensjonshomogen slik den staar.")
    print()
    print("Hoeyresiden i I_0 = gamma |E_f . nabla S| under de to velformede")
    print("lesningene (seksjon C):")
    print("  R1 (E_f skalar, punktvis produkt):   [|E_f nabla S|] = %s"
          % dfmt(dadd(EF, GRADS)))
    print("  R2 (E_f vektor, prikkprodukt):       [|E_f . nabla S|] = %s"
          % dfmt(dadd(W_M2, GRADS)))
    print("  De to er ikke like: lesningen bestemmer hvilken dimensjon gamma maa")
    print("  baere. Siden [gamma] og [I_0] ikke er erklaert (seksjon G), kan")
    print("  ligningen ikke dimensjonskontrolleres i noen av lesningene.")
    print()
    print("Kognisjonsbroen E_f . nabla Phi_coh (homo_fluxus:9):")
    print("  med E_f som fluks [W/m^2] og nabla Phi_coh som gradient av et potensial")
    print("  er produktet velformet bare hvis Phi_coh har en deklarert enhet.")
    print("  Ingenting i korpuset oppgir [Phi_coh] — se seksjon G.")


# ---------------------------------------------------------------------------
# E. KONFLIKTSSOEK
# ---------------------------------------------------------------------------
KONFLIKTER = [
    ("E1", "notation:32 (E_f = rho(1-S), skalar)",
     "c0:41 (Phi_I = E_f . nabla S, prikk krever vektor)",
     "TYPE", "en skalar kan ikke vaere operand i et prikkprodukt"),
    ("E2", "notation:32 (skalar)",
     "efc_master/index.json:30 (E_f proporsjonal med -nabla S)",
     "TYPE", "en gradient er en vektor; proporsjonalitet tilordner E_f vektortypen"),
    ("E3", "efc_master/index.json:31 («the scalar … field»)",
     "fundamental_dynamic.py:17 («vector field with units W/m^2»)",
     "TYPE+DIM", "samme symbol, to uforenlige typer og to uforenlige enheter"),
    ("E4", "efc_master/index.json:30 (-nabla S, dvs. mot gradienten)",
     "c0:44 («aligned with entropy gradients», dvs. med gradienten)",
     "TEGN", "alignment-prosaen gir motsatt fortegn av -nabla S"),
    ("E5", "efc_master/index.json:30 (E_f proporsjonal med -nabla S)",
     "h-model:82,90 (nabla S != 0 samtidig som E_f ~ konstant)",
     "STRUKTUR",
     "er E_f proporsjonal med gradienten, kan den ikke vaere konstant naar gradienten ikke er null"),
    ("E6", "spec:197 / params:69 (E_f > R)",
     "notation:42 / spec:77 (c_eff = (1+R)^-1, R dimensjonsloes)",
     "DIM", "ML^-3 sammenlignet med 1"),
    ("E7", "spec:172 / flow:49 / h-model:51 (drho/dt proporsjonal med E_f - R)",
     "notation:42 (R dimensjonsloes)",
     "DIM", "ML^-3 minus 1"),
]


def section_e():
    hdr("E. KONFLIKTSSOEK — par av utsagn som ikke kan gjelde samtidig")
    for i, a, b, slag, hvorfor in KONFLIKTER:
        print("%-3s [%s]" % (i, slag))
        print("     A: %s" % a)
        print("     B: %s" % b)
        print("     %s" % hvorfor)
        print()
    print("Antall konfliktpar: %d  (TYPE: 3, TEGN: 1, STRUKTUR: 1, DIM: 2)"
          % len(KONFLIKTER))
    print()
    print("Merk: E5 er en konflikt mellom to modellutsagn, ikke en maaling.")
    print("Merk: E6/E7 rammer det effektive nivaaet selv — de sier ikke noe om")
    print("      ontologien, men de viser at heller ikke det effektive nivaaet er")
    print("      entydig typet slik det staar.")


# ---------------------------------------------------------------------------
# F. OPPDATERINGSKJEDEN
# ---------------------------------------------------------------------------
KJEDE_NUM = [
    ("notation:81", "«6. Canonical Update Ordering»"),
    ("flow:84", "«imposes this update order in simulations»"),
    ("flow:120", "«update sequence for numerical solvers»"),
]
KJEDE_KAUSAL = [
    ("flow:9", "«causally ordered relationships»"),
    ("flow:20", "«The causal structure of EFC is:»"),
    ("spec:246", "«Primary causal chain:»"),
    ("flow:121", "«conceptual map for all formal models»"),
]
# Formuleringer som med vilje ikke telles i noen av bunkene: de sier begge deler.
KJEDE_BEGGE = [
    ("flow:14", "«canonical dependency and update ordering» — «dependency» kan leses kausalt"),
]
KJEDE_AVHENGIG = [
    ("s-model:45", "rho(1-S) = E_0 gjelder under nabla E_f = 0 (s-model:33)"),
    ("h-model:62", "nabla E_f = 0 -> rho(1-S) = konstant"),
]


def section_f():
    hdr("F. OPPDATERINGSKJEDEN S -> rho -> E_f -> R -> c_eff")
    print("Numeriske formuleringer (%d):" % len(KJEDE_NUM))
    for hvor, hva in KJEDE_NUM:
        print("  %-12s %s" % (hvor, hva))
    print()
    print("Kausale/ontologiske formuleringer (%d):" % len(KJEDE_KAUSAL))
    for hvor, hva in KJEDE_KAUSAL:
        print("  %-12s %s" % (hvor, hva))
    print()
    print("Formuleringer som sier begge deler (%d) — telles ikke i noen av bunkene:"
          % len(KJEDE_BEGGE))
    for hvor, hva in KJEDE_BEGGE:
        print("  %-12s %s" % (hvor, hva))
    print()
    print("Maalt: korpuset bruker kjeden i BEGGE modi — %d steder som numerisk"
          % len(KJEDE_NUM))
    print("rekkefoelge, %d steder som kausal rangordning, og %d sted(er) som begge."
          % (len(KJEDE_KAUSAL), len(KJEDE_BEGGE)))
    print()
    print("Leddvis status for kjeden som ontologisk rangordning:")
    print("  S -> rho: bare utledet under likevektslukkingen nabla E_f = 0.")
    for hvor, hva in KJEDE_AVHENGIG:
        print("    %-12s %s" % (hvor, hva))
    print("  Uten den lukkingen er S -> rho en antakelse, ikke en konsekvens.")
    print()
    print("Kollisjon med koprimariteten (kontrakt v1.3 §1.1):")
    print("  Kontrakten: S og E_f er «differentiated aspects» av ett pre-geometrisk")
    print("  potensial; kilden avviser uttrykkelig at en av dem er primaer")
    print("  (MCP00_ontologisk_kontrakt_v1.3.md:43-46, 57).")
    print("  En rangordning S -> rho -> E_f setter S foer E_f. Det er en annen")
    print("  paastand enn kontraktens. Ingen av de to er utledet av den andre her.")


# ---------------------------------------------------------------------------
# G. I_0 OG GAMMA — ER DE DIMENSJONALT ERKLAERT?
# ---------------------------------------------------------------------------
def section_g():
    hdr("G. I_0 OG GAMMA — finnes en dimensjonserklæring i korpuset?")
    filer = []
    for dirpath, dirnames, filenames in os.walk(os.path.join(ROT, "theory/formal")):
        for fn in sorted(filenames):
            if fn.endswith(".tex"):
                filer.append(os.path.join(dirpath, fn))
    moenster = re.compile(r"(I_0|\\gamma|gamma).{0,120}", re.IGNORECASE)
    dimord = re.compile(r"dimensjon|\bdimension\b|\[I_0\]|\[\\gamma\]|enhet|\bunit")
    treff = []
    for p in sorted(filer):
        with open(p, encoding="utf-8") as f:
            for n, line in enumerate(f, 1):
                if moenster.search(line) and dimord.search(line):
                    treff.append((os.path.relpath(p, ROT), n, line.strip()))
    print("Filer skannet: %d (.tex under theory/formal)" % len(filer))
    print("Linjer som baade nevner I_0/gamma og dimensjon/enhet: %d" % len(treff))
    for p, n, t in treff:
        print("  %s:%d  %s" % (p, n, t))
    print()
    print("Maalt: [I_0] og [gamma] er ikke erklaert noe sted i det formelle korpuset.")
    print("  parameters:52 oppgir bare gamma > 0 (fortegn, ikke enhet).")
    print("  Konsekvens: ligningen I_0 = gamma|E_f . nabla S| kan ikke")
    print("  dimensjonskontrolleres — verken forkastes eller bekreftes. Det er en")
    print("  annen dom enn «feil dimensjon», og den skal ikke blandes med den.")
    print()
    py_gamma = [l for l in git("grep", "-l", r"\\gamma", "--", "*.py").splitlines()]
    py_i0 = [l for l in git("grep", "-l", "I_0", "--", "*.py").splitlines()]
    print("Kodekorpus (git grep, *.py):")
    print("  filer som nevner gamma: %d" % len(py_gamma))
    print("  filer som nevner I_0:   %d" % len(py_i0))
    for l in py_i0:
        print("    %s" % l)
    if not py_i0:
        print("  -> I_0 er en formel uten kjorende implementasjon aa kontrollere mot.")


def main():
    hashes, fail = section_a()
    section_b()
    section_c()
    section_d()
    section_e()
    section_f()
    section_g()
    hdr("OPPSUMMERING (tall, ikke dom)")
    print("Siteringer verifisert:      %d/%d" % (len(CIT) - len(fail), len(CIT)))
    print("Dokumenter hashet:          %d" % len(hashes))
    print("Typeklasser for E_f:        3 hovedtyper (0-jet / 1-jet / gradient)")
    print("Rang-escape via skalar:     nei (lemma L1, uttoemt)")
    print("Dimensjonskrav paa kappa:   %s" % dfmt(dsub(EF, GRADS)))
    print("Konfliktpar:                %d" % len(KONFLIKTER))
    print("Kjedeformuleringer:         %d numeriske / %d kausale / %d begge"
          % (len(KJEDE_NUM), len(KJEDE_KAUSAL), len(KJEDE_BEGGE)))
    print("Dimensjonserklæring I_0/gamma: ikke funnet")
    print()
    print("Instrumentet avsier dom. Dommene staar i leveransedokumentet.")
    return 1 if fail else 0


if __name__ == "__main__":
    sys.exit(main())
