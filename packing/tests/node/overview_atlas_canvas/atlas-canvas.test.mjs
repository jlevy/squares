// Pure-logic Node tests for `packing/devtools/overview/atlas-canvas.js`.
//
// Runs both `atlas-view.js` and `atlas-canvas.js` in a document-free `node:vm` context to
// verify SQPB v1 binary decoding, canonical grid synthesis, O(1) layout/hit-test/visibility
// at n = 324 and n = 1024, 2^(1/4)-stepped LOD snapping and LRU memory capping, analytical
// scroll-follow camera trajectories, and FLIP interpolation.
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import vm from "node:vm";

const VIEW_SOURCE = readFileSync(
  new URL("../../../devtools/overview/atlas-view.js", import.meta.url),
  "utf8",
);
const CANVAS_SOURCE = readFileSync(
  new URL("../../../devtools/overview/atlas-canvas.js", import.meta.url),
  "utf8",
);

/**
 * @typedef {{
 *   version: number,
 *   recordBytes: number,
 *   squareCount: number,
 *   flags: number,
 *   data: DataView,
 * }} ParsedShard
 * @typedef {{
 *   cx: number,
 *   cy: number,
 *   canvasY: number,
 *   theta: number,
 *   axisAligned: boolean,
 *   colorIdx: number,
 *   color: string,
 *   flags: number,
 * }} DecodedSquare
 * @typedef {{
 *   cx: number,
 *   cy: number,
 *   canvasY: number,
 *   theta: number,
 *   axisAligned: boolean,
 *   color: string,
 * }} GridSquare
 * @typedef {{
 *   n: number,
 *   k: number,
 *   side: number,
 *   grid: boolean,
 *   has_original: boolean,
 *   credit: string,
 * }} CaseMeta
 * @typedef {{
 *   x: number,
 *   y: number,
 *   width: number,
 *   height: number,
 * }} Rect
 * @typedef {{
 *   maxN: number,
 *   maxRow: number,
 *   widest: number,
 *   view: AtlasView,
 *   size: AtlasSize,
 *   scale: AtlasScale,
 *   viewportWidth: number,
 *   perLine: number,
 *   cols: number,
 *   numRows: number,
 *   tileWidth: number,
 *   tileHeight: number,
 *   drawingSlot: number,
 *   cellPadding: number,
 *   numberSize: number,
 *   labelHeight: number,
 *   colGap: number,
 *   rowGap: number,
 *   gridSeparator: number,
 *   hasAnySeparator: boolean,
 *   canvasLeft: number,
 *   canvasRight: number,
 *   canvasWidth: number,
 *   contentWidth: number,
 *   totalHeight: number,
 *   gridStarts: Readonly<Record<number, number>>,
 *   largestSide: number,
 * }} Layout
 * @typedef {{
 *   x: number,
 *   y: number,
 *   size: number,
 *   slotX: number,
 *   slotY: number,
 *   slotSize: number,
 *   ratio: number,
 *   showReferenceFrame: boolean,
 * }} DrawingBox
 * @typedef {{
 *   entries: number,
 *   bytes: number,
 *   maxBytes: number,
 *   hits: number,
 *   misses: number,
 *   evictions: number,
 * }} CacheStats
 * @typedef {{
 *   key: string,
 *   n: number,
 *   mode: "reg" | "orig",
 *   lod: number,
 *   bytes: number,
 *   surface: unknown,
 * }} CacheEntry
 * @typedef {{
 *   get(n: number, mode: "reg" | "orig", lod: number): CacheEntry | undefined,
 *   getBest(n: number, mode: "reg" | "orig", targetLod: number): CacheEntry | undefined,
 *   set(n: number, mode: "reg" | "orig", lod: number, surface: unknown): CacheEntry,
 *   delete(n: number, mode: "reg" | "orig", lod: number): boolean,
 *   clear(): void,
 *   stats(): CacheStats,
 * }} TileCache
 * @typedef {{
 *   tops: readonly number[],
 *   spans: readonly number[],
 *   right: number,
 *   baseRight: number,
 *   canvas: number,
 *   height: number,
 *   stageWidth: number,
 *   stageHeight: number,
 *   focus: number,
 *   least: number,
 *   zoomFrom: number,
 *   zoomLength: number,
 *   end: number,
 *   stop: number,
 *   runway: number,
 *   ys: readonly number[],
 *   us: readonly number[],
 * }} FollowPlan
 * @typedef {{
 *   camera: { translateX: number, translateY: number, zoom: number },
 *   reading: {
 *     scrolled: number,
 *     point: number,
 *     line: number,
 *     zoom: number,
 *     pan: number,
 *     nudge: number,
 *     end: number,
 *   },
 *   shownSize: AtlasSize,
 *   needsEaseFrame: boolean,
 * }} FollowCameraResult
 * @typedef {{
 *   n: number,
 *   x: number,
 *   y: number,
 *   width: number,
 *   height: number,
 *   opacity: number,
 *   ratio: number,
 *   showReferenceFrame: boolean,
 *   scaleMode: AtlasScale,
 *   cellPadding: number,
 *   numberSize: number,
 * }} InterpolatedTile
 * @typedef {{
 *   SHARD_MAGIC: string,
 *   BUNDLE_VERSION: number,
 *   HEADER_BYTES: number,
 *   RECORD_BYTES: number,
 *   SIZE_SCALES: Readonly<Record<AtlasSize, number>>,
 *   parsePoseShard(buffer: ArrayBuffer | ArrayBufferView): ParsedShard,
 *   decodeSquare(shard: ParsedShard, index: number, side: number, palette: readonly string[]): DecodedSquare,
 *   synthesizeGridSquares(n: number, gridShades?: readonly string[], gridFill?: string): GridSquare[],
 *   deriveGridStarts(cases: readonly CaseMeta[], maxN?: number): Record<number, number>,
 *   computeLayout(options: Record<string, unknown>): Layout,
 *   tileRect(layout: Layout, n: number): Rect,
 *   drawingRect(
 *     tile: Rect,
 *     cellPadding: number,
 *     n: number,
 *     side: number,
 *     scale: AtlasScale,
 *     largestSide: number,
 *   ): DrawingBox,
 *   hitTest(layout: Layout, worldX: number, worldY: number): number | null,
 *   visibleRange(layout: Layout, viewRect: Rect, margin?: number): number[],
 *   quantizeLod(devicePx: number): number,
 *   createTileCache(options?: { maxBytes?: number, onEvict?: (entry: CacheEntry) => void }): TileCache,
 *   frameStrokeWidth(drawSize: number): number,
 *   captionFontSize(numberSize: number, tileWidth: number): number,
 *   drawCaseToCanvas(
 *     canvas: unknown,
 *     caseMeta: CaseMeta & { shard?: number, offset?: number },
 *     mode: "reg" | "orig",
 *     lod: number,
 *     meta: { palette: readonly string[], grid_fill: string, grid_shades: readonly string[] },
 *     shard: ParsedShard | null,
 *     options?: {
 *       background?: string,
 *       strokeColor?: string,
 *       containerStrokeColor?: string,
 *       drawContainerOutline?: boolean,
 *       supersample?: boolean,
 *     },
 *   ): boolean,
 *   computeFollowPlan(options: Record<string, unknown>): FollowPlan,
 *   computeFollowCamera(
 *     plan: FollowPlan,
 *     scrolled: number,
 *     prevScrolled: number,
 *     prevNudge: number,
 *     windowScrollY: number,
 *   ): FollowCameraResult,
 *   easeFlip(t: number): number,
 *   interpolateTiles(
 *     fromLayout: Layout,
 *     fromCamera: { translateX: number, translateY: number, zoom: number },
 *     toLayout: Layout,
 *     toCamera: { translateX: number, translateY: number, zoom: number },
 *     progress: number,
 *     viewportWidth: number,
 *     viewportHeight: number,
 *     caseSides: ReadonlyMap<number, number>,
 *     margin?: number,
 *   ): InterpolatedTile[],
 * }} PureCanvasApi
 */

/**
 * @param {boolean} [withView]
 * @returns {{ view: SiteAtlasViewApi | undefined, canvas: PureCanvasApi }}
 */
function load(withView = true) {
  const context = vm.createContext({
    URLSearchParams,
    ArrayBuffer,
    DataView,
    Uint8Array,
    Math,
    Number,
    Map,
    Set,
    Error,
    RangeError,
    TypeError,
    Object,
    Array,
    String,
  });
  if (withView) {
    vm.runInContext(VIEW_SOURCE, context);
  }
  vm.runInContext(CANVAS_SOURCE, context);
  return {
    view: /** @type {SiteAtlasViewApi | undefined} */ (context.SiteAtlasView),
    canvas: /** @type {PureCanvasApi} */ (context.SiteAtlasCanvas),
  };
}

const { view: atlasView, canvas: atlasCanvas } = load(true);
assert.ok(atlasView !== undefined);

/**
 * Build a little-endian SQPB v1 binary shard buffer from raw quantized records.
 * @param {{ cxQ: number, cyQ: number, thetaQ: number, colorIdx: number, flags: number }[]} records
 * @param {{ magic?: string, version?: number, recordBytes?: number, declaredCount?: number, headerFlags?: number }} [overrides]
 * @returns {ArrayBuffer}
 */
function buildShardBuffer(records, overrides = {}) {
  const magic = overrides.magic ?? "SQPB";
  const version = overrides.version ?? 1;
  const recordBytes = overrides.recordBytes ?? 8;
  const declaredCount = overrides.declaredCount ?? records.length;
  const headerFlags = overrides.headerFlags ?? 0;

  const buffer = new ArrayBuffer(16 + records.length * 8);
  const view = new DataView(buffer);
  for (let i = 0; i < 4; i += 1) {
    view.setUint8(i, magic.charCodeAt(i));
  }
  view.setUint16(4, version, true);
  view.setUint16(6, recordBytes, true);
  view.setUint32(8, declaredCount, true);
  view.setUint32(12, headerFlags, true);

  let pos = 16;
  for (const rec of records) {
    view.setUint16(pos, rec.cxQ, true);
    view.setUint16(pos + 2, rec.cyQ, true);
    view.setUint16(pos + 4, rec.thetaQ, true);
    view.setUint8(pos + 6, rec.colorIdx);
    view.setUint8(pos + 7, rec.flags);
    pos += 8;
  }
  return buffer;
}

/**
 * Build synthetic CaseMeta entries for `1..maxN` with realistic non-grid prefixes per row.
 * @param {number} maxN
 * @returns {CaseMeta[]}
 */
function syntheticCases(maxN) {
  assert.ok(atlasView !== undefined);
  /** @type {CaseMeta[]} */
  const cases = [];
  for (let n = 1; n <= maxN; n += 1) {
    const k = atlasView.row(n);
    const first = (k - 1) * (k - 1) + 1;
    const isMixed = k >= 3;
    const prefixLen = isMixed ? Math.min(k - 2, Math.floor((2 * k - 1) / 2)) : 0;
    const isGrid = !isMixed || n >= first + prefixLen;
    const side = isGrid ? k : k - 0.12 - 0.01 * ((n - first) % 5);
    cases.push({
      n,
      k,
      side,
      grid: isGrid,
      has_original: !isGrid && n % 3 === 0,
      credit: `Test case ${n}`,
    });
  }
  return cases;
}

// ---------------------------------------------------------------------------
// 1. Binary SQPB v1 shard parsing, error handling, and quantization round-trip
// ---------------------------------------------------------------------------

void test("parsePoseShard decodes valid SQPB v1 buffers and sub-views accurately", () => {
  const palette = ["#257260", "#4b9582", "#dd87b8"];
  const side = 3.87708359;
  const cx1 = 0.5;
  const cy1 = 0.5;
  const cx2 = 1.9385;
  const cy2 = 2.7125;
  const theta2 = Math.PI / 4;

  const raw = buildShardBuffer([
    {
      cxQ: Math.round((cx1 / side) * 65535),
      cyQ: Math.round((cy1 / side) * 65535),
      thetaQ: 0,
      colorIdx: 1,
      flags: 1,
    },
    {
      cxQ: Math.round((cx2 / side) * 65535),
      cyQ: Math.round((cy2 / side) * 65535),
      thetaQ: 32768,
      colorIdx: 2,
      flags: 0,
    },
  ]);

  const parsed = atlasCanvas.parsePoseShard(raw);
  assert.equal(parsed.version, 1);
  assert.equal(parsed.recordBytes, 8);
  assert.equal(parsed.squareCount, 2);
  assert.equal(parsed.flags, 0);

  const sq0 = atlasCanvas.decodeSquare(parsed, 0, side, palette);
  const maxPosErr = side / (2 * 65535) + 1e-12;
  assert.ok(Math.abs(sq0.cx - cx1) <= maxPosErr);
  assert.ok(Math.abs(sq0.cy - cy1) <= maxPosErr);
  assert.ok(Math.abs(sq0.canvasY - (side - sq0.cy)) < 1e-12);
  assert.equal(sq0.theta, 0);
  assert.equal(sq0.axisAligned, true);
  assert.equal(sq0.color, "#4b9582");

  const sq1 = atlasCanvas.decodeSquare(parsed, 1, side, palette);
  assert.ok(Math.abs(sq1.cx - cx2) <= maxPosErr);
  assert.ok(Math.abs(sq1.cy - cy2) <= maxPosErr);
  assert.ok(Math.abs(sq1.theta - theta2) < 1e-12);
  assert.equal(sq1.axisAligned, false);
  assert.equal(sq1.color, "#dd87b8");

  // Sub-view with non-zero byteOffset parses identically.
  const padded = new Uint8Array(raw.byteLength + 12);
  padded.set(new Uint8Array(raw), 7);
  const slice = new Uint8Array(padded.buffer, 7, raw.byteLength);
  const parsedSlice = atlasCanvas.parsePoseShard(slice);
  assert.equal(parsedSlice.squareCount, 2);
  assert.equal(atlasCanvas.decodeSquare(parsedSlice, 1, side, palette).color, "#dd87b8");
});

void test("parsePoseShard rejects truncated, bad-magic, bad-version, and mismatched shards", () => {
  assert.throws(() => atlasCanvas.parsePoseShard(new ArrayBuffer(8)), /truncated/);
  assert.throws(() => atlasCanvas.parsePoseShard(buildShardBuffer([], { magic: "NOPE" })), /magic/);
  assert.throws(() => atlasCanvas.parsePoseShard(buildShardBuffer([], { version: 2 })), /version/);
  assert.throws(
    () => atlasCanvas.parsePoseShard(buildShardBuffer([], { recordBytes: 12 })),
    /record_bytes/,
  );
  assert.throws(
    () => atlasCanvas.parsePoseShard(buildShardBuffer([], { declaredCount: 3 })),
    /length mismatch/,
  );
  const parsed = atlasCanvas.parsePoseShard(
    buildShardBuffer([{ cxQ: 0, cyQ: 0, thetaQ: 0, colorIdx: 0, flags: 1 }]),
  );
  assert.throws(() => atlasCanvas.decodeSquare(parsed, -1, 1, ["#000000"]), /out of bounds/);
  assert.throws(() => atlasCanvas.decodeSquare(parsed, 1, 1, ["#000000"]), /out of bounds/);
});

// ---------------------------------------------------------------------------
// 2. Canonical two-tone grid synthesis matching `build_atlas_pose_bundle.py`
// ---------------------------------------------------------------------------

void test("synthesizeGridSquares reproduces row-major y-up centers and contact shades", () => {
  const shades = ["#257260", "#36816e", "#4b9582", "#5fa995", "#75beaa"];

  // Perfect square n = 4 (2x2): every square has 4 contacts -> shades[0].
  const g4 = atlasCanvas.synthesizeGridSquares(4, shades, shades[0]);
  assert.equal(g4.length, 4);
  assert.deepEqual(
    g4.map((s) => [s.cx, s.cy, s.canvasY, s.color]),
    [
      [0.5, 0.5, 1.5, shades[0]],
      [1.5, 0.5, 1.5, shades[0]],
      [0.5, 1.5, 0.5, shades[0]],
      [1.5, 1.5, 0.5, shades[0]],
    ],
  );

  // Incomplete grid n = 6 inside k = 3:
  // row 0: i=0 (4 contacts), i=1 (4), i=2 (4)
  // row 1: i=3 (col=0, i+1<6, i+3=6 not <6 -> 3), i=4 (3), i=5 (col=2==k-1 -> 3)
  const g6 = atlasCanvas.synthesizeGridSquares(6, shades, shades[0]);
  assert.equal(g6.length, 6);
  assert.equal(g6[0]?.color, shades[0]);
  assert.equal(g6[1]?.color, shades[0]);
  assert.equal(g6[2]?.color, shades[0]);
  assert.equal(g6[3]?.color, shades[1]);
  assert.equal(g6[4]?.color, shades[1]);
  assert.equal(g6[5]?.color, shades[1]);

  // Incomplete grid n = 7 inside k = 3:
  // i=3 has i+3=6<7 so 4 contacts; i=4 has i+3=7 not <7 so 3 contacts;
  // i=6 (col=0, row=2) has i+1=7 not <7 (0) and row==k-1 (1) -> 3 contacts.
  const g7 = atlasCanvas.synthesizeGridSquares(7, shades, shades[0]);
  assert.equal(g7[3]?.color, shades[0]);
  assert.equal(g7[4]?.color, shades[1]);
  assert.equal(g7[6]?.color, shades[1]);
  assert.equal(g7[6]?.cx, 0.5);
  assert.equal(g7[6]?.cy, 2.5);
  assert.equal(g7[6]?.canvasY, 0.5);

  // n = 1024 (32x32): all 1024 squares axis-aligned with 4 contacts.
  const g1024 = atlasCanvas.synthesizeGridSquares(1024, shades, shades[0]);
  assert.equal(g1024.length, 1024);
  assert.ok(g1024.every((s) => s.axisAligned && s.theta === 0 && s.color === shades[0]));
  assert.equal(g1024[1023]?.cx, 31.5);
  assert.equal(g1024[1023]?.cy, 31.5);
  assert.equal(g1024[1023]?.canvasY, 0.5);
});

// ---------------------------------------------------------------------------
// 3. `2^(1/4)`-stepped LOD snapping & strict LRU memory budget
// ---------------------------------------------------------------------------

void test("quantizeLod snaps monotonically to 25 idempotent 2^(1/4) buckets in [16, 1024]", () => {
  assert.equal(atlasCanvas.quantizeLod(0), 16);
  assert.equal(atlasCanvas.quantizeLod(-10), 16);
  assert.equal(atlasCanvas.quantizeLod(16), 16);
  assert.equal(atlasCanvas.quantizeLod(1024), 1024);
  assert.equal(atlasCanvas.quantizeLod(5000), 1024);
  assert.equal(atlasCanvas.quantizeLod(Number.NaN), 16);

  /** @type {Set<number>} */
  const buckets = new Set();
  let prev = 16;
  for (let px = 16; px <= 1024; px += 1) {
    const q = atlasCanvas.quantizeLod(px);
    assert.ok(q >= prev, `monotonicity failed at px=${px}: ${q} < ${prev}`);
    assert.equal(atlasCanvas.quantizeLod(q), q, `idempotence failed for bucket ${q}`);
    buckets.add(q);
    prev = q;
  }
  assert.equal(buckets.size, 25);
});

void test("createTileCache enforces strict RGBA LRU memory cap and nearest-LOD lookup", () => {
  /** @type {string[]} */
  const evicted = [];
  // Each 64x64 tile is 64*64*4 = 16,384 bytes. Cap at 3 tiles = 49,152 bytes.
  const cache = atlasCanvas.createTileCache({
    maxBytes: 64 * 64 * 4 * 3,
    onEvict: (entry) => {
      evicted.push(entry.key);
    },
  });

  cache.set(1, "reg", 64, { id: "1-64" });
  cache.set(2, "reg", 64, { id: "2-64" });
  cache.set(3, "reg", 64, { id: "3-64" });
  assert.equal(cache.stats().entries, 3);
  assert.equal(cache.stats().bytes, 64 * 64 * 4 * 3);

  // Touch tile 1 so tile 2 becomes LRU.
  assert.equal(cache.get(1, "reg", 64)?.key, "1:reg:64");
  cache.set(4, "reg", 64, { id: "4-64" });
  assert.deepEqual(evicted, ["2:reg:64"]);
  assert.equal(cache.get(2, "reg", 64), undefined);
  assert.ok(cache.stats().bytes <= cache.stats().maxBytes);

  // Separate mode keys ("reg" vs "orig") do not collide, and getBest finds nearest LOD.
  const lodCache = atlasCanvas.createTileCache({ maxBytes: 10 * 1024 * 1024 });
  lodCache.set(11, "reg", 32, { id: "reg-32" });
  lodCache.set(11, "reg", 128, { id: "reg-128" });
  lodCache.set(11, "orig", 64, { id: "orig-64" });
  assert.equal(lodCache.getBest(11, "reg", 91)?.lod, 128);
  assert.equal(lodCache.getBest(11, "reg", 27)?.lod, 32);
  assert.equal(lodCache.getBest(11, "orig", 128)?.lod, 64);
});

// ---------------------------------------------------------------------------
// 4. Triangle & Grid layouts, O(1) hitTest, visibleRange at n = 324 & n = 1024
// ---------------------------------------------------------------------------

void test("Triangle layout at n = 324 and n = 1024 aligns right edges and keeps half-tile grid gap", () => {
  for (const [maxN, expectedRow, expectedWidest] of [
    [324, 18, 35],
    [1024, 32, 63],
  ]) {
    const cases = syntheticCases(maxN ?? 324);
    const layout = atlasCanvas.computeLayout({
      maxN,
      view: "triangle",
      size: "medium",
      scale: "row",
      viewportWidth: 1280,
      cases,
    });
    assert.equal(layout.maxRow, expectedRow);
    assert.equal(layout.numRows, (expectedRow ?? 18) - 1);
    assert.equal(layout.widest, expectedWidest);
    assert.equal(layout.hasAnySeparator, true);

    // Visual row 1 merges n = 1 (1x1) alongside n = 2, 3, 4 (2x2) with the half-tile separator.
    const r1 = atlasCanvas.tileRect(layout, 1);
    const r2 = atlasCanvas.tileRect(layout, 2);
    const r3 = atlasCanvas.tileRect(layout, 3);
    const r4 = atlasCanvas.tileRect(layout, 4);
    assert.equal(r1.y, 0);
    assert.equal(r2.y, 0);
    assert.equal(r3.y, 0);
    assert.equal(r4.y, 0);
    assert.ok(Math.abs(r4.x + r4.width - layout.canvasRight) < 1e-9, "row 1 square 4 misaligned");
    const row1Gap = r2.x - (r1.x + r1.width);
    assert.ok(
      Math.abs(row1Gap - (layout.colGap + layout.gridSeparator)) < 1e-9,
      `row 1 separator mismatch: ${row1Gap}`,
    );
    assert.ok(Math.abs(r3.x - (r2.x + r2.width) - layout.colGap) < 1e-9);
    assert.ok(Math.abs(r4.x - (r3.x + r3.width) - layout.colGap) < 1e-9);
    assert.equal(
      atlasCanvas.hitTest(layout, r1.x + r1.width + row1Gap * 0.5, r1.y + r1.height * 0.5),
      null,
    );
    // Row-scale ratio keeps mathematical rows (k = 1 for n = 1, k = 2 for n = 2..4): full 1.0, no ref frame.
    for (const [n, side] of [
      [1, 1],
      [2, 2],
      [3, 2],
      [4, 2],
    ]) {
      const box = atlasCanvas.drawingRect(
        atlasCanvas.tileRect(layout, n ?? 1),
        layout.cellPadding,
        n ?? 1,
        side ?? 1,
        "row",
        layout.largestSide,
      );
      assert.equal(box.ratio, 1, `n=${n} ratio`);
      assert.equal(box.showReferenceFrame, false, `n=${n} reference frame`);
    }

    // Every perfect square k^2 for k >= 2 ends at the exact same right edge `canvasRight`.
    for (let k = 2; k <= layout.maxRow; k += 1) {
      const sqRect = atlasCanvas.tileRect(layout, k * k);
      assert.ok(
        Math.abs(sqRect.x + sqRect.width - layout.canvasRight) < 1e-9,
        `row ${k} square ${k * k} misaligned`,
      );
      const expectedY = (k - 2) * (layout.tileHeight + layout.rowGap);
      assert.ok(Math.abs(sqRect.y - expectedY) < 1e-9, `row ${k} y mismatch`);
      // Mixed rows keep exact `gridSeparator = drawingSlot / 2` between prefix and grid suffix.
      const boundary = layout.gridStarts[k];
      const first = (k - 1) * (k - 1) + 1;
      if (boundary !== undefined && boundary > first) {
        const before = atlasCanvas.tileRect(layout, boundary - 1);
        const after = atlasCanvas.tileRect(layout, boundary);
        const gap = after.x - (before.x + before.width);
        assert.ok(
          Math.abs(gap - (layout.colGap + layout.gridSeparator)) < 1e-9,
          `row ${k} separator mismatch: ${gap}`,
        );
        // Pointer right in the middle of the separator misses both tiles.
        const sepMidX = before.x + before.width + gap * 0.5;
        assert.equal(atlasCanvas.hitTest(layout, sepMidX, before.y + before.height * 0.5), null);
      }
    }
  }

  // Edge cases maxN = 1..5 preserve valid numRows, widest, separator, hitTest, and visibleRange.
  for (const maxN of [1, 2, 3, 4, 5]) {
    const cases = syntheticCases(maxN);
    const layout = atlasCanvas.computeLayout({
      maxN,
      view: "triangle",
      size: "medium",
      scale: "row",
      viewportWidth: 1280,
      cases,
    });
    assert.equal(layout.numRows, maxN >= 5 ? 2 : 1, `maxN=${maxN}`);
    assert.equal(layout.hasAnySeparator, maxN >= 2, `maxN=${maxN}`);
    assert.equal(layout.widest, Math.max(2 * layout.maxRow - 1, Math.min(4, maxN)), `maxN=${maxN}`);
    for (let n = 1; n <= maxN; n += 1) {
      const r = atlasCanvas.tileRect(layout, n);
      assert.equal(atlasCanvas.hitTest(layout, r.x + r.width * 0.5, r.y + r.height * 0.5), n);
    }
    const allVisible = atlasCanvas.visibleRange(
      layout,
      { x: 0, y: 0, width: layout.contentWidth, height: layout.totalHeight },
      0,
    );
    assert.deepEqual(
      [...allVisible],
      Array.from({ length: maxN }, (_, i) => i + 1),
      `maxN=${maxN}`,
    );
  }
});

void test("O(1) hitTest round-trips every single tile in Triangle and Grid at n = 324 and n = 1024", () => {
  const cases1024 = syntheticCases(1024);
  for (const maxN of [324, 1024]) {
    for (const view of /** @type {AtlasView[]} */ (["triangle", "grid"])) {
      const layout = atlasCanvas.computeLayout({
        maxN,
        view,
        size: "small",
        scale: "row",
        viewportWidth: 1280,
        cases: cases1024.slice(0, maxN),
      });
      for (let n = 1; n <= maxN; n += 1) {
        const r = atlasCanvas.tileRect(layout, n);
        assert.equal(
          atlasCanvas.hitTest(layout, r.x + r.width * 0.5, r.y + r.height * 0.5),
          n,
          `round-trip failed for ${view} maxN=${maxN} n=${n}`,
        );
      }
      assert.equal(atlasCanvas.hitTest(layout, -10, 10), null);
      assert.equal(atlasCanvas.hitTest(layout, 10, -10), null);
      assert.equal(atlasCanvas.hitTest(layout, 10, layout.totalHeight + 20), null);
    }
  }
});

void test("O(1) visibleRange matches brute-force intersection and culls off-screen tiles at n = 1024", () => {
  const cases1024 = syntheticCases(1024);
  for (const view of /** @type {AtlasView[]} */ (["triangle", "grid"])) {
    const layout = atlasCanvas.computeLayout({
      maxN: 1024,
      view,
      size: "medium",
      scale: "row",
      viewportWidth: 1280,
      cases: cases1024,
    });
    const windows = [
      { x: layout.canvasRight - 1280, y: 0, width: 1280, height: 900 },
      { x: layout.canvasLeft + 200, y: 1200, width: 1280, height: 900 },
      { x: layout.canvasLeft, y: layout.totalHeight - 900, width: 1280, height: 900 },
    ];
    for (const win of windows) {
      const fast = atlasCanvas.visibleRange(layout, win, 0);
      /** @type {number[]} */
      const brute = [];
      for (let n = 1; n <= 1024; n += 1) {
        const r = atlasCanvas.tileRect(layout, n);
        if (
          r.x + r.width >= win.x &&
          r.x <= win.x + win.width &&
          r.y + r.height >= win.y &&
          r.y <= win.y + win.height
        ) {
          brute.push(n);
        }
      }
      assert.deepEqual(
        [...fast],
        brute,
        `visibleRange mismatch for ${view} at (${win.x}, ${win.y})`,
      );
      // Even at n = 1024, a 1280x900 viewport touches only a small fraction of 1,024 tiles.
      assert.ok(fast.length < 200, `expected strong culling at n=1024, got ${fast.length}`);
    }
  }
});

void test("drawingRect anchors Row scale at bottom-left, Global centered, and Fixed full slot", () => {
  const tile = { x: 100, y: 200, width: 110, height: 130 };
  const pad = 5;
  // n = 5 has row = 3, side = 2 + sqrt(1/2) ~ 2.7071 < 3
  const side5 = 2 + Math.SQRT1_2;

  const rowBox = atlasCanvas.drawingRect(tile, pad, 5, side5, "row", 18);
  assert.equal(rowBox.slotSize, 100);
  assert.equal(rowBox.showReferenceFrame, true);
  assert.equal(rowBox.x, 105);
  assert.ok(Math.abs(rowBox.y + rowBox.size - (205 + 100)) < 1e-9);
  assert.ok(Math.abs(rowBox.ratio - side5 / 3) < 1e-12);

  // Perfect square n = 9 has side = 3 == row(9) -> no outer reference frame.
  const sqRowBox = atlasCanvas.drawingRect(tile, pad, 9, 3, "row", 18);
  assert.equal(sqRowBox.showReferenceFrame, false);
  assert.equal(sqRowBox.ratio, 1);

  const globalBox = atlasCanvas.drawingRect(tile, pad, 9, 3, "global", 18);
  assert.equal(globalBox.showReferenceFrame, false);
  assert.ok(Math.abs(globalBox.ratio - 3 / 18) < 1e-12);
  assert.ok(Math.abs(globalBox.x + globalBox.size / 2 - (105 + 50)) < 1e-9);

  const fixedBox = atlasCanvas.drawingRect(tile, pad, 5, side5, "fixed", 18);
  assert.equal(fixedBox.ratio, 1);
  assert.equal(fixedBox.size, 100);
  assert.equal(fixedBox.showReferenceFrame, false);
});

// ---------------------------------------------------------------------------
// 5. Scroll-follow camera trajectories at n = 324 and n = 1024
// ---------------------------------------------------------------------------

void test("computeFollowPlan and computeFollowCamera stay bounded and smooth at n = 324 and n = 1024", () => {
  assert.ok(atlasView !== undefined);
  for (const maxN of [324, 1024]) {
    const cases = syntheticCases(maxN);
    const stageWidth = 1280;
    const stageHeight = 900;
    const layout = atlasCanvas.computeLayout({
      maxN,
      view: "triangle",
      size: "xlarge",
      scale: "row",
      viewportWidth: stageWidth,
      followNumberPx: 38.4,
      cases,
    });
    const tiles = {
      small: atlasView.tileAt(stageWidth, 102.4, 0.667, 8),
      medium: atlasView.tileAt(stageWidth, 102.4, 1, 8),
      large: atlasView.tileAt(stageWidth, 102.4, 1.5, 8),
      xlarge: atlasView.tileAt(stageWidth, 102.4, 2.25, 8),
    };
    const plan = atlasCanvas.computeFollowPlan({
      layout,
      stageWidth,
      stageHeight,
      tiles,
      across: 0.333,
      followNumberPx: 38.4,
      legibleNumberPx: 10.4,
    });

    assert.equal(plan.tops.length, layout.numRows);
    assert.equal(plan.spans.length, layout.numRows);
    assert.ok(Number.isFinite(plan.end) && plan.end > 0);
    assert.ok(Number.isFinite(plan.runway) && plan.runway > 0);
    assert.ok(plan.least > 0 && plan.least < 1);

    // Sweep scroll from 0 to end + runway and check monotonic zoom & finite camera values.
    let prevZoom = 1.0001;
    let prevScrolled = 0;
    let nudge = 0;
    const totalScroll = plan.end + plan.runway;
    const steps = 60;
    for (let i = 0; i <= steps; i += 1) {
      const scrolled = (totalScroll * i) / steps;
      const frame = atlasCanvas.computeFollowCamera(plan, scrolled, prevScrolled, nudge, scrolled);
      assert.ok(Number.isFinite(frame.camera.translateX));
      assert.ok(Number.isFinite(frame.camera.translateY));
      assert.ok(frame.reading.zoom <= prevZoom + 1e-9);
      assert.ok(frame.reading.zoom >= plan.least - 1e-9);
      prevZoom = frame.reading.zoom;
      prevScrolled = scrolled;
      nudge = frame.reading.nudge;
    }

    // At the end of the runway, the widest row's left edge rests cleanly at x = 0.
    const finalFrame = atlasCanvas.computeFollowCamera(
      plan,
      totalScroll,
      totalScroll,
      0,
      totalScroll,
    );
    const widestSpan = plan.spans.at(-1) ?? 0;
    const leftEdgeScreen =
      finalFrame.camera.translateX + (plan.right - widestSpan) * finalFrame.camera.zoom;
    assert.ok(Math.abs(leftEdgeScreen) < 1, `final left edge ${leftEdgeScreen} for maxN=${maxN}`);
  }
});

// ---------------------------------------------------------------------------
// 6. FLIP interpolation (Grid <-> Triangle, Range 324 <-> 1024, reduced motion)
// ---------------------------------------------------------------------------

void test("easeFlip and interpolateTiles interpolate mid-flight and handle 324 <-> 1024 transitions", () => {
  assert.equal(atlasCanvas.easeFlip(0), 0);
  assert.equal(atlasCanvas.easeFlip(1), 1);
  let prev = 0;
  for (let i = 1; i <= 20; i += 1) {
    const val = atlasCanvas.easeFlip(i / 20);
    assert.ok(val >= prev && val <= 1);
    prev = val;
  }

  const cases1024 = syntheticCases(1024);
  const sides = new Map(cases1024.map((c) => [c.n, c.side]));
  const tri324 = atlasCanvas.computeLayout({
    maxN: 324,
    view: "triangle",
    size: "medium",
    viewportWidth: 1280,
    cases: cases1024.slice(0, 324),
  });
  const grid324 = atlasCanvas.computeLayout({
    maxN: 324,
    view: "grid",
    size: "medium",
    viewportWidth: 1280,
    cases: cases1024.slice(0, 324),
  });
  const camTri = { translateX: -(tri324.contentWidth - 1280), translateY: 0, zoom: 1 };
  const camGrid = { translateX: 0, translateY: 0, zoom: 1 };

  const mid = atlasCanvas.interpolateTiles(tri324, camTri, grid324, camGrid, 0.5, 1280, 900, sides);
  assert.ok(mid.length > 0);
  const tile1 = mid.find((t) => t.n === 1);
  assert.ok(tile1 !== undefined);
  assert.equal(tile1.opacity, 1);

  // Reduced motion (progress = 1) lands exactly on final Grid position.
  const end = atlasCanvas.interpolateTiles(tri324, camTri, grid324, camGrid, 1, 1280, 900, sides);
  const end1 = end.find((t) => t.n === 1);
  const target1 = atlasCanvas.tileRect(grid324, 1);
  assert.ok(end1 !== undefined);
  assert.ok(Math.abs(end1.x - target1.x) < 1e-6);
  assert.ok(Math.abs(end1.y - target1.y) < 1e-6);

  // Expanding range 324 -> 1024 reveals newly added rows with 0 < opacity < 1 at mid-flight.
  const grid1024 = atlasCanvas.computeLayout({
    maxN: 1024,
    view: "grid",
    size: "small",
    viewportWidth: 1280,
    cases: cases1024,
  });
  const revealCam = { translateX: 0, translateY: -grid324.totalHeight + 200, zoom: 1 };
  const expanded = atlasCanvas.interpolateTiles(
    grid324,
    revealCam,
    grid1024,
    revealCam,
    0.5,
    1280,
    900,
    sides,
  );
  const added = expanded.filter((t) => t.n > 324);
  assert.ok(added.length > 0, "expected newly revealed tiles above 324");
  assert.ok(added.every((t) => t.opacity > 0 && t.opacity < 1));

  // Standalone load without SiteAtlasView also works identically.
  const standalone = load(false).canvas;
  assert.equal(standalone.quantizeLod(100), atlasCanvas.quantizeLod(100));
  assert.equal(standalone.synthesizeGridSquares(9).length, 9);
});

// ---------------------------------------------------------------------------
// 7. Shared frame stroke width, flush interior mode, and caption legibility
// ---------------------------------------------------------------------------

void test("frameStrokeWidth matches SVG 4.8/408 ratio clamped to [0.75, 1.5] and drawContainerOutline controls flush interior", () => {
  const ratio = 4.8 / 408;
  assert.equal(atlasCanvas.frameStrokeWidth(0), 0.75);
  assert.equal(atlasCanvas.frameStrokeWidth(-10), 0.75);
  assert.equal(atlasCanvas.frameStrokeWidth(Number.NaN), 0.75);
  assert.equal(atlasCanvas.frameStrokeWidth(34), 0.75);
  assert.ok(Math.abs(atlasCanvas.frameStrokeWidth(100) - 100 * ratio) < 1e-12);
  assert.equal(atlasCanvas.frameStrokeWidth(240), 1.5);

  // Mock 2D canvas surface that records fillRect / strokeRect geometry.
  const makeMockCanvas = () => {
    /** @type {{ x: number, y: number, w: number, h: number, fillStyle: string }[]} */
    const fills = [];
    /** @type {{ x: number, y: number, w: number, h: number, strokeStyle: string, lineWidth: number }[]} */
    const strokes = [];
    const ctx = {
      fillStyle: "",
      strokeStyle: "",
      lineWidth: 1,
      globalAlpha: 1,
      lineJoin: "miter",
      imageSmoothingEnabled: true,
      imageSmoothingQuality: "high",
      setTransform() {},
      clearRect() {},
      save() {},
      restore() {},
      beginPath() {},
      rect() {},
      stroke() {},
      /**
       * @param {number} x
       * @param {number} y
       * @param {number} w
       * @param {number} h
       */
      fillRect(x, y, w, h) {
        fills.push({ x, y, w, h, fillStyle: this.fillStyle });
      },
      /**
       * @param {number} x
       * @param {number} y
       * @param {number} w
       * @param {number} h
       */
      strokeRect(x, y, w, h) {
        strokes.push({
          x,
          y,
          w,
          h,
          strokeStyle: this.strokeStyle,
          lineWidth: this.lineWidth,
        });
      },
    };
    return {
      width: 0,
      height: 0,
      fills,
      strokes,
      getContext(/** @type {string} */ kind) {
        return kind === "2d" ? ctx : null;
      },
    };
  };

  const bundleMeta = {
    palette: ["#257260", "#dd87b8"],
    grid_fill: "#257260",
    grid_shades: ["#257260", "#36816e", "#4b9582", "#5fa995", "#75beaa"],
  };
  const gridCase = {
    n: 4,
    k: 2,
    side: 2,
    grid: true,
    has_original: false,
    credit: "test",
  };

  // Default (drawContainerOutline omitted -> true): pads interior and strokes outer container.
  const withOutline = makeMockCanvas();
  assert.equal(
    atlasCanvas.drawCaseToCanvas(withOutline, gridCase, "reg", 128, bundleMeta, null, {
      background: "#ffffff",
      strokeColor: "#17202a",
      containerStrokeColor: "#17202a",
      supersample: false,
    }),
    true,
  );
  assert.ok((withOutline.fills[0]?.x ?? 0) >= 1);
  assert.equal(withOutline.strokes.length, 1);
  assert.equal(withOutline.strokes[0]?.strokeStyle, "#17202a");

  // Flush interior mode (drawContainerOutline: false): fills full (0, 0, lod, lod) with zero container strokeRect.
  const flushInterior = makeMockCanvas();
  assert.equal(
    atlasCanvas.drawCaseToCanvas(flushInterior, gridCase, "reg", 128, bundleMeta, null, {
      background: "#ffffff",
      strokeColor: "#17202a",
      containerStrokeColor: "#17202a",
      drawContainerOutline: false,
      supersample: false,
    }),
    true,
  );
  assert.equal(flushInterior.fills[0]?.x, 0);
  assert.equal(flushInterior.fills[0]?.y, 0);
  assert.equal(flushInterior.fills[0]?.w, 128);
  assert.equal(flushInterior.fills[0]?.h, 128);
  assert.equal(flushInterior.strokes.length, 0);

  // Caption legibility preserves >= 8px unchanged and keeps XS captions >= 7.5px within tileWidth.
  assert.equal(atlasCanvas.captionFontSize(10.4, 52), 10.4);
  assert.equal(atlasCanvas.captionFontSize(12, 72), 12);
  assert.equal(atlasCanvas.captionFontSize(6.93, 35), 8);
  assert.ok(atlasCanvas.captionFontSize(6.93, 35) * 2.32 < 35);
  assert.ok(Math.abs(atlasCanvas.captionFontSize(5.0, 24) - 24 * 0.24) < 1e-9);
});

// ---------------------------------------------------------------------------
// 8. Mobile vs desktop preview arc zoom path at n = 1024 and invariance at n = 324
// ---------------------------------------------------------------------------

void test("computeFollowPlan gives mobile an extra XS zoom-out tier at n = 1024 while keeping n = 324 and desktop unchanged", () => {
  assert.ok(atlasView !== undefined);
  const cases1024 = syntheticCases(1024);

  /**
   * @param {number} maxN
   * @param {number} stageWidth
   * @param {number} stageHeight
   */
  const planFor = (maxN, stageWidth, stageHeight) => {
    assert.ok(atlasView !== undefined);
    const cellMin = stageWidth <= 640 ? 4.6 * 16 : 6.4 * 16;
    const gap = stageWidth <= 640 ? 0.35 * 16 : 0.5 * 16;
    const layout = atlasCanvas.computeLayout({
      maxN,
      view: "triangle",
      size: "xlarge",
      scale: "row",
      viewportWidth: stageWidth,
      cellMin,
      gap,
      followNumberPx: 38.4,
      cases: cases1024.slice(0, maxN),
    });
    const tiles = {
      small: atlasView.tileAt(stageWidth, cellMin, 0.667, gap),
      medium: atlasView.tileAt(stageWidth, cellMin, 1, gap),
      large: atlasView.tileAt(stageWidth, cellMin, 1.5, gap),
      xlarge: atlasView.tileAt(stageWidth, cellMin, 2.25, gap),
    };
    const baseLeast = Math.min(1, Math.max(tiles.small / tiles.xlarge, 10.4 / 38.4));
    const plan = atlasCanvas.computeFollowPlan({
      layout,
      stageWidth,
      stageHeight,
      offset: 120,
      blockTopDoc: 400,
      tiles,
      across: 0.333,
      followNumberPx: 38.4,
      legibleNumberPx: 10.4,
    });
    return { layout, tiles, baseLeast, plan };
  };

  /** @type {readonly [number, number][]} */
  const mobileAndTablet = [
    [390, 844],
    [430, 932],
    [600, 900],
    [768, 1024],
  ];
  /** @type {readonly [number, number][]} */
  const desktop = [
    [1280, 900],
    [1440, 900],
  ];

  // 1. Invariance at maxN = 324 (maxRow = 18): every viewport keeps exact baseline `baseLeast`.
  for (const [w, h] of [...mobileAndTablet, [1024, 900], ...desktop]) {
    const { baseLeast, plan } = planFor(324, w ?? 1280, h ?? 900);
    assert.ok(
      Math.abs(plan.least - baseLeast) < 1e-12,
      `maxN=324 least drifted at ${w}x${h}: ${plan.least} vs ${baseLeast}`,
    );
  }

  // 2. Desktop (>= 1200px) at maxN = 1024 keeps exact baseline `baseLeast`.
  for (const [w, h] of desktop) {
    const { baseLeast, plan } = planFor(1024, w ?? 1280, h ?? 900);
    assert.ok(
      Math.abs(plan.least - baseLeast) < 1e-12,
      `desktop ${w}x${h} least drifted at maxN=1024: ${plan.least} vs ${baseLeast}`,
    );
  }

  // 3. Intermediate 1024x900 blends smoothly between XS and Small.
  const mid1024 = planFor(1024, 1024, 900);
  assert.ok(mid1024.plan.least < mid1024.baseLeast);
  assert.ok(mid1024.plan.least > mid1024.baseLeast * (2 / 3));

  // 4. Mobile & tablet (<= 768px) at maxN = 1024 reach one full 2/3 geometric step below Small,
  //    unfold zoom cleanly toward the bottom (~75%..88% of `end`), keep legible captions,
  //    stay bounded/monotonic down and reversible going back up.
  for (const [w, h] of mobileAndTablet) {
    const stageWidth = w ?? 390;
    const stageHeight = h ?? 844;
    const { layout, baseLeast, plan } = planFor(1024, stageWidth, stageHeight);

    assert.ok(
      Math.abs(plan.least - baseLeast * (2 / 3)) < 1e-9,
      `expected exact 2/3 extra step at ${stageWidth}x${stageHeight}: ${plan.least} vs ${baseLeast * (2 / 3)}`,
    );

    const zoomEndShare = (plan.zoomFrom + plan.zoomLength) / plan.end;
    assert.ok(
      zoomEndShare >= 0.75 && zoomEndShare <= 0.9,
      `expected mobile zoom completion in [0.75, 0.90] at ${stageWidth}x${stageHeight}, got ${zoomEndShare.toFixed(3)}`,
    );

    const bottomTileWidth = layout.tileWidth * plan.least;
    const bottomStride = (layout.tileWidth + layout.colGap) * plan.least;
    const tilesAcross = stageWidth / bottomStride;
    assert.ok(
      tilesAcross >= 10.5 && tilesAcross <= 17,
      `expected 11..16 tiles across at ${stageWidth}x${stageHeight}, got ${tilesAcross.toFixed(2)}`,
    );

    const drawnCaptionPx = atlasCanvas.captionFontSize(38.4 * plan.least, bottomTileWidth);
    assert.ok(drawnCaptionPx >= 7.5, `caption too small (${drawnCaptionPx}px) at ${stageWidth}px`);
    assert.ok(
      drawnCaptionPx * 2.4 < bottomTileWidth,
      `4-digit caption (${(drawnCaptionPx * 2.4).toFixed(1)}px) risks overlapping tile (${bottomTileWidth.toFixed(1)}px)`,
    );

    // Top row (n = 1, 2, 3, 4) starts cleanly at x = 0 on mobile/tablet where 4 XL tiles exceed stageWidth.
    const topFrame = atlasCanvas.computeFollowCamera(plan, -plan.focus, -plan.focus, 0, 100);
    const r1Right = topFrame.camera.translateX + plan.right * topFrame.camera.zoom;
    const r1Left = r1Right - (plan.spans[0] ?? 0) * topFrame.camera.zoom;
    assert.ok(
      r1Left >= -1 && r1Left < stageWidth / 2,
      `row 1 left edge ${r1Left} out of bounds at ${stageWidth}x${stageHeight}`,
    );
    if ((plan.spans[0] ?? 0) * topFrame.camera.zoom > stageWidth) {
      assert.ok(
        Math.abs(r1Left) < 1,
        `wide row 1 not anchored at left edge (${r1Left}) at ${stageWidth}x${stageHeight}`,
      );
    } else {
      assert.ok(
        Math.abs((r1Left + r1Right) / 2 - stageWidth / 2) < 1,
        `row 1 not centered at ${stageWidth}x${stageHeight}`,
      );
    }

    // Sweep down and back up: monotone zoom, bounded shift <= range, reversible, flush left end.
    const totalScroll = plan.end + plan.runway;
    const steps = 80;
    /** @type {FollowCameraResult[]} */
    const downFrames = [];
    let prevZoom = 1.0001;
    let prevScrolled = 0;
    for (let i = 0; i <= steps; i += 1) {
      const scrolled = (totalScroll * i) / steps;
      const frame = atlasCanvas.computeFollowCamera(
        plan,
        scrolled,
        prevScrolled,
        0,
        scrolled + 520,
      );
      downFrames.push(frame);
      assert.ok(Number.isFinite(frame.camera.translateX));
      assert.ok(Number.isFinite(frame.camera.translateY));
      assert.ok(frame.reading.zoom <= prevZoom + 1e-9);
      assert.ok(frame.reading.zoom >= plan.least - 1e-9);
      const range = Math.max(0, (plan.spans.at(-1) ?? 0) * frame.camera.zoom - stageWidth);
      const shift = -frame.reading.pan;
      assert.ok(shift <= range + 1e-6, `shift ${shift} exceeded range ${range}`);
      assert.ok(shift >= -stageWidth / 2 - 1e-6, `shift ${shift} below lower bound`);
      prevZoom = frame.reading.zoom;
      prevScrolled = scrolled;
    }

    // Reversibility going back up from bottom to top.
    for (let i = steps; i >= 0; i -= 1) {
      const scrolled = (totalScroll * i) / steps;
      const upFrame = atlasCanvas.computeFollowCamera(
        plan,
        scrolled,
        prevScrolled,
        0,
        scrolled + 520,
      );
      const downFrame = downFrames[i];
      assert.ok(downFrame !== undefined);
      assert.ok(Math.abs(upFrame.camera.zoom - downFrame.camera.zoom) < 1e-12);
      assert.ok(Math.abs(upFrame.camera.translateX - downFrame.camera.translateX) < 1e-9);
      assert.ok(Math.abs(upFrame.camera.translateY - downFrame.camera.translateY) < 1e-9);
      prevScrolled = scrolled;
    }

    // Widest bottom row lands flush at x = 0 at the end of the runway.
    const lastFrame = downFrames[steps];
    assert.ok(lastFrame !== undefined);
    const widestSpan = plan.spans.at(-1) ?? 0;
    const leftEdgeEnd =
      lastFrame.camera.translateX + (plan.right - widestSpan) * lastFrame.camera.zoom;
    assert.ok(
      Math.abs(leftEdgeEnd) < 1,
      `bottom row left edge ${leftEdgeEnd} at ${stageWidth}x${stageHeight}`,
    );
  }
});
