// Sweep the entire homepage from top (Hero) through all 32 rows of the sticky Canvas atlas
// runway and into every below-atlas section (News, Changelog, Results, Learn, Visuals),
// measuring scroll FPS, per-frame JS work, sticky pinning, row 32 reachability, and zero overlap.
async (/** @type {{ steps?: number }} */ options) => {
  const block = document.querySelector("[data-atlas-grid]");
  const controller = block instanceof HTMLElement ? block.atlasCanvas : undefined;
  if (!(block instanceof HTMLElement) || controller === undefined) {
    throw new Error("homepage atlas canvas not mounted");
  }
  const host = block.querySelector(".site-atlas-canvas-host");
  if (!(host instanceof HTMLElement)) {
    throw new Error("atlas canvas host missing");
  }
  const steps = options.steps ?? 64;

  window.scrollTo({ top: 0, behavior: "instant" });
  await new Promise((resolve) => {
    requestAnimationFrame(() => {
      requestAnimationFrame(resolve);
    });
  });

  const maxScroll = Math.max(1, document.documentElement.scrollHeight - window.innerHeight);
  const hostTopDoc = host.getBoundingClientRect().top + window.scrollY;
  const hostBottomDoc = host.getBoundingClientRect().bottom + window.scrollY;
  const stageH = controller.stage.getBoundingClientRect().height;
  const pinStart = Math.round(hostTopDoc);
  const pinEnd = Math.round(hostBottomDoc - stageH);

  /** @type {number[]} */
  const workMs = [];
  /** @type {number[]} */
  const frameDeltas = [];
  /** @type {number[]} */
  const visibleCounts = [];
  /** @type {number[]} */
  const zooms = [];
  /** @type {{ scrollY: number, stageTop: number, stageBottom: number, visible: number }[]} */
  const pinnedSamples = [];
  let maxRowVisible = 0;
  let reachedCase1024 = false;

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
    visibleCounts.push(st.visibleCount);
    if (st.followReading !== null) {
      zooms.push(st.followReading.zoom);
    }

    const sr = controller.stage.getBoundingClientRect();
    if (targetY >= pinStart + 40 && targetY <= pinEnd - 40) {
      pinnedSamples.push({
        scrollY: targetY,
        stageTop: Math.round(sr.top),
        stageBottom: Math.round(sr.bottom),
        visible: st.visibleCount,
      });
    }

    // Check whether row 32 (case 1024) enters the viewport during the runway sweep.
    const r1024 = controller.screenRectForCase(st.maxN);
    if (
      r1024 !== null &&
      r1024.bottom > 0 &&
      r1024.top < window.innerHeight &&
      r1024.right > 0 &&
      r1024.left < window.innerWidth
    ) {
      reachedCase1024 = true;
      maxRowVisible = Math.max(maxRowVisible, Math.ceil(Math.sqrt(st.maxN)));
    }
  }

  // Also explicitly check at exact `pinEnd` whether case 1024 is visible inside the stage.
  window.scrollTo({ top: Math.max(0, pinEnd - 10), behavior: "instant" });
  controller.renderNow();
  const endRect1024 = controller.screenRectForCase(controller.state().maxN);
  const endStageRect = controller.stage.getBoundingClientRect();
  if (
    endRect1024 !== null &&
    endRect1024.bottom > endStageRect.top &&
    endRect1024.top < endStageRect.bottom
  ) {
    reachedCase1024 = true;
    maxRowVisible = Math.max(maxRowVisible, Math.ceil(Math.sqrt(controller.state().maxN)));
  }

  // Inspect document flow of below-atlas sections (News, Changelog, Results, Learn, Visuals).
  const hostFinalRect = host.getBoundingClientRect();
  const hostBottomFinal = hostFinalRect.bottom + window.scrollY;
  const blockBottomFinal = block.getBoundingClientRect().bottom + window.scrollY;
  /** @type {{ title: string, topDoc: number, gapBelowAtlas: number, overlapsAtlas: boolean }[]} */
  const belowSections = [];
  for (const h2 of document.querySelectorAll("h2")) {
    const title = (h2.textContent ?? "").trim();
    const rect = h2.getBoundingClientRect();
    const topDoc = rect.top + window.scrollY;
    if (topDoc > hostTopDoc) {
      belowSections.push({
        title,
        topDoc: Math.round(topDoc),
        gapBelowAtlas: Math.round(topDoc - blockBottomFinal),
        overlapsAtlas: topDoc < hostBottomFinal - 1,
      });
    }
  }

  // Verify scrolling cleanly past the atlas into the first section below (News).
  let newsVisibleAtScroll = false;
  let stageUnpinnedBelowAtlas = false;
  const firstBelow = belowSections[0];
  if (firstBelow !== undefined) {
    window.scrollTo({ top: Math.max(0, firstBelow.topDoc - 120), behavior: "instant" });
    controller.renderNow();
    const h2List = [...document.querySelectorAll("h2")];
    const newsEl = h2List.find((el) => (el.textContent ?? "").trim() === firstBelow.title);
    if (newsEl !== undefined) {
      const nr = newsEl.getBoundingClientRect();
      const sr = controller.stage.getBoundingClientRect();
      newsVisibleAtScroll = nr.top >= 0 && nr.bottom <= window.innerHeight;
      stageUnpinnedBelowAtlas = sr.bottom <= nr.top + 2;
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

  const unpinnedInRunway = pinnedSamples.filter((s) => Math.abs(s.stageTop) > 2);
  const avgFrameMs = mean(frameDeltas);

  return {
    steps,
    maxScroll,
    hostTopDoc: Math.round(hostTopDoc),
    hostBottomDoc: Math.round(hostBottomDoc),
    runwayHeightPx: Math.round(hostBottomDoc - hostTopDoc),
    pinStart,
    pinEnd,
    pinnedSampleCount: pinnedSamples.length,
    unpinnedInRunwayCount: unpinnedInRunway.length,
    unpinnedExamples: unpinnedInRunway.slice(0, 5),
    reachedCase1024,
    endRect1024:
      endRect1024 === null
        ? null
        : {
            left: Math.round(endRect1024.left),
            top: Math.round(endRect1024.top),
            right: Math.round(endRect1024.right),
            bottom: Math.round(endRect1024.bottom),
          },
    maxRowVisible,
    avgWorkMs: mean(workMs),
    p95WorkMs: quantile(workMs, 0.95),
    maxWorkMs: quantile(workMs, 1),
    avgFrameMs,
    p95FrameMs: quantile(frameDeltas, 0.95),
    effectiveFps: avgFrameMs > 0 ? 1000 / avgFrameMs : 0,
    minZoom: zooms.length > 0 ? Math.min(...zooms) : 1,
    maxZoom: zooms.length > 0 ? Math.max(...zooms) : 1,
    avgVisibleTiles: mean(visibleCounts),
    maxVisibleTiles: Math.max(0, ...visibleCounts),
    belowSections,
    anyOverlapBelowAtlas: belowSections.some((s) => s.overlapsAtlas),
    newsVisibleAtScroll,
    stageUnpinnedBelowAtlas,
    finalCache: controller.state().cache,
  };
};
