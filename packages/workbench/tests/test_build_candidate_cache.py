"""Hungarian match caching and sharded n=1024 corpus emission in build_candidate.py."""

from __future__ import annotations

import copy
import hashlib
import json
import math
import subprocess
from pathlib import Path
from typing import Any

import numpy as np

from workbench_tools import build_candidate

PACKAGE_ROOT = Path(__file__).resolve().parents[1]
FIXTURE_CORPUS = PACKAGE_ROOT / "tests" / "fixtures" / "corpus.json"


def _synthetic_grid_frame(
    n: int,
    right_angle_shades: list[str],
    *,
    ident: list[int] | None = None,
) -> dict[str, Any]:
    k = math.ceil(math.sqrt(n))
    squares: list[list[Any]] = []
    for idx in range(n):
        col = idx % k
        row = idx // k
        contacts = (
            2
            + (1 if (col == k - 1 or idx + 1 < n) else 0)
            + (1 if (row == k - 1 or idx + k < n) else 0)
        )
        fill = right_angle_shades[0 if contacts >= 4 else 4 - contacts]
        squares.append([col + 0.5, row + 0.5, 0.0, fill, contacts])
    return {
        "side": k,
        "squares": squares,
        "ident": list(range(1, n + 1)) if ident is None else ident,
    }


def test_match_cache_memory_disk_hits_determinism_and_invalidation(tmp_path: Path) -> None:
    manifest_entries = {
        entry["n"]: entry
        for entry in json.loads(build_candidate.MANIFEST.read_text(encoding="utf-8"))["atlas"][
            "entries"
        ]
    }
    # Pair 4 -> 5 is a real non-trivial Hungarian matched pair
    # (s(4) = 2 -> s(5) = 2 + sqrt(2)/2).
    w4 = build_candidate.load_witness(4)
    w5 = build_candidate.load_witness(5)
    r4 = build_candidate.load_rendering(4)
    r5 = build_candidate.load_rendering(5)

    expected = build_candidate.match_pair(
        w4,
        w5,
        r4,
        r5,
        manifest_entries[5],
        manifest_entry_previous=manifest_entries[4],
    )
    assert expected["kind"] == "matched"
    assert isinstance(expected["clusters"], tuple)

    cache_dir = tmp_path / "match-cache"
    cache = build_candidate.MatchCache(cache_dir)

    # 1. Cold miss computes, persists to disk, and matches direct match_pair exactly.
    first = cache.match_pair(
        w4,
        w5,
        r4,
        r5,
        manifest_entries[5],
        manifest_entry_previous=manifest_entries[4],
    )
    assert first == expected
    assert isinstance(first["clusters"], tuple)
    assert cache.misses == 1
    assert cache.hits == 0
    cache_files = list(cache_dir.glob("pair-0004-*.json"))
    assert len(cache_files) == 1

    # Mutating caller's returned dict must not poison the cached entry.
    first["map"][0] = 999

    # 2. Warm memory hit on the same MatchCache instance returns uncorrupted copy.
    second = cache.match_pair(
        w4,
        w5,
        r4,
        r5,
        manifest_entries[5],
        manifest_entry_previous=manifest_entries[4],
    )
    assert second == expected
    assert cache.hits == 1
    assert cache.memory_hits == 1
    assert cache.disk_hits == 0
    assert cache.misses == 1

    # 3. Cold memory + warm disk on a fresh MatchCache instance hits disk deterministically.
    cache2 = build_candidate.MatchCache(cache_dir)
    third = cache2.match_pair(
        w4,
        w5,
        r4,
        r5,
        manifest_entries[5],
        manifest_entry_previous=manifest_entries[4],
    )
    assert third == expected
    assert isinstance(third["clusters"], tuple)
    assert cache2.hits == 1
    assert cache2.disk_hits == 1
    assert cache2.memory_hits == 0
    assert cache2.misses == 0

    # 4. Changing frame geometry invalidates the cache key automatically.
    w5_mutated = copy.deepcopy(w5)
    x0, y0, a0 = w5_mutated["squares"][0]
    w5_mutated["squares"][0] = (x0 + 0.01, y0, a0)
    w5_mutated["xy"] = np.array(
        [(x, y) for x, y, _ in w5_mutated["squares"]], dtype=float
    ).reshape(len(w5_mutated["squares"]), 2)
    assert build_candidate.frame_digest(w5_mutated, r5) != build_candidate.frame_digest(w5, r5)

    recomputed = cache2.match_pair(
        w4,
        w5_mutated,
        r4,
        r5,
        manifest_entries[5],
        manifest_entry_previous=manifest_entries[4],
    )
    assert cache2.misses == 1
    assert recomputed["kind"] == "matched"
    assert len(list(cache_dir.glob("pair-0004-*.json"))) == 2

    # 5. Corrupt cache file on disk falls back cleanly to recomputation and repairs the file.
    cache_files[0].write_text("{corrupt json", encoding="utf-8")
    cache3 = build_candidate.MatchCache(cache_dir)
    repaired = cache3.match_pair(
        w4,
        w5,
        r4,
        r5,
        manifest_entries[5],
        manifest_entry_previous=manifest_entries[4],
    )
    assert repaired == expected
    assert cache3.misses == 1
    assert json.loads(cache_files[0].read_text(encoding="utf-8"))["schema"] == (
        build_candidate.MATCH_CACHE_SCHEMA
    )


def test_default_shard_ranges_and_exact_grid_descriptor() -> None:
    assert build_candidate.default_shard_ranges(324) == [(1, 324)]
    assert build_candidate.default_shard_ranges(600) == [(1, 324), (325, 600)]
    assert build_candidate.default_shard_ranges(1024) == [(1, 324), (325, 600), (601, 1024)]

    shades = ["#257260", "#36816e", "#49907d", "#5ea08c", "#74af9c"]
    grid_1024 = _synthetic_grid_frame(1024, shades)
    assert build_candidate.exact_grid_descriptor(1024, grid_1024, shades) == {
        "kind": "grid",
        "k": 32,
        "n": 1024,
    }

    permuted = _synthetic_grid_frame(4, shades, ident=[4, 3, 2, 1])
    assert build_candidate.exact_grid_descriptor(4, permuted, shades) == {
        "kind": "grid",
        "k": 2,
        "n": 4,
        "ident": [4, 3, 2, 1],
    }

    # Tilted square is not compacted into a grid descriptor.
    tilted = copy.deepcopy(permuted)
    tilted["squares"][0][2] = 15.0
    assert build_candidate.exact_grid_descriptor(4, tilted, shades) is None


def test_write_sharded_corpus_n1024_round_trips_through_ts_checker(tmp_path: Path) -> None:
    base = json.loads(FIXTURE_CORPUS.read_text(encoding="utf-8"))
    shades = list(base["colour"]["shades"][0])
    template_fact = base["facts"]["1"]
    n_max = 1024

    frames: dict[str, Any] = {}
    facts: dict[str, Any] = {}
    pairs: list[dict[str, Any]] = []
    sequence_kinds: dict[str, str] = {}
    for n in range(1, n_max + 1):
        frames[str(n)] = _synthetic_grid_frame(n, shades)
        facts[str(n)] = {**template_fact, "side": str(math.ceil(math.sqrt(n)))}
        if n < n_max:
            sequence_kinds[str(n)] = "prefix"
            pairs.append(
                {
                    "n": n,
                    "kind": "prefix",
                    "map": list(range(n)),
                    "new": n,
                    "new_rule": "prefix: square n+1 is appended",
                    "new_tied": 1,
                    "blocks": [],
                    "block_of": [-1] * n,
                    "prev_new": n - 1 if n > 1 else None,
                    "stats": {
                        "max_displacement": 0,
                        "rotated": 0,
                        "block_count": 0,
                    },
                }
            )

    # Make frame 5 non-grid (tilted) so we verify mixed explicit + procedural frames coexist.
    frames["5"]["squares"][4][2] = 45.0

    payload = {
        **base,
        "n_max": n_max,
        "citations": {"sha256": None, "entries": {}},
        "frames": frames,
        "facts": facts,
        "pairs": pairs,
        "sequence_kinds": sequence_kinds,
    }

    shard_dir = tmp_path / "sharded"
    index_doc = build_candidate.write_sharded_corpus(payload, shard_dir)
    assert index_doc["schema"] == build_candidate.CORPUS_SHARD_INDEX_SCHEMA
    assert [(s["from"], s["to"]) for s in index_doc["shards"]] == [
        (1, 324),
        (325, 600),
        (601, 1024),
    ]

    for descriptor in index_doc["shards"]:
        shard_path = shard_dir / descriptor["path"]
        assert shard_path.is_file()
        assert hashlib.sha256(shard_path.read_bytes()).hexdigest() == descriptor["sha256"]

    shard_1 = json.loads((shard_dir / "corpus-shard-1-324.json").read_text(encoding="utf-8"))
    assert shard_1["frames"]["4"] == {"kind": "grid", "k": 2, "n": 4}
    assert "squares" in shard_1["frames"]["5"]

    shard_3 = json.loads((shard_dir / "corpus-shard-601-1024.json").read_text(encoding="utf-8"))
    assert shard_3["frames"]["1024"] == {"kind": "grid", "k": 32, "n": 1024}

    # Verify TypeScript `check-candidate-corpus.ts` accepts and validates the Python output!
    checker = PACKAGE_ROOT / "tools" / "check-candidate-corpus.ts"
    result = subprocess.run(
        ["node", str(checker), str(shard_dir / "corpus-index.json")],
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, f"checker failed:\n{result.stderr}\n{result.stdout}"
