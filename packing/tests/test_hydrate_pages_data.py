"""Tests for SHA-256-pinned build-time hydration of published object-storage partitions."""

from __future__ import annotations

import functools
import hashlib
import http.server
import json
import threading
from pathlib import Path

import pytest
import yaml

from devtools import hydrate_pages_data
from sqpack.storage import PartitionEntry, compute_tree_sha256


def _write_partition(root: Path, partition: str, files: dict[str, bytes]) -> str:
    part_dir = root / partition
    part_dir.mkdir(parents=True, exist_ok=True)
    entries: list[PartitionEntry] = []
    for rel_path, data in sorted(files.items()):
        target = part_dir / rel_path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
        entries.append(
            PartitionEntry(
                path=rel_path,
                size=len(data),
                sha256=hashlib.sha256(data).hexdigest(),
            )
        )
    tree = compute_tree_sha256(entries)
    receipt = {
        "schema": "squaremath.storage:PartitionReceipt/v1",
        "partition": partition,
        "file_count": len(entries),
        "total_bytes": sum(entry.size for entry in entries),
        "tree_sha256": tree,
        "files": [
            {"path": entry.path, "size": entry.size, "sha256": entry.sha256}
            for entry in entries
        ],
    }
    (part_dir / "_receipt.json").write_text(json.dumps(receipt), encoding="utf-8")
    return tree


def _write_manifest(
    path: Path, *, base_url: str, partitions: dict[str, dict[str, object]]
) -> None:
    path.write_text(
        yaml.safe_dump({"version": 1, "base_url": base_url, "partitions": partitions}),
        encoding="utf-8",
    )


def test_default_manifest_parses_and_pins_expected_partitions() -> None:
    manifest = hydrate_pages_data.load_manifest()
    assert manifest.version == 1
    assert manifest.base_url.startswith("https://")
    by_name = {pin.name: pin for pin in manifest.partitions}
    assert set(by_name) == {
        "pose_bundle",
        "poster_1024",
        "witness_manifest",
        "regularized_manifest",
    }
    assert by_name["witness_manifest"].files == ("manifest.json",)
    assert by_name["regularized_manifest"].files == ("regularization-manifest.json",)


def test_hydrate_over_http_verifies_tree_and_selective_files(tmp_path: Path) -> None:
    store = tmp_path / "remote"
    bundle_tree = _write_partition(
        store,
        "corpus/pose-bundles/v1",
        {"meta.json": b'{"max_n": 1024}', "poses-1-324.bin": b"SQPB1"},
    )
    witness_tree = _write_partition(
        store,
        "corpus/witnesses/v1",
        {"manifest.json": b'{"count": 700}', "n-0325.yaml": b"huge witness"},
    )

    class QuietHandler(http.server.SimpleHTTPRequestHandler):
        def log_message(self, format: str, *args: object) -> None:  # noqa: A002
            del format, args

    handler = functools.partial(QuietHandler, directory=str(store))
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    port = server.server_address[1]
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        manifest_path = tmp_path / "published-partitions.yaml"
        _write_manifest(
            manifest_path,
            base_url=f"http://127.0.0.1:{port}",
            partitions={
                "pose_bundle": {
                    "partition": "corpus/pose-bundles/v1",
                    "tree_sha256": bundle_tree,
                    "target": "pose-bundle",
                },
                "witness_manifest": {
                    "partition": "corpus/witnesses/v1",
                    "tree_sha256": witness_tree,
                    "target": "manifests",
                    "files": ["manifest.json"],
                },
            },
        )
        out = tmp_path / "out"
        installed = hydrate_pages_data.hydrate(out, manifest_path=manifest_path)
        assert len(installed["pose_bundle"]) == 2
        assert len(installed["witness_manifest"]) == 1
        assert (out / "pose-bundle" / "meta.json").read_bytes() == b'{"max_n": 1024}'
        assert (out / "manifests" / "manifest.json").read_bytes() == b'{"count": 700}'
        assert not (out / "manifests" / "n-0325.yaml").exists()

        # Check-only mode passes on verified tree.
        assert (
            hydrate_pages_data.main(
                ["--manifest", str(manifest_path), "--output", str(out), "--check"]
            )
            == 0
        )

        # Corrupting a local file fails --check, and full hydrate repairs it.
        (out / "manifests" / "manifest.json").write_bytes(b"tampered")
        with pytest.raises(hydrate_pages_data.HydrationError, match="stale/corrupt"):
            hydrate_pages_data.hydrate(out, manifest_path=manifest_path, check_only=True)
        hydrate_pages_data.hydrate(out, manifest_path=manifest_path)
        assert (out / "manifests" / "manifest.json").read_bytes() == b'{"count": 700}'
    finally:
        server.shutdown()
        server.server_close()


def test_hydrate_refuses_pinned_tree_or_payload_tampering(tmp_path: Path) -> None:
    store = tmp_path / "remote"
    good_tree = _write_partition(store, "posters/v1", {"poster.pdf": b"%PDF-1.7\n"})
    manifest_path = tmp_path / "published-partitions.yaml"
    _write_manifest(
        manifest_path,
        base_url="https://example.invalid/unused",
        partitions={
            "poster": {
                "partition": "posters/v1",
                "tree_sha256": "0" * 64,
                "target": "poster",
            }
        },
    )
    with pytest.raises(hydrate_pages_data.HydrationError, match="pinned tree_sha256 mismatch"):
        hydrate_pages_data.hydrate(
            tmp_path / "out-bad-tree", manifest_path=manifest_path, local_root=store
        )

    _write_manifest(
        manifest_path,
        base_url="https://example.invalid/unused",
        partitions={
            "poster": {
                "partition": "posters/v1",
                "tree_sha256": good_tree,
                "target": "poster",
            }
        },
    )
    # Tamper payload bytes while keeping receipt unchanged.
    (store / "posters/v1/poster.pdf").write_bytes(b"%PDF-1.7\ntampered")
    with pytest.raises(hydrate_pages_data.HydrationError, match="payload digest mismatch"):
        hydrate_pages_data.hydrate(
            tmp_path / "out-bad-payload", manifest_path=manifest_path, local_root=store
        )
