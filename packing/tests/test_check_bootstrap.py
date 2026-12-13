"""Controls for `devtools.check_bootstrap`, the setup facts a fresh clone needs.

The two facts added on 2026-12-13 are pinned on repositories built in `tmp_path`: an
unset `origin/HEAD`, one pointing at a branch the clone never fetched, a lone remote
that is not called `origin`, and several remotes none of which is. The tbd pin is read
the way the SessionStart hook validates it, so a value that is not an exact version is
never printed as an install command. The uv release-asset names are the ones GitHub
serves, checked on 2026-12-13.
"""

from __future__ import annotations

import subprocess
from pathlib import Path

import pytest

from devtools import check_bootstrap
from devtools.check_bootstrap import tbd_pin, uv_from_github, uv_release_target


def _git(cwd: Path, *args: str) -> str:
    done = subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True, text=True)
    return done.stdout.strip()


@pytest.fixture
def clone(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """A clone of a one-commit repository, with `origin/HEAD` unset."""
    upstream = tmp_path / "upstream"
    upstream.mkdir()
    _git(upstream, "init", "-q", "-b", "main")
    _git(
        upstream,
        "-c",
        "user.name=t",
        "-c",
        "user.email=t@t",
        "commit",
        "-q",
        "--allow-empty",
        "-m",
        "first",
    )
    work = tmp_path / "work"
    _git(tmp_path, "clone", "-q", str(upstream), str(work))
    _git(work, "remote", "set-head", "origin", "-d")
    monkeypatch.setattr(check_bootstrap, "REPO", work)
    return work


@pytest.mark.usefixtures("clone")
def test_unset_origin_head_fails_with_the_repair() -> None:
    fact = check_bootstrap.default_branch_resolves()
    assert not fact.holds
    assert "unset" in fact.detail
    assert fact.remedy is not None
    assert "git remote set-head origin --auto" in fact.remedy


def test_resolved_origin_head_holds(clone: Path) -> None:
    _git(clone, "remote", "set-head", "origin", "--auto")
    fact = check_bootstrap.default_branch_resolves()
    assert fact.holds
    assert fact.detail == "refs/remotes/origin/main"


def test_dangling_origin_head_fails(clone: Path) -> None:
    """tbd needs the target too: a symbolic ref to an unfetched branch is unresolved."""
    _git(clone, "symbolic-ref", "refs/remotes/origin/HEAD", "refs/remotes/origin/trunk")
    fact = check_bootstrap.default_branch_resolves()
    assert not fact.holds
    assert "has not fetched" in fact.detail


def test_a_lone_remote_not_called_origin_is_the_one_read(clone: Path) -> None:
    _git(clone, "remote", "rename", "origin", "upstream")
    fact = check_bootstrap.default_branch_resolves()
    assert not fact.holds
    assert "refs/remotes/upstream/HEAD" in fact.detail
    assert fact.remedy is not None
    assert "git remote set-head upstream --auto" in fact.remedy


def test_several_remotes_and_no_origin_fail(clone: Path) -> None:
    _git(clone, "remote", "rename", "origin", "fork")
    _git(clone, "remote", "add", "upstream", str(clone))
    fact = check_bootstrap.default_branch_resolves()
    assert not fact.holds
    assert "none is origin" in fact.detail


def test_no_remote_holds(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    _git(tmp_path, "init", "-q")
    monkeypatch.setattr(check_bootstrap, "REPO", tmp_path)
    assert check_bootstrap.default_branch_resolves().holds


@pytest.mark.parametrize(
    ("value", "pin"),
    [
        ("0.10.0", "0.10.0"),
        ("1.2.3-rc.1", "1.2.3-rc.1"),
        ("0.10.0;touch${IFS}/tmp/pwned", None),
        ("npm:some-other-package@1.0.0", None),
        ("latest", None),
        ("0.10", None),
    ],
)
def test_the_tbd_pin_is_an_exact_version_or_nothing(
    tmp_path: Path, value: str, pin: str | None
) -> None:
    config = tmp_path / "config.yml"
    config.write_text(f"tbd_version: 0.10.0\ntbd_fallback_version: {value}\n", encoding="utf-8")
    assert tbd_pin(config) == pin


def test_a_missing_tbd_pin_is_none(tmp_path: Path) -> None:
    config = tmp_path / "config.yml"
    config.write_text("tbd_version: 0.10.0\n", encoding="utf-8")
    assert tbd_pin(config) is None
    assert tbd_pin(tmp_path / "absent.yml") is None


def test_this_repositorys_pin_is_valid() -> None:
    assert tbd_pin() is not None


@pytest.mark.parametrize(
    ("system", "machine", "target"),
    [
        ("linux", "x86_64", "x86_64-unknown-linux-gnu"),
        ("linux", "aarch64", "aarch64-unknown-linux-gnu"),
        ("linux", "armv7l", "armv7-unknown-linux-gnueabihf"),
        ("linux", "ppc64le", "powerpc64le-unknown-linux-gnu"),
        ("darwin", "arm64", "aarch64-apple-darwin"),
        ("darwin", "x86_64", "x86_64-apple-darwin"),
        ("win32", "AMD64", None),
        ("linux", "riscv64", None),
    ],
)
def test_uv_release_targets(system: str, machine: str, target: str | None) -> None:
    assert uv_release_target(system, machine) == target


def test_the_github_uv_route_creates_its_directory() -> None:
    route = uv_from_github("x86_64-unknown-linux-gnu")
    assert route is not None
    assert route.index('mkdir -p "$HOME/.local/bin"') < route.index("cp ")
    assert "mktemp -d" in route
    assert uv_from_github(None) is None


def test_the_uv_remedy_pastes_as_one_command() -> None:
    """The GitHub route rides as a shell comment, so the printed line still parses."""
    remedy = check_bootstrap.uv_remedy()
    done = subprocess.run(["bash", "-n", "-c", remedy], check=False, capture_output=True)
    assert done.returncode == 0, done.stderr
