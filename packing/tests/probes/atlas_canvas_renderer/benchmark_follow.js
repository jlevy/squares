// Benchmark real Chromium scroll-follow frames across the full runway for current maxN.
async (/** @type {{ steps?: number }} */ options) => {
  const block = document.querySelector("[data-atlas-grid]");
  const controller = block instanceof HTMLElement ? block.atlasCanvas : undefined;
  if (controller === undefined) {
    throw new Error("atlas canvas not mounted");
  }
  const steps = options.steps ?? 45;

  // Reset to page top and let initial frame settle.
  window.scrollTo({ top: 0, behavior: "instant" });
  await new Promise((resolve) => {
    requestAnimationFrame(() => {
      requestAnimationFrame(resolve);
    });
  });

  const maxScroll = Math.max(1, document.documentElement.scrollHeight - window.innerHeight);
  /** @type {number[]} */
  const workMs = [];
  /** @type {number[]} */
  const frameDeltas = [];
  /** @type {number[]} */
  const zooms = [];
  /** @type {number[]} */
  const visibleCounts = [];

  let prevTs = performance.now();
  for (let i = 1; i <= steps; i += 1) {
    const targetY = Math.round((maxScroll * i) / steps);
    window.scrollTo({ top: targetY, behavior: "instant" });
    const t0 = performance.now();
    controller.renderNow();
    const t1 = performance.now();
    workMs.push(t1 - t0);

    const frameTs = await new Promise((resolve) => {
      requestAnimationFrame((ts) => {
        resolve(ts);
      });
    });
    frameDeltas.push(Math.max(0, frameTs - prevTs));
    prevTs = frameTs;

    const st = controller.state();
    zooms.push(st.followReading?.zoom ?? 1);
    visibleCounts.push(st.visibleCount);
  }

  /** @param {number[]} values @param {number} q */
  const quantile = (values, q) => {
    if (values.length === 0) {
      return 0;
    }
    const sorted = [...values].sort((a, b) => a - b);
    const idx = Math.min(sorted.length - 1, Math.floor(sorted.length * q));
    return sorted[idx] ?? 0;
  };
  /** @param {number[]} values */
  const mean = (values) =>
    values.length === 0 ? 0 : values.reduce((acc, v) => acc + v, 0) / values.length;

  const finalState = controller.state();
  return {
    maxN: finalState.maxN,
    steps,
    avgWorkMs: mean(workMs),
    p95WorkMs: quantile(workMs, 0.95),
    maxWorkMs: quantile(workMs, 1),
    avgFrameMs: mean(frameDeltas),
    p95FrameMs: quantile(frameDeltas, 0.95),
    minZoom: Math.min(...zooms),
    maxZoom: Math.max(...zooms),
    avgVisibleTiles: mean(visibleCounts),
    maxVisibleTiles: Math.max(...visibleCounts),
    canvasWidth: finalState.canvasWidth,
    canvasHeight: finalState.canvasHeight,
    backingBytes: finalState.canvasWidth * finalState.canvasHeight * 4,
    cacheEntries: finalState.cache.entries,
    cacheBytes: finalState.cache.bytes,
  };
};
