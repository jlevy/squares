import type {
  PaintedSceneFrame,
  ResolvedStageRenderMode,
  SceneFrame,
  SceneMark,
  SceneOverlay,
  SceneSquare,
  StageRenderMode,
} from "./scene-types.js";

/** Default square-count threshold above which `"auto"` switches live drawing from SVG to Canvas. */
export const AUTO_CANVAS_SQUARE_THRESHOLD = 324;

const DEG_TO_RAD = Math.PI / 180;
const DEFAULT_SQUARE_STROKE = "#000000";
const DEFAULT_SQUARE_STROKE_WIDTH = 1.5;
const DEFAULT_FRAME_STROKE_WIDTH = 4;
const DEFAULT_MARK_STROKE = "#cc3344";
const DEFAULT_GHOST_STROKE = "#5c6673";
const DEFAULT_CORRESPONDENCE_STROKE = "#ffffff";
const DEFAULT_RELATION_UNMET_STROKE = "#17202a";

/** The small browser adapter also makes attribute behavior testable without a DOM emulator. */
export interface AttributeTarget {
  setAttribute(name: string, value: string): void;
}

export interface StageTargets {
  svg: AttributeTarget;
  containerRect: AttributeTarget;
  squares: ReadonlyMap<number, { node: AttributeTarget; shape: AttributeTarget }>;
  mark: AttributeTarget;
  markShape: AttributeTarget;
  links: AttributeTarget;
  ghost: AttributeTarget;
}

function finite(value: number, name: string): void {
  if (!Number.isFinite(value)) {
    throw new RangeError(`${name} must be finite`);
  }
}

function fraction(value: number, name: string): void {
  finite(value, name);
  if (value < 0 || value > 1) {
    throw new RangeError(`${name} must be between zero and one`);
  }
}

function positive(value: number, name: string): void {
  finite(value, name);
  if (value <= 0) {
    throw new RangeError(`${name} must be positive`);
  }
}

function colour(value: string): void {
  if (!/^#[0-9a-f]{6}$/i.test(value)) {
    throw new TypeError("a painted square must have an opaque six-digit hex colour");
  }
}

function checkPose(square: SceneSquare | SceneMark): void {
  finite(square.x, "square x");
  finite(square.y, "square y");
  finite(square.angleDegrees, "square angle in degrees");
  positive(square.scale, "square scale");
  fraction(square.opacity, "square opacity");
}

/** Check the entire frame before mutating any DOM node or producing SVG. */
export function validatePaintedScene(frame: PaintedSceneFrame): void {
  const { scene, fills } = frame;
  positive(scene.containerSide, "container side");
  positive(scene.viewBox.size, "view size");
  finite(scene.viewBox.x, "view x");
  finite(scene.viewBox.y, "view y");
  if (!Number.isSafeInteger(scene.n) || scene.n < 1) {
    throw new RangeError("scene n must be a positive integer");
  }
  if (scene.squares.length !== fills.length) {
    throw new RangeError("paint colours must cover every scene square");
  }
  const identities = new Set<number>();
  for (const [index, square] of scene.squares.entries()) {
    if (square.index !== index || !Number.isSafeInteger(square.identity) || square.identity < 1) {
      throw new RangeError("scene squares must have ordered indices and positive identities");
    }
    if (identities.has(square.identity)) {
      throw new RangeError("scene square identities must be unique");
    }
    identities.add(square.identity);
    checkPose(square);
  }
  for (const fill of fills) {
    colour(fill);
  }
  const presentation = scene.presentation;
  fraction(presentation.drain, "drain");
  fraction(presentation.newTint, "new tint");
  fraction(presentation.resting, "resting");
  fraction(presentation.linksOpacity, "links opacity");
  fraction(presentation.ghostOpacity, "ghost opacity");
  if (presentation.mark !== null) {
    checkPose(presentation.mark);
    positive(presentation.mark.strokeWidth, "mark stroke width");
  }
}

export function squareTransform(square: SceneSquare | SceneMark): string {
  const growth = square.scale === 1 ? "" : ` scale(${square.scale})`;
  return `translate(${square.x} ${square.y}) rotate(${square.angleDegrees})${growth}`;
}

function viewBox(scene: SceneFrame): string {
  const view = scene.viewBox;
  return `${view.x} ${view.y} ${view.size} ${view.size}`;
}

/** Painting has no geometry, simulation, timeline, API, or controller dependency. */
export function renderStage(targets: StageTargets, frame: PaintedSceneFrame): void {
  validatePaintedScene(frame);
  const prepared = frame.scene.squares.map((square, index) => {
    const target = targets.squares.get(square.identity);
    const fill = frame.fills[index];
    if (target === undefined || fill === undefined) {
      throw new RangeError(`stage has no target or colour for identity ${square.identity}`);
    }
    return { square, target, fill };
  });
  targets.svg.setAttribute("viewBox", viewBox(frame.scene));
  targets.containerRect.setAttribute("width", String(frame.scene.containerSide));
  targets.containerRect.setAttribute("height", String(frame.scene.containerSide));
  const visible = new Set(prepared.map(({ square }) => square.identity));
  for (const [identity, target] of targets.squares) {
    target.node.setAttribute("display", visible.has(identity) ? "inline" : "none");
  }
  for (const { square, target, fill } of prepared) {
    target.node.setAttribute("transform", squareTransform(square));
    target.node.setAttribute("opacity", String(square.opacity));
    target.shape.setAttribute("fill", fill);
  }
  const presentation = frame.scene.presentation;
  if (presentation.mark === null) {
    targets.mark.setAttribute("opacity", "0");
  } else {
    targets.mark.setAttribute("opacity", String(presentation.mark.opacity));
    targets.mark.setAttribute("transform", squareTransform(presentation.mark));
    targets.markShape.setAttribute("stroke-width", String(presentation.mark.strokeWidth));
  }
  targets.links.setAttribute("opacity", String(presentation.linksOpacity));
  targets.ghost.setAttribute("opacity", String(presentation.ghostOpacity));
}

/**
 * The container border a portable illustration draws, in the frames' grey.
 *
 * The one place the stage's `--scene-frame` is written outside the stylesheet, because an
 * exported SVG carries no stylesheet to read it from. The width stays in scene units: the
 * stage's frames share `--scene-frame-width` in stage pixels, which an illustration rendered at
 * whatever size its viewer gives it has no equivalent of.
 */
const EXPORT_FRAME = "#7d8590";

/** A portable illustration uses the same view and square transforms as the live stage. */
export function sceneSvg(frame: PaintedSceneFrame): string {
  validatePaintedScene(frame);
  const rectangles = frame.scene.squares.map(
    (square, index) =>
      `<g data-identity="${square.identity}" transform="${squareTransform(square)}" opacity="${square.opacity}"><rect x="-.5" y="-.5" width="1" height="1" fill="${frame.fills[index]}"/></g>`,
  );
  const mark = frame.scene.presentation.mark;
  const outline =
    mark === null
      ? ""
      : `<g transform="${squareTransform(mark)}" opacity="${mark.opacity}"><rect x="-.5" y="-.5" width="1" height="1" fill="none" stroke="#cc3344" stroke-width="${mark.strokeWidth}"/></g>`;
  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="${viewBox(frame.scene)}" role="img" aria-label="Packing illustration for n = ${frame.scene.n}"><g transform="scale(1 -1)"><rect width="${frame.scene.containerSide}" height="${frame.scene.containerSide}" fill="none" stroke="${EXPORT_FRAME}" stroke-width=".01"/>${rectangles.join("")}${outline}</g></svg>`;
}

/** Minimal Canvas 2D context surface used by `CanvasStageRenderer`, testable without a browser. */
export interface Canvas2DContextLike {
  fillStyle: string | CanvasGradient | CanvasPattern;
  strokeStyle: string | CanvasGradient | CanvasPattern;
  lineWidth: number;
  lineJoin: CanvasLineJoin;
  lineCap: CanvasLineCap;
  globalAlpha: number;
  save(): void;
  restore(): void;
  setTransform(a: number, b: number, c: number, d: number, e: number, f: number): void;
  clearRect(x: number, y: number, w: number, h: number): void;
  translate(x: number, y: number): void;
  rotate(angle: number): void;
  scale(x: number, y: number): void;
  fillRect(x: number, y: number, w: number, h: number): void;
  strokeRect(x: number, y: number, w: number, h: number): void;
  beginPath(): void;
  moveTo(x: number, y: number): void;
  lineTo(x: number, y: number): void;
  stroke(): void;
  setLineDash(segments: number[]): void;
}

/** Minimal `<canvas>` adapter satisfied by `HTMLCanvasElement` and Node test doubles. */
export interface CanvasSurfaceLike {
  width: number;
  height: number;
  readonly clientWidth?: number;
  readonly clientHeight?: number;
  getContext(contextId: "2d"): Canvas2DContextLike | null;
}

export interface CanvasStageOptions {
  cssWidth?: number;
  cssHeight?: number;
  devicePixelRatio?: number;
  squareStroke?: string;
  squareStrokeWidth?: number;
  frameStroke?: string;
  frameStrokeWidth?: number;
  markStroke?: string;
  ghostStroke?: string;
}

export interface CanvasRenderReceipt {
  mode: "canvas";
  squareCount: number;
  drawnSquares: number;
  drawnLines: number;
  pixelWidth: number;
  pixelHeight: number;
  devicePixelRatio: number;
  worldScale: number;
}

/** Resolve `"svg" | "canvas" | "auto"` into the concrete live renderer for `squareCount`. */
export function resolveStageRenderMode(
  mode: StageRenderMode,
  squareCount: number,
  threshold = AUTO_CANVAS_SQUARE_THRESHOLD,
): ResolvedStageRenderMode {
  if (mode === "svg" || mode === "canvas") {
    return mode;
  }
  if (!Number.isSafeInteger(threshold) || threshold < 0) {
    throw new RangeError("auto canvas threshold must be a nonnegative safe integer");
  }
  return squareCount > threshold ? "canvas" : "svg";
}

function readDevicePixelRatio(override: number | undefined): number {
  if (override !== undefined) {
    positive(override, "devicePixelRatio");
    return override;
  }
  const globalDpr = (globalThis as { devicePixelRatio?: unknown }).devicePixelRatio;
  if (typeof globalDpr === "number" && Number.isFinite(globalDpr) && globalDpr > 0) {
    return globalDpr;
  }
  return 1;
}

function readCssDimension(
  override: number | undefined,
  clientSize: number | undefined,
  backingSize: number,
  fallback: number,
  name: string,
): number {
  const chosen =
    override ??
    (clientSize !== undefined && clientSize > 0
      ? clientSize
      : backingSize > 0
        ? backingSize
        : fallback);
  positive(chosen, name);
  return chosen;
}

/**
 * High-performance Canvas 2D renderer for `PaintedSceneFrame`.
 *
 * Uses the exact same world coordinates (`scale(1 -1)` reflected y axis), `viewBox` framing
 * (`preserveAspectRatio="xMidYMid meet"`), and non-scaling CSS-pixel strokes as the SVG stage,
 * with DPR-aware crisp backing resolution and zero DOM node churn at n = 1024.
 */
export class CanvasStageRenderer {
  readonly surface: CanvasSurfaceLike;
  readonly context: Canvas2DContextLike;
  private readonly options: CanvasStageOptions;

  constructor(surface: CanvasSurfaceLike, options: CanvasStageOptions = {}) {
    const context = surface.getContext("2d");
    if (context === null) {
      throw new Error("CanvasStageRenderer requires a 2D rendering context");
    }
    this.surface = surface;
    this.context = context;
    this.options = { ...options };
  }

  render(frame: PaintedSceneFrame, overlay: SceneOverlay = {}): CanvasRenderReceipt {
    validatePaintedScene(frame);
    const { scene, fills } = frame;
    const dpr = readDevicePixelRatio(this.options.devicePixelRatio);
    const cssWidth = readCssDimension(
      this.options.cssWidth,
      this.surface.clientWidth,
      this.surface.width,
      1056,
      "canvas css width",
    );
    const cssHeight = readCssDimension(
      this.options.cssHeight,
      this.surface.clientHeight,
      this.surface.height,
      1056,
      "canvas css height",
    );
    const pixelWidth = Math.max(1, Math.round(cssWidth * dpr));
    const pixelHeight = Math.max(1, Math.round(cssHeight * dpr));
    if (this.surface.width !== pixelWidth) {
      this.surface.width = pixelWidth;
    }
    if (this.surface.height !== pixelHeight) {
      this.surface.height = pixelHeight;
    }

    const view = scene.viewBox;
    const worldScale = Math.min(cssWidth, cssHeight) / view.size;
    const offsetX = (cssWidth - view.size * worldScale) / 2;
    const offsetY = (cssHeight - view.size * worldScale) / 2;
    const scalePx = dpr * worldScale;
    const translateX = dpr * (offsetX - view.x * worldScale);
    const translateY = dpr * (offsetY - view.y * worldScale);

    const ctx = this.context;
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.globalAlpha = 1;
    ctx.clearRect(0, 0, pixelWidth, pixelHeight);
    ctx.setTransform(scalePx, 0, 0, -scalePx, translateX, translateY);

    // 1. Container & bound frames (under the squares, matching SVG layer order).
    const frameStroke = this.options.frameStroke ?? EXPORT_FRAME;
    const frameStrokeWidth = this.options.frameStrokeWidth ?? DEFAULT_FRAME_STROKE_WIDTH;
    if (overlay.boundTrace !== undefined && overlay.boundTrace !== null) {
      const trace = overlay.boundTrace;
      if (trace.opacity > 0 && trace.side > 0) {
        ctx.save();
        ctx.globalAlpha = trace.opacity;
        ctx.strokeStyle = trace.stroke;
        ctx.lineWidth = trace.strokeWidth / worldScale;
        ctx.strokeRect(0, 0, trace.side, trace.side);
        ctx.restore();
      }
    }
    if (overlay.boundBox !== undefined && overlay.boundBox !== null) {
      const box = overlay.boundBox;
      if (box.opacity > 0 && box.side > 0) {
        ctx.save();
        ctx.globalAlpha = box.opacity;
        ctx.strokeStyle = box.stroke;
        ctx.lineWidth = box.strokeWidth / worldScale;
        ctx.strokeRect(0, 0, box.side, box.side);
        ctx.restore();
      }
    } else if (overlay.containerStroke !== null) {
      const stroke = overlay.containerStroke ?? frameStroke;
      const strokeWidth = overlay.containerStrokeWidth ?? frameStrokeWidth;
      if (strokeWidth > 0) {
        ctx.save();
        ctx.globalAlpha = 1;
        ctx.strokeStyle = stroke;
        ctx.lineWidth = strokeWidth / worldScale;
        ctx.strokeRect(0, 0, scene.containerSide, scene.containerSide);
        ctx.restore();
      }
    }

    // 2. Squares in scene order (identity/birth order).
    const squareStroke = this.options.squareStroke ?? DEFAULT_SQUARE_STROKE;
    const squareStrokeWidth = this.options.squareStrokeWidth ?? DEFAULT_SQUARE_STROKE_WIDTH;
    let drawnSquares = 0;
    for (let index = 0; index < scene.squares.length; index++) {
      const square = scene.squares[index];
      const fill = fills[index];
      if (square === undefined || fill === undefined || square.opacity <= 0) {
        continue;
      }
      ctx.save();
      ctx.globalAlpha = square.opacity;
      ctx.translate(square.x, square.y);
      if (square.angleDegrees !== 0) {
        ctx.rotate(square.angleDegrees * DEG_TO_RAD);
      }
      if (square.scale !== 1) {
        ctx.scale(square.scale, square.scale);
      }
      ctx.fillStyle = fill;
      ctx.fillRect(-0.5, -0.5, 1, 1);
      if (squareStrokeWidth > 0) {
        ctx.strokeStyle = squareStroke;
        ctx.lineWidth = squareStrokeWidth / (worldScale * square.scale);
        ctx.lineJoin = "round";
        ctx.strokeRect(-0.5, -0.5, 1, 1);
      }
      ctx.restore();
      drawnSquares += 1;
    }

    // 3. Correspondence and contact/relation overlays.
    const presentation = scene.presentation;
    let drawnLines = 0;
    if (overlay.lines !== undefined && overlay.lines.length > 0) {
      for (const line of overlay.lines) {
        if (line.kind === "correspondence" && presentation.linksOpacity <= 0) {
          continue;
        }
        ctx.save();
        ctx.lineCap = "round";
        if (line.kind === "correspondence") {
          ctx.globalAlpha = presentation.linksOpacity * 0.85;
          ctx.strokeStyle = DEFAULT_CORRESPONDENCE_STROKE;
          ctx.lineWidth = 2 / worldScale;
          ctx.setLineDash([]);
        } else if (line.kind === "relation") {
          ctx.globalAlpha = 0.9;
          ctx.strokeStyle = DEFAULT_CORRESPONDENCE_STROKE;
          ctx.lineWidth = 2.5 / worldScale;
          ctx.setLineDash([5 / worldScale, 4 / worldScale]);
        } else if (line.kind === "relation-met") {
          ctx.globalAlpha = 1;
          ctx.strokeStyle = DEFAULT_CORRESPONDENCE_STROKE;
          ctx.lineWidth = 4.5 / worldScale;
          ctx.setLineDash([]);
        } else {
          ctx.globalAlpha = 0.62;
          ctx.strokeStyle = DEFAULT_RELATION_UNMET_STROKE;
          ctx.lineWidth = 3 / worldScale;
          ctx.setLineDash([7 / worldScale, 6 / worldScale]);
        }
        ctx.beginPath();
        ctx.moveTo(line.x1, line.y1);
        ctx.lineTo(line.x2, line.y2);
        ctx.stroke();
        ctx.restore();
        drawnLines += 1;
      }
    }

    // 4. Ghost outline.
    if (
      overlay.ghost !== undefined &&
      overlay.ghost !== null &&
      presentation.ghostOpacity > 0 &&
      overlay.ghost.opacity > 0
    ) {
      const ghost = overlay.ghost;
      ctx.save();
      ctx.globalAlpha = presentation.ghostOpacity * ghost.opacity * 0.7;
      ctx.translate(ghost.x, ghost.y);
      if (ghost.angleDegrees !== 0) {
        ctx.rotate(ghost.angleDegrees * DEG_TO_RAD);
      }
      ctx.strokeStyle = this.options.ghostStroke ?? DEFAULT_GHOST_STROKE;
      ctx.lineWidth = 1.5 / worldScale;
      ctx.setLineDash([6 / worldScale, 5 / worldScale]);
      ctx.strokeRect(-0.5, -0.5, 1, 1);
      ctx.restore();
    }

    // 5. Highlight mark outline.
    const mark = presentation.mark;
    if (mark !== null && mark.opacity > 0) {
      ctx.save();
      ctx.globalAlpha = mark.opacity;
      ctx.translate(mark.x, mark.y);
      if (mark.angleDegrees !== 0) {
        ctx.rotate(mark.angleDegrees * DEG_TO_RAD);
      }
      if (mark.scale !== 1) {
        ctx.scale(mark.scale, mark.scale);
      }
      ctx.strokeStyle = this.options.markStroke ?? DEFAULT_MARK_STROKE;
      ctx.lineWidth = mark.strokeWidth / (worldScale * mark.scale);
      ctx.lineJoin = "round";
      ctx.strokeRect(-0.5, -0.5, 1, 1);
      ctx.restore();
    }

    return {
      mode: "canvas",
      squareCount: scene.squares.length,
      drawnSquares,
      drawnLines,
      pixelWidth,
      pixelHeight,
      devicePixelRatio: dpr,
      worldScale,
    };
  }

  /** Export the exact same `PaintedSceneFrame` as lossless portable SVG. */
  svg(frame: PaintedSceneFrame): string {
    return sceneSvg(frame);
  }
}

export interface StageRendererOptions {
  svgTargets?: StageTargets;
  canvas?: CanvasStageRenderer | CanvasSurfaceLike;
  canvasOptions?: CanvasStageOptions;
  renderMode?: StageRenderMode;
  autoThreshold?: number;
  onModeChange?: (mode: ResolvedStageRenderMode) => void;
}

/**
 * Dual-backend stage renderer behind `PaintedSceneFrame`.
 *
 * Keeps SVG rendering intact for n <= 324 (default `"auto"` threshold) and lossless SVG export,
 * while switching transparently to Canvas 2D above 324 squares (or when `"canvas"` is requested).
 */
export class StageRenderer {
  private mode: StageRenderMode;
  private readonly autoThreshold: number;
  private readonly svgTargets: StageTargets | null;
  private readonly canvasRenderer: CanvasStageRenderer | null;
  private readonly onModeChange: ((mode: ResolvedStageRenderMode) => void) | null;
  private lastMode: ResolvedStageRenderMode = "svg";
  private lastReceipt: CanvasRenderReceipt | null = null;

  constructor(options: StageRendererOptions) {
    this.mode = options.renderMode ?? "auto";
    this.autoThreshold = options.autoThreshold ?? AUTO_CANVAS_SQUARE_THRESHOLD;
    this.svgTargets = options.svgTargets ?? null;
    this.canvasRenderer =
      options.canvas === undefined
        ? null
        : options.canvas instanceof CanvasStageRenderer
          ? options.canvas
          : new CanvasStageRenderer(options.canvas, options.canvasOptions);
    this.onModeChange = options.onModeChange ?? null;
  }

  renderMode(): StageRenderMode {
    return this.mode;
  }

  setRenderMode(mode: StageRenderMode): StageRenderMode {
    if (mode !== "svg" && mode !== "canvas" && mode !== "auto") {
      throw new RangeError(`unsupported stage render mode: ${String(mode)}`);
    }
    this.mode = mode;
    return this.mode;
  }

  activeMode(): ResolvedStageRenderMode {
    return this.lastMode;
  }

  lastCanvasReceipt(): CanvasRenderReceipt | null {
    return this.lastReceipt;
  }

  render(frame: PaintedSceneFrame, overlay?: SceneOverlay): ResolvedStageRenderMode {
    validatePaintedScene(frame);
    let target = resolveStageRenderMode(this.mode, frame.scene.squares.length, this.autoThreshold);
    if (target === "canvas" && this.canvasRenderer === null) {
      if (this.mode === "canvas") {
        throw new Error("canvas render mode requires a canvas surface");
      }
      target = "svg";
    }
    if (target === "canvas" && this.canvasRenderer !== null) {
      this.lastReceipt = this.canvasRenderer.render(frame, overlay);
    } else {
      if (this.svgTargets === null) {
        throw new Error("svg render mode requires SVG stage targets");
      }
      renderStage(this.svgTargets, frame);
      this.lastReceipt = null;
    }
    if (target !== this.lastMode) {
      this.lastMode = target;
      this.onModeChange?.(target);
    }
    return target;
  }

  /** Always produce lossless vector SVG regardless of the active live render mode. */
  exportSvg(frame: PaintedSceneFrame): string {
    return sceneSvg(frame);
  }
}
