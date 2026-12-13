// Phase 4 Canvas 2D Tiled/LOD Atlas Renderer (`globalThis.SiteAtlasCanvas`).
//
// Renders 1..1024+ square-packing cases from quantized `SQPB` v1 binary shards plus
// procedural canonical grids onto a single strictly viewport-sized DPR-aware `<canvas>`.
//
// Pure functions are exported on `globalThis.SiteAtlasCanvas` so Node unit tests verify
// binary decoding, canonical grid synthesis, O(1) layout/hit-test/visibility geometry,
// `2^(1/4)`-stepped LOD quantization and LRU memory capping, analytical scroll-follow
// camera trajectories, and FLIP interpolation without requiring a DOM.

(() => {
  const SHARD_MAGIC = "SQPB";
  const BUNDLE_VERSION = 1;
  const HEADER_BYTES = 16;
  const RECORD_BYTES = 8;
  const COORD_MAX = 65535;
  const ANGLE_STEPS = 65536;
  const QUARTER_TURN = Math.PI / 2;
  const SQ_FLAG_AXIS_ALIGNED = 1;

  const DEFAULT_CELL_MIN = 102.4;
  const DEFAULT_GAP = 8;
  const DEFAULT_CELL_PADDING = 4.8;
  const DEFAULT_ROOT_PX = 16;
  const DEFAULT_FOLLOW_NUMBER = 38.4;
  const DEFAULT_LEGIBLE_NUMBER = 10.4;
  const DEFAULT_FOLLOW_ACROSS = 0.333;
  const DEFAULT_MOVE_DURATION = 360;
  const DEFAULT_CACHE_BYTES = 48 * 1024 * 1024;
  const DEFAULT_FRAME_BUDGET_MS = 6;
  const DEFAULT_GRID_FILL = "#257260";

  const FOCUS = 0.5;
  const EASE = 0.2;
  const PAN_BEND = 0.25;
  const LAUNCH = 0.6;
  const TOOLBAR = 0.2;

  // Shared outer container & row-reference stroke proportion matching the SVG renderer (4.8 / 408).
  const FRAME_STROKE_RATIO = 4.8 / 408;
  const FRAME_STROKE_MIN = 0.75;
  const FRAME_STROKE_MAX = 1.5;

  // Extended-horizon (`maxRow > 18`, e.g. n = 1..1024) narrow/mobile follow zoom arc:
  // adds one geometric `2/3` step (`XS`) below `Small` on <= 768px displays, smoothly
  // tapering back to the desktop baseline by 1200px while keeping `maxRow <= 18` unchanged.
  const FOLLOW_EXTENDED_MIN_ROW = 18;
  const FOLLOW_NARROW_FULL_WIDTH = 768;
  const FOLLOW_NARROW_TAPER_WIDTH = 1200;
  const FOLLOW_EXTRA_STEP = 2 / 3;
  const FOLLOW_NARROW_ZOOM_END_SHARE = 0.82;
  const CAPTION_MIN_LEGIBLE_PX = 8;
  const CAPTION_MAX_WIDTH_RATIO = 0.24;

  /** @type {readonly AtlasSize[]} */
  const SIZES = ["small", "medium", "large", "xlarge"];

  /** @type {Readonly<Record<AtlasSize, number>>} */
  const SIZE_SCALES = Object.freeze({
    small: 0.667,
    medium: 1,
    large: 1.5,
    xlarge: 2.25,
  });

  /** @type {readonly string[]} */
  const DEFAULT_GRID_SHADES = Object.freeze([
    "#257260",
    "#36816e",
    "#4b9582",
    "#5fa995",
    "#75beaa",
  ]);

  // ---------------------------------------------------------------------------
  // Shared math delegation to `SiteAtlasView` with identical pure fallbacks
  // ---------------------------------------------------------------------------

  /** @returns {SiteAtlasViewApi | undefined} */
  function viewApi() {
    /** @type {SiteAtlasViewApi | undefined} */
    const api = globalThis.SiteAtlasView;
    return typeof api === "object" && api !== null ? api : undefined;
  }

  /**
   * Mathematical triangle row k with (k - 1)^2 < n <= k^2.
   * @param {number} n
   * @returns {number}
   */
  function rowOf(n) {
    const api = viewApi();
    if (api !== undefined) {
      return api.row(n);
    }
    let k = Math.max(1, Math.ceil(Math.sqrt(n)));
    while ((k - 1) * (k - 1) >= n && k > 1) {
      k -= 1;
    }
    while (k * k < n) {
      k += 1;
    }
    return k;
  }

  /**
   * Longest visual triangle row length when cases 1..last show:
   * max(2 * row(last) - 1, min(4, last)) since n = 1 joins n = 2..4 on the top row.
   * @param {number} last
   * @returns {number}
   */
  function widestOf(last) {
    const api = viewApi();
    if (api !== undefined) {
      return api.widest(last);
    }
    return Math.max(2 * rowOf(last) - 1, Math.min(4, last));
  }

  /**
   * @param {number} width
   * @param {number} least
   * @param {number} most
   * @param {number} scale
   * @param {number} gap
   * @returns {number}
   */
  function perLineAtOf(width, least, most, scale, gap) {
    const api = viewApi();
    if (api !== undefined) {
      return api.perLineAt(width, least, most, scale, gap);
    }
    const scaled = least * (scale > 0 ? scale : 1);
    if (!(width > 0) || !(scaled > 0)) {
      return Math.max(1, most);
    }
    return Math.max(1, Math.min(most, Math.floor((width + gap) / (scaled + gap))));
  }

  /**
   * @param {number} width
   * @param {number} least
   * @param {number} scale
   * @param {number} gap
   * @returns {number}
   */
  function tileAtOf(width, least, scale, gap) {
    const api = viewApi();
    if (api !== undefined) {
      return api.tileAt(width, least, scale, gap);
    }
    const per = perLineAtOf(width, least, Number.POSITIVE_INFINITY, scale, gap);
    return Number.isFinite(per) ? (width - (per - 1) * gap) / per : Number.NaN;
  }

  /**
   * @param {number} from
   * @param {number} to
   * @param {number} through
   * @returns {number}
   */
  function betweenOf(from, to, through) {
    const api = viewApi();
    return api !== undefined ? api.between(from, to, through) : from + (to - from) * through;
  }

  /**
   * @param {number} t
   * @returns {number}
   */
  function smootherstepOf(t) {
    const api = viewApi();
    if (api !== undefined) {
      return api.smootherstep(t);
    }
    const x = Math.min(1, Math.max(0, Number.isFinite(t) ? t : t > 0 ? 1 : 0));
    return x * x * x * (x * (6 * x - 15) + 10);
  }

  /**
   * @param {readonly number[]} values
   * @param {number} index
   * @param {number} through
   * @returns {number}
   */
  function curveOf(values, index, through) {
    const api = viewApi();
    if (api !== undefined) {
      return api.curve(values, index, through);
    }
    /** @param {number} at */
    const value = (at) => values[Math.min(values.length - 1, Math.max(0, at))] ?? 0;
    const before = value(index - 1);
    const here = value(index);
    const next = value(index + 1);
    const after = value(index + 2);
    /** @param {number} a @param {number} b @param {number} c */
    const slope = (a, b, c) => {
      const left = b - a;
      const right = c - b;
      if (left * right <= 0) {
        return 0;
      }
      return (
        Math.sign(right) *
        Math.min(Math.abs(left + right) / 2, 3 * Math.min(Math.abs(left), Math.abs(right)))
      );
    };
    const t = through;
    return (
      (2 * t ** 3 - 3 * t ** 2 + 1) * here +
      (t ** 3 - 2 * t ** 2 + t) * slope(before, here, next) +
      (-2 * t ** 3 + 3 * t ** 2) * next +
      (t ** 3 - t ** 2) * slope(here, next, after)
    );
  }

  /**
   * @param {readonly number[]} tops
   * @param {number} at
   * @returns {{ index: number, through: number }}
   */
  function alongOf(tops, at) {
    const api = viewApi();
    if (api !== undefined) {
      return api.along(tops, at);
    }
    let index = 0;
    while (index + 1 < tops.length && (tops[index + 1] ?? at) <= at) {
      index += 1;
    }
    const top = tops[index];
    const next = tops[index + 1];
    if (top === undefined || next === undefined || !(next > top)) {
      return { index, through: 0 };
    }
    return { index, through: Math.min(1, Math.max(0, (at - top) / (next - top))) };
  }

  /**
   * @param {number} scrolled
   * @param {number} from
   * @param {number} length
   * @param {number} least
   * @returns {number}
   */
  function zoomAlongOf(scrolled, from, length, least) {
    const api = viewApi();
    if (api !== undefined) {
      return api.zoomAlong(scrolled, from, length, least);
    }
    if (!(least > 0) || !(least < 1)) {
      return 1;
    }
    if (!(length > 0)) {
      return scrolled < from ? 1 : least;
    }
    const bend = 0.25;
    const x = Math.min(1, Math.max(0, (scrolled - from) / length));
    const area = (/** @type {number} */ u) => u ** 6 - 3 * u ** 5 + 2.5 * u ** 4;
    const whole = 1 - bend;
    const r =
      x < bend
        ? (bend * area(x / bend)) / whole
        : x > 1 - bend
          ? (whole - bend * area((1 - x) / bend)) / whole
          : (x - bend / 2) / whole;
    return 1 - (1 - least) * r;
  }

  /**
   * @param {number} point
   * @param {number} start
   * @param {number} settled
   * @param {number} across
   * @returns {number}
   */
  function frameAtOf(point, start, settled, across) {
    const api = viewApi();
    if (api !== undefined) {
      return api.frameAt(point, start, settled, across);
    }
    if (!(settled > start)) {
      return across;
    }
    return betweenOf(0.5, across, smootherstepOf((point - start) / (settled - start)));
  }

  /**
   * @param {number} distance
   * @param {number} bend
   * @returns {number}
   */
  function settleOf(distance, bend) {
    const api = viewApi();
    if (api !== undefined) {
      return api.settle(distance, bend);
    }
    if (!(bend > 0)) {
      return Math.max(0, distance);
    }
    const t = Math.min(1, Math.max(0, distance / (2 * bend)));
    return 2 * bend * (t - t ** 6 + 3 * t ** 5 - 2.5 * t ** 4);
  }

  /**
   * @param {number} t
   * @returns {number}
   */
  function launchOf(t) {
    const api = viewApi();
    if (api !== undefined) {
      return api.launch(t);
    }
    if (!(t > 0)) {
      return 0;
    }
    if (!(t < 1)) {
      return t;
    }
    return t ** 3 * (15 + t * (-40 + t * (45 + t * (-24 + 5 * t))));
  }

  /**
   * @param {readonly number[]} ys
   * @param {readonly number[]} us
   * @param {number} scrolled
   * @returns {number}
   */
  function journeyOf(ys, us, scrolled) {
    const api = viewApi();
    if (api !== undefined) {
      return api.journey(ys, us, scrolled);
    }
    if (ys.length === 0) {
      return 0;
    }
    let low = 0;
    let high = ys.length - 1;
    if (scrolled <= (ys[0] ?? 0)) {
      return us[0] ?? 0;
    }
    if (scrolled >= (ys[high] ?? 0)) {
      return us[high] ?? 0;
    }
    while (high - low > 1) {
      const middle = (low + high) >> 1;
      if ((ys[middle] ?? 0) <= scrolled) {
        low = middle;
      } else {
        high = middle;
      }
    }
    const y0 = ys[low] ?? 0;
    const y1 = ys[high] ?? y0;
    return betweenOf(us[low] ?? 0, us[high] ?? 0, y1 > y0 ? (scrolled - y0) / (y1 - y0) : 0);
  }

  /**
   * @param {number} a
   * @param {number} b
   * @param {number} bend
   * @returns {number}
   */
  function smoothMaxOf(a, b, bend) {
    const api = viewApi();
    if (api !== undefined) {
      return api.smoothMax(a, b, bend);
    }
    if (!(bend > 0)) {
      return Math.max(a, b);
    }
    const near = Math.max(bend - Math.abs(a - b), 0) / bend;
    return Math.max(a, b) + (near * near * bend) / 4;
  }

  /**
   * @param {number} room
   * @param {number} width
   * @param {number} across
   * @param {number} bend
   * @param {number} [behind]
   * @returns {number}
   */
  function followLeftOf(room, width, across, bend, behind = 0) {
    const api = viewApi();
    if (api !== undefined) {
      return api.followLeft(room, width, across, bend, behind);
    }
    return smoothMaxOf(0, room / 2 - across * width - behind, bend);
  }

  /**
   * @param {number} tile
   * @param {Readonly<Record<AtlasSize, number>>} tiles
   * @returns {AtlasSize}
   */
  function nearestSizeOf(tile, tiles) {
    const api = viewApi();
    if (api !== undefined) {
      return api.nearestSize(tile, tiles);
    }
    /** @type {AtlasSize} */
    let best = "small";
    let distance = Number.POSITIVE_INFINITY;
    for (const each of SIZES) {
      const apart = Math.abs(Math.log(tile / tiles[each]));
      if (apart < distance) {
        best = each;
        distance = apart;
      }
    }
    return best;
  }

  /**
   * @param {number} n
   * @param {number} side
   * @returns {number}
   */
  function rowRatioOf(n, side) {
    const api = viewApi();
    return api !== undefined ? api.rowRatio(n, side) : side / rowOf(n);
  }

  /**
   * @returns {(x: number, y: number, time: number) => number}
   */
  function sidewaysOf() {
    const api = viewApi();
    if (api !== undefined) {
      return api.sideways();
    }
    let across = 0;
    let down = 0;
    let at = Number.NEGATIVE_INFINITY;
    let panning = false;
    return (x, y, time) => {
      const kept = Math.exp(-Math.max(0, time - at) / 150);
      at = time;
      across = across * kept + x;
      down = down * kept + Math.abs(y);
      if (panning) {
        if (Math.abs(across) > 0.25 * down) {
          return x;
        }
        panning = false;
        across = 0;
        return 0;
      }
      const wobble = Math.max(16, 0.25 * down);
      if (!(Math.abs(across) > wobble)) {
        return 0;
      }
      panning = true;
      return across - Math.sign(across) * wobble;
    };
  }

  /**
   * @param {string} text
   * @param {number} rootPx
   * @returns {number}
   */
  function lengthPxOf(text, rootPx) {
    const api = viewApi();
    if (api !== undefined) {
      return api.lengthPx(text, rootPx);
    }
    const found = /^\s*(\d*\.?\d+)(rem|px)\s*$/.exec(text);
    if (found === null) {
      return Number.NaN;
    }
    return Number(found[1]) * (found[2] === "rem" ? rootPx : 1);
  }

  /**
   * @param {string} text
   * @returns {number}
   */
  function millisecondsOf(text) {
    const api = viewApi();
    if (api !== undefined) {
      return api.milliseconds(text);
    }
    const found = /^\s*(\d*\.?\d+)(ms|s)\s*$/.exec(text);
    if (found === null) {
      return 0;
    }
    return Number(found[1]) * (found[2] === "s" ? 1000 : 1);
  }

  /**
   * @param {string} key
   * @param {number} from
   * @param {number} count
   * @returns {number}
   */
  function stepToOf(key, from, count) {
    const api = viewApi();
    if (api !== undefined) {
      return api.stepTo(key, from, count);
    }
    if (count < 1 || from < 0 || from >= count) {
      return -1;
    }
    if (key === "ArrowRight") {
      return (from + 1) % count;
    }
    if (key === "ArrowLeft") {
      return (from + count - 1) % count;
    }
    if (key === "Home") {
      return 0;
    }
    if (key === "End") {
      return count - 1;
    }
    return -1;
  }

  // ---------------------------------------------------------------------------
  // 1. Binary Pose Decoder (`SQPB` v1) & Canonical Grid Synthesis
  // ---------------------------------------------------------------------------

  /**
   * Parse and validate a little-endian `SQPB` v1 binary pose shard with zero per-square
   * heap allocation.
   * @param {ArrayBuffer | ArrayBufferView} buffer
   * @returns {AtlasParsedPoseShard}
   */
  function parsePoseShard(buffer) {
    /** @type {DataView} */
    let data;
    if (buffer instanceof ArrayBuffer) {
      data = new DataView(buffer);
    } else if (ArrayBuffer.isView(buffer)) {
      data = new DataView(buffer.buffer, buffer.byteOffset, buffer.byteLength);
    } else {
      throw new TypeError("pose shard buffer must be an ArrayBuffer or ArrayBufferView");
    }
    if (data.byteLength < HEADER_BYTES) {
      throw new RangeError(
        `pose shard truncated: expected at least ${HEADER_BYTES} bytes, got ${data.byteLength}`,
      );
    }
    // Check magic bytes "SQPB" (0x53, 0x51, 0x50, 0x42).
    if (
      data.getUint8(0) !== 0x53 ||
      data.getUint8(1) !== 0x51 ||
      data.getUint8(2) !== 0x50 ||
      data.getUint8(3) !== 0x42
    ) {
      throw new Error(`invalid pose shard magic, expected ${SHARD_MAGIC}`);
    }
    const version = data.getUint16(4, true);
    if (version !== BUNDLE_VERSION) {
      throw new Error(`unsupported pose shard version ${version}, expected ${BUNDLE_VERSION}`);
    }
    const recordBytes = data.getUint16(6, true);
    if (recordBytes !== RECORD_BYTES) {
      throw new Error(
        `unsupported pose shard record_bytes ${recordBytes}, expected ${RECORD_BYTES}`,
      );
    }
    const squareCount = data.getUint32(8, true);
    const flags = data.getUint32(12, true);
    const expectedBytes = HEADER_BYTES + squareCount * RECORD_BYTES;
    if (data.byteLength !== expectedBytes) {
      throw new RangeError(
        `pose shard length mismatch: header declares ${squareCount} squares (${expectedBytes} bytes), got ${data.byteLength} bytes`,
      );
    }
    return { version, recordBytes, squareCount, flags, data };
  }

  /**
   * Decode one 8-byte quantized square record from a parsed `SQPB` shard.
   * Returns mathematical y-up `(cx, cy)` plus Canvas y-down `canvasY = side - cy`.
   * @param {AtlasParsedPoseShard} shard
   * @param {number} index
   * @param {number} side
   * @param {readonly string[]} palette
   * @returns {AtlasDecodedSquare}
   */
  function decodeSquare(shard, index, side, palette) {
    if (!Number.isInteger(index) || index < 0 || index >= shard.squareCount) {
      throw new RangeError(
        `square index ${index} out of bounds for shard with ${shard.squareCount} squares`,
      );
    }
    if (!Number.isFinite(side) || !(side > 0)) {
      throw new RangeError(`container side must be finite and positive, got ${side}`);
    }
    const byteOffset = HEADER_BYTES + index * RECORD_BYTES;
    const cxQ = shard.data.getUint16(byteOffset, true);
    const cyQ = shard.data.getUint16(byteOffset + 2, true);
    const thetaQ = shard.data.getUint16(byteOffset + 4, true);
    const colorIdx = shard.data.getUint8(byteOffset + 6);
    const flags = shard.data.getUint8(byteOffset + 7);

    const cx = (cxQ / COORD_MAX) * side;
    const cy = (cyQ / COORD_MAX) * side;
    const canvasY = side - cy;
    const theta = (thetaQ / ANGLE_STEPS) * QUARTER_TURN;
    const axisAligned = (flags & SQ_FLAG_AXIS_ALIGNED) !== 0;
    const color = palette[colorIdx] ?? DEFAULT_GRID_FILL;
    return { cx, cy, canvasY, theta, axisAligned, colorIdx, color, flags };
  }

  /**
   * Synthesize canonical row-major y-up grid squares and contact shades for case `n`.
   * Matches `build_atlas_pose_bundle.canonical_grid_squares` exactly.
   * @param {number} n
   * @param {readonly string[]} [gridShades]
   * @param {string} [gridFill]
   * @returns {AtlasGridSquare[]}
   */
  function synthesizeGridSquares(n, gridShades, gridFill) {
    if (!Number.isInteger(n) || n < 1) {
      throw new RangeError(`case count n must be a positive integer, got ${n}`);
    }
    const k = rowOf(n);
    const shades =
      gridShades !== undefined && gridShades.length >= 5 ? gridShades : DEFAULT_GRID_SHADES;
    const fallback = gridFill ?? shades[0] ?? DEFAULT_GRID_FILL;
    /** @type {AtlasGridSquare[]} */
    const squares = new Array(n);
    for (let i = 0; i < n; i += 1) {
      const col = i % k;
      const gridRow = Math.floor(i / k);
      const rightContact = col === k - 1 || i + 1 < n ? 1 : 0;
      const topContact = gridRow === k - 1 || i + k < n ? 1 : 0;
      const contacts = 2 + rightContact + topContact;
      const shade = shades[4 - contacts] ?? fallback;
      const cx = col + 0.5;
      const cy = gridRow + 0.5;
      squares[i] = {
        cx,
        cy,
        canvasY: k - cy,
        theta: 0,
        axisAligned: true,
        color: shade,
      };
    }
    return squares;
  }

  // ---------------------------------------------------------------------------
  // 2. Analytical O(1) Layout, Drawing Scale, Hit-Test & Visibility
  // ---------------------------------------------------------------------------

  /**
   * Derive first-grid case number `starts[k]` for each row `k = 1..row(maxN)` from case metadata.
   * Only trailing canonical-grid suffixes belong to the grid segment of a row.
   * @param {readonly AtlasPoseCaseMeta[]} cases
   * @param {number} [maxN]
   * @returns {Record<number, number>}
   */
  function deriveGridStarts(cases, maxN) {
    const limit = maxN ?? cases.length;
    const maxRow = limit >= 1 ? rowOf(limit) : 0;
    /** @type {Record<number, number>} */
    const starts = {};
    for (let k = 1; k <= maxRow; k += 1) {
      const first = (k - 1) * (k - 1) + 1;
      const last = Math.min(limit, k * k);
      let start = -1;
      for (let n = last; n >= first; n -= 1) {
        const entry = cases[n - 1];
        if (entry === undefined || !entry.grid) {
          break;
        }
        start = n;
      }
      if (start >= first) {
        starts[k] = start;
      }
    }
    return starts;
  }

  /**
   * Compute exact world-pixel layout parameters for Triangle or Grid view in O(maxRow) time.
   * All subsequent `tileRect`, `hitTest`, and `visibleRange` queries run in O(1) per tile.
   * @param {AtlasLayoutOptions} options
   * @returns {AtlasLayout}
   */
  function computeLayout(options) {
    const maxN = Math.max(1, Math.floor(options.maxN));
    const maxRow = rowOf(maxN);
    const widest = widestOf(maxN);
    const view = options.view === "grid" ? "grid" : "triangle";
    const size = options.size;
    const scale = options.scale ?? "row";
    const rootPx =
      options.rootPx !== undefined && options.rootPx > 0 ? options.rootPx : DEFAULT_ROOT_PX;
    const viewportWidth = options.viewportWidth > 0 ? options.viewportWidth : 1200;
    const cellMin =
      options.cellMin !== undefined && options.cellMin > 0 ? options.cellMin : DEFAULT_CELL_MIN;
    const colGap = options.gap !== undefined && options.gap >= 0 ? options.gap : DEFAULT_GAP;
    const rowGap =
      options.rowGap !== undefined && options.rowGap >= 0
        ? options.rowGap
        : Math.max(2, colGap * 0.75);
    const cellPadding =
      options.cellPadding !== undefined && options.cellPadding >= 0
        ? options.cellPadding
        : DEFAULT_CELL_PADDING;
    const scales = options.sizeScales ?? SIZE_SCALES;
    const sizeScale = scales[size] > 0 ? scales[size] : 1;

    const perLine = perLineAtOf(
      viewportWidth,
      cellMin,
      Number.POSITIVE_INFINITY,
      sizeScale,
      colGap,
    );
    const computedTile = tileAtOf(viewportWidth, cellMin, sizeScale, colGap);
    const tileWidth =
      Number.isFinite(computedTile) && computedTile > 0 ? computedTile : cellMin * sizeScale;
    const drawingSlot = Math.max(4, tileWidth - 2 * cellPadding);
    const naturalNumber = Math.min(rootPx, Math.max(0.65 * rootPx, tileWidth * 0.28));
    const numberSize =
      options.followNumberPx !== undefined && options.followNumberPx > 0
        ? options.followNumberPx
        : naturalNumber;
    const labelHeight =
      options.labelHeight !== undefined && options.labelHeight >= 0
        ? options.labelHeight
        : tileWidth * 0.04 + numberSize * 1.15;
    const tileHeight = tileWidth + labelHeight;
    const gridSeparator = drawingSlot / 2;

    /** @type {Readonly<Record<number, number>>} */
    const gridStarts =
      options.gridStarts ??
      (options.cases !== undefined ? deriveGridStarts(options.cases, maxN) : {});

    let hasAnySeparator = maxN >= 2;
    if (!hasAnySeparator) {
      for (let k = 1; k <= maxRow; k += 1) {
        const first = (k - 1) * (k - 1) + 1;
        const last = Math.min(maxN, k * k);
        const boundary = gridStarts[k];
        if (boundary !== undefined && boundary > first && boundary <= last) {
          hasAnySeparator = true;
          break;
        }
      }
    }

    let largestSide = options.largestSide ?? 0;
    if (!(largestSide > 0) && options.cases !== undefined) {
      for (let i = 0; i < Math.min(maxN, options.cases.length); i += 1) {
        const side = options.cases[i]?.side ?? 0;
        if (side > largestSide) {
          largestSide = side;
        }
      }
    }
    if (!(largestSide > 0)) {
      largestSide = maxRow;
    }

    if (view === "triangle") {
      const numRows = maxN >= 2 ? maxRow - 1 : 1;
      const canvasWidth =
        widest * tileWidth +
        Math.max(0, widest - 1) * colGap +
        (hasAnySeparator ? gridSeparator : 0);
      const canvasLeft = canvasWidth < viewportWidth ? (viewportWidth - canvasWidth) / 2 : 0;
      const canvasRight = canvasLeft + canvasWidth;
      const contentWidth = Math.max(viewportWidth, canvasWidth);
      const totalHeight = numRows * tileHeight + Math.max(0, numRows - 1) * rowGap;
      return {
        maxN,
        maxRow,
        widest,
        view,
        size,
        scale,
        viewportWidth,
        perLine,
        cols: widest,
        numRows,
        tileWidth,
        tileHeight,
        drawingSlot,
        cellPadding,
        numberSize,
        labelHeight,
        colGap,
        rowGap,
        gridSeparator,
        hasAnySeparator,
        canvasLeft,
        canvasRight,
        canvasWidth,
        contentWidth,
        totalHeight,
        gridStarts,
        largestSide,
      };
    }

    const cols = Math.max(1, Math.min(maxN, perLine));
    const numRows = Math.ceil(maxN / cols);
    const canvasWidth = cols * tileWidth + Math.max(0, cols - 1) * colGap;
    const canvasLeft = canvasWidth < viewportWidth ? (viewportWidth - canvasWidth) / 2 : 0;
    const canvasRight = canvasLeft + canvasWidth;
    const contentWidth = Math.max(viewportWidth, canvasWidth);
    const totalHeight = numRows * tileHeight + Math.max(0, numRows - 1) * rowGap;
    return {
      maxN,
      maxRow,
      widest,
      view,
      size,
      scale,
      viewportWidth,
      perLine,
      cols,
      numRows,
      tileWidth,
      tileHeight,
      drawingSlot,
      cellPadding,
      numberSize,
      labelHeight,
      colGap,
      rowGap,
      gridSeparator,
      hasAnySeparator,
      canvasLeft,
      canvasRight,
      canvasWidth,
      contentWidth,
      totalHeight,
      gridStarts,
      largestSide,
    };
  }

  /**
   * Map mathematical triangle row `k` to its 1-based visual row index `p`.
   * When `maxN >= 2`, `n = 1` (`k = 1`) joins `n = 2..min(4, maxN)` (`k = 2`) on visual row 1,
   * and `k >= 3` maps to visual row `k - 1`.
   * @param {number} maxN
   * @param {number} k
   * @returns {number}
   */
  function triangleVisualRowOf(maxN, k) {
    return maxN >= 2 && k >= 2 ? k - 1 : 1;
  }

  /**
   * Compute geometry of 1-based visual Triangle row `visualRow` in O(1).
   * Visual row 1 holds `n = 1` alone when `maxN === 1`, or `n = 1` plus `n = 2..min(4, maxN)`
   * separated by `gridSeparator` when `maxN >= 2`. Visual row `p >= 2` corresponds to
   * mathematical row `k = p + 1` (`n = (k - 1)^2 + 1 .. min(maxN, k^2)`).
   * @param {AtlasLayout} layout
   * @param {number} visualRow
   */
  function triangleVisualRowMetrics(layout, visualRow) {
    const top = (visualRow - 1) * (layout.tileHeight + layout.rowGap);
    if (visualRow === 1) {
      const first = 1;
      const last = Math.min(layout.maxN, 4);
      const count = last - first + 1;
      const mixed = last >= 2;
      const boundary = mixed ? 2 : -1;
      const prefixCount = 1;
      const span =
        count * layout.tileWidth +
        Math.max(0, count - 1) * layout.colGap +
        (mixed ? layout.gridSeparator : 0);
      const left = layout.canvasRight - span;
      return { first, last, count, boundary, mixed, prefixCount, span, left, top };
    }
    const k = visualRow + 1;
    const first = (k - 1) * (k - 1) + 1;
    const last = Math.min(layout.maxN, k * k);
    const count = last - first + 1;
    const boundary = layout.gridStarts[k];
    const mixed = boundary !== undefined && boundary > first && boundary <= last;
    const prefixCount = mixed ? boundary - first : count;
    const span =
      count * layout.tileWidth +
      Math.max(0, count - 1) * layout.colGap +
      (mixed ? layout.gridSeparator : 0);
    const left = layout.canvasRight - span;
    return { first, last, count, boundary: boundary ?? -1, mixed, prefixCount, span, left, top };
  }

  /**
   * O(1) world-pixel rectangle of case `n` in `layout`.
   * @param {AtlasLayout} layout
   * @param {number} n
   * @returns {AtlasRect}
   */
  function tileRect(layout, n) {
    if (!Number.isInteger(n) || n < 1 || n > layout.maxN) {
      throw new RangeError(`case n=${n} outside layout range 1..${layout.maxN}`);
    }
    const strideX = layout.tileWidth + layout.colGap;
    const strideY = layout.tileHeight + layout.rowGap;
    if (layout.view === "grid") {
      const idx = n - 1;
      const r = Math.floor(idx / layout.cols);
      const c = idx % layout.cols;
      return {
        x: layout.canvasLeft + c * strideX,
        y: r * strideY,
        width: layout.tileWidth,
        height: layout.tileHeight,
      };
    }
    const k = rowOf(n);
    const info = triangleVisualRowMetrics(layout, triangleVisualRowOf(layout.maxN, k));
    const idxInRow = n - info.first;
    const inGrid = info.mixed && n >= info.boundary;
    return {
      x: info.left + idxInRow * strideX + (inGrid ? layout.gridSeparator : 0),
      y: info.top,
      width: layout.tileWidth,
      height: layout.tileHeight,
    };
  }

  /**
   * Compute the drawing box inside a tile's reserved square slot for Row, Fixed, or Global scale.
   * Row scale anchors at the slot's bottom-left corner and shows the outer reference frame when
   * `side < row(n)`; Global scale centers inside the slot; Fixed fills the slot.
   * @param {AtlasRect} tile
   * @param {number} cellPadding
   * @param {number} n
   * @param {number} side
   * @param {AtlasScale} scale
   * @param {number} largestSide
   * @returns {AtlasDrawingBox}
   */
  function drawingRect(tile, cellPadding, n, side, scale, largestSide) {
    const pad = Math.min(cellPadding, tile.width * 0.25);
    const slotSize = Math.max(1, tile.width - 2 * pad);
    const slotX = tile.x + pad;
    const slotY = tile.y + pad;
    const k = rowOf(n);
    const safeSide = Number.isFinite(side) && side > 0 ? side : k;

    if (scale === "fixed") {
      return {
        x: slotX,
        y: slotY,
        size: slotSize,
        slotX,
        slotY,
        slotSize,
        ratio: 1,
        showReferenceFrame: false,
      };
    }
    if (scale === "global") {
      const denom = largestSide > 0 ? largestSide : safeSide;
      const ratio = Math.min(1, Math.max(0.02, safeSide / denom));
      const size = slotSize * ratio;
      return {
        x: slotX + (slotSize - size) / 2,
        y: slotY + (slotSize - size) / 2,
        size,
        slotX,
        slotY,
        slotSize,
        ratio,
        showReferenceFrame: false,
      };
    }
    const rawRatio = rowRatioOf(n, safeSide);
    const ratio = Math.min(1, Math.max(0.02, rawRatio));
    const size = slotSize * ratio;
    return {
      x: slotX,
      y: slotY + (slotSize - size),
      size,
      slotX,
      slotY,
      slotSize,
      ratio,
      showReferenceFrame: safeSide < k - 1e-9,
    };
  }

  /**
   * O(1) analytical hit-test mapping world coordinates `(worldX, worldY)` to case `n` or `null`.
   * @param {AtlasLayout} layout
   * @param {number} worldX
   * @param {number} worldY
   * @returns {number | null}
   */
  function hitTest(layout, worldX, worldY) {
    if (!Number.isFinite(worldX) || !Number.isFinite(worldY) || worldY < 0) {
      return null;
    }
    const strideX = layout.tileWidth + layout.colGap;
    const strideY = layout.tileHeight + layout.rowGap;
    const rowIdx = Math.floor(worldY / strideY);
    const localY = worldY - rowIdx * strideY;
    if (rowIdx < 0 || localY > layout.tileHeight) {
      return null;
    }

    if (layout.view === "grid") {
      if (rowIdx >= layout.numRows) {
        return null;
      }
      const relX = worldX - layout.canvasLeft;
      if (relX < 0) {
        return null;
      }
      const colIdx = Math.floor(relX / strideX);
      const localX = relX - colIdx * strideX;
      if (colIdx < 0 || colIdx >= layout.cols || localX > layout.tileWidth) {
        return null;
      }
      const n = rowIdx * layout.cols + colIdx + 1;
      return n >= 1 && n <= layout.maxN ? n : null;
    }

    const visualRow = rowIdx + 1;
    if (visualRow < 1 || visualRow > layout.numRows) {
      return null;
    }
    const info = triangleVisualRowMetrics(layout, visualRow);
    if (worldX < info.left || worldX > layout.canvasRight) {
      return null;
    }

    if (!info.mixed) {
      const relX = worldX - info.left;
      const col = Math.floor(relX / strideX);
      const localX = relX - col * strideX;
      if (col < 0 || col >= info.count || localX > layout.tileWidth) {
        return null;
      }
      const n = info.first + col;
      return n <= info.last ? n : null;
    }

    const prefixWidth =
      info.prefixCount * layout.tileWidth + Math.max(0, info.prefixCount - 1) * layout.colGap;
    if (worldX <= info.left + prefixWidth) {
      const relX = worldX - info.left;
      const col = Math.floor(relX / strideX);
      const localX = relX - col * strideX;
      if (col < 0 || col >= info.prefixCount || localX > layout.tileWidth) {
        return null;
      }
      return info.first + col;
    }

    const suffixLeft = info.left + info.prefixCount * strideX + layout.gridSeparator;
    if (worldX < suffixLeft) {
      return null;
    }
    const suffixCount = info.last - info.boundary + 1;
    const relX = worldX - suffixLeft;
    const col = Math.floor(relX / strideX);
    const localX = relX - col * strideX;
    if (col < 0 || col >= suffixCount || localX > layout.tileWidth) {
      return null;
    }
    return info.boundary + col;
  }

  /**
   * Return the sorted case numbers whose tiles intersect `viewRect` expanded by `margin`.
   * Runs in O(visible rows + visible tiles) — never scans off-screen rows or columns.
   * @param {AtlasLayout} layout
   * @param {AtlasRect} viewRect
   * @param {number} [margin]
   * @returns {number[]}
   */
  function visibleRange(layout, viewRect, margin = 0) {
    const pad = Math.max(0, margin);
    const left = viewRect.x - pad;
    const right = viewRect.x + viewRect.width + pad;
    const top = viewRect.y - pad;
    const bottom = viewRect.y + viewRect.height + pad;
    if (right < left || bottom < top || bottom < 0) {
      return [];
    }

    const strideX = layout.tileWidth + layout.colGap;
    const strideY = layout.tileHeight + layout.rowGap;
    /** @type {number[]} */
    const visible = [];

    if (layout.view === "grid") {
      const rMin = Math.max(0, Math.floor(top / strideY));
      const rMax = Math.min(layout.numRows - 1, Math.floor(bottom / strideY));
      let cMin = Math.max(0, Math.floor((left - layout.canvasLeft) / strideX));
      const cMax = Math.min(layout.cols - 1, Math.floor((right - layout.canvasLeft) / strideX));
      if (cMin <= cMax && layout.canvasLeft + cMin * strideX + layout.tileWidth < left) {
        cMin += 1;
      }
      if (cMin > cMax || rMin > rMax) {
        return visible;
      }
      for (let r = rMin; r <= rMax; r += 1) {
        const y = r * strideY;
        if (y + layout.tileHeight < top || y > bottom) {
          continue;
        }
        const rowBase = r * layout.cols + 1;
        for (let c = cMin; c <= cMax; c += 1) {
          const n = rowBase + c;
          if (n <= layout.maxN) {
            visible.push(n);
          }
        }
      }
      return visible;
    }

    const firstRow = Math.max(1, Math.floor(top / strideY) + 1);
    const lastRow = Math.min(layout.numRows, Math.floor(bottom / strideY) + 1);
    for (let visualRow = firstRow; visualRow <= lastRow; visualRow += 1) {
      const info = triangleVisualRowMetrics(layout, visualRow);
      if (info.top + layout.tileHeight < top || info.top > bottom) {
        continue;
      }
      if (info.left > right || layout.canvasRight < left) {
        continue;
      }
      if (!info.mixed) {
        let cMin = Math.max(0, Math.floor((left - info.left) / strideX));
        const cMax = Math.min(info.count - 1, Math.floor((right - info.left) / strideX));
        if (cMin <= cMax && info.left + cMin * strideX + layout.tileWidth < left) {
          cMin += 1;
        }
        for (let c = cMin; c <= cMax; c += 1) {
          visible.push(info.first + c);
        }
        continue;
      }

      // Non-grid prefix segment
      const prefixRight =
        info.left + info.prefixCount * layout.tileWidth + (info.prefixCount - 1) * layout.colGap;
      if (info.left <= right && prefixRight >= left) {
        let cMin = Math.max(0, Math.floor((left - info.left) / strideX));
        const cMax = Math.min(info.prefixCount - 1, Math.floor((right - info.left) / strideX));
        if (cMin <= cMax && info.left + cMin * strideX + layout.tileWidth < left) {
          cMin += 1;
        }
        for (let c = cMin; c <= cMax; c += 1) {
          visible.push(info.first + c);
        }
      }

      // Grid suffix segment
      const suffixLeft = info.left + info.prefixCount * strideX + layout.gridSeparator;
      const suffixCount = info.last - info.boundary + 1;
      if (suffixLeft <= right && layout.canvasRight >= left) {
        let cMin = Math.max(0, Math.floor((left - suffixLeft) / strideX));
        const cMax = Math.min(suffixCount - 1, Math.floor((right - suffixLeft) / strideX));
        if (cMin <= cMax && suffixLeft + cMin * strideX + layout.tileWidth < left) {
          cMin += 1;
        }
        for (let c = cMin; c <= cMax; c += 1) {
          visible.push(info.boundary + c);
        }
      }
    }
    return visible;
  }

  // ---------------------------------------------------------------------------
  // 3. `2^(1/4)`-Stepped LOD Quantization, LRU Tile Cache & Packing Rasterizer
  // ---------------------------------------------------------------------------

  /**
   * Quantize requested physical pixel size to `Math.round(16 * 2**(step / 4))`
   * clamped to `[16, 1024]`, preventing cache thrashing during continuous scroll-zoom.
   * @param {number} devicePx
   * @returns {number}
   */
  function quantizeLod(devicePx) {
    if (!Number.isFinite(devicePx) || devicePx <= 16) {
      return 16;
    }
    if (devicePx >= 1024) {
      return 1024;
    }
    const step = Math.max(0, Math.min(24, Math.round(4 * Math.log2(devicePx / 16))));
    return Math.min(1024, Math.max(16, Math.round(16 * 2 ** (step / 4))));
  }

  /**
   * Create an LRU tile cache keyed by `${n}:${mode}:${lod}` with strict RGBA memory cap.
   * @template [TSurface=unknown]
   * @param {AtlasTileCacheOptions<TSurface>} [options]
   * @returns {AtlasTileCache<TSurface>}
   */
  function createTileCache(options) {
    const maxBytes =
      options?.maxBytes !== undefined && options.maxBytes > 0
        ? options.maxBytes
        : DEFAULT_CACHE_BYTES;
    const onEvict = options?.onEvict;

    /** @type {Map<string, AtlasTileCacheEntry<TSurface>>} */
    const entries = new Map();
    /** @type {Map<string, Set<number>>} */
    const byCaseMode = new Map();

    let totalBytes = 0;
    let hits = 0;
    let misses = 0;
    let evictions = 0;

    /**
     * @param {number} n
     * @param {AtlasCacheMode} mode
     * @param {number} lod
     */
    const tileKey = (n, mode, lod) => `${n}:${mode}:${lod}`;
    /**
     * @param {number} n
     * @param {AtlasCacheMode} mode
     */
    const groupKey = (n, mode) => `${n}:${mode}`;

    /** @param {AtlasTileCacheEntry<TSurface>} entry */
    const removeFromGroup = (entry) => {
      const gKey = groupKey(entry.n, entry.mode);
      const set = byCaseMode.get(gKey);
      if (set !== undefined) {
        set.delete(entry.lod);
        if (set.size === 0) {
          byCaseMode.delete(gKey);
        }
      }
    };

    /** @param {string} key */
    const evictKey = (key) => {
      const entry = entries.get(key);
      if (entry === undefined) {
        return;
      }
      entries.delete(key);
      removeFromGroup(entry);
      totalBytes = Math.max(0, totalBytes - entry.bytes);
      evictions += 1;
      onEvict?.(entry);
    };

    return {
      get(n, mode, lod) {
        const key = tileKey(n, mode, lod);
        const entry = entries.get(key);
        if (entry === undefined) {
          misses += 1;
          return undefined;
        }
        hits += 1;
        // Refresh LRU recency.
        entries.delete(key);
        entries.set(key, entry);
        return entry;
      },

      getBest(n, mode, targetLod) {
        const lods = byCaseMode.get(groupKey(n, mode));
        if (lods === undefined || lods.size === 0) {
          return undefined;
        }
        let bestLod = -1;
        let bestScore = Number.POSITIVE_INFINITY;
        for (const lod of lods) {
          // Prefer slightly larger LOD over smaller at equal log-distance.
          const ratio = Math.abs(Math.log2(lod / targetLod));
          const penalty = lod < targetLod ? 0.05 : 0;
          const score = ratio + penalty;
          if (score < bestScore) {
            bestScore = score;
            bestLod = lod;
          }
        }
        if (bestLod < 0) {
          return undefined;
        }
        const key = tileKey(n, mode, bestLod);
        const entry = entries.get(key);
        if (entry !== undefined) {
          entries.delete(key);
          entries.set(key, entry);
        }
        return entry;
      },

      set(n, mode, lod, surface) {
        const key = tileKey(n, mode, lod);
        const existing = entries.get(key);
        if (existing !== undefined) {
          entries.delete(key);
          totalBytes = Math.max(0, totalBytes - existing.bytes);
        }
        const bytes = lod * lod * 4;
        /** @type {AtlasTileCacheEntry<TSurface>} */
        const entry = { key, n, mode, lod, bytes, surface };
        entries.set(key, entry);
        totalBytes += bytes;
        const gKey = groupKey(n, mode);
        let lodSet = byCaseMode.get(gKey);
        if (lodSet === undefined) {
          lodSet = new Set();
          byCaseMode.set(gKey, lodSet);
        }
        lodSet.add(lod);

        while (totalBytes > maxBytes && entries.size > 1) {
          const oldest = entries.keys().next();
          if (oldest.done || oldest.value === key) {
            break;
          }
          evictKey(oldest.value);
        }
        return entry;
      },

      delete(n, mode, lod) {
        const key = tileKey(n, mode, lod);
        const entry = entries.get(key);
        if (entry === undefined) {
          return false;
        }
        entries.delete(key);
        removeFromGroup(entry);
        totalBytes = Math.max(0, totalBytes - entry.bytes);
        return true;
      },

      clear() {
        if (onEvict !== undefined) {
          for (const entry of entries.values()) {
            onEvict(entry);
          }
        }
        entries.clear();
        byCaseMode.clear();
        totalBytes = 0;
      },

      stats() {
        return {
          entries: entries.size,
          bytes: totalBytes,
          maxBytes,
          hits,
          misses,
          evictions,
        };
      },
    };
  }

  /**
   * Shared CSS-pixel stroke width for both the outer row-reference square and the
   * enclosing packing container square, matching the SVG renderer's `4.8 / 408` ratio.
   * @param {number} drawSize
   * @returns {number}
   */
  function frameStrokeWidth(drawSize) {
    if (!Number.isFinite(drawSize) || !(drawSize > 0)) {
      return FRAME_STROKE_MIN;
    }
    return Math.max(FRAME_STROKE_MIN, Math.min(FRAME_STROKE_MAX, drawSize * FRAME_STROKE_RATIO));
  }

  /**
   * Effective CSS font size for a tile's case-number caption.
   * Preserves scaled `numberSize` whenever it is already >= 8px (0.5rem), and gently
   * holds a legible ~8px floor (capped at 24% of `tileWidth` so 4-digit numbers never
   * overlap adjacent tiles) when mobile extended-horizon zoom reaches the extra XS tier.
   * @param {number} numberSize
   * @param {number} tileWidth
   * @returns {number}
   */
  function captionFontSize(numberSize, tileWidth) {
    if (!Number.isFinite(numberSize) || !(numberSize > 0) || !(tileWidth > 0)) {
      return 0;
    }
    return Math.max(
      numberSize,
      Math.min(CAPTION_MIN_LEGIBLE_PX, tileWidth * CAPTION_MAX_WIDTH_RATIO),
    );
  }

  /**
   * Draw one packing case directly onto `ctx` filling `size x size` pixels.
   * Scales per-square stroke thickness smoothly with `pxPerUnit` so dense `n = 1024`
   * packings stay crisp rather than turning into black mud.
   * @param {CanvasRenderingContext2D} ctx
   * @param {number} size
   * @param {AtlasPoseCaseMeta} caseMeta
   * @param {AtlasCacheMode} mode
   * @param {AtlasPoseBundleMeta} meta
   * @param {AtlasParsedPoseShard | null} shard
   * @param {string} background
   * @param {string} strokeColor
   * @param {string} containerStrokeColor
   * @param {boolean} [drawContainerOutline]
   * @returns {boolean}
   */
  function drawPackingCore(
    ctx,
    size,
    caseMeta,
    mode,
    meta,
    shard,
    background,
    strokeColor,
    containerStrokeColor,
    drawContainerOutline = true,
  ) {
    const useOriginal = mode === "orig" && caseMeta.has_original;
    const isGrid = useOriginal ? caseMeta.orig_grid === true : caseMeta.grid;
    const side =
      useOriginal && caseMeta.orig_side !== undefined ? caseMeta.orig_side : caseMeta.side;
    const offset = useOriginal ? caseMeta.orig_offset : caseMeta.offset;
    const n = caseMeta.n;

    if (!isGrid && (shard === null || offset === undefined || offset + n > shard.squareCount)) {
      return false;
    }

    const pad = drawContainerOutline ? Math.max(1, Math.round(size * 0.015)) : 0;
    const inner = Math.max(2, size - 2 * pad);
    const pxPerUnit = inner / side;
    const halfUnit = pxPerUnit * 0.5;

    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.clearRect(0, 0, size, size);
    ctx.fillStyle = background;
    ctx.fillRect(pad, pad, inner, inner);

    // Smooth stroke attenuation: crisp at large unit size, tapered at mid size, omitted when < 3.5px.
    const drawSquareStroke = pxPerUnit >= 3.5;
    const strokeAlpha = pxPerUnit >= 10 ? 1 : Math.max(0, (pxPerUnit - 3.5) / 6.5);
    const squareStrokeWidth = Math.min(
      1.5,
      Math.max(0.45, Math.min(pxPerUnit * 0.085, size * 0.0045)),
    );

    if (isGrid) {
      const k = caseMeta.k > 0 ? caseMeta.k : rowOf(n);
      const shades = meta.grid_shades.length >= 5 ? meta.grid_shades : DEFAULT_GRID_SHADES;
      const fallback = meta.grid_fill || DEFAULT_GRID_FILL;
      const cellPx = inner / k;

      for (let i = 0; i < n; i += 1) {
        const col = i % k;
        const gridRow = Math.floor(i / k);
        const contacts =
          2 + (col === k - 1 || i + 1 < n ? 1 : 0) + (gridRow === k - 1 || i + k < n ? 1 : 0);
        ctx.fillStyle = shades[4 - contacts] ?? fallback;
        const x = pad + col * cellPx;
        const y = pad + (k - 1 - gridRow) * cellPx;
        ctx.fillRect(x, y, cellPx + 0.25, cellPx + 0.25);
      }

      if (drawSquareStroke && strokeAlpha > 0.02) {
        ctx.save();
        ctx.strokeStyle = strokeColor;
        ctx.globalAlpha = strokeAlpha;
        ctx.lineWidth = squareStrokeWidth;
        ctx.beginPath();
        for (let i = 0; i < n; i += 1) {
          const col = i % k;
          const gridRow = Math.floor(i / k);
          const x = pad + col * cellPx;
          const y = pad + (k - 1 - gridRow) * cellPx;
          ctx.rect(x, y, cellPx, cellPx);
        }
        ctx.stroke();
        ctx.restore();
      }
    } else if (shard !== null && offset !== undefined) {
      const view = shard.data;
      const palette = meta.palette;
      const baseByte = HEADER_BYTES + offset * RECORD_BYTES;

      // Pass 1: square fills (direct setTransform for rotated squares, fast fillRect for axis-aligned).
      for (let i = 0; i < n; i += 1) {
        const pos = baseByte + i * RECORD_BYTES;
        const cxQ = view.getUint16(pos, true);
        const cyQ = view.getUint16(pos + 2, true);
        const thetaQ = view.getUint16(pos + 4, true);
        const colorIdx = view.getUint8(pos + 6);
        const sqFlags = view.getUint8(pos + 7);
        const tx = pad + (cxQ / COORD_MAX) * inner;
        const ty = pad + (1 - cyQ / COORD_MAX) * inner;
        ctx.fillStyle = palette[colorIdx] ?? DEFAULT_GRID_FILL;
        if ((sqFlags & SQ_FLAG_AXIS_ALIGNED) !== 0 || thetaQ === 0) {
          ctx.setTransform(1, 0, 0, 1, 0, 0);
          ctx.fillRect(tx - halfUnit, ty - halfUnit, pxPerUnit, pxPerUnit);
        } else {
          const theta = (thetaQ / ANGLE_STEPS) * QUARTER_TURN;
          const cos = Math.cos(theta);
          const sin = Math.sin(theta);
          // Mathematical CCW rotation by +theta is Canvas y-down rotation by -theta.
          ctx.setTransform(cos, -sin, sin, cos, tx, ty);
          ctx.fillRect(-halfUnit, -halfUnit, pxPerUnit, pxPerUnit);
        }
      }
      ctx.setTransform(1, 0, 0, 1, 0, 0);

      // Pass 2: crisp square outlines (with anti-mud attenuation at small unit sizes).
      if (drawSquareStroke && strokeAlpha > 0.02) {
        ctx.save();
        ctx.strokeStyle = strokeColor;
        ctx.globalAlpha = strokeAlpha;
        ctx.lineWidth = squareStrokeWidth;
        ctx.lineJoin = "round";
        for (let i = 0; i < n; i += 1) {
          const pos = baseByte + i * RECORD_BYTES;
          const cxQ = view.getUint16(pos, true);
          const cyQ = view.getUint16(pos + 2, true);
          const thetaQ = view.getUint16(pos + 4, true);
          const sqFlags = view.getUint8(pos + 7);
          const tx = pad + (cxQ / COORD_MAX) * inner;
          const ty = pad + (1 - cyQ / COORD_MAX) * inner;
          if ((sqFlags & SQ_FLAG_AXIS_ALIGNED) !== 0 || thetaQ === 0) {
            ctx.setTransform(1, 0, 0, 1, 0, 0);
            ctx.strokeRect(tx - halfUnit, ty - halfUnit, pxPerUnit, pxPerUnit);
          } else {
            const theta = (thetaQ / ANGLE_STEPS) * QUARTER_TURN;
            const cos = Math.cos(theta);
            const sin = Math.sin(theta);
            ctx.setTransform(cos, -sin, sin, cos, tx, ty);
            ctx.strokeRect(-halfUnit, -halfUnit, pxPerUnit, pxPerUnit);
          }
        }
        ctx.setTransform(1, 0, 0, 1, 0, 0);
        ctx.restore();
      }
    }

    if (drawContainerOutline) {
      // Pass 3: crisp enclosing container outline.
      ctx.setTransform(1, 0, 0, 1, 0, 0);
      ctx.strokeStyle = containerStrokeColor;
      ctx.lineWidth = Math.max(1, Math.min(2, size * 0.008));
      ctx.strokeRect(pad, pad, inner, inner);
    }
    return true;
  }

  /**
   * Rasterize one packing case into `canvas` at `lod x lod` physical pixels.
   * Uses 2x octave supersampling with high-quality downsampling when `lod <= 128`.
   * @param {HTMLCanvasElement} canvas
   * @param {AtlasPoseCaseMeta} caseMeta
   * @param {AtlasCacheMode} mode
   * @param {number} lod
   * @param {AtlasPoseBundleMeta} meta
   * @param {AtlasParsedPoseShard | null} shard
   * @param {AtlasDrawCaseOptions} [options]
   * @returns {boolean}
   */
  function drawCaseToCanvas(canvas, caseMeta, mode, lod, meta, shard, options) {
    const background = options?.background ?? "#ffffff";
    const strokeColor = options?.strokeColor ?? "#000000";
    const containerStrokeColor = options?.containerStrokeColor ?? "#000000";
    const drawContainerOutline = options?.drawContainerOutline !== false;
    const useSupersample =
      options?.supersample !== false && lod <= 128 && (caseMeta.n < 256 || lod > 64);

    if (canvas.width !== lod || canvas.height !== lod) {
      canvas.width = lod;
      canvas.height = lod;
    }
    const ctx = canvas.getContext("2d");
    if (ctx === null) {
      return false;
    }

    if (useSupersample && options?.scratchCanvas !== undefined) {
      const ss = lod * 2;
      const scratch = options.scratchCanvas;
      if (scratch.width !== ss || scratch.height !== ss) {
        scratch.width = ss;
        scratch.height = ss;
      }
      const scratchCtx = scratch.getContext("2d");
      if (scratchCtx !== null) {
        const ok = drawPackingCore(
          scratchCtx,
          ss,
          caseMeta,
          mode,
          meta,
          shard,
          background,
          strokeColor,
          containerStrokeColor,
          drawContainerOutline,
        );
        if (!ok) {
          return false;
        }
        ctx.setTransform(1, 0, 0, 1, 0, 0);
        ctx.clearRect(0, 0, lod, lod);
        ctx.imageSmoothingEnabled = true;
        ctx.imageSmoothingQuality = "high";
        ctx.drawImage(scratch, 0, 0, ss, ss, 0, 0, lod, lod);
        return true;
      }
    }

    return drawPackingCore(
      ctx,
      lod,
      caseMeta,
      mode,
      meta,
      shard,
      background,
      strokeColor,
      containerStrokeColor,
      drawContainerOutline,
    );
  }

  // ---------------------------------------------------------------------------
  // 4. Analytical Scroll-Follow Plan/Camera & FLIP Interpolation
  // ---------------------------------------------------------------------------

  /**
   * Build the analytical scroll-follow journey plan directly from `computeLayout`
   * (zero DOM row measurement — scales cleanly to 17 visual rows at `n=324` and 31 visual rows at `n=1024`).
   * @param {AtlasFollowPlanOptions} options
   * @returns {AtlasFollowPlan}
   */
  function computeFollowPlan(options) {
    const layout = options.layout;
    const stageWidth = Math.max(1, options.stageWidth);
    const stageHeight = Math.max(1, options.stageHeight);
    const offset = options.offset ?? 0;
    const blockTopDoc = options.blockTopDoc ?? 0;
    const tiles = options.tiles;
    const across =
      options.across !== undefined && options.across > 0 ? options.across : DEFAULT_FOLLOW_ACROSS;
    const followNumberPx =
      options.followNumberPx !== undefined && options.followNumberPx > 0
        ? options.followNumberPx
        : DEFAULT_FOLLOW_NUMBER;
    const legibleNumberPx =
      options.legibleNumberPx !== undefined && options.legibleNumberPx > 0
        ? options.legibleNumberPx
        : DEFAULT_LEGIBLE_NUMBER;

    /** @type {number[]} */
    const tops = new Array(layout.numRows);
    /** @type {number[]} */
    const spans = new Array(layout.numRows);
    for (let p = 1; p <= layout.numRows; p += 1) {
      const info = triangleVisualRowMetrics(layout, p);
      tops[p - 1] = info.top;
      spans[p - 1] = info.span;
    }

    const height = layout.totalHeight;
    const right = layout.canvasRight;
    const canvas = layout.canvasWidth;
    const baseRight = canvas >= stageWidth ? stageWidth : (stageWidth + canvas) / 2;
    const focus = stageHeight * FOCUS;
    const smallOverXlarge = tiles.xlarge > 0 ? tiles.small / tiles.xlarge : 1;
    const baseLeast = Math.min(1, Math.max(smallOverXlarge, legibleNumberPx / followNumberPx || 0));
    const extendedHorizon = layout.maxRow > FOLLOW_EXTENDED_MIN_ROW;
    const narrowWeight = extendedHorizon
      ? 1 -
        smootherstepOf(
          (stageWidth - FOLLOW_NARROW_FULL_WIDTH) /
            (FOLLOW_NARROW_TAPER_WIDTH - FOLLOW_NARROW_FULL_WIDTH),
        )
      : 0;
    const least =
      narrowWeight > 0 ? baseLeast * betweenOf(1, FOLLOW_EXTRA_STEP, narrowWeight) : baseLeast;
    const settled = tops[Math.min(3, tops.length - 1)] ?? 0;

    /** @param {number} point */
    const spanAt = (point) => {
      const at = alongOf(tops, point);
      return curveOf(spans, at.index, at.through);
    };
    /** @param {number} point */
    const shareAt = (point) => frameAtOf(point, tops[0] ?? 0, settled, across);
    /** @param {number} point */
    const fits = (point) => {
      const denom = 2 * shareAt(point) * spanAt(point);
      return denom > 0 ? stageWidth / denom : 1;
    };

    let from = height;
    let to = height;
    for (let point = 0; point <= height; point += 4) {
      const fit = fits(point);
      if (fit < 1 && from === height) {
        from = point;
      }
      if (fit <= least) {
        to = point;
        break;
      }
    }

    const top = -(blockTopDoc + offset);
    const zoomFrom = Math.max(from - focus, top);
    const launchFrom = Math.max(tops[0] ?? 0, focus + Math.min(top, 0));
    const rate = least < 1 ? (1 - least) / Math.log(1 / least) : 1;
    const naturalZoomLength = Math.max((to - from) * rate, stageHeight * 1.5);
    let zoomLength = naturalZoomLength;

    /** @type {number[]} */
    let ys = [0];
    /** @type {number[]} */
    let us = [focus];
    let scrolled = 0;
    const maxSteps = Math.max(2000, Math.ceil((height / Math.max(0.05, least)) * 2));
    const maxTries = narrowWeight > 0 ? 8 : 4;
    let naturalEnd = 0;

    for (let tries = 0; tries < maxTries; tries += 1) {
      ys = [0];
      us = [focus];
      let point = focus;
      scrolled = 0;
      let steps = 0;
      while (
        point < height &&
        focus + (height - point) * zoomAlongOf(scrolled, zoomFrom, zoomLength, least) >
          stageHeight &&
        steps < maxSteps
      ) {
        const zMid = Math.max(0.05, zoomAlongOf(scrolled + 1, zoomFrom, zoomLength, least));
        point += 2 / zMid;
        scrolled += 2;
        ys.push(scrolled);
        us.push(point);
        steps += 1;
      }
      if (tries === 0) {
        naturalEnd = scrolled;
      }
      if (narrowWeight > 0 && tries < 5) {
        const naturalShare =
          naturalEnd > 0 ? Math.min(1, (zoomFrom + naturalZoomLength) / naturalEnd) : 0;
        const desiredShare = betweenOf(naturalShare, FOLLOW_NARROW_ZOOM_END_SHARE, narrowWeight);
        const targetLength = scrolled * desiredShare - zoomFrom;
        if (targetLength > zoomLength + 2) {
          zoomLength = targetLength;
          continue;
        }
      }
      if (zoomFrom + zoomLength <= scrolled + 1) {
        break;
      }
      zoomLength = Math.max(scrolled - zoomFrom, 1);
    }

    const end = scrolled;
    const stop = Math.min(stageHeight / 4, end / 2);
    const runway = stop + stageHeight / 3;

    return {
      tops,
      spans,
      right,
      baseRight,
      canvas,
      height,
      offset,
      stageWidth,
      stageHeight,
      focus,
      tiles,
      least,
      across,
      zoomFrom,
      zoomLength,
      settled,
      launchFrom,
      ys,
      us,
      end,
      stop,
      runway,
    };
  }

  /**
   * Evaluate the scroll-follow 2D camera transform and telemetry for a given scroll reading.
   * @param {AtlasFollowPlan} plan
   * @param {number} scrolled
   * @param {number} prevScrolled
   * @param {number} prevNudge
   * @param {number} windowScrollY
   * @returns {AtlasFollowCameraResult}
   */
  function computeFollowCamera(plan, scrolled, prevScrolled, prevNudge, windowScrollY) {
    /** @param {number} point */
    const spanAt = (point) => {
      const at = alongOf(plan.tops, point);
      return curveOf(plan.spans, at.index, at.through);
    };
    /** @param {number} point */
    const shareAt = (point) => frameAtOf(point, plan.tops[0] ?? 0, plan.settled, plan.across);
    /** @param {number} point */
    const framingAt = (point) => {
      const length = Math.min(plan.stageHeight, plan.stageWidth) * LAUNCH;
      return length > 0
        ? plan.launchFrom + length * launchOf((point - plan.launchFrom) / length)
        : Math.max(point, plan.launchFrom);
    };

    const slowing = plan.end - plan.stop;
    const carried =
      scrolled <= slowing ? scrolled : slowing + settleOf(scrolled - slowing, plan.stop);
    const point =
      scrolled <= 0 ? plan.focus + scrolled : journeyOf(plan.ys, plan.us, Math.max(carried, 0));
    const line = plan.focus + Math.min(0, scrolled);
    const zoom = zoomAlongOf(carried, plan.zoomFrom, plan.zoomLength, plan.least);
    const room = plan.stageWidth;
    const framing = framingAt(point);
    const width = spanAt(point) * zoom;
    const framedWidth = spanAt(framing) * zoom;
    const range = Math.max(0, (plan.spans.at(-1) ?? 0) * zoom - room);
    const behind = Math.max(0, width - framedWidth);
    const f0 = followLeftOf(room, framedWidth, shareAt(framing), room * PAN_BEND);
    const framed = smoothMaxOf(behind, f0, Math.min(f0, room * PAN_BEND)) - (room - framedWidth);

    let nudge =
      prevNudge * Math.exp(-Math.abs(scrolled - prevScrolled) / Math.max(1, plan.stageHeight));
    const above = scrolled <= -plan.focus || windowScrollY <= 0;
    if (above) {
      nudge *= 1 - EASE;
    }
    if (Math.abs(nudge) < 0.5) {
      nudge = 0;
    }

    const reachSpan = plan.runway + plan.stop;
    const reach = reachSpan > 0 ? smootherstepOf((scrolled - slowing) / reachSpan) : 1;
    const path = betweenOf(framed, range, reach);
    const shift = Math.min(
      Math.max(path - nudge, Math.min(path, 0) - room / 2),
      Math.max(range, path),
    );
    const finalNudge = path - shift;
    const pan = -shift;

    // World point `(plan.right, point)` maps to screen `(plan.baseRight + shift, line)`.
    const translateX = plan.baseRight + shift - plan.right * zoom;
    const translateY = line - point * zoom;

    const shownSize = nearestSizeOf(plan.tiles.xlarge * zoom, plan.tiles);
    return {
      camera: { translateX, translateY, zoom },
      reading: {
        scrolled,
        point,
        line,
        zoom,
        pan,
        nudge: finalNudge,
        end: plan.end,
      },
      shownSize,
      needsEaseFrame: above && finalNudge !== 0,
    };
  }

  /**
   * Evaluate cubic-bezier(0.2, 0, 0, 1) easing (`--site-atlas-move-easing`).
   * @param {number} t
   * @returns {number}
   */
  function easeFlip(t) {
    if (t <= 0) {
      return 0;
    }
    if (t >= 1) {
      return 1;
    }
    // P1 = (0.2, 0), P2 = (0, 1): x(u) = 3*(1-u)^2*u*0.2 + u^3 = 0.6*u - 1.2*u^2 + 1.6*u^3
    // y(u) = 3*(1-u)*u^2 + u^3 = 3*u^2 - 2*u^3
    let u = t;
    for (let i = 0; i < 6; i += 1) {
      const x = ((1.6 * u - 1.2) * u + 0.6) * u - t;
      const dx = (4.8 * u - 2.4) * u + 0.6;
      if (Math.abs(x) < 1e-7 || dx <= 1e-9) {
        break;
      }
      u = Math.min(1, Math.max(0, u - x / dx));
    }
    return u * u * (3 - 2 * u);
  }

  /**
   * Compute viewport-space visible rectangles during a FLIP transition between two layouts/cameras.
   * Only tiles visible in either endpoint (expanded by `margin`) are interpolated.
   * @param {AtlasLayout} fromLayout
   * @param {AtlasCamera2D} fromCamera
   * @param {AtlasLayout} toLayout
   * @param {AtlasCamera2D} toCamera
   * @param {number} progress
   * @param {number} viewportWidth
   * @param {number} viewportHeight
   * @param {ReadonlyMap<number, number>} caseSides
   * @param {number} [margin]
   * @returns {AtlasInterpolatedTile[]}
   */
  function interpolateTiles(
    fromLayout,
    fromCamera,
    toLayout,
    toCamera,
    progress,
    viewportWidth,
    viewportHeight,
    caseSides,
    margin = 160,
  ) {
    const e = easeFlip(progress);
    /** @param {AtlasCamera2D} cam */
    const worldView = (cam) => ({
      x: -cam.translateX / cam.zoom,
      y: -cam.translateY / cam.zoom,
      width: viewportWidth / cam.zoom,
      height: viewportHeight / cam.zoom,
    });
    const fromVisible = visibleRange(fromLayout, worldView(fromCamera), margin / fromCamera.zoom);
    const toVisible = visibleRange(toLayout, worldView(toCamera), margin / toCamera.zoom);

    /** @type {Set<number>} */
    const union = new Set();
    for (const n of fromVisible) {
      union.add(n);
    }
    for (const n of toVisible) {
      union.add(n);
    }

    /**
     * @param {AtlasLayout} layout
     * @param {AtlasCamera2D} cam
     * @param {number} n
     */
    const screenBox = (layout, cam, n) => {
      const r = tileRect(layout, n);
      return {
        x: cam.translateX + r.x * cam.zoom,
        y: cam.translateY + r.y * cam.zoom,
        width: r.width * cam.zoom,
        height: r.height * cam.zoom,
      };
    };

    /**
     * @param {AtlasLayout} layout
     * @param {number} n
     */
    const ratioOf = (layout, n) => {
      const side = caseSides.get(n) ?? rowOf(n);
      if (layout.scale === "fixed") {
        return 1;
      }
      if (layout.scale === "global") {
        return Math.min(1, Math.max(0.02, side / Math.max(1, layout.largestSide)));
      }
      return Math.min(1, Math.max(0.02, rowRatioOf(n, side)));
    };

    /** @type {AtlasInterpolatedTile[]} */
    const result = [];
    const sorted = [...union].sort((a, b) => a - b);
    for (const n of sorted) {
      const inFrom = n <= fromLayout.maxN;
      const inTo = n <= toLayout.maxN;
      const side = caseSides.get(n) ?? rowOf(n);
      const showRef = toLayout.scale === "row" && side < rowOf(n) - 1e-9;

      if (inFrom && inTo) {
        const a = screenBox(fromLayout, fromCamera, n);
        const b = screenBox(toLayout, toCamera, n);
        const x = betweenOf(a.x, b.x, e);
        const y = betweenOf(a.y, b.y, e);
        const width = betweenOf(a.width, b.width, e);
        const height = betweenOf(a.height, b.height, e);
        if (
          x + width < -margin ||
          x > viewportWidth + margin ||
          y + height < -margin ||
          y > viewportHeight + margin
        ) {
          continue;
        }
        result.push({
          n,
          x,
          y,
          width,
          height,
          opacity: 1,
          ratio: betweenOf(ratioOf(fromLayout, n), ratioOf(toLayout, n), e),
          showReferenceFrame: showRef,
          scaleMode: toLayout.scale,
          cellPadding: betweenOf(
            fromLayout.cellPadding * fromCamera.zoom,
            toLayout.cellPadding * toCamera.zoom,
            e,
          ),
          numberSize: betweenOf(
            fromLayout.numberSize * fromCamera.zoom,
            toLayout.numberSize * toCamera.zoom,
            e,
          ),
        });
      } else if (inTo) {
        const b = screenBox(toLayout, toCamera, n);
        const revealScale = 0.92 + 0.08 * e;
        const width = b.width * revealScale;
        const height = b.height * revealScale;
        const x = b.x + (b.width - width) / 2;
        const y = b.y + (b.height - height) / 2;
        if (
          x + width < -margin ||
          x > viewportWidth + margin ||
          y + height < -margin ||
          y > viewportHeight + margin
        ) {
          continue;
        }
        result.push({
          n,
          x,
          y,
          width,
          height,
          opacity: e,
          ratio: ratioOf(toLayout, n),
          showReferenceFrame: showRef,
          scaleMode: toLayout.scale,
          cellPadding: toLayout.cellPadding * toCamera.zoom,
          numberSize: toLayout.numberSize * toCamera.zoom,
        });
      } else if (inFrom) {
        const a = screenBox(fromLayout, fromCamera, n);
        const fade = 1 - e;
        if (
          fade <= 0.01 ||
          a.x + a.width < -margin ||
          a.x > viewportWidth + margin ||
          a.y + a.height < -margin ||
          a.y > viewportHeight + margin
        ) {
          continue;
        }
        result.push({
          n,
          x: a.x,
          y: a.y,
          width: a.width,
          height: a.height,
          opacity: fade,
          ratio: ratioOf(fromLayout, n),
          showReferenceFrame: fromLayout.scale === "row" && side < rowOf(n) - 1e-9,
          scaleMode: fromLayout.scale,
          cellPadding: fromLayout.cellPadding * fromCamera.zoom,
          numberSize: fromLayout.numberSize * fromCamera.zoom,
        });
      }
    }
    return result;
  }

  // ---------------------------------------------------------------------------
  // 5. DOM Mounting, Sticky Viewport-Sized Canvas, Controls, Popover & A11y
  // ---------------------------------------------------------------------------

  /**
   * @param {HTMLElement} list
   * @returns {HTMLButtonElement[]}
   */
  function tabsOf(list) {
    return [...list.querySelectorAll('[role="tab"]')].filter(
      (tab) => tab instanceof HTMLButtonElement,
    );
  }

  /**
   * @param {HTMLElement} list
   * @param {(tab: HTMLButtonElement) => void} select
   * @param {AbortSignal} signal
   */
  function wireTabs(list, select, signal) {
    const buttons = tabsOf(list);
    list.addEventListener(
      "click",
      (event) => {
        const tab = event.target instanceof Element ? event.target.closest('[role="tab"]') : null;
        if (tab instanceof HTMLButtonElement && list.contains(tab)) {
          select(tab);
        }
      },
      { signal },
    );
    list.addEventListener(
      "keydown",
      (event) => {
        const focused = document.activeElement;
        const from = focused instanceof HTMLButtonElement ? buttons.indexOf(focused) : -1;
        if (from < 0 || event.altKey || event.ctrlKey || event.metaKey) {
          return;
        }
        const next = buttons[stepToOf(event.key, from, buttons.length)];
        if (next === undefined) {
          return;
        }
        event.preventDefault();
        next.focus();
        select(next);
      },
      { signal },
    );
  }

  /**
   * @param {string | null | undefined} value
   * @returns {AtlasSize}
   */
  function asSize(value) {
    return value === "medium" || value === "large" || value === "xlarge" ? value : "small";
  }

  /**
   * @param {string | null | undefined} value
   * @returns {AtlasScale}
   */
  function asScale(value) {
    return value === "fixed" || value === "global" ? value : "row";
  }

  /**
   * Mount the Canvas 2D Tiled/LOD Atlas Renderer onto a `[data-atlas-grid]` block or
   * standalone container.
   * @param {AtlasCanvasMountOptions} options
   * @returns {AtlasCanvasController}
   */
  function mount(options) {
    const block = options.block;
    const cells =
      options.cells ??
      (block.querySelector(".site-atlas-cells") instanceof HTMLElement
        ? /** @type {HTMLElement} */ (block.querySelector(".site-atlas-cells"))
        : null);
    const tabs =
      options.tabs !== undefined
        ? options.tabs
        : block.querySelector("[data-atlas-views]") instanceof HTMLElement
          ? /** @type {HTMLElement} */ (block.querySelector("[data-atlas-views]"))
          : null;
    const sizesEl =
      options.sizes !== undefined
        ? options.sizes
        : block.querySelector("[data-atlas-sizes]") instanceof HTMLElement
          ? /** @type {HTMLElement} */ (block.querySelector("[data-atlas-sizes]"))
          : null;
    const scalesEl =
      options.scales !== undefined
        ? options.scales
        : block.querySelector("[data-atlas-scales]") instanceof HTMLElement
          ? /** @type {HTMLElement} */ (block.querySelector("[data-atlas-scales]"))
          : null;
    const drawingsEl =
      options.drawings !== undefined
        ? options.drawings
        : block.querySelector("[data-atlas-drawings]") instanceof HTMLElement
          ? /** @type {HTMLElement} */ (block.querySelector("[data-atlas-drawings]"))
          : null;
    const rangesEl =
      options.ranges !== undefined
        ? options.ranges
        : block.querySelector("[data-atlas-ranges]") instanceof HTMLElement
          ? /** @type {HTMLElement} */ (block.querySelector("[data-atlas-ranges]"))
          : null;

    const bundleBase = (
      options.bundleUrl ??
      block.dataset.atlasPoseBundle ??
      cells?.dataset.atlasPoseBundle ??
      "assets/atlas-poses/"
    ).replace(/\/?$/, "/");
    const caseBaseUrl = (options.caseBaseUrl ?? "cases/").replace(/\/?$/, "/");
    const fetchFn = options.fetchImpl ?? globalThis.fetch.bind(globalThis);
    const frameBudgetMs =
      options.frameBudgetMs !== undefined && options.frameBudgetMs > 0
        ? options.frameBudgetMs
        : DEFAULT_FRAME_BUDGET_MS;

    const ac = new AbortController();
    const { signal } = ac;
    const followAc = new AbortController();

    const reducedQuery =
      typeof window.matchMedia === "function"
        ? window.matchMedia("(prefers-reduced-motion: reduce)")
        : null;
    const isReducedMotion = () => options.reducedMotion === true || reducedQuery?.matches;

    // Hide static fallback rows while Canvas renderer owns the display; restored on destroy().
    /** @type {{ el: HTMLElement, prevDisplay: string }[]} */
    const hiddenStatic = [];
    const hostParent = cells ?? block;
    if (cells !== null) {
      for (const child of [...cells.children]) {
        if (child instanceof HTMLElement && child.classList.contains("site-atlas-row")) {
          hiddenStatic.push({ el: child, prevDisplay: child.style.display });
          child.style.display = "none";
        }
      }
    }

    // Flow container holds vertical height; sticky stage keeps `<canvas>` strictly viewport-sized.
    const host = document.createElement("div");
    host.className = "site-atlas-canvas-host";
    host.style.position = "relative";
    host.style.width = "100%";

    const stage = document.createElement("div");
    stage.className = "site-atlas-canvas-stage";
    stage.style.position = "sticky";
    stage.style.top = "0";
    stage.style.width = "100%";
    stage.style.overflow = "hidden";
    stage.style.touchAction = "pan-y";

    const canvas = document.createElement("canvas");
    canvas.className = "site-atlas-canvas";
    canvas.tabIndex = 0;
    canvas.setAttribute("role", "region");
    canvas.setAttribute("aria-roledescription", "interactive packing atlas");
    canvas.setAttribute("aria-label", "Square packing atlas");
    canvas.style.display = "block";
    canvas.style.width = "100%";
    canvas.style.height = "100%";

    // Visually hidden live region for keyboard roving-focus announcements.
    const liveStatus = document.createElement("div");
    liveStatus.className = "site-atlas-canvas-status";
    liveStatus.setAttribute("aria-live", "polite");
    liveStatus.setAttribute("aria-atomic", "true");
    liveStatus.style.position = "absolute";
    liveStatus.style.width = "1px";
    liveStatus.style.height = "1px";
    liveStatus.style.overflow = "hidden";
    liveStatus.style.clipPath = "inset(50%)";
    liveStatus.style.whiteSpace = "nowrap";

    // Semantic proxy anchor so existing `case-popover.js` opens on click with zero edits to it.
    const proxyLink = document.createElement("a");
    proxyLink.className = "site-atlas-canvas-proxy";
    proxyLink.tabIndex = -1;
    proxyLink.setAttribute("aria-hidden", "true");
    proxyLink.style.position = "absolute";
    proxyLink.style.left = "0";
    proxyLink.style.top = "0";
    proxyLink.style.width = "1px";
    proxyLink.style.height = "1px";
    proxyLink.style.opacity = "0";
    proxyLink.style.pointerEvents = "none";
    proxyLink.style.overflow = "hidden";

    const runway = document.createElement("div");
    runway.className = "site-atlas-runway";
    runway.setAttribute("aria-hidden", "true");
    runway.style.pointerEvents = "none";

    stage.append(canvas, liveStatus, proxyLink);
    host.append(stage);
    hostParent.append(host);

    /** @type {{ display: string, overflow: string, position: string, direction: string } | null} */
    const prevCellsStyle =
      cells === null
        ? null
        : {
            display: cells.style.display,
            overflow: cells.style.overflow,
            position: cells.style.position,
            direction: cells.style.direction,
          };
    if (cells !== null) {
      cells.style.display = "block";
      cells.style.overflow = "visible";
      cells.style.position = "static";
      cells.style.direction = "ltr";
    }

    const ctx = canvas.getContext("2d");
    const scratchCanvas = document.createElement("canvas");

    /** @type {HTMLCanvasElement[]} */
    const canvasPool = [];

    /** @type {AtlasTileCache<HTMLCanvasElement>} */
    const cache = createTileCache({
      maxBytes: options.maxCacheBytes ?? DEFAULT_CACHE_BYTES,
      onEvict: (entry) => {
        if (canvasPool.length < 64) {
          canvasPool.push(entry.surface);
        } else {
          entry.surface.width = 0;
          entry.surface.height = 0;
        }
      },
    });

    /** @type {AtlasPoseBundleMeta | null} */
    let meta = options.meta ?? null;
    /** @type {Map<number, AtlasParsedPoseShard>} */
    const shards = new Map();
    /** @type {Map<number, Promise<AtlasParsedPoseShard>>} */
    const shardPromises = new Map();

    /** @type {AtlasView} */
    let currentView =
      options.initialView ?? (block.dataset.atlasView === "grid" ? "grid" : "triangle");
    /** @type {AtlasSize} */
    let currentSize = options.initialSize ?? asSize(block.dataset.atlasSize ?? "medium");
    /** @type {AtlasScale} */
    let currentScale = options.initialScale ?? asScale(block.dataset.atlasScale ?? "row");
    /** @type {AtlasDrawingMode} */
    let currentDrawing =
      options.initialDrawing ??
      (block.dataset.atlasDrawing === "original" ? "original" : "regularized");

    const attrMaxN = Number.parseInt(block.dataset.atlasMaxN ?? cells?.dataset.atlasMaxN ?? "", 10);
    let currentMaxN =
      options.initialMaxN ?? (Number.isInteger(attrMaxN) && attrMaxN >= 1 ? attrMaxN : 324);

    let following =
      (options.follow === true ||
        (options.follow === undefined &&
          document.documentElement.hasAttribute("data-site-atlas-follow"))) &&
      currentView === "triangle" &&
      !isReducedMotion();
    if (following) {
      currentSize = "xlarge";
      stage.style.height = `${Math.max(1, window.innerHeight || 900)}px`;
    }

    /** @type {AtlasSize} */
    let shownSize = currentSize;
    let focusedN = 1;
    /** @type {number | null} */
    let hoveredN = null;
    let keyboardFocusVisible = false;
    let panX = 0;
    let panXInitialized = false;
    let followNudge = 0;
    let stageWidth = 1200;
    let stageHeight = 900;
    let canvasDpr = Math.min(2, window.devicePixelRatio || 1);
    let visibleCount = 0;
    let pendingCount = 0;
    let renderCount = 0;
    let destroyed = false;
    let rafId = 0;

    /** @type {AtlasLayout | null} */
    let layout = null;
    /** @type {AtlasFollowPlan | null} */
    let followPlan = null;
    /** @type {AtlasCamera2D} */
    let lastCamera = { translateX: 0, translateY: 0, zoom: 1 };
    /** @type {AtlasFollowReading} */
    const followReading = {
      scrolled: 0,
      point: 0,
      line: 0,
      zoom: 1,
      pan: 0,
      nudge: 0,
      end: 0,
      lays: 0,
    };

    /**
     * Active FLIP animation state.
     * @type {{
     *   fromLayout: AtlasLayout,
     *   fromCamera: AtlasCamera2D,
     *   toLayout: AtlasLayout,
     *   toCamera: AtlasCamera2D,
     *   startTime: number,
     *   duration: number,
     *   sides: Map<number, number>,
     * } | null}
     */
    let activeFlip = null;
    /** @type {(() => void)[]} */
    let settleResolvers = [];

    const flushSettled = () => {
      const resolvers = settleResolvers;
      settleResolvers = [];
      for (const resolve of resolvers) {
        resolve();
      }
    };

    /** @returns {AtlasCacheMode} */
    const cacheMode = () => (currentDrawing === "original" ? "orig" : "reg");

    /**
     * Read effective case side for current drawing mode.
     * @param {number} n
     * @returns {number}
     */
    const caseSide = (n) => {
      const entry = meta?.cases[n - 1];
      if (entry === undefined) {
        return rowOf(n);
      }
      if (currentDrawing === "original" && entry.has_original && entry.orig_side !== undefined) {
        return entry.orig_side;
      }
      return entry.side;
    };

    /**
     * Build a map of active case sides up to `limit` (only during FLIP initiation).
     * @param {number} limit
     * @returns {Map<number, number>}
     */
    const buildSideMap = (limit) => {
      /** @type {Map<number, number>} */
      const map = new Map();
      for (let n = 1; n <= limit; n += 1) {
        map.set(n, caseSide(n));
      }
      return map;
    };

    /** Read CSS tokens from the block & document, with house defaults. */
    const readTokens = () => {
      const docStyle = getComputedStyle(document.documentElement);
      const blockStyle = getComputedStyle(block);
      const cellsStyle = cells !== null ? getComputedStyle(cells) : blockStyle;
      const rootPx = Number.parseFloat(docStyle.fontSize) || DEFAULT_ROOT_PX;
      const cellMinRaw = lengthPxOf(cellsStyle.getPropertyValue("--site-atlas-cell-min"), rootPx);
      const gapRaw = lengthPxOf(cellsStyle.getPropertyValue("--site-atlas-reference-gap"), rootPx);
      const padRaw = lengthPxOf(cellsStyle.getPropertyValue("--site-atlas-cell-padding"), rootPx);
      const acrossRaw = Number.parseFloat(
        blockStyle.getPropertyValue("--site-atlas-follow-across"),
      );
      const followNumRaw = lengthPxOf(
        blockStyle.getPropertyValue("--site-atlas-follow-number"),
        rootPx,
      );
      const legibleNumRaw = lengthPxOf(
        blockStyle.getPropertyValue("--site-atlas-follow-number-least"),
        rootPx,
      );
      const moveDurationRaw = millisecondsOf(
        blockStyle.getPropertyValue("--site-atlas-move-duration"),
      );

      /** @type {Record<AtlasSize, number>} */
      const sizeScales = {
        small:
          Number.parseFloat(cellsStyle.getPropertyValue("--site-atlas-scale-small")) ||
          SIZE_SCALES.small,
        medium:
          Number.parseFloat(cellsStyle.getPropertyValue("--site-atlas-scale-medium")) ||
          SIZE_SCALES.medium,
        large:
          Number.parseFloat(cellsStyle.getPropertyValue("--site-atlas-scale-large")) ||
          SIZE_SCALES.large,
        xlarge:
          Number.parseFloat(cellsStyle.getPropertyValue("--site-atlas-scale-xlarge")) ||
          SIZE_SCALES.xlarge,
      };

      const darkQuery =
        typeof window.matchMedia === "function"
          ? window.matchMedia("(prefers-color-scheme: dark)")
          : null;
      const resolvedAttr = document.documentElement.dataset.kpressResolvedTheme;
      const isDark =
        resolvedAttr === "dark" || (resolvedAttr !== "light" && darkQuery?.matches === true);

      /**
       * Validate a CSS color against Canvas 2D so unsupported color functions (e.g. `oklch()`
       * or `color-mix()` in older WebKit) never silently fall back to `#000000` black.
       * @param {string} raw
       * @param {string} fallback
       * @returns {string}
       */
      const safeColor = (raw, fallback) => {
        const trimmed = raw.trim();
        if (!trimmed) {
          return fallback;
        }
        const probe = scratchCanvas.getContext("2d");
        if (probe === null) {
          return trimmed;
        }
        probe.fillStyle = "#010203";
        probe.fillStyle = trimmed;
        if (probe.fillStyle !== "#010203" || trimmed.toLowerCase() === "#010203") {
          return String(probe.fillStyle);
        }
        return fallback;
      };

      const bg = isDark
        ? safeColor(docStyle.getPropertyValue("--kpress-doc-bg"), "#14171c")
        : "#ffffff";
      const text = isDark
        ? safeColor(docStyle.getPropertyValue("--kpress-doc-text"), "#e6edf3")
        : "#17202a";
      const muted = safeColor(
        docStyle.getPropertyValue("--kpress-doc-muted"),
        isDark ? "#9aa5b1" : "#5b6570",
      );
      const accent = safeColor(
        docStyle.getPropertyValue("--kpress-doc-accent"),
        isDark ? "#58a6ff" : "#0b5fff",
      );
      const referenceInk = safeColor(
        blockStyle.getPropertyValue("--site-atlas-reference-ink"),
        isDark ? "#52606d" : "#9ca3af",
      );
      const wash = safeColor(
        docStyle.getPropertyValue("--site-wash"),
        isDark ? "rgba(255, 255, 255, 0.08)" : "rgba(15, 23, 42, 0.08)",
      );
      const fontSans =
        docStyle.getPropertyValue("--kpress-font-sans").trim() ||
        'system-ui, -apple-system, "Segoe UI", sans-serif';

      return {
        rootPx,
        cellMin: Number.isFinite(cellMinRaw) && cellMinRaw > 0 ? cellMinRaw : DEFAULT_CELL_MIN,
        gap: Number.isFinite(gapRaw) && gapRaw >= 0 ? gapRaw : DEFAULT_GAP,
        cellPadding: Number.isFinite(padRaw) && padRaw >= 0 ? padRaw : DEFAULT_CELL_PADDING,
        across: Number.isFinite(acrossRaw) && acrossRaw > 0 ? acrossRaw : DEFAULT_FOLLOW_ACROSS,
        followNumberPx:
          Number.isFinite(followNumRaw) && followNumRaw > 0 ? followNumRaw : DEFAULT_FOLLOW_NUMBER,
        legibleNumberPx:
          Number.isFinite(legibleNumRaw) && legibleNumRaw > 0
            ? legibleNumRaw
            : DEFAULT_LEGIBLE_NUMBER,
        moveDuration:
          options.moveDurationMs !== undefined
            ? options.moveDurationMs
            : moveDurationRaw > 0
              ? moveDurationRaw
              : DEFAULT_MOVE_DURATION,
        sizeScales,
        colors: { bg, text, muted, accent, referenceInk, wash, fontSans },
      };
    };

    let tokens = readTokens();

    /**
     * Load a single pose shard index once, deduplicating concurrent requests.
     * @param {number} shardIdx
     * @returns {Promise<AtlasParsedPoseShard>}
     */
    const ensureShard = (shardIdx) => {
      const loaded = shards.get(shardIdx);
      if (loaded !== undefined) {
        return Promise.resolve(loaded);
      }
      const inFlight = shardPromises.get(shardIdx);
      if (inFlight !== undefined) {
        return inFlight;
      }
      const shardMeta = meta?.shards[shardIdx];
      if (shardMeta === undefined) {
        return Promise.reject(new RangeError(`unknown pose shard index ${shardIdx}`));
      }
      const url = new URL(shardMeta.file, new URL(bundleBase, document.baseURI)).href;
      const promise = fetchFn(url)
        .then((response) => {
          if (!response.ok) {
            throw new Error(`failed to fetch pose shard ${shardMeta.file}: ${response.status}`);
          }
          return response.arrayBuffer();
        })
        .then((buffer) => {
          const parsed = parsePoseShard(buffer);
          shards.set(shardIdx, parsed);
          if (!destroyed) {
            scheduleRender();
          }
          return parsed;
        });
      shardPromises.set(shardIdx, promise);
      return promise;
    };

    /**
     * Ensure every shard needed for cases `1..limit` is fetched.
     * @param {number} limit
     * @returns {Promise<void>}
     */
    const ensureShardsForMaxN = async (limit) => {
      if (meta === null) {
        return;
      }
      /** @type {Promise<AtlasParsedPoseShard>[]} */
      const needed = [];
      for (let idx = 0; idx < meta.shards.length; idx += 1) {
        const shardMeta = meta.shards[idx];
        if (shardMeta !== undefined && shardMeta.first_n <= limit) {
          needed.push(ensureShard(idx));
        }
      }
      await Promise.all(needed);
    };

    /** Update tab button ARIA states to reflect current view/size/scale/drawing/range. */
    const syncControlAttributes = () => {
      block.dataset.atlasView = currentView;
      block.dataset.atlasSize = currentSize;
      block.dataset.atlasScale = currentScale;
      block.dataset.atlasDrawing = currentDrawing;
      block.dataset.atlasMaxN = String(currentMaxN);
      if (following) {
        block.dataset.atlasFollow = "scroll";
        block.dataset.atlasZoom = "";
      } else {
        delete block.dataset.atlasZoom;
      }

      if (tabs !== null) {
        for (const tab of tabsOf(tabs)) {
          const on = tab.dataset.atlasTab === currentView;
          tab.setAttribute("aria-selected", String(on));
          tab.tabIndex = on ? 0 : -1;
        }
      }
      if (sizesEl !== null) {
        for (const tab of tabsOf(sizesEl)) {
          const on = tab.dataset.atlasSizeTab === shownSize;
          tab.setAttribute("aria-selected", String(on));
          tab.tabIndex = on ? 0 : -1;
        }
      }
      if (scalesEl !== null) {
        for (const tab of tabsOf(scalesEl)) {
          const on = tab.dataset.atlasScaleTab === currentScale;
          tab.setAttribute("aria-selected", String(on));
          tab.tabIndex = on ? 0 : -1;
        }
      }
      if (drawingsEl !== null) {
        for (const tab of tabsOf(drawingsEl)) {
          const on = tab.dataset.atlasDrawingTab === currentDrawing;
          tab.setAttribute("aria-selected", String(on));
          tab.tabIndex = on ? 0 : -1;
        }
      }
      if (rangesEl !== null) {
        for (const tab of tabsOf(rangesEl)) {
          const value = Number.parseInt(tab.dataset.atlasRangeTab ?? "", 10);
          const on = value === currentMaxN;
          tab.setAttribute("aria-selected", String(on));
          tab.tabIndex = on ? 0 : -1;
        }
      }
    };

    /**
     * Compute active layout and size the sticky viewport-bounded `<canvas>`.
     * Guarantees `canvas.width <= Math.ceil(window.innerWidth * dpr)` and
     * `canvas.height <= Math.ceil(window.innerHeight * dpr)`.
     * @param {boolean} [replanFollow]
     */
    const recomputeGeometry = (replanFollow = false) => {
      tokens = readTokens();
      const hostRect = host.getBoundingClientRect();
      const viewportW = Math.max(1, window.innerWidth || 1200);
      const viewportH = Math.max(1, window.innerHeight || 900);
      const measuredW = hostRect.width > 0 ? hostRect.width : viewportW;
      stageWidth = Math.max(1, Math.min(measuredW, viewportW));

      const effectiveMaxN = meta !== null ? Math.min(currentMaxN, meta.max_n) : currentMaxN;
      let largest = 0;
      if (meta !== null) {
        for (let n = 1; n <= effectiveMaxN; n += 1) {
          const s = caseSide(n);
          if (s > largest) {
            largest = s;
          }
        }
      }

      layout = computeLayout({
        maxN: effectiveMaxN,
        view: currentView,
        size: following ? "xlarge" : currentSize,
        scale: currentScale,
        viewportWidth: stageWidth,
        cellMin: tokens.cellMin,
        gap: tokens.gap,
        cellPadding: tokens.cellPadding,
        rootPx: tokens.rootPx,
        followNumberPx: following ? tokens.followNumberPx : undefined,
        sizeScales: tokens.sizeScales,
        cases: meta?.cases,
        largestSide: largest > 0 ? largest : undefined,
      });

      if (following && currentView === "triangle") {
        stageHeight = viewportH;
        if (replanFollow || followPlan === null) {
          followReading.lays += 1;
          /** @type {Record<AtlasSize, number>} */
          const tileWidths = {
            small: tileAtOf(stageWidth, tokens.cellMin, tokens.sizeScales.small, tokens.gap),
            medium: tileAtOf(stageWidth, tokens.cellMin, tokens.sizeScales.medium, tokens.gap),
            large: tileAtOf(stageWidth, tokens.cellMin, tokens.sizeScales.large, tokens.gap),
            xlarge: tileAtOf(stageWidth, tokens.cellMin, tokens.sizeScales.xlarge, tokens.gap),
          };
          const blockTopDoc = block.getBoundingClientRect().top + window.scrollY;
          const hostTopDoc = host.getBoundingClientRect().top + window.scrollY;
          const offset = Math.max(0, hostTopDoc - blockTopDoc);
          followPlan = computeFollowPlan({
            layout,
            stageWidth,
            stageHeight,
            offset,
            blockTopDoc,
            tiles: tileWidths,
            across: tokens.across,
            followNumberPx: tokens.followNumberPx,
            legibleNumberPx: tokens.legibleNumberPx,
          });
          // Keep `runway` inside `host` right after the sticky `stage` so `host` spans
          // `stageHeight + end + runway` and `stage` stays pinned to the viewport for the
          // entire scroll journey (all the way to row 32 / n = 1024).
          host.style.height = "";
          runway.style.blockSize = `${Math.ceil(followPlan.end + followPlan.runway)}px`;
          if (runway.parentElement !== host) {
            stage.after(runway);
          }
        }
      } else {
        if (runway.isConnected) {
          runway.remove();
        }
        followPlan = null;
        const totalH = Math.max(1, Math.ceil(layout.totalHeight));
        stageHeight = Math.max(1, Math.min(totalH, viewportH));
        host.style.height = `${totalH}px`;

        const maxPan = Math.max(0, layout.contentWidth - stageWidth);
        if (!panXInitialized) {
          // Static Triangle starts right-aligned (matching `direction: rtl`); Grid starts at 0.
          panX = currentView === "triangle" ? maxPan : 0;
          panXInitialized = true;
        } else {
          panX = Math.max(0, Math.min(maxPan, panX));
        }
      }

      stage.style.height = `${stageHeight}px`;
      canvasDpr = Math.min(2, window.devicePixelRatio || 1);
      const cssW = Math.max(1, Math.min(Math.round(stageWidth), viewportW));
      const cssH = Math.max(1, Math.min(Math.round(stageHeight), viewportH));
      const backingW = Math.max(1, Math.round(cssW * canvasDpr));
      const backingH = Math.max(1, Math.round(cssH * canvasDpr));
      if (canvas.width !== backingW || canvas.height !== backingH) {
        canvas.width = backingW;
        canvas.height = backingH;
      }
      canvas.style.width = `${cssW}px`;
      canvas.style.height = `${cssH}px`;
    };

    /**
     * Compute the current non-FLIP 2D camera transform for the sticky stage.
     * @returns {{ camera: AtlasCamera2D, needsMoreFrames: boolean }}
     */
    const computeCurrentCamera = () => {
      if (layout === null) {
        return { camera: { translateX: 0, translateY: 0, zoom: 1 }, needsMoreFrames: false };
      }
      if (following && followPlan !== null && currentView === "triangle") {
        const scrolled = -(block.getBoundingClientRect().top + followPlan.offset);
        const result = computeFollowCamera(
          followPlan,
          scrolled,
          followReading.scrolled,
          followNudge,
          window.scrollY,
        );
        followNudge = result.reading.nudge;
        Object.assign(followReading, result.reading);
        block.atlasFollow = followReading;
        if (result.shownSize !== shownSize) {
          shownSize = result.shownSize;
          syncControlAttributes();
        }
        return { camera: result.camera, needsMoreFrames: result.needsEaseFrame };
      }

      const hostRect = host.getBoundingClientRect();
      const maxScrollY = Math.max(0, layout.totalHeight - stageHeight);
      const scrollY = Math.max(0, Math.min(maxScrollY, -hostRect.top));
      const maxPan = Math.max(0, layout.contentWidth - stageWidth);
      const clampedPanX = Math.max(0, Math.min(maxPan, panX));
      panX = clampedPanX;
      return {
        camera: {
          translateX: -clampedPanX,
          translateY: -scrollY,
          zoom: 1,
        },
        needsMoreFrames: false,
      };
    };

    /**
     * Resolve the binary shard for case `n` under active mode (or `null` for grids / unloaded).
     * Triggers lazy fetch if the required shard is not loaded yet.
     * @param {AtlasPoseCaseMeta} entry
     * @param {AtlasCacheMode} mode
     * @returns {AtlasParsedPoseShard | null}
     */
    const shardForCase = (entry, mode) => {
      const useOrig = mode === "orig" && entry.has_original;
      const isGrid = useOrig ? entry.orig_grid === true : entry.grid;
      if (isGrid) {
        return null;
      }
      const shardIdx = useOrig ? entry.orig_shard : entry.shard;
      if (shardIdx === undefined) {
        return null;
      }
      const loaded = shards.get(shardIdx);
      if (loaded !== undefined) {
        return loaded;
      }
      void ensureShard(shardIdx).catch(() => {});
      return null;
    };

    /**
     * Draw one tile (packing bitmap + optional row reference frame + hover/focus + caption).
     * @param {CanvasRenderingContext2D} drawCtx
     * @param {number} n
     * @param {number} x
     * @param {number} y
     * @param {number} width
     * @param {number} height
     * @param {number} opacity
     * @param {number} ratio
     * @param {boolean} showReferenceFrame
     * @param {AtlasScale} scaleMode
     * @param {number} cellPadding
     * @param {number} numberSize
     * @param {{ n: number, mode: AtlasCacheMode, lod: number, distSq: number }[]} misses
     * @param {number} centerX
     * @param {number} centerY
     */
    const drawOneTile = (
      drawCtx,
      n,
      x,
      y,
      width,
      height,
      opacity,
      ratio,
      showReferenceFrame,
      scaleMode,
      cellPadding,
      numberSize,
      misses,
      centerX,
      centerY,
    ) => {
      if (opacity <= 0.01 || width <= 0.5 || height <= 0.5) {
        return;
      }
      const pad = Math.min(cellPadding, width * 0.25);
      const slotSize = Math.max(1, width - 2 * pad);
      const slotX = x + pad;
      const slotY = y + pad;
      const drawSize = Math.max(1, slotSize * ratio);
      const drawX = scaleMode === "global" ? slotX + (slotSize - drawSize) / 2 : slotX;
      const drawY =
        scaleMode === "row"
          ? slotY + (slotSize - drawSize)
          : scaleMode === "global"
            ? slotY + (slotSize - drawSize) / 2
            : slotY;

      const needAlpha = opacity < 0.999;
      if (needAlpha) {
        drawCtx.save();
        drawCtx.globalAlpha = opacity;
      }

      // Hover wash & keyboard focus ring.
      if (hoveredN === n) {
        drawCtx.fillStyle = tokens.colors.wash;
        drawCtx.fillRect(x, y, width, height);
      }

      const frameLineWidth = frameStrokeWidth(drawSize);

      // Row-scale outer reference square (side < row(n)).
      // In Row scale, stroke only the exposed upper/right L-perimeter so the shared
      // bottom-left edges never accumulate double-stroked alpha beneath the container ink.
      if (showReferenceFrame && slotSize >= 4) {
        drawCtx.strokeStyle = tokens.colors.referenceInk;
        drawCtx.lineWidth = frameLineWidth;
        if (scaleMode === "row") {
          drawCtx.beginPath();
          drawCtx.moveTo(slotX, drawY);
          drawCtx.lineTo(slotX, slotY);
          drawCtx.lineTo(slotX + slotSize, slotY);
          drawCtx.lineTo(slotX + slotSize, slotY + slotSize);
          drawCtx.lineTo(drawX + drawSize, slotY + slotSize);
          drawCtx.stroke();
        } else {
          drawCtx.strokeRect(slotX, slotY, slotSize, slotSize);
        }
      }

      const mode = cacheMode();
      const lod = quantizeLod(drawSize * canvasDpr);
      const exact = cache.get(n, mode, lod);
      if (exact !== undefined) {
        drawCtx.drawImage(exact.surface, drawX, drawY, drawSize, drawSize);
      } else {
        const fallback = cache.getBest(n, mode, lod);
        if (fallback !== undefined) {
          drawCtx.drawImage(fallback.surface, drawX, drawY, drawSize, drawSize);
        } else {
          // Crisp bounded placeholder while time-sliced pump fills the tile.
          const entry = meta?.cases[n - 1];
          drawCtx.fillStyle = entry?.grid ? (meta?.grid_fill ?? DEFAULT_GRID_FILL) : "#dbe6e2";
          drawCtx.fillRect(drawX, drawY, drawSize, drawSize);
        }
        const dx = x + width * 0.5 - centerX;
        const dy = y + height * 0.5 - centerY;
        misses.push({ n, mode, lod, distSq: dx * dx + dy * dy });
      }

      // Enclosing packing container outline in the exact same CSS-pixel space and stroke
      // width as the outer reference frame, flush along the shared bottom-left edges.
      drawCtx.strokeStyle = tokens.colors.text;
      drawCtx.lineWidth = frameLineWidth;
      drawCtx.strokeRect(drawX, drawY, drawSize, drawSize);

      // Case number caption centered below square slot.
      const effectiveNumberSize = captionFontSize(numberSize, width);
      if (effectiveNumberSize >= 6 && width >= 14) {
        drawCtx.fillStyle = tokens.colors.muted;
        drawCtx.font = `500 ${effectiveNumberSize}px ${tokens.colors.fontSans}`;
        drawCtx.textAlign = "center";
        drawCtx.textBaseline = "top";
        drawCtx.fillText(String(n), x + width * 0.5, slotY + slotSize + Math.max(1.5, pad * 0.5));
      }

      if (keyboardFocusVisible && focusedN === n) {
        drawCtx.strokeStyle = tokens.colors.accent;
        drawCtx.lineWidth = 2;
        drawCtx.strokeRect(x + 1, y + 1, Math.max(0, width - 2), Math.max(0, height - 2));
      }

      if (needAlpha) {
        drawCtx.restore();
      }
    };

    /**
     * Time-sliced raster pump: rasterizes missing visible tiles closest to viewport center first
     * without exceeding `budgetMs`.
     * @param {{ n: number, mode: AtlasCacheMode, lod: number, distSq: number }[]} misses
     * @param {number} startMs
     * @param {number} budgetMs
     * @returns {number} remaining unrasterized count
     */
    const pumpRaster = (misses, startMs, budgetMs) => {
      if (meta === null || misses.length === 0) {
        return 0;
      }
      misses.sort((a, b) => a.distSq - b.distSq);
      let completed = 0;
      for (let i = 0; i < misses.length; i += 1) {
        if (i > 0 && performance.now() - startMs >= budgetMs) {
          break;
        }
        const job = misses[i];
        if (job === undefined) {
          continue;
        }
        if (cache.get(job.n, job.mode, job.lod) !== undefined) {
          completed += 1;
          continue;
        }
        const entry = meta.cases[job.n - 1];
        if (entry === undefined) {
          completed += 1;
          continue;
        }
        const shard = shardForCase(entry, job.mode);
        const useOrig = job.mode === "orig" && entry.has_original;
        const isGrid = useOrig ? entry.orig_grid === true : entry.grid;
        if (!isGrid && shard === null) {
          continue;
        }
        const surface = canvasPool.pop() ?? document.createElement("canvas");
        const ok = drawCaseToCanvas(surface, entry, job.mode, job.lod, meta, shard, {
          background: tokens.colors.bg,
          strokeColor: tokens.colors.text,
          containerStrokeColor: tokens.colors.text,
          drawContainerOutline: false,
          scratchCanvas,
          supersample: true,
        });
        if (ok) {
          cache.set(job.n, job.mode, job.lod, surface);
          completed += 1;
        } else if (canvasPool.length < 64) {
          canvasPool.push(surface);
        }
      }
      return Math.max(0, misses.length - completed);
    };

    /** Render one frame to the viewport-sized `<canvas>`. */
    const renderFrame = () => {
      rafId = 0;
      if (destroyed || ctx === null || layout === null) {
        return;
      }
      const frameStart = performance.now();
      renderCount += 1;

      const cssW = canvas.width / canvasDpr;
      const cssH = canvas.height / canvasDpr;
      ctx.setTransform(canvasDpr, 0, 0, canvasDpr, 0, 0);
      ctx.clearRect(0, 0, cssW, cssH);

      const centerX = cssW * 0.5;
      const centerY = cssH * 0.5;
      /** @type {{ n: number, mode: AtlasCacheMode, lod: number, distSq: number }[]} */
      const misses = [];
      let needsNextFrame = false;

      if (activeFlip !== null) {
        const elapsed = frameStart - activeFlip.startTime;
        const progress = activeFlip.duration > 0 ? Math.min(1, elapsed / activeFlip.duration) : 1;
        const tiles = interpolateTiles(
          activeFlip.fromLayout,
          activeFlip.fromCamera,
          activeFlip.toLayout,
          activeFlip.toCamera,
          progress,
          cssW,
          cssH,
          activeFlip.sides,
          120,
        );
        visibleCount = tiles.length;
        for (const tile of tiles) {
          drawOneTile(
            ctx,
            tile.n,
            tile.x,
            tile.y,
            tile.width,
            tile.height,
            tile.opacity,
            tile.ratio,
            tile.showReferenceFrame,
            tile.scaleMode,
            tile.cellPadding,
            tile.numberSize,
            misses,
            centerX,
            centerY,
          );
        }
        if (progress < 1) {
          needsNextFrame = true;
        } else {
          lastCamera = activeFlip.toCamera;
          activeFlip = null;
          flushSettled();
        }
      } else {
        const { camera, needsMoreFrames } = computeCurrentCamera();
        lastCamera = camera;
        if (needsMoreFrames) {
          needsNextFrame = true;
        }
        const viewRect = {
          x: -camera.translateX / camera.zoom,
          y: -camera.translateY / camera.zoom,
          width: cssW / camera.zoom,
          height: cssH / camera.zoom,
        };
        // Keep visibility margin strictly bounded in screen pixels so zoomed-out n=1024
        // frames never touch hundreds of off-screen tiles.
        const prefetch = 32 / camera.zoom;
        const visible = visibleRange(layout, viewRect, prefetch);
        visibleCount = visible.length;

        // Pre-warm a tight budget of on-screen missing tiles so newly entering tiles draw
        // crisp immediately while staying well under the 16.6ms 60fps frame budget.
        let pumpedInPrepass = false;
        if (meta !== null) {
          const mode = cacheMode();
          /** @type {{ n: number, mode: AtlasCacheMode, lod: number, distSq: number }[]} */
          const preMisses = [];
          for (const n of visible) {
            const r = tileRect(layout, n);
            const sx = camera.translateX + r.x * camera.zoom;
            const sy = camera.translateY + r.y * camera.zoom;
            const sw = r.width * camera.zoom;
            const sh = r.height * camera.zoom;
            if (sx + sw < -2 || sx > cssW + 2 || sy + sh < -2 || sy > cssH + 2) {
              continue;
            }
            const side = caseSide(n);
            const dBox = drawingRect(
              { x: sx, y: sy, width: sw, height: sh },
              layout.cellPadding * camera.zoom,
              n,
              side,
              layout.scale,
              layout.largestSide,
            );
            const lod = quantizeLod(dBox.size * canvasDpr);
            if (cache.get(n, mode, lod) === undefined) {
              const dx = sx + sw * 0.5 - centerX;
              const dy = sy + sh * 0.5 - centerY;
              preMisses.push({ n, mode, lod, distSq: dx * dx + dy * dy });
            }
          }
          if (preMisses.length > 0) {
            pumpRaster(preMisses, frameStart, frameBudgetMs);
            pumpedInPrepass = true;
          }
        }

        for (const n of visible) {
          const r = tileRect(layout, n);
          const sx = camera.translateX + r.x * camera.zoom;
          const sy = camera.translateY + r.y * camera.zoom;
          const sw = r.width * camera.zoom;
          const sh = r.height * camera.zoom;
          if (sx + sw < -2 || sx > cssW + 2 || sy + sh < -2 || sy > cssH + 2) {
            continue;
          }
          const side = caseSide(n);
          const dBox = drawingRect(
            { x: sx, y: sy, width: sw, height: sh },
            layout.cellPadding * camera.zoom,
            n,
            side,
            layout.scale,
            layout.largestSide,
          );
          drawOneTile(
            ctx,
            n,
            sx,
            sy,
            sw,
            sh,
            1,
            dBox.ratio,
            dBox.showReferenceFrame,
            layout.scale,
            layout.cellPadding * camera.zoom,
            layout.numberSize * camera.zoom,
            misses,
            centerX,
            centerY,
          );
        }

        if (pumpedInPrepass && misses.length > 0) {
          pendingCount = misses.length;
          needsNextFrame = true;
        }
      }

      // If no pre-pass ran (e.g. during FLIP), use the frame budget now.
      if (activeFlip !== null && misses.length > 0) {
        const remaining = pumpRaster(misses, frameStart, frameBudgetMs);
        pendingCount = remaining;
        if (remaining > 0 || misses.length > 0) {
          needsNextFrame = true;
        }
      } else if (misses.length === 0) {
        pendingCount = 0;
      }

      if (needsNextFrame) {
        scheduleRender();
      }
    };

    const scheduleRender = () => {
      if (destroyed || rafId !== 0) {
        return;
      }
      rafId = requestAnimationFrame(renderFrame);
    };

    /**
     * Transition to a mutated state with FLIP animation (honoring reduced motion).
     * @param {() => void} mutate
     * @param {boolean} [replanFollow]
     */
    const transitionWithFlip = (mutate, replanFollow = false) => {
      const prevLayout = layout;
      const prevCamera = { ...lastCamera };
      mutate();
      syncControlAttributes();
      recomputeGeometry(replanFollow);
      const nextLayout = layout;
      const { camera: nextCamera } = computeCurrentCamera();
      lastCamera = nextCamera;

      const duration = isReducedMotion() ? 0 : tokens.moveDuration;
      if (prevLayout !== null && nextLayout !== null && duration > 0) {
        activeFlip = {
          fromLayout: prevLayout,
          fromCamera: prevCamera,
          toLayout: nextLayout,
          toCamera: nextCamera,
          startTime: performance.now(),
          duration,
          sides: buildSideMap(Math.max(prevLayout.maxN, nextLayout.maxN)),
        };
      } else {
        activeFlip = null;
        flushSettled();
      }
      scheduleRender();
    };

    /** Exit scroll-follow mode cleanly and keep the reader's current size. */
    const hold = () => {
      if (!following) {
        return;
      }
      following = false;
      followAc.abort();
      block.dataset.atlasFollow = "held";
      delete block.dataset.atlasZoom;
      currentSize = shownSize;
      panXInitialized = false;
      recomputeGeometry(false);
      syncControlAttributes();
      scheduleRender();
    };

    /** @param {AtlasView} next */
    const setView = (next) => {
      const normalized = next === "grid" ? "grid" : "triangle";
      if (normalized === currentView && !following) {
        return;
      }
      transitionWithFlip(() => {
        if (following) {
          following = false;
          followAc.abort();
          block.dataset.atlasFollow = "held";
          currentSize = shownSize;
        }
        currentView = normalized;
        panXInitialized = false;
      }, false);
    };

    /** @param {AtlasSize} next */
    const setSize = (next) => {
      const normalized = asSize(next);
      if (normalized === currentSize && !following) {
        return;
      }
      transitionWithFlip(() => {
        if (following) {
          following = false;
          followAc.abort();
          block.dataset.atlasFollow = "held";
        }
        currentSize = normalized;
        shownSize = normalized;
        panXInitialized = false;
      }, false);
    };

    /** @param {AtlasScale} next */
    const setScale = (next) => {
      const normalized = asScale(next);
      if (normalized === currentScale) {
        return;
      }
      transitionWithFlip(() => {
        currentScale = normalized;
      }, false);
    };

    /** @param {AtlasDrawingMode} next */
    const setDrawing = (next) => {
      const normalized = next === "original" ? "original" : "regularized";
      if (normalized === currentDrawing) {
        return;
      }
      transitionWithFlip(() => {
        currentDrawing = normalized;
      }, false);
    };

    /**
     * Expand or collapse the displayed case range (`maxN`), lazily fetching newly required shards.
     * @param {number} nextMaxN
     * @returns {Promise<void>}
     */
    const setMaxN = async (nextMaxN) => {
      const clamped = Math.max(
        1,
        Math.min(Math.floor(nextMaxN), meta !== null ? meta.max_n : Math.floor(nextMaxN)),
      );
      if (clamped === currentMaxN) {
        await ensureShardsForMaxN(clamped);
        return;
      }
      transitionWithFlip(() => {
        currentMaxN = clamped;
        if (focusedN > clamped) {
          focusedN = clamped;
        }
        panXInitialized = false;
      }, following);
      await ensureShardsForMaxN(clamped);
      if (!destroyed) {
        scheduleRender();
      }
    };

    /** @param {number} nextPanX */
    const setPanX = (nextPanX) => {
      if (layout === null) {
        return;
      }
      const maxPan = Math.max(0, layout.contentWidth - stageWidth);
      panX = Math.max(0, Math.min(maxPan, nextPanX));
      panXInitialized = true;
      scheduleRender();
    };

    /**
     * Update ARIA label and live status for a focused case.
     * @param {number} n
     */
    const announceFocus = (n) => {
      const entry = meta?.cases[n - 1];
      const side = caseSide(n);
      const credit =
        entry !== undefined
          ? currentDrawing === "original" && entry.orig_credit !== undefined
            ? entry.orig_credit
            : entry.credit
          : "";
      const prov = entry?.provisional ? " (provisional preview)" : "";
      const description = `Case ${n} of ${currentMaxN}, side ${side.toFixed(4)}${prov}${credit ? `, ${credit}` : ""}`;
      canvas.setAttribute("aria-label", description);
      liveStatus.textContent = description;
    };

    /**
     * Ensure case `n` is scrolled/panned into view on the stage.
     * @param {number} n
     */
    const scrollToCase = (n) => {
      if (layout === null || n < 1 || n > layout.maxN) {
        return;
      }
      if (following) {
        hold();
      }
      if (layout === null) {
        return;
      }
      const rect = tileRect(layout, n);
      const maxPan = Math.max(0, layout.contentWidth - stageWidth);
      const targetPan = rect.x + rect.width * 0.5 - stageWidth * 0.5;
      panX = Math.max(0, Math.min(maxPan, targetPan));
      panXInitialized = true;

      const hostTopDoc = host.getBoundingClientRect().top + window.scrollY;
      const targetScrollY = Math.max(
        0,
        hostTopDoc + rect.y + rect.height * 0.5 - stageHeight * 0.5,
      );
      window.scrollTo({ top: targetScrollY, behavior: "instant" });
      scheduleRender();
    };

    /**
     * Convert viewport client coordinates to case `n` or `null`.
     * @param {number} clientX
     * @param {number} clientY
     * @returns {number | null}
     */
    const hitTestClient = (clientX, clientY) => {
      if (layout === null) {
        return null;
      }
      const rect = canvas.getBoundingClientRect();
      const stageX = clientX - rect.left;
      const stageY = clientY - rect.top;
      if (stageX < 0 || stageY < 0 || stageX > rect.width || stageY > rect.height) {
        return null;
      }
      const worldX = (stageX - lastCamera.translateX) / lastCamera.zoom;
      const worldY = (stageY - lastCamera.translateY) / lastCamera.zoom;
      return hitTest(layout, worldX, worldY);
    };

    /**
     * Return viewport client bounding rect for case `n`, or `null` if out of range.
     * @param {number} n
     * @returns {AtlasCanvasClientRect | null}
     */
    const screenRectForCase = (n) => {
      if (layout === null || n < 1 || n > layout.maxN) {
        return null;
      }
      const canvasRect = canvas.getBoundingClientRect();
      const r = tileRect(layout, n);
      const left = canvasRect.left + lastCamera.translateX + r.x * lastCamera.zoom;
      const top = canvasRect.top + lastCamera.translateY + r.y * lastCamera.zoom;
      const width = r.width * lastCamera.zoom;
      const height = r.height * lastCamera.zoom;
      return {
        left,
        top,
        right: left + width,
        bottom: top + height,
        width,
        height,
      };
    };

    /**
     * Activate case `n` via `onSelectCase` callback and/or semantic proxy link for `case-popover.js`.
     * @param {number} n
     */
    const activateCase = (n) => {
      const href = options.caseHref !== undefined ? options.caseHref(n) : `${caseBaseUrl}${n}.html`;
      focusedN = n;
      announceFocus(n);
      if (options.onSelectCase !== undefined) {
        options.onSelectCase(n, href, canvas);
      }
      if (options.useCasePopover !== false) {
        proxyLink.dataset.case = String(n);
        proxyLink.setAttribute("href", href);
        const clickEvent = new MouseEvent("click", {
          bubbles: true,
          cancelable: true,
          button: 0,
          view: window,
        });
        proxyLink.dispatchEvent(clickEvent);
      }
    };

    // Prevent proxyLink from triggering an unwanted full-page navigation when `onSelectCase`
    // handled the click and `case-popover.js` is not mounted.
    proxyLink.addEventListener(
      "click",
      (event) => {
        if (options.onSelectCase !== undefined) {
          event.preventDefault();
        }
      },
      { signal },
    );

    // Return focus from proxyLink back to canvas when `case-popover.js` closes.
    proxyLink.addEventListener(
      "focus",
      () => {
        canvas.focus({ preventScroll: true });
      },
      { signal },
    );

    // Pointer hover, drag-pan (non-follow), and click activation.
    /** @type {{ x: number, y: number, startPan: number, dragged: boolean } | null} */
    let dragState = null;

    canvas.addEventListener(
      "pointermove",
      (event) => {
        if (dragState !== null && !following && currentView === "triangle") {
          const dx = event.clientX - dragState.x;
          if (Math.abs(dx) > 4) {
            dragState.dragged = true;
          }
          if (dragState.dragged) {
            setPanX(dragState.startPan - dx);
            return;
          }
        }
        const hit = hitTestClient(event.clientX, event.clientY);
        if (hit !== hoveredN) {
          hoveredN = hit;
          canvas.style.cursor = hit !== null ? "pointer" : "default";
          if (hit !== null) {
            const entry = meta?.cases[hit - 1];
            const side = caseSide(hit);
            canvas.title = `n = ${hit} (s = ${side.toFixed(4)})${entry?.provisional ? " — provisional" : ""}`;
          } else {
            canvas.title = "";
          }
          scheduleRender();
        }
      },
      { signal },
    );

    canvas.addEventListener(
      "pointerleave",
      () => {
        if (hoveredN !== null) {
          hoveredN = null;
          canvas.style.cursor = "default";
          canvas.title = "";
          scheduleRender();
        }
      },
      { signal },
    );

    canvas.addEventListener(
      "pointerdown",
      (event) => {
        if (event.button !== 0) {
          return;
        }
        keyboardFocusVisible = false;
        if (!following && currentView === "triangle") {
          dragState = { x: event.clientX, y: event.clientY, startPan: panX, dragged: false };
        }
      },
      { signal },
    );

    canvas.addEventListener(
      "pointerup",
      () => {
        dragState = null;
      },
      { signal },
    );

    canvas.addEventListener(
      "click",
      (event) => {
        if (
          event.button !== 0 ||
          event.metaKey ||
          event.ctrlKey ||
          event.shiftKey ||
          event.altKey
        ) {
          return;
        }
        if (dragState?.dragged) {
          dragState = null;
          return;
        }
        const hit = hitTestClient(event.clientX, event.clientY);
        if (hit !== null) {
          activateCase(hit);
        }
      },
      { signal },
    );

    // Keyboard roving focus across the atlas.
    canvas.addEventListener(
      "focus",
      () => {
        keyboardFocusVisible = true;
        announceFocus(focusedN);
        scheduleRender();
      },
      { signal },
    );

    canvas.addEventListener(
      "blur",
      () => {
        keyboardFocusVisible = false;
        scheduleRender();
      },
      { signal },
    );

    canvas.addEventListener(
      "keydown",
      (event) => {
        if (layout === null || event.altKey || event.ctrlKey || event.metaKey) {
          return;
        }
        let next = focusedN;
        if (event.key === "ArrowRight") {
          next = Math.min(layout.maxN, focusedN + 1);
        } else if (event.key === "ArrowLeft") {
          next = Math.max(1, focusedN - 1);
        } else if (event.key === "Home") {
          next = 1;
        } else if (event.key === "End") {
          next = layout.maxN;
        } else if (event.key === "ArrowDown" || event.key === "ArrowUp") {
          const dir = event.key === "ArrowDown" ? 1 : -1;
          if (layout.view === "grid") {
            next = Math.max(1, Math.min(layout.maxN, focusedN + dir * layout.cols));
          } else {
            const visualRow = triangleVisualRowOf(layout.maxN, rowOf(focusedN));
            const targetVisualRow = Math.max(1, Math.min(layout.numRows, visualRow + dir));
            const currentInfo = triangleVisualRowMetrics(layout, visualRow);
            const targetInfo = triangleVisualRowMetrics(layout, targetVisualRow);
            const fromRight = currentInfo.last - focusedN;
            next = Math.max(
              targetInfo.first,
              Math.min(targetInfo.last, targetInfo.last - fromRight),
            );
          }
        } else if (event.key === "Enter" || event.key === " ") {
          event.preventDefault();
          activateCase(focusedN);
          return;
        } else {
          return;
        }

        event.preventDefault();
        keyboardFocusVisible = true;
        if (next !== focusedN) {
          focusedN = next;
          announceFocus(focusedN);
          scrollToCase(focusedN);
          scheduleRender();
        }
      },
      { signal },
    );

    // Horizontal wheel panning (follow-mode nudge OR static Triangle panX).
    const swipeFilter = sidewaysOf();
    stage.addEventListener(
      "wheel",
      (event) => {
        const scale = event.deltaMode === 1 ? 16 : event.deltaMode === 2 ? stageWidth : 1;
        const delta = swipeFilter(event.deltaX * scale, event.deltaY * scale, event.timeStamp);
        if (delta === 0) {
          return;
        }
        if (following) {
          followNudge += delta;
          scheduleRender();
        } else if (currentView === "triangle") {
          setPanX(panX + delta);
        }
      },
      { passive: true, signal },
    );

    // Window scroll & resize listeners.
    window.addEventListener(
      "scroll",
      () => {
        scheduleRender();
      },
      { passive: true, signal },
    );

    let lastWinWidth = window.innerWidth;
    window.addEventListener(
      "resize",
      () => {
        const heightDelta = Math.abs(window.innerHeight - stageHeight);
        if (
          !following ||
          window.innerWidth !== lastWinWidth ||
          !(heightDelta < stageHeight * TOOLBAR)
        ) {
          lastWinWidth = window.innerWidth;
          recomputeGeometry(true);
          scheduleRender();
        }
      },
      { passive: true, signal },
    );

    /** @type {ResizeObserver | null} */
    let resizeObserver = null;
    let lastObservedWidth = Math.round(host.getBoundingClientRect().width);
    if (typeof ResizeObserver === "function") {
      resizeObserver = new ResizeObserver(() => {
        const nextWidth = Math.round(host.getBoundingClientRect().width);
        if (nextWidth > 0 && nextWidth !== lastObservedWidth) {
          lastObservedWidth = nextWidth;
          recomputeGeometry(true);
          scheduleRender();
        }
      });
      resizeObserver.observe(host);
    }

    // Re-read theme colors and invalidate cached tile bitmaps whenever Light/Dark theme changes.
    let lastThemeKey = `${document.documentElement.dataset.kpressResolvedTheme ?? ""}:${
      tokens.colors.bg
    }:${tokens.colors.text}`;
    const onThemeChange = () => {
      if (destroyed) {
        return;
      }
      const nextTokens = readTokens();
      const nextKey = `${document.documentElement.dataset.kpressResolvedTheme ?? ""}:${
        nextTokens.colors.bg
      }:${nextTokens.colors.text}`;
      tokens = nextTokens;
      if (nextKey !== lastThemeKey) {
        lastThemeKey = nextKey;
        cache.clear();
      }
      scheduleRender();
    };
    document.addEventListener("squares:themechange", onThemeChange, { signal });
    const darkMediaQuery =
      typeof window.matchMedia === "function"
        ? window.matchMedia("(prefers-color-scheme: dark)")
        : null;
    darkMediaQuery?.addEventListener("change", onThemeChange, { signal });
    /** @type {MutationObserver | null} */
    let themeObserver = null;
    if (typeof MutationObserver === "function") {
      themeObserver = new MutationObserver(onThemeChange);
      themeObserver.observe(document.documentElement, {
        attributes: true,
        attributeFilter: ["data-kpress-resolved-theme", "data-kpress-theme"],
      });
    }

    if (reducedQuery !== null) {
      reducedQuery.addEventListener(
        "change",
        () => {
          if (reducedQuery.matches && following) {
            hold();
          }
        },
        { signal: followAc.signal },
      );
    }

    // Wire optional tab controls if present.
    if (tabs !== null) {
      wireTabs(
        tabs,
        (tab) => {
          setView(tab.dataset.atlasTab === "grid" ? "grid" : "triangle");
        },
        signal,
      );
    }
    if (sizesEl !== null) {
      wireTabs(
        sizesEl,
        (tab) => {
          setSize(asSize(tab.dataset.atlasSizeTab));
        },
        signal,
      );
    }
    if (scalesEl !== null) {
      wireTabs(
        scalesEl,
        (tab) => {
          setScale(asScale(tab.dataset.atlasScaleTab));
        },
        signal,
      );
    }
    if (drawingsEl !== null) {
      wireTabs(
        drawingsEl,
        (tab) => {
          setDrawing(tab.dataset.atlasDrawingTab === "original" ? "original" : "regularized");
        },
        signal,
      );
      drawingsEl.hidden = false;
    }
    if (rangesEl !== null) {
      wireTabs(
        rangesEl,
        (tab) => {
          const target = Number.parseInt(tab.dataset.atlasRangeTab ?? "", 10);
          if (Number.isInteger(target) && target >= 1) {
            void setMaxN(target).catch(() => {});
          }
        },
        signal,
      );
      rangesEl.hidden = false;
    }

    // Boot: fetch `meta.json` if not provided, compute geometry, then load shards progressively:
    // Stage 1 fetches shard 0 (`1..324`) first and paints rows 1..18 immediately;
    // Stage 2 streams extended shards (`325..1024`) non-blockingly in the background.
    const ready = (async () => {
      if (meta === null) {
        const metaUrl = new URL("meta.json", new URL(bundleBase, document.baseURI)).href;
        const response = await fetchFn(metaUrl);
        if (!response.ok) {
          throw new Error(`failed to fetch pose bundle meta.json: ${response.status}`);
        }
        meta = /** @type {AtlasPoseBundleMeta} */ (await response.json());
      }
      currentMaxN = Math.max(1, Math.min(currentMaxN, meta.max_n));
      syncControlAttributes();
      recomputeGeometry(true);

      const firstShard = meta.shards[0];
      const hasPrimary = firstShard !== undefined && firstShard.first_n <= currentMaxN;
      const needsExtended = meta.shards.some(
        (shardMeta, idx) => idx > 0 && shardMeta.first_n <= currentMaxN,
      );
      if (hasPrimary) {
        await ensureShard(0);
        if (!destroyed) {
          renderFrame();
          block.dataset.atlasCanvasStage = needsExtended ? "primary" : "complete";
        }
      }
      if (needsExtended || !hasPrimary) {
        await ensureShardsForMaxN(currentMaxN);
        if (!destroyed) {
          renderFrame();
          block.dataset.atlasCanvasStage = "complete";
        }
      }
      if (!destroyed) {
        block.dataset.atlasCanvasReady = "true";
      }
    })();

    /** @type {AtlasCanvasController} */
    const controller = {
      ready,
      canvas,
      stage,
      setView,
      setSize,
      setScale,
      setDrawing,
      setMaxN,
      setPanX,
      hold,
      scrollToCase,
      renderNow: () => {
        renderFrame();
      },
      hitTestClient,
      screenRectForCase,
      state: () => ({
        view: currentView,
        size: currentSize,
        scale: currentScale,
        drawing: currentDrawing,
        maxN: currentMaxN,
        availableMaxN: meta?.max_n ?? currentMaxN,
        follow: following,
        focusedN,
        hoveredN,
        canvasWidth: canvas.width,
        canvasHeight: canvas.height,
        stageWidth,
        stageHeight,
        dpr: canvasDpr,
        loadedShards: [...shards.keys()].sort((a, b) => a - b),
        cache: cache.stats(),
        visibleCount,
        pendingCount,
        animating: activeFlip !== null,
        renders: renderCount,
        panX,
        followReading: following ? { ...followReading } : null,
      }),
      whenSettled: () => {
        if (activeFlip === null) {
          return Promise.resolve();
        }
        return new Promise((resolve) => {
          settleResolvers.push(resolve);
        });
      },
      destroy: () => {
        if (destroyed) {
          return;
        }
        destroyed = true;
        if (rafId !== 0) {
          cancelAnimationFrame(rafId);
          rafId = 0;
        }
        ac.abort();
        followAc.abort();
        resizeObserver?.disconnect();
        themeObserver?.disconnect();
        cache.clear();
        for (const pooled of canvasPool) {
          pooled.width = 0;
          pooled.height = 0;
        }
        canvasPool.length = 0;
        scratchCanvas.width = 0;
        scratchCanvas.height = 0;
        canvas.width = 0;
        canvas.height = 0;
        runway.remove();
        host.remove();
        if (cells !== null && prevCellsStyle !== null) {
          cells.style.display = prevCellsStyle.display;
          cells.style.overflow = prevCellsStyle.overflow;
          cells.style.position = prevCellsStyle.position;
          cells.style.direction = prevCellsStyle.direction;
        }
        for (const item of hiddenStatic) {
          item.el.style.display = item.prevDisplay;
        }
        delete block.dataset.atlasCanvasStage;
        delete block.dataset.atlasCanvasReady;
        delete block.atlasCanvas;
        flushSettled();
      },
    };

    block.atlasCanvas = controller;
    return controller;
  }

  globalThis.SiteAtlasCanvas = {
    SHARD_MAGIC,
    BUNDLE_VERSION,
    HEADER_BYTES,
    RECORD_BYTES,
    SIZE_SCALES,
    parsePoseShard,
    decodeSquare,
    synthesizeGridSquares,
    deriveGridStarts,
    computeLayout,
    tileRect,
    drawingRect,
    hitTest,
    visibleRange,
    quantizeLod,
    createTileCache,
    frameStrokeWidth,
    captionFontSize,
    drawCaseToCanvas,
    computeFollowPlan,
    computeFollowCamera,
    easeFlip,
    interpolateTiles,
    mount,
  };
})();
