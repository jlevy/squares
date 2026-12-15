import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import { readFileSync } from "node:fs";
import { mkdtemp, rm, writeFile } from "node:fs/promises";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { test } from "node:test";
import { PackController } from "../src/app/pack-controller.ts";
import { MAX_COUNT } from "../src/app/pack-panel.ts";
import {
  ANIMATION_CONTRACT,
  decodeAnimation,
  MAX_ANIMATION_SQUARES,
} from "../src/data/animation.ts";
import {
  assembleShardedCorpus,
  CORPUS_SHARD_INDEX_SCHEMA,
  CORPUS_SHARD_SCHEMA,
  type Corpus,
  type CorpusFacts,
  type CorpusPair,
  decodeCorpus,
  decodeCorpusIndex,
  expandProceduralGridFrame,
  frameAt,
  isCorpusIndex,
  type ProceduralGridFrame,
} from "../src/data/corpus.ts";
import { loadCorpus } from "../src/published.ts";
import { decodePackSearchConfiguration } from "../src/search/pack-runner.ts";
import {
  advanceSimulation,
  createSimulationState,
  simulationSnapshot,
} from "../src/simulation/kernel.ts";
import {
  advancePackRun,
  createGridPackStart,
  createPackRun,
  type PackConfiguration,
} from "../src/simulation/pack.ts";
import {
  createSparseRelationFromDense,
  createSparseRelationFromEdges,
  createSparseRelationFromGroups,
  createSparseRelationFromPairs,
  forEachRelationEdge,
  forEachRelationNeighbor,
  relationAllows,
  sparseRelationToDense,
  validateRelationMask,
} from "../src/simulation/relation.ts";
import type { PaintedSceneFrame, SceneOverlay, SceneSquare } from "../src/view/scene-types.ts";
import {
  type AttributeTarget,
  AUTO_CANVAS_SQUARE_THRESHOLD,
  type Canvas2DContextLike,
  CanvasStageRenderer,
  type CanvasSurfaceLike,
  resolveStageRenderMode,
  StageRenderer,
  type StageTargets,
  sceneSvg,
} from "../src/view/stage-renderer.ts";
import {
  checkCompleteCorpus,
  MAX_CORPUS_SQUARES,
  readCorpus,
} from "../tools/check-candidate-corpus.ts";

function baseFixtureCorpus(): Corpus {
  return decodeCorpus(
    JSON.parse(readFileSync(new URL("fixtures/corpus.json", import.meta.url), "utf8")),
  );
}

function syntheticFacts(n: number, template: CorpusFacts): CorpusFacts {
  const k = Math.ceil(Math.sqrt(n));
  return {
    ...template,
    side: String(k),
    exact: String(k),
    lower: null,
  };
}

function syntheticPrefixPair(n: number): CorpusPair {
  return {
    n,
    kind: "prefix",
    map: Array.from({ length: n }, (_, index) => index),
    new: n,
    new_rule: "prefix: square n+1 is appended",
    new_tied: 1,
    blocks: [],
    block_of: new Array<number>(n).fill(-1),
    prev_new: n > 1 ? n - 1 : null,
    stats: {
      max_displacement: 0,
      rotated: 0,
      block_count: 0,
    },
  };
}

function buildShardedN1024Documents(nMax = 1024): {
  index: Record<string, unknown>;
  shards: Map<string, string>;
} {
  const fixture = baseFixtureCorpus();
  const templateFacts = fixture.facts["1"];
  if (templateFacts === undefined) {
    throw new Error("missing fixture facts");
  }
  const shardRanges: readonly [number, number][] = [
    [1, 324],
    [325, 600],
    [601, nMax],
  ];
  const shards = new Map<string, string>();
  const descriptors: { path: string; from: number; to: number; sha256: string }[] = [];
  const sequenceKinds: Record<string, "prefix"> = {};
  for (let n = 1; n < nMax; n += 1) {
    sequenceKinds[String(n)] = "prefix";
  }

  for (const [from, to] of shardRanges) {
    if (from > nMax) {
      continue;
    }
    const clampedTo = Math.min(to, nMax);
    const frames: Record<string, ProceduralGridFrame> = {};
    const facts: Record<string, CorpusFacts> = {};
    const pairs: CorpusPair[] = [];
    for (let n = from; n <= clampedTo; n += 1) {
      const k = Math.ceil(Math.sqrt(n));
      frames[String(n)] = { kind: "grid", k, n };
      facts[String(n)] = syntheticFacts(n, templateFacts);
      if (n < nMax) {
        pairs.push(syntheticPrefixPair(n));
      }
    }
    const shardDoc = {
      schema: CORPUS_SHARD_SCHEMA,
      from,
      to: clampedTo,
      frames,
      facts,
      pairs,
    };
    const path = `corpus-shard-${from}-${clampedTo}.json`;
    const serialized = JSON.stringify(shardDoc);
    const sha256 = createHash("sha256").update(serialized, "utf8").digest("hex");
    shards.set(path, serialized);
    descriptors.push({ path, from, to: clampedTo, sha256 });
  }

  const index: Record<string, unknown> = {
    schema: CORPUS_SHARD_INDEX_SCHEMA,
    version: fixture.version,
    citations: { sha256: null, entries: {} },
    timing: fixture.timing,
    arrival_fraction: fixture.arrival_fraction,
    motion_phases: fixture.motion_phases,
    n_max: nMax,
    metrics: fixture.metrics,
    star_points: fixture.star_points,
    sequence_kinds: sequenceKinds,
    colour: fixture.colour,
    shards: descriptors,
  };
  return { index, shards };
}

test("lifted n=1024 ceilings cover animations, Pack panel, PackController, and corpus bounds", () => {
  assert.equal(MAX_ANIMATION_SQUARES, 1024);
  assert.equal(MAX_COUNT, 1024);
  assert.equal(MAX_CORPUS_SQUARES, 1024);
  assert.equal(AUTO_CANVAS_SQUARE_THRESHOLD, 324);

  const n = 1024;
  const k = 32;
  const squares: [number, number, number][] = Array.from({ length: n }, (_, index) => [
    (index % k) + 0.5,
    Math.floor(index / k) + 0.5,
    0,
  ]);
  const squareIds = Array.from({ length: n }, (_, index) => index + 1);
  const decoded = decodeAnimation({
    contract: ANIMATION_CONTRACT,
    name: "Exact 32x32 grid",
    n,
    duration_seconds: 2,
    palette: { hue: "identity", shade: "full-side-contact" },
    source: { seed: 0, records: [], configuration: { seed: 0, phases: [] } },
    reference: { best_known: k, proved_lower_bound: k },
    fair_reach: [],
    frames: [
      { t: 0, side: k, squares, square_ids: squareIds, feasible: true },
      { t: 1, side: k, squares, square_ids: squareIds, feasible: true },
    ],
  });
  assert.equal(decoded.n, 1024);
  assert.equal(decoded.frames[0]?.squares.length, 1024);

  assert.throws(
    () =>
      decodeAnimation({
        contract: ANIMATION_CONTRACT,
        name: "Too large",
        n: 1025,
        duration_seconds: 1,
        palette: { hue: "identity", shade: "full-side-contact" },
        source: { seed: 0, records: [], configuration: { seed: 0, phases: [] } },
        reference: { best_known: 33, proved_lower_bound: 32 },
        fair_reach: [],
        frames: [],
      }),
    /at most 1024/,
  );

  const controller = new PackController({ n: 1024, seed: 0 });
  const initial = controller.state();
  assert.equal(initial.snapshot.poses.length, 1024);
  assert.equal(initial.assessment.valid, true);
  assert.equal(initial.configuration.n, 1024);
});

test("procedural exact-grid frames expand deterministically in O(n) up to n=1024", () => {
  const fixture = baseFixtureCorpus();
  const shades = fixture.colour.shades[0];
  assert.ok(shades !== undefined);

  const expanded2 = expandProceduralGridFrame({ kind: "grid", k: 2, n: 2 }, shades);
  assert.equal(expanded2.side, 2);
  assert.deepEqual(expanded2.ident, [1, 2]);
  assert.deepEqual(expanded2.squares, [
    [0.5, 0.5, 0, shades[1], 3],
    [1.5, 0.5, 0, shades[1], 3],
  ]);

  const permuted = expandProceduralGridFrame(
    { kind: "grid", k: 2, n: 4, ident: [4, 2, 1, 3] },
    shades,
  );
  assert.deepEqual(permuted.ident, [4, 2, 1, 3]);
  assert.equal(permuted.squares.length, 4);
  assert.ok(permuted.squares.every((square) => square[4] === 4 && square[3] === shades[0]));

  const expanded1024 = expandProceduralGridFrame({ kind: "grid", k: 32, n: 1024 }, shades);
  assert.equal(expanded1024.side, 32);
  assert.equal(expanded1024.squares.length, 1024);
  assert.equal(expanded1024.ident[0], 1);
  assert.equal(expanded1024.ident[1023], 1024);
  assert.deepEqual(expanded1024.squares[0], [0.5, 0.5, 0, shades[0], 4]);
  assert.deepEqual(expanded1024.squares[1023], [31.5, 31.5, 0, shades[0], 4]);

  assert.throws(() => expandProceduralGridFrame({ kind: "grid", k: 31, n: 1024 }), /exceeds/);
});

test("sharded corpus loading handles n=1..1024 across shards, fetch verification, and disk check", async (context) => {
  const { index, shards } = buildShardedN1024Documents(1024);
  assert.equal(isCorpusIndex(index), true);
  const decodedIndex = decodeCorpusIndex(index);
  assert.equal(decodedIndex.shards.length, 3);
  assert.deepEqual(
    decodedIndex.shards.map(({ from, to }) => [from, to]),
    [
      [1, 324],
      [325, 600],
      [601, 1024],
    ],
  );

  const assembled = assembleShardedCorpus(
    decodedIndex,
    decodedIndex.shards.map((descriptor) => JSON.parse(shards.get(descriptor.path) ?? "null")),
  );
  const checked = checkCompleteCorpus(assembled);
  assert.equal(checked.n_max, 1024);
  assert.equal(checked.pairs.length, 1023);
  assert.equal(frameAt(checked, 1024).squares.length, 1024);
  assert.equal(frameAt(checked, 1024).side, 32);
  assert.throws(() => checkCompleteCorpus(assembled, 1025), /at most 1024/);

  // Published browser loader fetches corpus-index.json + all 3 shards with SHA-256 verification.
  const origin = "https://example.test";
  const indexUrl = new URL("/workbench/data/corpus-index.json", origin);
  const indexJson = JSON.stringify(index);
  context.mock.method(globalThis, "fetch", async (input: string | URL | Request) => {
    const href = input instanceof URL ? input.href : typeof input === "string" ? input : input.url;
    if (href === indexUrl.href) {
      return new Response(indexJson, { status: 200 });
    }
    const name = href.split("/").at(-1) ?? "";
    const shardBody = shards.get(name);
    if (shardBody !== undefined) {
      return new Response(shardBody, { status: 200 });
    }
    return new Response("missing", { status: 404 });
  });
  const loaded = await loadCorpus(indexUrl, origin);
  assert.equal(loaded.n_max, 1024);
  assert.equal(loaded.pairs.length, 1023);
  assert.deepEqual(frameAt(loaded, 1024), frameAt(checked, 1024));

  // Tampered shard bytes fail SHA-256 verification.
  const tampered = new Map(shards);
  tampered.set("corpus-shard-601-1024.json", `${shards.get("corpus-shard-601-1024.json") ?? ""} `);
  context.mock.method(globalThis, "fetch", async (input: string | URL | Request) => {
    const href = input instanceof URL ? input.href : typeof input === "string" ? input : input.url;
    if (href === indexUrl.href) {
      return new Response(indexJson, { status: 200 });
    }
    const name = href.split("/").at(-1) ?? "";
    const shardBody = tampered.get(name);
    return new Response(shardBody ?? "", { status: shardBody !== undefined ? 200 : 404 });
  });
  await assert.rejects(loadCorpus(indexUrl, origin), /SHA-256/);

  // Disk-based `readCorpus` + `checkCompleteCorpus` reads sharded corpus-index.json cleanly.
  const scratch = await mkdtemp(join(tmpdir(), "squares-workbench-sharded-1024-"));
  try {
    await writeFile(join(scratch, "corpus-index.json"), indexJson, "utf8");
    for (const [name, body] of shards) {
      await writeFile(join(scratch, name), body, "utf8");
    }
    const fromDisk = checkCompleteCorpus(await readCorpus(join(scratch, "corpus-index.json")));
    assert.equal(fromDisk.n_max, 1024);
    assert.equal(frameAt(fromDisk, 1024).squares.length, 1024);
  } finally {
    await rm(scratch, { recursive: true, force: true });
  }
});

test("sparse relations replace dense n*n masks and REL_EDGE_CAP cleanly up to n=1024", () => {
  // 1. Parity with dense Uint8Array (including asymmetric masks).
  const nSmall = 5;
  const asymmetric = new Uint8Array(nSmall * nSmall);
  asymmetric[0 * nSmall + 1] = 1;
  asymmetric[0 * nSmall + 4] = 1;
  asymmetric[2 * nSmall + 3] = 1;
  asymmetric[3 * nSmall + 2] = 1;
  const csrFromDense = createSparseRelationFromDense(nSmall, asymmetric);
  assert.deepEqual(sparseRelationToDense(csrFromDense), asymmetric);
  for (let i = 0; i < nSmall; i += 1) {
    for (let j = 0; j < nSmall; j += 1) {
      assert.equal(
        relationAllows(csrFromDense, nSmall, i, j),
        relationAllows(asymmetric, nSmall, i, j),
      );
    }
  }

  // 2. Group relation at n = 1024 in one block: 523,776 edges (> 60k old cap!) in < 16 KiB.
  const nLarge = 1024;
  const allOneGroup = new Array<number>(nLarge).fill(0);
  const groupRel = createSparseRelationFromGroups(nLarge, allOneGroup);
  validateRelationMask(groupRel, nLarge);
  assert.equal(groupRel.edgeCount, (nLarge * (nLarge - 1)) / 2);
  assert.equal(groupRel.edgeCount, 523_776);
  assert.ok(groupRel.byteLength < 16_384, `expected O(N) bytes, got ${groupRel.byteLength}`);
  assert.equal(groupRel.has(0, 1023), true);
  assert.equal(groupRel.has(500, 500), false);
  let streamedEdges = 0;
  forEachRelationEdge(groupRel, () => {
    streamedEdges += 1;
  });
  assert.equal(streamedEdges, 523_776);

  // structuredClone round-trip (used by PackController.state()).
  const clonedGroup = structuredClone(groupRel);
  validateRelationMask(clonedGroup, nLarge);
  assert.equal(relationAllows(clonedGroup, nLarge, 12, 999), true);
  assert.equal(relationAllows(clonedGroup, nLarge, 12, 12), false);

  // 3. CSR relation at n = 1024 with > 60,000 undirected edges.
  const csrEdges: number[] = [];
  for (let i = 0; i < nLarge; i += 1) {
    for (let step = 1; step <= 64 && i + step < nLarge; step += 1) {
      csrEdges.push(i, i + step);
    }
  }
  const csrLarge = createSparseRelationFromEdges(nLarge, csrEdges);
  validateRelationMask(csrLarge, nLarge);
  assert.ok(csrLarge.edgeCount > 60_000, `expected > 60,000 edges, got ${csrLarge.edgeCount}`);
  assert.equal(csrLarge.has(0, 64), true);
  assert.equal(csrLarge.has(0, 65), false);
  assert.equal(csrLarge.has(64, 0), true);
  const neighborsOfZero: number[] = [];
  forEachRelationNeighbor(csrLarge, 0, (neighbor) => neighborsOfZero.push(neighbor));
  assert.equal(neighborsOfZero.length, 64);
  assert.equal(neighborsOfZero[0], 1);
  assert.equal(neighborsOfZero[63], 64);

  const clonedCsr = structuredClone(csrLarge);
  validateRelationMask(clonedCsr, nLarge);
  assert.equal(relationAllows(clonedCsr, nLarge, 0, 64), true);
  assert.equal(relationAllows(clonedCsr, nLarge, 0, 65), false);

  // 4. Simulation kernel bit-for-bit parity between dense Uint8Array, CsrRelation, and GroupRelation.
  const initialSquares = [
    { x: 0.7, y: 0.7, angle: 0.1, size: 1 },
    { x: 2.0, y: 0.7, angle: 0.0, size: 1 },
    { x: 0.7, y: 2.0, angle: 0.2, size: 1 },
    { x: 2.0, y: 2.0, angle: 0.0, size: 1 },
  ];
  const initialBodies = initialSquares.map((pose, index) => ({
    members: [index],
    angle: pose.angle,
    target: { x: pose.x, y: pose.y, angle: pose.angle },
    torqueFactor: 0.15,
  }));
  const groupAssignments = [0, 0, 1, 1];
  const groupMask = createSparseRelationFromGroups(4, groupAssignments);
  const csrMask = createSparseRelationFromPairs(4, [
    [0, 1],
    [2, 3],
  ]);
  const denseMask = sparseRelationToDense(groupMask);
  const runWithMask = (mask: typeof denseMask | typeof csrMask | typeof groupMask) => {
    const state = createSimulationState({
      squares: initialSquares,
      bodies: initialBodies,
      container: { originX: 0, originY: 0, side: 3 },
      seed: 0,
      frequencyRange: [2.5, 4],
    });
    for (let step = 0; step < 5; step += 1) {
      advanceSimulation(state, {
        timestep: 1 / 120,
        container: { originX: 0, originY: 0, side: 3 },
        pairLaw: { rigidity: 0.15, repulsion: 2500, attraction: 20, range: 2.5 },
        wallLaw: { rigidity: 0.25, repulsion: 2500, attraction: 0, range: 0 },
        relatedMask: mask,
        baseCell: 1.5,
        contactDamping: 0,
        contactScale: 1,
        spring: { stiffness: 0, damping: 0, quarterTurn: false },
        forcing: { linear: 0, angular: 0, time: 0 },
        maxSpeed: 40,
        maxSpin: 20,
      });
    }
    return simulationSnapshot(state);
  };
  const denseOut = runWithMask(denseMask);
  assert.deepEqual(runWithMask(csrMask), denseOut);
  assert.deepEqual(runWithMask(groupMask), denseOut);

  // 5. Pack run with sparse GroupRelation at n = 16 and PackSearchConfiguration sparse decoding.
  const packConfig: PackConfiguration = {
    n: 16,
    seed: 1,
    effectiveSeed: 1,
    startKind: "grid",
    start: createGridPackStart(16),
    targets: null,
    reference: null,
    pairLaw: { rigidity: 0.15, repulsion: 2500, attraction: 10, range: 2 },
    wallLaw: { rigidity: 0.25, repulsion: 2500, attraction: 0, range: 0 },
    relatedMask: createSparseRelationFromGroups(16, new Array<number>(16).fill(0)),
    physics: {
      stepsPerSecond: 120,
      omega: 10,
      zeta: 0.85,
      contactDamping: 20,
      contactTorque: 0.15,
      jiggle: 0,
      jiggleTorque: 0,
      jiggleHz: [2.5, 4],
      maxSpeed: 40,
      maxSpin: 20,
      cell: 1.5,
    },
    anneal: { amplitude: 1, decayPower: 1.5, tau: 2, floor: 0.15 },
    growth: { on: false, rate: 0.05, rule: "constant" },
    container: {
      squeezeRate: 0.03,
      relaxRate: 0.03,
      squeezeTolerance: 0.004,
      jamTolerance: 0.06,
      minimumSide: 0.5,
    },
    stationarity: {
      linearSpeed: 1e-6,
      angularSpeed: 1e-6,
      forcingScale: 1e-6,
      window: 8,
      stop: false,
    },
  };
  const run = createPackRun(packConfig);
  advancePackRun(run, 1);
  assert.equal(run.steps, 1);

  const baseSearchConfig = {
    contract: "packing.squares:PackSearchConfiguration/v1",
    seed_base: 1,
    proposal: { kind: "grid" },
    reference: "none",
    targets: "none",
    pair_law: { rigidity: 0.15, repulsion: 2500, attraction: 10, range: 2 },
    wall_law: { rigidity: 0.25, repulsion: 2500, attraction: 0, range: 0 },
    physics: {
      steps_per_second: 120,
      omega: 10,
      zeta: 0.85,
      contact_damping: 20,
      contact_torque: 0.15,
      jiggle: 0,
      jiggle_torque: 0,
      jiggle_hz: [2.5, 4],
      max_speed: 40,
      max_spin: 20,
      cell: 1.5,
    },
    anneal: { amplitude: 0, decay_power: 1.5, tau: 2, floor: 0 },
    growth: { on: false, rate: 0.05, rule: "constant" },
    container: {
      squeeze_rate: 0,
      relax_rate: 0,
      squeeze_tolerance: 0.004,
      jam_tolerance: 0.06,
      minimum_side: 0.5,
    },
    stationarity: {
      linear_speed: 1e-6,
      angular_speed: 1e-6,
      forcing_scale: 1e-6,
      window: 2,
      stop: false,
    },
    repair: { kind: "resolve", tolerance: 1e-9 },
    objective: {
      kind: "absolute-side",
      state: "repaired",
      require_stationary: false,
    },
  };
  const decodedEdgesConfig = decodePackSearchConfiguration({
    ...baseSearchConfig,
    related_mask: { kind: "edges", edges: [0, 1, 1, 2] },
  });
  assert.deepEqual(decodedEdgesConfig.relatedMask, { kind: "edges", edges: [0, 1, 1, 2] });

  const decodedGroupsConfig = decodePackSearchConfiguration({
    ...baseSearchConfig,
    related_mask: { kind: "groups", group_of: [0, 0, 1, 1] },
  });
  assert.deepEqual(decodedGroupsConfig.relatedMask, { kind: "groups", groupOf: [0, 0, 1, 1] });
});

function createRecordingCanvas(cssWidth = 1056, cssHeight = 1056) {
  const counts = {
    setTransform: 0,
    clearRect: 0,
    fillRect: 0,
    strokeRect: 0,
    rotate: 0,
    moveTo: 0,
    lineTo: 0,
    stroke: 0,
    setLineDash: 0,
  };
  let lastWorldTransform: readonly number[] | null = null;
  const ctx: Canvas2DContextLike = {
    fillStyle: "",
    strokeStyle: "",
    lineWidth: 1,
    lineJoin: "miter",
    lineCap: "butt",
    globalAlpha: 1,
    save() {},
    restore() {},
    setTransform(a, b, c, d, e, f) {
      counts.setTransform += 1;
      if (d < 0) {
        lastWorldTransform = [a, b, c, d, e, f];
      }
    },
    clearRect() {
      counts.clearRect += 1;
    },
    translate() {},
    rotate() {
      counts.rotate += 1;
    },
    scale() {},
    fillRect() {
      counts.fillRect += 1;
    },
    strokeRect() {
      counts.strokeRect += 1;
    },
    beginPath() {},
    moveTo() {
      counts.moveTo += 1;
    },
    lineTo() {
      counts.lineTo += 1;
    },
    stroke() {
      counts.stroke += 1;
    },
    setLineDash() {
      counts.setLineDash += 1;
    },
  };
  const surface: CanvasSurfaceLike = {
    width: cssWidth,
    height: cssHeight,
    clientWidth: cssWidth,
    clientHeight: cssHeight,
    getContext(id: "2d") {
      return id === "2d" ? ctx : null;
    },
  };
  return { surface, counts, getLastWorldTransform: () => lastWorldTransform };
}

function createRecordingSvgTargets(count: number) {
  let writes = 0;
  const makeTarget = (): AttributeTarget => ({
    setAttribute() {
      writes += 1;
    },
  });
  const squares = new Map<number, { node: AttributeTarget; shape: AttributeTarget }>();
  for (let id = 1; id <= count; id += 1) {
    squares.set(id, { node: makeTarget(), shape: makeTarget() });
  }
  const targets: StageTargets = {
    svg: makeTarget(),
    containerRect: makeTarget(),
    squares,
    mark: makeTarget(),
    markShape: makeTarget(),
    links: makeTarget(),
    ghost: makeTarget(),
  };
  return { targets, getWrites: () => writes, resetWrites: () => (writes = 0) };
}

function buildPaintedScene(count: number): PaintedSceneFrame {
  const k = Math.ceil(Math.sqrt(count));
  const squares: SceneSquare[] = Array.from({ length: count }, (_, index) => ({
    index,
    identity: index + 1,
    x: (index % k) + 0.5,
    y: Math.floor(index / k) + 0.5,
    angleDegrees: index % 17 === 0 ? 22.5 : 0,
    scale: 1,
    opacity: 1,
  }));
  const fills = squares.map((_, index) => (index % 2 === 0 ? "#257260" : "#36816e"));
  return {
    scene: {
      pairIndex: 0,
      n: count,
      containerSide: k,
      viewBox: { x: -1, y: -(k + 1), size: k + 2 },
      squares,
      motion: "packing-snapshot",
      presentation: {
        drain: 0,
        newTint: 0,
        resting: 1,
        homeward: 0,
        linksOpacity: 0.8,
        ghostOpacity: 0.5,
        mark: {
          x: 0.5,
          y: 0.5,
          angleDegrees: 0,
          scale: 1,
          opacity: 1,
          strokeWidth: 4,
        },
      },
    },
    fills,
  };
}

test("Canvas 2D StageRenderer renders n=1024 with DPR scaling, zero SVG churn, and lossless SVG export", () => {
  assert.equal(resolveStageRenderMode("auto", 324), "svg");
  assert.equal(resolveStageRenderMode("auto", 325), "canvas");
  assert.equal(resolveStageRenderMode("auto", 1024), "canvas");
  assert.equal(resolveStageRenderMode("svg", 1024), "svg");
  assert.equal(resolveStageRenderMode("canvas", 4), "canvas");

  const frame1024 = buildPaintedScene(1024);
  const frame324 = buildPaintedScene(324);
  const overlay: SceneOverlay = {
    lines: [
      { x1: 0.5, y1: 0.5, x2: 1.5, y2: 0.5, kind: "correspondence" },
      { x1: 1.5, y1: 0.5, x2: 2.5, y2: 0.5, kind: "relation-met" },
      { x1: 2.5, y1: 0.5, x2: 3.5, y2: 0.5, kind: "relation-unmet" },
    ],
    ghost: { x: 1.5, y: 1.5, angleDegrees: 15, opacity: 0.8 },
  };

  const recorder = createRecordingCanvas(1056, 1056);
  const canvasRenderer = new CanvasStageRenderer(recorder.surface, {
    devicePixelRatio: 2,
  });
  const receipt = canvasRenderer.render(frame1024, overlay);
  assert.equal(receipt.mode, "canvas");
  assert.equal(receipt.squareCount, 1024);
  assert.equal(receipt.drawnSquares, 1024);
  assert.equal(receipt.drawnLines, 3);
  assert.equal(receipt.pixelWidth, 2112);
  assert.equal(receipt.pixelHeight, 2112);
  assert.equal(recorder.surface.width, 2112);
  assert.equal(recorder.surface.height, 2112);
  assert.equal(recorder.counts.fillRect, 1024);
  // Container + 1024 squares + ghost + mark = 1027 strokeRect calls.
  assert.equal(recorder.counts.strokeRect, 1027);
  // 61 tilted squares (0, 17, 34, ..., 1020) + 1 tilted ghost = 62 rotate calls.
  assert.equal(recorder.counts.rotate, 62);
  assert.equal(recorder.counts.stroke, 3);
  const worldTransform = recorder.getLastWorldTransform();
  assert.ok(
    worldTransform !== null && (worldTransform[0] ?? 0) > 0 && (worldTransform[3] ?? 0) < 0,
  );

  // Dual-backend StageRenderer in "auto" mode: SVG for <= 324, Canvas for 1024 with zero SVG writes.
  const svgRec = createRecordingSvgTargets(324);
  const canvasRec2 = createRecordingCanvas(1056, 1056);
  const modeHistory: string[] = [];
  const stage = new StageRenderer({
    svgTargets: svgRec.targets,
    canvas: canvasRec2.surface,
    renderMode: "auto",
    onModeChange: (mode) => modeHistory.push(mode),
  });

  assert.equal(stage.render(frame324), "svg");
  assert.ok(svgRec.getWrites() > 0);
  assert.equal(canvasRec2.counts.fillRect, 0);

  svgRec.resetWrites();
  assert.equal(stage.render(frame1024, overlay), "canvas");
  assert.equal(svgRec.getWrites(), 0, "Canvas mode must cause zero SVG DOM writes at n=1024");
  assert.equal(canvasRec2.counts.fillRect, 1024);
  assert.deepEqual(modeHistory, ["canvas"]);
  assert.equal(stage.lastCanvasReceipt()?.drawnSquares, 1024);

  // Lossless SVG export works identically even while live mode is Canvas at n = 1024.
  const exported = stage.exportSvg(frame1024);
  assert.equal(exported, sceneSvg(frame1024));
  assert.match(exported, /aria-label="Packing illustration for n = 1024"/);
  assert.match(exported, /data-identity="1024"/);
});
