/** Group-local ambient declarations for `packing/tests/probes/atlas_canvas_renderer/`. */

interface AtlasCanvasProbeController {
  ready: Promise<void>;
  canvas: HTMLCanvasElement;
  stage: HTMLElement;
  setView(view: "grid" | "triangle"): void;
  setSize(size: "small" | "medium" | "large" | "xlarge"): void;
  setScale(scale: "row" | "fixed" | "global"): void;
  setDrawing(drawing: "regularized" | "original"): void;
  setMaxN(nextMaxN: number): Promise<void>;
  setPanX(panX: number): void;
  hold(): void;
  scrollToCase(n: number): void;
  renderNow(): void;
  hitTestClient(clientX: number, clientY: number): number | null;
  screenRectForCase(n: number): {
    left: number;
    top: number;
    right: number;
    bottom: number;
    width: number;
    height: number;
  } | null;
  state(): {
    view: "grid" | "triangle";
    size: "small" | "medium" | "large" | "xlarge";
    scale: "row" | "fixed" | "global";
    drawing: "regularized" | "original";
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
  };
  whenSettled(): Promise<void>;
  destroy(): void;
}

interface AtlasCanvasGlobal {
  frameStrokeWidth(drawSize: number): number;
  captionFontSize(numberSize: number, tileWidth: number): number;
  mount(options: {
    block: HTMLElement;
    bundleUrl?: string | undefined;
    initialMaxN?: number | undefined;
    initialView?: "grid" | "triangle" | undefined;
    initialSize?: "small" | "medium" | "large" | "xlarge" | undefined;
    initialScale?: "row" | "fixed" | "global" | undefined;
    initialDrawing?: "regularized" | "original" | undefined;
    follow?: boolean | undefined;
    caseBaseUrl?: string | undefined;
    useCasePopover?: boolean | undefined;
    moveDurationMs?: number | undefined;
    onSelectCase?: ((n: number, href: string, opener: HTMLElement) => void) | undefined;
  }): AtlasCanvasProbeController;
}

interface HTMLElement {
  atlasCanvas?: AtlasCanvasProbeController;
}

interface Window {
  SiteAtlasCanvas?: AtlasCanvasGlobal;
  __atlasSelectedCases?: { n: number; href: string }[];
}
