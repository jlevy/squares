import { createHash } from "node:crypto";
import { readFile } from "node:fs/promises";
import { dirname, isAbsolute, relative, resolve } from "node:path";
import {
  assembleShardedCorpus,
  type Corpus,
  decodeCorpus,
  decodeCorpusIndex,
  isCorpusIndex,
} from "../src/data/corpus.ts";

const DATA_BLOCK = /<script\s+id="atlas-data"\s+type="application\/json">([\s\S]*?)<\/script>/g;

/** Read the versioned workbench corpus from a generated candidate page. */
export function candidateCorpus(page: string): unknown {
  const blocks = [...page.matchAll(DATA_BLOCK)];
  if (blocks.length !== 1 || blocks[0]?.[1] === undefined) {
    throw new RangeError("candidate page must contain exactly one atlas-data JSON block");
  }
  return JSON.parse(blocks[0][1]);
}

async function resolveCorpusDocument(raw: unknown, baseDir: string): Promise<unknown> {
  if (!isCorpusIndex(raw)) {
    return raw;
  }
  const index = decodeCorpusIndex(raw);
  const root = resolve(baseDir);
  const shardPayloads = await Promise.all(
    index.shards.map(async (descriptor) => {
      const shardPath = resolve(root, descriptor.path);
      const rel = relative(root, shardPath);
      if (rel === "" || rel.startsWith("..") || isAbsolute(rel)) {
        throw new RangeError(`corpus shard path escapes index directory: ${descriptor.path}`);
      }
      const bytes = await readFile(shardPath);
      if (
        descriptor.sha256 !== undefined &&
        createHash("sha256").update(bytes).digest("hex") !== descriptor.sha256
      ) {
        throw new RangeError(`corpus shard ${descriptor.path} does not match its sha256 digest`);
      }
      return JSON.parse(bytes.toString("utf8")) as unknown;
    }),
  );
  return assembleShardedCorpus(index, shardPayloads);
}

/** Read offline HTML, published HTML with hashed local data, or a corpus (or shard index) JSON file. */
export async function readCorpus(path: string): Promise<unknown> {
  const source = await readFile(path, "utf8");
  if (source.trimStart().startsWith("{")) {
    return resolveCorpusDocument(JSON.parse(source), dirname(resolve(path)));
  }
  const linked = source.match(
    /<script\s+id="atlas-data"\s+type="application\/json"[^>]*data-src="([^"]+)"/,
  );
  if (linked === null) {
    return candidateCorpus(source);
  }
  const name = linked[1] ?? "";
  const digest = /^data\/corpus(?:-index)?\.([0-9a-f]{16})\.json$/.exec(name)?.[1];
  if (digest === undefined) {
    throw new RangeError("published corpus must use a local content-addressed data URL");
  }
  const dataPath = resolve(dirname(path), name);
  const data = await readFile(dataPath);
  if (createHash("sha256").update(data).digest("hex").slice(0, 16) !== digest) {
    throw new RangeError("published corpus does not match its content-addressed name");
  }
  return resolveCorpusDocument(JSON.parse(data.toString("utf8")), dirname(dataPath));
}

export const MAX_CORPUS_SQUARES = 1024;

/** Require a complete, ordered catalogue after the ordinary schema decoder succeeds. */
export function checkCompleteCorpus(value: unknown, expectedMaximum?: number): Corpus {
  const corpus = decodeCorpus(value);
  const targetMaximum = expectedMaximum ?? corpus.n_max;
  if (
    !Number.isSafeInteger(targetMaximum) ||
    targetMaximum < 1 ||
    targetMaximum > MAX_CORPUS_SQUARES
  ) {
    throw new RangeError(
      `candidate corpus supports at most ${MAX_CORPUS_SQUARES} squares (got ${targetMaximum})`,
    );
  }
  const frames = Object.keys(corpus.frames)
    .map(Number)
    .sort((a, b) => a - b);
  const pairs = corpus.pairs.map(({ n }) => n);
  const expectedFrames = Array.from({ length: targetMaximum }, (_, index) => index + 1);
  const expectedPairs = expectedFrames.slice(0, -1);
  if (
    corpus.n_max !== targetMaximum ||
    frames.length !== targetMaximum ||
    !frames.every((n, index) => n === expectedFrames[index]) ||
    pairs.length !== targetMaximum - 1 ||
    !pairs.every((n, index) => n === expectedPairs[index])
  ) {
    throw new RangeError(
      `candidate corpus must contain frames 1..${targetMaximum} and every transition`,
    );
  }
  return corpus;
}

const invokedPath = process.argv[1];
if (invokedPath !== undefined && import.meta.filename === resolve(invokedPath)) {
  const candidate = process.argv[2];
  if (candidate === undefined) {
    throw new Error("usage: check-candidate-corpus.ts CANDIDATE_HTML");
  }
  checkCompleteCorpus(await readCorpus(candidate));
}
