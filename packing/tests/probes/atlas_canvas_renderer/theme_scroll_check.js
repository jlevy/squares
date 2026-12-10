// Sample sticky canvas position, visible tile count, and light/dark background pixel counts
// after scrolling to `scrollY`.
/** @param {number} scrollY */
(scrollY) => {
  window.scrollTo(0, scrollY);
  const block = document.querySelector("[data-atlas-grid]");
  const controller = block instanceof HTMLElement ? block.atlasCanvas : undefined;
  if (controller === undefined) {
    return null;
  }
  controller.renderNow();
  const canvas = controller.canvas;
  const stage = controller.stage;
  const cr = canvas.getBoundingClientRect();
  const sr = stage.getBoundingClientRect();
  const ctx = canvas.getContext("2d");
  let whitePx = 0;
  let darkPx = 0;
  if (ctx !== null && canvas.width > 0 && canvas.height > 0) {
    const img = ctx.getImageData(0, 0, canvas.width, canvas.height).data;
    for (let i = 0; i < img.length; i += 16) {
      const r = img[i] ?? 0;
      const g = img[i + 1] ?? 0;
      const b = img[i + 2] ?? 0;
      const a = img[i + 3] ?? 0;
      if (a <= 10) {
        continue;
      }
      if (r > 240 && g > 240 && b > 240) {
        whitePx += 1;
      } else if (r < 40 && g < 40 && b < 40) {
        darkPx += 1;
      }
    }
  }
  return {
    scrollY: window.scrollY,
    docHeight: document.documentElement.scrollHeight,
    stageTop: Math.round(sr.top),
    stageBottom: Math.round(sr.bottom),
    canvasTop: Math.round(cr.top),
    canvasBottom: Math.round(cr.bottom),
    visibleCount: controller.state().visibleCount,
    whitePx,
    darkPx,
    resolvedTheme: document.documentElement.dataset.kpressResolvedTheme ?? null,
  };
};
