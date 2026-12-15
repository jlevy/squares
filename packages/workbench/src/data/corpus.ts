import type { AtlasPairKind, AtlasPhase, AtlasTiming } from "../api/workbench-api.js";
import { PACKING_VALIDITY } from "../core/runtime-contracts.ts";

export const CORPUS_SCHEMA = "squares.workbench.corpus/v1";
export const CORPUS_SHARD_INDEX_SCHEMA = "squares.workbench.corpus-index/v1";
export const CORPUS_SHARD_SCHEMA = "squares.workbench.corpus-shard/v1";
export type CorpusSquare = [number, number, number, string, number];
export interface CorpusFrame {
  side: number;
  /** Catalogue poses are lower-left centred, with angles in degrees. */
  squares: CorpusSquare[];
  ident: number[];
}
/**
 * Compact descriptor for an axis-aligned grid frame of `n` unit squares in a `k x k` grid,
 * expanded deterministically in O(n) time at load time with zero JSON pose bloat.
 */
export interface ProceduralGridFrame {
  kind: "grid";
  k: number;
  n: number;
  side?: number | undefined;
  ident?: number[] | undefined;
  fill?: string | undefined;
}
export interface CorpusShardDescriptor {
  path: string;
  from: number;
  to: number;
  sha256?: string | undefined;
}
export interface CorpusShard {
  schema: typeof CORPUS_SHARD_SCHEMA;
  from: number;
  to: number;
  frames: Record<string, CorpusFrame>;
  facts: Record<string, CorpusFacts>;
  pairs: CorpusPair[];
}
export interface CorpusIndex {
  schema: typeof CORPUS_SHARD_INDEX_SCHEMA;
  version: string;
  citations: CorpusCitations;
  timing: AtlasTiming;
  arrival_fraction: number;
  motion_phases: AtlasPhase[];
  n_max: number;
  metrics: CorpusMetrics;
  star_points: [number, number][];
  sequence_kinds: Record<string, AtlasPairKind>;
  colour: CorpusColour;
  shards: CorpusShardDescriptor[];
}
export interface CorpusBlock {
  members: number[];
  riders: number[];
  cluster: number;
  turn: number;
  from: [number, number];
  to: [number, number];
  drift_max: number;
}
export interface CorpusPair {
  n: number;
  kind: AtlasPairKind;
  map: number[];
  new: number;
  new_rule: string;
  new_tied: number;
  blocks: CorpusBlock[];
  block_of: number[];
  prev_new: number | null;
  stats: Record<string, number>;
}
export interface CorpusFacts {
  relation: string;
  side: string;
  exact: string | null;
  exact_state: string;
  degree: number | null;
  status: string;
  lower: string | null;
  kind: string;
  badges: { glyph: string; style: string; meaning: string }[];
  /** Legacy corpus field for lower-bound recency, displayed as red case numbers. */
  star: boolean;
  open: string[];
  html_side: string | null;
  html_lower: string | null;
  html_headline: string | null;
  html_exact: string | null;
}
export interface CorpusMetrics {
  type_scale: number[];
  numeral_px: number;
  numeral_weight: number;
  n_line_px: number;
  headline_gap_px: number;
  bound_html: { area: string; grid: string; side_of: string; n: string };
  digit_bearing_px: number;
  n_bearing_px: number;
  badge_baseline: { letter: number; math: number; query: number };
  approx: {
    d: string;
    advance: number;
    y0: number;
    y1: number;
    font_size: number;
    stroke_units: number;
  };
  star_inset: number;
  star_span: number;
}
export interface CorpusColour {
  palette: string[];
  shades: string[][];
  /** Workbench angle clustering, separate from exact rendering's angle tolerance. */
  angleToleranceDegrees: number;
  /**
   * The angle classes the whole atlas shares, one folded centre each, sorted and further apart
   * than the tolerance. The build draws them from every witness, whichever pairs a payload
   * embeds, and a tilt within the tolerance of one takes that class's slot in every frame (#554).
   */
  angleCentres: number[];
}
/** Which of an n's two bounds a citation names, as the bound line distinguishes them. */
export type CitationBound = "lower" | "upper";
/**
 * Where one bound comes from, as `packing/atlas/known-best/bound-citations.json` states it. Only
 * what the stage draws is carried: the reference line, the one parenthesis of everything this
 * project has to say about the bound, and whether the register has certified it (`verified`) or
 * only reports it (`reported`).
 */
export interface CorpusCitation {
  text: string;
  /**
   * `corrects Nagamochi 2005` where a lower bound stands in for a published result found
   * unsound, naming that work; null otherwise. It names someone else's publication, never a
   * correction to this project's own record, which its defect log carries.
   */
  corrects: string | null;
  /** `(reported)`, `(confirmed T-009)`, `(reported; confirmed T-009)`, or null for nothing. */
  note: string | null;
  basis: "external" | "project";
  assurance: "verified" | "reported";
}
export interface CorpusBoundCitations {
  lower: CorpusCitation | null;
  upper: CorpusCitation | null;
  /** The n's frontier case record, `n-017` for `packing/frontier/n-017.md`. */
  record: string;
}
export interface CorpusCitations {
  /** The citation file's sha256 the page was built from, or null when there was none. */
  sha256: string | null;
  /** Per n, and only where at least one of its bounds is cited. */
  entries: Record<string, CorpusBoundCitations>;
}
export interface Corpus {
  schema: typeof CORPUS_SCHEMA;
  /** The shared version the page's data belongs to, `v0.4.1-f5e113`: drawn on the stage. */
  version: string;
  frames: Record<string, CorpusFrame>;
  pairs: CorpusPair[];
  facts: Record<string, CorpusFacts>;
  citations: CorpusCitations;
  timing: AtlasTiming;
  arrival_fraction: number;
  motion_phases: AtlasPhase[];
  n_max: number;
  metrics: CorpusMetrics;
  star_points: [number, number][];
  sequence_kinds: Record<string, AtlasPairKind>;
  colour: CorpusColour;
}

function isObject(value: unknown): value is Record<string, unknown> {
  return value !== null && typeof value === "object" && !Array.isArray(value);
}
function object(value: unknown, label: string): Record<string, unknown> {
  if (!isObject(value)) {
    throw new TypeError(`${label} must be an object`);
  }
  return value;
}
function string(value: unknown): string {
  if (typeof value !== "string") {
    throw new TypeError("corpus text must be a string");
  }
  return value;
}
function numeric(value: unknown): number {
  if (typeof value !== "number" || !Number.isFinite(value)) {
    throw new TypeError("corpus numbers must be finite");
  }
  return value;
}
function integer(value: unknown, minimum = 0): number {
  const number = numeric(value);
  if (!Number.isSafeInteger(number) || number < minimum) {
    throw new RangeError(`corpus integer must be >= ${minimum}`);
  }
  return number;
}
function positive(value: unknown): number {
  const number = numeric(value);
  if (number <= 0) {
    throw new RangeError("corpus dimension must be positive");
  }
  return number;
}
function boolean(value: unknown): boolean {
  if (typeof value !== "boolean") {
    throw new TypeError("corpus flags must be explicit booleans");
  }
  return value;
}
function nullable<T>(value: unknown, read: (value: unknown) => T): T | null {
  return value === null ? null : read(value);
}
function array<T>(value: unknown, read: (value: unknown) => T): T[] {
  if (!Array.isArray(value)) {
    throw new TypeError("corpus list must be an array");
  }
  return value.map((item: unknown) => read(item));
}
function record<T>(value: unknown, read: (value: unknown, key: string) => T): Record<string, T> {
  return Object.fromEntries(
    Object.entries(object(value, "record")).map(([key, item]) => [key, read(item, key)]),
  );
}
function point(value: unknown): [number, number] {
  const numbers = array(value, numeric);
  const [x, y] = numbers;
  if (numbers.length !== 2 || x === undefined || y === undefined) {
    throw new RangeError("corpus point must have two coordinates");
  }
  return [x, y];
}
function pairKind(value: unknown): AtlasPairKind {
  if (value === "matched" || value === "prefix" || value === "shared-picture") {
    return value;
  }
  throw new RangeError("unknown corpus transition kind");
}
function phase(value: unknown): AtlasPhase {
  if (
    value === "add-then-move" ||
    value === "move-then-add" ||
    value === "simultaneous" ||
    value === "rotate-first" ||
    value === "slide-first"
  ) {
    return value;
  }
  throw new RangeError("unknown corpus motion phase");
}
function square(value: unknown): CorpusSquare {
  if (!Array.isArray(value) || value.length !== 5) {
    throw new TypeError("catalogue square requires x, y, degrees, fill and contact count");
  }
  return [
    numeric(value[0]),
    numeric(value[1]),
    numeric(value[2]),
    string(value[3]),
    integer(value[4]),
  ];
}
const HEX_FILL = /^#[0-9a-f]{6}$/i;
const SHA256_HEX = /^[0-9a-f]{64}$/;
const DEFAULT_RIGHT_ANGLE_SHADES: readonly string[] = [
  "#257260",
  "#36816e",
  "#49907d",
  "#5ea08c",
  "#74af9c",
];

function validatedIdent(value: unknown, count: number, label: string): number[] {
  const ident = array(value, (item) => integer(item, 1));
  if (ident.length !== count || new Set(ident).size !== count || ident.some((id) => id > count)) {
    throw new RangeError(`${label} must retain exactly its declared squares and identities`);
  }
  return ident;
}

/**
 * Expand a compact procedural exact-grid descriptor `{ kind: "grid", k, n }` into a full
 * `CorpusFrame` in O(n) time without storing `n` pose tuples in JSON.
 */
export function expandProceduralGridFrame(
  value: unknown,
  rightAngleShades: readonly string[] = DEFAULT_RIGHT_ANGLE_SHADES,
): CorpusFrame {
  const row = object(value, "procedural grid frame");
  if (row.kind !== "grid") {
    throw new RangeError('procedural grid frame must declare kind "grid"');
  }
  const k = integer(row.k, 1);
  const n = integer(row.n, 1);
  if (n > k * k) {
    throw new RangeError(`procedural grid frame n=${n} exceeds ${k}x${k} capacity`);
  }
  const side = row.side === undefined ? k : positive(row.side);
  const columnsUsed = Math.min(k, n);
  const rowsUsed = Math.ceil(n / k);
  const wallEpsilon = PACKING_VALIDITY.penetrationTolerance;
  if (side + wallEpsilon < columnsUsed || side + wallEpsilon < rowsUsed) {
    throw new RangeError(`procedural grid frame side ${side} cannot hold ${n} squares in k=${k}`);
  }
  let overrideFill: string | null = null;
  if (row.fill !== undefined) {
    const candidate = string(row.fill);
    if (!HEX_FILL.test(candidate)) {
      throw new RangeError("procedural grid frame fill must be a hexadecimal RGB fill");
    }
    overrideFill = candidate;
  }
  const shades = rightAngleShades.length === 5 ? rightAngleShades : DEFAULT_RIGHT_ANGLE_SHADES;
  const ident =
    row.ident === undefined
      ? Array.from({ length: n }, (_, index) => index + 1)
      : validatedIdent(row.ident, n, `procedural grid frame ${n}`);
  const rightWallTouches = Math.abs(side - k) <= wallEpsilon;
  const topWallTouches = Math.abs(side - k) <= wallEpsilon;
  const squares: CorpusSquare[] = new Array<CorpusSquare>(n);
  for (let index = 0; index < n; index += 1) {
    const col = index % k;
    const gridRow = Math.floor(index / k);
    let contacts = 2; // left wall or index - 1, plus bottom wall or index - k
    if ((col === k - 1 && rightWallTouches) || (col < k - 1 && index + 1 < n)) {
      contacts += 1;
    }
    if ((gridRow === k - 1 && topWallTouches) || (gridRow < k - 1 && index + k < n)) {
      contacts += 1;
    }
    const shadeIndex = contacts >= 4 ? 0 : 4 - contacts;
    const fill = overrideFill ?? shades[shadeIndex] ?? DEFAULT_RIGHT_ANGLE_SHADES[0] ?? "#257260";
    squares[index] = [col + 0.5, gridRow + 0.5, 0, fill, contacts];
  }
  return { side, squares, ident };
}

function frame(
  value: unknown,
  key: string,
  rightAngleShades: readonly string[] = DEFAULT_RIGHT_ANGLE_SHADES,
): CorpusFrame {
  const row = object(value, "frame");
  const count = integer(Number(key), 1);
  if (row.kind === "grid") {
    const expanded = expandProceduralGridFrame(row, rightAngleShades);
    if (expanded.squares.length !== count) {
      throw new RangeError(`frame ${key} must retain exactly its declared squares and identities`);
    }
    return expanded;
  }
  const squares = array(row.squares, square);
  const ident = validatedIdent(row.ident, count, `frame ${key}`);
  if (squares.length !== count) {
    throw new RangeError(`frame ${key} must retain exactly its declared squares and identities`);
  }
  return { side: positive(row.side), squares, ident };
}
function block(value: unknown): CorpusBlock {
  const row = object(value, "block");
  return {
    members: array(row.members, integer),
    riders: array(row.riders, integer),
    cluster: integer(row.cluster),
    turn: numeric(row.turn),
    from: point(row.from),
    to: point(row.to),
    drift_max: numeric(row.drift_max),
  };
}
function pair(value: unknown): CorpusPair {
  const row = object(value, "pair");
  return {
    n: integer(row.n, 1),
    kind: pairKind(row.kind),
    map: array(row.map, integer),
    new: integer(row.new),
    new_rule: string(row.new_rule),
    new_tied: integer(row.new_tied),
    blocks: array(row.blocks, block),
    block_of: array(row.block_of, (value) => integer(value, -1)),
    prev_new: nullable(row.prev_new, integer),
    stats: record(row.stats, numeric),
  };
}
function facts(value: unknown): CorpusFacts {
  const row = object(value, "facts");
  return {
    relation: string(row.relation),
    side: string(row.side),
    exact: nullable(row.exact, string),
    exact_state: string(row.exact_state),
    degree: nullable(row.degree, integer),
    status: string(row.status),
    lower: nullable(row.lower, string),
    kind: string(row.kind),
    badges: array(row.badges, (value) => {
      const badge = object(value, "badge");
      return {
        glyph: string(badge.glyph),
        style: string(badge.style),
        meaning: string(badge.meaning),
      };
    }),
    star: boolean(row.star),
    open: array(row.open, string),
    html_side: nullable(row.html_side, string),
    html_lower: nullable(row.html_lower, string),
    html_headline: nullable(row.html_headline, string),
    html_exact: nullable(row.html_exact, string),
  };
}
function metrics(value: unknown): CorpusMetrics {
  const row = object(value, "metrics");
  const bound = object(row.bound_html, "bound html");
  const badge = object(row.badge_baseline, "badge baselines");
  const approx = object(row.approx, "approximation glyph");
  return {
    type_scale: array(row.type_scale, positive),
    numeral_px: positive(row.numeral_px),
    numeral_weight: positive(row.numeral_weight),
    n_line_px: positive(row.n_line_px),
    headline_gap_px: numeric(row.headline_gap_px),
    bound_html: {
      area: string(bound.area),
      grid: string(bound.grid),
      side_of: string(bound.side_of),
      n: string(bound.n),
    },
    digit_bearing_px: numeric(row.digit_bearing_px),
    n_bearing_px: numeric(row.n_bearing_px),
    badge_baseline: {
      letter: numeric(badge.letter),
      math: numeric(badge.math),
      query: numeric(badge.query),
    },
    approx: {
      d: string(approx.d),
      advance: positive(approx.advance),
      y0: numeric(approx.y0),
      y1: numeric(approx.y1),
      font_size: positive(approx.font_size),
      stroke_units: numeric(approx.stroke_units),
    },
    star_inset: positive(row.star_inset),
    star_span: positive(row.star_span),
  };
}
function colour(value: unknown): CorpusColour {
  const row = object(value, "colour");
  const palette = array(row.palette, string);
  const shades = array(row.shades, (value) => array(value, string));
  if (
    palette.length < 3 ||
    shades.length !== palette.length ||
    shades.some((family) => family.length !== 5)
  ) {
    throw new RangeError("corpus palette requires matching five-shade families");
  }
  if ([...palette, ...shades.flat()].some((fill) => !/^#[0-9a-f]{6}$/i.test(fill))) {
    throw new RangeError("corpus palette must contain hexadecimal RGB fills");
  }
  const angleToleranceDegrees = positive(row.angleToleranceDegrees);
  const angleCentres = array(row.angleCentres, numeric);
  if (angleCentres.some((centre) => centre < 0 || centre >= 90)) {
    throw new RangeError("corpus angle centres must be folded into a quarter turn");
  }
  if (
    angleCentres.some(
      (centre, index) =>
        index > 0 && centre - (angleCentres[index - 1] ?? 0) <= angleToleranceDegrees,
    )
  ) {
    throw new RangeError(
      "corpus angle centres must be sorted and further apart than the tolerance",
    );
  }
  return { palette, shades, angleToleranceDegrees, angleCentres };
}
/**
 * The edition's semver core and the last data commit, as `sqpack.release.data_version` writes
 * it. A version drawn on every captured frame that is not one would be worse than none.
 */
const VERSION = /^v\d+\.\d+\.\d+(?:-[0-9A-Za-z.]+)?-[0-9a-f]{4,40}$/;
function version(value: unknown): string {
  const text = string(value);
  if (!VERSION.test(text)) {
    throw new RangeError("corpus version must read vMAJOR.MINOR.PATCH-<data commit>");
  }
  return text;
}
/** A citation line is drawn on one line of the facts column, so it is one short line of text.
 * The reference and its note share that line, and the builder checks them against it together. */
const CITATION_TEXT_MAX = 66;
function citation(value: unknown): CorpusCitation {
  const row = object(value, "citation");
  const text = string(row.text);
  if (text.trim() !== text || text === "" || /[\n\r\t]/.test(text)) {
    throw new RangeError("citation text must be one trimmed, non-empty line");
  }
  if (text.length > CITATION_TEXT_MAX) {
    throw new RangeError(`citation text must be at most ${CITATION_TEXT_MAX} characters`);
  }
  // Absent and null both mean the bound corrects no published work.
  const corrects = row.corrects === undefined ? null : nullable(row.corrects, string);
  if (corrects !== null && !/^corrects \S(.*\S)?$/.test(corrects)) {
    throw new RangeError("a citation's correction must read `corrects` and the work it corrects");
  }
  const note = nullable(row.note, string);
  if (note !== null && !/^\([^()\n\r\t]+\)$/.test(note)) {
    throw new RangeError("a citation note must be one parenthesis of text");
  }
  const line = [text, corrects, note].filter((part) => part !== null).join(" ");
  if (line.length > CITATION_TEXT_MAX) {
    throw new RangeError(
      `a citation and its asides must be at most ${CITATION_TEXT_MAX} characters`,
    );
  }
  const basis = row.basis;
  const assurance = row.assurance;
  if (basis !== "external" && basis !== "project") {
    throw new RangeError("citation basis must be external or project");
  }
  if (assurance !== "verified" && assurance !== "reported") {
    throw new RangeError("citation assurance must be verified or reported");
  }
  return { text, corrects, note, basis, assurance };
}
function citations(value: unknown): CorpusCitations {
  const row = object(value, "citations");
  const sha256 = nullable(row.sha256, string);
  if (sha256 !== null && !/^[0-9a-f]{64}$/.test(sha256)) {
    throw new RangeError("citation file digest must be a sha256");
  }
  const entries = record(row.entries, (value, key) => {
    const n = integer(Number(key), 1);
    const entry = object(value, "bound citations");
    const cited = {
      lower: nullable(entry.lower, citation),
      upper: nullable(entry.upper, citation),
      record: string(entry.record),
    };
    // The record is the n's own, named as the frontier names its files.
    if (cited.record !== `n-${String(n).padStart(3, "0")}`) {
      throw new RangeError(`citations for n = ${key} name the record ${cited.record}`);
    }
    // The builder leaves out an n with nothing to cite, so an entry that cites nothing is a
    // payload that disagrees with its builder rather than a quiet n.
    if (cited.lower === null && cited.upper === null) {
      throw new RangeError(`citations for n = ${key} cite neither bound`);
    }
    return cited;
  });
  if (sha256 === null && Object.keys(entries).length > 0) {
    throw new RangeError("citations without the digest of the file they came from");
  }
  return { sha256, entries };
}

function decodeTiming(value: unknown): AtlasTiming {
  const timing = object(value, "timing");
  const decoded: AtlasTiming = {
    dwell: numeric(timing.dwell),
    move: numeric(timing.move),
    correct: numeric(timing.correct),
    settle: numeric(timing.settle),
  };
  if (Object.values(decoded).some((span) => span < 0)) {
    throw new RangeError("corpus timing and arrival intervals must be bounded");
  }
  return decoded;
}

function validateAssembledCorpus(corpus: Corpus): Corpus {
  if (
    Object.values(corpus.timing).some((span) => span < 0) ||
    corpus.arrival_fraction < 0 ||
    corpus.arrival_fraction > 1 ||
    corpus.motion_phases.length === 0
  ) {
    throw new RangeError("corpus timing and arrival intervals must be bounded");
  }
  let previous = 0;
  for (const transition of corpus.pairs) {
    if (transition.n <= previous || transition.n + 1 > corpus.n_max) {
      throw new RangeError("corpus pairs must be ordered, unique, and within n_max");
    }
    previous = transition.n;
    const source = frameAt(corpus, transition.n);
    const target = frameAt(corpus, transition.n + 1);
    if (
      transition.map.length !== transition.n ||
      transition.new > transition.n ||
      new Set([...transition.map, transition.new]).size !== transition.n + 1 ||
      transition.map.some((index) => index > transition.n) ||
      transition.block_of.length !== transition.n
    ) {
      throw new RangeError("corpus transition must map every identity once and add one square");
    }
    if (
      target.ident[transition.new] !== transition.n + 1 ||
      transition.map.some((index, from) => target.ident[index] !== source.ident[from])
    ) {
      throw new RangeError("corpus transition must preserve stable identities");
    }
    if (
      corpus.facts[String(transition.n)] === undefined ||
      corpus.facts[String(transition.n + 1)] === undefined
    ) {
      throw new RangeError("corpus transition facts are incomplete");
    }
    for (const [index, group] of transition.blocks.entries()) {
      const members = [...group.members, ...group.riders];
      if (
        new Set(members).size !== members.length ||
        members.some((member) => member >= transition.n || transition.block_of[member] !== index)
      ) {
        throw new RangeError("corpus block membership must match its source-square index");
      }
    }
    if (transition.block_of.some((index) => index >= transition.blocks.length)) {
      throw new RangeError("corpus block index is outside the declared blocks");
    }
    for (const [squareIndex, blockIndex] of transition.block_of.entries()) {
      if (blockIndex < 0) {
        continue;
      }
      const group = transition.blocks[blockIndex];
      if (
        group === undefined ||
        !(group.members.includes(squareIndex) || group.riders.includes(squareIndex))
      ) {
        throw new RangeError("corpus block index must have a matching member or rider");
      }
    }
    for (const key of ["max_displacement", "rotated", "block_count"]) {
      numeric(transition.stats[key]);
    }
  }
  if (corpus.pairs.length === 0) {
    throw new RangeError("corpus requires at least one transition");
  }
  for (const n of Object.keys(corpus.citations.entries)) {
    if (corpus.facts[n] === undefined) {
      throw new RangeError(`citations for n = ${n}, which the corpus has no facts for`);
    }
  }
  return corpus;
}

/** Decode the build payload once. Geometry/evidence validation remains a separate contract. */
export function decodeCorpus(value: unknown): Corpus {
  const row = object(value, "corpus");
  if (row.schema !== CORPUS_SCHEMA) {
    throw new RangeError(`unsupported corpus schema; expected ${CORPUS_SCHEMA}`);
  }
  const decodedColour = colour(row.colour);
  const rightAngleShades = decodedColour.shades[0] ?? DEFAULT_RIGHT_ANGLE_SHADES;
  const corpus: Corpus = {
    schema: CORPUS_SCHEMA,
    version: version(row.version),
    frames: record(row.frames, (item, key) => frame(item, key, rightAngleShades)),
    pairs: array(row.pairs, pair),
    facts: record(row.facts, facts),
    citations: citations(row.citations),
    timing: decodeTiming(row.timing),
    arrival_fraction: numeric(row.arrival_fraction),
    motion_phases: array(row.motion_phases, phase),
    n_max: integer(row.n_max, 1),
    metrics: metrics(row.metrics),
    star_points: array(row.star_points, point),
    sequence_kinds: record(row.sequence_kinds, pairKind),
    colour: decodedColour,
  };
  return validateAssembledCorpus(corpus);
}

/** Whether a parsed JSON document is a sharded corpus manifest (`corpus-index.json`). */
export function isCorpusIndex(value: unknown): boolean {
  return isObject(value) && value.schema === CORPUS_SHARD_INDEX_SCHEMA;
}

function shardDescriptor(value: unknown, nMax: number): CorpusShardDescriptor {
  const row = object(value, "corpus shard descriptor");
  const path = string(row.path);
  if (
    path === "" ||
    path.trim() !== path ||
    path.startsWith("/") ||
    /^[a-zA-Z][a-zA-Z0-9+.-]*:/.test(path) ||
    path.split(/[\\/]/).includes("..")
  ) {
    throw new RangeError(`corpus shard path must be a safe relative path (got ${path})`);
  }
  const from = integer(row.from, 1);
  const to = integer(row.to, from);
  if (to > nMax) {
    throw new RangeError(`corpus shard range ${from}..${to} exceeds n_max=${nMax}`);
  }
  let sha256: string | undefined;
  if (row.sha256 !== undefined && row.sha256 !== null) {
    const digest = string(row.sha256);
    if (!SHA256_HEX.test(digest)) {
      throw new RangeError("corpus shard sha256 must be a 64-character lowercase hex digest");
    }
    sha256 = digest;
  }
  return sha256 === undefined ? { path, from, to } : { path, from, to, sha256 };
}

/** Decode a sharded corpus index (`corpus-index.json`) without fetching its shards yet. */
export function decodeCorpusIndex(value: unknown): CorpusIndex {
  const row = object(value, "corpus index");
  if (row.schema !== CORPUS_SHARD_INDEX_SCHEMA) {
    throw new RangeError(`unsupported corpus index schema; expected ${CORPUS_SHARD_INDEX_SCHEMA}`);
  }
  const nMax = integer(row.n_max, 1);
  const decodedColour = colour(row.colour);
  const timing = decodeTiming(row.timing);
  const arrivalFraction = numeric(row.arrival_fraction);
  const motionPhases = array(row.motion_phases, phase);
  if (arrivalFraction < 0 || arrivalFraction > 1 || motionPhases.length === 0) {
    throw new RangeError("corpus timing and arrival intervals must be bounded");
  }
  const shards = array(row.shards, (item) => shardDescriptor(item, nMax));
  if (shards.length === 0) {
    throw new RangeError("corpus index must declare at least one shard");
  }
  let previousTo = 0;
  for (const shard of shards) {
    if (shard.from <= previousTo) {
      throw new RangeError("corpus index shards must be strictly ordered and non-overlapping");
    }
    previousTo = shard.to;
  }
  return {
    schema: CORPUS_SHARD_INDEX_SCHEMA,
    version: version(row.version),
    citations: citations(row.citations),
    timing,
    arrival_fraction: arrivalFraction,
    motion_phases: motionPhases,
    n_max: nMax,
    metrics: metrics(row.metrics),
    star_points: array(row.star_points, point),
    sequence_kinds: record(row.sequence_kinds, pairKind),
    colour: decodedColour,
    shards,
  };
}

/** Decode one range shard, expanding any procedural exact-grid frames in O(n). */
export function decodeCorpusShard(
  value: unknown,
  rightAngleShades: readonly string[] = DEFAULT_RIGHT_ANGLE_SHADES,
): CorpusShard {
  const row = object(value, "corpus shard");
  if (row.schema !== CORPUS_SHARD_SCHEMA) {
    throw new RangeError(`unsupported corpus shard schema; expected ${CORPUS_SHARD_SCHEMA}`);
  }
  const from = integer(row.from, 1);
  const to = integer(row.to, from);
  return {
    schema: CORPUS_SHARD_SCHEMA,
    from,
    to,
    frames: record(row.frames, (item, key) => frame(item, key, rightAngleShades)),
    facts: record(row.facts, facts),
    pairs: array(row.pairs, pair),
  };
}

/** Merge a decoded corpus index and its fetched shard payloads into one validated `Corpus`. */
export function assembleShardedCorpus(
  index: CorpusIndex,
  shardPayloads: readonly unknown[],
): Corpus {
  if (shardPayloads.length !== index.shards.length) {
    throw new RangeError(
      `expected ${index.shards.length} corpus shards, received ${shardPayloads.length}`,
    );
  }
  const rightAngleShades = index.colour.shades[0] ?? DEFAULT_RIGHT_ANGLE_SHADES;
  const frames: Record<string, CorpusFrame> = {};
  const factsMap: Record<string, CorpusFacts> = {};
  const pairs: CorpusPair[] = [];
  for (let i = 0; i < index.shards.length; i += 1) {
    const descriptor = index.shards[i];
    if (descriptor === undefined) {
      continue;
    }
    const shard = decodeCorpusShard(shardPayloads[i], rightAngleShades);
    if (shard.from !== descriptor.from || shard.to !== descriptor.to) {
      throw new RangeError(
        `corpus shard ${descriptor.path} declares ${shard.from}..${shard.to}, expected ${descriptor.from}..${descriptor.to}`,
      );
    }
    for (const [key, item] of Object.entries(shard.frames)) {
      if (frames[key] !== undefined) {
        throw new RangeError(`duplicate frame n=${key} across corpus shards`);
      }
      frames[key] = item;
    }
    for (const [key, item] of Object.entries(shard.facts)) {
      if (factsMap[key] !== undefined) {
        throw new RangeError(`duplicate facts n=${key} across corpus shards`);
      }
      factsMap[key] = item;
    }
    for (const transition of shard.pairs) {
      pairs.push(transition);
    }
  }
  pairs.sort((left, right) => left.n - right.n);
  return validateAssembledCorpus({
    schema: CORPUS_SCHEMA,
    version: index.version,
    frames,
    pairs,
    facts: factsMap,
    citations: index.citations,
    timing: index.timing,
    arrival_fraction: index.arrival_fraction,
    motion_phases: index.motion_phases,
    n_max: index.n_max,
    metrics: index.metrics,
    star_points: index.star_points,
    sequence_kinds: index.sequence_kinds,
    colour: index.colour,
  });
}

export function frameAt(corpus: Corpus, n: number): CorpusFrame {
  const frame = corpus.frames[String(n)];
  if (frame === undefined) {
    throw new RangeError(`corpus has no frame for n=${n}`);
  }
  return frame;
}
export function pairAt(corpus: Corpus, index: number): CorpusPair {
  const pair = corpus.pairs[index];
  if (pair === undefined) {
    throw new RangeError(`corpus has no transition at index ${index}`);
  }
  return pair;
}

/**
 * Degrees within which a catalogue angle counts as axis-aligned. Catalogue angles are either
 * exact multiples of 90 or at least 1e-4 degrees away from one.
 */
const AXIS_ALIGNED_DEGREES = 1e-6;

function axisAligned(frame: CorpusFrame): boolean {
  return frame.squares.every(([, , degrees]) => {
    const offset = ((degrees % 90) + 90) % 90;
    return Math.min(offset, 90 - offset) <= AXIS_ALIGNED_DEGREES;
  });
}

/**
 * A step is simple when both records are axis-aligned in the same container: the new square
 * fills a hole in the last row of a grid, so nothing else has anywhere to go. In the catalogue
 * these are steps within k^2 - k to k^2 whose packings are all grids; the step to k^2 + 1
 * changes the container and is never simple.
 */
export function isSimpleTransition(source: CorpusFrame, target: CorpusFrame): boolean {
  return source.side === target.side && axisAligned(source) && axisAligned(target);
}

export const corpusData = Object.freeze({
  decodeCorpus,
  decodeCorpusIndex,
  decodeCorpusShard,
  assembleShardedCorpus,
  expandProceduralGridFrame,
  isCorpusIndex,
  frameAt,
  pairAt,
  isSimpleTransition,
});
