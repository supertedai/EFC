#!/usr/bin/env python3
"""DOI audit of a WordPress site against the ORCID canon. Read-only.

Reads all published content through the open REST API (no login),
extracts DOIs, classifies them against the ORCID corpus and looks up
every DOI that is not in the canon in the doi.org handle API.

Regex and normalisation are the same as in `public_pages_doi_drift.py`
(Symbiose), so the numbers are comparable with DOI_Coverage_Report.md.

Usage:
    python3 scripts/wp_doi_audit.py https://energyflow-cosmology.com/ out/efc
    python3 scripts/wp_doi_audit.py https://www.magnusson.as/ out/magnusson

Writes <out>-result.json (per item, canon/unknown) and <out>-resolve.json
(doi.org answer and Crossref/DataCite title for every unknown DOI).

Measured limits:
- Only published, public content (drafts and private pages are invisible).
- Only DOIs. Claims, numbers and status are not compared.
- Version suffixes (.v1, .v2) are stripped before comparison, so a citation
  of the wrong version of a canonical work is not detected.
- Canonical DOIs are not resolved or title-checked here: a DOI that is in
  the canon can still be attached to the wrong claim.
- "Exists" means doi.org knows the handle, not that the citation is right:
  whether the DOI points at the work the text means must be read against
  the title.
- Exit 2 if the ORCID canon is empty: no drift is reported then.
"""
from __future__ import annotations

import collections
import html
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

ORCID = os.environ.get("EFC_ORCID", "0009-0002-4860-5095")
UA = {"User-Agent": "efc-wp-doi-audit/1.0", "Accept": "application/json"}
DOI_RE = re.compile(r'10\.\d{4,9}/[^\s"\'<>\])},;?#&]+')


def norm(d: str) -> str:
    d = (d or "").strip().lower().rstrip(".").removesuffix("/full")
    return re.sub(r"\.v\d+$", "", d)


def fetch(url: str, timeout: int = 30):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=timeout) as r:
        return json.load(r)


def orcid_canon() -> dict:
    d = fetch(f"https://pub.orcid.org/v3.0/{ORCID}/works")
    canon = {}
    for g in d.get("group", []):
        summ = (g.get("work-summary") or [{}])[0]
        title = (((summ.get("title") or {}).get("title") or {}) or {}).get("value", "")
        for s in (g.get("external-ids") or {}).get("external-id", []):
            if (s.get("external-id-type") or "").lower() == "doi" and s.get("external-id-value"):
                canon[norm(s["external-id-value"])] = title
    return canon


def wp_all(site: str, kind: str) -> list:
    out, page = [], 1
    while True:
        url = (f"{site.rstrip('/')}/wp-json/wp/v2/{kind}?per_page=100&page={page}"
               "&_fields=id,date,modified,link,title,content,excerpt")
        try:
            batch = fetch(url)
        except urllib.error.HTTPError as e:
            if e.code == 400 and page > 1:  # past the last page
                break
            raise
        if not batch:
            break
        out += batch
        if len(batch) < 100:
            break
        page += 1
    return out


def resolve(doi: str) -> dict:
    """resolver: 1 = exists, "not_found" = handle unknown (HTTP 404 / responseCode 100),
    "unmeasured:<reason>" = everything else (429, 5xx, network error). Only 404/100
    is a verdict of absence."""
    try:
        code = fetch("https://doi.org/api/handles/" + doi, 15).get("responseCode")
    except urllib.error.HTTPError as e:
        if e.code == 404:
            try:
                code = json.load(e).get("responseCode")
            except Exception:  # a 404 without a JSON body (CDN/proxy) is not a handle verdict
                return {"resolver": "unmeasured:http404/unknown-body", "title": ""}
            if code != 100:
                return {"resolver": f"unmeasured:http404/rc{code}", "title": ""}
        else:
            return {"resolver": f"unmeasured:http{e.code}", "title": ""}
    except Exception as e:  # network down is not "does not exist"
        return {"resolver": f"unmeasured:{type(e).__name__}", "title": ""}
    if code == 100:
        return {"resolver": "not_found", "title": ""}
    if code != 1:
        return {"resolver": f"unmeasured:rc{code}", "title": ""}
    title = ""
    try:
        m = fetch("https://api.crossref.org/works/" + doi, 15)["message"]
        title = (m.get("title") or [""])[0]
    except Exception:
        try:
            a = fetch("https://api.datacite.org/dois/" + doi, 15)["data"]["attributes"]
            title = a["titles"][0]["title"]
        except Exception:
            title = ""
    return {"resolver": code, "title": title}


def main() -> int:
    site, out = sys.argv[1], sys.argv[2]
    canon = orcid_canon()
    if not canon:
        print("ORCID canon empty -- no drift reported", file=sys.stderr)
        return 2
    items = []
    for kind in ("posts", "pages"):
        for it in wp_all(site, kind):
            text = html.unescape(urllib.parse.unquote(
                it["content"]["rendered"] + " " + it["excerpt"]["rendered"]))
            items.append({
                "type": kind, "id": it["id"], "title": html.unescape(it["title"]["rendered"]),
                "link": it["link"], "date": it["date"][:10], "modified": it["modified"][:10],
                "dois": sorted({norm(m) for m in DOI_RE.findall(text)}),
            })
    seen = collections.defaultdict(list)
    for e in items:
        for d in e["dois"]:
            seen[d].append(f"{e['type']}:{e['id']}")
    unknown = {d: ps for d, ps in sorted(seen.items()) if d not in canon}
    lookups = {d: resolve(d) for d in unknown}
    summary = {
        "site": site, "orcid": ORCID, "canon": len(canon), "items": len(items),
        "distinct_dois": len(seen), "in_canon": sum(1 for d in seen if d in canon),
        "unknown": len(unknown),
        "unknown_not_found": sorted(d for d, o in lookups.items() if o["resolver"] == "not_found"),
        "unknown_unmeasured": sorted(d for d, o in lookups.items() if str(o["resolver"]).startswith("unmeasured")),
    }
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    json.dump({"summary": summary, "unknown": unknown,
               "per_item": [dict(e, canon=[d for d in e["dois"] if d in canon],
                                 unknown=[d for d in e["dois"] if d not in canon]) for e in items]},
              open(f"{out}-result.json", "w"), ensure_ascii=False, indent=1)
    json.dump(lookups, open(f"{out}-resolve.json", "w"), ensure_ascii=False, indent=1)
    print(json.dumps({k: (len(v) if isinstance(v, list) else v) for k, v in summary.items()}, ensure_ascii=False))
    for d, o in lookups.items():
        print(("OK         " if o["resolver"] == 1 else f"{o['resolver']!s:<11}"), d, "|", (o["title"] or "")[:90])
    return 0


if __name__ == "__main__":
    sys.exit(main())
