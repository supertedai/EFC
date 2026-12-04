#!/usr/bin/env python3
"""Bring a set of research deliverables into the repository, pinned by hash.

Research sessions outside this repository write their deliverables to a
working directory together with one or more `sha256sum` manifests. Nothing
there reaches git on its own, and what is not in git is not indexed. This
script is the one road in:

  1. read every manifest (plain `sha256sum` format; `#` lines are comments),
  2. hash every listed file on disk and compare,
  3. refuse the whole set when anything does not match (fail-closed), unless
     `--allow-partial` is given -- then only verified files are copied, and
     every file left out is recorded with the reason,
  4. copy the verified files into `--dest`, re-hash the copies, and write
     `SHA256SUMS` (what is in the directory), `INGEST.json` (where it came
     from, per-file verdict and status) and `README.md`,
  5. with `--commit`, commit exactly that directory and print the pointers
     `EFC:<path>@<commit>` for each file as JSON on stdout.

Status is per file, and the default is the honest one: `forelopig`
(provisional). A file is marked `settled` only by naming it with
`--settled FILE=MEMORY_ID`, where MEMORY_ID is the working-memory entry that
records the settlement. The script does not decide science; it records who
said what, and where.

It does not push, open a pull request, touch a DOI, Figshare, the validation
ledger or any public page. Push and PR come after independent review; see
docs/notes/DELIVERABLE_INGEST.md for the procedure.
"""
from __future__ import annotations

import argparse
import datetime as _dt
import hashlib
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path, PurePosixPath

TOOL_VERSION = "1.0.0"
STATUSES = ("forelopig", "settled")
# Destinations this script may write. A deliverable set is working material:
# it belongs with the notes, or with the pipeline that produced it -- never in
# docs/public/, the ledger or a paper package.
ALLOWED_DEST_ROOTS = ("docs/notes/", "pipelines/")
# Names the tool writes into the target directory itself. A deliverable with
# one of these names would be overwritten by the generated file, so it is
# refused at verification.
RESERVED_NAMES = frozenset({"README.md", "INGEST.json", "SHA256SUMS", "manifests"})
MANIFEST_LINE = re.compile(r"^(?P<sha>[0-9a-fA-F]{64}) [ *](?P<name>.+)$")
MEMORY_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{2,127}$")
CARD_ID = re.compile(r"^t_[0-9a-f]{8}$")


class IngestError(Exception):
    """A refusal. The message says what was refused and why."""


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def safe_name(name: str) -> bool:
    """A manifest entry must name a plain file inside the source directory."""
    if not name or name.startswith(("/", "~")) or "\\" in name:
        return False
    p = PurePosixPath(name)
    return not any(part in ("..", "") for part in p.parts) and len(p.parts) == 1


def parse_manifest(path: Path) -> list[tuple[str, str]]:
    entries: list[tuple[str, str]] = []
    for n, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        line = raw.rstrip("\r")
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        m = MANIFEST_LINE.match(line)
        if not m:
            raise IngestError(f"{path.name}:{n}: not a sha256sum line: {line!r}")
        name = m.group("name")
        if name.startswith("./"):
            name = name[2:]
        entries.append((m.group("sha").lower(), name))
    if not entries:
        raise IngestError(f"{path.name}: manifest lists no files")
    return entries


def verify(source: Path, manifests: list[Path]) -> dict:
    """Hash every listed file. Returns {"manifests": [...], "files": {name: {...}}}."""
    files: dict[str, dict] = {}
    mans: list[dict] = []
    for mpath in manifests:
        if not mpath.is_file():
            raise IngestError(f"manifest not found: {mpath}")
        mans.append({"name": mpath.name, "sha256": sha256_file(mpath)})
        for sha, name in parse_manifest(mpath):
            rec = files.setdefault(name, {"declared": {}, "verdict": None})
            rec["declared"][mpath.name] = sha
    for name, rec in sorted(files.items()):
        declared = set(rec["declared"].values())
        if not safe_name(name):
            rec["verdict"], rec["reason"] = "unsafe-path", "entry is not a plain file name in the source directory"
            continue
        if name in RESERVED_NAMES:
            rec["verdict"], rec["reason"] = "unsafe-path", "name is reserved for a file the tool generates"
            continue
        if len(declared) > 1:
            rec["verdict"], rec["reason"] = "conflict", "manifests disagree about this file's hash"
            continue
        path = source / name
        if not path.is_file() or path.is_symlink():
            rec["verdict"], rec["reason"] = "missing", "listed in a manifest, not a regular file on disk"
            continue
        actual = sha256_file(path)
        rec["sha256"] = actual
        if actual == next(iter(declared)):
            rec["verdict"] = "ok"
        else:
            rec["verdict"] = "mismatch"
            rec["reason"] = "file changed after the manifest was written"
    return {"manifests": mans, "files": files}


def check_dest(repo: Path, dest: str) -> Path:
    rel = PurePosixPath(dest)
    if rel.is_absolute() or ".." in rel.parts:
        raise IngestError(f"--dest must be repository-relative without '..': {dest}")
    text = rel.as_posix()
    if not any(text.startswith(root) and len(text) > len(root) for root in ALLOWED_DEST_ROOTS):
        raise IngestError(f"--dest must be a subdirectory under one of {ALLOWED_DEST_ROOTS}: {dest}")
    target = repo / rel
    # A symlink anywhere on the way would let a copy land outside the tree.
    probe = repo
    for part in rel.parts:
        probe = probe / part
        if probe.is_symlink():
            raise IngestError(f"--dest passes through a symlink: {probe}")
    if not str(target.resolve()).startswith(str(repo.resolve()) + "/"):
        raise IngestError(f"--dest resolves outside the repository: {dest}")
    return target


def check_dest_contents(dest: Path, names: set[str], manifests: set[str]) -> None:
    """The target directory may hold only what this run writes.

    A file left by an earlier run with a different set would otherwise be
    committed by `git add` with no status and no line in SHA256SUMS, while
    the README listed it as left out. Re-running the same set is allowed:
    those names are overwritten only by identical content (checked at copy).
    """
    if not dest.exists():
        return
    allowed = names | {"README.md", "INGEST.json", "SHA256SUMS"}
    stray = []
    for p in sorted(dest.rglob("*")):
        rel = p.relative_to(dest).as_posix()
        if p.is_symlink():
            stray.append(rel + " (symlink)")
        elif p.is_dir():
            if rel != "manifests":
                stray.append(rel + "/")
        elif rel.startswith("manifests/"):
            if rel[len("manifests/"):] not in manifests:
                stray.append(rel)
        elif rel not in allowed:
            stray.append(rel)
    if stray:
        raise IngestError(f"{dest} already holds files this run would not write: {stray}; "
                          "use a new directory, or remove them first")


def parse_settled(values: list[str]) -> dict[str, str]:
    out: dict[str, str] = {}
    for v in values:
        name, sep, mem = v.partition("=")
        if not sep or not name or not MEMORY_ID.match(mem):
            raise IngestError(f"--settled takes FILE=MEMORY_ID, got {v!r}")
        out[name] = mem
    return out


def render_readme(meta: dict) -> str:
    rows = "\n".join(
        f"| `{f['name']}` | {f['status']} | `{f['sha256'][:12]}` |" for f in meta["files"])
    left = "\n".join(
        f"| `{x['name']}` | {x['verdict']} | {x.get('reason', '')} |" for x in meta["excluded"])
    settled = sum(1 for f in meta["files"] if f["status"] == "settled")
    out = [
        f"# {meta['series']} deliverables ({meta['batch']})",
        "",
        f"**Status: working material.** {len(meta['files']) - settled} of "
        f"{len(meta['files'])} files are `forelopig` (provisional) and must not "
        "be cited as a settled result. A file marked `settled` names the "
        "working-memory entry that records the settlement in `INGEST.json`.",
        "",
        "No DOI, Figshare record, validation-ledger entry or public page is "
        "created or changed by this directory. Merge and publication are the "
        "owner's decision.",
        "",
        f"Source: `{meta['source']['host']}:{meta['source']['path']}` · ingested "
        f"`{meta['ingested_at']}` · card `{meta.get('card') or 'none'}` · "
        f"tool `scripts/ingest_deliverables.py` v{meta['tool_version']}",
        "",
        "Verify: `sha256sum -c SHA256SUMS` in this directory. The source "
        "manifests are kept verbatim under `manifests/`.",
        "",
        "| File | Status | sha256 |",
        "|---|---|---|",
        rows,
    ]
    if meta["excluded"]:
        out += ["", "## Left out (not verified against its manifest)", "",
                "| File | Verdict | Reason |", "|---|---|---|", left]
    if meta["notes"]:
        out += ["", "## Notes recorded at ingest", ""] + [f"- {n}" for n in meta["notes"]]
    if meta["unmanifested"]:
        out += ["", "## In the source, but in no manifest (not ingested)", "",
                ", ".join(f"`{n}`" for n in meta["unmanifested"])]
    return "\n".join(out) + "\n"


def git(repo: Path, *args: str) -> str:
    r = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True)
    if r.returncode != 0:
        raise IngestError(f"git {' '.join(args)} failed: {r.stderr.strip()}")
    return r.stdout


def ingest(args: argparse.Namespace) -> dict:
    source = Path(args.source).resolve()
    repo = Path(args.repo).resolve()
    manifests = [Path(m) if Path(m).is_absolute() else source / m for m in args.manifest]
    settled = parse_settled(args.settled or [])
    if args.card and not CARD_ID.match(args.card):
        raise IngestError(f"--card must look like t_<8 hex>: {args.card!r}")

    report = verify(source, manifests)
    files = report["files"]
    bad = {n: r for n, r in files.items() if r["verdict"] != "ok"}
    for name in settled:
        if name not in files:
            raise IngestError(f"--settled names {name!r}, which no manifest lists")
        if name in bad:
            raise IngestError(f"--settled names {name!r}, which did not verify ({bad[name]['verdict']})")
    if bad and not args.allow_partial:
        lines = "\n".join(f"  {n}: {r['verdict']} ({r.get('reason', '')})" for n, r in sorted(bad.items()))
        raise IngestError(f"{len(bad)} file(s) did not verify; nothing copied:\n{lines}\n"
                          "Re-run with --allow-partial to ingest only the verified files.")
    if args.verify_only:
        return {"verified": sorted(n for n in files if n not in bad),
                "refused": {n: r["verdict"] for n, r in bad.items()}}

    dest = check_dest(repo, args.dest)
    manifest_names = {m.name for m in manifests}
    check_dest_contents(dest, {n for n in files if n not in bad}, manifest_names)
    unmanifested = sorted(
        p.name for p in source.iterdir()
        if p.is_file() and p.name not in files and p.name not in manifest_names
        and args.prefix and p.name.startswith(args.prefix))

    dest.mkdir(parents=True, exist_ok=True)
    (dest / "manifests").mkdir(exist_ok=True)
    copied = []
    for name in sorted(n for n in files if n not in bad):
        target = dest / name
        want = files[name]["sha256"]
        if target.exists() and sha256_file(target) != want:
            raise IngestError(f"{target} exists with different content; refusing to overwrite")
        shutil.copyfile(source / name, target)
        if sha256_file(target) != want:
            target.unlink()
            raise IngestError(f"copy of {name} does not hash to its manifest value (source changed "
                              "during the run?); the copy was removed")
        rec = {"name": name, "sha256": want,
               "status": "settled" if name in settled else "forelopig",
               "declared_in": sorted(files[name]["declared"])}
        if name in settled:
            rec["settled_by_memory_id"] = settled[name]
        copied.append(rec)
    if not copied:
        raise IngestError("no file verified; nothing to ingest")
    for m in manifests:
        target = dest / "manifests" / m.name
        if target.exists() and sha256_file(target) != sha256_file(m):
            raise IngestError(f"{target} exists with different content; refusing to overwrite")
        shutil.copyfile(m, target)

    meta = {
        "schema": "efc-deliverable-ingest/1",
        "tool_version": TOOL_VERSION,
        "series": args.series,
        "batch": dest.name,
        "card": args.card,
        "ingested_at": _dt.datetime.now(_dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "source": {"host": args.source_host, "path": args.source_label or str(source)},
        "manifests": report["manifests"],
        "files": copied,
        "excluded": [{"name": n, "verdict": r["verdict"], "reason": r.get("reason", ""),
                      "declared": r["declared"], **({"sha256_on_disk": r["sha256"]} if "sha256" in r else {})}
                     for n, r in sorted(bad.items())],
        "unmanifested": unmanifested,
        "notes": list(args.note or []),
        "pointer_form": "EFC:<repository path>@<commit that added the file>",
    }
    (dest / "INGEST.json").write_text(json.dumps(meta, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (dest / "SHA256SUMS").write_text(
        "".join(f"{f['sha256']}  {f['name']}\n" for f in copied), encoding="utf-8")
    (dest / "README.md").write_text(render_readme(meta), encoding="utf-8")

    rel = dest.relative_to(repo).as_posix()
    out = {"dest": rel, "files": copied, "excluded": [x["name"] for x in meta["excluded"]],
           "unmanifested": unmanifested, "commit": None, "pointers": {}}
    if args.commit:
        git(repo, "add", "--", rel)
        staged = [p for p in git(repo, "diff", "--cached", "--name-only").splitlines() if p]
        stray = [p for p in staged if not p.startswith(rel + "/")]
        if stray:
            raise IngestError(f"the index holds changes outside {rel}: {stray}; commit refused")
        if not staged:
            raise IngestError("nothing to commit (the directory is already in git as it is)")
        msg = args.message or f"docs(notes): {args.series} deliverables {dest.name}, pinned by sha256"
        body = [f"{len(copied)} file(s) verified against their manifests and ingested; "
                f"{len(meta['excluded'])} left out, {len(unmanifested)} unmanifested.",
                "Status per file is in INGEST.json; default forelopig.", ""]
        body.append(f"Oppgave: {args.card}" if args.card else
                    "Oppgave: none (no card for this ingest)")
        body += list(args.trailer or [])
        git(repo, "commit", "-q", "-m", msg, "-m", "\n".join(body))
        sha = git(repo, "rev-parse", "HEAD").strip()
        tree = set(git(repo, "ls-tree", "-r", "--name-only", sha, "--", rel).splitlines())
        missing = [f["name"] for f in copied if f"{rel}/{f['name']}" not in tree]
        if missing:
            raise IngestError(f"commit {sha[:8]} does not hold {missing} (a .gitignore rule?); "
                              "no pointers printed -- fix and amend")
        out["commit"] = sha
        out["pointers"] = {f["name"]: f"EFC:{rel}/{f['name']}@{sha}" for f in copied}
        out["ingest_record"] = f"EFC:{rel}/INGEST.json@{sha}"
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--source", required=True, help="directory holding the deliverables")
    ap.add_argument("--manifest", action="append", required=True,
                    help="sha256sum manifest (name in --source, or absolute path); repeatable")
    ap.add_argument("--dest", help="repository-relative target directory, e.g. docs/notes/MCP-05/2026-12-04")
    ap.add_argument("--series", default="", help="series label for README and commit, e.g. MCP-05")
    ap.add_argument("--repo", default=".", help="repository root (default: current directory)")
    ap.add_argument("--card", help="kanban card id (t_<8 hex>) the deliverables belong to")
    ap.add_argument("--settled", action="append", metavar="FILE=MEMORY_ID",
                    help="mark FILE settled, naming the working-memory entry that records it")
    ap.add_argument("--allow-partial", action="store_true",
                    help="ingest the verified files and record the rest, instead of refusing")
    ap.add_argument("--prefix", default="",
                    help="report source files with this prefix that no manifest lists")
    ap.add_argument("--source-host", default="local", help="host label recorded in INGEST.json")
    ap.add_argument("--source-label", help="source path recorded in INGEST.json (default: --source)")
    ap.add_argument("--verify-only", action="store_true", help="verify and report; copy nothing")
    ap.add_argument("--commit", action="store_true", help="commit the target directory and print pointers")
    ap.add_argument("--message", help="commit subject (English; the language gate reads it)")
    ap.add_argument("--note", action="append",
                    help="a caveat recorded in INGEST.json and README.md; repeatable")
    ap.add_argument("--trailer", action="append", help="extra commit trailer line; repeatable")
    args = ap.parse_args(argv)
    if not args.verify_only and not (args.dest and args.series):
        ap.error("--dest and --series are required unless --verify-only")
    try:
        out = ingest(args)
    except IngestError as exc:
        print(f"refused: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(out, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
