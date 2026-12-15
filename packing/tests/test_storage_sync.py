"""Offline unit and integration tests for pluggable object-storage sync (`sqpack.storage`)."""

from __future__ import annotations

import base64
import json
import subprocess
from pathlib import Path

import pytest

from devtools import sync_storage
from sqpack.storage import (
    CLAIM_FILENAME,
    RECEIPT_FILENAME,
    GcsBackend,
    LocalFilesystemBackend,
    StorageConfig,
    StorageConfigError,
    StorageIntegrityError,
    StorageNotFoundError,
    StoragePreconditionError,
    StorageSecretRefusalError,
    backend_from_config,
    cat_object,
    list_partitions,
    load_storage_config,
    parse_env_file,
    pull_partition,
    push_partition,
    register_backend,
    registered_backends,
    run_smoke_test,
    verify_partition,
)


def _local_config(tmp_path: Path) -> tuple[StorageConfig, LocalFilesystemBackend]:
    mirror = tmp_path / "remote_mirror"
    local_root = tmp_path / "local_cache"
    cfg = StorageConfig(
        backend="local",
        bucket="squaremath-org",
        project="test-proj",
        region="us-central1",
        prefix="squaremath",
        local_root=local_root,
        local_backend_root=mirror,
    )
    backend = LocalFilesystemBackend(root=mirror, bucket=cfg.bucket, root_prefix=cfg.prefix)
    return cfg, backend


def test_parse_env_and_load_config_precedence_and_redaction(tmp_path: Path) -> None:
    env_file = tmp_path / ".env"
    secret = base64.b64encode(json.dumps({"type": "service_account"}).encode()).decode()
    env_file.write_text(
        "\n".join(
            [
                "# comment line",
                "export SQUAREMATH_STORAGE_BACKEND=gcs",
                "export SQUAREMATH_GCS_BUCKET='squaremath-org'",
                'export SQUAREMATH_GCP_PROJECT="proj-from-dotenv"',
                "export SQUAREMATH_GCS_PREFIX=squaremath",
                f"export GCP_CREDENTIALS_BASE64={secret}",
            ]
        )
        + "\n",
        encoding="utf-8",
    )
    parsed = parse_env_file(env_file)
    assert parsed["SQUAREMATH_GCS_BUCKET"] == "squaremath-org"
    assert parsed["SQUAREMATH_GCP_PROJECT"] == "proj-from-dotenv"

    cfg = load_storage_config(
        tmp_path,
        env_file=env_file,
        environ={"SQUAREMATH_GCP_PROJECT": "proj-from-env-override"},
    )
    assert cfg.backend == "gcs"
    assert cfg.bucket == "squaremath-org"
    assert cfg.project == "proj-from-env-override"
    assert cfg.credentials_base64 == secret
    # Credentials must never leak into repr.
    assert secret not in repr(cfg)
    assert "base64-service-account" in repr(cfg)


def test_placeholder_credentials_are_treated_as_unset(tmp_path: Path) -> None:
    env_file = tmp_path / ".env"
    env_file.write_text(
        "export SQUAREMATH_GCP_PROJECT=REPLACE_WITH_GCP_PROJECT_ID\n"
        "export GCP_CREDENTIALS_BASE64=REPLACE_WITH_BASE64_ENCODED_SERVICE_ACCOUNT_JSON\n",
        encoding="utf-8",
    )
    cfg = load_storage_config(tmp_path, env_file=env_file, environ={})
    assert cfg.project is None
    assert cfg.credentials_base64 is None


def test_pluggable_backend_registration(tmp_path: Path) -> None:
    assert "gcs" in registered_backends()
    assert "local" in registered_backends()

    def _custom_factory(cfg: StorageConfig) -> LocalFilesystemBackend:
        return LocalFilesystemBackend(
            root=tmp_path / "custom", bucket=cfg.bucket, root_prefix=cfg.prefix
        )

    register_backend("test-memory-plug", _custom_factory)
    cfg = StorageConfig(
        backend="test-memory-plug",
        bucket="custom-bucket",
        project=None,
        region="us-central1",
        prefix="squaremath",
        local_root=tmp_path / "cache",
    )
    backend = backend_from_config(cfg)
    assert backend.location_uri("a/b") == "local://custom-bucket/a/b"

    bad_cfg = StorageConfig(
        backend="does-not-exist",
        bucket="squaremath-org",
        project=None,
        region="us-central1",
        prefix="squaremath",
        local_root=tmp_path / "cache",
    )
    with pytest.raises(StorageConfigError, match="unknown storage backend"):
        backend_from_config(bad_cfg)


def test_push_pull_verify_idempotency_conflict_and_resume(tmp_path: Path) -> None:
    cfg, backend = _local_config(tmp_path)
    src = tmp_path / "src"
    (src / "sub").mkdir(parents=True)
    (src / "alpha.txt").write_bytes(b"hello world\n")
    (src / "sub" / "beta.bin").write_bytes(b"\x00\x01\x02\xff")

    dry = push_partition(backend, cfg, src, "baselines/n-325-1024/v1", dry_run=True)
    assert dry.status == "dry-run"
    assert list_partitions(backend, cfg) == []

    first = push_partition(
        backend, cfg, src, "baselines/n-325-1024/v1", description="initial baseline"
    )
    assert first.status == "pushed"
    assert first.file_count == 2
    assert first.uploaded_files == 2
    assert list_partitions(backend, cfg) == ["baselines/n-325-1024/v1"]

    # Re-push identical tree is an idempotent no-op.
    again = push_partition(backend, cfg, src, "baselines/n-325-1024/v1")
    assert again.status == "already-synced"
    assert again.uploaded_files == 0

    # Pushing mutated content to same immutable partition is refused.
    (src / "alpha.txt").write_bytes(b"mutated\n")
    with pytest.raises(StoragePreconditionError, match="already exists"):
        push_partition(backend, cfg, src, "baselines/n-325-1024/v1")

    # Verify full remote bytes and cat.
    ver = verify_partition(backend, cfg, "baselines/n-325-1024/v1", full_hash=True)
    assert ver.ok
    assert cat_object(backend, cfg, "baselines/n-325-1024/v1/alpha.txt") == b"hello world\n"

    # Pull verifies SHA-256 and skips already-current files on second pull.
    dest = tmp_path / "dest"
    pulled = pull_partition(backend, cfg, "baselines/n-325-1024/v1", dest_dir=dest)
    assert pulled.status == "pulled"
    assert pulled.downloaded_files == 2
    assert (dest / "sub" / "beta.bin").read_bytes() == b"\x00\x01\x02\xff"

    pulled2 = pull_partition(backend, cfg, "baselines/n-325-1024/v1", dest_dir=dest)
    assert pulled2.status == "already-current"
    assert pulled2.skipped_files == 2

    # Local edits are protected unless force=True.
    (dest / "alpha.txt").write_bytes(b"local edit\n")
    with pytest.raises(StoragePreconditionError, match="modified local file"):
        pull_partition(backend, cfg, "baselines/n-325-1024/v1", dest_dir=dest)
    forced = pull_partition(backend, cfg, "baselines/n-325-1024/v1", dest_dir=dest, force=True)
    assert forced.downloaded_files == 1
    assert (dest / "alpha.txt").read_bytes() == b"hello world\n"


def test_secret_and_symlink_and_destructive_guards(tmp_path: Path) -> None:
    cfg, backend = _local_config(tmp_path)

    for forbidden_name in [".env", ".env.prod", "private.pem", "gcp-credentials.json"]:
        bad_dir = tmp_path / f"bad_{forbidden_name.replace('.', '_')}"
        bad_dir.mkdir()
        (bad_dir / forbidden_name).write_text("secret", encoding="utf-8")
        with pytest.raises(StorageSecretRefusalError):
            push_partition(backend, cfg, bad_dir, "baselines/bad/v1")

    sym_dir = tmp_path / "sym_dir"
    sym_dir.mkdir()
    outside = tmp_path / "outside.txt"
    outside.write_text("outside", encoding="utf-8")
    (sym_dir / "link.txt").symlink_to(outside)
    with pytest.raises(StorageSecretRefusalError, match="symlink"):
        push_partition(backend, cfg, sym_dir, "baselines/sym/v1")

    with pytest.raises(Exception, match="outside _smoke/"):
        backend.delete_smoke_prefix("squaremath/baselines/n-325-1024/v1")


def test_corrupted_remote_bytes_fail_pull_and_verify(tmp_path: Path) -> None:
    cfg, backend = _local_config(tmp_path)
    src = tmp_path / "src"
    src.mkdir()
    (src / "data.bin").write_bytes(b"exact payload bytes")
    push_partition(backend, cfg, src, "corpus/test/v1")

    # Tamper with remote payload bytes directly in the mirror.
    remote_file = (
        tmp_path
        / "remote_mirror"
        / cfg.bucket
        / "squaremath"
        / "corpus"
        / "test"
        / "v1"
        / "data.bin"
    )
    remote_file.write_bytes(b"EXACT payload bytes")

    ver = verify_partition(backend, cfg, "corpus/test/v1", full_hash=True)
    assert not ver.ok
    assert any("sha256 mismatch" in problem for problem in ver.problems)

    with pytest.raises(StorageIntegrityError, match="integrity mismatch"):
        pull_partition(backend, cfg, "corpus/test/v1", dest_dir=tmp_path / "out")


def test_smoke_test_and_cli_end_to_end_local(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    cfg, backend = _local_config(tmp_path)
    res = run_smoke_test(backend, cfg)
    assert res.ok
    assert list_partitions(backend, cfg) == []

    # Exercise CLI commands end-to-end against the local backend.
    env_file = tmp_path / ".env"
    env_file.write_text(
        f"export SQUAREMATH_STORAGE_BACKEND=local\n"
        f"export SQUAREMATH_GCS_BUCKET=squaremath-org\n"
        f"export SQUAREMATH_GCS_PREFIX=squaremath\n"
        f"export SQUAREMATH_STORAGE_LOCAL_ROOT={tmp_path / 'cli_local'}\n"
        f"export SQUAREMATH_LOCAL_BACKEND_ROOT={tmp_path / 'cli_mirror'}\n",
        encoding="utf-8",
    )
    rc = sync_storage.main(["--env-file", str(env_file), "--json", "smoke-test"])
    assert rc == 0
    out = json.loads(capsys.readouterr().out)
    assert out["ok"] is True
    assert out["conflict_refused"] is True


def test_gcs_backend_isolated_auth_and_error_translation(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    sa_bytes = json.dumps(
        {"type": "service_account", "client_email": "test@example.iam"}
    ).encode()
    cfg = StorageConfig(
        backend="gcs",
        bucket="squaremath-org",
        project="proj-x",
        region="us-central1",
        prefix="squaremath",
        local_root=tmp_path / "local",
        credentials_base64=base64.b64encode(sa_bytes).decode(),
    )
    backend = GcsBackend(cfg, gcloud_bin="fake-gcloud")

    seen_envs: list[dict[str, str]] = []
    seen_args: list[list[str]] = []

    def _fake_run(
        cmd: list[str],
        *,
        env: dict[str, str],
        capture_output: bool,
        check: bool,
    ) -> subprocess.CompletedProcess[bytes]:
        del capture_output, check
        seen_args.append(cmd)
        cred_path = env.get("CLOUDSDK_AUTH_CREDENTIAL_FILE_OVERRIDE", "")
        assert cred_path
        assert Path(cred_path).is_file()
        assert Path(cred_path).read_bytes() == sa_bytes
        seen_envs.append({"project": env.get("CLOUDSDK_CORE_PROJECT", ""), "cred": cred_path})
        if cmd[2:4] == ["ls", "--json"]:
            payload = [
                {
                    "type": "cloud_object",
                    "url": "gs://squaremath-org/squaremath/p/v1/a.txt",
                    "metadata": {
                        "name": "squaremath/p/v1/a.txt",
                        "size": "12",
                        "generation": "99",
                    },
                }
            ]
            return subprocess.CompletedProcess(cmd, 0, json.dumps(payload).encode(), b"")
        if "--if-generation-match=0" in cmd:
            return subprocess.CompletedProcess(
                cmd, 1, b"", b"HTTPError 412: PreconditionFailed"
            )
        if cmd[2] == "cat":
            return subprocess.CompletedProcess(cmd, 1, b"", b"matched no objects")
        return subprocess.CompletedProcess(cmd, 0, b"", b"")

    monkeypatch.setattr(subprocess, "run", _fake_run)

    objs = backend.list_objects("squaremath/p/v1")
    assert len(objs) == 1
    assert objs[0].key == "squaremath/p/v1/a.txt"
    assert objs[0].size == 12
    assert seen_envs[0]["project"] == "proj-x"
    # Temporary credential file must be deleted immediately after the call!
    assert not Path(seen_envs[0]["cred"]).exists()

    with pytest.raises(StoragePreconditionError):
        backend.write_bytes(f"squaremath/p/v1/{CLAIM_FILENAME}", b"{}", if_generation_match=0)

    with pytest.raises(StorageNotFoundError):
        backend.read_bytes(f"squaremath/p/v1/{RECEIPT_FILENAME}")
