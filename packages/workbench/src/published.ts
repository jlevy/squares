// Input-independent application startup: load and validate the published corpus before
// starting the application. The offline candidate continues to carry its own corpus.
import {
  assembleShardedCorpus,
  type Corpus,
  type CorpusShardDescriptor,
  decodeCorpus,
  decodeCorpusIndex,
  isCorpusIndex,
} from "./data/corpus.ts";

export interface CorpusGlobal {
  __SQUARES_CORPUS__?: Corpus | undefined;
}

async function sha256Hex(bytes: ArrayBuffer): Promise<string> {
  const subtle = globalThis.crypto?.subtle;
  if (subtle === undefined) {
    throw new Error("SHA-256 verification requires WebCrypto support.");
  }
  const digest = await subtle.digest("SHA-256", bytes);
  return Array.from(new Uint8Array(digest), (byte) => byte.toString(16).padStart(2, "0")).join("");
}

async function fetchShard(
  descriptor: CorpusShardDescriptor,
  indexUrl: URL,
  origin: string,
): Promise<unknown> {
  const shardUrl = new URL(descriptor.path, indexUrl);
  if (shardUrl.origin !== origin) {
    throw new Error("The packing data must be served by this site.");
  }
  const response = await fetch(shardUrl);
  if (!response.ok) {
    throw new Error(
      `Packing data shard ${descriptor.path} request failed (HTTP ${response.status}).`,
    );
  }
  if (descriptor.sha256 !== undefined) {
    const bytes = await response.arrayBuffer();
    const actual = await sha256Hex(bytes);
    if (actual !== descriptor.sha256) {
      throw new Error(`Packing data shard ${descriptor.path} failed its SHA-256 check.`);
    }
    return JSON.parse(new TextDecoder().decode(bytes)) as unknown;
  }
  return (await response.json()) as unknown;
}

export async function loadCorpus(url: URL, origin = location.origin): Promise<Corpus> {
  if (url.origin !== origin) {
    throw new Error("The packing data must be served by this site.");
  }
  const response = await fetch(url);
  if (!response.ok) {
    throw new Error(`Packing data request failed (HTTP ${response.status}).`);
  }
  const payload: unknown = await response.json();
  if (isCorpusIndex(payload)) {
    const index = decodeCorpusIndex(payload);
    const shards = await Promise.all(
      index.shards.map((descriptor) => fetchShard(descriptor, url, origin)),
    );
    return assembleShardedCorpus(index, shards);
  }
  return decodeCorpus(payload);
}

export function attachCorpusHandoff(
  island: Pick<Node, "textContent">,
  data: Corpus,
  host: CorpusGlobal = globalThis as CorpusGlobal,
): void {
  host.__SQUARES_CORPUS__ = data;
  // Keep `#atlas-data.textContent` readable on demand for diagnostic probes without
  // serializing the decoded corpus back into DOM text during startup.
  let serialized: string | null = null;
  Object.defineProperty(island, "textContent", {
    configurable: true,
    enumerable: true,
    get() {
      serialized ??= JSON.stringify(data);
      return serialized;
    },
  });
}

export async function startPublished(): Promise<void> {
  const island = document.getElementById("atlas-data");
  const source = island?.getAttribute("data-src");
  const application = island?.getAttribute("data-application-src");
  if (!island || !source || !application) {
    throw new Error("The workbench is missing its startup manifest.");
  }
  const data = await loadCorpus(new URL(source, document.baseURI));
  attachCorpusHandoff(island, data);
  const script = document.createElement("script");
  const scriptUrl = new URL(application, document.baseURI);
  if (scriptUrl.origin !== location.origin) {
    throw new Error("The application must be served by this site.");
  }
  script.src = scriptUrl.href;
  await new Promise<void>((resolve, reject) => {
    script.onload = () => resolve();
    script.onerror = () => reject(new Error("The workbench application could not be loaded."));
    document.body.append(script);
  });
  document.getElementById("workbench-startup")?.remove();
}

if (typeof document !== "undefined") {
  void startPublished().catch((error: unknown) => {
    const message = error instanceof Error ? error.message : String(error);
    const status = document.getElementById("workbench-startup");
    if (status) {
      status.setAttribute("role", "alert");
      status.textContent = `Unable to open the workbench. ${message} Reload the page to try again.`;
    }
  });
}
