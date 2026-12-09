// Mount `SiteAtlasCanvas` on the harness `[data-atlas-grid]` block and wait until ready.
async (
  /** @type {{
   *   bundleUrl: string,
   *   initialMaxN?: number,
   *   initialView?: "grid" | "triangle",
   *   initialSize?: "small" | "medium" | "large" | "xlarge",
   *   initialScale?: "row" | "fixed" | "global",
   *   initialDrawing?: "regularized" | "original",
   *   follow?: boolean,
   *   caseBaseUrl?: string,
   *   useCasePopover?: boolean,
   *   moveDurationMs?: number,
   * }} */ options,
) => {
  const block = document.querySelector("[data-atlas-grid]");
  const api = window.SiteAtlasCanvas;
  if (!(block instanceof HTMLElement) || api === undefined) {
    throw new Error("atlas canvas harness or SiteAtlasCanvas missing");
  }
  block.atlasCanvas?.destroy();
  /** @type {{ n: number, href: string }[]} */
  const selected = [];
  window.__atlasSelectedCases = selected;
  const controller = api.mount({
    block,
    bundleUrl: options.bundleUrl,
    initialMaxN: options.initialMaxN,
    initialView: options.initialView,
    initialSize: options.initialSize,
    initialScale: options.initialScale,
    initialDrawing: options.initialDrawing,
    follow: options.follow,
    caseBaseUrl: options.caseBaseUrl ?? "cases/",
    useCasePopover: options.useCasePopover ?? true,
    moveDurationMs: options.moveDurationMs,
    onSelectCase: (n, href) => {
      selected.push({ n, href });
    },
  });
  await controller.ready;
  // Allow two animation frames so any tail time-sliced raster tiles finish painting.
  await new Promise((resolve) => {
    requestAnimationFrame(() => {
      requestAnimationFrame(resolve);
    });
  });
  return controller.state();
};
