#!/usr/bin/env python3
"""Analysis of MCP-01/02 TDL fase 1.2 (PREREG_fase12.md, locked, sha256 db21ee71...).

    python3 reports/mcp01-tdl/fase12/analyse_fase12.py --rader <fil|mappe> [...] \
        [--n61-bestilt-paa-nytt centred:edge ...] [--ut fase12/out/analyse]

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
        --n61-bestilt-paa-nytt for that arm), otherwise IKKE EVALUERBAR.
  §3.4  c_max uncut, c_max/f, 2 sigma_c/f, flag NEGATIV GRENSE.
  §4.1  the pattern, with the centred arms as control.
  §4.2  Q1-Q3, with the V1 = A guard: a confirmation *via UAVKLART* counts as
        "ikke testet" when 2 sigma_c / f(fineste) >= 0.25.
  §3.6  box rows: a table, no fit, no verdict.

Refusals (exit non-zero, nothing written): a hash in PREREG §2 that does not
match; a row from a different PREREG or a different pool_fluks12.py; a smoke
row (``roeyktest``); two different results for the same configuration.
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
        r["_kilde"] = f"pool:{obj.get('id')} ({os.path.basename(path)})"
        r["_pool_exit"] = obj.get("exit")
        return [r]
    if isinstance(obj, dict) and obj.get("job") == "tdl12_fluks":
        obj["_kilde"] = path
        return [obj]
    for k, line in enumerate(text.splitlines(), 1):
        line = line.strip()
        if line.startswith("RESULTAT_JSON "):
            line = line[len("RESULTAT_JSON "):]
        if not line.startswith("{"):
            continue
        r = json.loads(line)
        if r.get("job") == "tdl12_fluks":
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
def styrkecelle(mc, eps, p_hat, reserve):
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
        styrke80 = "%.2f–%s" % (min(over), "%.2f" % hi if hi < kurve[-1][0] else "")
    else:
        styrke80 = "uoppnåelig (maks %d %% ved %.2f)" % (round(100 * mx[1]), mx[0])
    return {"celle": {"p": p, "eps": e, "tabell": "D (RESERVE)" if reserve else "B/C"},
            "c_over_f_for_80pct": styrke80,
            "c0_falsk_KONSTANT": kurve[0][1], "c0_NULL_FORENLIG": kurve[0][2]}


# --------------------------------------------------------------------------
#  verdict per arm (§3.3, via regel_full)
# --------------------------------------------------------------------------
def arm(rows, source, mode, n61_paa_nytt, regel, mc):
    eps, epsdet, epsmangler = epsilon(rows, source, mode)
    nom = {N: rows.get(("kule", source, mode, N, "nominell", 1e-4)) for N in LADDER}
    ok = {N: r for N, r in nom.items() if r and r["converged"]}
    ut = {"arm": f"{source} {mode}", "eps": eps, "eps_detalj": epsdet,
          "f": {N: (r["coexact_euclidean"] if r else None) for N, r in nom.items()},
          "converged": {N: (r["converged"] if r else None) for N, r in nom.items()},
          "kilder": {N: (r["_kilde"] if r else None) for N, r in nom.items()},
          "f_metrisk_udoemt": {N: (r["coexact_metric_1_over_w"] if r else None)
                               for N, r in nom.items()}}
    if eps is None:
        ut.update(dom="IKKE EVALUERBAR", hvorfor=f"ε kan ikke regnes ut: {'; '.join(epsmangler)}")
        return ut
    missing = [N for N in LADDER if N not in ok]
    if not missing:
        fo, reserve = np.array([[ok[N]["coexact_euclidean"] for N in LADDER]]), False
    elif missing == [61]:
        if f"{source}:{mode}" not in n61_paa_nytt:
            ut.update(dom="VENTER", hvorfor="bare N = 61 mangler; §3.3 trinn 1 krever én ny "
                                            "bestilling før RESERVE (--n61-bestilt-paa-nytt)")
            return ut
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
        "styrke": styrkecelle(mc, eps, p, reserve),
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
    if any(u == "falsifisert" for u in utfall):
        return "falsifisert"
    if all(u == "bekreftet" for u in utfall):
        return "bekreftet"
    return "ikke testet" if not any(u == "bekreftet" for u in utfall) else "delvis ikke testet"


def prediksjoner(arms):
    by = {a["arm"]: a for a in arms}
    spec = {"Q1": ["centred edge", "centred face"], "Q2": ["dipole edge", "dipole face"],
            "Q3": [a["arm"] for a in arms]}
    tekst = {"Q1": "Centred, begge operatorer: ikke KONSTANT",
             "Q2": "Dipole, begge operatorer: ikke NULL-FORENLIG",
             "Q3": "Ingen arm trenger DROPP-21 eller får MODELLBRUDD (forutsetning)"}
    out = {}
    for q, navn in spec.items():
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
    if any(a["dom"] == "KONSTANT" for a in cen):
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
         "## 1. Prediksjoner (falsifiserte først)", "",
         "| Q | Prediksjon | Utfall | Per arm |", "|---|---|---|---|"]
    order = sorted(res["prediksjoner"].items(),
                   key=lambda kv: (kv[1]["utfall"] != "falsifisert", kv[0]))
    for q, v in order:
        per = "; ".join(f"{n}: {d['utfall']} ({d['grunn']})" for n, d in v["per_arm"].items())
        L.append(f"| {q} | {v['prediksjon']} | **{v['utfall']}** | {per} |")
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
        L.append(f"- {a['arm']}: {a['dom']}, tilpasning {a.get('tilpasning', '—')}, "
                 f"{a.get('aarsak_per_tilpasning', a.get('hvorfor', ''))}")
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
                    help="armer (kilde:modus) der N = 61 er bestilt én gang til (§3.3 trinn 1)")
    ap.add_argument("--ut", default=os.path.join(HERE, "out", "analyse"))
    a = ap.parse_args(argv)

    check_pins()
    regel = load_regel()
    with open(os.path.join(HERE, "styrke_mc.json")) as fh:
        mc = json.load(fh)
    script_sha = sha256(os.path.join(TDL, "pool_fluks12.py"))
    rows = validate(read_rows(a.rader), script_sha)

    arms = [arm(rows, s, m, set(a.n61_bestilt_paa_nytt), regel, mc) for s, m in ARMS]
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
