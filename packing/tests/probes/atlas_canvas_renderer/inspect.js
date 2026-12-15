// Inspect live canvas backing store, pixel ink diversity, popover state, and renderer telemetry.
() => {
  const block = document.querySelector("[data-atlas-grid]");
  const controller = block instanceof HTMLElement ? block.atlasCanvas : undefined;
  if (controller === undefined) {
    return null;
  }
  const canvas = controller.canvas;
  const rect = canvas.getBoundingClientRect();
  const ctx = canvas.getContext("2d");

  let sampledPixels = 0;
  let nonBlankPixels = 0;
  let coloredPixels = 0;
  /** @type {Set<string>} */
  const distinctColors = new Set();

  if (ctx !== null && canvas.width > 0 && canvas.height > 0) {
    const img = ctx.getImageData(0, 0, canvas.width, canvas.height).data;
    const stepX = Math.max(1, Math.floor(canvas.width / 80));
    const stepY = Math.max(1, Math.floor(canvas.height / 60));
    for (let y = 0; y < canvas.height; y += stepY) {
      for (let x = 0; x < canvas.width; x += stepX) {
        const idx = (y * canvas.width + x) * 4;
        const r = img[idx] ?? 0;
        const g = img[idx + 1] ?? 0;
        const b = img[idx + 2] ?? 0;
        const a = img[idx + 3] ?? 0;
        sampledPixels += 1;
        if (a > 10 && !(r > 248 && g > 248 && b > 248)) {
          nonBlankPixels += 1;
          if (Math.abs(r - g) > 12 || Math.abs(g - b) > 12 || Math.abs(r - b) > 12) {
            coloredPixels += 1;
          }
          distinctColors.add(`${r >> 4},${g >> 4},${b >> 4}`);
        }
      }
    }
  }

  const popover = document.querySelector("[data-case-popover]");
  const popoverOpen = popover instanceof HTMLElement && popover.matches(":popover-open");
  const popoverArticle = popover?.querySelector("article.site-case");
  const popoverCase =
    popoverArticle instanceof HTMLElement ? popoverArticle.getAttribute("data-case") : null;

  return {
    state: controller.state(),
    viewport: {
      innerWidth: window.innerWidth,
      innerHeight: window.innerHeight,
      dpr: window.devicePixelRatio || 1,
    },
    canvasRect: {
      left: rect.left,
      top: rect.top,
      width: rect.width,
      height: rect.height,
    },
    backingBytes: canvas.width * canvas.height * 4,
    sampledPixels,
    nonBlankPixels,
    coloredPixels,
    distinctColorBuckets: distinctColors.size,
    popoverOpen,
    popoverCase,
    selectedCases: window.__atlasSelectedCases ?? [],
  };
};
