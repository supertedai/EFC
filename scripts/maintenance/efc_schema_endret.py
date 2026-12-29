#!/usr/bin/env python3
"""Decide whether the efc-schema job must run (t_8a2df9c1).

efc-schema is a required check on main. A required check that a path filter
never starts stays «expected» forever and blocks every PR that does not touch
the filtered paths. The workflow therefore starts on every push and PR, and
this script, run by the first job (`changes`), decides whether the full
`schema` job is needed. The last job (`schema-gate`) always reports, and it is
the context branch protection requires.

The watched patterns live in ONE place: the `WATCHED` env of the `changes` job
in .github/workflows/efc-schema.yml, one GitHub glob per line. `*` does not
cross `/`, `**` does — the same rules `on.<event>.paths` used.

Fail-safe: any doubt means RUN. An unknown event, a push without a usable
`before` (new branch, force push to an unreachable commit), or a git error all
give `schema=true`. Skipping the check on doubt would make the gate green
without measuring anything. An empty pattern list is a broken configuration,
not «nothing to watch»: it exits 1, so `changes` fails and the gate is red.

Trust: a PR can change this script (or the workflow) to always answer «no».
That is the same trust as before, when a PR could change the path filter;
the guard is review of the PR, not this script.

Output: `schema=true|false` appended to $GITHUB_OUTPUT (or printed).
"""
from __future__ import annotations

import os
import re
import subprocess
import sys

NULL_SHA = "0" * 40


def glob_to_regex(pattern: str) -> re.Pattern[str]:
    """GitHub path-filter glob -> regex. `**/` may match zero directories."""
    out, i = [], 0
    while i < len(pattern):
        if pattern.startswith("**/", i):
            out.append(r"(?:.*/)?")
            i += 3
        elif pattern.startswith("**", i):
            out.append(r".*")
            i += 2
        elif pattern[i] == "*":
            out.append(r"[^/]*")
            i += 1
        elif pattern[i] == "?":
            out.append(r"[^/]")
            i += 1
        else:
            out.append(re.escape(pattern[i]))
            i += 1
    return re.compile("".join(out) + r"\Z")


def parse_patterns(text: str) -> list[str]:
    return [ln.strip() for ln in text.splitlines()
            if ln.strip() and not ln.strip().startswith("#")]


def matching(files: list[str], patterns: list[str]) -> list[str]:
    regexes = [glob_to_regex(p) for p in patterns]
    return [f for f in files if any(r.match(f) for r in regexes)]


def changed_files(event: str, before: str | None) -> list[str] | None:
    """The files this event changes, or None when that cannot be known."""
    if event == "pull_request":
        # actions/checkout checks out the PR's merge commit: its first parent
        # is the base branch tip, so this is exactly what the merge adds.
        rng = ["HEAD^1", "HEAD"]
    elif event == "push":
        if not before or before == NULL_SHA:
            return None
        rng = [before, "HEAD"]
    else:
        return None
    # --no-renames: with rename detection (git's default) a file moved OUT of
    # a watched path shows only its new name, and the move goes unseen.
    # -z: without it git quotes and escapes non-ASCII paths
    # ("s\303\246rlig.json"), and the quoted name matches no pattern.
    # Both gave a false «no» in review of t_8a2df9c1.
    r = subprocess.run(["git", "diff", "--name-only", "--no-renames", "-z", *rng],
                       capture_output=True)
    if r.returncode != 0:
        print(f"git diff failed ({r.returncode}): "
              f"{r.stderr.decode('utf-8', 'replace').strip()}", file=sys.stderr)
        return None
    return [p for p in r.stdout.decode("utf-8", "surrogateescape").split("\0") if p]


def decide(event: str, files: list[str] | None, patterns: list[str]) -> tuple[bool, str]:
    if files is None:
        return True, f"cannot tell what the {event!r} event changes; running"
    hits = matching(files, patterns)
    if hits:
        return True, f"{len(hits)} watched file(s) changed: " + ", ".join(hits[:20])
    return False, f"none of {len(files)} changed file(s) is watched; skipping"


def main() -> int:
    patterns = parse_patterns(os.environ.get("WATCHED", ""))
    if not patterns:
        print("WATCHED is empty — a broken configuration, not «nothing to watch»",
              file=sys.stderr)
        return 1
    event = os.environ.get("GITHUB_EVENT_NAME", "")
    run, why = decide(event, changed_files(event, os.environ.get("BEFORE")), patterns)
    print(why)
    line = f"schema={'true' if run else 'false'}\n"
    target = os.environ.get("GITHUB_OUTPUT")
    if target:
        with open(target, "a", encoding="utf-8") as fh:
            fh.write(line)
    else:
        print(line, end="")
    return 0


if __name__ == "__main__":
    sys.exit(main())
