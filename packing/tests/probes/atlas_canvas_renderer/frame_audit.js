// Measure live rendered CSS-px stroke widths and shared bottom-left alignment of the outer
// gray row-reference frame vs. the outer enclosing container frame on a Row-scale tile.
(/** @type {{ n: number, side: number }} */ req) => {
  const block = document.querySelector("[data-atlas-grid]");
  const controller = block instanceof HTMLElement ? block.atlasCanvas : undefined;
  const api = window.SiteAtlasCanvas;
  if (!(block instanceof HTMLElement) || controller === undefined || api === undefined) {
    return null;
  }
  controller.renderNow();

  const tileRect = controller.screenRectForCase(req.n);
  if (tileRect === null) {
    return null;
  }
  const canvas = controller.canvas;
  const canvasRect = canvas.getBoundingClientRect();
  const ctx = canvas.getContext("2d");
  if (ctx === null || !(canvas.width > 0) || !(canvas.height > 0) || !(canvasRect.width > 0)) {
    return null;
  }

  const dpr = canvas.width / canvasRect.width;
  const rootPx = Number.parseFloat(getComputedStyle(document.documentElement).fontSize) || 16;
  const cells = block.querySelector(".site-atlas-cells");
  const cellsStyle = getComputedStyle(cells instanceof HTMLElement ? cells : block);
  const rawPad = cellsStyle.getPropertyValue("--site-atlas-cell-padding").trim();
  const padMatch = /^(\d*\.?\d+)(rem|px)$/.exec(rawPad);
  const basePad =
    padMatch !== null ? Number(padMatch[1]) * (padMatch[2] === "rem" ? rootPx : 1) : 4.8;

  const zoom = controller.state().followReading?.zoom ?? 1;
  const tx = tileRect.left - canvasRect.left;
  const ty = tileRect.top - canvasRect.top;
  const tw = tileRect.width;
  const pad = Math.min(basePad * zoom, tw * 0.25);
  const slotSize = Math.max(1, tw - 2 * pad);
  const slotX = tx + pad;
  const slotY = ty + pad;

  let k = Math.max(1, Math.ceil(Math.sqrt(req.n)));
  while ((k - 1) * (k - 1) >= req.n && k > 1) {
    k -= 1;
  }
  while (k * k < req.n) {
    k += 1;
  }
  const ratio = Math.min(1, Math.max(0.02, req.side / k));
  const drawSize = Math.max(1, slotSize * ratio);
  const drawX = slotX;
  const drawY = slotY + (slotSize - drawSize);
  const expectedStrokeCss = api.frameStrokeWidth(drawSize);

  const img = ctx.getImageData(0, 0, canvas.width, canvas.height).data;
  /** @param {number} px @param {number} py */
  const pixelAt = (px, py) => {
    const cx = Math.max(0, Math.min(canvas.width - 1, px));
    const cy = Math.max(0, Math.min(canvas.height - 1, py));
    const idx = (cy * canvas.width + cx) * 4;
    return {
      r: img[idx] ?? 0,
      g: img[idx + 1] ?? 0,
      b: img[idx + 2] ?? 0,
      a: img[idx + 3] ?? 0,
    };
  };

  // Sample interior background color well inside the open edge gap of case n=5.
  const bgSample = pixelAt(
    Math.round((drawX + drawSize * 0.5) * dpr),
    Math.round((drawY + Math.max(6, drawSize * 0.08)) * dpr),
  );

  // Resolve expected container ink color (`tokens.colors.text`) via computed CSS color.
  const docStyle = getComputedStyle(document.documentElement);
  const resolvedTheme = document.documentElement.dataset.kpressResolvedTheme;
  const darkMatch =
    typeof window.matchMedia === "function" &&
    window.matchMedia("(prefers-color-scheme: dark)").matches;
  const isDark = resolvedTheme === "dark" || (resolvedTheme !== "light" && darkMatch);
  const inkRaw = docStyle.getPropertyValue("--kpress-doc-text").trim();
  const probeCanvas = document.createElement("canvas");
  probeCanvas.width = 1;
  probeCanvas.height = 1;
  const probeCtx = probeCanvas.getContext("2d");
  let ink = isDark ? { r: 230, g: 237, b: 243 } : { r: 23, g: 32, b: 42 };
  if (probeCtx !== null && inkRaw) {
    probeCtx.fillStyle = inkRaw;
    probeCtx.fillRect(0, 0, 1, 1);
    const d = probeCtx.getImageData(0, 0, 1, 1).data;
    ink = { r: d[0] ?? ink.r, g: d[1] ?? ink.g, b: d[2] ?? ink.b };
  }
  const bgToInkDist = Math.hypot(ink.r - bgSample.r, ink.g - bgSample.g, ink.b - bgSample.b);

  /**
   * Measure an exposed stroke segment surrounded by transparent canvas on both sides.
   * @param {"h" | "v"} axis
   * @param {number} fixedCss
   * @param {number} edgeCss
   */
  const measureTransparentEdge = (axis, fixedCss, edgeCss) => {
    const fixedPx = Math.round(fixedCss * dpr);
    const start = Math.floor((edgeCss - 4) * dpr);
    const end = Math.ceil((edgeCss + 4) * dpr);
    let weightSum = 0;
    let moment = 0;
    let peakA = 0;
    let peakRgb = [0, 0, 0];
    for (let p = start; p <= end; p += 1) {
      const c = axis === "v" ? pixelAt(fixedPx, p) : pixelAt(p, fixedPx);
      const w = c.a / 255;
      weightSum += w;
      moment += (p + 0.5) * w;
      if (c.a > peakA) {
        peakA = c.a;
        peakRgb = [c.r, c.g, c.b];
      }
    }
    return {
      widthCss: weightSum / dpr,
      centroidCss: weightSum > 0 ? moment / weightSum / dpr : Number.NaN,
      peakRgb,
    };
  };

  /**
   * Measure a container edge with transparent canvas on one side and pure `bg` on the other.
   * @param {"h" | "v"} axis
   * @param {number} fixedCss
   * @param {number} edgeCss
   */
  const measureContainerEdge = (axis, fixedCss, edgeCss) => {
    const fixedPx = Math.round(fixedCss * dpr);
    const start = Math.floor((edgeCss - 4) * dpr);
    const end = Math.ceil((edgeCss + 4) * dpr);
    let weightSum = 0;
    let moment = 0;
    let peakCov = 0;
    let peakRgb = [0, 0, 0];
    for (let p = start; p <= end; p += 1) {
      const c = axis === "v" ? pixelAt(fixedPx, p) : pixelAt(p, fixedPx);
      let cov = 0;
      if (c.a < 250) {
        cov = c.a / 255;
      } else if (bgToInkDist > 1) {
        const d = Math.hypot(c.r - bgSample.r, c.g - bgSample.g, c.b - bgSample.b);
        cov = Math.min(1, d / bgToInkDist);
      }
      if (cov > 0.02) {
        weightSum += cov;
        moment += (p + 0.5) * cov;
        if (cov > peakCov) {
          peakCov = cov;
          peakRgb = [c.r, c.g, c.b];
        }
      }
    }
    return {
      widthCss: weightSum / dpr,
      centroidCss: weightSum > 0 ? moment / weightSum / dpr : Number.NaN,
      peakRgb,
    };
  };

  const gapY = slotY + (drawY - slotY) * 0.5;
  const gapX = drawX + drawSize + (slotSize - drawSize) * 0.5;
  const grayTop = measureTransparentEdge("v", slotX + slotSize * 0.5, slotY);
  const grayLeft = measureTransparentEdge("h", gapY, slotX);
  const grayRight = measureTransparentEdge("h", gapY, slotX + slotSize);
  const grayBottom = measureTransparentEdge("v", gapX, slotY + slotSize);

  const blackTop = measureContainerEdge("v", drawX + drawSize * 0.5, drawY);
  const blackLeft = measureContainerEdge("h", drawY + drawSize * 0.5, drawX);
  const blackRight = measureContainerEdge("h", drawY + drawSize * 0.5, drawX + drawSize);
  const blackBottom = measureContainerEdge("v", drawX + drawSize * 0.5, drawY + drawSize);

  return {
    n: req.n,
    dpr,
    isDark,
    slotSize,
    drawSize,
    expectedStrokeCss,
    gray: { top: grayTop, left: grayLeft, right: grayRight, bottom: grayBottom },
    black: { top: blackTop, left: blackLeft, right: blackRight, bottom: blackBottom },
    leftEdgeAlignDiffCss: Math.abs(grayLeft.centroidCss - blackLeft.centroidCss),
    bottomEdgeAlignDiffCss: Math.abs(grayBottom.centroidCss - blackBottom.centroidCss),
    topWidthDiffCss: Math.abs(grayTop.widthCss - blackTop.widthCss),
    leftWidthDiffCss: Math.abs(grayLeft.widthCss - blackLeft.widthCss),
    bottomWidthDiffCss: Math.abs(grayBottom.widthCss - blackBottom.widthCss),
  };
};
