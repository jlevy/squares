"""Inventory source commit, file sizes, bulk archives, and SHA-256 digests for issue #1130."""

from __future__ import annotations

import hashlib
import json
import subprocess
import zipfile
from pathlib import Path

SOURCE_REPO = Path("/Volumes/spud-ext3/squares-intake-2026-12-06/sources/wlo2-1130")
OUT_JSON = Path(
    "/Volumes/spud-ext3/squares-intake-2026-12-06/staging/review-1130/"
    "packing/resources/web/wlo2-n27-1130-review-2026-12-06/out/inventory.json"
)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        while chunk := f.read(1 << 20):
            h.update(chunk)
    return h.hexdigest()


def main() -> None:
    head = subprocess.check_output(
        ["git", "-C", str(SOURCE_REPO), "rev-parse", "HEAD"], text=True
    ).strip()
    tags = subprocess.check_output(
        ["git", "-C", str(SOURCE_REPO), "tag", "--points-at", "HEAD"], text=True
    ).splitlines()

    tracked = subprocess.check_output(
        ["git", "-C", str(SOURCE_REPO), "ls-files"], text=True
    ).splitlines()

    files_info: list[dict[str, str | int]] = []
    total_bytes = 0
    bulk_archives: list[dict[str, str | int]] = []

    for rel in sorted(tracked):
        p = SOURCE_REPO / rel
        size = p.stat().st_size
        total_bytes += size
        digest = sha256_file(p)
        rec: dict[str, str | int] = {"path": rel, "bytes": size, "sha256": digest}
        files_info.append(rec)
        if size >= 1_000_000 or rel.endswith((".zip", ".cert.gz")):
            bulk_archives.append(rec)

    zip_path = SOURCE_REPO / "s27_shared_exclusions.zip"
    zip_members: list[dict[str, str | int]] = []
    with zipfile.ZipFile(zip_path) as zf:
        for info in zf.infolist():
            if info.is_dir():
                continue
            raw = zf.read(info.filename)
            zip_members.append(
                {
                    "name": info.filename,
                    "compressed_bytes": info.compress_size,
                    "uncompressed_bytes": info.file_size,
                    "sha256": hashlib.sha256(raw).hexdigest(),
                }
            )

    summary = {
        "repo": "wlo2/s27-exact-proof",
        "head": head,
        "tags_at_head": tags,
        "tracked_file_count": len(tracked),
        "tracked_total_bytes": total_bytes,
        "bulk_files_ge_1mb_or_archive": bulk_archives,
        "shared_exclusions_zip_member_count": len(zip_members),
        "shared_exclusions_zip_uncompressed_total": sum(
            int(m["uncompressed_bytes"]) for m in zip_members
        ),
        "shared_exclusions_zip_members": zip_members,
        "all_tracked_files": files_info,
    }
    OUT_JSON.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(f"HEAD={head} tags={tags}")
    print(f"tracked_files={len(tracked)} total_bytes={total_bytes}")
    print(f"zip_members={len(zip_members)} bulk_count={len(bulk_archives)}")
    for b in bulk_archives:
        print(f"  {b['bytes']:>12}  {str(b['sha256'])[:16]}  {b['path']}")


if __name__ == "__main__":
    main()
