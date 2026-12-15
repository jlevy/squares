# Object Storage Sync

Bulk datasets that outgrow Git under
[OR-18](../../../operating-rules.md#or-18-keep-bulk-data-out-of-git-and-never-bind-code-or-verdicts-to-a-git-commit-or-blob)
— high-precision exact witnesses, strict regularized views, binary pose bundles, and
large print posters above $n = 324$ — are stored in a pluggable durable object store
rather than committed into Git history.
Git retains compact case records (`packing/frontier/n-*.md`), registers, schemas, and
this prefix registry; [`sqpack.storage`](../../../packing/src/sqpack/storage.py) and
[`devtools.sync_storage`](../../../packing/devtools/sync_storage.py) synchronize and
verify bulk partitions against local gitignored directories (`packing/storage/local/`).

## Pluggable Backend and Account Migration

Every sync operation targets the
[`StorageBackend`](../../../packing/src/sqpack/storage.py) protocol through
`backend_from_config(config)`, separating sync integrity rules from the underlying cloud
provider or GCP account:

| Backend | Configuration | Role |
| --- | --- | --- |
| `gcs` *(default)* | `SQUAREMATH_STORAGE_BACKEND=gcs`, `SQUAREMATH_GCS_BUCKET`, `SQUAREMATH_GCP_PROJECT`, `SQUAREMATH_GCP_REGION`, `SQUAREMATH_GCS_PREFIX` | Primary durable store via `gcloud storage` with parallel `rsync` transfers and isolated credential injection |
| `local` | `SQUAREMATH_STORAGE_BACKEND=local`, `SQUAREMATH_LOCAL_BACKEND_ROOT` | Local directory mirror for offline CI tests and air-gapped verification |
| Custom | `sqpack.storage.register_backend(name, factory)` | Drop-in adapter slot for future S3, Cloudflare R2, or alternate object stores |

Configuration loads from the gitignored root `.env` file (copied from
[`.env.example`](../../../.env.example)), with process environment variables taking
precedence. Never commit `.env` or credential files.
When `GCP_CREDENTIALS_BASE64` is set, `GcsBackend` decodes the JSON into an ephemeral
`0600` temporary file and passes `CLOUDSDK_AUTH_CREDENTIAL_FILE_OVERRIDE` to each
subprocess without modifying `~/.config/gcloud`.

To migrate to another GCP account or bucket later:

1. Create the destination bucket in the new project with uniform bucket-level access and
   public access prevention enabled.
2. Update `SQUAREMATH_GCS_BUCKET`, `SQUAREMATH_GCP_PROJECT`, `SQUAREMATH_GCP_REGION`,
   and credentials in `.env`.
3. Pull existing partitions from the old bucket (or copy bucket-to-bucket) and verify
   every `_receipt.json` with
   `python -m devtools.sync_storage verify <partition> --full`.
4. Update the active bucket metadata and GCS Change Log in this guide.

## Bucket Layout and Prefix Registry

All remote partitions live under `<prefix>/<category>/<partition>/` (currently
`gs://squaremath-org/squaremath/`). Every sealed partition contains a create-only
`_claim.json`, its immutable payload files, and a create-only `_receipt.json`
(`squaremath.storage:PartitionReceipt/v1`) listing every file’s relative path, byte
size, SHA-256, and combined `tree_sha256`.

| Prefix | Contents | Immutability rule |
| --- | --- | --- |
| `baselines/n-325-1024/v<N>` | Exact-verified Tier A/B analytical & local-donor `Witness/v2` baselines (`assemble_n1024_baselines`) | Immutable per version; bump `v<N>` on new exports |
| `corpus/pose-bundles/n-1-324-v<N>` | Quantized `SQPB` v1 binary pose shard (`poses-1-324.bin`) and `meta.json` (`build_atlas_pose_bundle`) | Immutable per version |
| `corpus/pose-bundles/n-1-1024-v<N>` | Split `SQPB` v1 binary pose shards (`1..324` and `325..1024`) and `meta.json` | Immutable per version |
| `corpus/n-325-1024/witnesses/v<N>` | Exact-verified `Witness/v2` records for $n = 325\ldots1024$ | Immutable per version |
| `corpus/n-325-1024/regularized/v<N>` | Strict regularized views (`.yaml.gz`), per-count receipts, and D4 flip poses for $n = 325\ldots1024$ | Immutable per version |
| `corpus/n-325-1024/frontier-records/v<N>` | Schema-validated `SquarePackingCase/v2` Markdown records (`n-0325.md`–`n-1024.md`) | Immutable per version |
| `imports/<source>/<batch>` | Staged primary upstream source packages and verification receipts | Immutable per batch |
| `posters/n-1-1024/v<N>` | Phase 5 high-resolution vector PDF, SVG, and PNG posters | Immutable per version |
| `_smoke/<run-id>` | Ephemeral end-to-end verification prefix; automatically removed after `smoke-test` | Ephemeral only |

## Safety Contract

- **No overwrites of sealed partitions:** `push` writes `_claim.json` and
  `_receipt.json` with `--if-generation-match=0`. Re-pushing identical bytes is an
  idempotent no-op (`already-synced`); pushing different bytes to an existing partition
  is refused.
- **No secrets uploaded:** `scan_local_tree` refuses `.env`, `.env.*` (except
  `.env.example`), `.git`, private key suffixes (`.pem`, `.key`, `.p12`, `.pfx`,
  `.jks`), credential JSON filenames, and symlinks.
- **Byte-verified hydration:** `pull` downloads to a staging temporary directory, checks
  every file’s byte size and SHA-256 against `_receipt.json`, and atomically installs it
  into `packing/storage/local/<partition>/` (refusing to overwrite locally edited files
  without `--force`).
- **Non-destructive by default:** Routine `push`, `pull`, and `verify` never delete
  remote objects. Only `smoke-test` cleans up its own ephemeral `_smoke/<run-id>` prefix.

## Build-Time Website Hydration (Zero Runtime Storage Dependency)

The GitHub Pages deployment (`.github/workflows/pages.yml`) treats object storage as a
strictly **build-time** artifact source, never a runtime dependency of `squaremath.org`:

- [`packing/storage/published-partitions.yaml`](../../../packing/storage/published-partitions.yaml)
  pins the active public HTTPS base URL (overridable via
  `SQUAREMATH_PUBLIC_STORAGE_BASE_URL` or `--local-root`) and the exact `tree_sha256`
  digest of each partition needed to build the `n = 1..1,024` site (`pose_bundle`,
  `poster_1024`, `witness_manifest`, `regularized_manifest`).
- [`devtools.hydrate_pages_data`](../../../packing/devtools/hydrate_pages_data.py)
  downloads those pinned files over anonymous HTTPS (no secrets in GitHub Actions, works
  identically on fork PRs and fresh clones), checks every `_receipt.json` `tree_sha256`
  and every file’s byte length and SHA-256, and hands them to
  `devtools.render_overview`.
- `devtools.render_overview` copies `square-packings-1024-*.pdf`,
  `known-best-1-1024.{png,svg}`, `atlas-data/*`, and `cases/325.html`–`cases/1024.html`
  directly into the static GitHub Pages artifact.
  Visitors’ browsers load 100% of pages, pose shards, images, and PDFs from
  `squaremath.org` with zero runtime requests to object storage.

## Standard Commands

Run from `packing/` using the project Python 3.14 environment:

```bash
# Inspect active backend and redacted auth mode
uv run --frozen --all-extras --group dev python -m devtools.sync_storage status

# Run full push / idempotency / conflict-refusal / verify / cat / pull / cleanup check
uv run --frozen --all-extras --group dev python -m devtools.sync_storage smoke-test

# Publish a verified local directory to an immutable partition
uv run --frozen --all-extras --group dev python -m devtools.sync_storage push \
  /path/to/staged-dir baselines/n-325-1024/v1 --description "Tier A/B baselines"

# List sealed partitions and inspect a receipt without downloading payload files
uv run --frozen --all-extras --group dev python -m devtools.sync_storage list
uv run --frozen --all-extras --group dev python -m devtools.sync_storage cat \
  baselines/n-325-1024/v1/_receipt.json

# Verify remote integrity and hydrate locally with SHA-256 checks
uv run --frozen --all-extras --group dev python -m devtools.sync_storage verify \
  corpus/pose-bundles/n-1-324-v1 --full
uv run --frozen --all-extras --group dev python -m devtools.sync_storage pull \
  baselines/n-325-1024/v1
```

## GCS Change Log

Every bucket creation and published partition change is recorded here so remote state
stays auditable alongside the repository.

| Date (UTC) | Action | Target | Scope & Verification |
| --- | --- | --- | --- |
| 2026-12-09 | Created bucket | `gs://squaremath-org` | Single new bucket in GCP project `aitradearena`, region `us-central1`, storage class `STANDARD`, `uniform_bucket_level_access: true`, `public_access_prevention: enforced` |
| 2026-12-09 | Smoke test | `gs://squaremath-org/squaremath/_smoke/...` | End-to-end `push`, idempotency, conflict refusal (HTTP 412), full SHA-256 `verify`, `cat`, `pull`, and cleanup (`4` ephemeral objects removed) |
| 2026-12-09 | Pushed & verified partition | `gs://squaremath-org/squaremath/corpus/pose-bundles/n-1-324-v1` | 2 files (`446,842` B: `meta.json` + `poses-1-324.bin`), verified via `verify --full`, pulled to `packing/storage/local/`, and confirmed byte-identical by `build_atlas_pose_bundle --check` |
| 2026-12-09 | Pushed & verified partition | `gs://squaremath-org/squaremath/baselines/n-325-1024/v1` | 66 files (`11,219,961` B: 65 exact-verified `Witness/v2` baselines + `index.json`), verified remotely, pulled to `packing/storage/local/`, and confirmed idempotent on second pull |
| 2026-12-09 | Pushed & verified partition | `gs://squaremath-org/squaremath/corpus/n-325-1024/witnesses/v1` | 701 files (`75,574,807` B: 700 two-route exact-verified `Witness/v2` packings `n = 325..1024` + `manifest.json`; `tree_sha256=c1f5c787a1d4ab64...`), verified remotely (`0` problems) |
| 2026-12-10 | Pushed & verified partition | `gs://squaremath-org/squaremath/corpus/pose-bundles/n-1-1024-v1` | 3 files (`4,986,326` B: `meta.json` + `poses-1-324.bin` + `poses-325-1024.bin`; 466 grid, 558 non-grid, 507 regularized+original, `0` provisional; `tree_sha256=e88b6080f77d102d...`), verified via `verify --full` |
| 2026-12-10 | Pushed & verified partition | `gs://squaremath-org/squaremath/corpus/n-325-1024/regularized/v1` | 1,078 files (`24,912,492` B: 376 strict regularized `.yaml.gz` views + 700 per-count receipts + `regularization-manifest.json` + `flip-poses-325-1024.json`; `0` pending; `tree_sha256=efe28cd0ef1e7031...`), verified remotely |
| 2026-12-10 | Pushed & verified partition | `gs://squaremath-org/squaremath/corpus/n-325-1024/frontier-records/v1` | 700 files (`3,115,551` B: schema-validated `SquarePackingCase/v2` records `n-0325.md`–`n-1024.md`, `0` validation errors; `tree_sha256=dcba7f6ac5310375...`), verified remotely |
| 2026-12-10 | Pushed & verified partition | `gs://squaremath-org/squaremath/posters/n-1-1024/v1` | 4 files (`21,619,908` B: `known-best-1-1024.{pdf,svg,png}` + `poster-receipt.json`; `137.30 × 97.70 in` vector PDF, grouped-path SVG, quantized `2400 × 1708` px PNG; `tree_sha256=cd6574339cc13571...`), verified via `verify --full` |
| 2026-12-11 | Pushed & verified partition | `gs://squaremath-org/squaremath/corpus/n-325-1024/regularized/v2` | 1,087 files (`20,004,787` B: 385 strict regularized `.yaml.gz` views — 322 `regularize_grid_slack/3`, 62 `regularize_grid_blocks/1`, 1 `regularize_axis_components/2` — + 700 per-count receipts + `regularization-manifest.json` + `flip-poses-325-1024.json`; `0` pending; `light_axis` `64,047 -> 2,832` (`-95.6%`), `0` counts with `light_axis >= 25`; `tree_sha256=d0fea17f480c9b8a...`), verified remotely |
| 2026-12-11 | Pushed & verified partition | `gs://squaremath-org/squaremath/corpus/pose-bundles/n-1-1024-v2` | 3 files (`5,045,268` B: `meta.json` + `poses-1-324.bin` + `poses-325-1024.bin`; 466 grid, 558 non-grid, 514 regularized+original, `0` provisional; `tree_sha256=68965ae3eccfc098...`), verified via `verify --full` |
| 2026-12-11 | Pushed & verified partition | `gs://squaremath-org/squaremath/corpus/n-325-1024/frontier-records/v2` | 700 files (`3,117,470` B: schema-validated `SquarePackingCase/v2` records `n-0325.md`–`n-1024.md` reflecting `v2` regularization, `385` regularized, `0` validation errors; `tree_sha256=4c22a4f7094e3713...`), verified remotely |
| 2026-12-11 | Pushed & verified partition | `gs://squaremath-org/squaremath/posters/n-1-1024/v2` | 4 files (`21,458,821` B: `known-best-1-1024.{pdf,svg,png}` + `poster-receipt.json`; `137.30 × 97.70 in` vector PDF, `13,683` color-grouped `<path>` SVG, quantized `2400 × 1708` px PNG; `tree_sha256=f1e39f11a625b309...`), verified via `verify --full` |
| 2026-12-12 | Pushed & verified partition | `gs://squaremath-org/squaremath/corpus/pose-bundles/n-1-1024-v3` | 3 files (`5,045,534` B: `meta.json` + `poses-1-324.bin` + `poses-325-1024.bin`; includes `T-390` `n = 264, 298` from `main` + `v2` strict regularized corpus; 466 grid, 558 non-grid, 514 regularized+original, `0` provisional; `tree_sha256=b423d7233386f100...`), verified via `verify --full` |
| 2026-12-12 | Pushed & verified partition | `gs://squaremath-org/squaremath/corpus/n-325-1024/frontier-records/v3` | 700 files (`3,178,130` B: schema-validated `SquarePackingCase/v2` records `n-0325.md`–`n-1024.md` with updated three-tier Squares Project regularization credits, `385` regularized, `0` validation errors; `tree_sha256=63fa05da43dee97b...`), verified remotely |
| 2026-12-12 | Pushed & verified partition | `gs://squaremath-org/squaremath/posters/n-1-1024/v3` | 4 files (`18,329,243` B: publication-grade `known-best-1-1024.pdf` at `5,652,576` B — 41.7% smaller single-page vector PDF with 2-column 8-item legend, `138` proved optimal / `619` exact / `36` rigid, tapered dense strokes, Squares Project regularization credit — + `13,708`-path SVG + `2400 × 1708` px PNG + `poster-receipt.json`; `tree_sha256=75b6d2d6a6b475d5...`), verified via `verify --full` |
| 2026-12-12 | Pushed & verified partition | `gs://squaremath-org/squaremath/posters/n-1-1024/v4` | 4 files (`18,922,333` B: `known-best-1-1024.pdf` at `5,688,484` B — `115.72 × 118.58 in` row-sized bottom-left packings with equal-width `#8e959e` gray $k \times k$ reference squares (`1.15` u), tightened horizontal `-36.5%` / vertical `-38.6%` spacing, linear per-row scaling `2.0×` row 1 to `0.9×` row 32 with fixed typography and widest row 29 right-aligned, `squaremath.org` credit, and `T-391` `n = 26` lower bound — + `13,708`-path SVG + `2400 × 2459` px PNG + `poster-receipt.json`; `tree_sha256=220b4da9c659967a...`), verified via `verify --full` |
| 2026-12-12 | Pushed & verified partition | `gs://squaremath-org/squaremath/posters/n-1-1024/v5` | 4 files (`18,755,150` B: `known-best-1-1024.pdf` at `5,672,553` B — `114.40 × 116.10 in` strictly monotonic shifted power-law row scaling `2.8×` row 1 to `0.9×` row 32 (`shift = 4.0`, widest row 32, clean outward diagonal silhouette), fixed typography, equal-width `#8e959e` gray $k \times k$ reference squares (`1.15` u), tightened spacing, `squaremath.org` credit, and `T-391` `n = 26` lower bound — + `13,708`-path SVG + `2400 × 2436` px PNG + `poster-receipt.json`; `tree_sha256=b75c46068921b68b...`), verified via `verify --full` |
| 2026-12-13 | Pushed & verified partition | `gs://squaremath-org/squaremath/posters/n-1-1024/v6` | 4 files (`18,770,711` B: `known-best-1-1024.pdf` at `5,635,583` B — `114.40 × 112.78 in`, 31 strictly monotonic shifted power-law visual rows (`2.8×` to `0.9×`, `shift = 4.0`) with `n = 1` merged onto the top physical row alongside `n = 2..4` carrying both `1×1 GRID` and `2×2 GRID` labels, equal-width `#8e959e` gray $k \times k$ reference squares, tightened spacing, and `squaremath.org` credit — + `13,708`-path SVG + `2400 × 2366` px PNG + `poster-receipt.json`; `tree_sha256=0948baf685c3a3fe...`), verified via `verify --full` |
| 2026-12-13 | Pushed & verified partition | `gs://squaremath-org/squaremath/posters/n-1-1024/v7` | 4 files (`18,815,338` B: `known-best-1-1024.pdf` at `5,638,262` B — dropped range subtitle and inch dimensions, swapped legend columns so colors/angles/contacts/degree/recent-result lead on the left and status badges follow on the right, wired softschema-enforced `PosterCredits/v1` categorized credits (77 entries across packings, lower bounds, optimality proofs, and Lean/HOL Light formalizations), and shaped the ragged-right editorial contour to mirror the triangle diagonal — + `13,708`-path SVG + `2400 × 2366` px PNG + `poster-receipt.json`; `tree_sha256=0e0753166ee72363...`), verified via `verify --full` |
| 2026-12-13 | Pushed & verified partition | `gs://squaremath-org/squaremath/posters/n-1-1024/v8` | 4 files (`18,814,902` B: `known-best-1-1024.pdf` at `5,638,345` B — stamped with short pinned data-revision hash `December 13, 2026 · 12d814` in display, SVG/PDF/PNG metadata, and receipt, and consolidated `PosterCredits/v1` `printed` vs. `acknowledgment` standing so printed lower-bound credits match `credit-attributions.json` policy (30 active lower-bound authors; 5 method/historical acknowledgments retained in metadata) — + `13,708`-path SVG + `2400 × 2366` px PNG + `poster-receipt.json`; `tree_sha256=42d032da3896ea93...`), verified via `verify --full` |
| 2026-12-14 | Pushed & verified partition | `gs://squaremath-org/squaremath/posters/n-1-1024/v9` | 4 files (`18,814,651` B: `known-best-1-1024.pdf` at `5,638,230` B — refreshed after merging Wave 2A PR #1244 (`T-392`–`T-397`) with updated `1..324` lower bounds, David Park (`T-394`) added to `PosterCredits/v1` (78 entries, 31 printed lower-bound authors), and short pinned data-revision stamp `December 14, 2026 · 7477d6` — + `13,708`-path SVG + `2400 × 2366` px PNG + `poster-receipt.json`; `tree_sha256=b5edacb731a82a74...`), verified via `verify --full` |
| 2026-12-14 | Pushed & verified partition | `gs://squaremath-org/squaremath/posters/n-1-1024/v10` | 4 files (`18,816,870` B: `known-best-1-1024.pdf` at `5,638,557` B — PDF-only proportional unit-square border scaling anchored at the $8 \times 8$ reference grid (`42 / 1975 ≈ 0.02127` border-to-unit ratio, capped at `1.15`, tapering smoothly to `0.0945` at $k = 32$) while keeping both black and gray outer container boxes unchanged at `1.15`, stamp `December 14, 2026 · 7477d6` — + `13,708`-path SVG + `2400 × 2366` px PNG + `poster-receipt.json`; `tree_sha256=e2fd3bba696d54bf...`), verified via `verify --full` |
| 2026-12-14 | Pushed & verified partition | `gs://squaremath-org/squaremath/posters/n-1-1024/v11` | 4 files (`18,820,051` B: `square-packings-1024-2026-12-14-7477d6.pdf` at `5,638,627` B — unified dated+hashed PDF filename `square-packings-<N>-<YYYY-MM-DD>-<hash6>.pdf` matching the `100` and `324` posters, plus clarified `325..1024` upstream catalog provenance naming Kaggle notebooks via Daniel’s catalog, GeiserX, and Couzo — + `13,708`-path SVG + `2400 × 2366` px PNG + `poster-receipt.json`; `tree_sha256=5d17a9866a87b45a...`), verified via `verify --full` |
| 2026-12-15 | Enabled public read-only IAM | `gs://squaremath-org` | Cleared `public_access_prevention` (`inherited`) and granted `allUsers` → `roles/storage.objectViewer` while keeping all writes authenticated-only (`ANON GET 200` on `posters/n-1-1024/v11/_receipt.json`, `ANON PUT 403 Forbidden`); wired SHA-256-pinned build-time hydration via `packing/storage/published-partitions.yaml` and `devtools.hydrate_pages_data` for `.github/workflows/pages.yml` (zero runtime storage dependency for `squaremath.org`) |
| 2026-12-15 | Pushed & verified partition | `gs://squaremath-org/squaremath/corpus/n-325-1024/regularized/v3` | 1,097 files (`19,868,169` B: 395 strict regularized `.yaml.gz` views — 195 `regularize_grid_blocks/2` (Cohesive Gravity), 179 `regularize_grid_slack/3`, 21 `regularize_grid_blocks/1` — + 700 per-count receipts + `regularization-manifest.json` + `flip-poses-325-1024.json`; `0` pending; `house_total` `+3,844`, `uneven_axis` `15,223 -> 12,130` (`-3,093`), `light_axis` `2,832 -> 2,299` (`-533`); `tree_sha256=7c6396e528bb3bfe...`), verified remotely and byte-verified by full SHA-256 pull |
| 2026-12-15 | Pushed & verified partition | `gs://squaremath-org/squaremath/corpus/pose-bundles/n-1-1024-v4` | 3 files (`5,045,905` B: `meta.json` + `poses-1-324.bin` + `poses-325-1024.bin`; reflects 8 Cohesive Gravity upgrades in `1..324`, PR #1256 `1..324` houses, and 195 Cohesive Gravity upgrades in `325..1024`; 466 grid, 558 non-grid, 514 with original variant, `0` provisional; `tree_sha256=651a4d8cfa00cb11...`), verified via `verify --full` |
| 2026-12-15 | Pushed & verified partition | `gs://squaremath-org/squaremath/corpus/n-325-1024/frontier-records/v4` | 700 files (`3,166,651` B: schema-validated `SquarePackingCase/v2` records `n-0325.md`–`n-1024.md` reflecting `v3` Cohesive Gravity regularization, `395` regularized, `0` validation errors; `tree_sha256=e29ad143a8f2c7f1...`), verified remotely and byte-verified by full SHA-256 pull |
| 2026-12-15 | Pushed & verified partition | `gs://squaremath-org/squaremath/posters/n-1-1024/v12` | 4 files (`18,805,194` B: `square-packings-1024-2026-12-14-7477d6.pdf` at `5,629,345` B + `known-best-1-1024.svg` with `13,628` color-grouped `<path>` elements + `2400 × 2366` px PNG at `549,071` B + `poster-receipt.json`, rendered from `pose-bundles/n-1-1024-v4`; `tree_sha256=95eb50ff6727388f...`), verified via `verify --full` |

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
