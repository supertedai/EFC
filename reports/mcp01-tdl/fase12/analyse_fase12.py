#!/usr/bin/env python3
"""Analysis of MCP-01/02 TDL fase 1.2 (PREREG_fase12.md, locked, sha256 db21ee71...).

    python3 reports/mcp01-tdl/fase12/analyse_fase12.py --rader <fil|mappe> [...] \
        [--n61-bestilt-paa-nytt centred:edge=<pool-id-1>,<pool-id-2> ...] \
        [--eps-proeve-gjentatt centred:face ...] [--ut fase12/out/analyse]

Reads rows produced by ``reports/mcp01-tdl/pool_fluks12.py``: pool records
(JSON with a ``resultat`` object, as in ``fase11/out/pool/``), log files with
``RESULTAT_JSON {...}`` lines, or JSON-lines files with bare rows.  Writes
``<ut>.json`` and ``<ut>.md`` in the reporting order of PREREG §7.

This script judges nothing by itself.  Every verdict comes from
``styrke_mc.regel_full``, the normative implementation of PREREG §3.3, imported
unchanged after its sha256 has been checked against PREREG §2.  What this
script adds is bookkeeping that the PREREG fixes in words:

  §3.2  epsilon per arm = max(eps_tol, eps_R, 1e-3), largest over N = 21 and 31,
        eps_tol = |f(tol=1e-5) - f(tol=1e-4)| / f(tol=1e-4),
        eps_R   = largest |f(R) - f(9)| / f(9) for R = 9 -+ h/4.
  §3.3  a row with converged = False counts as missing; five points required;
        RESERVE only if N = 61 alone is missing after one re-order (pass
        --n61-bestilt-paa-nytt arm=<id first try>,<id re-order>; both pool ids
        go into the report), otherwise IKKE EVALUERBAR.  Until then the arm is
        VENTER, which is not a PREREG outcome: a report with VENTER is marked
        not final.
  §3.4  c_max uncut, c_max/f, 2 sigma_c/f, flag NEGATIV GRENSE.
  §4.1  the pattern, with the centred arms as control.
  §4.2  Q1-Q3, with the V1 = A guard: a confirmation *via UAVKLART* counts as
        "ikke testet" when 2 sigma_c / f(fineste) >= 0.25.
  §3.6  box rows: a table, no fit, no verdict.

NOT PRE-REGISTERED (reported as such under "Avvik"): the PREREG does not say
what happens when an epsilon probe of §3.2 is missing or does not converge.
This script then puts the arm in VENTER and asks for the probe to be run once
more, as §6 does for a row that times out.  If it is still missing (pass
--eps-proeve-gjentatt for that arm), the arm is IKKE EVALUERBAR with the reason
"ε ikke målbar", and the report lists that as a rule the PREREG did not fix.

§4.1: when a centred arm is KONSTANT the control has failed and the dipole
verdicts are not read; Q2 is then reported as "ikke lest (kontrollen feilet)",
neither confirmed nor falsified.

Refusals (exit non-zero, nothing written): a hash in PREREG §2 that does not
match; a row from a different PREREG or a different pool_fluks12.py; a smoke
row (``roeyktest``); a pool record with exit != 0 or another job; a row whose
self-reported N, tol, a0, R or boundary_margin is outside what §3.1-§3.2
allow; two different results for the same configuration.
"""
from __future__ import annotations

import argparse
import glob
import hashlib
import importlib.util
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
TDL = os.path.dirname(HERE)

PREREG_SHA256 = "db21ee71f8342b39bcfaf78faf9ee53cd73e4bcde55e491a43b17d888f128578"
PINS = {  # PREREG_fase12.md §2 and fase12/PREREG_fase12.sha256
    "PREREG_fase12.md": PREREG_SHA256,
    "styrke.py": "0e9d182040692a5c303ce501cedf2640b056f5aebefb2186086c485f0df6777c",
    "styrke_mc.py": "431312947a1a345d466c7b6ee08a010e055307126cd85470d871808b75b65f59",
    "styrke_mc.json": "9c88185353b029c4e10c390be5866792be41c3fdf0d94f478958f1cd4e288dfe",
}
LADDER = (21, 31, 41, 51, 61)
ARMS = [("centred", "edge"), ("centred", "face"), ("dipole", "edge"), ("dipole", "face")]
EPS_FLOOR = 1e-3
R_NOM = 9.0
TERSKEL_VAKT = 0.25          # §4.2, V1 = A
TERSKEL_NULL = 0.25          # §3.3 trinn 4


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def check_pins():
    bad = {n: sha256(os.path.join(HERE, n)) for n in PINS}
    bad = {n: s for n, s in bad.items() if s != PINS[n]}
    if bad:
        raise SystemExit(f"PIN BRUTT (PREREG §2): {bad}")
    with open(os.path.join(HERE, "PREREG_fase12.sha256")) as fh:
        listed = {l.split()[1]: l.split()[0] for l in fh if l.strip()}
    if listed != PINS:
        raise SystemExit("PREREG_fase12.sha256 stemmer ikke med pinnene i analyseskriptet")


def load_regel():
    spec = importlib.util.spec_from_file_location("styrke_mc", os.path.join(HERE, "styrke_mc.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# --------------------------------------------------------------------------
#  reading rows
# --------------------------------------------------------------------------
def _rows_from_file(path):
    out = []
    with open(path) as fh:
        text = fh.read()
    try:
        obj = json.loads(text)
    except ValueError:
        obj = None
    if isinstance(obj, dict) and isinstance(obj.get("resultat"), dict):
        r = dict(obj["resultat"])
        if obj.get("exit") != 0 or obj.get("jobb") != "tdl12_fluks":
            raise SystemExit(f"poolpost med exit={obj.get('exit')} jobb={obj.get('jobb')}: {path}")
        r["_kilde"] = f"pool:{obj.get('id')} ({os.path.basename(path)})"
        return [r]
    if isinstance(obj, dict) and obj.get("job") == "tdl12_fluks":
        obj["_kilde"] = path
        return [obj]
    if isinstance(obj, (dict, list)):
        return []          # some other JSON file (e.g. this script's own output)
    for k, line in enumerate(text.splitlines(), 1):
        line = line.strip()
        if line.startswith("RESULTAT_JSON "):
            line = line[len("RESULTAT_JSON "):]
        if not line.startswith("{"):
            continue
        try:
            r = json.loads(line)
        except ValueError:
            continue
        if isinstance(r, dict) and r.get("job") == "tdl12_fluks":
            r["_kilde"] = f"{path}:{k}"
            out.append(r)
    return out


def read_rows(paths):
    files = []
    for p in paths:
        if os.path.isdir(p):
            files += sorted(f for f in glob.glob(os.path.join(p, "**", "*"), recursive=True)
                            if os.path.isfile(f))
        else:
            files.append(p)
    rows = []
    for f in files:
        rows += _rows_from_file(f)
    return rows


def key(r):
    rt = r.get("R_type") if r["domene"] == "kule" else None
    return (r["domene"], r["source"], r["mode"], int(r["N"]), rt, float(r["tol"]))


def validate(rows, script_sha):
    clean = {}
    for r in rows:
        if r.get("prereg_sha256") != PREREG_SHA256:
            raise SystemExit(f"rad fra en annen PREREG: {r['_kilde']}")
        if r.get("script_sha256") != script_sha:
            raise SystemExit(f"rad fra en annen pool_fluks12.py ({r.get('script_sha256')}): "
                             f"{r['_kilde']}")
        if r.get("roeyktest"):
            raise SystemExit(f"røyktest-rad kan ikke brukes: {r['_kilde']}")
        if not r.get("pins_ok"):
            raise SystemExit(f"rad uten pins_ok: {r['_kilde']}")
        if r["domene"] == "kule" and float(r["boundary_margin"]) != float(r["R"]):
            raise SystemExit(f"boundary_margin != R: {r['_kilde']}")
        N, tol = int(r["N"]), float(r["tol"])
        if N not in LADDER or float(r.get("a0", -1)) != 2.0 or tol not in (1e-4, 1e-5):
            raise SystemExit(f"N, tol eller a0 utenfor PREREG: {r['_kilde']}")
        if r["domene"] == "kule":
            h = 20.0 / (N - 1)
            lov = {"nominell": R_NOM, "minus_h4": R_NOM - h / 4, "pluss_h4": R_NOM + h / 4}
            if r.get("R_type") not in lov or abs(float(r["R"]) - lov[r["R_type"]]) > 1e-9:
                raise SystemExit(f"R stemmer ikke med R_type: {r['_kilde']}")
            probe = r["R_type"] != "nominell" or tol != 1e-4
            if probe and (N not in (21, 31) or (r["R_type"] != "nominell" and tol != 1e-4)):
                raise SystemExit(f"ε-probe utenfor §3.2: {r['_kilde']}")
        elif r["domene"] == "boks":
            if tol != 1e-4 or r.get("boundary_kind") != "dirichlet_shell":
                raise SystemExit(f"boks-rad som ikke er fase 1.1-konfigurasjonen: {r['_kilde']}")
        else:
            raise SystemExit(f"ukjent domene: {r['_kilde']}")
        k = key(r)
        if k in clean:
            a, b = clean[k], r
            if (a["j_sha256"], a["converged"]) != (b["j_sha256"], b["converged"]):
                raise SystemExit(f"to ulike resultater for {k}: {a['_kilde']} og {b['_kilde']}")
            continue
        clean[k] = r
    return clean


# --------------------------------------------------------------------------
#  epsilon (§3.2)
# --------------------------------------------------------------------------
def epsilon(rows, source, mode):
    detalj = {}
    eps = []
    mangler = []
    for N in (21, 31):
        def get(rt, tol):
            r = rows.get(("kule", source, mode, N, rt, tol))
            return r if (r and r["converged"]) else None
        nom, fin = get("nominell", 1e-4), get("nominell", 1e-5)
        rm, rp = get("minus_h4", 1e-4), get("pluss_h4", 1e-4)
        miss = [n for n, r in (("nominell", nom), ("tol=1e-5", fin),
                               ("R=9-h/4", rm), ("R=9+h/4", rp)) if r is None]
        if miss:
            mangler.append(f"N={N}: {', '.join(miss)}")
            continue
        f0 = nom["coexact_euclidean"]
        e_tol = abs(fin["coexact_euclidean"] - f0) / f0
        e_r = max(abs(rm["coexact_euclidean"] - f0), abs(rp["coexact_euclidean"] - f0)) / f0
        detalj[N] = {"eps_tol": e_tol, "eps_R": e_r,
                     "kilder": [nom["_kilde"], fin["_kilde"], rm["_kilde"], rp["_kilde"]]}
        eps.append(max(e_tol, e_r, EPS_FLOOR))
    if mangler:
        return None, detalj, mangler
    return max(eps), detalj, []


# --------------------------------------------------------------------------
#  power cell (§3.5): reporting only, never an input to a verdict
# --------------------------------------------------------------------------
def styrkecelle(mc, eps, p_hat, reserve, dropp21=False):
    """Grid cell used for reporting: the smallest tabulated eps >= measured eps
    and the largest tabulated p <= p_hat (both conservative)."""
    ps, es = (0.5, 0.7, 1.0, 1.5, 2.0), (1e-3, 3e-3, 1e-2)
    if eps is None or p_hat is None or not math.isfinite(p_hat):
        return {"celle": None, "hvorfor": "ingen godkjent tilpasning eller ingen ε"}
    e = next((x for x in es if x >= eps - 1e-15), None)
    p = max((x for x in ps if x <= p_hat + 1e-12), default=None)
    if e is None or p is None:
        return {"celle": None, "hvorfor": f"utenfor tabellen (ε = {eps:.3g}, p̂ = {p_hat:.3g})"}
    kurve = mc["reserve" if reserve else "kurver"]["%g|%g" % (p, e)]
    over = [r[0] for r in kurve if r[1] >= 0.8]
    mx = max(kurve, key=lambda r: r[1])
    if over:
        hi = max(over)
        styrke80 = ("%.2f–%.2f" % (min(over), hi) if hi < kurve[-1][0]
                    else "fra %.2f" % min(over))
    else:
        styrke80 = "uoppnåelig (maks %d %% ved %.2f)" % (round(100 * mx[1]), mx[0])
    tabell = ("D (RESERVE)" if reserve else
              "B/C (fem punkter; DROPP-21 har ingen egen Monte Carlo)" if dropp21 else "B/C")
    return {"celle": {"p": p, "eps": e, "tabell": tabell},
            "c_over_f_for_80pct": styrke80,
            "c0_falsk_KONSTANT": kurve[0][1], "c0_NULL_FORENLIG": kurve[0][2]}


# --------------------------------------------------------------------------
#  verdict per arm (§3.3, via regel_full)
# --------------------------------------------------------------------------
def arm(rows, source, mode, n61_paa_nytt, eps_gjentatt, regel, mc):
    eps, epsdet, epsmangler = epsilon(rows, source, mode)
    nom = {N: rows.get(("kule", source, mode, N, "nominell", 1e-4)) for N in LADDER}
    ok = {N: r for N, r in nom.items() if r and r["converged"]}
    ut = {"arm": f"{source} {mode}", "eps": eps, "eps_detalj": epsdet,
          "f": {N: (r["coexact_euclidean"] if r else None) for N, r in nom.items()},
          "converged": {N: (r["converged"] if r else None) for N, r in nom.items()},
          "kilder": {N: (r["_kilde"] if r else None) for N, r in nom.items()},
          "f_metrisk_udoemt": {N: (r["coexact_metric_1_over_w"] if r else None)
                               for N, r in nom.items()}}
    navn = f"{source}:{mode}"
    if eps is None:
        if navn in eps_gjentatt:
            ut.update(dom="IKKE EVALUERBAR", avvik=True,
                      hvorfor=(f"ε ikke målbar etter ny kjøring av proben: "
                               f"{'; '.join(epsmangler)} (regel ikke forhåndsregistrert)"))
        else:
            ut.update(dom="VENTER", hvorfor=(f"ε-probe mangler: {'; '.join(epsmangler)}; "
                                             "kjør proben én gang til (--eps-proeve-gjentatt)"))
        return ut
    missing = [N for N in LADDER if N not in ok]
    if not missing:
        fo, reserve = np.array([[ok[N]["coexact_euclidean"] for N in LADDER]]), False
    elif missing == [61]:
        if navn not in n61_paa_nytt:
            ut.update(dom="VENTER", hvorfor="bare N = 61 mangler; §3.3 trinn 1 krever én ny "
                                            "bestilling før RESERVE (--n61-bestilt-paa-nytt)")
            return ut
        ut["n61_pool_id"] = n61_paa_nytt[navn]
        fo, reserve = np.array([[ok[N]["coexact_euclidean"] for N in LADDER[:4]]]), True
    else:
        ut.update(dom="IKKE EVALUERBAR", hvorfor=f"mangler N = {missing} (§3.3 trinn 1)")
        return ut
    r = regel.regel_full(fo, eps)
    aars = {k: (regel.AARSAKER[int(v[0])] if int(v[0]) >= 0 else "ikke regnet")
            for k, v in r["aarsak"].items()}
    ff = float(r["f_fineste"][0])
    c, s, p, x2, cmax = (float(r[k][0]) for k in ("c", "sigma_c", "p", "chi2", "c_max"))
    ut.update({
        "dom": regel.DOMMER[int(r["dom"][0])],
        "tilpasning": str(r["brukt"][0]),
        "aarsak_per_tilpasning": aars,
        "c_hat": c, "sigma_c": s, "p_hat": p, "chi2": x2,
        "f_fineste": ff, "N_fineste": 51 if reserve else 61,
        "c_max": cmax, "c_max_over_f": cmax / ff if math.isfinite(cmax) else float("nan"),
        "presisjon_2sigma_over_f": 2 * s / ff if math.isfinite(s) else float("nan"),
        "negativ_grense": bool(r["negativ_grense"][0]),
        "styrke": styrkecelle(mc, eps, p, reserve, str(r["brukt"][0]) == "dropp21"),
    })
    return ut


# --------------------------------------------------------------------------
#  predictions and pattern (§4)
# --------------------------------------------------------------------------
DOEMT = ("KONSTANT", "NULL-FORENLIG", "UAVKLART")


def q_arm(a, q):
    d = a["dom"]
    if q == "Q3":
        if d in ("IKKE EVALUERBAR", "VENTER"):
            return "ikke testet", "ingen dom"
        if d == "MODELLBRUDD" or a.get("tilpasning") == "dropp21":
            return "falsifisert", f"{d}, tilpasning {a.get('tilpasning')}"
        return "bekreftet", f"{d} fra {a.get('tilpasning')}"
    if d not in DOEMT:
        return "ikke testet", f"{d}: ingen dom etter §3.3"
    falsk = "KONSTANT" if q == "Q1" else "NULL-FORENLIG"
    if d == falsk:
        return "falsifisert", d
    if d == "UAVKLART" and a["presisjon_2sigma_over_f"] >= TERSKEL_VAKT:
        return "ikke testet", (f"UAVKLART med 2σ_c/f = {a['presisjon_2sigma_over_f']:.3f} "
                               f"≥ {TERSKEL_VAKT} (§4.2-vakten)")
    return "bekreftet", d


def samle(utfall):
    """Collective outcome; never 'delvis' (§7.5): the per-arm outcomes carry the detail."""
    n = len(utfall)
    if any(u == "falsifisert" for u in utfall):
        return "falsifisert"
    if all(u == "bekreftet" for u in utfall):
        return "bekreftet"
    if all(u.startswith("ikke lest") for u in utfall):
        return utfall[0]
    k = sum(u != "bekreftet" for u in utfall)
    return f"ikke testet i {k} av {n} armer"


def kontroll_feilet(arms):
    return any(a["dom"] == "KONSTANT" for a in arms if a["arm"].startswith("centred"))


def prediksjoner(arms):
    by = {a["arm"]: a for a in arms}
    spec = {"Q1": ["centred edge", "centred face"], "Q2": ["dipole edge", "dipole face"],
            "Q3": [a["arm"] for a in arms]}
    tekst = {"Q1": "Centred, begge operatorer: ikke KONSTANT",
             "Q2": "Dipole, begge operatorer: ikke NULL-FORENLIG",
             "Q3": "Ingen arm trenger DROPP-21 eller får MODELLBRUDD (forutsetning)"}
    out = {}
    feilet = kontroll_feilet(arms)
    for q, navn in spec.items():
        if q == "Q2" and feilet:
            per = {n: ("ikke lest (kontrollen feilet, §4.1)", f"{by[n]['dom']}; en centred-arm er KONSTANT")
                   for n in navn}
        else:
            per = {n: q_arm(by[n], q) for n in navn}
        out[q] = {"prediksjon": tekst[q], "utfall": samle([u for u, _ in per.values()]),
                  "per_arm": {n: {"utfall": u, "grunn": g} for n, (u, g) in per.items()}}
    return out


def utelukket(a):
    if a["negativ_grense"]:
        return f"c ≥ {TERSKEL_NULL}·f({a['N_fineste']}) (flagget NEGATIV GRENSE, §3.4)"
    return f"c ≥ c_max = {a['c_max']:.4g} ({a['c_max_over_f']:.3f}·f({a['N_fineste']}))"


def moenster(arms):
    by = {a["arm"]: a for a in arms}
    cen = [by["centred edge"], by["centred face"]]
    dip = [by["dipole edge"], by["dipole face"]]
    linjer = []
    if kontroll_feilet(arms):
        return {"kontroll": "FEILET",
                "lesning": ("En centred-arm er KONSTANT. Begge hypotesene sier c = 0 der, så "
                            "instrumentet eller premisset er galt, og dipole-dommene leses ikke "
                            "som funn (§4.1)."), "per_arm": {}}
    per = {}
    for a in dip:
        d = a["dom"]
        if d == "KONSTANT":
            per[a["arm"]] = "KONSTANT: passer bare med H_mek"
        elif d == "NULL-FORENLIG":
            per[a["arm"]] = f"NULL-FORENLIG: utelukker H_mek med {utelukket(a)}"
        elif d == "UAVKLART":
            per[a["arm"]] = "UAVKLART: skiller ikke hypotesene"
        else:
            per[a["arm"]] = f"{d}: ingen dom"
    doms = [a["dom"] for a in dip]
    if "KONSTANT" in doms:
        linjer.append("Minst én dipole-arm er KONSTANT: mønsteret passer med H_mek, ikke H_disk.")
    elif doms and all(d == "NULL-FORENLIG" for d in doms):
        linjer.append("Begge dipole-armer er NULL-FORENLIG: forenlig med H_disk; H_mek er "
                      "utelukket bare over grensene per arm. NULL-FORENLIG i alle armer skiller "
                      "ikke H_disk fra H_mek med en konstant under grensen (§4.2).")
    else:
        linjer.append("Mønsteret skiller ikke hypotesene.")
    kontroll = ("OK" if all(a["dom"] in DOEMT for a in cen)
                else "ikke fullt dømt (minst én centred-arm uten dom)")
    return {"kontroll": kontroll, "lesning": " ".join(linjer), "per_arm": per}


# --------------------------------------------------------------------------
#  report (§7)
# --------------------------------------------------------------------------
def fmt(x, f="%.4g"):
    if x is None:
        return "—"
    if isinstance(x, float) and not math.isfinite(x):
        return "nan"
    return f % x


def markdown(res):
    L = ["# TDL fase 1.2 — analyse etter PREREG_fase12 (låst, sha256 `%s`)" % PREREG_SHA256, "",
         "Primærmål: `coexact_euclidean` (euklidsk indreprodukt). Det metriske indreproduktet "
         "rapporteres udømt (PREREG §2). Status: DERIVED.", "",
         ]
    if any(a["dom"] == "VENTER" for a in res["armer"]):
        L += ["> **IKKE ENDELIG.** Minst én arm står i VENTER, som ikke er et utfall i PREREG. "
              "Se §5.", ""]
    L += ["## 1. Prediksjoner", ""]
    for tittel, velg in (("Falsifiserte", lambda v: v["utfall"] == "falsifisert"),
                         ("Øvrige", lambda v: v["utfall"] != "falsifisert")):
        sub = [(q, v) for q, v in sorted(res["prediksjoner"].items()) if velg(v)]
        L += [f"**{tittel}**", ""]
        if not sub:
            L += ["Ingen.", ""]
            continue
        L += ["| Q | Prediksjon | Utfall | Per arm |", "|---|---|---|---|"]
        for q, v in sub:
            per = "; ".join(f"{n}: {d['utfall']} ({d['grunn']})" for n, d in v["per_arm"].items())
            L.append(f"| {q} | {v['prediksjon']} | **{v['utfall']}** | {per} |")
        L.append("")
    L += ["", "## 2. Støygulvet ε per arm (§3.2) og styrkecelle (§3.5)", "",
          "Styrkecellen er minste tabellerte ε ≥ målt ε og største tabellerte p ≤ p̂. "
          "Den rapporteres, den inngår ikke i dommen.", "",
          "| Arm | ε | ε_tol, ε_R ved N=21 | ved N=31 | Celle | c/f for 80 % styrke | "
          "falsk KONSTANT / NULL-FORENLIG ved c=0 |", "|---|---|---|---|---|---|---|"]
    for a in res["armer"]:
        d = a["eps_detalj"]
        e21 = f"{fmt(d[21]['eps_tol'])}, {fmt(d[21]['eps_R'])}" if 21 in d else "—"
        e31 = f"{fmt(d[31]['eps_tol'])}, {fmt(d[31]['eps_R'])}" if 31 in d else "—"
        st = a.get("styrke") or {}
        cel = st.get("celle")
        cs = (f"p={cel['p']}, ε={cel['eps']:g}, {cel['tabell']}" if cel
              else (st.get("hvorfor") or "—"))
        L.append(f"| {a['arm']} | {fmt(a['eps'])} | {e21} | {e31} | {cs} | "
                 f"{st.get('c_over_f_for_80pct', '—')} | "
                 f"{fmt(st.get('c0_falsk_KONSTANT'), '%.3f')} / "
                 f"{fmt(st.get('c0_NULL_FORENLIG'), '%.3f')} |")
    L += ["", "## 3. Dom per arm (§3.3)", "",
          "| Arm | Dom | Tilpasning | ĉ | σ_c | p̂ | χ² | c_max (uklippet) | c_max/f | "
          "2σ_c/f | NEGATIV GRENSE | Årsak per tilpasning |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for a in res["armer"]:
        L.append(f"| {a['arm']} | **{a['dom']}** | {a.get('tilpasning', '—')} | "
                 f"{fmt(a.get('c_hat'))} | {fmt(a.get('sigma_c'))} | {fmt(a.get('p_hat'), '%.3f')} | "
                 f"{fmt(a.get('chi2'), '%.3f')} | {fmt(a.get('c_max'))} | "
                 f"{fmt(a.get('c_max_over_f'), '%.3f')} | "
                 f"{fmt(a.get('presisjon_2sigma_over_f'), '%.3f')} | "
                 f"{'ja' if a.get('negativ_grense') else 'nei'} | "
                 f"{a.get('aarsak_per_tilpasning', a.get('hvorfor', ''))} |")
    L += ["", "f (euklidsk) per N, med kilde:", "",
          "| Arm | " + " | ".join(f"N={N}" for N in LADDER) + " |",
          "|---|" + "---|" * len(LADDER)]
    for a in res["armer"]:
        L.append(f"| {a['arm']} | " + " | ".join(
            fmt(a["f"][N]) + ("" if a["converged"][N] in (True, None) else " (ikke konv.)")
            for N in LADDER) + " |")
    m = res["moenster"]
    L += ["", "## 4. Mønsteret (§4.1)", "", f"Kontroll (centred): **{m['kontroll']}**.", "",
          m["lesning"], ""]
    for n, t in m["per_arm"].items():
        L.append(f"- {n}: {t}")
    L += ["", "## 5. Rader uten vanlig dom", ""]
    spes = [a for a in res["armer"] if a["dom"] in ("IKKE EVALUERBAR", "MODELLBRUDD", "VENTER")
            or a.get("tilpasning") in ("reserve", "dropp21")]
    if not spes:
        L.append("Ingen.")
    for a in spes:
        ekstra = f", N = 61 pool-id {a['n61_pool_id']}" if a.get("n61_pool_id") else ""
        L.append(f"- {a['arm']}: {a['dom']}, tilpasning {a.get('tilpasning', '—')}, "
                 f"{a.get('aarsak_per_tilpasning', a.get('hvorfor', ''))}{ekstra}")
    avvik = [a for a in res["armer"] if a.get("avvik")]
    L += ["", "**Avvik fra PREREG (regler den ikke fastsatte):**", ""]
    L += [f"- {a['arm']}: {a['hvorfor']}" for a in avvik] or ["Ingen."]
    L += ["", "## 6. Boks-rekka (beskrivende, ingen dom, §3.6)", "",
          "| Arm | " + " | ".join(f"N={N}" for N in LADDER) + " |",
          "|---|" + "---|" * len(LADDER)]
    for arm_, fs in res["boks"].items():
        L.append(f"| {arm_} | " + " | ".join(fmt(fs.get(N)) for N in LADDER) + " |")
    L += ["", "Kilder for hver rad står i JSON-fila (`kilder`, `eps_detalj.kilder`, `boks_kilder`).",
          f"Analyseskript sha256 `{res['analyse_sha256']}`, pool_fluks12.py sha256 "
          f"`{res['pool_fluks12_sha256']}`.", ""]
    return "\n".join(L)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--rader", nargs="+", required=True)
    ap.add_argument("--n61-bestilt-paa-nytt", nargs="*", default=[],
                    help="kilde:modus=<pool-id første forsøk>,<pool-id ny bestilling> (§3.3 trinn 1)")
    ap.add_argument("--eps-proeve-gjentatt", nargs="*", default=[],
                    help="kilde:modus der en manglende ε-probe er kjørt én gang til (ikke forhåndsregistrert)")
    ap.add_argument("--ut", default=os.path.join(HERE, "out", "analyse"))
    a = ap.parse_args(argv)

    check_pins()
    regel = load_regel()
    with open(os.path.join(HERE, "styrke_mc.json")) as fh:
        mc = json.load(fh)
    script_sha = sha256(os.path.join(TDL, "pool_fluks12.py"))
    rows = validate(read_rows(a.rader), script_sha)

    n61 = {}
    for spec in a.n61_bestilt_paa_nytt:
        navn, _, ids = spec.partition("=")
        ids = [x for x in ids.split(",") if x]
        if len(ids) != 2:
            raise SystemExit(f"--n61-bestilt-paa-nytt {spec!r}: oppgi begge pool-id-ene")
        n61[navn] = ids
    arms = [arm(rows, s, m, n61, set(a.eps_proeve_gjentatt), regel, mc) for s, m in ARMS]
    boks, boks_k = {}, {}
    for s, m in ARMS:
        fs = {N: rows[k]["coexact_euclidean"] for N in LADDER
              for k in [("boks", s, m, N, None, 1e-4)] if k in rows and rows[k]["converged"]}
        boks[f"{s} {m}"] = fs
        boks_k[f"{s} {m}"] = {N: rows[("boks", s, m, N, None, 1e-4)]["_kilde"] for N in fs}
    res = {"prereg_sha256": PREREG_SHA256,
           "analyse_sha256": sha256(os.path.abspath(__file__)),
           "pool_fluks12_sha256": script_sha,
           "styrke_mc_sha256": PINS["styrke_mc.py"],
           "indreprodukt_doemt": "euklidsk",
           "armer": arms, "prediksjoner": prediksjoner(arms), "moenster": moenster(arms),
           "boks": boks, "boks_kilder": boks_k, "antall_rader": len(rows)}
    os.makedirs(os.path.dirname(os.path.abspath(a.ut)), exist_ok=True)
    with open(a.ut + ".json", "w") as fh:
        json.dump(res, fh, indent=2, ensure_ascii=False, default=str)
    with open(a.ut + ".md", "w") as fh:
        fh.write(markdown(res))
    print(markdown(res))
    return res


if __name__ == "__main__":
    main()
