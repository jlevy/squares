// Collect Core Web Vitals, Long Tasks, DOM/memory stats, resource timings, and Canvas state.
() => {
  const bench = window.__homepageBench;
  const nav = /** @type {PerformanceNavigationTiming | undefined} */ (
    performance.getEntriesByType("navigation")[0]
  );
  const paints = Object.fromEntries(
    performance.getEntriesByType("paint").map((entry) => [entry.name, entry.startTime]),
  );
  const resources = /** @type {PerformanceResourceTiming[]} */ (
    performance.getEntriesByType("resource")
  );
  const longTasks = bench?.longTasks ?? [];
  const tbtMs = longTasks.reduce((sum, task) => sum + Math.max(0, task.duration - 50), 0);
  const totalLongTaskMs = longTasks.reduce((sum, task) => sum + task.duration, 0);
  const longestTaskMs = longTasks.reduce((most, task) => Math.max(most, task.duration), 0);

  const block = document.querySelector("[data-atlas-grid]");
  const controller = block instanceof HTMLElement ? block.atlasCanvas : undefined;
  const canvasState = controller !== undefined ? controller.state() : null;
  const fallbackRows = document.querySelectorAll(".site-atlas-row").length;
  const fallbackImgs = document.querySelectorAll(".site-atlas-row img").length;
  const loadedFallbackImgs = [...document.querySelectorAll(".site-atlas-row img")].filter(
    (img) => img instanceof HTMLImageElement && img.complete && img.naturalWidth > 0,
  ).length;

  const mem = performance.memory;
  return {
    domInteractiveMs: nav?.domInteractive ?? null,
    dclMs: nav?.domContentLoadedEventEnd ?? null,
    loadMs: nav?.loadEventEnd ?? null,
    fpMs: bench?.fpMs ?? paints["first-paint"] ?? null,
    fcpMs: bench?.fcpMs ?? paints["first-contentful-paint"] ?? null,
    lcpMs: bench?.lcpMs ?? null,
    lcpElement: bench?.lcpElement ?? null,
    cls: bench?.cls ?? 0,
    clsEntries: bench?.clsEntries ?? 0,
    longTaskCount: longTasks.length,
    totalLongTaskMs,
    longestTaskMs,
    tbtMs,
    firstCanvasPaintMs: bench?.firstCanvasPaintMs ?? null,
    primaryStageMs: bench?.primaryStageMs ?? null,
    readyMs: bench?.readyMs ?? null,
    domNodes: document.querySelectorAll("*").length,
    fallbackRows,
    fallbackImgs,
    loadedFallbackImgs,
    jsHeapUsedBytes: mem?.usedJSHeapSize ?? null,
    jsHeapTotalBytes: mem?.totalJSHeapSize ?? null,
    resourceCount: resources.length,
    atlasCanvasStage:
      block instanceof HTMLElement ? (block.dataset.atlasCanvasStage ?? null) : null,
    atlasCanvasReady:
      block instanceof HTMLElement ? block.dataset.atlasCanvasReady === "true" : false,
    canvasState,
    docHeight: document.documentElement.scrollHeight,
    viewportWidth: window.innerWidth,
    viewportHeight: window.innerHeight,
  };
};
