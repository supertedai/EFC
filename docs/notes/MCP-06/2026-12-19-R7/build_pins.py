#!/usr/bin/env python3
"""Build and verify pins for MCP-06 R7 note (t_c0435b9a).

A pin is: a source (file in this repo, a hermes-filer file outside the repo,
a member of the N1 evidence archive, or the verbatim card-comment copy) +
a 1-indexed line number + an exact substring on that line + the source sha256.

The script writes pins.json and exits nonzero if any pin that *can* be checked
in this environment misses. Sources not mounted here (hermes-filer) are marked
hit=None with a note instead of being claimed verified.
"""
from __future__ import annotations

import hashlib
import json
import os
import sys
import tarfile

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
HF = os.environ.get("HERMES_FILER", "/home/morten/hermes-filer")
N1_TAR = os.environ.get("N1_EVIDENCE_TAR", "/opt/agent-work/BEVIS-t_c39c59df-analyse.tar.gz")


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def lines_of(b: bytes) -> list[str]:
    return b.decode("utf-8").splitlines()


def repo_bytes(rel: str) -> bytes:
    with open(os.path.join(REPO, rel), "rb") as f:
        return f.read()


PINS = [
    # --- card-comment copy (the only definition of R7) ---------------------
    dict(id="CMT-01", topic="R7-definisjonen (raden)",
         source="kortkommentar-3606", path="docs/notes/MCP-06/2026-12-19-R7/KILDE-kortkommentar-3606.md",
         line=None, quote="| R7 | finitt diff vs sentral derivert | h=1e-5 | PASS — 1,6e-6 |"),
    dict(id="CMT-02", topic="kjørt etter spesifikasjonen §4 (og utenfor v4-grenen)",
         source="kortkommentar-3606", path="docs/notes/MCP-06/2026-12-19-R7/KILDE-kortkommentar-3606.md",
         line=None, quote="Kjørt utenfor v4-grenen, read-only import av pakken, etter spesifikasjonen §4"),
    dict(id="CMT-03", topic="skript-hash",
         source="kortkommentar-3606", path="docs/notes/MCP-06/2026-12-19-R7/KILDE-kortkommentar-3606.md",
         line=None, quote="c0c13cfdeeda0fee5e4d1d61f51b2c0ae8ca0698bfe1e99152338e093a715dfb"),
    dict(id="CMT-04", topic="RESULTAT-hash (kommentar 3606)",
         source="kortkommentar-3606", path="docs/notes/MCP-06/2026-12-19-R7/KILDE-kortkommentar-3606.md",
         line=None, quote="6d00e7cfbf062e7d43766b2a5c7d422265b2a9526129d697dc75fa4b168eb16e"),
    dict(id="CMT-05", topic="R5 var identitetskontroll; eksterne referanser = R1,R2,R4,R6,R7",
         source="kortkommentar-3606", path="docs/notes/MCP-06/2026-12-19-R7/KILDE-kortkommentar-3606.md",
         line=None, quote="R5 er en identitetskontroll mot pakkens egen formel; de eksterne referansene er R1, R2, R4, R6, R7."),
    dict(id="CMT-06", topic="R5-raden i kjøringsrapporten (lokal identitet, <1e-3)",
         source="kortkommentar-3606", path="docs/notes/MCP-06/2026-12-19-R7/KILDE-kortkommentar-3606.md",
         line=None, quote="| R5 | HMF-identitet | (ρ̄/M)·f(ν)·"),
    # --- andere kortkommentarer (verbatim kopi) ----------------------------
    dict(id="C3599-01", topic="kommentar 3599: R1–R6 i spesifikasjonen §4",
         source="kortkommentar-3599", path="docs/notes/MCP-06/2026-12-19-R7/KILDE-kortkommentar-3599.md",
         line=None, quote="R1–R6 i spesifikasjonen §4"),
    dict(id="C3608-01", topic="kommentar 3608: tekniske kontroller, leveransen ikke lukket",
         source="kortkommentar-3608", path="docs/notes/MCP-06/2026-12-19-R7/KILDE-kortkommentar-3608.md",
         line=None, quote="R1–R7 er bestått som *tekniske kontroller*; leveransen er ikke lukket."),
    dict(id="C3884-01", topic="kommentar 3884: d7f65c57 erstattet av d0d0a1ff (147 l)",
         source="kortkommentar-3884", path="docs/notes/MCP-06/2026-12-19-R7/KILDE-kortkommentar-3884.md",
         line=None, quote="`d7f65c57…` er ugyldig"),
    dict(id="C3884-02", topic="kommentar 3884: kanonisk v2-hash d0d0a1ff…",
         source="kortkommentar-3884", path="docs/notes/MCP-06/2026-12-19-R7/KILDE-kortkommentar-3884.md",
         line=None, quote="d0d0a1ff974889103e3c32cc349c5ae62358f804effb9b30a83bc35171e5e74c"),
    # --- specification (hermes-filer) --------------------------------------
    dict(id="SPEC-01", topic="§4 tittel", source="hermes-filer", path="EFC-MCP06-SPESIFIKASJON-20261202.md",
         line=72, quote="## 4. Krav før noen Δχ²: uavhengige numeriske referanser"),
    dict(id="SPEC-02", topic="R1-raden", source="hermes-filer", path="EFC-MCP06-SPESIFIKASJON-20261202.md",
         line=79, quote="| R1 | ΛCDM-vekst mot lukket form"),
    dict(id="SPEC-03", topic="R2-raden", source="hermes-filer", path="EFC-MCP06-SPESIFIKASJON-20261202.md",
         line=80, quote="| R2 | EFC-vekst mot uavhengig formulering"),
    dict(id="SPEC-04", topic="R3-raden", source="hermes-filer", path="EFC-MCP06-SPESIFIKASJON-20261202.md",
         line=81, quote="| R3 | Gate-grenser"),
    dict(id="SPEC-05", topic="R4-raden", source="hermes-filer", path="EFC-MCP06-SPESIFIKASJON-20261202.md",
         line=82, quote="| R4 | σ8-rundtur"),
    dict(id="SPEC-06", topic="R5-raden (kriterium < 2 %)", source="hermes-filer", path="EFC-MCP06-SPESIFIKASJON-20261202.md",
         line=83, quote="| R5 | HMF-normering: ∫M·(dn/dlnM)dlnM = ρ̄_m | < 2 % (trunkering) |"),
    dict(id="SPEC-07", topic="R6-raden", source="hermes-filer", path="EFC-MCP06-SPESIFIKASJON-20261202.md",
         line=84, quote="| R6 | Preskripsjonssunnehet"),
    dict(id="SPEC-08", topic="alle seks kjøres for A og B", source="hermes-filer", path="EFC-MCP06-SPESIFIKASJON-20261202.md",
         line=86, quote="Alle seks kjøres for **både** A og B. Består de, er beregningen reprodusert."),
    dict(id="SPEC-09", topic="§6 rekke­følge: R1–R6", source="hermes-filer", path="EFC-MCP06-SPESIFIKASJON-20261202.md",
         line=98, quote="2. Referansekontroll R1–R6 for A og B, utenfor v4-grenen."),
    # --- mandate v1 / v2 (hermes-filer) -----------------------------------
    dict(id="M1-01", topic="mandat v1 R1–R7-raden", source="hermes-filer", path="MCP06-MANDAT-v1-20261205.md",
         line=31, quote="| Referansekontroll **R1–R7** | **PASS** | 3,1e-7 til 4,1e-16 |"),
    dict(id="M2-01", topic="mandat v2 KANONISK (147 l, d0d0a1ff…) R1–R7-raden", source="hermes-filer",
         path="EFC-MCP06-MANDAT-v2-20261205.md",
         line=40, quote="| Referansekontroll **R1–R7** | **PASS** | 3,1e-7 til 4,1e-16 |"),
    dict(id="M2-02", topic="mandat v2 kanonisk N1-raden (R1–R7)", source="hermes-filer",
         path="EFC-MCP06-MANDAT-v2-20261205.md",
         line=63, quote="**N1.** Numerisk reproduksjon av eksisterende kjede (R1–R7, HMF-identitet)"),
    dict(id="M2-03", topic="v2-kopien (144 l, d7f65c57…, erstattet) R1–R7-raden", source="hermes-filer",
         path="MCP06-MANDAT-v2-20261205.md",
         line=37, quote="| Referansekontroll **R1–R7** | **PASS** | 3,1e-7 til 4,1e-16 |"),
    # --- work card v2 ------------------------------------------------------
    dict(id="AK-01", topic="arbeidskort v2 formål (R1–R7)", source="hermes-filer", path="MCP06-ARBEIDSKORT-N1-N5-v2-20261205.md",
         line=43, quote="(R1–R7, HMF-identitet, tre preskripsjoner)"),
    dict(id="AK-02", topic="arbeidskort v2 proveniens (rev2-hash 342a19c1…)", source="hermes-filer", path="MCP06-ARBEIDSKORT-N1-N5-v2-20261205.md",
         line=45, quote="`steg2/RESULTAT-referansekontroll-20261202.md` rev2 (`342a19c1…67e8ab`)"),
    # --- Addendum 01 -------------------------------------------------------
    dict(id="ADD-01", topic="Addendum 01: steg2/referansekontroll.py R3", source="hermes-filer",
         path="EFC-MCP06-ADDENDUM-01-monotonicitet-20261202.md", line=34,
         quote="`steg2/referansekontroll.py`, R3: g(1) = 0,0e+00; g(z = 1000) = 1,000000;"),
    # --- v4 code at bbe78fc0 (unchanged to HEAD) --------------------------
    dict(id="V4-01", topic="analytisk derivert dE²/d ln a (kandidat a)", source="repo",
         path="docs/papers/efc/jwst_hmf_prereg_v4/src/jwst_hmf_prereg_v4.py", line=86,
         quote="dE2_dlna = -3.0 * OM0 * a**(-3)"),
    dict(id="V4-02", topic="ODE-tilstand f = d ln D/d ln a (kandidat c)", source="repo",
         path="docs/papers/efc/jwst_hmf_prereg_v4/src/jwst_hmf_prereg_v4.py", line=89,
         quote="df_dlna = -f_val**2 - (2.0 + dlnE_dlna) * f_val + 1.5 * Om_a * mu_val"),
    dict(id="V4-03", topic="kodens sentrale differens eps = 0.01 (kandidat b)", source="repo",
         path="docs/papers/efc/jwst_hmf_prereg_v4/src/jwst_hmf_prereg_v4.py", line=207,
         quote="eps = 0.01"),
    dict(id="V4-04", topic="d ln σ⁻¹/d ln M via finitt differens", source="repo",
         path="docs/papers/efc/jwst_hmf_prereg_v4/src/jwst_hmf_prereg_v4.py", line=210,
         quote="dlnsigma_inv_dlnM = -(np.log(sig_p) - np.log(sig_m)) / (np.log(M*(1+eps)) - np.log(M*(1-eps)))"),
    # --- N1 evidence archive (BEVIS-t_c39c59df-analyse.tar.gz) ------------
    dict(id="N1-01", topic="N1: R7 UNMAPPED-raden", source="n1_tar", path="mcp06_n1_t_c39c59df/REPORT.md",
         line=21, quote="**ikke definert i tillatte kilder**"),
    dict(id="N1-02", topic="N1: spec definerer R1–R6, ikke R7", source="n1_tar", path="mcp06_n1_t_c39c59df/REPORT.md",
         line=236, quote="Spesifikasjonen §4 (l.77–84) definerer **R1–R6**, ikke R7."),
    dict(id="N1-03", topic="N1: F1 R7", source="n1_tar", path="mcp06_n1_t_c39c59df/REPORT.md",
         line=279, quote="**R7 finnes ikke definert** i de tillatte kildene; «R1–R7 PASS» kan ikke reproduseres i sin helhet"),
]

EXPECTED_SHA = {
    "hermes-filer:EFC-MCP06-SPESIFIKASJON-20261202.md": "7c315cdce8d0a878cdad7cf0cc32ed31851ad7bed9ea83787f30f884f4a59553",
    "hermes-filer:MCP06-MANDAT-v1-20261205.md": "084d33aa26749e19ca3df8d33ff846f8c3e92ccf27a00c8bdf5dd49b06d1bba1",
    "hermes-filer:MCP06-MANDAT-v2-20261205.md": "d7f65c570414a0843969212d02646220feb95db1fcd1b025ccf13ce2edbc1427",
    "hermes-filer:EFC-MCP06-MANDAT-v2-20261205.md": "d0d0a1ff974889103e3c32cc349c5ae62358f804effb9b30a83bc35171e5e74c",
    "hermes-filer:MCP06-ARBEIDSKORT-N1-N5-v2-20261205.md": "60520e49d75ea512d0bb0dac0001667dfe19455341fab9e96ee02d424e5f4035",
    "hermes-filer:EFC-MCP06-ADDENDUM-01-monotonicitet-20261202.md": "2a721cacc67f5c20527da54aebcd3821fd529ef956888f4f9b9ae1bb5cd1bf71",
    "kortkommentar-3606:docs/notes/MCP-06/2026-12-19-R7/KILDE-kortkommentar-3606.md": "3b61bce116226f7d1cae6549ef4d0bdaf3f2d73ba47ce1a17ed2a4470b21a33b",
    "kortkommentar-3599:docs/notes/MCP-06/2026-12-19-R7/KILDE-kortkommentar-3599.md": "f35a87fb3267a72336137db6e7f9373dcb930b165ad4e5e7b4a55d86d0530b4d",
    "kortkommentar-3608:docs/notes/MCP-06/2026-12-19-R7/KILDE-kortkommentar-3608.md": "583128d7f6787da908af14364b4ab33919d4376490df2db4b3f7e2b9f46e2c50",
    "kortkommentar-3884:docs/notes/MCP-06/2026-12-19-R7/KILDE-kortkommentar-3884.md": "bfeade09262525d66f8b31e63005a862951a974b65baf25eba9579606359dc8a",
    "repo:docs/papers/efc/jwst_hmf_prereg_v4/src/jwst_hmf_prereg_v4.py": "f4f30417e724a02d4db29d1c1931939dd0a835f4dd7dffa026fc344e997b3f53",
}


def load_source(pin):
    src = pin["source"]
    if src == "repo":
        return repo_bytes(pin["path"]), None
    if src == "hermes-filer":
        p = os.path.join(HF, pin["path"])
        if not os.path.isfile(p):
            return None, f"ikke montert: {p}"
        with open(p, "rb") as f:
            return f.read(), None
    if src.startswith("kortkommentar-"):
        return repo_bytes(pin["path"]), None
    if src == "n1_tar":
        if not os.path.isfile(N1_TAR):
            return None, f"ikke montert: {N1_TAR}"
        with tarfile.open(N1_TAR, "r:gz") as tf:
            f = tf.extractfile(pin["path"])
            if f is None:
                return None, f"medlem mangler: {pin['path']}"
            return f.read(), None
    raise ValueError(src)


def main():
    out = []
    hits = 0
    for pin in PINS:
        b, err = load_source(pin)
        rec = dict(pin)
        if err:
            rec.update(hit=None, note=err)
            out.append(rec)
            continue
        sha = sha256_bytes(b)
        rec["source_sha256"] = sha
        ls = lines_of(b)
        rec["n_lines"] = len(ls)
        if pin["line"] is None:
            rec["hit"] = pin["quote"] in b.decode("utf-8")
        else:
            rec["hit"] = (pin["line"] <= len(ls)) and (pin["quote"] in ls[pin["line"] - 1])
        key = f"{pin['source']}:{pin['path']}"
        if key in EXPECTED_SHA and EXPECTED_SHA[key] != sha:
            rec["hit"] = False
            rec["note"] = f"sha256 avviker: {sha} != {EXPECTED_SHA[key]}"
        rec["expected_sha256"] = EXPECTED_SHA.get(key)
        if rec["hit"]:
            hits += 1
        out.append(rec)

    res = dict(n_pins=len(out), n_hit=hits,
               n_na=sum(1 for r in out if r.get("hit") is None),
               n_miss=sum(1 for r in out if r.get("hit") is False),
               pins=out)
    with open(os.path.join(HERE, "pins.json"), "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
        f.write("\n")
    print(json.dumps({k: res[k] for k in ("n_pins", "n_hit", "n_na", "n_miss")}))
    for r in out:
        if r.get("hit") is not True:
            print("  ", r["id"], r.get("hit"), r.get("note", ""))
    return 0 if res["n_miss"] == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
