"""Exercise the real projection over synthetic Git histories."""
import json
import shutil
import subprocess
from pathlib import Path


SOURCE = Path(__file__).resolve().parents[1] / "scripts/maintenance/changelog_projeksjon.py"
JSON_PATH = Path("docs/validation-ledger/data/changelog.json")
HTML_PATH = Path("docs/public/EFC_Changelog.html")


def git(repo, *args):
    return subprocess.run(["git", *args], cwd=repo, check=True, capture_output=True, text=True).stdout.strip()


def commit(repo, path, text, message):
    f = repo / path
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(text, encoding="utf-8")
    git(repo, "add", str(path))
    git(repo, "commit", "-m", message)
    return git(repo, "rev-parse", "HEAD")


def fixture_repo(tmp_path):
    repo = tmp_path / "repo"
    repo.mkdir()
    git(repo, "init", "-b", "main")
    git(repo, "config", "user.name", "Test")
    git(repo, "config", "user.email", "test@example.org")
    script = repo / "scripts/maintenance/changelog_projeksjon.py"
    script.parent.mkdir(parents=True)
    shutil.copy(SOURCE, script)
    (repo / JSON_PATH).parent.mkdir(parents=True)
    (repo / JSON_PATH).write_text(json.dumps({"metadata": {}, "changes": []}))
    (repo / HTML_PATH).parent.mkdir(parents=True)
    (repo / HTML_PATH).write_text("<html><h2>2026</h2><ul></ul></html>")
    git(repo, "add", ".")
    git(repo, "commit", "-m", "initial")
    base = git(repo, "rev-parse", "HEAD")
    (repo / JSON_PATH).write_text(json.dumps({"metadata": {"last_processed_sha": base}, "changes": []}))
    git(repo, "add", str(JSON_PATH))
    git(repo, "commit", "-m", "seed")
    git(repo, "update-ref", "refs/remotes/origin/main", "HEAD")
    return repo


def run(repo):
    result = subprocess.run(["python3", "scripts/maintenance/changelog_projeksjon.py"], cwd=repo, capture_output=True, text=True, check=True)
    return result.stdout, (repo / JSON_PATH).read_bytes(), (repo / HTML_PATH).read_bytes()


def test_merge_history_reaches_fixpoint_and_retains_both_branches(tmp_path):
    repo = fixture_repo(tmp_path)
    git(repo, "checkout", "-b", "side")
    side = commit(repo, Path("docs/public/side.html"), "side", "Side page")
    git(repo, "checkout", "main")
    main = commit(repo, Path("docs/public/main.html"), "main", "Main page")
    git(repo, "merge", "--no-ff", "side", "-m", "Merge side")
    merge = git(repo, "rev-parse", "HEAD")
    outputs = [run(repo) for _ in range(4)]
    assert all(o[1:] == outputs[0][1:] for o in outputs[1:])
    cl = json.loads(outputs[0][1])
    assert cl["metadata"]["last_processed_sha"] == merge
    assert {side[:12], main[:12]} <= {entry["id"] for entry in cl["changes"]}
    newer = commit(repo, Path("docs/public/newer.html"), "new", "New page")
    final = run(repo)
    updated = json.loads(final[1])
    assert sum(entry["id"] == newer[:12] for entry in updated["changes"]) == 1
    assert run(repo)[1:] == final[1:]


def test_first_projection_after_merge_and_internal_commit_is_stable(tmp_path):
    repo = fixture_repo(tmp_path)
    git(repo, "checkout", "-b", "side")
    side = commit(repo, Path("docs/public/side.html"), "side", "Side page")
    git(repo, "checkout", "main")
    main = commit(repo, Path("docs/public/main.html"), "main", "Main page")
    git(repo, "merge", "--no-ff", "side", "-m", "Merge side")
    head = commit(repo, Path("internal.txt"), "internal", "Internal change")
    outputs = [run(repo) for _ in range(4)]
    assert all(o[1:] == outputs[0][1:] for o in outputs[1:])
    cl = json.loads(outputs[0][1])
    assert cl["metadata"]["last_processed_sha"] == head
    assert {side[:12], main[:12]} <= {entry["id"] for entry in cl["changes"]}


def test_head_advancing_during_projection_cannot_skip_a_public_commit(tmp_path, monkeypatch):
    import sys
    sys.path.insert(0, str(SOURCE.parent))
    import changelog_projeksjon as cp

    repo = fixture_repo(tmp_path)
    git(repo, "checkout", "-b", "side")
    commit(repo, Path("docs/public/side.html"), "side", "Side page")
    git(repo, "checkout", "main")
    commit(repo, Path("docs/public/main.html"), "main", "Main page")
    git(repo, "merge", "--no-ff", "side", "-m", "Merge side")
    monkeypatch.setattr(cp, "REPO", str(repo))
    monkeypatch.setattr(cp, "JSON", str(repo / JSON_PATH))
    monkeypatch.setattr(cp, "HTML", str(repo / HTML_PATH))
    monkeypatch.setattr(cp, "ensure_nav", lambda text, page: text)
    original = cp._hent_commits
    added = []

    def advance_after_scan(*args):
        result = original(*args)
        if not added:
            added.append(commit(repo, Path("docs/public/late.html"), "late", "Late page"))
        return result

    monkeypatch.setattr(cp, "_hent_commits", advance_after_scan)
    assert cp._hoved() == 0
    assert cp._hoved() == 0
    entries = json.loads((repo / JSON_PATH).read_text())["changes"]
    assert sum(entry["id"] == added[0][:12] for entry in entries) == 1
    assert added[0][:12] in (repo / HTML_PATH).read_text()


def test_linear_history_keeps_last_relevant_commit(tmp_path):
    repo = fixture_repo(tmp_path)
    relevant = commit(repo, Path("docs/public/page.html"), "page", "Public page")
    commit(repo, Path("internal.txt"), "internal", "Internal change")
    first = run(repo)
    assert json.loads(first[1])["metadata"]["last_processed_sha"] == relevant
    assert run(repo)[1:] == first[1:]


def test_origin_main_without_new_public_commits_returns_early(tmp_path):
    repo = fixture_repo(tmp_path)
    before = ((repo / JSON_PATH).read_bytes(), (repo / HTML_PATH).read_bytes())
    output = run(repo)
    assert "no new commits" in output[0]
    assert output[1:] == before
