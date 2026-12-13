// Capture the synchronous input response to a press of the atlas's controls, the shared
// animation, and persistent nodes. `rapid` presses the controls named, one after another.
/** @param {{install: boolean, settle: boolean, rapid?: string[], position?: boolean}} options */
async (options) => {
  const atlas =
    /** @type {typeof globalThis & {SiteAtlasView: {milliseconds(value: string): number}}} */ (
      globalThis
    ).SiteAtlasView;
  const grid = document.querySelector("[data-atlas-preview]");
  const cells = grid?.querySelector(".site-atlas-cells");
  const controls = grid?.querySelector("[data-atlas-controls]");
  if (!(grid instanceof HTMLElement) || !(cells instanceof HTMLElement) || !controls) {
    throw new Error("Missing homepage Atlas controls");
  }
  if (options.position) {
    controls.scrollIntoView({ block: "center", behavior: "instant" });
  }
  if (options.install) {
    const links = [...cells.querySelectorAll(".site-atlas-cell")];
    const drawings = links.map((link) => link.firstElementChild);
    let beforeScroll = 0;
    /** @type {Map<HTMLElement, number[]>} */
    let beforeLayout = new Map();
    /** @param {HTMLElement} link */
    const geometry = (link) => [
      link.offsetLeft,
      link.offsetTop,
      link.offsetWidth,
      link.offsetHeight,
    ];
    controls.addEventListener(
      "click",
      () => {
        beforeScroll = window.scrollY;
        beforeLayout = new Map(
          links.flatMap((link) => {
            const box = link.getBoundingClientRect();
            return link instanceof HTMLElement &&
              box.bottom > 0 &&
              box.top < window.innerHeight &&
              box.right > 0 &&
              box.left < window.innerWidth &&
              box.width > 0
              ? [[link, geometry(link)]]
              : [];
          }),
        );
      },
      true,
    );
    controls.addEventListener("click", () => {
      const current = [...cells.querySelectorAll(".site-atlas-cell")];
      const count = current.filter((link) => link.getClientRects().length > 0).length;
      const history = JSON.parse(grid.dataset.testCounts ?? "[]");
      grid.dataset.testCounts = JSON.stringify([...history, count]);
      grid.dataset.testTransition = JSON.stringify({
        view: grid.dataset.atlasView,
        count,
        same_nodes: current.every(
          (link, i) => link === links[i] && link.firstElementChild === drawings[i],
        ),
        scroll_delta: window.scrollY - beforeScroll,
        layout_changed: [...beforeLayout].some(([link, before]) =>
          geometry(link).some((value, i) => Math.abs(value - (before[i] ?? value)) > 0.5),
        ),
        animations: current.flatMap((link) =>
          link
            .getAnimations()
            .filter(
              (animation) =>
                animation.effect instanceof KeyframeEffect &&
                animation.effect.getKeyframes().some((frame) => "transform" in frame),
            )
            .map((animation) => ({
              first_transform:
                animation.effect instanceof KeyframeEffect
                  ? animation.effect.getKeyframes()[0]?.transform
                  : null,
              duration: animation.effect?.getTiming().duration,
              delay: animation.effect?.getTiming().delay,
              easing: animation.effect?.getTiming().easing,
              current_time: animation.currentTime,
            })),
        ),
      });
    });
  }
  for (const selector of options.rapid ?? []) {
    const control = controls.querySelector(selector);
    if (!(control instanceof HTMLButtonElement)) {
      throw new Error(`Missing homepage Atlas control ${selector}`);
    }
    control.click();
  }
  if (options.settle) {
    await Promise.allSettled(document.getAnimations().map((animation) => animation.finished));
  }
  const per = Number.parseInt(cells.style.getPropertyValue("--site-atlas-per-line"), 10);
  const style = getComputedStyle(grid);
  const shown = [...cells.querySelectorAll(".site-atlas-cell")].filter(
    (link) => link.getClientRects().length > 0,
  );
  return {
    input: JSON.parse(grid.dataset.testTransition ?? "null"),
    counts: JSON.parse(grid.dataset.testCounts ?? "[]"),
    duration: atlas.milliseconds(style.getPropertyValue("--site-atlas-move-duration")),
    easing: style.getPropertyValue("--site-atlas-move-easing").trim(),
    per_line: per,
    placement_errors: shown.flatMap((link) => {
      if (!(link instanceof HTMLElement)) {
        return [0];
      }
      const n = Number(link.dataset.atlasN);
      // Both surfaces retain a complete logical row with separate non-grid/grid segments.
      const k = Math.ceil(Math.sqrt(n));
      const visualRow = Math.max(1, k - 1);
      const segment = link.closest("[data-atlas-segment]");
      const first = Number(segment?.getAttribute("data-first-n"));
      return Number(link.style.getPropertyValue("--site-atlas-line")) === 1 &&
        Number(link.style.getPropertyValue("--site-atlas-column")) === n - first + 1 &&
        Number(link.closest("[data-atlas-row]")?.getAttribute("data-atlas-row")) === visualRow
        ? []
        : [n];
    }),
    aspects: shown.map((link) => {
      const rect = link.firstElementChild?.getBoundingClientRect();
      return rect ? rect.width / rect.height : null;
    }),
    drawing_errors: shown.flatMap((link) => {
      const image = link.querySelector("img");
      const box = image?.getBoundingClientRect();
      return box && box.width > 0 && Math.abs(box.width - box.height) <= 0.1
        ? []
        : [Number(link.getAttribute("data-case"))];
    }),
    row_alignment_errors: [...cells.querySelectorAll(".site-atlas-row")]
      .filter((row) => row.getClientRects().length > 0)
      .flatMap((row) => {
        const rowBox = row.getBoundingClientRect();
        const last = row.querySelector(".site-atlas-cell:last-child:last-of-type");
        const all = [...row.querySelectorAll(".site-atlas-cell")];
        const endpoint = all.at(-1)?.getBoundingClientRect();
        return last &&
          endpoint &&
          Math.abs(endpoint.right - rowBox.right) < 0.5 &&
          all.every((tile) => Math.abs(tile.getBoundingClientRect().top - endpoint.top) < 0.5)
          ? []
          : [Number(row.getAttribute("data-atlas-row"))];
      }),
    address: location.href,
    root_view: document.documentElement.dataset.siteAtlasView ?? null,
    root_size: document.documentElement.dataset.siteAtlasSize ?? null,
    panel_id: cells.id,
    panel_role: cells.getAttribute("role"),
  };
};
