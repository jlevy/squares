/**
 * Compact sparse relationship graphs for pair-attraction masking.
 *
 * Dense n × n `Uint8Array` masks cost 1 MiB per pair at n = 1024 and forced a 60,000-edge cap on
 * block cliques. Two representations replace them without breaking legacy `Uint8Array` callers:
 * - `CsrRelation` (`kind: "csr"`): sorted Compressed Sparse Row adjacency in O(N + E) bytes,
 *   allocation-free binary search on `has(i, j)`.
 * - `GroupRelation` (`kind: "groups"`): block-partition equivalence relation in O(N) bytes,
 *   O(1) `has(i, j)`, exact clique edge counts with no edge cap (523,776 edges for one block of
 *   1024 squares in ~12 KiB).
 *
 * Both store only structured-cloneable own fields so `structuredClone(configuration)` succeeds.
 */

export interface CsrRelationData {
  readonly kind: "csr";
  readonly nodeCount: number;
  readonly edgeCount: number;
  readonly offsets: Uint32Array;
  readonly neighbors: Uint32Array;
}

export interface GroupRelationData {
  readonly kind: "groups";
  readonly nodeCount: number;
  readonly edgeCount: number;
  readonly groupOf: Int32Array;
  readonly groupOffsets: Uint32Array;
  readonly groupMembers: Uint32Array;
}

export type SparseRelationData = CsrRelationData | GroupRelationData;

export interface SparseRelationMethods {
  readonly byteLength: number;
  has(first: number, second: number): boolean;
  forEachNeighbor(node: number, visit: (neighbor: number) => void): void;
  forEachEdge(visit: (first: number, second: number) => void): void;
  clone(): SparseRelation;
}

export type SparseRelation = (CsrRelationData | GroupRelationData) & SparseRelationMethods;

/**
 * Attraction filter accepted by simulation kernel, trajectory, and Pack.
 * `null` or omitted means every pair may attract (`general` relationship).
 */
export type RelationMask = SparseRelation | SparseRelationData | Uint8Array;

function assertNodeCount(nodeCount: number): void {
  if (!Number.isSafeInteger(nodeCount) || nodeCount < 0) {
    throw new RangeError("relation nodeCount must be a nonnegative safe integer");
  }
}

function csrHas(data: CsrRelationData, first: number, second: number): boolean {
  if (first < 0 || second < 0 || first >= data.nodeCount || second >= data.nodeCount) {
    return false;
  }
  let low = data.offsets[first] ?? 0;
  let high = (data.offsets[first + 1] ?? 0) - 1;
  const neighbors = data.neighbors;
  while (low <= high) {
    const mid = (low + high) >>> 1;
    const candidate = neighbors[mid] ?? 0;
    if (candidate === second) {
      return true;
    }
    if (candidate < second) {
      low = mid + 1;
    } else {
      high = mid - 1;
    }
  }
  return false;
}

function groupHas(data: GroupRelationData, first: number, second: number): boolean {
  if (
    first === second ||
    first < 0 ||
    second < 0 ||
    first >= data.nodeCount ||
    second >= data.nodeCount
  ) {
    return false;
  }
  const group = data.groupOf[first] ?? -1;
  return group >= 0 && group === (data.groupOf[second] ?? -1);
}

function csrForEachNeighbor(
  data: CsrRelationData,
  node: number,
  visit: (neighbor: number) => void,
): void {
  if (node < 0 || node >= data.nodeCount) {
    return;
  }
  const start = data.offsets[node] ?? 0;
  const end = data.offsets[node + 1] ?? 0;
  const neighbors = data.neighbors;
  for (let index = start; index < end; index++) {
    const neighbor = neighbors[index];
    if (neighbor !== undefined) {
      visit(neighbor);
    }
  }
}

function groupForEachNeighbor(
  data: GroupRelationData,
  node: number,
  visit: (neighbor: number) => void,
): void {
  if (node < 0 || node >= data.nodeCount) {
    return;
  }
  const group = data.groupOf[node] ?? -1;
  if (group < 0) {
    return;
  }
  const start = data.groupOffsets[group] ?? 0;
  const end = data.groupOffsets[group + 1] ?? 0;
  const members = data.groupMembers;
  for (let index = start; index < end; index++) {
    const member = members[index];
    if (member !== undefined && member !== node) {
      visit(member);
    }
  }
}

function csrForEachEdge(
  data: CsrRelationData,
  visit: (first: number, second: number) => void,
): void {
  const offsets = data.offsets;
  const neighbors = data.neighbors;
  for (let first = 0; first < data.nodeCount; first++) {
    const start = offsets[first] ?? 0;
    const end = offsets[first + 1] ?? 0;
    for (let index = start; index < end; index++) {
      const second = neighbors[index];
      if (second !== undefined && second > first) {
        visit(first, second);
      }
    }
  }
}

function groupForEachEdge(
  data: GroupRelationData,
  visit: (first: number, second: number) => void,
): void {
  const groupCount = data.groupOffsets.length > 0 ? data.groupOffsets.length - 1 : 0;
  const offsets = data.groupOffsets;
  const members = data.groupMembers;
  for (let group = 0; group < groupCount; group++) {
    const start = offsets[group] ?? 0;
    const end = offsets[group + 1] ?? 0;
    for (let a = start; a < end; a++) {
      const first = members[a];
      if (first === undefined) {
        continue;
      }
      for (let b = a + 1; b < end; b++) {
        const second = members[b];
        if (second !== undefined) {
          visit(first, second);
        }
      }
    }
  }
}

export class CsrRelation implements CsrRelationData, SparseRelationMethods {
  readonly kind = "csr" as const;
  readonly nodeCount: number;
  readonly edgeCount: number;
  readonly offsets: Uint32Array;
  readonly neighbors: Uint32Array;

  constructor(nodeCount: number, edgeCount: number, offsets: Uint32Array, neighbors: Uint32Array) {
    assertNodeCount(nodeCount);
    if (offsets.length !== nodeCount + 1) {
      throw new RangeError("CSR offsets length must be nodeCount + 1");
    }
    this.nodeCount = nodeCount;
    this.edgeCount = edgeCount;
    this.offsets = offsets;
    this.neighbors = neighbors;
  }

  get byteLength(): number {
    return this.offsets.byteLength + this.neighbors.byteLength;
  }

  has(first: number, second: number): boolean {
    return csrHas(this, first, second);
  }

  forEachNeighbor(node: number, visit: (neighbor: number) => void): void {
    csrForEachNeighbor(this, node, visit);
  }

  forEachEdge(visit: (first: number, second: number) => void): void {
    csrForEachEdge(this, visit);
  }

  clone(): CsrRelation {
    return new CsrRelation(
      this.nodeCount,
      this.edgeCount,
      this.offsets.slice(),
      this.neighbors.slice(),
    );
  }
}

export class GroupRelation implements GroupRelationData, SparseRelationMethods {
  readonly kind = "groups" as const;
  readonly nodeCount: number;
  readonly edgeCount: number;
  readonly groupOf: Int32Array;
  readonly groupOffsets: Uint32Array;
  readonly groupMembers: Uint32Array;

  constructor(
    nodeCount: number,
    edgeCount: number,
    groupOf: Int32Array,
    groupOffsets: Uint32Array,
    groupMembers: Uint32Array,
  ) {
    assertNodeCount(nodeCount);
    if (groupOf.length !== nodeCount) {
      throw new RangeError("group relation membership length must match nodeCount");
    }
    this.nodeCount = nodeCount;
    this.edgeCount = edgeCount;
    this.groupOf = groupOf;
    this.groupOffsets = groupOffsets;
    this.groupMembers = groupMembers;
  }

  get byteLength(): number {
    return this.groupOf.byteLength + this.groupOffsets.byteLength + this.groupMembers.byteLength;
  }

  has(first: number, second: number): boolean {
    return groupHas(this, first, second);
  }

  forEachNeighbor(node: number, visit: (neighbor: number) => void): void {
    groupForEachNeighbor(this, node, visit);
  }

  forEachEdge(visit: (first: number, second: number) => void): void {
    groupForEachEdge(this, visit);
  }

  clone(): GroupRelation {
    return new GroupRelation(
      this.nodeCount,
      this.edgeCount,
      this.groupOf.slice(),
      this.groupOffsets.slice(),
      this.groupMembers.slice(),
    );
  }
}

export function isSparseRelationData(value: unknown): value is SparseRelationData {
  if (value === null || typeof value !== "object" || value instanceof Uint8Array) {
    return false;
  }
  const candidate = value as Partial<SparseRelationData>;
  if (candidate.kind === "csr") {
    return (
      typeof candidate.nodeCount === "number" &&
      typeof candidate.edgeCount === "number" &&
      candidate.offsets instanceof Uint32Array &&
      candidate.neighbors instanceof Uint32Array
    );
  }
  if (candidate.kind === "groups") {
    return (
      typeof candidate.nodeCount === "number" &&
      typeof candidate.edgeCount === "number" &&
      candidate.groupOf instanceof Int32Array &&
      candidate.groupOffsets instanceof Uint32Array &&
      candidate.groupMembers instanceof Uint32Array
    );
  }
  return false;
}

/** Build a symmetric, deduplicated CSR relation from flat undirected index pairs `[a0, b0, ...]`. */
export function createSparseRelationFromEdges(
  nodeCount: number,
  flatEdges: ArrayLike<number>,
): CsrRelation {
  assertNodeCount(nodeCount);
  const degrees = new Uint32Array(nodeCount);
  const limit = flatEdges.length - (flatEdges.length % 2);
  let rawEntries = 0;
  for (let index = 0; index < limit; index += 2) {
    const a = flatEdges[index] ?? -1;
    const b = flatEdges[index + 1] ?? -1;
    if (
      !Number.isSafeInteger(a) ||
      !Number.isSafeInteger(b) ||
      a < 0 ||
      b < 0 ||
      a >= nodeCount ||
      b >= nodeCount ||
      a === b
    ) {
      continue;
    }
    degrees[a] = (degrees[a] ?? 0) + 1;
    degrees[b] = (degrees[b] ?? 0) + 1;
    rawEntries += 2;
  }
  const rawOffsets = new Uint32Array(nodeCount + 1);
  for (let node = 0; node < nodeCount; node++) {
    rawOffsets[node + 1] = (rawOffsets[node] ?? 0) + (degrees[node] ?? 0);
  }
  const cursor = rawOffsets.slice(0, nodeCount);
  const rawNeighbors = new Uint32Array(rawEntries);
  for (let index = 0; index < limit; index += 2) {
    const a = flatEdges[index] ?? -1;
    const b = flatEdges[index + 1] ?? -1;
    if (
      !Number.isSafeInteger(a) ||
      !Number.isSafeInteger(b) ||
      a < 0 ||
      b < 0 ||
      a >= nodeCount ||
      b >= nodeCount ||
      a === b
    ) {
      continue;
    }
    const posA = cursor[a] ?? 0;
    rawNeighbors[posA] = b;
    cursor[a] = posA + 1;
    const posB = cursor[b] ?? 0;
    rawNeighbors[posB] = a;
    cursor[b] = posB + 1;
  }

  // Sort each row in-place and compact away duplicate edges.
  const offsets = new Uint32Array(nodeCount + 1);
  let write = 0;
  let uniqueUndirectedEdges = 0;
  for (let node = 0; node < nodeCount; node++) {
    const start = rawOffsets[node] ?? 0;
    const end = rawOffsets[node + 1] ?? 0;
    if (end > start + 1) {
      rawNeighbors.subarray(start, end).sort();
    }
    let previous = -1;
    for (let pos = start; pos < end; pos++) {
      const neighbor = rawNeighbors[pos] ?? 0;
      if (neighbor !== previous) {
        rawNeighbors[write++] = neighbor;
        if (neighbor > node) {
          uniqueUndirectedEdges += 1;
        }
        previous = neighbor;
      }
    }
    offsets[node + 1] = write;
  }
  const neighbors = write === rawNeighbors.length ? rawNeighbors : rawNeighbors.slice(0, write);
  return new CsrRelation(nodeCount, uniqueUndirectedEdges, offsets, neighbors);
}

/** Build a symmetric CSR relation from an iterable of `[first, second]` index pairs. */
export function createSparseRelationFromPairs(
  nodeCount: number,
  pairs: Iterable<readonly [number, number]>,
): CsrRelation {
  const flat: number[] = [];
  for (const [first, second] of pairs) {
    flat.push(first, second);
  }
  return createSparseRelationFromEdges(nodeCount, flat);
}

/**
 * Build an O(N)-memory equivalence relation from per-node group IDs (negative means ungrouped).
 * Two distinct nodes attract iff they share the same nonnegative group ID.
 */
export function createSparseRelationFromGroups(
  nodeCount: number,
  groupOfInput: ArrayLike<number>,
): GroupRelation {
  assertNodeCount(nodeCount);
  const normalizedGroupOf = new Int32Array(nodeCount);
  normalizedGroupOf.fill(-1);
  const idMap = new Map<number, number>();
  const counts: number[] = [];
  const limit = Math.min(nodeCount, groupOfInput.length);
  for (let node = 0; node < limit; node++) {
    const raw = groupOfInput[node];
    if (raw === undefined || !Number.isSafeInteger(raw) || raw < 0) {
      continue;
    }
    let denseId = idMap.get(raw);
    if (denseId === undefined) {
      denseId = counts.length;
      idMap.set(raw, denseId);
      counts.push(0);
    }
    normalizedGroupOf[node] = denseId;
    counts[denseId] = (counts[denseId] ?? 0) + 1;
  }
  const groupCount = counts.length;
  const groupOffsets = new Uint32Array(groupCount + 1);
  let edgeCount = 0;
  for (let group = 0; group < groupCount; group++) {
    const size = counts[group] ?? 0;
    groupOffsets[group + 1] = (groupOffsets[group] ?? 0) + size;
    edgeCount += (size * (size - 1)) / 2;
  }
  const groupedTotal = groupOffsets[groupCount] ?? 0;
  const groupMembers = new Uint32Array(groupedTotal);
  const cursor = groupOffsets.slice(0, groupCount);
  for (let node = 0; node < nodeCount; node++) {
    const group = normalizedGroupOf[node] ?? -1;
    if (group < 0) {
      continue;
    }
    const pos = cursor[group] ?? 0;
    groupMembers[pos] = node;
    cursor[group] = pos + 1;
  }
  return new GroupRelation(nodeCount, edgeCount, normalizedGroupOf, groupOffsets, groupMembers);
}

/**
 * Convert a legacy dense row-major n × n mask into a compact CSR relation.
 * Preserves exact `(i, j)` entries (including asymmetric masks).
 */
export function createSparseRelationFromDense(
  nodeCount: number,
  dense: ArrayLike<number>,
): CsrRelation {
  assertNodeCount(nodeCount);
  if (dense.length !== nodeCount * nodeCount) {
    throw new RangeError("dense relationship mask must be n by n");
  }
  const offsets = new Uint32Array(nodeCount + 1);
  let totalEntries = 0;
  for (let row = 0; row < nodeCount; row++) {
    const base = row * nodeCount;
    for (let col = 0; col < nodeCount; col++) {
      if ((dense[base + col] ?? 0) !== 0) {
        totalEntries += 1;
      }
    }
    offsets[row + 1] = totalEntries;
  }
  const neighbors = new Uint32Array(totalEntries);
  let write = 0;
  let upperCount = 0;
  let symmetric = true;
  for (let row = 0; row < nodeCount; row++) {
    const base = row * nodeCount;
    for (let col = 0; col < nodeCount; col++) {
      const value = (dense[base + col] ?? 0) !== 0;
      if (value) {
        neighbors[write++] = col;
        if (col > row) {
          upperCount += 1;
        }
        if ((dense[col * nodeCount + row] ?? 0) === 0) {
          symmetric = false;
        }
      }
    }
  }
  const edgeCount = symmetric ? upperCount : totalEntries;
  return new CsrRelation(nodeCount, edgeCount, offsets, neighbors);
}

/** Validate either a legacy dense `Uint8Array` mask or a sparse relation against `nodeCount`. */
export function validateRelationMask(
  mask: RelationMask | null | undefined,
  nodeCount: number,
  label = "relationship mask",
): void {
  if (mask === undefined || mask === null) {
    return;
  }
  if (mask instanceof Uint8Array) {
    if (mask.length !== nodeCount * nodeCount) {
      throw new RangeError(`${label} must be n by n`);
    }
    return;
  }
  if (!isSparseRelationData(mask)) {
    throw new TypeError(`${label} must be a sparse relation or n by n Uint8Array`);
  }
  if (mask.nodeCount !== nodeCount) {
    throw new RangeError(`${label} node count must match ${nodeCount}`);
  }
  if (mask.kind === "csr") {
    if (mask.offsets.length !== nodeCount + 1) {
      throw new RangeError(`${label} CSR offsets must have length ${nodeCount + 1}`);
    }
    const lastOffset = mask.offsets[nodeCount] ?? 0;
    if (lastOffset !== mask.neighbors.length) {
      throw new RangeError(`${label} CSR offsets do not match neighbor buffer length`);
    }
  } else if (mask.groupOf.length !== nodeCount) {
    throw new RangeError(`${label} group membership must have length ${nodeCount}`);
  }
}

/** Allocation-free pair lookup supporting `null`, legacy `Uint8Array`, and sparse relations. */
export function relationAllows(
  mask: RelationMask | null | undefined,
  nodeCount: number,
  first: number,
  second: number,
): boolean {
  if (mask === undefined || mask === null) {
    return true;
  }
  if (mask instanceof Uint8Array) {
    return (mask[first * nodeCount + second] ?? 0) !== 0;
  }
  if (mask.kind === "groups") {
    return groupHas(mask, first, second);
  }
  return csrHas(mask, first, second);
}

/** Iterate every neighbor of `node` in a sparse relation (or dense mask). */
export function forEachRelationNeighbor(
  mask: RelationMask,
  node: number,
  visit: (neighbor: number) => void,
): void {
  if (mask instanceof Uint8Array) {
    const n = Math.round(Math.sqrt(mask.length));
    if (node < 0 || node >= n) {
      return;
    }
    const base = node * n;
    for (let col = 0; col < n; col++) {
      if ((mask[base + col] ?? 0) !== 0) {
        visit(col);
      }
    }
    return;
  }
  if (mask.kind === "groups") {
    groupForEachNeighbor(mask, node, visit);
  } else {
    csrForEachNeighbor(mask, node, visit);
  }
}

/** Iterate every undirected pair `(first < second)` in a sparse relation (or dense mask). */
export function forEachRelationEdge(
  mask: RelationMask,
  visit: (first: number, second: number) => void,
): void {
  if (mask instanceof Uint8Array) {
    const n = Math.round(Math.sqrt(mask.length));
    for (let first = 0; first < n; first++) {
      const base = first * n;
      for (let second = first + 1; second < n; second++) {
        if ((mask[base + second] ?? 0) !== 0) {
          visit(first, second);
        }
      }
    }
    return;
  }
  if (mask.kind === "groups") {
    groupForEachEdge(mask, visit);
  } else {
    csrForEachEdge(mask, visit);
  }
}

/** Deep-copy any relation mask and rehydrate plain structured-cloned sparse data. */
export function cloneRelationMask(mask: RelationMask | null): RelationMask | null {
  if (mask === null) {
    return null;
  }
  if (mask instanceof Uint8Array) {
    return mask.slice();
  }
  if (mask.kind === "groups") {
    return new GroupRelation(
      mask.nodeCount,
      mask.edgeCount,
      mask.groupOf.slice(),
      mask.groupOffsets.slice(),
      mask.groupMembers.slice(),
    );
  }
  return new CsrRelation(
    mask.nodeCount,
    mask.edgeCount,
    mask.offsets.slice(),
    mask.neighbors.slice(),
  );
}

/** Materialize a dense row-major n × n mask for testing parity against legacy masks. */
export function sparseRelationToDense(relation: SparseRelationData): Uint8Array {
  const n = relation.nodeCount;
  const dense = new Uint8Array(n * n);
  for (let row = 0; row < n; row++) {
    const base = row * n;
    forEachRelationNeighbor(relation, row, (col) => {
      dense[base + col] = 1;
    });
  }
  return dense;
}

export const relationGraph = Object.freeze({
  CsrRelation,
  GroupRelation,
  isSparseRelationData,
  createSparseRelationFromEdges,
  createSparseRelationFromPairs,
  createSparseRelationFromGroups,
  createSparseRelationFromDense,
  validateRelationMask,
  relationAllows,
  forEachRelationNeighbor,
  forEachRelationEdge,
  cloneRelationMask,
  sparseRelationToDense,
});
