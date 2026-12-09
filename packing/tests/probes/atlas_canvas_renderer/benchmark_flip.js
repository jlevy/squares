// Benchmark real Chromium Grid <-> Triangle FLIP frames at current maxN.
async (/** @type {{ cycles?: number }} */ options) => {
  const block = document.querySelector("[data-atlas-grid]");
  const controller = block instanceof HTMLElement ? block.atlasCanvas : undefined;
  if (controller === undefined) {
    throw new Error("atlas canvas not mounted");
  }
  const cycles = options.cycles ?? 2;

  // Ensure we start settled in Triangle at small/medium size (non-follow) for repeatable FLIP timing.
  controller.hold();
  controller.setView("triangle");
  await controller.whenSettled();
  await new Promise((resolve) => {
    requestAnimationFrame(() => {
      requestAnimationFrame(resolve);
    });
  });

  /** @type {number[]} */
  const frameDeltas = [];
  /** @type {number[]} */
  const workMs = [];
  /** @type {number[]} */
  const visibleCounts = [];

  for (let cycle = 0; cycle < cycles; cycle += 1) {
    for (const targetView of /** @type {("grid" | "triangle")[]} */ (["grid", "triangle"])) {
      controller.setView(targetView);
      let prevTs = performance.now();
      let safety = 0;
      while (controller.state().animating && safety < 180) {
        const ts = await new Promise((resolve) => {
          requestAnimationFrame((now) => {
            resolve(now);
          });
        });
        const t0 = performance.now();
        controller.renderNow();
        const t1 = performance.now();
        workMs.push(t1 - t0);
        frameDeltas.push(Math.max(0, ts - prevTs));
        prevTs = ts;
        visibleCounts.push(controller.state().visibleCount);
        safety += 1;
      }
      await controller.whenSettled();
    }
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
    frames: frameDeltas.length,
    avgWorkMs: mean(workMs),
    p95WorkMs: quantile(workMs, 0.95),
    maxWorkMs: quantile(workMs, 1),
    avgFrameMs: mean(frameDeltas),
    p95FrameMs: quantile(frameDeltas, 0.95),
    avgVisibleTiles: mean(visibleCounts),
    canvasWidth: finalState.canvasWidth,
    canvasHeight: finalState.canvasHeight,
    backingBytes: finalState.canvasWidth * finalState.canvasHeight * 4,
    cacheEntries: finalState.cache.entries,
    cacheBytes: finalState.cache.bytes,
  };
};
