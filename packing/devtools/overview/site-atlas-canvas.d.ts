/**
 * Type declarations for `atlas-canvas.js` (Phase 4 Canvas 2D Tiled/LOD Atlas Renderer).
 * Browser-program declaration file included by `tsconfig.overview.json`.
 */

type AtlasDrawingMode = "regularized" | "original";

type AtlasCacheMode = "reg" | "orig";

interface AtlasPoseQuantization {
  coord_max: number;
  angle_steps: number;
  header_bytes: number;
  record_bytes: number;
  axis_aligned_flag: number;
}

interface AtlasPoseShardMeta {
  id: string;
  first_n: number;
  last_n: number;
  file: string;
  bytes: number;
  squares: number;
}

interface AtlasPoseCaseMeta {
  n: number;
  k: number;
  side: number;
  grid: boolean;
  shard?: number | undefined;
  offset?: number | undefined;
  has_original: boolean;
  orig_side?: number | undefined;
  orig_grid?: boolean | undefined;
  orig_shard?: number | undefined;
  orig_offset?: number | undefined;
  credit: string;
  orig_credit?: string | undefined;
  provisional?: boolean | undefined;
}

interface AtlasPoseBundleMeta {
  version: number;
  first_n: number;
  max_n: number;
  palette: readonly string[];
  grid_fill: string;
  grid_shades: readonly string[];
  grid_rule: string;
  quantization: AtlasPoseQuantization;
  shards: readonly AtlasPoseShardMeta[];
  cases: readonly AtlasPoseCaseMeta[];
}

interface AtlasParsedPoseShard {
  version: number;
  recordBytes: number;
  squareCount: number;
  flags: number;
  data: DataView;
}

interface AtlasDecodedSquare {
  cx: number;
  cy: number;
  canvasY: number;
  theta: number;
  axisAligned: boolean;
  colorIdx: number;
  color: string;
  flags: number;
}

interface AtlasGridSquare {
  cx: number;
  cy: number;
  canvasY: number;
  theta: number;
  axisAligned: boolean;
  color: string;
}

interface AtlasLayoutOptions {
  maxN: number;
  view: AtlasView;
  size: AtlasSize;
  scale?: AtlasScale | undefined;
  viewportWidth: number;
  cellMin?: number | undefined;
  gap?: number | undefined;
  rowGap?: number | undefined;
  cellPadding?: number | undefined;
  labelHeight?: number | undefined;
  rootPx?: number | undefined;
  followNumberPx?: number | undefined;
  sizeScales?: Readonly<Record<AtlasSize, number>> | undefined;
  gridStarts?: AtlasGridStarts | undefined;
  cases?: readonly AtlasPoseCaseMeta[] | undefined;
  largestSide?: number | undefined;
}

interface AtlasLayout {
  maxN: number;
  maxRow: number;
  widest: number;
  view: AtlasView;
  size: AtlasSize;
  scale: AtlasScale;
  viewportWidth: number;
  perLine: number;
  cols: number;
  numRows: number;
  tileWidth: number;
  tileHeight: number;
  drawingSlot: number;
  cellPadding: number;
  numberSize: number;
  labelHeight: number;
  colGap: number;
  rowGap: number;
  gridSeparator: number;
  hasAnySeparator: boolean;
  canvasLeft: number;
  canvasRight: number;
  canvasWidth: number;
  contentWidth: number;
  totalHeight: number;
  gridStarts: Readonly<Record<number, number>>;
  largestSide: number;
}

interface AtlasRect {
  x: number;
  y: number;
  width: number;
  height: number;
}

interface AtlasDrawingBox {
  x: number;
  y: number;
  size: number;
  slotX: number;
  slotY: number;
  slotSize: number;
  ratio: number;
  showReferenceFrame: boolean;
}

interface AtlasCamera2D {
  translateX: number;
  translateY: number;
  zoom: number;
}

interface AtlasInterpolatedTile {
  n: number;
  x: number;
  y: number;
  width: number;
  height: number;
  opacity: number;
  ratio: number;
  showReferenceFrame: boolean;
  scaleMode: AtlasScale;
  cellPadding: number;
  numberSize: number;
}

interface AtlasTileCacheEntry<TSurface = unknown> {
  key: string;
  n: number;
  mode: AtlasCacheMode;
  lod: number;
  bytes: number;
  surface: TSurface;
}

interface AtlasTileCacheStats {
  entries: number;
  bytes: number;
  maxBytes: number;
  hits: number;
  misses: number;
  evictions: number;
}

interface AtlasTileCache<TSurface = unknown> {
  get(n: number, mode: AtlasCacheMode, lod: number): AtlasTileCacheEntry<TSurface> | undefined;
  getBest(
    n: number,
    mode: AtlasCacheMode,
    targetLod: number,
  ): AtlasTileCacheEntry<TSurface> | undefined;
  set(
    n: number,
    mode: AtlasCacheMode,
    lod: number,
    surface: TSurface,
  ): AtlasTileCacheEntry<TSurface>;
  delete(n: number, mode: AtlasCacheMode, lod: number): boolean;
  clear(): void;
  stats(): AtlasTileCacheStats;
}

interface AtlasTileCacheOptions<TSurface = unknown> {
  maxBytes?: number | undefined;
  onEvict?: ((entry: AtlasTileCacheEntry<TSurface>) => void) | undefined;
}

interface AtlasFollowPlanOptions {
  layout: AtlasLayout;
  stageWidth: number;
  stageHeight: number;
  offset?: number | undefined;
  blockTopDoc?: number | undefined;
  tiles: Readonly<Record<AtlasSize, number>>;
  across?: number | undefined;
  followNumberPx?: number | undefined;
  legibleNumberPx?: number | undefined;
}

interface AtlasFollowPlan {
  tops: readonly number[];
  spans: readonly number[];
  right: number;
  baseRight: number;
  canvas: number;
  height: number;
  offset: number;
  stageWidth: number;
  stageHeight: number;
  focus: number;
  tiles: Readonly<Record<AtlasSize, number>>;
  least: number;
  across: number;
  zoomFrom: number;
  zoomLength: number;
  settled: number;
  launchFrom: number;
  ys: readonly number[];
  us: readonly number[];
  end: number;
  stop: number;
  runway: number;
}

interface AtlasFollowCameraResult {
  camera: AtlasCamera2D;
  reading: Omit<AtlasFollowReading, "lays">;
  shownSize: AtlasSize;
  needsEaseFrame: boolean;
}

interface AtlasDrawCaseOptions {
  background?: string | undefined;
  strokeColor?: string | undefined;
  containerStrokeColor?: string | undefined;
  drawContainerOutline?: boolean | undefined;
  scratchCanvas?: HTMLCanvasElement | undefined;
  supersample?: boolean | undefined;
}

interface AtlasCanvasMountOptions {
  block: HTMLElement;
  cells?: HTMLElement | null | undefined;
  tabs?: HTMLElement | null | undefined;
  sizes?: HTMLElement | null | undefined;
  scales?: HTMLElement | null | undefined;
  drawings?: HTMLElement | null | undefined;
  ranges?: HTMLElement | null | undefined;
  bundleUrl?: string | undefined;
  meta?: AtlasPoseBundleMeta | undefined;
  initialMaxN?: number | undefined;
  initialView?: AtlasView | undefined;
  initialSize?: AtlasSize | undefined;
  initialScale?: AtlasScale | undefined;
  initialDrawing?: AtlasDrawingMode | undefined;
  follow?: boolean | undefined;
  scoped?: boolean | undefined;
  caseBaseUrl?: string | undefined;
  caseHref?: ((n: number) => string) | undefined;
  onSelectCase?: ((n: number, href: string, opener: HTMLElement) => void) | undefined;
  useCasePopover?: boolean | undefined;
  maxCacheBytes?: number | undefined;
  frameBudgetMs?: number | undefined;
  moveDurationMs?: number | undefined;
  reducedMotion?: boolean | undefined;
  fetchImpl?: typeof fetch | undefined;
}

interface AtlasCanvasState {
  view: AtlasView;
  size: AtlasSize;
  scale: AtlasScale;
  drawing: AtlasDrawingMode;
  maxN: number;
  availableMaxN: number;
  follow: boolean;
  focusedN: number;
  hoveredN: number | null;
  canvasWidth: number;
  canvasHeight: number;
  stageWidth: number;
  stageHeight: number;
  dpr: number;
  loadedShards: number[];
  cache: AtlasTileCacheStats;
  visibleCount: number;
  pendingCount: number;
  animating: boolean;
  renders: number;
  panX: number;
  followReading: AtlasFollowReading | null;
}

interface AtlasCanvasClientRect {
  left: number;
  top: number;
  right: number;
  bottom: number;
  width: number;
  height: number;
}

interface AtlasCanvasController {
  ready: Promise<void>;
  canvas: HTMLCanvasElement;
  stage: HTMLElement;
  setView(view: AtlasView): void;
  setSize(size: AtlasSize): void;
  setScale(scale: AtlasScale): void;
  setDrawing(drawing: AtlasDrawingMode): void;
  setMaxN(nextMaxN: number): Promise<void>;
  setPanX(panX: number): void;
  hold(): void;
  scrollToCase(n: number): void;
  renderNow(): void;
  hitTestClient(clientX: number, clientY: number): number | null;
  screenRectForCase(n: number): AtlasCanvasClientRect | null;
  state(): AtlasCanvasState;
  whenSettled(): Promise<void>;
  destroy(): void;
}

interface SiteAtlasCanvasApi {
  SHARD_MAGIC: string;
  BUNDLE_VERSION: number;
  HEADER_BYTES: number;
  RECORD_BYTES: number;
  SIZE_SCALES: Readonly<Record<AtlasSize, number>>;
  parsePoseShard(buffer: ArrayBuffer | ArrayBufferView): AtlasParsedPoseShard;
  decodeSquare(
    shard: AtlasParsedPoseShard,
    index: number,
    side: number,
    palette: readonly string[],
  ): AtlasDecodedSquare;
  synthesizeGridSquares(
    n: number,
    gridShades?: readonly string[] | undefined,
    gridFill?: string | undefined,
  ): AtlasGridSquare[];
  deriveGridStarts(
    cases: readonly AtlasPoseCaseMeta[],
    maxN?: number | undefined,
  ): Record<number, number>;
  computeLayout(options: AtlasLayoutOptions): AtlasLayout;
  tileRect(layout: AtlasLayout, n: number): AtlasRect;
  drawingRect(
    tile: AtlasRect,
    cellPadding: number,
    n: number,
    side: number,
    scale: AtlasScale,
    largestSide: number,
  ): AtlasDrawingBox;
  hitTest(layout: AtlasLayout, worldX: number, worldY: number): number | null;
  visibleRange(layout: AtlasLayout, viewRect: AtlasRect, margin?: number | undefined): number[];
  quantizeLod(devicePx: number): number;
  createTileCache<TSurface = unknown>(
    options?: AtlasTileCacheOptions<TSurface> | undefined,
  ): AtlasTileCache<TSurface>;
  frameStrokeWidth(drawSize: number): number;
  captionFontSize(numberSize: number, tileWidth: number): number;
  drawCaseToCanvas(
    canvas: HTMLCanvasElement,
    caseMeta: AtlasPoseCaseMeta,
    mode: AtlasCacheMode,
    lod: number,
    meta: AtlasPoseBundleMeta,
    shard: AtlasParsedPoseShard | null,
    options?: AtlasDrawCaseOptions | undefined,
  ): boolean;
  computeFollowPlan(options: AtlasFollowPlanOptions): AtlasFollowPlan;
  computeFollowCamera(
    plan: AtlasFollowPlan,
    scrolled: number,
    prevScrolled: number,
    prevNudge: number,
    windowScrollY: number,
  ): AtlasFollowCameraResult;
  easeFlip(t: number): number;
  interpolateTiles(
    fromLayout: AtlasLayout,
    fromCamera: AtlasCamera2D,
    toLayout: AtlasLayout,
    toCamera: AtlasCamera2D,
    progress: number,
    viewportWidth: number,
    viewportHeight: number,
    caseSides: ReadonlyMap<number, number>,
    margin?: number | undefined,
  ): AtlasInterpolatedTile[];
  mount(options: AtlasCanvasMountOptions): AtlasCanvasController;
}

declare var SiteAtlasCanvas: SiteAtlasCanvasApi;

interface HTMLElement {
  atlasCanvas?: AtlasCanvasController;
}
