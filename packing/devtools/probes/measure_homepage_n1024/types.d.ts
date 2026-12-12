/** Group-local ambient declarations for `packing/devtools/probes/measure_homepage_n1024/`. */

interface HomepageBenchState {
  longTasks: { startTime: number; duration: number }[];
  cls: number;
  clsEntries: number;
  fcpMs: number | null;
  fpMs: number | null;
  lcpMs: number | null;
  lcpElement: string | null;
  firstCanvasPaintMs: number | null;
  primaryStageMs: number | null;
  readyMs: number | null;
}

interface HomepageAtlasCanvasState {
  view: "grid" | "triangle";
  size: "small" | "medium" | "large" | "xlarge";
  scale: "row" | "fixed" | "global";
  drawing: "regularized" | "original";
  maxN: number;
  availableMaxN: number;
  follow: boolean;
  canvasWidth: number;
  canvasHeight: number;
  stageWidth: number;
  stageHeight: number;
  dpr: number;
  loadedShards: number[];
  cache: {
    entries: number;
    bytes: number;
    maxBytes: number;
    hits: number;
    misses: number;
    evictions: number;
  };
  visibleCount: number;
  pendingCount: number;
  animating: boolean;
  renders: number;
  panX: number;
  followReading: {
    scrolled: number;
    point: number;
    line: number;
    zoom: number;
    pan: number;
    nudge: number;
    end: number;
    lays: number;
  } | null;
}

interface HomepageAtlasCanvasController {
  ready: Promise<void>;
  canvas: HTMLCanvasElement;
  stage: HTMLElement;
  hold(): void;
  scrollToCase(n: number): void;
  renderNow(): void;
  screenRectForCase(n: number): {
    left: number;
    top: number;
    right: number;
    bottom: number;
    width: number;
    height: number;
  } | null;
  state(): HomepageAtlasCanvasState;
  whenSettled(): Promise<void>;
}

interface HTMLElement {
  atlasCanvas?: HomepageAtlasCanvasController;
}

interface PerformanceMemoryInfo {
  usedJSHeapSize: number;
  totalJSHeapSize: number;
  jsHeapSizeLimit: number;
}

interface Performance {
  memory?: PerformanceMemoryInfo;
}

interface Window {
  __homepageBench?: HomepageBenchState;
}
