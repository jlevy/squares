// Sample canvas light/dark background pixels and non-blank ink after a theme repaint.
async () => {
  const block = document.querySelector("[data-atlas-grid]");
  const controller = block instanceof HTMLElement ? block.atlasCanvas : undefined;
  if (controller === undefined) {
    return null;
  }
  for (let i = 0; i < 3; i += 1) {
    await new Promise((resolve) => {
      requestAnimationFrame(resolve);
    });
  }
  controller.renderNow();
  const canvas = controller.canvas;
  const ctx = canvas.getContext("2d");
  let whitePx = 0;
  let darkPx = 0;
  let coloredPx = 0;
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
      } else if (r < 32 && g < 32 && b < 32) {
        darkPx += 1;
      }
      if (Math.abs(r - g) > 12 || Math.abs(g - b) > 12 || Math.abs(r - b) > 12) {
        coloredPx += 1;
      }
    }
  }
  return {
    resolvedTheme: document.documentElement.dataset.kpressResolvedTheme ?? null,
    whitePx,
    darkPx,
    coloredPx,
    state: controller.state(),
  };
};
