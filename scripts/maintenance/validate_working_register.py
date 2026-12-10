#!/usr/bin/env python3
"""validate_working_register.py - fail-closed control of the working-register identifier register.

WHY THIS EXISTS
---------------
T8 (MCP-01) gave the *symbols of the physics* a namespace: 41 rows, one meaning
per glyph. Outside that register the identifiers of the *work register* - card
titles, file names, prose, task numbers, board priorities - kept colliding. The
measured case: MCP-00 renamed the knowledge levels L1-L3 to C1-C3 to escape the
regime axis L0-L3, and the rename collided with the Dirac/ADM phase steps
(MCP03) and the axis contract rules (MCP04). The correction of one collision
produced two new ones, because the namespace was introduced per case instead of
as a rule.

This control is the rule made mechanical. It does NOT rename anything and it
does NOT decide any identity question. It checks four things:

  1. Form. Every identity matches <SCOPE>.<AREA>.<OBJECT>[.<STEP>] with SCOPE
     and AREA in the register's own closed vocabularies, ASCII only. A STEP
     ordinal is legal only when the row declares `list_frozen` and
     `list_version` - a slot in an unfrozen list is not an identity.
  2. Evidence. Every source is prefixed `repo:` (the path must exist in this
     tree) or `ekstern:` (a source outside the tree - honest marking instead
     of a false repo path). An unmarked path is an error, because the register
     cannot then be audited.
  3. Coverage of collisions. Every pair of rows that shares a bare alias token
     must be resolved, by a family rule or by an override. An unresolved pair
     is an error: a register that lists a collision and stays silent about it
     is a list, not a control.
  4. Honesty of the count. The committed `counts` block must equal what the
     rows imply. A stale count is an error, because the count is what the
     register is cited for.

THE EXIT CRITERION THIS CONTROL CANNOT REACH
--------------------------------------------
The card's exit is "no glyph carries two meanings in cards, file names or prose
without a namespace qualifier". That is a state of the world, and changing it
means renaming card titles and published files - a human decision, explicitly
out of scope here. `--sweep` measures the distance to that state; it does not
close it. The sweep is a SCREENING (MCP-00's `D`), never a coverage (`V`): the
matcher counts homographs (a bare `R` in `R=8` is not the same R), so every
number it prints is an upper bound on sites and a lower bound on nothing.

Usage:
  python3 scripts/maintenance/validate_working_register.py [--json]
  python3 scripts/maintenance/validate_working_register.py --sweep [--write-sweep PATH]
Exit: 0 = OK, 1 = error (including a tool error - the register is fail-closed).
"""
from __future__ import annotations

import argparse
import json
import re
import sqlite3
import sys
from pathlib import Path

ROT = Path(__file__).resolve().parents[2]
REGISTER = "governance/working-register-identifiers.json"

ID_RE = re.compile(r"^[A-Z][A-Z0-9]*\.[A-Z][A-Z0-9_]*\.[A-Z][A-Z0-9_]*(\.[A-Z][A-Z0-9_]*)?$")
TOKEN_RE = re.compile(r"^[A-Za-z\u0393][A-Za-z0-9_\u0393]*$")

ROW_KEYS = {
    "id", "family", "aliases", "meaning", "kind", "owner", "locations", "sources",
    "source_status", "verified", "t8_ref", "list_frozen", "list_version",
    "variant_of", "discriminator", "same_as",
}
REQUIRED_ROW_KEYS = {"id", "family", "aliases", "meaning", "kind", "owner", "sources",
                     "source_status", "verified"}
FAMILY_KEYS = {"id", "label", "glyphs", "rule", "overrides", "note"}
RULE_KEYS = {"status", "basis", "discriminator"}
OVERRIDE_KEYS = {"a", "b", "status", "basis", "gate"}
SURFACE_KEYS = {"id", "kind", "path", "paths", "extensions", "note", "filter"}
TOP_KEYS = {
    "register", "schema_version", "base_revision", "built_by", "status", "extends",
    "identity_form", "scopes", "areas", "identity_statuses", "rows", "families",
    "sweep_surfaces", "counts", "validation_errors",
}

TEXT_EXT = {"md", "tex", "py", "json"}
MAX_BYTES = 1_500_000


def rel(p: Path) -> str:
    try:
        return str(p.relative_to(ROT))
    except ValueError:
        return str(p)


def load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def check(reg: dict) -> tuple[list[str], dict, dict]:
    errs: list[str] = []
    counts: dict = {}

    unknown = set(reg) - TOP_KEYS
    for k in sorted(unknown):
        errs.append(f"schema: unknown top-level key {k!r} (the register is closed)")
    missing = TOP_KEYS - set(reg)
    for k in sorted(missing):
        errs.append(f"schema: missing top-level key {k!r}")

    form = reg.get("identity_form", {})
    pattern = form.get("regex")
    if not pattern:
        errs.append("identity_form: no regex declared - the form is then not a rule")
        pattern = ID_RE.pattern

    scopes = reg.get("scopes", {})
    areas = reg.get("areas", {})
    statuses = reg.get("identity_statuses", {})

    rows = reg.get("rows", [])
    if not isinstance(rows, list) or not rows:
        errs.append("rows: missing or empty")
        return errs, counts

    ids: dict[str, dict] = {}
    token_rows: dict[str, set[str]] = {}

    for i, r in enumerate(rows):
        where = f"rows[{i}]"
        if not isinstance(r, dict):
            errs.append(f"{where}: not an object")
            continue
        unk = set(r) - ROW_KEYS
        for k in sorted(unk):
            errs.append(f"{where}: unknown key {k!r}")
        for k in sorted(REQUIRED_ROW_KEYS - set(r)):
            errs.append(f"{where}: missing key {k!r}")
        rid = r.get("id")
        if not isinstance(rid, str):
            errs.append(f"{where}: id is not a string")
            continue
        where = rid
        if rid in ids:
            errs.append(f"{rid}: duplicate id")
        ids[rid] = r

        if not re.match(pattern, rid):
            errs.append(f"{rid}: id does not match the declared form")
            continue
        parts = rid.split(".")
        if parts[0] not in scopes:
            errs.append(f"{rid}: scope {parts[0]!r} is not in the declared scope vocabulary")
        declared_areas = areas.get(parts[0], [])
        if parts[1] not in declared_areas:
            errs.append(f"{rid}: area {parts[1]!r} is not declared for scope {parts[0]!r}")
        has_step = len(parts) == 4
        if has_step and not r.get("list_frozen"):
            errs.append(f"{rid}: has a STEP ordinal but does not declare list_frozen")
        if r.get("list_frozen") and not r.get("list_version"):
            errs.append(f"{rid}: list_frozen without list_version - an unfrozen ordinal is not an identity")
        if not has_step and r.get("list_frozen") and rid.split(".")[2].isdigit():
            errs.append(f"{rid}: ordinal object name without a STEP segment")

        for k in ("meaning", "kind", "owner", "source_status", "verified"):
            if not isinstance(r.get(k), str) or not r.get(k, "").strip():
                errs.append(f"{rid}: {k} is empty")

        aliases = r.get("aliases")
        if not isinstance(aliases, list) or not aliases:
            errs.append(f"{rid}: aliases missing or empty")
            aliases = []
        for a in aliases:
            if not isinstance(a, str) or not TOKEN_RE.match(a):
                errs.append(f"{rid}: alias {a!r} is not a declared-grammar token (ASCII/`Gamma` only)")
                continue
            token_rows.setdefault(a, set()).add(rid)
        if len(set(aliases)) != len(aliases):
            errs.append(f"{rid}: duplicate alias in the row")

        srcs = r.get("sources")
        if not isinstance(srcs, list) or not srcs:
            errs.append(f"{rid}: sources missing or empty")
            srcs = []
        for s in srcs:
            if not isinstance(s, str):
                errs.append(f"{rid}: source {s!r} is not a string")
                continue
            if s.startswith("repo:"):
                p = s[5:].split("#", 1)[0]
                #:NN and :NN-MM are line pins, not part of the path.
                p = re.sub(r":\d+(-\d+)?$", "", p)
                target = ROT / p
                if not target.exists():
                    errs.append(f"{rid}: repo source does not exist in this tree: {p}")
            elif not s.startswith("ekstern:"):
                errs.append(f"{rid}: source {s[:40]!r} is neither 'repo:' nor 'ekstern:'")

        if r.get("variant_of") and r["variant_of"] not in ids and r["variant_of"] not in {
            x.get("id") for x in rows if isinstance(x, dict)
        }:
            errs.append(f"{rid}: variant_of points at an unknown row {r['variant_of']!r}")

    # ---------------------------------------------------------------- families
    families = reg.get("families", [])
    fam_ids: dict[str, dict] = {}
    for i, f in enumerate(families):
        where = f"families[{i}]"
        if not isinstance(f, dict):
            errs.append(f"{where}: not an object")
            continue
        for k in sorted(set(f) - FAMILY_KEYS):
            errs.append(f"{where}: unknown key {k!r}")
        for k in sorted(FAMILY_KEYS - set(f)):
            errs.append(f"{where}: missing key {k!r}")
        fid = f.get("id")
        if fid in fam_ids:
            errs.append(f"{where}: duplicate family id {fid!r}")
        fam_ids[fid] = f
        rule = f.get("rule", {})
        for k in sorted(set(rule) - RULE_KEYS):
            errs.append(f"families[{fid}]: unknown rule key {k!r}")
        if rule.get("status") not in statuses:
            errs.append(f"families[{fid}]: rule status {rule.get('status')!r} is not in identity_statuses")
        for o in f.get("overrides", []) or []:
            for k in sorted(set(o) - OVERRIDE_KEYS):
                errs.append(f"families[{fid}]: unknown override key {k!r}")
            if o.get("status") not in statuses:
                errs.append(f"families[{fid}]: override status {o.get('status')!r} is not in identity_statuses")

    for rid, r in ids.items():
        if r.get("family") not in fam_ids:
            errs.append(f"{rid}: family {r.get('family')!r} is not declared")

    # Every declared glyph must be a live token. A glyph carried by a single row
    # is NOT a collision (C7 and C8 of the contract list have no counterpart), so
    # it is reported rather than failed - but a family where nothing collides is a
    # family that no namespace rule is doing any work in, and that is an error.
    non_colliding_glyphs: list[str] = []
    for fid, f in fam_ids.items():
        glyphs = f.get("glyphs", [])
        for g in glyphs:
            owners = token_rows.get(g, set())
            if not owners:
                errs.append(f"families[{fid}]: glyph {g!r} is not used as an alias by any row")
            elif len(owners) < 2:
                non_colliding_glyphs.append(f"{fid}:{g}")
        if glyphs and not any(len(token_rows.get(g, set())) > 1 for g in glyphs):
            errs.append(f"families[{fid}]: no declared glyph collides - the family is vacuous")

    # ------------------------------------------------------- pair resolution
    pairs: dict[tuple[str, str], str] = {}
    for tok, owners in token_rows.items():
        o = sorted(owners)
        for i in range(len(o)):
            for j in range(i + 1, len(o)):
                pairs[(o[i], o[j])] = tok

    resolved: dict[tuple[str, str], dict] = {}
    for fid, f in fam_ids.items():
        for o in f.get("overrides", []) or []:
            a, b = o.get("a"), o.get("b")
            if a not in ids or b not in ids:
                errs.append(f"families[{fid}]: override references unknown row(s) {a!r}, {b!r}")
                continue
            key = tuple(sorted((a, b)))
            if key not in pairs:
                errs.append(f"families[{fid}]: override for {a} / {b} but those rows share no alias token")
                continue
            if key in resolved:
                errs.append(f"families[{fid}]: override for {a} / {b} duplicates an earlier resolution")
            resolved[key] = {"status": o["status"], "source": f"override:{fid}", "basis": o.get("basis", ""),
                             "gate": o.get("gate")}

    for (a, b), tok in sorted(pairs.items()):
        if (a, b) in resolved:
            continue
        fa, fb = ids[a].get("family"), ids[b].get("family")
        if fa != fb:
            errs.append(f"pair {a} / {b} (token {tok!r}) spans two families ({fa}, {fb}) - "
                        f"a token that bridges families needs its own declared family")
            continue
        rule = fam_ids[fa].get("rule", {})
        resolved[(a, b)] = {"status": rule.get("status"), "source": f"rule:{fa}",
                            "basis": rule.get("basis", ""), "gate": None}

    # ---------------------------------------------------------------- counts
    by_status: dict[str, int] = {}
    for v in resolved.values():
        by_status[v["status"]] = by_status.get(v["status"], 0) + 1

    expect = {
        "rows": len(ids),
        "families": len(fam_ids),
        "distinct_alias_tokens": len(token_rows),
        "colliding_alias_tokens": sorted(t for t, o in token_rows.items() if len(o) > 1),
        "collision_pairs": len(pairs),
        "rows_with_t8_ref": sum(1 for r in ids.values() if r.get("t8_ref")),
        "rows_pending_identification": sum(1 for r in ids.values() if r.get("family") == "GAMMA"),
    }
    committed = reg.get("counts", {})
    for k, v in expect.items():
        if committed.get(k) != v:
            errs.append(f"counts: {k} is {committed.get(k)!r} in the file, {v!r} from the rows")

    counts = {
        "rows": len(ids),
        "families": len(fam_ids),
        "alias_tokens": len(token_rows),
        "colliding_alias_tokens": expect["colliding_alias_tokens"],
        "collision_pairs": len(pairs),
        "pairs_by_status": dict(sorted(by_status.items())),
        "non_colliding_family_glyphs": non_colliding_glyphs,
    }
    return errs, counts, resolved


# --------------------------------------------------------------------- sweep
def iter_text(path: Path, exts: set[str]):
    if path.is_file():
        if path.suffix.lstrip(".").lower() in exts and path.stat().st_size <= MAX_BYTES:
            try:
                yield path, path.read_text(encoding="utf-8", errors="replace")
            except OSError:
                yield path, ""
        return
    for p in sorted(path.rglob("*")):
        if not p.is_file():
            continue
        if p.suffix.lstrip(".").lower() not in exts:
            continue
        try:
            if p.stat().st_size > MAX_BYTES:
                continue
            yield p, p.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue


QUALIFIED = re.compile(r"[A-Z][A-Z0-9]*\.[A-Z][A-Z0-9_]*\.[A-Z][A-Z0-9_]*\.$")


def sweep(reg: dict) -> dict:
    rows = reg["rows"]
    token_rows: dict[str, set[str]] = {}
    for r in rows:
        for a in r.get("aliases", []):
            token_rows.setdefault(a, set()).add(r["id"])
    colliding = {t: o for t, o in token_rows.items() if len(o) > 1}

    pats = {t: re.compile(r"(?<![A-Za-z0-9_])" + re.escape(t) + r"(?![A-Za-z0-9_])") for t in colliding}
    per_surface: list[dict] = []
    totals = {t: 0 for t in colliding}
    unmeasured: list[str] = []

    for s in reg.get("sweep_surfaces", []):
        sid = s.get("id")
        exts = set(s.get("extensions", TEXT_EXT))
        hits = {t: 0 for t in colliding}
        qualified_hits = {t: 0 for t in colliding}
        files = 0
        chars = 0

        if s.get("kind") == "kanban_db":
            db = Path(s["path"])
            if not db.exists():
                unmeasured.append(sid)
                continue
            try:
                con = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
                flt = s.get("filter", "")
                q = "select title, body from tasks where title like ? or body like ?"
                texts = [f"{t or ''}\n{b or ''}" for t, b in con.execute(q, (f"%{flt}%", f"%{flt}%"))]
                con.close()
            except sqlite3.Error as exc:
                unmeasured.append(f"{sid} ({exc})")
                continue
            files = len(texts)
            for text in texts:
                chars += len(text)
                for t, p in pats.items():
                    for m in p.finditer(text):
                        hits[t] += 1
                        if QUALIFIED.search(text[max(0, m.start() - 80):m.start()]):
                            qualified_hits[t] += 1
        else:
            paths = s.get("paths") or ([s["path"]] if s.get("path") else [])
            roots = [Path(p) if Path(p).is_absolute() else ROT / p for p in paths]
            missing = [rel(p) for p in roots if not p.exists()]
            if missing:
                unmeasured.append(f"{sid} (missing: {', '.join(missing)})")
            for root in roots:
                if not root.exists():
                    continue
                for p, text in iter_text(root, exts):
                    files += 1
                    chars += len(text)
                    for t, pat in pats.items():
                        for m in pat.finditer(text):
                            hits[t] += 1
                            if QUALIFIED.search(text[max(0, m.start() - 80):m.start()]):
                                qualified_hits[t] += 1

        for t in hits:
            totals[t] += hits[t]
        per_surface.append({
            "surface": sid,
            "files_scanned": files,
            "megachars_scanned": round(chars / 1e6, 2),
            "hits": {t: n for t, n in sorted(hits.items()) if n},
            "qualified_hits": {t: n for t, n in sorted(qualified_hits.items()) if n},
        })

    return {
        "measurement": "working-register bare-alias screening (D, not V)",
        "declared_rule": "token match requires a non-word character on both sides; a hit is 'qualified' only "
                         "when preceded by a <SCOPE>.<AREA>.<OBJECT>. prefix. Homographs are NOT excluded "
                         "(a bare R in 'R=8' counts), so the number is an upper bound on sites to rewrite.",
        "tokens_measured": sorted(colliding),
        "surfaces": per_surface,
        "totals": {t: n for t, n in sorted(totals.items()) if n},
        "total_hits": sum(totals.values()),
        "qualified_total": sum(sum(s["qualified_hits"].values()) for s in per_surface),
        "unmeasured_surfaces": unmeasured,
        "what_this_is_not": "not a semantic count, not a coverage claim, and not the register's exit criterion. "
                            "The exit criterion needs renames, which are a human decision.",
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Validate the working-register identifier register.")
    ap.add_argument("--json", action="store_true", help="print the full result as JSON")
    ap.add_argument("--sweep", action="store_true", help="measure bare-alias usage on the declared surfaces")
    ap.add_argument("--write-sweep", metavar="PATH", help="write the sweep result to PATH")
    ap.add_argument("--register", default=REGISTER)
    args = ap.parse_args()

    path = Path(args.register)
    if not path.is_absolute():
        path = ROT / path
    try:
        reg = load(path)
    except (OSError, json.JSONDecodeError) as exc:
        print(json.dumps({"validation_errors": [f"could not read the register: {exc}"]}, ensure_ascii=False))
        return 1

    errs, counts, resolved = check(reg)
    reg["validation_errors"] = errs

    if args.sweep:
        result = sweep(reg)
        if args.write_sweep:
            Path(args.write_sweep).write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n",
                                              encoding="utf-8")
        print(json.dumps(result, indent=2, ensure_ascii=False))
        return 1 if errs else 0

    if args.json:
        out = {"validation_errors": errs, "counts": counts,
               "resolutions": {f"{a} / {b}": v for (a, b), v in sorted(resolved.items())}}
        print(json.dumps(out, indent=2, ensure_ascii=False))
        return 1 if errs else 0

    print(f"working register: {counts['rows']} rows, {counts['families']} families, "
          f"{counts['collision_pairs']} collision pairs")
    print("pairs by identity status: " + ", ".join(f"{k}={v}" for k, v in counts["pairs_by_status"].items()))
    if errs:
        print(f"FAIL - {len(errs)} error(s)")
        for e in errs:
            print(f"  - {e}")
        return 1
    print("OK - validation_errors=[]")
    return 0


if __name__ == "__main__":
    sys.exit(main())
