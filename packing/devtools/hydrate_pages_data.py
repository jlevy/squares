#!/usr/bin/env python3
"""Hydrate SHA-256-pinned object-storage partitions for static site builds.

Reads ``packing/storage/published-partitions.yaml``, fetches each partition's sealed
``_receipt.json`` over anonymous HTTPS (or from ``--local-root`` for offline builds),
verifies the recomputed ``tree_sha256`` against the Git-pinned digest, and verifies every
downloaded file's exact byte size and SHA-256 before installing it atomically.

This is strictly a build-time dependency: the resulting files are copied into the static
GitHub Pages bundle by ``devtools.render_overview`` so the deployed website makes zero
runtime requests to object storage.

Usage, from ``packing/``:
    uv run --frozen --group dev python -m devtools.hydrate_pages_data --output DIR
    uv run --frozen --group dev python -m devtools.hydrate_pages_data --output DIR --check
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path, PurePosixPath
from typing import Any

from sqpack.storage import PartitionEntry, compute_tree_sha256, normalize_partition
from sqpack.yamlio import safe_load

PACKING = Path(__file__).resolve().parents[1]
DEFAULT_MANIFEST = PACKING / "storage" / "published-partitions.yaml"
DEFAULT_OUTPUT = PACKING / "storage" / "local" / "pages-build-cache"
BASE_URL_ENV = "SQUAREMATH_PUBLIC_STORAGE_BASE_URL"
DEFAULT_TIMEOUT = 30.0
DEFAULT_RETRIES = 4
USER_AGENT = "squares-pages-hydrator/1.0"
_CHUNK_BYTES = 1024 * 1024


class HydrationError(RuntimeError):
    """Raised when a pinned partition manifest, receipt, or payload fails verification."""


@dataclass(frozen=True)
class PartitionPin:
    """One pinned object-storage partition required by the static site build."""

    name: str
    partition: str
    tree_sha256: str
    target: str
    files: tuple[str, ...] | None = None


@dataclass(frozen=True)
class PublishedManifest:
    """Parsed ``published-partitions.yaml`` manifest."""

    version: int
    base_url: str
    partitions: tuple[PartitionPin, ...]


def _safe_relpath(raw: str, *, label: str) -> str:
    if not raw or raw.startswith("/") or "\\" in raw or "\x00" in raw:
        raise HydrationError(f"{label}: invalid relative path {raw!r}")
    parts = PurePosixPath(raw).parts
    if any(part in ("", ".", "..") for part in parts):
        raise HydrationError(f"{label}: path escapes root: {raw!r}")
    normalized = PurePosixPath(*parts).as_posix()
    if normalized != raw:
        raise HydrationError(f"{label}: non-canonical path {raw!r}")
    return normalized


def _validate_sha256(value: object, *, label: str) -> str:
    if not isinstance(value, str) or len(value) != 64:
        raise HydrationError(f"{label}: expected 64-char hex sha256, got {value!r}")
    try:
        int(value, 16)
    except ValueError as exc:
        raise HydrationError(f"{label}: non-hex sha256 {value!r}") from exc
    return value.lower()


def load_manifest(path: Path = DEFAULT_MANIFEST) -> PublishedManifest:
    """Load and validate ``published-partitions.yaml``."""
    raw = safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(raw, dict):
        raise HydrationError(f"{path}: expected YAML mapping")
    version = raw.get("version")
    if version != 1:
        raise HydrationError(f"{path}: unsupported manifest version {version!r}")
    base_url = raw.get("base_url")
    if not isinstance(base_url, str) or not base_url.startswith(("https://", "http://")):
        raise HydrationError(f"{path}: invalid base_url {base_url!r}")
    raw_partitions = raw.get("partitions")
    if not isinstance(raw_partitions, dict) or not raw_partitions:
        raise HydrationError(f"{path}: partitions mapping must be nonempty")
    pins: list[PartitionPin] = []
    for name, spec in raw_partitions.items():
        if not isinstance(name, str) or not isinstance(spec, dict):
            raise HydrationError(f"{path}: invalid partition entry {name!r}")
        partition = normalize_partition(str(spec.get("partition", "")))
        tree_sha256 = _validate_sha256(spec.get("tree_sha256"), label=f"{name}.tree_sha256")
        target = _safe_relpath(str(spec.get("target", "")), label=f"{name}.target")
        raw_files = spec.get("files")
        files: tuple[str, ...] | None = None
        if raw_files is not None:
            if not isinstance(raw_files, list) or not raw_files:
                raise HydrationError(f"{name}.files: expected nonempty list")
            files = tuple(_safe_relpath(str(item), label=f"{name}.files") for item in raw_files)
        pins.append(
            PartitionPin(
                name=name,
                partition=partition,
                tree_sha256=tree_sha256,
                target=target,
                files=files,
            )
        )
    return PublishedManifest(
        version=version,
        base_url=base_url.rstrip("/"),
        partitions=tuple(pins),
    )


def _sha256_file(path: Path) -> tuple[int, str]:
    hasher = hashlib.sha256()
    size = 0
    with path.open("rb") as handle:
        while chunk := handle.read(_CHUNK_BYTES):
            size += len(chunk)
            hasher.update(chunk)
    return size, hasher.hexdigest()


def _object_url(base_url: str, partition: str, rel_path: str) -> str:
    encoded = "/".join(
        urllib.parse.quote(part, safe="")
        for part in (*partition.split("/"), *rel_path.split("/"))
    )
    return f"{base_url.rstrip('/')}/{encoded}"


def _fetch_bytes(
    *,
    partition: str,
    rel_path: str,
    base_url: str,
    local_root: Path | None,
    timeout: float,
    retries: int,
) -> bytes:
    if local_root is not None:
        source = local_root / partition / rel_path
        if not source.is_file():
            raise HydrationError(f"missing local object: {source}")
        return source.read_bytes()
    url = _object_url(base_url, partition, rel_path)
    last_error: Exception | None = None
    for attempt in range(retries):
        request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
        try:
            with urllib.request.urlopen(request, timeout=timeout) as response:
                return response.read()
        except urllib.error.HTTPError as exc:
            last_error = exc
            if exc.code < 500 and exc.code != 429:
                raise HydrationError(f"HTTP {exc.code} fetching {url}: {exc.reason}") from exc
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            last_error = exc
        if attempt + 1 < retries:
            time.sleep(min(2.0**attempt, 8.0))
    raise HydrationError(f"failed fetching {url} after {retries} attempts: {last_error}")


def _parse_and_verify_receipt(pin: PartitionPin, raw: bytes) -> dict[str, PartitionEntry]:
    try:
        doc: Any = json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise HydrationError(f"{pin.name}: malformed _receipt.json: {exc}") from exc
    if not isinstance(doc, dict) or not isinstance(doc.get("files"), list):
        raise HydrationError(f"{pin.name}: _receipt.json missing files list")
    if doc.get("partition") != pin.partition:
        raise HydrationError(
            f"{pin.name}: receipt partition {doc.get('partition')!r} != {pin.partition!r}"
        )
    entries: list[PartitionEntry] = []
    by_path: dict[str, PartitionEntry] = {}
    for item in doc["files"]:
        if not isinstance(item, dict):
            raise HydrationError(f"{pin.name}: invalid file entry in _receipt.json")
        rel_path = _safe_relpath(str(item.get("path", "")), label=f"{pin.name}.receipt")
        size = item.get("size")
        if not isinstance(size, int) or isinstance(size, bool) or size < 0:
            raise HydrationError(f"{pin.name}: invalid size for {rel_path}: {size!r}")
        digest = _validate_sha256(item.get("sha256"), label=f"{pin.name}:{rel_path}")
        entry = PartitionEntry(path=rel_path, size=size, sha256=digest)
        if rel_path in by_path:
            raise HydrationError(f"{pin.name}: duplicate receipt entry {rel_path}")
        by_path[rel_path] = entry
        entries.append(entry)
    computed_tree = compute_tree_sha256(entries)
    receipt_tree = _validate_sha256(doc.get("tree_sha256"), label=f"{pin.name}.receipt.tree")
    if computed_tree != receipt_tree:
        raise HydrationError(
            f"{pin.name}: receipt tree_sha256 mismatch "
            f"(computed {computed_tree}, receipt {receipt_tree})"
        )
    if computed_tree != pin.tree_sha256:
        raise HydrationError(
            f"{pin.name}: pinned tree_sha256 mismatch "
            f"(expected {pin.tree_sha256}, observed {computed_tree})"
        )
    return by_path


def _write_atomic(destination: Path, data: bytes) -> None:
    destination.parent.mkdir(parents=True, exist_ok=True)
    tmp = destination.with_name(f".{destination.name}.{os.getpid()}.tmp")
    try:
        tmp.write_bytes(data)
        tmp.replace(destination)
    except Exception:
        tmp.unlink(missing_ok=True)
        raise


def hydrate(
    output: Path,
    *,
    manifest_path: Path = DEFAULT_MANIFEST,
    base_url: str | None = None,
    local_root: Path | None = None,
    check_only: bool = False,
    timeout: float = DEFAULT_TIMEOUT,
    retries: int = DEFAULT_RETRIES,
) -> dict[str, list[Path]]:
    """Hydrate (or verify with ``check_only=True``) every pinned partition into ``output``."""
    manifest = load_manifest(manifest_path)
    effective_base_url = (base_url or os.environ.get(BASE_URL_ENV) or manifest.base_url).rstrip(
        "/"
    )
    resolved_output = output.resolve()
    installed: dict[str, list[Path]] = {}
    for pin in manifest.partitions:
        receipt_bytes = _fetch_bytes(
            partition=pin.partition,
            rel_path="_receipt.json",
            base_url=effective_base_url,
            local_root=local_root,
            timeout=timeout,
            retries=retries,
        )
        by_path = _parse_and_verify_receipt(pin, receipt_bytes)
        selected = pin.files if pin.files is not None else tuple(sorted(by_path))
        paths: list[Path] = []
        for rel_path in selected:
            entry = by_path.get(rel_path)
            if entry is None:
                raise HydrationError(
                    f"{pin.name}: declared file {rel_path!r} absent from "
                    f"{pin.partition}/_receipt.json"
                )
            dest = resolved_output / pin.target / rel_path
            if dest.is_file():
                actual_size, actual_sha = _sha256_file(dest)
                if actual_size == entry.size and actual_sha == entry.sha256:
                    paths.append(dest)
                    continue
                if check_only:
                    raise HydrationError(
                        f"{pin.name}: stale/corrupt file {dest} "
                        f"(expected {entry.size} B / {entry.sha256}, "
                        f"found {actual_size} B / {actual_sha})"
                    )
            elif check_only:
                raise HydrationError(f"{pin.name}: missing hydrated file {dest}")

            payload = _fetch_bytes(
                partition=pin.partition,
                rel_path=rel_path,
                base_url=effective_base_url,
                local_root=local_root,
                timeout=timeout,
                retries=retries,
            )
            actual_sha = hashlib.sha256(payload).hexdigest()
            if len(payload) != entry.size or actual_sha != entry.sha256:
                raise HydrationError(
                    f"{pin.name}: payload digest mismatch for {rel_path} "
                    f"(expected {entry.size} B / {entry.sha256}, "
                    f"got {len(payload)} B / {actual_sha})"
                )
            _write_atomic(dest, payload)
            paths.append(dest)
        installed[pin.name] = paths
    return installed


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--manifest",
        type=Path,
        default=DEFAULT_MANIFEST,
        help=f"pinned partition manifest YAML (default: {DEFAULT_MANIFEST})",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=DEFAULT_OUTPUT,
        help=f"destination root directory (default: {DEFAULT_OUTPUT})",
    )
    parser.add_argument(
        "--base-url",
        default=None,
        help=f"override public storage HTTPS base URL (or set {BASE_URL_ENV})",
    )
    parser.add_argument(
        "--local-root",
        type=Path,
        default=None,
        help="read partitions from a local directory mirror instead of HTTPS",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="verify existing files under --output against pinned receipts without downloading",
    )
    parser.add_argument(
        "--timeout",
        type=float,
        default=DEFAULT_TIMEOUT,
        help=f"per-request HTTP timeout in seconds (default: {DEFAULT_TIMEOUT})",
    )
    args = parser.parse_args(argv)
    try:
        installed = hydrate(
            args.output,
            manifest_path=args.manifest,
            base_url=args.base_url,
            local_root=args.local_root,
            check_only=args.check,
            timeout=args.timeout,
        )
    except HydrationError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    total_files = sum(len(items) for items in installed.values())
    total_bytes = sum(path.stat().st_size for items in installed.values() for path in items)
    verb = "verified" if args.check else "hydrated"
    print(
        f"{verb} {total_files} files across {len(installed)} pinned partitions "
        f"({total_bytes:,} bytes) in {args.output.resolve()}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
