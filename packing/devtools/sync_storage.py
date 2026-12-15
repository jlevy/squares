#!/usr/bin/env python3
"""Sync immutable, receipted bulk-data partitions with pluggable object storage (OR-18).

Reads backend configuration from `.env` (gitignored; see `.env.example`) plus
process environment overrides, and dispatches through `sqpack.storage`.

Usage, from `packing/`::

    uv run --frozen --all-extras --group dev python -m devtools.sync_storage status
    uv run --frozen --all-extras --group dev python -m devtools.sync_storage smoke-test
    uv run --frozen --all-extras --group dev python -m devtools.sync_storage push \\
        LOCAL_DIR PARTITION [--description TEXT] [--dry-run]
    uv run --frozen --all-extras --group dev python -m devtools.sync_storage pull \\
        PARTITION [DEST_DIR] [--force]
    uv run --frozen --all-extras --group dev python -m devtools.sync_storage verify \\
        PARTITION [--full]
    uv run --frozen --all-extras --group dev python -m devtools.sync_storage list [PREFIX]
    uv run --frozen --all-extras --group dev python -m devtools.sync_storage cat REL_PATH
"""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import replace
from pathlib import Path

from sqpack.storage import (
    StorageBackend,
    StorageConfig,
    StorageError,
    backend_from_config,
    cat_object,
    list_partitions,
    load_storage_config,
    normalize_prefix,
    pull_partition,
    push_partition,
    registered_backends,
    repository_root,
    run_smoke_test,
    verify_partition,
)


def _mib(size: int) -> str:
    if size >= 1024 * 1024:
        return f"{size / (1024 * 1024):.2f} MiB"
    if size >= 1024:
        return f"{size / 1024:.1f} KiB"
    return f"{size} B"


def _apply_overrides(config: StorageConfig, args: argparse.Namespace) -> StorageConfig:
    updated = config
    if args.backend:
        updated = replace(updated, backend=str(args.backend).strip().lower())
    if args.bucket:
        updated = replace(updated, bucket=str(args.bucket).strip())
    if args.prefix is not None:
        updated = replace(updated, prefix=normalize_prefix(str(args.prefix)))
    if args.local_backend_root is not None:
        updated = replace(updated, local_backend_root=Path(args.local_backend_root).resolve())
    return updated


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=(__doc__ or "").split("\n\n")[0])
    parser.add_argument(
        "--env-file",
        type=Path,
        default=None,
        help="Path to .env file (defaults to <repo>/.env).",
    )
    parser.add_argument(
        "--backend",
        default=None,
        help=f"Override storage backend ({', '.join(registered_backends())}).",
    )
    parser.add_argument("--bucket", default=None, help="Override target bucket name.")
    parser.add_argument("--prefix", default=None, help="Override root object prefix.")
    parser.add_argument(
        "--local-backend-root",
        type=Path,
        default=None,
        help="Root directory when using --backend local.",
    )
    parser.add_argument(
        "--json", action="store_true", help="Emit machine-readable JSON output."
    )

    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("status", help="Show resolved storage backend configuration (redacted).")
    sub.add_parser(
        "smoke-test",
        help="Run an end-to-end push/idempotency/conflict/verify/cat/pull/cleanup check.",
    )

    push_cmd = sub.add_parser("push", help="Push a local directory to an immutable partition.")
    push_cmd.add_argument("source", type=Path, help="Local directory to upload.")
    push_cmd.add_argument(
        "partition", help="Logical partition path, e.g. baselines/n-325-1024/v1."
    )
    push_cmd.add_argument("--producer", default="devtools.sync_storage", help="Producer label.")
    push_cmd.add_argument("--description", default="", help="Human-readable partition summary.")
    push_cmd.add_argument(
        "--dry-run", action="store_true", help="Plan without transferring bytes."
    )

    pull_cmd = sub.add_parser("pull", help="Hydrate a sealed partition and verify SHA-256.")
    pull_cmd.add_argument("partition", help="Logical partition path to download.")
    pull_cmd.add_argument(
        "destination",
        type=Path,
        nargs="?",
        default=None,
        help="Local destination directory (defaults to <local_root>/<partition>).",
    )
    pull_cmd.add_argument(
        "--force",
        action="store_true",
        help="Overwrite locally modified files whose SHA-256 differs from the receipt.",
    )

    verify_cmd = sub.add_parser(
        "verify", help="Verify a sealed remote partition against its receipt."
    )
    verify_cmd.add_argument("partition", help="Logical partition path to verify.")
    verify_cmd.add_argument(
        "--full",
        action="store_true",
        help="Download and re-hash every remote object byte-for-byte.",
    )

    list_cmd = sub.add_parser("list", help="List sealed partitions under an optional prefix.")
    list_cmd.add_argument("subprefix", nargs="?", default="", help="Optional partition prefix.")

    cat_cmd = sub.add_parser("cat", help="Print a remote object to stdout.")
    cat_cmd.add_argument("rel_path", help="Object path relative to the root prefix.")

    return parser


def _dispatch(args: argparse.Namespace, config: StorageConfig) -> int:
    if args.command == "status":
        auth_mode = (
            "base64-service-account"
            if config.credentials_base64
            else (
                f"file:{config.credentials_file}" if config.credentials_file else "ambient-adc"
            )
        )
        payload = {
            "backend": config.backend,
            "registered_backends": list(registered_backends()),
            "bucket": config.bucket,
            "project": config.project,
            "region": config.region,
            "prefix": config.prefix,
            "local_root": str(config.local_root),
            "auth_mode": auth_mode,
        }
        if args.json:
            print(json.dumps(payload, indent=2, sort_keys=True))
        else:
            for key, value in payload.items():
                print(f"{key:20s}: {value}")
        return 0

    backend = backend_from_config(config)

    if args.command == "smoke-test":
        res = run_smoke_test(backend, config)
        payload = {
            "ok": res.ok,
            "backend": res.backend,
            "location": res.location,
            "smoke_partition": res.smoke_partition,
            "push_status": res.push_status,
            "idempotent_status": res.idempotent_status,
            "conflict_refused": res.conflict_refused,
            "verify_ok": res.verify_ok,
            "cat_matched": res.cat_matched,
            "pull_matched": res.pull_matched,
            "cleaned_objects": res.cleaned_objects,
        }
        if args.json:
            print(json.dumps(payload, indent=2, sort_keys=True))
        else:
            state = "PASS" if res.ok else "FAIL"
            print(
                f"smoke-test {state} ({res.backend} -> {res.location}): "
                f"push={res.push_status}, idempotent={res.idempotent_status}, "
                f"conflict_refused={res.conflict_refused}, verify={res.verify_ok}, "
                f"cat={res.cat_matched}, pull={res.pull_matched}, "
                f"cleaned={res.cleaned_objects}"
            )
        return 0 if res.ok else 1

    if args.command == "push":
        res = push_partition(
            backend,
            config,
            args.source,
            args.partition,
            producer=args.producer,
            description=args.description,
            dry_run=args.dry_run,
        )
        payload = {
            "status": res.status,
            "partition": res.partition,
            "location": res.location,
            "tree_sha256": res.tree_sha256,
            "file_count": res.file_count,
            "total_bytes": res.total_bytes,
            "uploaded_files": res.uploaded_files,
        }
        if args.json:
            print(json.dumps(payload, indent=2, sort_keys=True))
        else:
            print(
                f"{res.status:14s} {res.location} "
                f"({res.file_count} files, {_mib(res.total_bytes)}, "
                f"uploaded={res.uploaded_files}, tree_sha256={res.tree_sha256[:16]}...)"
            )
        return 0

    if args.command == "pull":
        res = pull_partition(
            backend,
            config,
            args.partition,
            dest_dir=args.destination,
            force=args.force,
        )
        payload = {
            "status": res.status,
            "partition": res.partition,
            "location": res.location,
            "destination": str(res.destination),
            "tree_sha256": res.tree_sha256,
            "file_count": res.file_count,
            "total_bytes": res.total_bytes,
            "downloaded_files": res.downloaded_files,
            "skipped_files": res.skipped_files,
        }
        if args.json:
            print(json.dumps(payload, indent=2, sort_keys=True))
        else:
            print(
                f"{res.status:15s} {res.location} -> {res.destination} "
                f"({res.file_count} files, {_mib(res.total_bytes)}, "
                f"downloaded={res.downloaded_files}, skipped={res.skipped_files})"
            )
        return 0

    return _dispatch_read(args, backend, config)


def _dispatch_read(
    args: argparse.Namespace,
    backend: StorageBackend,
    config: StorageConfig,
) -> int:
    if args.command == "verify":
        res = verify_partition(backend, config, args.partition, full_hash=args.full)
        payload = {
            "ok": res.ok,
            "partition": res.partition,
            "location": res.location,
            "tree_sha256": res.tree_sha256,
            "file_count": res.file_count,
            "total_bytes": res.total_bytes,
            "checked_bytes": res.checked_bytes,
            "problems": list(res.problems),
        }
        if args.json:
            print(json.dumps(payload, indent=2, sort_keys=True))
        elif res.ok:
            mode = "full-sha256" if res.checked_bytes else "size-check"
            print(
                f"verified ({mode}) {res.location} "
                f"({res.file_count} files, {_mib(res.total_bytes)}, "
                f"tree_sha256={res.tree_sha256[:16]}...)"
            )
        else:
            for problem in res.problems:
                print(f"FAIL {res.location}: {problem}", file=sys.stderr)
        return 0 if res.ok else 1

    if args.command == "list":
        partitions = list_partitions(backend, config, prefix=args.subprefix)
        if args.json:
            print(json.dumps({"partitions": partitions}, indent=2))
        else:
            for name in partitions:
                print(name)
        return 0

    if args.command == "cat":
        data = cat_object(backend, config, args.rel_path)
        sys.stdout.buffer.write(data)
        return 0

    raise StorageError(f"unknown command: {args.command}")


def main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)
    try:
        repo = repository_root()
        config = _apply_overrides(load_storage_config(repo, env_file=args.env_file), args)
        return _dispatch(args, config)
    except StorageError as exc:
        print(f"storage error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
