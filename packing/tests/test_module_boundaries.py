"""Architecture contracts for the packing project's code-maturity layers."""

from __future__ import annotations

import ast
import io
import json
import os
import re
import shlex
import subprocess
import sys
import textwrap
from contextlib import redirect_stdout
from pathlib import Path
from typing import cast

import pytest
import yaml

from devtools import (
    evand_arrangement_reports,
    evand_exact_certificates,
    rigidity_status,
    squish_followup_packets,
    squish_second_update_packets,
    squish_upper_bound_packets,
    upper_bound_packets,
)
from devtools.check_readme import meaningful_top_level_entries
from sqpack.cli import validate
from sqpack.project import ProjectLayoutError, require_project_root
from sqpack.yamlio import safe_load

PROJECT_ROOT = Path(__file__).resolve().parents[1]
REPOSITORY_ROOT = PROJECT_ROOT.parent
SOURCE_ROOT = PROJECT_ROOT / "src" / "sqpack"
VALIDATION_WORKFLOW = REPOSITORY_ROOT / ".github" / "workflows" / "packing-validation.yml"
DEEP_GATE_WORKFLOW = VALIDATION_WORKFLOW.with_name("deep-gate.yml")
PYTHON_VERSION = PROJECT_ROOT / ".python-version"


def _mapping(value: object) -> dict[str, object]:
    assert isinstance(value, dict)
    return cast("dict[str, object]", value)


def _imports(path: Path) -> set[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    imported: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imported.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            imported.add(node.module)
    return imported


def _assert_imports_exclude(paths: list[Path], forbidden: tuple[str, ...]) -> None:
    violations = [
        f"{path.relative_to(PROJECT_ROOT)} imports {imported}"
        for path in paths
        for imported in sorted(_imports(path))
        if imported.startswith(forbidden)
    ]
    assert violations == []


def _process_module_references(path: Path) -> set[str]:
    """Literal Python modules named across a subprocess boundary."""
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    return {
        value
        for node in ast.walk(tree)
        if isinstance(node, ast.Constant)
        and isinstance((value := node.value), str)
        and re.fullmatch(r"(?:cases|devtools)(?:\.[a-zA-Z_][a-zA-Z0-9_]*)+", value)
    }


def test_code_is_segregated_by_maturity_and_dependencies_flow_one_way() -> None:
    required = [
        SOURCE_ROOT,
        SOURCE_ROOT / "research",
        SOURCE_ROOT / "campaign",
        SOURCE_ROOT / "cli",
        PROJECT_ROOT / "cases",
        PROJECT_ROOT / "devtools",
    ]
    assert [path.relative_to(PROJECT_ROOT) for path in required if not path.is_dir()] == []

    reusable = list(SOURCE_ROOT.glob("*.py"))
    research = list((SOURCE_ROOT / "research").glob("*.py"))
    campaign = list((SOURCE_ROOT / "campaign").glob("*.py"))
    cli = list((SOURCE_ROOT / "cli").glob("*.py"))

    _assert_imports_exclude(
        reusable,
        ("sqpack.research", "sqpack.campaign", "cases", "devtools"),
    )
    _assert_imports_exclude(research, ("sqpack.campaign", "cases", "devtools"))
    _assert_imports_exclude(campaign, ("cases", "devtools"))
    _assert_imports_exclude(cli, ("cases", "devtools"))

    assert {
        reference
        for path in reusable + research + campaign
        for reference in _process_module_references(path)
    } == set()
    cli_process_edges = {
        reference for path in cli for reference in _process_module_references(path)
    }
    assert any(reference.startswith("cases.") for reference in cli_process_edges)
    assert any(reference.startswith("devtools.") for reference in cli_process_edges)


def test_repository_applications_fail_clearly_without_a_project_checkout(
    tmp_path: Path,
) -> None:
    with pytest.raises(ProjectLayoutError, match="PACKING_PROJECT_ROOT"):
        require_project_root(tmp_path)


@pytest.mark.parametrize(
    ("module", "arguments"),
    [
        ("sqpack.cli.validate", ["--list"]),
        ("sqpack.cli.witness", ["inspect", "missing.yaml"]),
        ("sqpack.campaign.runner", ["status"]),
        ("sqpack.campaign.ledger", ["check"]),
    ],
)
def test_repository_application_entrypoints_reject_an_invalid_explicit_root(
    tmp_path: Path, module: str, arguments: list[str]
) -> None:
    environment = os.environ.copy()
    environment["PACKING_PROJECT_ROOT"] = str(tmp_path)

    completed = subprocess.run(
        [sys.executable, "-m", module, *arguments],
        cwd=tmp_path,
        env=environment,
        capture_output=True,
        text=True,
        check=False,
    )

    assert completed.returncode != 0
    assert "packing project checkout not found" in completed.stderr
    assert "PACKING_PROJECT_ROOT" in completed.stderr


def test_no_python_implementation_remains_in_ambiguous_legacy_locations() -> None:
    legacy = [
        *PROJECT_ROOT.glob("*.py"),
        *(PROJECT_ROOT / "tools").glob("*.py"),
        *(PROJECT_ROOT / "campaign").glob("*.py"),
        *(PROJECT_ROOT / "sqpack").rglob("*.py"),
    ]
    assert [path.relative_to(PROJECT_ROOT) for path in legacy] == []


def test_no_bash_or_shell_entry_points_remain() -> None:
    # The literature archive retains third-party sources byte for byte, their own
    # verify scripts included; those are retained bytes, not entry points of this
    # project, and the project's replays of them are Python.
    scripts = [
        path
        for pattern in ("*.sh", "*.bash")
        for path in PROJECT_ROOT.rglob(pattern)
        if not any(part.startswith(".") for part in path.relative_to(PROJECT_ROOT).parts)
        and path.relative_to(PROJECT_ROOT).parts[0] != "resources"
    ]
    assert [path.relative_to(PROJECT_ROOT) for path in scripts] == []


def test_readme_inventory_ignores_cache_only_legacy_directories(tmp_path: Path) -> None:
    """A migration remnant is not content, and the index is what says so.

    The inventory used to recognise a cache-only directory by name. It now lists what
    git tracks, so `tools/` holding nothing but bytecode is absent for the same reason
    every other gitignored path is -- `.gitignore` carries `__pycache__/` already.
    """
    repository = tmp_path / "repository"
    repository.mkdir()
    subprocess.run(
        ("git", "-C", str(repository), "init", "-q"), check=True, capture_output=True
    )
    (repository / ".gitignore").write_text("__pycache__/\n", encoding="utf-8")
    (repository / "README.md").write_text("# Example\n", encoding="utf-8")
    (repository / "current").mkdir()
    (repository / "current" / "module.py").write_text("", encoding="utf-8")
    cache = repository / "tools" / "__pycache__"
    cache.mkdir(parents=True)
    (cache / "removed.cpython-314.pyc").write_bytes(b"ignored")
    subprocess.run(
        ("git", "-C", str(repository), "add", "README.md", "current/module.py"),
        check=True,
        capture_output=True,
    )

    assert meaningful_top_level_entries(repository) == {"README.md", "current"}


def _gate_jobs(workflow: Path) -> dict[str, tuple[list[dict[str, object]], str]]:
    """Each post-merge or deferred gate job: its steps and selected command."""
    document = yaml.safe_load(workflow.read_text(encoding="utf-8"))
    found: dict[str, tuple[list[dict[str, object]], str]] = {}
    for job_name, job in _mapping(_mapping(document)["jobs"]).items():
        if "github.event_name == 'pull_request'" in str(_mapping(job).get("if", "")):
            continue
        raw_steps = _mapping(job)["steps"]
        assert isinstance(raw_steps, list)
        steps = [_mapping(step) for step in raw_steps]
        commands = [
            str(step["run"])
            for step in steps
            if isinstance(step.get("run"), str) and "packing-validate" in str(step["run"])
            if "github.event_name == 'pull_request'" not in str(step.get("if", ""))
        ]
        if commands:
            assert len(commands) == 1, f"{job_name} runs the gate twice"
            found[job_name] = (steps, commands[0])
    return found


def _selected_steps(command: str) -> set[str]:
    """What the CLI itself says a workflow command selects, via `--list --format json`.

    Resolved through the CLI rather than by reading the `--only` names off the command,
    for the reason `test_deep_gate_workflow.py` gives for the same helper: `--only` is a
    substring match and `--skip` narrows it, and a private copy of either rule would drift
    from the selector it stands in for.
    """
    tokens = shlex.split(command)
    arguments = tokens[tokens.index("packing-validate") + 1 :]
    stdout = io.StringIO()
    with redirect_stdout(stdout):
        status = validate.main(["--list", "--format", "json", *arguments])
    assert status == 0, f"the CLI refused the workflow's own command: {command}"
    return {str(entry["name"]) for entry in json.loads(stdout.getvalue())}


def _checkout_depth(steps: list[dict[str, object]]) -> object:
    checkout = next(
        step for step in steps if str(step.get("uses", "")).startswith("actions/checkout@")
    )
    return _mapping(checkout.get("with") or {}).get("fetch-depth")


@pytest.mark.parametrize("workflow", [DEEP_GATE_WORKFLOW, VALIDATION_WORKFLOW])
def test_whichever_job_runs_the_slow_lane_fetches_full_history(workflow: Path) -> None:
    """The slow retained-theorem review reads exact historical Git objects.

    Found by what the job selects rather than by its name. This test used to open
    `deferred-steps` directly, and the lane it guards is the next candidate for a runner
    of its own: it gained xdist with `D-484`, and a split would be built the way the
    `screen` job was, by copying the shallow solo job beside it. Repointing a name-keyed
    test at the new job is the natural accommodation, and `fetch-depth: 0` is exactly what
    that copy would have lost. Keyed to the selection, the test follows the lane to
    whichever job runs it and fails on the shallow clone instead.
    """
    carriers = {
        job_name: steps
        for job_name, (steps, command) in _gate_jobs(workflow).items()
        if "slow behavioral tests" in _selected_steps(command)
    }
    assert len(carriers) == validate.SLOW_SHARDS, (
        f"the slow lane runs in {sorted(carriers) or 'no job'}, "
        f"expected {validate.SLOW_SHARDS} shards"
    )
    for job_name, steps in carriers.items():
        assert _checkout_depth(steps) == 0, (
            f"{job_name} runs the slow retained-theorem review, which reads exact historical "
            "Git objects, and must check out with fetch-depth: 0"
        )


def test_the_other_deep_gate_jobs_need_no_history_and_the_screen_is_one_of_them() -> None:
    """Shallow is enough for a job whose selection reads no Git object.

    The rule is the one `test_ci_jobs_fetch_provenance_history_and_key_the_uv_cache_from_
    the_lock` applies to the post-merge jobs: a job that runs the whole gate reaches the
    provenance step and needs full history, and a job restricted with `--only` needs none
    as long as it selects no provenance surface. This workflow has one more reader of
    history, the slow lane, which the test above follows to its job; every other deep-gate
    job is held to the rule here.

    `screen` is named because it is the job `D-484` split out and the one nothing had
    asserted a checkout depth for. The screen reads `packing/atlas/known-best/*` and
    `packing/witnesses/*` from the working tree and no Git object, so its shallow checkout
    is correct today and `fetch-depth: 0` is not required of it. That is what is asserted:
    the job is an `--only` job and its selection touches no provenance, which is the whole
    of what makes shallow enough -- written in the form that says the same of the next
    solo job.
    """
    provenance = {step.name for step in validate.STEPS if step.name.startswith("provenance")}
    assert provenance, "the provenance step has moved; this rule no longer knows its name"

    jobs = _gate_jobs(DEEP_GATE_WORKFLOW)
    selections = {job_name: _selected_steps(command) for job_name, (_, command) in jobs.items()}

    assert "screen" in jobs
    assert "--only" in shlex.split(jobs["screen"][1])
    assert selections["screen"] == {"single-square translation escape screen"}

    for job_name, (steps, command) in jobs.items():
        if "slow behavioral tests" in selections[job_name]:
            continue  # held to full history by the test above, for its own reason
        if "--only" not in shlex.split(command):
            assert _checkout_depth(steps) == 0, f"{job_name} runs a tier and needs full history"
        else:
            assert not selections[job_name] & provenance, (
                f"{job_name} is shallow but selects the provenance surface"
            )


def test_ci_jobs_fetch_provenance_history_and_key_the_uv_cache_from_the_lock() -> None:
    document: object = yaml.safe_load(VALIDATION_WORKFLOW.read_text(encoding="utf-8"))
    jobs = _mapping(_mapping(document)["jobs"])

    assert PYTHON_VERSION.read_text(encoding="utf-8").strip() == "3.14.7"

    for job_name in (
        "validate",
        "integration-suites",
        "suite-a",
        "suite-b",
        "suite-c",
        "suite-d",
        "deferred-threshold-1440",
        "deferred-atlas-grid",
        "deferred-controls-finer",
        "deferred-threshold-720-rigidity",
        "slow-lane-1",
        "slow-lane-2",
        "exhaustive-1",
        "exhaustive-2",
        "exhaustive-3",
        "screen",
        "regularized-views",
        "macos-portability",
    ):
        raw_steps = _mapping(jobs[job_name])["steps"]
        assert isinstance(raw_steps, list)
        steps = [_mapping(step) for step in raw_steps]

        checkout = next(
            step for step in steps if str(step.get("uses", "")).startswith("actions/checkout@")
        )
        depth = _mapping(checkout.get("with") or {}).get("fetch-depth")
        commands = [str(step["run"]) for step in steps if isinstance(step.get("run"), str)]
        # Full history is needed by exactly one thing: the provenance step, which
        # verifies historical engine commits rather than only HEAD. A job that runs the
        # whole gate reaches it; a job restricted with `--only` does not. Tying the
        # requirement to the reason rather than to the job name lets a narrow job clone
        # shallow, and still fails if a full-gate job is made shallow.
        runs_whole_gate = any(
            "packing-validate" in command and "--only" not in command for command in commands
        )
        if runs_whole_gate:
            assert depth == 0, f"{job_name} runs the whole gate and needs full history"
        else:
            assert not any("provenance" in command for command in commands), (
                f"{job_name} is shallow but names the provenance surface"
            )

        setup_uv = next(
            step
            for step in steps
            if str(step.get("uses", "")).startswith("astral-sh/setup-uv@")
        )
        setup_options = _mapping(setup_uv["with"])
        assert setup_options["python-version"] == "3.14.7"
        assert setup_options["working-directory"] == "packing"
        assert setup_options["cache-dependency-glob"] == "uv.lock"

        environment_commands = [
            str(step["run"])
            for step in steps
            if isinstance(step.get("run"), str)
            and str(step["run"]).startswith(("uv sync", "uv run"))
        ]
        assert environment_commands
        assert all("--all-extras" in command for command in environment_commands)

    triggers = _mapping(_mapping(document)["on"])
    assert "workflow_dispatch" in triggers
    assert "schedule" in triggers
    assert triggers["pull_request"] == {}

    validate_steps = _mapping(jobs["validate"])["steps"]
    assert isinstance(validate_steps, list)
    # The pull-request surface is ten concurrent jobs after the workbench package took
    # its frontend contracts out of the checks queue, the type floor took a runner of its
    # own and the suite became four shards: `--checks` here, `--frontend` in the `frontend`
    # job, `--typecheck` in the `typecheck` job, `--geometry` in the `geometry` job,
    # `--suite-a`, `--suite-b`, `--suite-c`, and `--suite-d` in their shard jobs, and
    # `--sweeps` in the `sweeps` job, and `--measure-verifier` in its own job, so a pull
    # request waits for the longest of them rather
    # than their sum. That they partition
    # `--fast` is proved against the CLI's own selector by
    # `test_the_pull_request_jobs_partition_the_surface`; what is pinned here is only that
    # the commands in the file are the ones that test resolves.
    #
    # The `--jobs` and `--inner-jobs` figures are part of the pin because they are not
    # decoration, and every one of them is a measurement someone took:
    #
    # * `--jobs 3` here and in `geometry` is three units on four cpus and one cpu of
    #   headroom. `--jobs 4` was tried on run 34016999060 and refused -- saturating the
    #   runner inflated every step by thirty to eighty per cent, so four workers over 790
    #   worker-seconds finished no sooner than three over 470;
    # * `--jobs 1` in each suite-shard job hands the behavioural lane four xdist workers
    #   instead of two -- `_pytest_workers` sizes itself to `cpus - jobs + 1`, so a
    #   larger number there is a quieter, slower job;
    # * `--inner-jobs 2` sets the escape screen's PACK_JOBS cap. The chunk census and
    #   prospective atlas remain serial unless explicitly given their own --jobs.
    required_step = next(
        _mapping(step)
        for step in validate_steps
        if _mapping(step).get("name") == "Run the required pull-request checks"
    )
    assert required_step["if"] == "github.event_name == 'pull_request'"
    assert " ".join(str(required_step["run"]).split()) == (
        "uv run --frozen --all-extras --group dev packing-validate --checks "
        "--jobs 3 --inner-jobs 1"
    )
    frontend_job = _mapping(jobs["frontend"])
    assert frontend_job["if"] == "github.event_name == 'pull_request'"
    frontend_steps = frontend_job["steps"]
    assert isinstance(frontend_steps, list)
    frontend_step = next(
        _mapping(step)
        for step in frontend_steps
        if _mapping(step).get("name") == "Run the frontend source and built-page contracts"
    )
    assert " ".join(str(frontend_step["run"]).split()) == (
        "uv run --frozen --all-extras --group dev packing-validate --frontend "
        "--jobs 2 --inner-jobs 1"
    )
    install = next(
        _mapping(step)
        for step in frontend_steps
        if _mapping(step).get("name")
        == "Install the npm toolchain and the pinned Chromium shell"
    )
    assert " ".join(str(install["run"]).split()) == (
        "uv run --frozen --all-extras --group dev python -m devtools.browser_setup "
        '--npm --artifacts "$PACKING_VALIDATION_ARTIFACT_DIR"'
    )
    frontend_names = [_mapping(step).get("name") for step in frontend_steps]
    assert frontend_names.index(install["name"]) < frontend_names.index(frontend_step["name"])
    typecheck_job = _mapping(jobs["typecheck"])
    assert typecheck_job["if"] == "github.event_name == 'pull_request'"
    typecheck_steps = typecheck_job["steps"]
    assert isinstance(typecheck_steps, list)
    typecheck_step = next(
        _mapping(step)
        for step in typecheck_steps
        if _mapping(step).get("name") == "Run the required pull-request type floor"
    )
    assert " ".join(str(typecheck_step["run"]).split()) == (
        "uv run --frozen --all-extras --group dev packing-validate --typecheck "
        "--jobs 1 --inner-jobs 1"
    )
    measure_job = _mapping(jobs["measure-verifier"])
    assert measure_job["if"] == "github.event_name == 'pull_request'"
    measure_steps = measure_job["steps"]
    assert isinstance(measure_steps, list)
    measure_step = next(
        _mapping(step)
        for step in measure_steps
        if _mapping(step).get("name") == "Run the required pull-request measure verifier tier"
    )
    assert " ".join(str(measure_step["run"]).split()) == (
        "uv run --frozen --all-extras --group dev packing-validate --measure-verifier "
        "--jobs 1 --inner-jobs 1"
    )
    geometry_job = _mapping(jobs["geometry"])
    assert geometry_job["if"] == "github.event_name == 'pull_request'"
    geometry_steps = geometry_job["steps"]
    assert isinstance(geometry_steps, list)
    geometry_step = next(
        _mapping(step)
        for step in geometry_steps
        if _mapping(step).get("name") == "Run the required pull-request geometry checks"
    )
    assert " ".join(str(geometry_step["run"]).split()) == (
        "uv run --frozen --all-extras --group dev packing-validate --geometry "
        "--jobs 3 --inner-jobs 1"
    )
    # Shallow, like `sweeps` and unlike `validate` and the suite shards. The step that
    # needs full history is `provenance`, and it is in the `validate` half; a job that
    # cloned deep for no reason would pay for it on every pull request.
    geometry_checkout = next(
        _mapping(step)
        for step in geometry_steps
        if str(_mapping(step).get("uses", "")).startswith("actions/checkout@")
    )
    assert "fetch-depth" not in _mapping(geometry_checkout["with"])
    for suffix in ("a", "b", "c", "d"):
        suite_job = _mapping(jobs[f"suite-{suffix}"])
        assert suite_job["if"] == "github.event_name == 'pull_request'"
        suite_steps = suite_job["steps"]
        assert isinstance(suite_steps, list)
        suite_step = next(
            _mapping(step)
            for step in suite_steps
            if _mapping(step).get("name")
            == f"Run required pull-request behavioral shard {suffix.upper()}"
        )
        assert " ".join(str(suite_step["run"]).split()) == (
            "uv run --frozen --all-extras --group dev "
            f"packing-validate --suite-{suffix} --jobs 1 --inner-jobs 1"
        )
        suite_checkout = next(
            _mapping(step)
            for step in suite_steps
            if str(_mapping(step).get("uses", "")).startswith("actions/checkout@")
        )
        assert _mapping(suite_checkout["with"])["fetch-depth"] == 0
        # Neither partial form. Both were run against the whole lane, and the suite-a
        # checkout comment has the counts: a blobless clone makes 66 tests fetch history
        # over the network, and a sparse checkout without `packing/resources/*/` and
        # `packing/campaign/*/` fails 426 tests and quietly skips three more.
        assert "filter" not in _mapping(suite_checkout["with"])
        assert "sparse-checkout" not in _mapping(suite_checkout["with"])
        assert not any(
            "setup-node" in str(_mapping(step).get("uses", "")) for step in suite_steps
        )
        assert not any("npm ci" in str(_mapping(step).get("run", "")) for step in suite_steps)
    sweep_steps = _mapping(jobs["sweeps"])["steps"]
    assert isinstance(sweep_steps, list)
    sweep_step = next(
        _mapping(step)
        for step in sweep_steps
        if _mapping(step).get("name") == "Run the required pull-request record sweeps"
    )
    assert " ".join(str(sweep_step["run"]).split()) == (
        "uv run --frozen --all-extras --group dev packing-validate --sweeps "
        "--jobs 4 --inner-jobs 2"
    )
    sweep_checkout = next(
        _mapping(step)
        for step in sweep_steps
        if str(_mapping(step).get("uses", "")).startswith("actions/checkout@")
    )
    sweep_checkout_options = _mapping(sweep_checkout["with"])
    assert sweep_checkout_options["filter"] == "blob:none"
    assert sweep_checkout_options["sparse-checkout-cone-mode"] is False
    assert sweep_checkout_options["persist-credentials"] is False
    sparse = set(str(sweep_checkout_options["sparse-checkout"]).splitlines())
    assert {
        "!/packing/campaign/*/",
        "!/packing/resources/",
        # The citation data is derived from the bibliography and checked in this tier, so
        # the slice must carry it: without it `build_bound_citations --check` fails on a
        # missing file rather than on a disagreement, which is how it failed in CI on
        # 2026-09-22 while passing everywhere a whole checkout runs it.
        "/packing/resources/bibliography.yaml",
        "/packing/resources/bibliography.schema.yaml",
        "/packing/resources/web/kingbird-squares-in-squares.html",
        "/packing/resources/web/known-best-packings/",
        "/packing/resources/web/prospective-packings/",
        "/packing/resources/web/unitsquare-release1-2026/",
        # The atlas draws the certified parallel packings of T-056 and T-057 from their
        # packets' derived facts, and `known-best atlas records and sample` reads each
        # packet's `acquisition/sources.json` to plan them, so both packets ride in the
        # slice; without them the step fails on a missing file, as it did on
        # jlevy/squares#248's first run.
        "/packing/resources/web/franciscouzo-square-packing-2026-09-27/",
        "/packing/resources/web/de-winter-square-packing-211-2026-09-16/",
        # The three refinement houses require private full source facts and metadata,
        # even in the atlas sweep's sparse checkout.
        "/packing/resources/web/rehwaldt-couzo-refinements-2026-10-07/",
        "/packing/resources/web/rehwaldt-n68-refinement-2026-10-07/",
        "/packing/resources/web/geiserx-exact-1037-2026-11-22/",
        "/packing/resources/papers/kingbird-square-29-provenance.svg",
        # X-049's two censuses compare against JSON retained beside the exploration, and
        # the campaign history is otherwise outside the slice; without this directory the
        # family census reports its output missing, as it did on jlevy/squares#305.
        "/packing/campaign/explorations/",
        "!/packing/campaign/explorations/*",
        "/packing/campaign/explorations/X049-families-data/",
        "/packages/workbench/",
        "/vendor/kpress/",
    } <= sparse
    # Rigidity provenance is validated even when the selected pose is not rigid.
    # Keep every cited source/date file, without copying the whole campaign/archive.
    audit = safe_load(rigidity_status.SOURCES.read_text())["audit"]
    assessments = [
        *audit["evidence_dates"].values(),
        *audit["source_assertions"],
        *audit["alternatives"],
    ]
    required_references = {
        "/" + reference.split("#", 1)[0]
        for source in assessments
        for field in ("reference", "date_reference")
        if (reference := source[field]) is not None
        and reference.startswith(("packing/campaign/", "packing/resources/"))
    }
    assert required_references <= sparse
    # Every upper-bound packet the atlas can plan from rides in the slice, read from the
    # packet registry rather than listed here, so a new packet cannot pass a whole
    # checkout and fail the slice, as franciscouzo-square-packing-2026-10-03 did on
    # jlevy/squares#353's first run.
    assert {
        f"/packing/resources/web/{source.directory}/" for source in upper_bound_packets.SOURCES
    } <= sparse
    # The atlas draws the 48 counts of T-098 from the exact-optima packet's register
    # comparison, so that packet rides in the slice, named by the module that reads it; it
    # was missing on jlevy/squares#369's run 37403920231.
    assert f"/packing/resources/web/{evand_exact_certificates.PACKET.name}/" in sparse
    # The three T-119 atlas sources require their complete retained fact and receipt.
    assert f"/packing/resources/web/{evand_arrangement_reports.PACKET.name}/" in sparse
    from devtools import gupta_refinement_reports  # noqa: PLC0415

    assert f"/packing/resources/web/{gupta_refinement_reports.PACKET.name}/" in sparse
    # SQUISH's exact rational facts are a separate packet from the ordinary packet
    # registry; omitting it makes the atlas refuse all eleven newly reported cases.
    assert f"/packing/resources/web/{squish_upper_bound_packets.PACKET.name}/" in sparse
    assert f"/packing/resources/web/{squish_followup_packets.PACKET.name}/" in sparse
    assert f"/packing/resources/web/{squish_second_update_packets.PACKET.name}/" in sparse
    # `known-best atlas records and sample` rebuilds every house adopted on 11 October
    # 2026 from its packet's private inputs (`upper_bound_houses.check_houses`), so each
    # adopted source's packet rides in the slice, read from that module's own table; the
    # slice without them failed on a missing acquisition report on jlevy/squares#518's
    # first run (38196351783).
    from devtools import upper_bound_houses  # noqa: PLC0415

    # The issue-1062 reader needs its original acquisition manifest beside the
    # compressed fact and native jobs, just as the earlier adopted packets do.
    assert {
        f"/{source.packet.relative_to(upper_bound_houses.REPO).as_posix()}/"
        for source in upper_bound_houses.sources().values()
    } <= sparse
    full_step = next(
        _mapping(step)
        for step in validate_steps
        if _mapping(step).get("name") == "Run the complete integration surface"
    )
    assert full_step["if"] == "github.event_name != 'pull_request'"
    # The complete integration runner omits every Step assigned to a native sibling.
    # The CLI/workflow partition contract also checks exact coverage and disjointness.
    command = shlex.split(str(full_step["run"]))
    assert command[: command.index("packing-validate") + 1] == [
        "uv",
        "run",
        "--frozen",
        "--all-extras",
        "--group",
        "dev",
        "packing-validate",
    ]
    assert command[command.index("packing-validate") + 1 :] == [
        flag
        for name in (
            "exhaustive exact behavioral tests",
            "fast behavioral tests, shard A",
            "fast behavioral tests, shard B",
            "fast behavioral tests, shard C",
            "fast behavioral tests, shard D",
            "slow behavioral tests",
            "single-square translation escape screen",
            "threshold dilation-limit record, 1440 steps",
            "known-best atlas rebuild",
            "finer-net dilation-limit record, 720 steps",
            "exact rational grid replay",
            "regularized atlas views re-derive exactly",
            "negative controls",
            "finer-net dilation-limit record, 1440 steps",
            "threshold dilation-limit record, 720 steps",
            "n=40 rigidity bracket still reproduces",
            "measure verifier full controls (sqverify-fast)",
        )
        for flag in ("--skip", name)
    ] + ["--jobs", "1", "--inner-jobs", "2"]

    # The slow behavioural lane is partitioned by whole test files across two isolated
    # runners, each retaining two inner workers for corpus-scaled tests (`think-5kuw`).
    for index in (1, 2):
        slow_job = _mapping(jobs[f"slow-lane-{index}"])
        assert slow_job["if"] == "github.event_name != 'pull_request'"
        assert "continue-on-error" not in slow_job
        slow_steps = slow_job["steps"]
        assert isinstance(slow_steps, list)
        slow_commands = [
            " ".join(str(_mapping(step)["run"]).split())
            for step in slow_steps
            if isinstance(_mapping(step).get("run"), str)
            and "packing-validate" in str(_mapping(step)["run"])
        ]
        assert slow_commands == [
            (
                "uv run --frozen --all-extras --group dev packing-validate "
                '--only "slow behavioral tests" '
                f"--slow-shard {index}/2 --jobs 1 --inner-jobs 2"
            )
        ]

    # The exhaustive exact tier is partitioned by whole test files across three
    # isolated runners. Each remains one logical validation Step.
    for index in (1, 2, 3):
        exhaustive_job = _mapping(jobs[f"exhaustive-{index}"])
        assert exhaustive_job["if"] == "github.event_name != 'pull_request'"
        assert "continue-on-error" not in exhaustive_job
        exhaustive_steps = exhaustive_job["steps"]
        assert isinstance(exhaustive_steps, list)
        exhaustive_commands = [
            " ".join(str(_mapping(step)["run"]).split())
            for step in exhaustive_steps
            if isinstance(_mapping(step).get("run"), str)
            and "packing-validate" in str(_mapping(step)["run"])
        ]
        assert exhaustive_commands == [
            (
                "uv run --frozen --all-extras --group dev packing-validate "
                '--only "exhaustive exact behavioral tests" '
                f"--exhaustive-shard {index}/3 --jobs 1 --inner-jobs 4"
            )
        ]

    # The translation escape screen, split onto its own runner by `D-484`. The reason is
    # not the exhaustive tier's: the screen reports a single verdict either way, and what
    # it gains alone is workers. `--inner-jobs 4` is the whole point of the job -- it is
    # what `PACK_JOBS` hands the screen's process pool, and beside the rest of the gate at
    # `--inner-jobs 2` the same step was killed at the shared 900s cap.
    screen_job = _mapping(jobs["screen"])
    assert screen_job["if"] == "github.event_name != 'pull_request'"
    assert "continue-on-error" not in screen_job
    screen_steps = screen_job["steps"]
    assert isinstance(screen_steps, list)
    screen_commands = [
        " ".join(str(_mapping(step)["run"]).split())
        for step in screen_steps
        if isinstance(_mapping(step).get("run"), str)
        and "packing-validate" in str(_mapping(step)["run"])
    ]
    assert screen_commands == [
        (
            "uv run --frozen --all-extras --group dev packing-validate --only "
            '"single-square translation escape screen" --jobs 1 --inner-jobs 4'
        )
    ]

    required_job = _mapping(jobs["packing-required"])
    # Every part of the pull-request surface, and this is the assertion that keeps them
    # mandatory. Splitting `--fast` across concurrent jobs buys wall time only if a pull
    # request still cannot merge without all of them, so a `needs` naming nine of the
    # ten would turn the tenth into an advisory check that nothing blocks on -- the
    # failure mode the split is otherwise a clean win against.
    assert required_job["needs"] == [
        "validate",
        "frontend",
        "typecheck",
        "geometry",
        "suite-a",
        "suite-b",
        "suite-c",
        "suite-d",
        "sweeps",
        "measure-verifier",
    ]
    # `!cancelled()`, not `always()`, and the difference is D-380. With `always()` a run
    # superseded by the next push -- routine, since the workflow sets
    # `cancel-in-progress: true` and OR-3 says to push and keep working -- reached this job
    # with `needs.validate.result == 'cancelled'` and reported the required check as a hard
    # failure. A genuine validate failure is not `cancelled()`, so the job still runs and
    # still fails; a cancelled run now reports nothing and the check stays pending, which
    # is the safe direction.
    assert required_job["if"] == ("!cancelled() && github.event_name == 'pull_request'")
    assert "continue-on-error" not in required_job
    required_job_steps = required_job["steps"]
    assert isinstance(required_job_steps, list)
    # One `test` per prerequisite, and all ten of them, because `needs` alone does not
    # make a job's failure fatal here: this job runs under `!cancelled()`, so it is reached
    # even when a prerequisite failed, and it is the shell that decides. A missing line
    # would leave that part of the surface green whatever it reported.
    required_command = " ".join(str(_mapping(required_job_steps[0])["run"]).split())
    assert required_command == (
        'test "$VALIDATE_RESULT" = "success" test "$FRONTEND_RESULT" = "success" '
        'test "$TYPECHECK_RESULT" = "success" '
        'test "$GEOMETRY_RESULT" = "success" test "$SUITE_A_RESULT" = "success" '
        'test "$SUITE_B_RESULT" = "success" '
        'test "$SUITE_C_RESULT" = "success" '
        'test "$SUITE_D_RESULT" = "success" '
        'test "$SWEEPS_RESULT" = "success" '
        'test "$MEASURE_VERIFIER_RESULT" = "success"'
    )
    required_env = _mapping(_mapping(required_job_steps[0])["env"])
    assert required_env == {
        "VALIDATE_RESULT": "${{ needs.validate.result }}",
        "FRONTEND_RESULT": "${{ needs.frontend.result }}",
        "TYPECHECK_RESULT": "${{ needs.typecheck.result }}",
        "GEOMETRY_RESULT": "${{ needs.geometry.result }}",
        "SUITE_A_RESULT": "${{ needs.suite-a.result }}",
        "SUITE_B_RESULT": "${{ needs.suite-b.result }}",
        "SUITE_C_RESULT": "${{ needs.suite-c.result }}",
        "SUITE_D_RESULT": "${{ needs.suite-d.result }}",
        "SWEEPS_RESULT": "${{ needs.sweeps.result }}",
        "MEASURE_VERIFIER_RESULT": "${{ needs.measure-verifier.result }}",
    }
    wall_step = next(
        _mapping(step)
        for step in required_job_steps
        if _mapping(step).get("name") == "Hold the pull request's wall to its budget"
    )
    assert wall_step["if"] == "always() && github.event_name == 'pull_request'"
    assert _mapping(wall_step["env"])["EXPECTED_PREREQUISITES"] == "${{ toJSON(needs) }}"
    wall_checkout = next(
        _mapping(step)
        for step in required_job_steps
        if _mapping(step).get("name") == "Check out the wall budget and its register"
    )
    assert _mapping(wall_checkout["with"])["filter"] == "blob:none"

    # The macOS job is a second-architecture smoke check, not a second full gate.
    # It used to run the whole surface, which reached the composite-PDF step, whose
    # `cairosvg` needs a `libcairo` the runner does not have -- so it failed on every
    # push to main regardless of content. These assertions pin the narrow shape so it
    # cannot quietly grow back into a duplicate of `validate`.
    mac_job = _mapping(jobs["macos-portability"])
    raw_mac_steps = mac_job["steps"]
    assert isinstance(raw_mac_steps, list)
    mac_steps = [_mapping(step) for step in raw_mac_steps]
    # It runs on every pull request into `main` and on every other event, and skips only
    # a stacked pull request, whose base is another branch and whose tree the stack's pull
    # request into `main` checks again (129 macOS jobs on the stacked branches on
    # 2026-10-05). The pull request into `main` must keep it: skipping pull requests is
    # why the libcairo breakage was only ever visible after a merge.
    mac_condition = "github.event_name != 'pull_request' || github.base_ref == 'main'"
    assert mac_job["if"] == mac_condition, (
        "the macOS check is cheap enough to run on pull requests into main; skipping them "
        "is why the libcairo breakage was only ever visible after a merge"
    )
    # Nothing waits on it, `packing-required` included, so a skip changes no verdict.
    dependents = [
        name
        for name, job in jobs.items()
        if "macos-portability" in str(_mapping(job).get("needs", ""))
    ]
    assert not dependents, f"a skipped macOS check must hold up nothing: {dependents}"
    assert "continue-on-error" not in mac_job
    assert all("continue-on-error" not in step for step in mac_steps)

    mac_commands = [str(step["run"]) for step in mac_steps if isinstance(step.get("run"), str)]
    gate_commands = [command for command in mac_commands if "packing-validate" in command]
    assert gate_commands, "the macOS job runs no validation at all"
    assert all("--only" in command for command in gate_commands), (
        "every macOS gate command must be restricted with --only; an unrestricted run "
        "reaches the composite-PDF step and its missing libcairo"
    )
    assert not any("--deep" in command for command in gate_commands), (
        "a deep rebuild is not a platform question and belongs on Linux"
    )

    # The surfaces a second architecture could actually disagree about.
    selected = " ".join(gate_commands)
    for surface in (
        "exact verification",
        "verifier perturbation limits",
        "small-n exact models",
        "golden basin maps",
    ):
        assert f'"{surface}"' in selected, f"macOS no longer checks {surface}"

    assert any("import sqpack" in command for command in mac_commands), (
        "the macOS job must prove the package imports on the second architecture"
    )
    assert all(
        "check_known_macos_golden_drift" not in str(step.get("run", "")) for step in mac_steps
    )


def test_exhaustive_exact_marker_is_declared_only_by_measured_slow_nodes() -> None:
    expected = {
        # Full 181-direction exact decisions. Until 2026-09-04 these ran to a quarter
        # of an hour each on the Fraction sweep and together exceeded the CI budget
        # for the fast tier. Agenda 020's integer sweep brought the retained
        # certificates to 14-39 s apiece on four cores (n = 17 in 21.8 s, n = 20 in
        # 38.7 s), which is still above the bar this registry has always applied --
        # Massaccesi's 168-atom fixture at about 25 s -- and together they are still
        # two to four minutes on a two-core runner whose whole fast tier has a
        # 1800 s budget. Re-pricing them into the fast tier is BC-195's call, with
        # the measurement now in hand. Every one has a fast counterpart in the same
        # file that pins what its record claims, or decides it on a coarse net.
        # The witness walk: all 181 directions of all four retained certificates on the
        # integer route, serially, checking the reported centre is admissible (D-449).
        # 282 s on four cores on 2026-09-05, with the push tier running beside it.
        "test_fractional_sweep_integer.py": {
            "test_every_reported_witness_is_admissible_on_every_retained_certificate",
        },
        "test_fractional_certificate.py": {
            "test_the_full_retained_certificate_is_accepted",
            "test_the_retained_n12_certificate_is_accepted",
            "test_the_n11_calibration_rung_verifies_on_the_full_net",
            "test_the_n11_certificate_is_accepted",
            "test_the_n17_certificate_is_accepted",
            "test_the_n20_certificate_is_accepted",
            # T-034's 1228-atom n = 21 rung: 41 s at PACK_JOBS=2 on 2026-09-23, on a
            # machine shared with a ten-worker computation.
            "test_the_n21_certificate_is_accepted",
        },
        # The interval route over the doubled net, 361 directions and one to six
        # million boxes each; untouched by the integer sweep, and still minutes each.
        # The sub-net acceptance tests beside them stay fast.
        "test_fractional_interval.py": {
            "test_the_393_100_certificate_is_accepted_on_the_full_doubled_net",
            "test_the_live_n12_certificate_is_accepted_on_the_full_doubled_net",
            "test_the_retained_n11_certificate_is_accepted_on_the_full_doubled_net",
            "test_the_retained_n17_certificate_is_accepted_on_the_full_doubled_net",
            "test_the_retained_n18_certificate_is_accepted_on_the_full_doubled_net",
            "test_the_retained_n20_certificate_is_accepted_on_the_full_doubled_net",
            # T-034's n = 21 rung, 363 directions: 147 s at PACK_JOBS=1 on 2026-09-23.
            "test_the_retained_n21_certificate_is_accepted_on_the_full_doubled_net",
            "test_massaccesi_n17_reproduces_the_published_bound_on_the_full_doubled_net",
        },
        # The retention gate's own positive control: both routes on a retained rung,
        # which is the exact sweep's cost plus the interval route's. Its refusals run
        # in the fast tier beside it, since a refusal is decided before either sweep.
        # The quick-mode control runs the real interval route on the 19/5 rung: 10.6 s on
        # four cores on 2026-09-05, measured when PR 80's gate tests were ported and it
        # was the one unmarked test that cost the fast tier anything. Its stubbed twin
        # holds the same contract in the fast tier.
        "test_decide_certificate.py": {
            "test_a_retained_rung_passes_both_routes_and_they_agree",
            "test_quick_mode_says_it_cannot_retain",
        },
        # The standalone third-party package deciding its own shipped 19/5 certificate
        # through its own verifier: 425 atoms, 181 directions and 90,546,593 cells in one
        # pure-Python process, with no numpy, no parallelism and two direct-summation
        # audits per direction, because the package's whole point is that it imports
        # nothing. Measured 2026-09-05 at 22.7 s on an idle four-core box, CPython 3.14.
        # Everything else in that file -- the loader refusals, the two degenerate
        # domains, the declaration mismatch and the bounded negative control -- runs in
        # the fast tier beside it in 0.3 s.
        "test_n11_thirdparty_verify.py": {
            "test_the_package_decides_its_own_shipped_certificate",
        },
        # The standalone verifier's own full decision of the retained n = 11 bytes,
        # run as a subprocess. Measured 2026-09-05 at 49.4 s for the node, 47.5 s of it
        # the verifier itself: 181 directions over 567,130,649 reachable cells, in
        # pure-Fraction and integer arithmetic with no numpy and no parallelism to
        # reach for. That is the price of a decision that imports nothing from this
        # repository. Its refusals run in the fast tier beside it, since a refusal is
        # decided before the sweep.
        "test_minimal_verify.py": {
            "test_the_retained_bytes_are_verified_on_the_full_net",
        },
        "test_exact_jets.py": {
            "test_n5_wall_and_contact_gradients_match_authoritative_source_rows",
        },
        "test_minus_w_row_jets.py": {
            "test_owner_rows_match_complete_authoritative_inventory",
            "test_active_rows_expose_both_owner_alternatives",
            "test_sat_row_retains_exact_center_angle_cross_curvature",
        },
        "test_minus_w_row_inventory.py": {
            "test_shared_row_inventory_is_exact_isolated_and_builds_once_per_stratum",
        },
        "test_minus_w_scale.py": {
            "test_positive_w_control_has_exact_three_by_five_inventory",
        },
        "test_minus_w_owner4.py": {
            "test_positive_w_owner4_control_exhausts_three_strata_and_rejects_zero_w",
        },
        "test_minus_w_sheet.py": {
            "test_positive_sheet_path_checks_all_seventeen_rows_for_both_owners",
            "test_bad_center_correction_is_rejected_by_same_row_evaluator",
        },
        "test_minus_w_stress.py": {
            "test_w_curvature_is_even_nonzero_and_quadratically_scaled",
            "test_real_production_weight_perturbation_breaks_cancellation",
            "test_uniform_weight_rescaling_fails_exact_normalization",
        },
        # The unpinned standard-library verifier, verify_claim.py, all in Fraction
        # arithmetic: the 19/5 rung on its full 181-direction net (36 s, measured
        # 2026-09-04) and the ten rows of thirdparty/falsify.py's table, each a full
        # decision, about six minutes together. The fast tier decides the rung's tight
        # direction and a two-atom instance of the theorem beside them.
        # The two perturbations the claim document states for the 19/5 rung, replayed on
        # the full net through the embedded verifier: the orbit lightening that fails
        # Condition 5 alone and the central-atom lightening that only the declarations
        # line refuses. Measured 2026-09-05 at 37.2 s and 38.7 s on the same box, each a
        # full 181-direction sweep like the acceptance test above them.
        "test_verify_claim.py": {
            "test_the_19_5_rung_is_accepted_on_the_full_net",
            "test_every_falsification_is_refused_on_the_expected_condition",
            "test_the_stated_orbit_lightening_fails_condition_5_alone",
            "test_the_stated_benign_lightening_keeps_every_condition",
        },
        # The threshold claim documents' shared standard-library verifier on the full
        # retained nets. Its lazy range-add/range-min slab tree was measured at 0.16 s
        # for one T-025 direction on 2026-09-10; the documents require 181 and 1,441
        # directions respectively. The repository's parallel exact T-026 sweep already
        # costs 782 s. Both full one-file decisions therefore belong at the exhaustive
        # research checkpoint; small mixed, undercoverage, tree, drift, and algebraic
        # controls stay in the fast tier beside them.
        "test_verify_threshold_claim.py": {
            "test_retained_threshold_claims_pass_the_standalone_full_sweep",
        },
        # Measured 2026-08-30: about three minutes. It re-derives n = 40's whole
        # assessment, whose intersecting-assessor section runs 240 linear programs over
        # 400 rows and re-decides every proposal in the field.
        "test_n40_rigidity.py": {
            "test_the_record_round_trips",
        },
        # The BC-199 isolation-radius record recomputed leaf by leaf from its declared box
        # and threshold: 470.96 s of exact arithmetic for the retained receipt on
        # 2026-10-02, on one core. It ran in the slow lane for one dispatched checkpoint
        # (run 37075005561), where a single eight-minute node is a third of the lane's
        # 1800 s budget; the fast tests beside it pin the comparison, the perturbation
        # controls and the retained receipt.
        "test_trump_isolation_radius.py": {
            "test_replay_of_the_retained_record_passes",
        },
    }
    declared: dict[str, set[str]] = {}
    marker = "pytest.mark.exhaustive_exact"
    for path in (PROJECT_ROOT / "tests").glob("test_*.py"):
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        marked: set[str] = set()
        for node in tree.body:
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and any(
                ast.unparse(decorator) == marker for decorator in node.decorator_list
            ):
                marked.add(node.name)
            if isinstance(
                node, (ast.Assign, ast.AnnAssign)
            ) and "exhaustive_exact" in ast.unparse(node):
                marked.add("<module-level assignment>")
        if marked:
            declared[path.name] = marked

    assert declared == expected


def test_the_slow_marker_is_declared_only_by_measured_nodes() -> None:
    """Which tests the pull-request surface defers, and what each one measured.

    The gate enforces `QUICK_TEST_WALL_BACKSTOP_SECONDS` using pytest's call-wall
    durations. This registry records the measurements supporting current slow markers;
    adding a marker must state its measured cost here. The slow lane separately checks
    its wall-time floor, so a marker that is no longer earned is reconsidered.

    CPU counters are diagnostic only: they can include earlier setup work and omit
    descendant CPU. They cannot establish an individual test's CPU cost.

    Measured on 2026-09-05 (`BC-214`), one contended local box, `pytest --durations=0`
    over the whole non-exhaustive suite: 2,080 tests and 1,038s of recorded phase time,
    of which 61 of these functions carry 890s -- 86 per cent of the suite in 2.9 per cent
    of it. The sixty-second, `test_each_new_size_verifies_exactly`, was added later the
    same day on its own CI measurement and is argued where it is marked.
    The marking threshold is 2s of `call` time, which is what leaves the quick lane
    inside the ceiling `devtools/gate-budgets.yaml` declares for the `fast` tier -- the
    figure is not repeated here, because the register is where it is read and a second
    copy is the thing that rots. The gate's own failure threshold is higher, so ordinary
    runner variance cannot turn a passing test into a red pull request.

    Four limits of the rule, recorded rather than smoothed over:

    * A marker on a function moves all of its cases, even when only one case was over.
      A case can carry its own instead, as `pytest.param(..., marks=pytest.mark.slow)`.
      The registry names the function either way, and its comment names the marked
      cases and what each measured. On 2026-09-05 the 66 functions were 96 collected
      tests.
    * `call` time only. A module-scoped fixture bills its whole cost to whichever test
      triggers it first -- `test_every_control_rejects` reports 13.1s of setup that
      belongs to `determination`, which three other tests in that file also use -- so
      marking that test moves the fixture's cost rather than removing it.
    * `test_the_n17_certificate_verifies_in_the_fast_tier_now` is 17.4s and is now
      deferred, so its name no longer describes where it runs. The name is left to its
      owner rather than changed here.
    * A *shared build* between a deferred test and a retained one is the second limit
      again, and it is worse, because the ceiling and the floor cannot both be satisfied.
      `BC-218` measured two: `test_seed_cross_fields_...` and
      `test_known_best_composite_png_...` each call a module-level cached builder that a
      test marked here used to trigger first, and each went from cheap to 93.86s and
      26.83s of `call` when its neighbour was deferred. Marking them does not fix it: run
      in the slow lane they cost 0.01s and 0.00s, because there the neighbour pays the
      build again first, and the floor then fails the deep surface and asks for the
      marker back. The same test is 93.86s in one lane and 0.01s in the other, and
      neither reading is wrong -- the cost belongs to a build, not to a test, so no
      per-test rule can place it.

      It is resolved rather than classified, and the resolution is what the limit is now
      a record of. Each of those tests asks what a *valid* artifact contains, not what a
      *freshly built* one contains, so each reads the committed file; the equality of
      committed and built stays asserted, once in the slow lane by the neighbour that
      already pays for the build and again in the full gate by the artifact's own
      `--check` step. Six tests moved that way -- one in
      `test_prospective_atlas_seed.py`, one in `test_contact_scaffold_atlas.py` (whose
      builder is not even memoized, so every caller re-enumerated) and four composite
      tests in `test_known_best_atlas.py`. Four of the six reported at or above the
      ceiling on the failing run, at 124.86s, 82.00s, 78.78s and 6.04s of `call`; the
      other two were under it only because a sibling in the same worker had already paid
      the build. None of the six is marked here, which is the point: a shared build is a
      signal to move the read, not a signal to move the test.
    """
    expected: dict[str, set[str]] = {
        # Full private snapshot/admission measured406.23s under IO contention;
        # complete confirmation/idempotence measured24.04s and16.06s per call.
        # The fast12s and child45s ceilings remain unchanged.
        "test_ryxu_house_links.py": {
            "test_actual_worker_keeps_full_scientific_inputs_and_refuses_producers",
            "test_confirmation_preserves_complete_scope_history_and_lower_lanes",
        },
        # Hosted run 37639254949, 2026-10-07: 82.51s uncached call. The fast
        # controls use the retained symbolic packet; this node rebuilds its identities.
        "test_check_n17_widened_positive_cone.py": {
            "test_exact_symbolic_root_joins_cubic_and_weighted_incidence",  # 82.51s
        },
        # Hosted run37910870148/job113762412367, 2026-10-09, post-merge on 533dd42c6:
        # the two complete exact two-case proofs, one generated and freshly checked in
        # process and one as two clean child processes; 7.41s and 7.89s of call on a
        # loaded four-cpu box. Each builds its own synthetic premise, so no shared build.
        # The fast tier keeps the seven custody and typed-row tampers and the clip,
        # union, intersection and ceiling controls.
        "test_check_n17_two_child_collective_propagation.py": {
            "test_generate_inherits_base_proof_and_freshly_reconstructs_new_geometry",  # 18.15s
            "test_two_clean_processes_match_new_finite_payload",  # 19.02s
        },
        # Hosted run37910870148/job113762412367, 2026-10-09: four nodes that each run two
        # complete exact one-round generations, in process or as two clean children,
        # 5.69s to 6.53s of call locally. The fresh-geometry tamper left its parametrized
        # custody test to be marked alone; its three custody cases, 3.2s to 3.3s locally,
        # stay on the pull-request surface with the regional mode and the unit controls.
        "test_check_n17_one_round_owned_domain_propagation.py": {
            "test_prior_proof_reconstructed_once_and_transitive_bytes_retained",  # 14.45s
            "test_fresh_payload_tamper_refuses",  # 14.59s as fresh_geometry
            "test_direct_regional_replays_complete_component_without_reconditioning",  # 16.19s
            "test_two_fresh_clean_processes_match_full_new_payload",  # 15.96s
        },
        # Hosted run36864534354/job110376645051,2026-10-01:31.66s call time.
        # Exact symbolic reconstruction/normalizations; eight fast controls stay in PR CI.
        "test_n17_endpoint_feasibility.py": {
            "test_symbolic_identities_and_displacements",  # 31.66s
        },
        # Focused target-free pytest on 2026-10-01: 28.33s uncached call.
        # This exercises the full symbolic feature proof.
        "test_n17_endpoint_features.py": {
            "test_symbolic_zero_options_and_displacement_refusal",  # 28.33s
        },
        # exp-248 run-002's ratio command end to end over B_W', measured 2026-10-05 on a
        # four-cpu box (PR 307's review, finding A2); the fast tier keeps the stubbed CLI
        # wiring test on the same box and every component the run composes.
        "test_n17_local_minimum.py": {
            "test_cli_ratio_on_the_widened_box_passes_end_to_end_as_exp248_run_002",  # 18.73s
        },
        # The fully substituted H-258 ring proof, measured 2026-10-02 (Session 167).
        "test_n17_core_stress.py": {
            "test_substituted_normalized_identity_completes_within_wall_bound",  # 7.10s
        },
        # The hull kernel's whole mask-0 replay beside the frozen checker's, two workers,
        # measured 2026-10-02 (Session 168, BC-418); the fast tests keep all 55 ownership
        # proofs, the transfer and a frozen-checked sample of points and rows.
        "test_hull_kernel_mask0.py": {
            "test_the_full_replay_reproduces_the_receipt_and_the_frozen_checker",  # 22.44s
        },
        # The hull kernel's case-2095 replay (seed, five steps, 160 rows) beside the frozen
        # checker's own, two workers, measured 2026-10-02 (Session 168, BC-418); the fast
        # tests keep a frozen-checked seed owner, row and compression, and the refusals.
        "test_hull_kernel_case2095.py": {
            "test_the_full_replay_reproduces_case_2095",  # 52.38s
        },
        # The n17 kernel verifier's W7 8-bin fixture rebuilt by the producer and compared
        # by digest, then replayed undoctored as the control for the partner-row test,
        # measured 2026-10-03 (Session 168, BC-418) on a quiet four-cpu box. The fast tier
        # keeps the doctored refusal itself, which reads the committed fixture; the build
        # had held the quick lane for 13.70s on the hosted runner (run 37087123885).
        "test_verify_n17_certificates.py": {
            "test_the_w7_fixture_is_what_the_producer_writes",  # 5.26s
        },
        # The streamed verifier's W7 8-bin fixture verified with bounded memos and with
        # none, so a replaced owned hull's dropped regions are exercised; measured
        # 2026-10-04 (Session 168, lane R8, think-2dpm) on a loaded four-cpu box. The fast
        # tier keeps the blind and wall pairs, the reader's differential and its refusals.
        "test_verify_n17_node_stream.py": {
            "test_the_w7_fixture_replaces_a_hull_and_its_receipt_needs_no_memo",  # 4.54s
        },
        # 18s of call time across 3.
        "test_audit_n54_source_formula.py": {
            "test_n54_source_formula_cli_agrees_under_optimization",  # 7.8s
            "test_changed_minimal_polynomial_is_refused",  # 7.4s
            "test_n54_source_formula_closes_in_one_quartic_field",  # 3.2s
        },
        # 74s of call time across 4, measured 2026-09-20 on a four-cpu box. Two are one
        # whole run of the Theorem 11 replay table each, and 14s of the 15s is the
        # unavoidability screen: 619 exact tilings of `[0, 5]^2`, one per configuration
        # the proof's row moves reach. The third classifies all 167,915 structure pairs
        # of the n=21 inventory, with the merge propagation on every non-forced one.
        # The fourth classifies the 12,100 pairs of the n=32 inventory at 50 digits,
        # which is what pins the counts exp-217's verdict is built on; it was added
        # when a review found nothing pinning them, and it is the whole tool, so no
        # shorter form of it exists. Not a shared build -- the two replays differ in
        # the finishing-line constant, so neither can pay for the other, the two
        # inventories are different configurations at different sides and share
        # nothing with them, and the file's six unmarked tests cost 1.6s between them.
        "test_bentz2016_tools.py": {
            "test_the_whole_n21_inventory_reports_both_sides_of_the_propagation",  # 30.6s
            "test_the_n32_inventory_reports_the_counts_exp217_scores_on",  # 21.7s
            "test_the_replay_fails_at_the_line_the_transcription_printed_before_d505",  # 11.0s
            "test_the_replay_table_holds_at_the_printed_constants",  # 10.9s
        },
        # 4s of call time across 2.
        "test_bentz46.py": {
            "test_certificate_refuses_a_displaced_point",  # 2.2s
            "test_certificate_builds_and_charges_every_point",  # 2.1s
        },
        # 23.91s of call time across 1, measured on 2026-10-12 on a four-cpu box at a load
        # of 8 to 11: the atlas builder draws n = 211's de Winter witness from its parent
        # facts and orients it, two 211-square multiprecision checks, to hold the fixture
        # the orientation tests read to that drawing (#518 B10).
        "test_atlas_orientation.py": {
            "test_the_de_winter_fixture_is_what_its_parent_facts_draw",  # 23.91s
        },
        # 41s of call time across 1, measured locally on 2026-09-23; the jet refusals run
        # inside it on the same exact branch-0 system rather than as a second slow test.
        "test_capture_radius.py": {
            "test_branch_zero_reproduces_bc199_and_the_lemma_caps_the_route",  # 41s
        },
        # 3s of call time across 1.
        "test_campaign_runner_trust_boundary.py": {
            "test_each_cell_gets_its_own_share_of_the_timebox",  # 3.0s
        },
        # 3s of call time across 1.
        "test_check_declared_bounds.py": {
            "test_n68_depth_bound_is_named_by_its_refusal_test",  # 3.4s
        },
        # 41s of call time across four nodes in three functions before the four #500 and #506
        # functions at the end. The #489 node measured 4.1s on 2026-10-10 at load 4.7 on
        # four cores, but 0.66s on hosted run 38503790618/job115656519709, below the 1s
        # floor, so its marker was removed. The #503/#504 n207 lineage node measured
        # 4.75s alone and 4.74s with the file's other slow nodes on 2026-10-12 on four
        # cores at load 5.5 to 7.1 (`-m slow --durations=0`), so it does not share a build.
        # The #505/#501 Barnett and Ostashev lineage node measured 49.61s and 57.11s
        # in that local run, but 0.80s on hosted run 38527537364, below the 1s floor,
        # so its marker was removed too. The two decide functions mark one or two
        # cases each with `pytest.param(..., marks=pytest.mark.slow)`, and their other
        # cases stay on the pull-request surface.
        #
        # The four #500 and #506 functions carry the marker themselves, so every case is
        # deferred. They were measured on 2026-10-12 on four cores at load 15 to 24 (a
        # shared box), each alone and again with the file's other slow nodes: the nine
        # #500 receipt-plan cases 296.4s alone (22.7s to 39.4s each) and 297.4s together;
        # the #500 pieces seen by eye and not by pose 292.9s and 224.2s; the eleven #506
        # receipt-plan cases 549.6s (33.4s to 63.2s each) and 237.1s; the #506 parents
        # moved 628.9s and 427.0s. The load moved between runs, so these do not say
        # whether two of them share a build; each is far above the marking threshold.
        # The deferred slow lane measured them on CI at 89cc71684 (deep gate run
        # 38276665178, `--jobs 1 --inner-jobs 2`): 56.7s, 56.1s, 58.3s and 96.6s, 267.8s
        # in all, and the whole lane 225 tests in 844.5s of its 1800s budget, so it
        # stays under its ceiling with every case where it is.
        #
        # The #528/#529 decide function marks its n232 and n264 cases, and the four #528,
        # #529 and #552 functions at the end carry the marker themselves. The #528/#529
        # arrangement measurement took 87.1s on 2026-10-12 in one `-m slow --durations=0`
        # run of the #500, #506, #528 and #529 nodes on four cores at load 14 to 20. The
        # three #552 nodes were measured on 2026-10-12 in one `-m slow
        # --durations=0` run on four cores at load 4 to 7: the import 6.74s, its regularized
        # drawing 3.07s and the arrangement measurement 35.75s.
        "test_check_half_angle_area.py": {
            "test_the_n207_certificate_is_two_placed_patches_of_the_n70_and_the_n153_is_not",
            # The #503 n207 case, 7.05s.
            "test_the_pingyou_imports_agree_with_their_receipts_plans_and_prints_to_every_digit",
            # The #505 n261 case, 18.26s, and the #501 n211 case, 11.40s.
            "test_the_505_and_501_imports_agree_with_their_receipts_plans_and_prints_to_every_digit",
            # The four #500 and #506 functions, every case.
            "test_the_500_imports_agree_with_their_receipt_plan_and_print_to_every_digit",
            "test_the_500_pieces_reappear_to_the_eye_and_not_by_pose",
            "test_the_506_imports_agree_with_their_receipt_plan_and_print_to_every_digit",
            "test_the_506_packings_are_their_named_parents_moved",
            # The #528 n232 case, 10.00s, and n264 case, 14.35s.
            "test_the_528_and_529_imports_agree_with_their_receipts_plans_and_prints_to_every_digit",
            # The #528, #529 and #552 functions, every case.
            "test_ostashevs_compositions_are_new_arrangements_and_calles_is_ryan_xus_design_moved",
            "test_the_552_import_agrees_with_its_plan_frozen_claim_and_print",
            "test_the_regularized_drawing_of_552_passes_the_third_route_at_the_same_clearances",
            "test_daniels_154_is_another_arrangement_than_squishs_and_nearer_couzos_155",
            # The 14 October reviews' measurements, 11.47s and 19.95s of call time on
            # 2026-10-15 on a shared four-core host.
            "test_the_pingyou_refinements_are_their_named_packings_moved_so_little",
            "test_593_restates_earlier_certificates_pose_for_pose_and_moves_couzos_237",
        },
        # 24s of call time across 1.
        "test_contact_assembly_labels.py": {
            "test_every_rich_d4_and_relabeling_image_has_one_label",  # 23.6s
        },
        # 9s of call time across 4.
        "test_contact_scaffold_atlas.py": {
            "test_contact_scaffold_atlas_supports_direct_stable_identity_lookup",  # 2.8s
            "test_contact_scaffold_atlas_and_house_overview_replay_byte_for_byte",  # 2.1s
            "test_contact_scaffold_show_is_read_only_and_explicitly_abstract",  # 2.1s
            "test_contact_scaffold_atlas_cross_field_mutations_fail",  # 2.1s
        },
        # 22s of call time across 1.
        "test_exact_construction_price.py": {
            "test_the_record_round_trips",  # 21.8s
        },
        # 7s of call time across 2.
        "test_fractional_certificate.py": {
            "test_containment_at_exactly_one_is_refused",  # 4.4s
            "test_the_retained_atoms_are_refused_in_a_container_they_cannot_cover",  # 2.5s
            "test_the_burns_control_is_accepted_at_a_least_mass_above_one",  # 7.0s
        },
        # 264s of call time across 1.
        "test_fractional_generate.py": {
            "test_the_float_oracle_scores_every_cell_the_exact_sweep_scores",  # 263.7s
        },
        # 5s of call time across 2.
        "test_fractional_interval.py": {
            "test_both_n12_certificates_certify_every_direction_of_the_sub_net",  # 3.1s
            "test_box_bounds_bracket_the_exact_mass_at_sampled_centres",  # 2.3s
            "test_the_burns_control_stalls_the_interval_route_only_at_direction_zero",  # 8.1s
        },
        # 36s of call time across 3.
        "test_fractional_sweep_integer.py": {
            "test_the_n17_certificate_verifies_in_the_fast_tier_now",  # 17.4s
            "test_the_parallel_direction_loop_matches_the_serial_one",  # 15.2s
            "test_every_reported_witness_is_an_admissible_centre_on_the_373_atom_rung",  # 3.1s
        },
        # 5s of call time across 2.
        "test_gobel_family.py": {
            "test_the_record_round_trips",  # 2.9s
            "test_the_new_sizes_are_built_here_and_not_merely_asserted",  # 2.6s
        },
        # 2s of call time across 1, at its slowest parametrization. Not a shared build:
        # `cases.gobel_family.packing.build` is not memoized, so this pays only for
        # itself -- 3,916 exact pair decisions at (4, 7), 5.09s on CI's two-core runner.
        "test_gobel_family_construction.py": {
            "test_each_new_size_verifies_exactly",  # 1.7s local, 5.09s on CI
        },
        # 6s of call time across 1.
        "test_green17.py": {
            "test_interval_audit_certifies_an_interior_side",  # 6.0s
        },
        # 21s of call time across 2, measured on 2026-10-06 (review findings 1 and 5 of
        # review-2026-10-06-karakus-proposition-5-1-machine-check.md). The quick lane keeps
        # the leaf-by-leaf replay and a sampled soundness check with its unsound control.
        "test_karakus_strip_measure.py": {
            "test_every_retained_leaf_respects_every_bound_and_rule",  # 17.4s
            "test_the_tool_replays_and_matches_its_receipt",  # 3.5s
        },
        # 27s of call time across 1. This test also carries the pin the four composite
        # tests in its file now stand on: it asserts the retained composite SVG is
        # byte-identical to the one `expected_outputs()` builds, which costs nothing here
        # because the build is already paid, and is what lets those four read the file.
        "test_known_best_atlas.py": {
            "test_known_best_composite_contains_every_case_and_square",  # 27.3s
            # The whole-corpus witness load behind the atlas coverage test: 7.11s of call
            # locally at n = 1..324, and its parent read 18.00s on the hosted runner (run
            # 34139067270) before the surface copy was cut to the atlas sample's stride.
            "test_every_known_best_witness_agrees_with_its_manifest_entry",
        },
        # 33s of call time across 1, measured 2026-09-20 on a four-cpu box: the T-031
        # retention gate replayed on the case certificate, both routes over its 680
        # atoms -- 1,743,736 interval boxes and the exact event-cell sweep of the
        # clipped row domain. Not a shared build -- the file's three other tests read
        # the frozen bytes and cost 0.01s between them, and the refusal without
        # `--corner-clip` never reaches either route, so it stays on the pull-request
        # surface -- so this pays only for itself. It is the control that makes the two
        # T-031 evidence atoms' `replay_status: passed` a measurement.
        "test_n11_corner_class_certificate.py": {
            "test_the_gate_decides_the_case_certificate_under_the_corner_clip",  # 33.4s
        },
        # 47s of call time across 1: the interval route over the whole doubled net of the
        # retained threshold certificate, 361 directions and 1,639,903 boxes at one
        # worker. Not a shared build -- the file's other seven tests sweep one direction
        # or decide a small fixture and cost 2.7s between them -- so this pays only for
        # itself, and the two-route gate it is half of is a command in the proof packet
        # rather than a test at all.
        # Full independent 2095 replay: 23.75s wall with three row workers in the
        # retained 2026-09-30 receipt; fast geometry/state mutations stay in PR CI.
        "test_n11_generic_fresh.py": {
            "test_complete_2095_receipt_has_every_step_and_no_pending_row",
        },
        # Full 2135 replay: 8.71s in the retained source-bound receipt. Its eight
        # fast admission and geometry controls remain in the required PR suite.
        "test_n11_generic_sequential.py": {
            "test_complete_2135_exclusion",
            # Both complete exact backends, 22.32s under the retained concurrent
            # research run; small differential/mutation controls remain fast.
            "test_reference_and_fast_complete_2135_results_match",
        },
        "test_n11_threshold_certificate.py": {
            "test_the_case_package_replays_the_retained_bytes_by_the_interval_route",  # 46.7s
        },
        # 16s of call time across 1 on 2026-10-03: the unchanged local isolation audit
        # rerun on the two-radius variant box, all 128 branches, matched field by field
        # against the retained receipt. Not a shared build -- the file's six other
        # tests build the variant in memory, check its pins and the radius comparison,
        # and cost under a second between them -- so this pays only for itself.
        "test_n11_optimality_local_two_radius.py": {
            "test_retained_result_matches_a_fresh_audit",  # 16.0s
        },
        # 9s of call time across 2: the two searches of the plateau reader that run over
        # the whole 88-core ceiling family -- the rank-one Chvatal-Gomory separation at
        # `t = 2` under its own 60s limit, and the complete two-of-three search over the
        # family's 1,541 distinct membership sets. The file's module-scoped `ceiling`
        # fixture is 1.04s and is not a shared build in the sense this registry warns
        # about: the two ceiling tests left in the quick lane (1.10s and 0.72s of call,
        # both under the 2s marking threshold) trigger it there anyway, so deferring
        # these two moves no cost onto a neighbour.
        "test_plateau_reader.py": {
            "test_ceiling_family_separation_is_at_least_the_two_of_three_cut",  # 6.35s
            "test_ceiling_family_two_of_three_is_exactly_five_quarters",  # 2.78s
        },
        # 2s of call time across 1, and it is the boundary case the band exists for.
        # 2.22s locally, 6.43s on CI -- slower cores and two lanes beside it -- so it sat
        # under the 5s ceiling everywhere it had been run and over it where it counted.
        # Marking is safe in both directions here: 2.22s clears the 1s floor, so the deep
        # surface will not hand the marker back the way it did for the shared builds.
        "test_n17_weighted_certificate_successor.py": {
            "test_real_ancestry_verifies_without_evaluating_a_direction",  # 6.4s on CI
        },
        # 52s of call time across 2, measured 2026-09-30 on a four-cpu box at load 11:
        # each loads, validates and indexes a 12,028-row certificate, and the first also
        # decides one row twice.
        "test_wang_li_n11.py": {
            "test_wrapper_decides_a_kleddamag_row_as_the_frozen_tool_does",  # 42.3s
            "test_native_premises_hold_for_the_new_parameters",  # 9.7s
        },
        # 101s of call time across 3.
        "test_minus_w_bridge.py": {
            "test_the_bridge_agrees",  # 80.4s
            "test_the_scale_constant_actually_measures_the_direction",  # 15.7s
            "test_a_doctored_direction_is_refused",  # 5.0s
        },
        # 6s of call time across 2.
        "test_motion_lab.py": {
            "test_motion_lab_is_environment_independent",  # 3.3s
            "test_rendered_lab_is_deterministic_retained_and_offline",  # 3.0s
        },
        # 6.10s on CI's three-worker pull-request surface, measured 2026-09-06.
        "test_motion_lab_interactive.py": {
            "test_service_serves_live_and_exact_profiles_with_scenario_refresh",
        },
        # 22s of call time across 6. The contact-model test measured 5.82s on CI's
        # three-worker pull-request surface on 2026-09-06.
        "test_n40_rigidity.py": {
            "test_the_contact_model_is_measured_not_assumed",
            "test_the_witness_is_a_motion_checked_from_the_pose",  # 4.2s
            "test_only_tight_rows_enter_the_obstruction",  # 3.8s
            "test_the_witness_turns_every_block_square_at_the_same_rate",  # 3.5s
            "test_the_retained_rays_are_rebuilt_from_the_pose_not_trusted",  # 2.1s
            "test_the_null_space_is_what_makes_the_candidate_exact",  # 2.1s
        },
        # 35s of call time across 7.
        "test_n54_source_contract.py": {
            "test_author_cli_is_stdout_only_and_identical_under_optimization",  # 10.9s
            "test_synthetic_fixture_evaluates_exactly_in_assignment_order",  # 6.7s
            "test_canonical_json_round_trip_and_float_refusal",  # 3.6s
            "test_n54_result_has_the_exact_frozen_profile_and_mutation_receipts",  # 3.5s
            "test_field_receipt_digest_drift_is_refused",  # 3.5s
            "test_exact_evaluation_refuses_an_algebraically_zero_denominator",  # 3.4s
            "test_audited_receipt_binds_exact_field_builtins_and_digest",  # 3.1s
        },
        # 8s of call time across 1.
        "test_n54_source_contract_independent.py": {
            "test_author_and_verifier_are_normal_optimized_byte_identical",  # 7.6s
        },
        # 8s of call time across 1 when measured; 1.92s locally after the fixture cuts.
        # `test_a_declared_count_disagreement_blocks_readiness` left at 0.67s on hosted
        # run 35208147744, below the slow floor, and runs on the pull-request surface.
        "test_n5_local_rigidity.py": {
            "test_every_control_rejects",  # 8.0s
        },
        # 2026-10-08, final merged parent ef9ef806: 92.43s call, 95.60s pytest wall.
        # One actual full private copy, complete FN1/SQUISH admission, three receipt/input
        # mutants and restorations; no shared fixture/build or geometric replay.
        # Durable receipt: review-notes/fn1-final-evidence/fn1-actual-worker.log and JUnit
        # outside disposable scratch. Every bounded source/receipt control stays fast.
        # 2026-10-08 actual private metadata transactions: full fourteen-case
        # confirmation/repeat/re-registration 18.62s; interrupted writes and
        # fresh complete-admission retries 21.23s. Scientific inputs stay complete,
        # geometry is forbidden and no whole-worker clone/shared build is involved.
        # Receipt: issue438-driver-prep/confirmation-metadata-v2.log outside scratch.
        "test_confirm_gupta_records.py": {
            "test_complete_proposal_preserves_all_lower_history_withdrawals_and_unowned_rows",
            "test_interrupted_atomic_write_resumes_from_the_unchanged_complete_history",
        },
        "test_fn1_input_bindings.py": {
            "test_actual_worker_carries_every_input_and_refuses_a_receipt_mutant",  # 92.43s
        },
        # 8s of call time across 1; 8.15s on the hosted PR runner. This directly copies
        # the source tree into a worker and has no shared builder whose cost can move to
        # a neighbouring test, so the slow marker is the measured classification.
        "test_negative_controls.py": {
            # Hosted run37739373988/job113186283659, 2026-10-08: complete private
            # results checker and first-SQUISH custody/mutation transactions.
            "test_unmutated_results_checker_is_green_inside_a_worker",  # 19.78s
            # 15.34s complete custody and two actual mutation/restoration transactions.
            "test_squish_complete_replay_survives_worker_custody_and_private_controls",
            "test_build_caches_leave_the_counted_surface_and_the_worker_trees",  # 8.15s on CI
            # Hosted run37736038877/job113175670339, 2026-10-08: complete 27-input,
            # nine-house admission and two live mutants; module-scoped clone is setup,
            # while these uncached complete-reader transactions are measured call time.
            "test_second_squish_complete_replay_survives_native_worker_boundaries",  # 16.87s
            # Hosted run37773892849/job113299852249, 2026-10-08: 15.224s call,
            # 14.99s CPU lower bound for complete Gupta admission, four mutations and
            # restorations. The shared clone remains setup and child45s is unchanged.
            "test_gupta_complete_sources_survive_native_worker_boundaries",  # 15.224s
            # Measured 2026-10-12 on a loaded four-cpu box: 24.95s call, 17.77s setup for
            # the 42 houses adopted on 11 October 2026 (think-fvz4), their 82 private
            # inputs admitted in a worker and 24 late mutations refused and restored. The
            # quick lane keeps the custody receipt's own checks (test_house_adoption).
            "test_adopted_houses_survive_native_worker_boundaries",  # 24.95s
        },
        # Hosted run37743601485/job113199788788, 2026-10-08: 25.04s for the
        # actual complete clone, all three #399 houses/native custody and two private
        # producer/native refusal transactions; 45/30/45s child deadlines unchanged.
        "test_evand_arrangement_adoption.py": {
            "test_production_clone_copies_every_scientific_input_and_admits_exact_links",
        },
        # 2026-10-21, both cases on a four-cpu host at a load average of about four: 6.55s
        # and 6.50s of call, each running both routes over de Winter's n = 260 certificate
        # (T-196) 1e-30 past contact. The same two sharp controls on a small packing stay
        # on the pull-request surface.
        "test_evand_arrangement_reports.py": {
            "test_both_routes_refuse_a_retained_certificate_1e30_past_contact",  # 6.55s
        },
        # Hosted run37739373988/job113186283659: actual complete clone, independent
        # custody bytes and subprocess admission; no clone or assertion is removed.
        "test_refinement_custody.py": {
            "test_production_snapshot_copies_complete_refinement_custody",  # 19.36s
        },
        # 3s of call time across 1, measured 2026-09-20: `git worktree add --detach` of
        # Session 148's opening commit -- a whole checkout of the tree -- and then
        # `git apply --check` of both retained partial diffs in it. The file's two other
        # tests read the patches' header lines and cost nothing. It needs the base
        # commit, so it belongs in the lane that checks out with `fetch-depth: 0`.
        "test_retained_patches_apply.py": {
            "test_every_retained_patch_applies_to_its_declared_base",  # 3.3s
        },
        # Hosted run37910870148/job113762412367, 2026-10-09: 32.51s of call post-merge,
        # 21.76s on the stack head's pull-request lane; 15.03s locally on a loaded
        # four-cpu box. The sweep parses and re-lays all 32 held files, 333 MB, and the
        # n17 stack (#404, #454, #461) added 21 of them, 314 MB; on e0b02b3ab, before
        # it, the test was not in the 6s report. The gate step `retained JSON is one
        # record per line` runs the same whole-tree sweep on the pull-request surface,
        # and the planted failures in this file stay there too.
        "test_retained_json_layout.py": {
            "test_the_repository_as_it_stands_passes",  # 32.51s
        },
        # 16s of call time across 1.
        "test_promote_elimination.py": {
            "test_promote_elimination",  # 15.7s
        },
        # 14s of call time across 1.
        "test_promote_exact_lp.py": {
            "test_promote_exact_lp",  # 14.0s
        },
        # 63s of call time across 1.
        "test_promote_exact_phase1.py": {
            "test_promote_exact_phase1",  # 63.1s
        },
        # 11s of call time across 1.
        "test_promote_solve.py": {
            "test_promote_solve",  # 10.9s
        },
        # 11s of call time across 1.
        "test_promote_system.py": {
            "test_promote_system",  # 10.6s
        },
        # 15s of call time across 1.
        "test_promote_system_degree.py": {
            "test_promote_system_degree",  # 14.6s
        },
        # `test_prospective_atlas_seed.py` was here for 98s across two tests, both of
        # which rebuilt the 101-case seed. The seed was retired on 2026-09-07 and its
        # file now checks a retirement record against the schema and the tree: 0.07s for
        # nine tests, nothing to defer, and the marker left with the build it was paying
        # for.
        # At 9c56e901 on 2026-09-13, 112 tests in this file took 239.13s locally
        # (`pytest --durations=0`); these eight functions cost 188.49s of call time.
        # Every one of their parametrizations took at least 2.69s, above the 1s slow
        # floor. The full accepted read and shorter refusal controls remain quick.
        # Hosted run 34782594805 measured the two longest named controls at 28.02s
        # and 12.32s, and failed the required quick suite at 436.36s against 275s.
        "test_read_fixed_core_calibration_profile.py": {
            "test_dilation_contradictions_refuse_with_rebound_record",  # 69.17s across 19
            "test_route_scalar_substitutions_refuse",  # 31.88s across 11
            "test_real_binder_phase_schedule_controls",  # 22.02s across 6
            "test_coherent_mathematical_and_operational_mutations_are_refused",  # 17.68s
            # 13.52s across 4.
            "test_impossible_topologies_refuse_after_sidecars_and_summaries_are_rebound",
            "test_exact_method_witness_agreement_and_closed_boundary",  # 13.01s
            # 10.74s across 3.
            "test_valid_pooled_topologies_include_overlap_one_child_and_touching_boundaries",
            "test_execution_manifest_closure_and_every_missing_path",  # 10.47s
        },
        # 5s of call time across 1, on 2026-10-14 under load. Rebuilds the whole receipt,
        # all 17 decided comparisons and the four gated rows, from the retained sides;
        # the fast tests re-decide eight cheap rows.
        "test_decide_undecided_comparisons.py": {
            "test_the_whole_receipt_is_current",  # 5.0s
        },
        # 7s of call time across 1, and the reach test review A6 of #1023 retained (OR-1):
        # 40.4s of call time on 2026-11-18 on a contended four-core host at `nice -n 19`,
        # where the atlas test beside it took 24.7s against its 6.5s, so about 11s in CI.
        # It renders every house witness and regularized view's colour classes.
        "test_render_colors.py": {
            "test_only_292_holds_a_pinned_square_in_an_unpinned_class",  # 40.4s local
            "test_right_angles_and_diagonals_are_pinned_across_the_atlas",  # 6.5s
        },
        # 35.73s of call time on 2026-09-06 (`BC-241`), in the focused review file.
        # Rebuilds all 128 exact stress branches and four selected faces; the fast
        # tests retain the arithmetic and falsification checks on a single branch.
        "test_review_trump_local_theorem.py": {
            "test_full_retained_review_and_three_falsifying_controls",
        },
        # 18s of call time across 2.
        "test_schema_validator_equivalence.py": {
            "test_mutations_actually_break_something",  # 10.4s
            "test_validators_agree_on_mutations",  # 7.4s
        },
        # 665.97s of call time across its four marked cases on 2026-10-23 (review A of PR
        # #745, A1), locally under `nice` at load 2 to 4: each re-derives the exact capture
        # at every refused direction of a 2,073-direction declared net, mixed_n19_L48275
        # 142.99s, mixed_n20_L49125 180.41s, mixed_n27_L5655 191.05s and mixed_n31_L59775
        # 151.52s (415.68s at load 15 to 22 when the split was made, 9a92c2370). The marker
        # is set in `sweep_cases()`; each of the four keeps a `-sampled` case in the pull
        # request at 0.54s to 0.68s, and the standard-net sweeps stay quick.
        "test_sqverify_fast_census.py": {
            "test_each_scaled_sweep_refuses_its_mutant_somewhere_with_an_exact_witness",
        },
        # 2s of call time across 1.
        "test_trump_isolation_radius.py": {
            "test_gap_and_symmetry_certificates_hold",  # 2.5s
        },
        # 86.6s of call time across 3 on 2026-10-25 (think-clgp, W8, after review A of
        # #808), locally under `nice` on a shared four-core host: 1184's written-out
        # certificate decided on both maintained exact routes with its six controls
        # (9.14s), and every certificate of #799's version 1 (683, 7.79s) and version 2
        # (2,824, 69.62s) written out again to the digests its receipt names. Every
        # control, refusal and each deposit's sample digests stay on the pull-request
        # surface.
        "test_two_strip_checker.py": {
            "test_a_sample_count_replays_as_its_receipt_states",
            "test_every_written_out_certificate_has_the_digest_its_receipt_states",
        },
        # 628.10s of call time across 5 on 2026-11-01 (think-fuwd, W9), measured again after
        # reviews A and B of #870 gave each row eighteen controls, locally on a shared
        # four-core host with two workers: every certificate of #847's V2.0 (5,134,
        # 311.29s) and V1.0 (4,571, 273.02s) written out again to the digests its
        # receipt names; each deposit's receipts read back, every decision and control
        # derived again (V2.0 17.79s, review A3 of #870; V1.0 14.75s); and 1188's
        # written-out certificate decided on both maintained exact routes with its six
        # controls (11.25s). Every V2.0 decision with the sample rule (2.40s), both
        # receipts' headers and sample rows (0.98s), every refusal and control stay on the
        # pull-request surface.
        "test_filled_end_checker.py": {
            "test_a_sample_count_replays_as_its_receipt_states",
            "test_every_written_out_certificate_has_the_digest_its_receipt_states",
            "test_v1_s_receipt_holds",
            "test_v2_s_receipts_hold",
        },
        # Full run 38756833833, head 15548357, measured only these complete reads.
        # The plan's #593/#70a cases cost 23.91s/14.92s; its other parameters stay quick.
        # #593's full comparison cost 12.76s. Fresh local #593 plan CALL was 18.18s.
        # The last: 19.3s of call time across its four cases on 2026-10-22 (think-4h23, RF-7
        # of the 22 October review of T-229), locally under `nice` with two workers on a
        # shared four-core host: each case admits #719's 105 fact and runs both maintained
        # exact routes on it, 4.53s to 5.02s. And 27.1s across the four cases of the lower
        # 204 file's sharp controls on 2026-10-23 (think-h01y, T-231), locally under `nice`
        # on a four-core host at load 2: each case runs both maintained exact routes on the
        # mishapolk-n204-2026-10-22 fact, 6.31s to 7.21s.
        "test_upper_bound_reports.py": {
            "test_the_register_plan_states_each_bound_as_check_standing_reads_it",
            "test_the_593_release_is_smallest_only_at_237_and_ties_couzo_at_211_and_241",
            "test_both_routes_meet_contact_and_refuse_1e30_past_it_at_719s_105",
            "test_both_routes_meet_contact_and_refuse_1e30_past_it_at_the_lower_204",
        },
        # 38.3s of call time across its four cases on 2026-10-22 (think-0nse, RF-6 of the 22
        # October review of T-226 to T-228), locally under `nice` with two workers on a
        # shared four-core host: each case runs both maintained exact routes on #672's 227
        # certificate, 8.51s to 10.94s.
        "test_upper_bound_reports_couzo_670_672_675.py": {
            "test_both_routes_meet_contact_and_refuse_1e30_past_it_at_672s_227",
        },
        # Same full run: complete PR574 comparison 13.09s and plan 14.46s. The former
        # retained 209 derived-fact admissions after selective reads (9.96s locally).
        # No custody, malformed-source, adapter or other negative guard moves.
        "test_upper_bound_reports_574.py": {
            "test_each_574_side_is_below_its_case_and_smallest_but_at_211_237_241_and_304",
            "test_the_574_register_plan_states_each_bound_as_check_standing_reads_it",
        },
        # 46.9s of call time across its four cases on 2026-10-23 (think-tqb5, the #755
        # lane's sharp controls), locally under `nice` on a shared four-core host at a load
        # average of about 8: each case admits #755's 303 fact and runs both maintained exact
        # routes on it over 45,753 pairs, 10.44s to 13.55s.
        "test_upper_bound_reports_755.py": {
            "test_both_routes_meet_contact_and_refuse_1e30_past_it_at_755s_303",
        },
        # 101.9s of call time across its sixteen cases on 2026-10-22 (think-ql4v, RF-3 of the
        # 21 October review, A9 of #718's review A), locally under `nice` on a shared
        # four-core host: each case runs both maintained exact routes on one of the four
        # certificates, 5.47s at 227 to 7.51s at 260.
        "test_upper_bound_reports_regularized_1020.py": {
            "test_both_routes_meet_contact_and_refuse_1e30_past_it",
        },
        # 11.45s of call time on 2026-12-27 (think-l4w2, the reader of #1467's certificate),
        # locally at a load average of 0.3; lane W measured 16.1s in pytest on a loaded
        # host. It decides the packet's six sharp controls again on both maintained exact
        # routes in Fraction arithmetic, to reproduce the retained receipt. The adapter's
        # parsing, its refusals and the exact reading of the side at 72 stay on the
        # pull-request surface.
        "test_upper_bound_reports_1467.py": {
            "test_the_maintained_command_decides_the_retained_sharp_controls_again",
        },
        # 134.20s of call time on 2026-10-24 (think-jv2s, the sharp-controls subcommand),
        # locally under `nice` on a shared four-core host at a load average of 10 to 20: it
        # admits #719's 204 certificate and decides the subcommand's eleven controls on
        # both maintained exact routes over 20,706 pairs each, to reproduce the packet's
        # retained receipt. The controls' known answers on small packings, the flips and
        # every refusal stay on the pull-request surface.
        "test_upper_bound_sharp_controls.py": {
            "test_it_reproduces_the_retained_204_receipt_route_for_route",
        },
        # 4s of call time across 2.
        "test_validation_cli.py": {
            "test_run_timeout_terminates_child_and_reports_captured_output",  # 2.3s
            "test_run_selected_interrupt_stops_detached_production_process",  # 2.0s
        },
    }
    declared: dict[str, set[str]] = {}
    for path in (PROJECT_ROOT / "tests").glob("test_*.py"):
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        if marked := _slow_marked(tree):
            declared[path.name] = marked

    assert declared == expected


def _slow_marked(tree: ast.Module) -> set[str]:
    """The functions in a test module that carry the slow marker, on themselves or on a
    case, and `<module-level assignment>` if the module marks all of its tests.

    A marker built in a module-level helper, such as a function returning the
    `pytest.param` cases a decorator reads, is charged to every function whose decorators
    call that helper, directly or through another helper, and to the module when a
    module-level assignment calls it. A marker the registry cannot charge (in a test's
    body, a class or any other statement, or in a helper nothing charged calls) fails
    here rather than slipping past the registry (A1 of PR #745's review A)."""

    def slow(*nodes: ast.AST) -> bool:
        """Whether any node holds `mark.slow` as code; text in a string does not count."""
        return any(
            isinstance(child, ast.Attribute)
            and child.attr == "slow"
            and ast.unparse(child.value).endswith("mark")
            for node in nodes
            for child in ast.walk(node)
        )

    def names(node: ast.AST) -> set[str]:
        return {child.id for child in ast.walk(node) if isinstance(child, ast.Name)}

    functions = {
        node.name: node
        for node in tree.body
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
    }
    helpers = {
        name
        for name, node in functions.items()
        if not name.startswith("test_") and slow(*node.body)
    }
    while more := {
        name
        for name, node in functions.items()
        if not name.startswith("test_")
        and name not in helpers
        and any(names(statement) & helpers for statement in node.body)
    }:
        helpers |= more
    marked: set[str] = set()
    charged: set[str] = set()
    uncharged: list[str] = []
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            for decorator in node.decorator_list:
                called = names(decorator) & helpers
                if called or slow(decorator):
                    marked.add(node.name)
                    charged |= called
            if node.name.startswith("test_") and slow(*node.body):
                uncharged.append(f"the body of {node.name}")
        elif isinstance(node, (ast.Assign, ast.AnnAssign)):
            called = names(node) & helpers
            if called or slow(node):
                marked.add("<module-level assignment>")
                charged |= called
        elif slow(node):
            uncharged.append(f"a {type(node).__name__} at line {node.lineno}")
    while more := {
        name
        for helper in charged
        for name in names(functions[helper]) & helpers
        if name not in charged
    }:
        charged |= more
    uncharged.extend(
        f"the helper {name}, which nothing charged calls" for name in sorted(helpers - charged)
    )
    assert not uncharged, f"slow markers the registry cannot charge to a test: {uncharged}"
    return marked


def test_upper_report_slow_placement_keeps_unmeasured_packet_cases_quick() -> None:
    """The full-read placement moves two measured cases, not every imported packet."""
    import test_upper_bound_reports as report_tests  # noqa: PLC0415

    function = report_tests.test_the_register_plan_states_each_bound_as_check_standing_reads_it
    marks = getattr(function, "pytestmark", [])
    assert not any(mark.name == "slow" for mark in marks), "all packet cases moved"
    (parametrize,) = [mark for mark in marks if mark.name == "parametrize"]
    cases = parametrize.args[1]
    names = [getattr(case, "values", (case,))[0] for case in cases]
    assert names == [
        name for name in report_tests.EVERY if name not in report_tests.BEYOND_ONLY
    ]
    slow = {
        getattr(case, "values", (case,))[0]
        for case in cases
        if any(mark.name == "slow" for mark in getattr(case, "marks", ()))
    }
    assert slow == {
        "mishapolk-records-2026-10-14",
        "mishapolk-kkt-refinements-2026-10-14",
    }


def test_the_slow_registry_sees_a_marker_on_a_function_a_case_or_a_module() -> None:
    """A case marked with `pytest.param(..., marks=...)` names its function, as a marked
    function does; a parametrized function with no marked case names nothing."""
    source = textwrap.dedent(
        """
        import pytest

        pytestmark = [pytest.mark.slow]

        @pytest.mark.slow
        def test_whole() -> None: ...

        @pytest.mark.parametrize("n", [1, pytest.param(2, marks=pytest.mark.slow)])
        def test_one_case(n: int) -> None: ...

        @pytest.mark.parametrize("n", [pytest.param(3, marks=[pytest.mark.slow])])
        def test_a_listed_case(n: int) -> None: ...

        @pytest.mark.parametrize("n", [1, pytest.param(2, id="two")])
        def test_quick(n: int) -> None: ...

        def cases() -> list[object]:
            return [1, pytest.param(2, marks=pytest.mark.slow)]

        def more_cases() -> list[object]:
            return [*cases(), 3]

        @pytest.mark.parametrize("n", cases())
        def test_built_by_a_helper(n: int) -> None: ...

        @pytest.mark.parametrize("n", more_cases())
        def test_built_through_a_second_helper(n: int) -> None: ...

        @pytest.mark.parametrize("lane", ["quick", "slow"])
        def test_a_string_names_no_marker(lane: str) -> None:
            source = "@pytest.mark.slow\\ndef test_inner(): ..."
        """
    )
    assert _slow_marked(ast.parse(source)) == {
        "<module-level assignment>",
        "test_whole",
        "test_one_case",
        "test_a_listed_case",
        "test_built_by_a_helper",
        "test_built_through_a_second_helper",
    }
    # A module-level assignment built by a helper is the module's, as a marked one is.
    assigned = textwrap.dedent(
        """
        import pytest

        def cases() -> list[object]:
            return [pytest.param(1, marks=pytest.mark.slow)]

        CASES = cases()

        @pytest.mark.parametrize("n", CASES)
        def test_read_from_an_assignment(n: int) -> None: ...
        """
    )
    assert _slow_marked(ast.parse(assigned)) == {"<module-level assignment>"}


@pytest.mark.parametrize(
    ("source", "where"),
    [
        pytest.param(
            """
            import pytest

            def test_marks_itself(request) -> None:
                request.applymarker(pytest.mark.slow)
            """,
            "the body of test_marks_itself",
            id="a-test-body",
        ),
        pytest.param(
            """
            import pytest

            def cases() -> list[object]:
                return [pytest.param(1, marks=pytest.mark.slow)]

            def test_calls_it_in_its_body() -> None:
                assert cases()
            """,
            "the helper cases, which nothing charged calls",
            id="an-uncharged-helper",
        ),
        pytest.param(
            """
            import pytest

            class TestGroup:
                @pytest.mark.slow
                def test_in_a_class(self) -> None: ...
            """,
            "a ClassDef at line 4",
            id="a-class",
        ),
    ],
)
def test_the_slow_registry_refuses_a_marker_it_cannot_charge_to_a_test(
    source: str, where: str
) -> None:
    """A marker the registry cannot charge to a function fails the registry rather than
    deferring a test nothing measured, as `sweep_cases()` once did (A1 of PR #745's
    review A)."""
    with pytest.raises(AssertionError, match="cannot charge") as refused:
        _slow_marked(ast.parse(textwrap.dedent(source)))
    assert where in str(refused.value)


def test_devtools_use_public_package_interfaces() -> None:
    violations: list[str] = []
    path = PROJECT_ROOT / "devtools" / "check_canonical.py"
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    for node in ast.walk(tree):
        if not isinstance(node, ast.ImportFrom) or not node.module:
            continue
        if node.module.startswith("sqpack"):
            violations.extend(
                f"{path.relative_to(PROJECT_ROOT)} imports {alias.name}"
                for alias in node.names
                if alias.name.startswith("_")
            )
    assert violations == []


def test_yaml_is_read_only_through_the_project_loader() -> None:
    """PyYAML's pure-Python scanner cannot come back one call site at a time.

    `yaml.safe_load` and a bare `yaml.SafeLoader` use the Python scanner, which cost 67
    seconds to validate a record that parses in a fraction of that through libyaml
    (D-370). `sqpack.yamlio` owns the choice; everything else asks it.
    """
    violations: list[str] = []
    owner = PROJECT_ROOT / "src" / "sqpack" / "yamlio.py"
    for directory in ("src", "devtools", "cases"):
        for path in sorted((PROJECT_ROOT / directory).rglob("*.py")):
            if path == owner:
                continue
            tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
            for node in ast.walk(tree):
                if not isinstance(node, ast.Attribute) or node.attr not in {
                    "safe_load",
                    "SafeLoader",
                }:
                    continue
                if isinstance(node.value, ast.Name) and node.value.id == "yaml":
                    violations.append(
                        f"{path.relative_to(PROJECT_ROOT)}:{node.lineno} uses "
                        f"yaml.{node.attr}; import it from sqpack.yamlio instead"
                    )
    assert violations == []
