#!/usr/bin/env python3
"""Build and verify pins.json: (source, line, substring) -> exact line, sha256.

Run from the package directory. Text files are the pdftotext -layout extractions:
  v4.txt          <- jwst_hmf_prereg_v4_FINAL.pdf      (repo, sha c3eba185...)
  cosmos_efc.txt  <- Magnusson_2026_COSMOS_Galaxy_Excess.pdf (repo, sha bf884e64...)
  shuntov2025.txt <- arXiv:2410.08290v1               (external, sha 32c990d4...)
"""
import hashlib
import json
from pathlib import Path

TXT = Path("/workspace/tmp/papers")
REPO = Path("/opt/agent-work/EFC/.worktrees/t_0009520b")

SOURCES = {
    "v4_pdf": {
        "path": "docs/papers/efc/jwst_hmf_prereg_v4/jwst_hmf_prereg_v4_FINAL.pdf",
        "txt": TXT / "v4.txt",
        "sha256": "c3eba1855d1fdee8aaeecef8867606982aaf4c5e478c04ccff1d4afcf308fe01",
        "note": "pdftotext -layout; line numbers are the text-extraction lines",
    },
    "cosmos_efc_pdf": {
        "path": "docs/papers/efc/observed-galaxy-abundances-at-z-6-exceed-halo-limited-predictions-in-COSMOS-web/Magnusson_2026_COSMOS_Galaxy_Excess.pdf",
        "txt": TXT / "cosmos_efc.txt",
        "sha256": "bf884e64c26bb550cb545ef89a1b62793be8f35ce78ce0aef2ac771380388351",
        "note": "pdftotext -layout; line numbers are the text-extraction lines",
    },
    "shuntov2025": {
        "path": "arXiv:2410.08290v1 (external; A&A 2025, DOI 10.1051/0004-6361/202452570)",
        "txt": TXT / "shuntov2025.txt",
        "sha256": "32c990d49914e6d40f01f9854a4e9834940012f7a45079501df33d85500a13f9",
        "note": "pdftotext -layout of the arXiv v1 PDF; line numbers are the text-extraction lines",
    },
    "v4_code": {
        "path": "docs/papers/efc/jwst_hmf_prereg_v4/src/jwst_hmf_prereg_v4.py",
        "txt": REPO / "docs/papers/efc/jwst_hmf_prereg_v4/src/jwst_hmf_prereg_v4.py",
        "sha256": "f4f30417e724a02d4db29d1c1931939dd0a835f4dd7dffa026fc344e997b3f53",
        "note": "Python source; line numbers are source lines",
    },
}

# (id, source, line, required substring, topic)
PINS = [
    # ---- v4 pre-registration (frozen) ----
    ("V4-01", "v4_pdf", 143, "commits to producing n(>M", "sealed observable n(>M*,z)"),
    ("V4-02", "v4_pdf", 145, "z ∈ {7, 8, 9, 10, 11, 12}", "sealed redshifts"),
    ("V4-03", "v4_pdf", 146, "log10 (M∗ /M⊙ ) ∈ {8.5, 9.0, 9.5, 10.0, 10.5, 11.0}", "sealed mass thresholds"),
    ("V4-04", "v4_pdf", 148, "The full 6 × 6 × 3 = 108-entry table is the sealed prediction object", "108-entry table"),
    ("V4-05", "v4_pdf", 149, "appended to this document as Appendix A in the deposited version", "hash promise (Appendix A)"),
    ("V4-06", "v4_pdf", 42, "currently pending", "gate params pending"),
    ("V4-07", "v4_pdf", 42, "that step is not yet executed and is not sealed", "numbers not sealed"),
    ("V4-08", "v4_pdf", 61, "stellar-mass-to-halo-mass", "SMHM outside scope"),
    ("V4-09", "v4_pdf", 63, "identical mapping", "identical mapping assumption"),
    ("V4-10", "v4_pdf", 184, "χ2 = ∆T C−1 ∆", "chi2 definition"),
    ("V4-11", "v4_pdf", 186, "catalog statistical uncertainty and Poisson contribution", "covariance content"),
    ("V4-12", "v4_pdf", 191, "∆χ2 < 4", "acceptance"),
    ("V4-13", "v4_pdf", 192, "χ2EFC − χ2ΛCDM", "delta chi2 definition"),
    ("V4-14", "v4_pdf", 195, "falsified by >3σ disagreement", "falsification"),
    ("V4-15", "v4_pdf", 174, "Labe", "dataset label Labbe"),
    ("V4-16", "v4_pdf", 175, "Harikane", "dataset label Harikane"),
    ("V4-17", "v4_pdf", 176, "CEERS-2024 public catalog", "dataset label CEERS-2024"),
    ("V4-18", "v4_pdf", 177, "Boylan-Kolchin 2023", "dataset label Boylan-Kolchin (hmm line)"),
    ("V4-19", "v4_pdf", 179, "Magnusson 2026 COSMOS", "dataset label Magnusson 2026"),
    ("V4-20", "v4_pdf", 239, "catalog versions current at the time of step 6", "version pinning deferred"),
    # ---- v4 reference implementation ----
    ("CODE-01", "v4_code", 97, "normalised so D(a=1)=1 for LCDM", "docstring of compute_growth"),
    ("CODE-02", "v4_code", 110, "Normalise both so that LCDM D(1) = 1", "common normalisation comment"),
    ("CODE-03", "v4_code", 111, "norm = D_lcdm[-1]", "common norm value"),
    ("CODE-04", "v4_code", 112, "D_arr = D_arr / norm", "EFC divided by LCDM D(1)"),
    ("CODE-05", "v4_code", 18, "H0 = 67.66", "h convention (h=0.6766)"),
    # ---- Magnusson 2026 COSMOS (working note, DOI 31059964) ----
    ("COS-01", "cosmos_efc_pdf", 13, "We analyze massive galaxies (log M_*/M_sun > 9) at z > 5", "threshold and sample"),
    ("COS-02", "cosmos_efc_pdf", 19, "at z > 8, observations exceed even the unphysical", "abstract: 3-10x statement"),
    ("COS-03", "cosmos_efc_pdf", 20, "epsilon = 1 halo limit by factors of 3-10x", "abstract: 3-10x range"),
    ("COS-04", "cosmos_efc_pdf", 56, "We select 26,288 galaxies with", "sample selection"),
    ("COS-05", "cosmos_efc_pdf", 57, "Any residual incompleteness", "no selection correction"),
    ("COS-06", "cosmos_efc_pdf", 72, "Sheth-Tormen (1999) halo mass function with Planck 2018", "halo-limit HMF"),
    ("COS-07", "cosmos_efc_pdf", 90, "Table 1. Observed vs. predicted galaxy number densities", "Table 1 title (n in deg^-2)"),
    ("COS-08", "cosmos_efc_pdf", 92, "Ratio_B", "Table 1 header"),
    ("COS-09", "cosmos_efc_pdf", 100, "8-9", "Table 1 row z=8-9"),
    ("COS-10", "cosmos_efc_pdf", 102, "9-10", "Table 1 row z=9-10"),
    ("COS-11", "cosmos_efc_pdf", 104, "Critical finding: At z > 8, observations exceed even the unphysical epsilon = 1 limit", "critical finding"),
    # ---- Shuntov+2025 COSMOS-Web SMF (peer-reviewed) ----
    ("SMF-01", "shuntov2025", 27, "We study the stellar mass assembly of galaxies via the stellar mass function", "abstract"),
    ("SMF-02", "shuntov2025", 29, "down to log M⋆ /M⊙ = 7.5 − 8.8", "mass completeness range"),
    ("SMF-03", "shuntov2025", 31, "increased abundances of massive (log M⋆ /M⊙ > 10.5) systems", "abstract excess statement"),
    ("SMF-04", "shuntov2025", 266, "0.431 deg2", "effective area"),
    ("SMF-05", "shuntov2025", 268, "mF444W = 27.5", "magnitude cut ~80% completeness"),
    ("SMF-06", "shuntov2025", 348, "P(z) > 25%", "photo-z probability cut"),
    ("SMF-07", "shuntov2025", 366, "1/Vmax estimator for the SMF", "1/Vmax estimator"),
    ("SMF-08", "shuntov2025", 377, "mF444W < 27.5", "selection table"),
    ("SMF-09", "shuntov2025", 1332, "relatively good agreement", "comparison to simulations"),
    ("SMF-10", "shuntov2025", 1334, "At z > 7.5 our measurements are consistently above", "z>7.5 above simulations"),
    ("SMF-11", "shuntov2025", 1470, "consistent with an evolving", "evolving epsilon_max"),
    ("SMF-12", "shuntov2025", 1471, "0.1 at", "epsilon_max ~0.1 at z~8"),
    ("SMF-13", "shuntov2025", 1472, "z > 8.5", "epsilon_max 0.2-0.5 at z>8.5"),
    ("SMF-14", "shuntov2025", 2668, "7.5 < z < 8.5", "z-bin edges (Table G.1)"),
    ("SMF-15", "shuntov2025", 2677, "8.5 < z < 10.0", "z-bin edges (Table G.1)"),
]

out = []
errors = []
for pid, src, line, sub, topic in PINS:
    info = SOURCES[src]
    p = Path(info["txt"])
    actual_sha = hashlib.sha256(p.read_bytes()).hexdigest() if src == "v4_code" else None
    # split ONLY on \n: Python's splitlines() also splits on \f (pdftotext page breaks)
    lines = p.read_text(errors="replace").split("\n")
    txt = lines[line - 1] if 0 < line <= len(lines) else ""
    ok = sub in txt
    if not ok:
        errors.append((pid, src, line, sub, txt[:200]))
    out.append({
        "id": pid, "topic": topic, "source": src, "path": info["path"],
        "source_sha256": info["sha256"], "line": line,
        "quote": txt.strip(), "substring": sub, "hit": ok,
    })

res = {"n_pins": len(out), "n_hit": sum(1 for x in out if x["hit"]),
       "errors": errors, "pins": out}
Path("pins.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))
print("pins:", len(out), "hits:", res["n_hit"])
for e in errors:
    print("MISS", e)
