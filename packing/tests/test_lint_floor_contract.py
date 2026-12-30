"""The lint and type floors as declared contracts: one runtime, the rule families the
project has argued for, and every tracked Python file under a gate or on a named list.

`pyproject.toml` is read rather than trusted, and the file inventory comes from git, so a
new directory of Python that neither ruff nor basedpyright reaches fails here before it
fails by surprise.
"""

from __future__ import annotations

import subprocess
import sys
import tomllib
from pathlib import Path
from typing import cast

PROJECT_ROOT = Path(__file__).resolve().parents[1]
REPOSITORY_ROOT = PROJECT_ROOT.parent
PYPROJECT = PROJECT_ROOT / "pyproject.toml"
WORKBENCH_ROOT = REPOSITORY_ROOT / "packages/workbench"

#: Rule families the floor enables, each argued for in `pyproject.toml` beside its entry.
REQUIRED_FAMILIES = {
    "F", "E", "W", "I", "UP", "B", "A", "ARG", "BLE", "C4", "C90", "DTZ", "EM", "ERA",
    "FBT", "FLY", "FURB", "ICN", "ISC", "LOG", "N", "PERF", "PIE", "PL", "PT", "PTH",
    "PYI", "RET", "RSE", "RUF", "SIM", "SLF", "T20", "TID", "TRY",
}  # fmt: skip

#: Tracked Python that is deliberately outside both gates, with the reason it stays out.
NAMED_EXCLUSIONS = {
    # The literature archive holds other authors' verifier scripts as downloaded.
    "packing/resources/": "archived third-party source, never edited to look tidy",
    # An independent reviewer's file, retained verbatim as evidence.
    "packing/cases/n12_fractional_certificate/independent_verify.py": (
        "independent reviewer's verifier, checked by being run"
    ),
    # A byte-identical mirror of `.agents/skills`, kept by `make skills-sync` and
    # compared by `make skills-check`; linting the source copy covers it.
    ".claude/skills/": "mirror of .agents/skills",
    # Evan Daniel's regularizer, copied byte for byte at a pin and held to its manifest by
    # `devtools.check_vendored_evand`: other authors' bytes, run as a generator whose every
    # output this project's exact checkers decide, and changed only by a recorded patch.
    "vendor/evand-regularize/": "vendored third-party code at a pin (its README.md)",
    # A stage 4 review's clean-room checkers, retained verbatim beside the certificates
    # they decided (think-ruu2): the receipts the review cites are bound to these bytes.
    "packing/cases/register_candidates/think-ruu2-2026-10-31/review/": (
        "a stage 4 review's retained checkers, checked by being run"
    ),
    # T-533's stage 4 review's programs, kept the same way (think-vaoh): its README gives
    # the SHA-256 of each program as it produced the receipts beside it.
    "packing/cases/register_candidates/think-vaoh-2026-12-27/stage4-review/": (
        "a stage 4 review's retained programs, checked by being run"
    ),
}


def _mapping(value: object) -> dict[str, object]:
    assert isinstance(value, dict)
    return cast("dict[str, object]", value)


def _config() -> dict[str, object]:
    return tomllib.loads(PYPROJECT.read_text(encoding="utf-8"))


def _tool(name: str) -> dict[str, object]:
    return _mapping(_mapping(_config()["tool"])[name])


def _project_python() -> list[str]:
    listing = subprocess.run(
        [
            "git",
            "ls-files",
            "--cached",
            "--others",
            "--exclude-standard",
            "--",
            "*.py",
            "*.pyi",
        ],
        cwd=REPOSITORY_ROOT,
        capture_output=True,
        text=True,
        check=True,
    )
    return [line for line in listing.stdout.splitlines() if line]


def _handwritten_skills() -> list[str]:
    text = (REPOSITORY_ROOT / "Makefile").read_text(encoding="utf-8")
    for line in text.splitlines():
        if line.startswith("HANDWRITTEN_SKILLS"):
            return line.split(":=", 1)[1].split()
    raise AssertionError("Makefile does not declare HANDWRITTEN_SKILLS")


def test_one_runtime_is_declared_everywhere() -> None:
    project = _mapping(_config()["project"])
    pyright = _tool("basedpyright")
    assert project["requires-python"] == ">=3.14,<3.15"
    assert _tool("ruff")["target-version"] == "py314"
    assert pyright["pythonVersion"] == "3.14"
    assert pyright["typeCheckingMode"] == "standard"
    pinned = (PROJECT_ROOT / ".python-version").read_text(encoding="utf-8").strip()
    assert pinned.startswith("3.14")


def test_the_rule_families_are_enabled_and_print_is_a_checked_boundary() -> None:
    lint = _mapping(_tool("ruff")["lint"])
    select = lint["select"]
    ignore = lint["ignore"]
    assert isinstance(select, list)
    assert isinstance(ignore, list)
    assert set(select) >= REQUIRED_FAMILIES
    assert "T201" not in ignore
    # Every place printing is allowed is a tool, named one directory or module at a time.
    waived = {
        path
        for path, rules in _mapping(lint["per-file-ignores"]).items()
        if isinstance(rules, list) and "T201" in rules
    }
    assert waived == {
        "devtools/*",
        "cases/*",
        "tests/*",
        "benchmarks/*",
        "frankensim-probe/*",
        "src/sqpack/cli/*",
        "src/sqpack/campaign/runner.py",
        "src/sqpack/campaign/ledger.py",
        # The retained video spikes are tools of the same kind -- generators, measurement
        # scripts and browser checks whose interface is what they print -- and were waived
        # wholesale when the lint floor was raised over them. `**` rather than `*` because
        # they sit two directories below `packing/`.
        "atlas/known-best/video/spikes/**",
        # An intake pass's retained review programs (`campaign/issue-intake/*/review/`),
        # which report by printing like the other tools; `**` because they sit two
        # directories below `campaign/`.
        "campaign/issue-intake/**",
        # The workbench's command modules, moved out of that spike into their own package:
        # the same tools, whose progress and receipts are what they print. Written from
        # `packing/` because ruff resolves per-file patterns against this config's root.
        "../packages/workbench/tools/**/*.py",
    }
    ceiling = _mapping(lint["mccabe"])["max-complexity"]
    assert isinstance(ceiling, int)
    assert ceiling <= 57


def test_every_tracked_python_file_is_under_a_gate_or_named() -> None:
    """Ruff walks `packing/` and the hand-written skills; basedpyright walks its
    `include` list. Anything tracked that neither reaches must be on the named list."""
    ruff = _tool("ruff")
    pyright = _tool("basedpyright")
    ruff_exclude = ruff["extend-exclude"]
    include = pyright["include"]
    exclude = pyright["exclude"]
    assert isinstance(ruff_exclude, list)
    assert isinstance(include, list)
    assert isinstance(exclude, list)
    ruff_excluded = [f"packing/{entry}" for entry in ruff_exclude]
    pyright_included = [
        str((PROJECT_ROOT / entry).resolve().relative_to(REPOSITORY_ROOT)) for entry in include
    ]
    pyright_excluded = [
        f"packing/{entry}" for entry in exclude if not entry.startswith((".", "**"))
    ]
    lint_roots = [
        "packing/",
        "packages/workbench/",
        *(f".agents/skills/{name}" for name in _handwritten_skills()),
    ]

    def under(path: str, roots: list[str]) -> bool:
        return any(path == root or path.startswith(root.rstrip("/") + "/") for root in roots)

    unreached: list[str] = []
    project_python = _project_python()
    # A submodule's files never appear here -- git lists its gitlink, not its contents --
    # so `vendor/kpress` needs no entry; a vendored copy held as ordinary files is named.
    for path in project_python:
        named = under(path, list(NAMED_EXCLUSIONS))
        linted = under(path, lint_roots) and not under(path, ruff_excluded)
        typed = under(path, pyright_included) and not under(path, pyright_excluded)
        if not named and not (linted and typed):
            unreached.append(path)
    assert unreached == []

    # A named exclusion that names nothing tracked is a stale entry, not a contract.
    for exclusion in NAMED_EXCLUSIONS:
        assert any(under(path, [exclusion]) for path in project_python), exclusion
    for exclusion in ruff_excluded + pyright_excluded:
        assert any(under(path, [exclusion]) for path in project_python), exclusion
    # And every named exclusion is also an exclusion or non-target of both gates.
    for exclusion in NAMED_EXCLUSIONS:
        assert not (
            exclusion.startswith("packing/") and not under(exclusion, ruff_excluded)
        ) or (exclusion in ruff_excluded), exclusion

    workbench_marker = "packages/workbench/tools/workbench_tools/__init__.py"
    assert workbench_marker in project_python
    assert under(workbench_marker, lint_roots)
    assert under(workbench_marker, pyright_included)


def test_the_workbench_python_floor_rejects_a_print_statement() -> None:
    """The package target uses the packing Ruff configuration, including its T20 floor.

    The sample reaches Ruff on stdin under a package path, so the configuration's own
    per-file rules decide what applies and nothing is written into the source tree, where a
    transient file could race another test's inventory under xdist (#160 R18). The tools
    directory, where `print` is allowed, is the control: the same text passes there.
    """
    ruff = Path(sys.executable).with_name("ruff")
    assert ruff.is_file(), "run this contract through the packing development environment"

    def check(path: Path) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [
                str(ruff),
                "check",
                "--config",
                str(PYPROJECT),
                "--stdin-filename",
                str(path),
                "-",
            ],
            input='print("this must remain a tool-only exception")\n',
            check=False,
            capture_output=True,
            text=True,
            cwd=PROJECT_ROOT,
        )

    done = check(WORKBENCH_ROOT / "floor_violation.py")
    assert done.returncode != 0, "Ruff accepted a package violation below the project floor"
    assert "T201" in done.stdout + done.stderr
    tool = check(WORKBENCH_ROOT / "tools/workbench_tools/floor_violation.py")
    assert tool.returncode == 0, tool.stdout + tool.stderr
    assert not (WORKBENCH_ROOT / "floor_violation.py").exists()
