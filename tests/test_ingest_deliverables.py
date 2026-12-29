"""scripts/ingest_deliverables.py: fail-closed verification, per-file status, pointers."""
from __future__ import annotations

import hashlib
import importlib.util
import json
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("ingest_deliverables", ROOT / "scripts" / "ingest_deliverables.py")
ing = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ing)


def _sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


@pytest.fixture()
def world(tmp_path: Path):
    src = tmp_path / "src"
    src.mkdir()
    files = {"A-1.md": b"alpha\n", "A-2.md": b"beta\n", "A-3.md": b"gamma\n"}
    for n, b in files.items():
        (src / n).write_bytes(b)
    (src / "SUMS-a.txt").write_text(
        "# set a\n" + "".join(f"{_sha(b)}  {n}\n" for n, b in files.items()), encoding="utf-8")
    (src / "A-loose.md").write_bytes(b"nobody listed me\n")
    repo = tmp_path / "repo"
    repo.mkdir()
    for cmd in (["init", "-q", "-b", "main"], ["config", "user.email", "t@example.invalid"],
                ["config", "user.name", "t"], ["commit", "-q", "--allow-empty", "-m", "root"]):
        subprocess.run(["git", "-C", str(repo), *cmd], check=True)
    return src, repo, files


def _run(src, repo, *extra, capsys=None):
    argv = ["--source", str(src), "--manifest", "SUMS-a.txt", "--repo", str(repo),
            "--dest", "docs/notes/S/2026-12-04", "--series", "S", "--prefix", "A-", *extra]
    code = ing.main(argv)
    out = capsys.readouterr() if capsys else None
    return code, out


def test_clean_set_commits_and_points(world, capsys):
    src, repo, files = world
    code, out = _run(src, repo, "--commit", "--card", "t_0123abcd", capsys=capsys)
    assert code == 0, out.err
    res = json.loads(out.out)
    sha = res["commit"]
    assert len(sha) == 40
    for n in files:
        assert res["pointers"][n] == f"EFC:docs/notes/S/2026-12-04/{n}@{sha}"
        blob = subprocess.run(["git", "-C", str(repo), "show", f"{sha}:docs/notes/S/2026-12-04/{n}"],
                              capture_output=True, check=True).stdout
        assert blob == files[n]
    meta = json.loads((repo / "docs/notes/S/2026-12-04/INGEST.json").read_text())
    assert {f["status"] for f in meta["files"]} == {"forelopig"}
    assert meta["unmanifested"] == ["A-loose.md"]
    body = subprocess.run(["git", "-C", str(repo), "log", "-1", "--format=%B"],
                          capture_output=True, text=True, check=True).stdout
    assert "Oppgave: t_0123abcd" in body


def test_mismatch_refuses_everything(world, capsys):
    src, repo, _ = world
    (src / "A-2.md").write_bytes(b"edited after the manifest\n")
    code, out = _run(src, repo, capsys=capsys)
    assert code == 2
    assert "A-2.md: mismatch" in out.err
    assert not (repo / "docs").exists()


def test_partial_records_what_was_left_out(world, capsys):
    src, repo, _ = world
    (src / "A-2.md").write_bytes(b"edited after the manifest\n")
    code, out = _run(src, repo, "--allow-partial", capsys=capsys)
    assert code == 0, out.err
    d = repo / "docs/notes/S/2026-12-04"
    assert not (d / "A-2.md").exists()
    meta = json.loads((d / "INGEST.json").read_text())
    assert [x["name"] for x in meta["excluded"]] == ["A-2.md"]
    assert meta["excluded"][0]["verdict"] == "mismatch"
    sums = (d / "SHA256SUMS").read_text()
    assert "A-2.md" not in sums and "A-1.md" in sums
    assert "Left out" in (d / "README.md").read_text()


def test_settled_needs_a_memory_id_and_a_verified_file(world, capsys):
    src, repo, _ = world
    code, out = _run(src, repo, "--settled", "A-1.md", capsys=capsys)
    assert code == 2 and "FILE=MEMORY_ID" in out.err
    (src / "A-2.md").write_bytes(b"x\n")
    code, out = _run(src, repo, "--allow-partial", "--settled", "A-2.md=mem-1", capsys=capsys)
    assert code == 2 and "did not verify" in out.err
    code, out = _run(src, repo, "--allow-partial", "--settled", "A-1.md=mem-1", capsys=capsys)
    assert code == 0, out.err
    meta = json.loads((repo / "docs/notes/S/2026-12-04/INGEST.json").read_text())
    by = {f["name"]: f for f in meta["files"]}
    assert by["A-1.md"]["status"] == "settled"
    assert by["A-1.md"]["settled_by_memory_id"] == "mem-1"
    assert by["A-3.md"]["status"] == "forelopig"


def test_unsafe_entries_and_destinations_are_refused(world, capsys):
    src, repo, files = world
    with (src / "SUMS-a.txt").open("a") as fh:
        fh.write(f"{_sha(b'x')}  /etc/passwd\n{_sha(b'y')}  ../up.md\n")
    code, out = _run(src, repo, capsys=capsys)
    assert code == 2 and "unsafe-path" in out.err
    for bad in ("docs/public/x", "docs/notes", "../x", "/abs"):
        with pytest.raises(ing.IngestError):
            ing.check_dest(repo, bad)


def test_conflicting_manifests_are_a_refusal(world, capsys):
    src, repo, _ = world
    (src / "SUMS-b.txt").write_text(f"{_sha(b'other')}  A-1.md\n", encoding="utf-8")
    code = ing.main(["--source", str(src), "--manifest", "SUMS-a.txt", "--manifest", "SUMS-b.txt",
                     "--verify-only"])
    err = capsys.readouterr().err
    assert code == 2 and "A-1.md: conflict" in err


def test_commit_refuses_foreign_staged_changes(world, capsys):
    src, repo, _ = world
    (repo / "other.txt").write_text("staged by someone else\n")
    subprocess.run(["git", "-C", str(repo), "add", "other.txt"], check=True)
    code, out = _run(src, repo, "--commit", capsys=capsys)
    assert code == 2 and "outside" in out.err


def test_rerun_is_idempotent_and_never_overwrites(world, capsys):
    src, repo, _ = world
    assert _run(src, repo, capsys=capsys)[0] == 0
    assert _run(src, repo, capsys=capsys)[0] == 0
    (repo / "docs/notes/S/2026-12-04/A-1.md").write_bytes(b"tampered\n")
    code, out = _run(src, repo, capsys=capsys)
    assert code == 2 and "refusing to overwrite" in out.err


def test_stale_files_in_dest_refuse_the_run(world, capsys):
    """Review finding: a file left by an earlier run must never ride along in the commit."""
    src, repo, _ = world
    assert _run(src, repo, capsys=capsys)[0] == 0
    (src / "A-2.md").write_bytes(b"edited after the manifest\n")
    code, out = _run(src, repo, "--allow-partial", "--commit", capsys=capsys)
    assert code == 2 and "would not write" in out.err and "A-2.md" in out.err
    log = subprocess.run(["git", "-C", str(repo), "log", "--oneline"],
                         capture_output=True, text=True, check=True).stdout
    assert len(log.splitlines()) == 1          # only the root commit


def test_reserved_names_are_refused(world, capsys):
    src, repo, _ = world
    for name in ("README.md", "INGEST.json", "SHA256SUMS", "manifests"):
        (src / name).write_bytes(b"a deliverable with a reserved name\n")
    with (src / "SUMS-a.txt").open("a") as fh:
        for name in ("README.md", "INGEST.json", "SHA256SUMS", "manifests"):
            fh.write(f"{_sha(b'a deliverable with a reserved name' + chr(10).encode())}  {name}\n")
    code, out = _run(src, repo, capsys=capsys)
    assert code == 2
    for name in ("README.md", "INGEST.json", "SHA256SUMS", "manifests"):
        assert f"{name}: unsafe-path" in out.err


def test_symlinks_are_refused_in_source_and_dest(world, capsys, tmp_path):
    src, repo, files = world
    (src / "A-1.md").unlink()
    (src / "A-1.md").symlink_to(tmp_path / "elsewhere.md")
    (tmp_path / "elsewhere.md").write_bytes(files["A-1.md"])
    code, out = _run(src, repo, capsys=capsys)
    assert code == 2 and "A-1.md: missing" in out.err
    (repo / "docs").mkdir()
    (tmp_path / "outside").mkdir()
    (repo / "docs" / "notes").symlink_to(tmp_path / "outside")
    with pytest.raises(ing.IngestError, match="symlink"):
        ing.check_dest(repo, "docs/notes/S/2026-12-04")


def test_ignored_dest_gives_no_pointers(world, capsys):
    src, repo, _ = world
    (repo / ".gitignore").write_text("docs/notes/S/2026-12-04/A-3.md\n")
    subprocess.run(["git", "-C", str(repo), "add", ".gitignore"], check=True)
    subprocess.run(["git", "-C", str(repo), "commit", "-q", "-m", "ignore"], check=True)
    code, out = _run(src, repo, "--commit", capsys=capsys)
    assert code == 2 and "does not hold" in out.err and "A-3.md" in out.err


def test_notes_are_recorded(world, capsys):
    src, repo, _ = world
    code, out = _run(src, repo, "--note", "basis file left out: stale manifest", capsys=capsys)
    assert code == 0, out.err
    d = repo / "docs/notes/S/2026-12-04"
    assert json.loads((d / "INGEST.json").read_text())["notes"] == ["basis file left out: stale manifest"]
    assert "basis file left out: stale manifest" in (d / "README.md").read_text()
