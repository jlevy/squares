/** A renderer receives geometry and presentation decisions, never a solver or controller. */
export interface SceneSquare {
  index: number;
  identity: number;
  x: number;
  y: number;
  angleDegrees: number;
  opacity: number;
  scale: number;
}

export interface SceneMark {
  x: number;
  y: number;
  angleDegrees: number;
  scale: number;
  opacity: number;
  strokeWidth: number;
}

export interface SceneFrame {
  pairIndex: number;
  n: number;
  containerSide: number;
  /** SVG coordinates; the square layer reflects the mathematical y axis. */
  viewBox: { x: number; y: number; size: number };
  squares: readonly SceneSquare[];
  presentation: {
    drain: number;
    newTint: number;
    resting: number;
    /** How far the rest colour has turned from the step's first packing to its last, 0 to 1. */
    homeward: number;
    mark: SceneMark | null;
    linksOpacity: number;
    ghostOpacity: number;
  };
  /** Motion metadata cannot confer numerical assurance on an interpolated frame. */
  motion: "direct-illustration" | "physical-illustration" | "packing-snapshot";
}

export interface PaintedSceneFrame {
  scene: SceneFrame;
  /** One checked CSS colour for each square, in scene order. */
  fills: readonly string[];
}

export interface TrajectoryReader {
  samplePose(index: number, progress: number): readonly [number, number, number];
  sampleSide(progress: number): number;
  missSide: number;
}

/** Live stage rendering backend selection; SVG export stays lossless via `sceneSvg`. */
export type StageRenderMode = "svg" | "canvas" | "auto";
export type ResolvedStageRenderMode = "svg" | "canvas";

/** Optional correspondence or relationship overlay segment in world coordinates. */
export interface SceneLineOverlay {
  x1: number;
  y1: number;
  x2: number;
  y2: number;
  kind: "correspondence" | "relation" | "relation-met" | "relation-unmet";
}

/** Optional frame, bound, ghost, and edge overlays rendered alongside a `PaintedSceneFrame`. */
export interface SceneOverlay {
  /** Container stroke hex colour, null to omit, or undefined for the default frame grey. */
  containerStroke?: string | null;
  containerStrokeWidth?: number;
  boundBox?: { side: number; stroke: string; opacity: number; strokeWidth: number } | null;
  boundTrace?: { side: number; stroke: string; opacity: number; strokeWidth: number } | null;
  ghost?: { x: number; y: number; angleDegrees: number; opacity: number } | null;
  lines?: readonly SceneLineOverlay[];
}
