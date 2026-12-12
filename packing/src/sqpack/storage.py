"""Pluggable object-storage sync for Squaremath bulk data (OR-18).

Bulk artifacts that outgrow Git -- such as high-precision exact witnesses,
regularized views, binary pose bundles, and large print posters for n > 324 --
live in a durable object store under an organized, immutable prefix hierarchy.
Git keeps the compact records, registers, and documentation; this module moves
and verifies the bulk partitions between local gitignored directories and the
configured backend.

The backend interface (`StorageBackend`) is pluggable so migrating to another
GCP project/bucket or another storage provider (S3, Cloudflare R2, local mirror)
is a configuration or adapter change with zero changes to sync logic:

- ``gcs`` (`GcsBackend`): Google Cloud Storage via ``gcloud storage``, loading
  isolated credentials from ``GCP_CREDENTIALS_BASE64`` or
  ``GOOGLE_APPLICATION_CREDENTIALS`` (configured in gitignored ``.env``) via
  ``CLOUDSDK_AUTH_CREDENTIAL_FILE_OVERRIDE`` without mutating global gcloud state.
- ``local`` (`LocalFilesystemBackend`): local filesystem mirror for offline
  tests and air-gapped workflows.
- Custom backends register via `register_backend(name, factory)`.

Safety and integrity contract (modeled on durable receipted run storage):
- Every partition is reserved with a create-only ``_claim.json``
  (``if_generation_match=0``) bound to a deterministic ``tree_sha256``.
- Secret-like files (``.env``, private keys, credential JSONs, ``.git``) and
  symlinks escaping the source tree are refused before any network call.
- Every payload file is hashed with SHA-256 before upload, and the partition is
  sealed with a create-only ``_receipt.json`` listing every file's path, size,
  and SHA-256.
- Sealed partitions are immutable: re-pushing identical bytes is an idempotent
  no-op, while pushing different bytes to an existing partition is refused.
- Pulling verifies every downloaded byte against ``_receipt.json`` before
  publishing to the local destination and refuses to overwrite locally edited
  files unless ``force=True``.
"""

from __future__ import annotations

import base64
import binascii
import hashlib
import json
import os
import re
import secrets
import shutil
import subprocess
import tempfile
from collections.abc import Callable, Iterator, Mapping
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path, PurePosixPath
from typing import Protocol, runtime_checkable

from sqpack.project import require_project_root

RECEIPT_SCHEMA = "squaremath.storage:PartitionReceipt/v1"
CLAIM_SCHEMA = "squaremath.storage:PartitionClaim/v1"
CLAIM_FILENAME = "_claim.json"
RECEIPT_FILENAME = "_receipt.json"
DEFAULT_BACKEND = "gcs"
DEFAULT_GCS_BUCKET = "squaremath-org"
DEFAULT_GCP_REGION = "us-central1"
DEFAULT_GCS_PREFIX = "squaremath"
DEFAULT_LOCAL_SUBDIR = Path("packing") / "storage" / "local"
SMOKE_PREFIX = "_smoke"
_CHUNK_BYTES = 1 << 20

_FORBIDDEN_EXACT_NAMES = frozenset(
    {
        ".env",
        ".git",
        ".DS_Store",
        "__pycache__",
        CLAIM_FILENAME,
        RECEIPT_FILENAME,
    }
)
_FORBIDDEN_SUFFIXES = (".pem", ".key", ".p12", ".pfx", ".jks", ".pyc", ".pyo")
_ENV_LINE_RE = re.compile(r"^(?:export\s+)?([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(.*)$")
_PARTITION_SEGMENT_RE = re.compile(r"^[A-Za-z0-9._-]+$")


class StorageError(Exception):
    """Base error for pluggable object-storage operations."""


class StorageConfigError(StorageError):
    """Invalid or incomplete storage configuration."""


class StoragePreconditionError(StorageError):
    """Create-only / immutability precondition failed (object or partition conflict)."""


class StorageNotFoundError(StorageError, FileNotFoundError):
    """Requested remote object or partition does not exist."""


class StorageIntegrityError(StorageError):
    """Downloaded or staged bytes failed SHA-256 or size verification."""


class StorageSecretRefusalError(StorageError):
    """Refused to upload a credential, private key, or forbidden file."""


@dataclass(frozen=True, slots=True)
class RemoteObject:
    """One object in the remote store, relative to the backend's bucket/root."""

    key: str
    size: int
    generation: str | None = None


@dataclass(frozen=True, slots=True)
class PartitionEntry:
    """One payload file inside a receipted partition."""

    path: str
    size: int
    sha256: str

    def to_dict(self) -> dict[str, object]:
        return {"path": self.path, "size": self.size, "sha256": self.sha256}

    @classmethod
    def from_dict(cls, raw: Mapping[str, object]) -> PartitionEntry:
        path = raw.get("path")
        size = raw.get("size")
        sha256 = raw.get("sha256")
        if (
            not isinstance(path, str)
            or not isinstance(size, int)
            or isinstance(size, bool)
            or size < 0
            or not isinstance(sha256, str)
            or not re.fullmatch(r"[0-9a-f]{64}", sha256)
        ):
            raise StorageIntegrityError(f"malformed partition entry: {raw!r}")
        normalized = _validate_relative_file_path(path)
        return cls(path=normalized, size=size, sha256=sha256)


@dataclass(frozen=True, slots=True)
class PartitionClaim:
    """Create-only claim binding a partition prefix to one tree digest."""

    schema: str
    partition: str
    tree_sha256: str
    file_count: int
    total_bytes: int
    created_at: str
    producer: str

    def to_json(self) -> bytes:
        payload = {
            "schema": self.schema,
            "partition": self.partition,
            "tree_sha256": self.tree_sha256,
            "file_count": self.file_count,
            "total_bytes": self.total_bytes,
            "created_at": self.created_at,
            "producer": self.producer,
        }
        return (json.dumps(payload, indent=2, sort_keys=True) + "\n").encode("utf-8")

    @classmethod
    def from_json(cls, data: bytes) -> PartitionClaim:
        try:
            raw = json.loads(data.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise StorageIntegrityError(f"invalid claim JSON: {exc}") from exc
        if not isinstance(raw, dict) or raw.get("schema") != CLAIM_SCHEMA:
            raise StorageIntegrityError("unsupported or malformed claim schema")
        return cls(
            schema=CLAIM_SCHEMA,
            partition=str(raw["partition"]),
            tree_sha256=str(raw["tree_sha256"]),
            file_count=int(raw["file_count"]),
            total_bytes=int(raw["total_bytes"]),
            created_at=str(raw["created_at"]),
            producer=str(raw["producer"]),
        )


@dataclass(frozen=True, slots=True)
class PartitionReceipt:
    """Immutable receipt sealing a verified partition."""

    schema: str
    backend: str
    location: str
    partition: str
    tree_sha256: str
    file_count: int
    total_bytes: int
    created_at: str
    producer: str
    description: str
    files: tuple[PartitionEntry, ...]

    def to_json(self) -> bytes:
        payload = {
            "schema": self.schema,
            "backend": self.backend,
            "location": self.location,
            "partition": self.partition,
            "tree_sha256": self.tree_sha256,
            "file_count": self.file_count,
            "total_bytes": self.total_bytes,
            "created_at": self.created_at,
            "producer": self.producer,
            "description": self.description,
            "files": [entry.to_dict() for entry in self.files],
        }
        return (json.dumps(payload, indent=2, sort_keys=True) + "\n").encode("utf-8")

    @classmethod
    def from_json(cls, data: bytes) -> PartitionReceipt:
        try:
            raw = json.loads(data.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise StorageIntegrityError(f"invalid receipt JSON: {exc}") from exc
        if not isinstance(raw, dict) or raw.get("schema") != RECEIPT_SCHEMA:
            raise StorageIntegrityError("unsupported or malformed receipt schema")
        raw_files = raw.get("files")
        if not isinstance(raw_files, list):
            raise StorageIntegrityError("receipt missing files list")
        entries = tuple(PartitionEntry.from_dict(item) for item in raw_files)
        expected_digest = compute_tree_sha256(entries)
        recorded_digest = str(raw.get("tree_sha256", ""))
        if recorded_digest != expected_digest:
            raise StorageIntegrityError(
                f"receipt tree_sha256 mismatch: recorded {recorded_digest}, "
                f"computed {expected_digest}"
            )
        total_bytes = sum(entry.size for entry in entries)
        if (
            int(raw.get("file_count", -1)) != len(entries)
            or int(raw.get("total_bytes", -1)) != total_bytes
        ):
            raise StorageIntegrityError(
                "receipt file_count or total_bytes disagrees with files list"
            )
        return cls(
            schema=RECEIPT_SCHEMA,
            backend=str(raw.get("backend", "")),
            location=str(raw.get("location", "")),
            partition=str(raw.get("partition", "")),
            tree_sha256=recorded_digest,
            file_count=len(entries),
            total_bytes=total_bytes,
            created_at=str(raw.get("created_at", "")),
            producer=str(raw.get("producer", "")),
            description=str(raw.get("description", "")),
            files=entries,
        )


@dataclass(frozen=True, slots=True)
class PushResult:
    """Outcome of pushing a local directory to a partition."""

    status: str  # "pushed", "already-synced", "dry-run"
    partition: str
    location: str
    tree_sha256: str
    file_count: int
    total_bytes: int
    uploaded_files: int


@dataclass(frozen=True, slots=True)
class PullResult:
    """Outcome of pulling a receipted partition to a local directory."""

    status: str  # "pulled", "already-current"
    partition: str
    location: str
    destination: Path
    tree_sha256: str
    file_count: int
    total_bytes: int
    downloaded_files: int
    skipped_files: int


@dataclass(frozen=True, slots=True)
class VerifyResult:
    """Outcome of verifying a sealed remote partition."""

    partition: str
    location: str
    tree_sha256: str
    file_count: int
    total_bytes: int
    checked_bytes: bool
    problems: tuple[str, ...]

    @property
    def ok(self) -> bool:
        return not self.problems


@dataclass(frozen=True, slots=True)
class SmokeTestResult:
    """End-to-end verification summary for a storage backend."""

    backend: str
    location: str
    smoke_partition: str
    push_status: str
    idempotent_status: str
    conflict_refused: bool
    verify_ok: bool
    cat_matched: bool
    pull_matched: bool
    cleaned_objects: int

    @property
    def ok(self) -> bool:
        return (
            self.push_status == "pushed"
            and self.idempotent_status == "already-synced"
            and self.conflict_refused
            and self.verify_ok
            and self.cat_matched
            and self.pull_matched
            and self.cleaned_objects >= 1
        )


@dataclass(frozen=True, slots=True)
class StorageConfig:
    """Resolved backend configuration (credentials redacted from repr)."""

    backend: str
    bucket: str
    project: str | None
    region: str
    prefix: str
    local_root: Path
    local_backend_root: Path | None = None
    credentials_base64: str | None = None
    credentials_file: Path | None = None

    def __repr__(self) -> str:
        auth = (
            "base64-service-account"
            if self.credentials_base64
            else (f"file:{self.credentials_file}" if self.credentials_file else "ambient-adc")
        )
        return (
            f"StorageConfig(backend={self.backend!r}, bucket={self.bucket!r}, "
            f"project={self.project!r}, region={self.region!r}, prefix={self.prefix!r}, "
            f"local_root={str(self.local_root)!r}, auth={auth!r})"
        )


class StorageBackend(Protocol):
    """Minimal pluggable object-storage interface."""

    @property
    def backend_name(self) -> str: ...

    def location_uri(self, key: str) -> str: ...

    def exists(self, key: str) -> bool: ...

    def list_objects(self, prefix: str) -> list[RemoteObject]: ...

    def read_bytes(self, key: str) -> bytes: ...

    def write_bytes(
        self,
        key: str,
        data: bytes,
        *,
        if_generation_match: int | None = None,
        content_type: str | None = None,
    ) -> None: ...

    def upload_file(
        self,
        local_path: Path,
        key: str,
        *,
        if_generation_match: int | None = None,
    ) -> None: ...

    def download_file(self, key: str, local_path: Path) -> None: ...

    def delete_smoke_prefix(self, prefix: str) -> int: ...


@runtime_checkable
class BulkTransferBackend(Protocol):
    """Optional fast-path for backends that support native parallel directory sync."""

    def upload_directory(self, source_dir: Path, prefix_key: str) -> None: ...

    def download_directory(self, prefix_key: str, staging_dir: Path) -> None: ...


BackendFactory = Callable[[StorageConfig], StorageBackend]
_BACKEND_FACTORIES: dict[str, BackendFactory] = {}


def register_backend(name: str, factory: BackendFactory) -> None:
    """Register a pluggable storage backend factory by lowercase name."""
    key = name.strip().lower()
    if not key or not re.fullmatch(r"[a-z0-9][a-z0-9_-]*", key):
        raise StorageConfigError(f"invalid storage backend name: {name!r}")
    _BACKEND_FACTORIES[key] = factory


def registered_backends() -> tuple[str, ...]:
    """Names of all currently registered storage backends."""
    return tuple(sorted(_BACKEND_FACTORIES))


def repository_root() -> Path:
    """Repository root resolved from `packing/`."""
    return require_project_root().parent


def parse_env_file(path: Path) -> dict[str, str]:
    """Parse a simple ``KEY=VALUE`` / ``export KEY=VALUE`` file without executing shell code."""
    values: dict[str, str] = {}
    if not path.is_file():
        return values
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        match = _ENV_LINE_RE.match(line)
        if match is None:
            continue
        key, raw_val = match.group(1), match.group(2).strip()
        if len(raw_val) >= 2 and raw_val[0] == raw_val[-1] and raw_val[0] in {"'", '"'}:
            val = raw_val[1:-1]
        else:
            val = raw_val
        values[key] = val
    return values


def _clean_credential_value(value: str | None) -> str | None:
    if value is None:
        return None
    stripped = value.strip()
    if not stripped or stripped.startswith("REPLACE_WITH_"):
        return None
    return stripped


def load_storage_config(
    repo_root: Path | None = None,
    *,
    env_file: Path | None = None,
    environ: Mapping[str, str] | None = None,
) -> StorageConfig:
    """Load pluggable storage config from `.env` + environment overrides."""
    root = repo_root.resolve() if repo_root is not None else repository_root()
    dot_env = env_file if env_file is not None else root / ".env"
    merged: dict[str, str] = parse_env_file(dot_env)
    source_env = os.environ if environ is None else environ
    merged = {**merged, **source_env}

    backend = (merged.get("SQUAREMATH_STORAGE_BACKEND") or DEFAULT_BACKEND).strip().lower()
    bucket = (merged.get("SQUAREMATH_GCS_BUCKET") or DEFAULT_GCS_BUCKET).strip()
    if not bucket or "/" in bucket:
        raise StorageConfigError(f"invalid SQUAREMATH_GCS_BUCKET: {bucket!r}")
    project_raw = _clean_credential_value(merged.get("SQUAREMATH_GCP_PROJECT"))
    region = (merged.get("SQUAREMATH_GCP_REGION") or DEFAULT_GCP_REGION).strip()
    prefix = normalize_prefix(merged.get("SQUAREMATH_GCS_PREFIX") or DEFAULT_GCS_PREFIX)

    local_root_raw = merged.get("SQUAREMATH_STORAGE_LOCAL_ROOT", "").strip()
    if local_root_raw:
        local_root_path = Path(local_root_raw)
        local_root = (
            local_root_path if local_root_path.is_absolute() else (root / local_root_path)
        ).resolve()
    else:
        local_root = (root / DEFAULT_LOCAL_SUBDIR).resolve()

    local_backend_raw = merged.get("SQUAREMATH_LOCAL_BACKEND_ROOT", "").strip()
    local_backend_root = (
        (
            Path(local_backend_raw)
            if Path(local_backend_raw).is_absolute()
            else root / local_backend_raw
        ).resolve()
        if local_backend_raw
        else None
    )

    cred_b64 = _clean_credential_value(merged.get("GCP_CREDENTIALS_BASE64"))
    cred_file_raw = _clean_credential_value(merged.get("GOOGLE_APPLICATION_CREDENTIALS"))
    cred_file = Path(cred_file_raw).expanduser().resolve() if cred_file_raw else None

    return StorageConfig(
        backend=backend,
        bucket=bucket,
        project=project_raw,
        region=region,
        prefix=prefix,
        local_root=local_root,
        local_backend_root=local_backend_root,
        credentials_base64=cred_b64,
        credentials_file=cred_file,
    )


def normalize_prefix(raw: str) -> str:
    """Validate and normalize a logical object-store prefix (no leading/trailing slashes)."""
    cleaned = raw.strip().strip("/")
    if not cleaned:
        return ""
    if "\\" in cleaned:
        raise StorageConfigError(f"backslashes are forbidden in storage prefix: {raw!r}")
    parts = cleaned.split("/")
    for part in parts:
        if part in {"", ".", ".."} or _PARTITION_SEGMENT_RE.fullmatch(part) is None:
            raise StorageConfigError(f"invalid storage prefix segment {part!r} in {raw!r}")
    return "/".join(parts)


def normalize_partition(raw: str) -> str:
    """Validate a non-empty relative partition name such as ``baselines/n-325-1024/v1``."""
    normalized = normalize_prefix(raw)
    if not normalized:
        raise StorageConfigError("partition name must be non-empty")
    return normalized


def _validate_relative_file_path(raw: str) -> str:
    if not raw or raw.startswith("/") or "\\" in raw:
        raise StorageIntegrityError(f"invalid relative file path: {raw!r}")
    posix = PurePosixPath(raw)
    if posix.is_absolute() or any(part in {"", ".", ".."} for part in posix.parts):
        raise StorageIntegrityError(f"path traversal refused: {raw!r}")
    return posix.as_posix()


def _is_forbidden_relative_path(rel_posix: str) -> str | None:
    parts = PurePosixPath(rel_posix).parts
    for part in parts:
        if part in _FORBIDDEN_EXACT_NAMES:
            return f"forbidden path component {part!r}"
        if part.startswith(".env.") and part != ".env.example":
            return f"forbidden environment file {part!r}"
        lower = part.lower()
        if lower.endswith(_FORBIDDEN_SUFFIXES):
            return f"forbidden secret/cache suffix in {part!r}"
        if lower.endswith(".json") and any(
            token in lower
            for token in ("service-account", "service_account", "credentials", "secret")
        ):
            return f"forbidden credential JSON filename {part!r}"
    return None


def _sha256_file(path: Path) -> tuple[int, str]:
    digest = hashlib.sha256()
    size = 0
    with path.open("rb") as handle:
        while chunk := handle.read(_CHUNK_BYTES):
            digest.update(chunk)
            size += len(chunk)
    return size, digest.hexdigest()


def compute_tree_sha256(entries: tuple[PartitionEntry, ...] | list[PartitionEntry]) -> str:
    """Deterministic SHA-256 over sorted ``(path, size, sha256)`` lines."""
    ordered = sorted(entries, key=lambda item: item.path)
    hasher = hashlib.sha256()
    for entry in ordered:
        hasher.update(f"{entry.path}\0{entry.size}\0{entry.sha256}\n".encode())
    return hasher.hexdigest()


def scan_local_tree(source_dir: Path) -> tuple[tuple[PartitionEntry, ...], str]:
    """Walk ``source_dir``, enforce secret/symlink guards, and hash every file."""
    root = source_dir.resolve()
    if not root.is_dir():
        raise StorageError(f"source directory does not exist: {source_dir}")
    entries: list[PartitionEntry] = []
    for dirpath, dirnames, filenames in os.walk(root, followlinks=False):
        current = Path(dirpath)
        rel_dir = current.relative_to(root)
        # Refuse symlinks or forbidden directories early.
        for dirname in sorted(dirnames):
            candidate = current / dirname
            rel_posix = (rel_dir / dirname).as_posix() if rel_dir != Path() else dirname
            if candidate.is_symlink():
                raise StorageSecretRefusalError(f"symlink directory refused: {rel_posix}")
            if reason := _is_forbidden_relative_path(rel_posix):
                raise StorageSecretRefusalError(f"{rel_posix}: {reason}")
        for filename in sorted(filenames):
            candidate = current / filename
            rel_posix = (rel_dir / filename).as_posix() if rel_dir != Path() else filename
            if candidate.is_symlink():
                raise StorageSecretRefusalError(f"symlink file refused: {rel_posix}")
            if reason := _is_forbidden_relative_path(rel_posix):
                raise StorageSecretRefusalError(f"{rel_posix}: {reason}")
            if not candidate.is_file():
                raise StorageError(f"non-regular file refused: {rel_posix}")
            size, digest = _sha256_file(candidate)
            entries.append(PartitionEntry(path=rel_posix, size=size, sha256=digest))
    if not entries:
        raise StorageError(f"refusing to push empty directory: {source_dir}")
    ordered = tuple(sorted(entries, key=lambda item: item.path))
    return ordered, compute_tree_sha256(ordered)


def _join_key(prefix: str, *parts: str) -> str:
    clean_parts = [part.strip("/") for part in (prefix, *parts) if part.strip("/")]
    return "/".join(clean_parts)


def _is_smoke_key(prefix: str, root_prefix: str) -> bool:
    expected = _join_key(root_prefix, SMOKE_PREFIX)
    norm = normalize_prefix(prefix)
    return norm == expected or norm.startswith(f"{expected}/")


class LocalFilesystemBackend:
    """Pluggable local-directory backend (for offline tests and local mirrors)."""

    def __init__(self, root: Path, bucket: str, root_prefix: str = DEFAULT_GCS_PREFIX) -> None:
        self._root = root.resolve()
        self._bucket = bucket
        self._root_prefix = normalize_prefix(root_prefix)
        (self._root / self._bucket).mkdir(parents=True, exist_ok=True)

    @property
    def backend_name(self) -> str:
        return "local"

    def _object_path(self, key: str) -> Path:
        rel = _validate_relative_file_path(key.strip("/"))
        target = (self._root / self._bucket / rel).resolve()
        base = (self._root / self._bucket).resolve()
        if base not in target.parents and target != base:
            raise StorageIntegrityError(f"key escapes backend root: {key!r}")
        return target

    def location_uri(self, key: str) -> str:
        rel = key.strip("/")
        return f"local://{self._bucket}/{rel}" if rel else f"local://{self._bucket}"

    def exists(self, key: str) -> bool:
        return self._object_path(key).is_file()

    def list_objects(self, prefix: str) -> list[RemoteObject]:
        base = (self._root / self._bucket).resolve()
        clean_prefix = prefix.strip("/")
        start = base / clean_prefix if clean_prefix else base
        results: list[RemoteObject] = []
        if start.is_file():
            rel = start.relative_to(base).as_posix()
            return [RemoteObject(key=rel, size=start.stat().st_size, generation="1")]
        if not start.is_dir():
            # Also match prefix against sibling files in parent dir if partial prefix.
            parent = start.parent
            if not parent.is_dir():
                return []
            for path in sorted(parent.rglob("*")):
                if path.is_file():
                    rel = path.relative_to(base).as_posix()
                    if rel.startswith(clean_prefix):
                        results.append(
                            RemoteObject(key=rel, size=path.stat().st_size, generation="1")
                        )
            return results
        for path in sorted(start.rglob("*")):
            if path.is_file():
                rel = path.relative_to(base).as_posix()
                results.append(RemoteObject(key=rel, size=path.stat().st_size, generation="1"))
        return results

    def read_bytes(self, key: str) -> bytes:
        path = self._object_path(key)
        if not path.is_file():
            raise StorageNotFoundError(f"object not found: {self.location_uri(key)}")
        return path.read_bytes()

    def write_bytes(
        self,
        key: str,
        data: bytes,
        *,
        if_generation_match: int | None = None,
        content_type: str | None = None,
    ) -> None:
        del content_type
        path = self._object_path(key)
        path.parent.mkdir(parents=True, exist_ok=True)
        if if_generation_match == 0:
            try:
                fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o644)
            except FileExistsError as exc:
                raise StoragePreconditionError(
                    f"create-only object already exists: {self.location_uri(key)}"
                ) from exc
            with os.fdopen(fd, "wb") as handle:
                handle.write(data)
            return
        tmp_fd, tmp_name = tempfile.mkstemp(dir=path.parent, prefix=".tmp-storage-")
        try:
            with os.fdopen(tmp_fd, "wb") as handle:
                handle.write(data)
            Path(tmp_name).replace(path)
        except BaseException:
            Path(tmp_name).unlink(missing_ok=True)
            raise

    def upload_file(
        self,
        local_path: Path,
        key: str,
        *,
        if_generation_match: int | None = None,
    ) -> None:
        self.write_bytes(key, local_path.read_bytes(), if_generation_match=if_generation_match)

    def download_file(self, key: str, local_path: Path) -> None:
        data = self.read_bytes(key)
        local_path.parent.mkdir(parents=True, exist_ok=True)
        tmp_fd, tmp_name = tempfile.mkstemp(dir=local_path.parent, prefix=".tmp-pull-")
        try:
            with os.fdopen(tmp_fd, "wb") as handle:
                handle.write(data)
            Path(tmp_name).replace(local_path)
        except BaseException:
            Path(tmp_name).unlink(missing_ok=True)
            raise

    def delete_smoke_prefix(self, prefix: str) -> int:
        if not _is_smoke_key(prefix, self._root_prefix):
            raise StorageError(
                f"refusing destructive delete outside {SMOKE_PREFIX}/: {prefix!r}"
            )
        objects = self.list_objects(prefix)
        for obj in objects:
            self._object_path(obj.key).unlink(missing_ok=True)
        target = self._root / self._bucket / prefix.strip("/")
        if target.is_dir():
            shutil.rmtree(target, ignore_errors=True)
        return len(objects)


class GcsBackend:
    """Google Cloud Storage backend using ``gcloud storage`` with isolated credentials."""

    def __init__(self, config: StorageConfig, *, gcloud_bin: str = "gcloud") -> None:
        self._config = config
        self._gcloud = gcloud_bin

    @property
    def backend_name(self) -> str:
        return "gcs"

    def location_uri(self, key: str) -> str:
        rel = key.strip("/")
        return f"gs://{self._config.bucket}/{rel}" if rel else f"gs://{self._config.bucket}"

    @contextmanager
    def _auth_env(self) -> Iterator[dict[str, str]]:
        env = dict(os.environ)
        if self._config.project:
            env["CLOUDSDK_CORE_PROJECT"] = self._config.project
        if self._config.credentials_base64:
            try:
                raw_json = base64.b64decode(self._config.credentials_base64, validate=True)
                parsed = json.loads(raw_json.decode("utf-8"))
            except (binascii.Error, UnicodeDecodeError, json.JSONDecodeError) as exc:
                raise StorageConfigError(
                    "GCP_CREDENTIALS_BASE64 is not valid base64-encoded JSON"
                ) from exc
            if not isinstance(parsed, dict) or "type" not in parsed:
                raise StorageConfigError("GCP_CREDENTIALS_BASE64 JSON lacks a 'type' field")
            with tempfile.TemporaryDirectory(prefix="sqmath-gcp-auth-") as tmpdir:
                sa_path = Path(tmpdir) / "credentials.json"
                fd = os.open(sa_path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
                with os.fdopen(fd, "wb") as handle:
                    handle.write(raw_json)
                env["CLOUDSDK_AUTH_CREDENTIAL_FILE_OVERRIDE"] = str(sa_path)
                yield env
            return
        if self._config.credentials_file is not None:
            if not self._config.credentials_file.is_file():
                raise StorageConfigError(
                    "GOOGLE_APPLICATION_CREDENTIALS file not found: "
                    f"{self._config.credentials_file}"
                )
            env["CLOUDSDK_AUTH_CREDENTIAL_FILE_OVERRIDE"] = str(self._config.credentials_file)
        yield env

    def _run(
        self, args: list[str], *, check: bool = True
    ) -> subprocess.CompletedProcess[bytes]:
        with self._auth_env() as env:
            try:
                result = subprocess.run(
                    [self._gcloud, "storage", *args],
                    env=env,
                    capture_output=True,
                    check=False,
                )
            except FileNotFoundError as exc:
                raise StorageError(f"{self._gcloud} CLI not found on PATH") from exc
        if check and result.returncode != 0:
            stderr = result.stderr.decode("utf-8", errors="replace").strip()
            lower = stderr.lower()
            if "preconditionfailed" in lower or "conditionnotmet" in lower or "412" in lower:
                raise StoragePreconditionError(stderr or "GCS precondition failed")
            if "not found" in lower or "matched no objects" in lower or "404" in lower:
                raise StorageNotFoundError(stderr or "GCS object not found")
            raise StorageError(f"gcloud storage {' '.join(args[:2])} failed: {stderr}")
        return result

    def exists(self, key: str) -> bool:
        result = self._run(["ls", self.location_uri(key)], check=False)
        if result.returncode == 0:
            return True
        stderr = result.stderr.decode("utf-8", errors="replace").lower()
        if "matched no objects" in stderr or "not found" in stderr or "404" in stderr:
            return False
        raise StorageError(f"gcloud storage ls failed: {stderr.strip()}")

    def list_objects(self, prefix: str) -> list[RemoteObject]:
        target = self.location_uri(prefix)
        result = self._run(["ls", "--json", "--recursive", target], check=False)
        if result.returncode != 0:
            stderr = result.stderr.decode("utf-8", errors="replace").lower()
            if "matched no objects" in stderr or "not found" in stderr or "404" in stderr:
                return []
            raise StorageError(f"gcloud storage ls failed: {stderr.strip()}")
        stdout = result.stdout.decode("utf-8", errors="replace").strip()
        if not stdout:
            return []
        try:
            records = json.loads(stdout)
        except json.JSONDecodeError as exc:
            raise StorageError(f"unexpected gcloud storage ls --json output: {exc}") from exc
        if not isinstance(records, list):
            return []
        objects: list[RemoteObject] = []
        bucket_url_prefix = f"gs://{self._config.bucket}/"
        for item in records:
            if not isinstance(item, dict) or item.get("type") != "cloud_object":
                continue
            metadata = item.get("metadata")
            meta_dict = metadata if isinstance(metadata, dict) else {}
            name = meta_dict.get("name")
            if not isinstance(name, str) or not name:
                url = str(item.get("url", ""))
                if not url.startswith(bucket_url_prefix):
                    continue
                name = url.removeprefix(bucket_url_prefix)
            size = int(meta_dict.get("size", 0))
            generation_raw = meta_dict.get("generation")
            generation = str(generation_raw) if generation_raw is not None else None
            objects.append(RemoteObject(key=name, size=size, generation=generation))
        return sorted(objects, key=lambda obj: obj.key)

    def read_bytes(self, key: str) -> bytes:
        result = self._run(["cat", self.location_uri(key)])
        return result.stdout

    def write_bytes(
        self,
        key: str,
        data: bytes,
        *,
        if_generation_match: int | None = None,
        content_type: str | None = None,
    ) -> None:
        with tempfile.TemporaryDirectory(prefix="sqmath-gcs-put-") as tmpdir:
            tmp_file = Path(tmpdir) / "payload"
            tmp_file.write_bytes(data)
            args = ["cp", "--quiet"]
            if if_generation_match is not None:
                args.append(f"--if-generation-match={if_generation_match}")
            if content_type:
                args.append(f"--content-type={content_type}")
            args.extend([str(tmp_file), self.location_uri(key)])
            self._run(args)

    def upload_file(
        self,
        local_path: Path,
        key: str,
        *,
        if_generation_match: int | None = None,
    ) -> None:
        args = ["cp", "--quiet"]
        if if_generation_match is not None:
            args.append(f"--if-generation-match={if_generation_match}")
        args.extend([str(local_path), self.location_uri(key)])
        self._run(args)

    def download_file(self, key: str, local_path: Path) -> None:
        local_path.parent.mkdir(parents=True, exist_ok=True)
        tmp_fd, tmp_name = tempfile.mkstemp(dir=local_path.parent, prefix=".tmp-gcs-pull-")
        os.close(tmp_fd)
        try:
            self._run(["cp", "--quiet", self.location_uri(key), tmp_name])
            Path(tmp_name).replace(local_path)
        except BaseException:
            Path(tmp_name).unlink(missing_ok=True)
            raise

    def upload_directory(self, source_dir: Path, prefix_key: str) -> None:
        """Parallel non-destructive upload of ``source_dir`` via ``gcloud storage rsync``."""
        self._run(
            [
                "rsync",
                "--recursive",
                "--no-clobber",
                "--checksums-only",
                "--quiet",
                str(source_dir),
                self.location_uri(prefix_key),
            ]
        )

    def download_directory(self, prefix_key: str, staging_dir: Path) -> None:
        """Parallel payload download into ``staging_dir`` via ``gcloud storage rsync``."""
        staging_dir.mkdir(parents=True, exist_ok=True)
        self._run(
            [
                "rsync",
                "--recursive",
                "--checksums-only",
                "--exclude=^_(claim|receipt)\\.json$",
                "--quiet",
                self.location_uri(prefix_key),
                str(staging_dir),
            ]
        )

    def delete_smoke_prefix(self, prefix: str) -> int:
        if not _is_smoke_key(prefix, self._config.prefix):
            raise StorageError(
                f"refusing destructive delete outside {SMOKE_PREFIX}/: {prefix!r}"
            )
        objects = self.list_objects(prefix)
        if not objects:
            return 0
        self._run(["rm", "--recursive", "--quiet", self.location_uri(prefix)])
        return len(objects)


def _build_local_backend(config: StorageConfig) -> StorageBackend:
    if config.local_backend_root is None:
        raise StorageConfigError(
            "SQUAREMATH_LOCAL_BACKEND_ROOT must be set when SQUAREMATH_STORAGE_BACKEND=local"
        )
    return LocalFilesystemBackend(
        root=config.local_backend_root,
        bucket=config.bucket,
        root_prefix=config.prefix,
    )


register_backend("gcs", GcsBackend)
register_backend("local", _build_local_backend)


def backend_from_config(config: StorageConfig) -> StorageBackend:
    """Instantiate the configured pluggable storage backend."""
    factory = _BACKEND_FACTORIES.get(config.backend)
    if factory is None:
        known = ", ".join(registered_backends())
        raise StorageConfigError(
            f"unknown storage backend {config.backend!r}; registered backends: {known}"
        )
    return factory(config)


def partition_key(config: StorageConfig, partition: str, *parts: str) -> str:
    """Full object key inside the bucket for ``partition`` and optional relative subpaths."""
    norm_partition = normalize_partition(partition)
    return _join_key(config.prefix, norm_partition, *parts)


def push_partition(
    backend: StorageBackend,
    config: StorageConfig,
    source_dir: Path,
    partition: str,
    *,
    producer: str = "sqpack.storage",
    description: str = "",
    dry_run: bool = False,
) -> PushResult:
    """Publish ``source_dir`` to an immutable receipted partition."""
    norm_partition = normalize_partition(partition)
    entries, tree_digest = scan_local_tree(source_dir)
    total_bytes = sum(entry.size for entry in entries)
    base_key = partition_key(config, norm_partition)
    claim_key = _join_key(base_key, CLAIM_FILENAME)
    receipt_key = _join_key(base_key, RECEIPT_FILENAME)
    location = backend.location_uri(base_key)

    if backend.exists(receipt_key):
        existing = PartitionReceipt.from_json(backend.read_bytes(receipt_key))
        if existing.tree_sha256 == tree_digest:
            return PushResult(
                status="already-synced",
                partition=norm_partition,
                location=location,
                tree_sha256=tree_digest,
                file_count=len(entries),
                total_bytes=total_bytes,
                uploaded_files=0,
            )
        raise StoragePreconditionError(
            f"sealed partition {location} already exists with "
            f"tree_sha256={existing.tree_sha256} (attempted {tree_digest}); "
            "publish under a new partition version instead"
        )

    if backend.exists(claim_key):
        existing_claim = PartitionClaim.from_json(backend.read_bytes(claim_key))
        if existing_claim.tree_sha256 != tree_digest:
            raise StoragePreconditionError(
                f"unsealed claim at {location} belongs to "
                f"tree_sha256={existing_claim.tree_sha256} (attempted {tree_digest})"
            )

    if dry_run:
        return PushResult(
            status="dry-run",
            partition=norm_partition,
            location=location,
            tree_sha256=tree_digest,
            file_count=len(entries),
            total_bytes=total_bytes,
            uploaded_files=len(entries),
        )

    now_iso = datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
    claim = PartitionClaim(
        schema=CLAIM_SCHEMA,
        partition=norm_partition,
        tree_sha256=tree_digest,
        file_count=len(entries),
        total_bytes=total_bytes,
        created_at=now_iso,
        producer=producer,
    )
    if not backend.exists(claim_key):
        backend.write_bytes(
            claim_key,
            claim.to_json(),
            if_generation_match=0,
            content_type="application/json",
        )

    existing_remote = {obj.key: obj.size for obj in backend.list_objects(base_key)}
    root = source_dir.resolve()
    missing = [
        entry
        for entry in entries
        if existing_remote.get(_join_key(base_key, entry.path)) != entry.size
    ]
    if len(missing) > 1 and isinstance(backend, BulkTransferBackend):
        backend.upload_directory(root, base_key)
        uploaded = len(missing)
    else:
        uploaded = 0
        for entry in missing:
            obj_key = _join_key(base_key, entry.path)
            backend.upload_file(root / entry.path, obj_key)
            uploaded += 1

    # Confirm every receipted payload object is present with exact size before sealing.
    verified_remote = {obj.key: obj.size for obj in backend.list_objects(base_key)}
    for entry in entries:
        obj_key = _join_key(base_key, entry.path)
        remote_size = verified_remote.get(obj_key)
        if remote_size != entry.size:
            raise StorageIntegrityError(
                f"uploaded object size mismatch for {obj_key}: "
                f"expected {entry.size}, got {remote_size}"
            )

    receipt = PartitionReceipt(
        schema=RECEIPT_SCHEMA,
        backend=backend.backend_name,
        location=location,
        partition=norm_partition,
        tree_sha256=tree_digest,
        file_count=len(entries),
        total_bytes=total_bytes,
        created_at=now_iso,
        producer=producer,
        description=description,
        files=entries,
    )
    backend.write_bytes(
        receipt_key,
        receipt.to_json(),
        if_generation_match=0,
        content_type="application/json",
    )
    return PushResult(
        status="pushed",
        partition=norm_partition,
        location=location,
        tree_sha256=tree_digest,
        file_count=len(entries),
        total_bytes=total_bytes,
        uploaded_files=uploaded,
    )


def _download_and_verify_entry(
    backend: StorageBackend,
    base_key: str,
    entry: PartitionEntry,
    target: Path,
) -> None:
    target.parent.mkdir(parents=True, exist_ok=True)
    tmp_fd, tmp_name = tempfile.mkstemp(dir=target.parent, prefix=".tmp-verify-")
    os.close(tmp_fd)
    tmp_path = Path(tmp_name)
    try:
        backend.download_file(_join_key(base_key, entry.path), tmp_path)
        got_size, got_sha = _sha256_file(tmp_path)
    except BaseException:
        tmp_path.unlink(missing_ok=True)
        raise
    if got_size != entry.size or got_sha != entry.sha256:
        tmp_path.unlink(missing_ok=True)
        raise StorageIntegrityError(
            f"integrity mismatch for {entry.path}: "
            f"expected ({entry.size}, {entry.sha256}), got ({got_size}, {got_sha})"
        )
    try:
        tmp_path.replace(target)
    except BaseException:
        tmp_path.unlink(missing_ok=True)
        raise


def pull_partition(
    backend: StorageBackend,
    config: StorageConfig,
    partition: str,
    dest_dir: Path | None = None,
    *,
    force: bool = False,
) -> PullResult:
    """Hydrate a sealed partition into ``dest_dir``, verifying every SHA-256."""
    norm_partition = normalize_partition(partition)
    base_key = partition_key(config, norm_partition)
    receipt_key = _join_key(base_key, RECEIPT_FILENAME)
    location = backend.location_uri(base_key)
    receipt = PartitionReceipt.from_json(backend.read_bytes(receipt_key))

    destination = (
        dest_dir.resolve()
        if dest_dir is not None
        else (config.local_root / norm_partition).resolve()
    )
    destination.mkdir(parents=True, exist_ok=True)

    pending: list[tuple[PartitionEntry, Path]] = []
    skipped = 0
    for entry in receipt.files:
        target = (destination / entry.path).resolve()
        if destination not in target.parents:
            raise StorageIntegrityError(f"receipt path escapes destination: {entry.path!r}")
        if target.is_file():
            local_size, local_sha = _sha256_file(target)
            if local_size == entry.size and local_sha == entry.sha256:
                skipped += 1
                continue
            if not force:
                raise StoragePreconditionError(
                    f"refusing to overwrite modified local file {target} without --force"
                )
        pending.append((entry, target))

    downloaded = 0
    if len(pending) > 1 and isinstance(backend, BulkTransferBackend):
        with tempfile.TemporaryDirectory(
            prefix="sqmath-pull-stage-", dir=destination
        ) as tmp_stage:
            stage_root = Path(tmp_stage)
            backend.download_directory(base_key, stage_root)
            for entry, target in pending:
                staged = (stage_root / entry.path).resolve()
                if not staged.is_file():
                    raise StorageIntegrityError(
                        f"missing downloaded file in stage: {entry.path}"
                    )
                got_size, got_sha = _sha256_file(staged)
                if got_size != entry.size or got_sha != entry.sha256:
                    raise StorageIntegrityError(
                        f"integrity mismatch for {entry.path}: "
                        f"expected ({entry.size}, {entry.sha256}), got ({got_size}, {got_sha})"
                    )
                target.parent.mkdir(parents=True, exist_ok=True)
                staged.replace(target)
                downloaded += 1
    else:
        for entry, target in pending:
            _download_and_verify_entry(backend, base_key, entry, target)
            downloaded += 1

    return PullResult(
        status="already-current" if downloaded == 0 else "pulled",
        partition=norm_partition,
        location=location,
        destination=destination,
        tree_sha256=receipt.tree_sha256,
        file_count=receipt.file_count,
        total_bytes=receipt.total_bytes,
        downloaded_files=downloaded,
        skipped_files=skipped,
    )


def verify_partition(
    backend: StorageBackend,
    config: StorageConfig,
    partition: str,
    *,
    full_hash: bool = False,
) -> VerifyResult:
    """Verify a sealed partition's receipt against the remote objects."""
    norm_partition = normalize_partition(partition)
    base_key = partition_key(config, norm_partition)
    receipt_key = _join_key(base_key, RECEIPT_FILENAME)
    location = backend.location_uri(base_key)
    receipt = PartitionReceipt.from_json(backend.read_bytes(receipt_key))

    remote_sizes = {obj.key: obj.size for obj in backend.list_objects(base_key)}
    problems: list[str] = []
    for entry in receipt.files:
        obj_key = _join_key(base_key, entry.path)
        got_size = remote_sizes.get(obj_key)
        if got_size is None:
            problems.append(f"missing remote object: {entry.path}")
            continue
        if got_size != entry.size:
            problems.append(
                f"size mismatch for {entry.path}: expected {entry.size}, got {got_size}"
            )
            continue
        if full_hash:
            data = backend.read_bytes(obj_key)
            got_sha = hashlib.sha256(data).hexdigest()
            if got_sha != entry.sha256:
                problems.append(
                    f"sha256 mismatch for {entry.path}: expected {entry.sha256}, got {got_sha}"
                )

    return VerifyResult(
        partition=norm_partition,
        location=location,
        tree_sha256=receipt.tree_sha256,
        file_count=receipt.file_count,
        total_bytes=receipt.total_bytes,
        checked_bytes=full_hash,
        problems=tuple(problems),
    )


def list_partitions(
    backend: StorageBackend,
    config: StorageConfig,
    prefix: str = "",
) -> list[str]:
    """List sealed partition names under ``prefix`` (identified by ``_receipt.json``)."""
    search_key = (
        _join_key(config.prefix, normalize_prefix(prefix))
        if prefix.strip("/")
        else config.prefix
    )
    root_prefix = f"{config.prefix}/" if config.prefix else ""
    suffix = f"/{RECEIPT_FILENAME}"
    partitions: list[str] = []
    for obj in backend.list_objects(search_key):
        if obj.key.endswith(suffix):
            rel = obj.key.removeprefix(root_prefix).removesuffix(suffix)
            partitions.append(rel)
    return sorted(set(partitions))


def cat_object(backend: StorageBackend, config: StorageConfig, rel_path: str) -> bytes:
    """Read one remote object's bytes relative to ``config.prefix``."""
    clean = _validate_relative_file_path(rel_path.strip("/"))
    return backend.read_bytes(_join_key(config.prefix, clean))


def run_smoke_test(backend: StorageBackend, config: StorageConfig) -> SmokeTestResult:
    """Run a non-destructive push/idempotency/conflict/verify/cat/pull/cleanup cycle."""
    stamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ")
    nonce = secrets.token_hex(4)
    partition = f"{SMOKE_PREFIX}/e2e-{stamp}-{nonce}"
    base_key = partition_key(config, partition)
    location = backend.location_uri(base_key)

    with tempfile.TemporaryDirectory(prefix="sqmath-storage-smoke-") as tmpdir:
        tmp_root = Path(tmpdir)
        src = tmp_root / "src"
        (src / "nested").mkdir(parents=True)
        hello_bytes = f"squaremath storage smoke test {stamp} {nonce}\n".encode()
        binary_bytes = bytes(range(256)) * 4
        (src / "hello.txt").write_bytes(hello_bytes)
        (src / "nested" / "sample.bin").write_bytes(binary_bytes)

        first = push_partition(
            backend,
            config,
            src,
            partition,
            producer="sqpack.storage.smoke_test",
            description="Ephemeral end-to-end backend smoke test",
        )
        second = push_partition(
            backend,
            config,
            src,
            partition,
            producer="sqpack.storage.smoke_test",
            description="Ephemeral end-to-end backend smoke test",
        )

        # Mutate a copy and confirm immutable conflict refusal.
        mutated = tmp_root / "mutated"
        shutil.copytree(src, mutated)
        (mutated / "hello.txt").write_bytes(hello_bytes + b"mutated\n")
        conflict_refused = False
        try:
            push_partition(
                backend, config, mutated, partition, producer="sqpack.storage.smoke_test"
            )
        except StoragePreconditionError:
            conflict_refused = True

        verification = verify_partition(backend, config, partition, full_hash=True)
        catted = cat_object(backend, config, f"{partition}/hello.txt")
        cat_matched = catted == hello_bytes

        pulled_dir = tmp_root / "pulled"
        pull_res = pull_partition(backend, config, partition, dest_dir=pulled_dir)
        pull_matched = (
            pull_res.status == "pulled"
            and (pulled_dir / "hello.txt").read_bytes() == hello_bytes
            and (pulled_dir / "nested" / "sample.bin").read_bytes() == binary_bytes
        )

        cleaned = backend.delete_smoke_prefix(base_key)

    return SmokeTestResult(
        backend=backend.backend_name,
        location=location,
        smoke_partition=partition,
        push_status=first.status,
        idempotent_status=second.status,
        conflict_refused=conflict_refused,
        verify_ok=verification.ok,
        cat_matched=cat_matched,
        pull_matched=pull_matched,
        cleaned_objects=cleaned,
    )
