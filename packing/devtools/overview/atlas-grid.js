// Input response: the atlas arrives as laid-out static tiles with reserved image
// sizes, every case on either page. Controls change that existing grid only after the
// reader uses them.
(() => {
  const grid = document.querySelector("[data-atlas-grid]");
  const cells = grid?.querySelector(".site-atlas-cells");
  const tabs = grid?.querySelector("[data-atlas-views]");
  const sizes = grid?.querySelector("[data-atlas-sizes]");
  const scales = grid?.querySelector("[data-atlas-scales]");
  const drawings = grid?.querySelector("[data-atlas-drawings]");
  const ranges = grid?.querySelector("[data-atlas-ranges]");
  // Without the views' script the static tiles stay as the stylesheet sets them, every
  // case a link to its record.
  if (
    !(grid instanceof HTMLElement) ||
    !(cells instanceof HTMLElement) ||
    !(tabs instanceof HTMLElement) ||
    !globalThis.SiteAtlasView
  ) {
    return;
  }
  const scoped = grid.hasAttribute("data-atlas-preview");
  /** @typedef {{ row: Element, images: HTMLImageElement[], firstTile: Element | null, lastTile: Element | null }} RowEntry */
  const poseBundle = cells.dataset.atlasPoseBundle ?? grid.dataset.atlasPoseBundle ?? "";
  /** @type {SiteAtlasCanvasApi | undefined} */
  const canvasApi = globalThis.SiteAtlasCanvas;
  const useCanvas = poseBundle !== "" && typeof canvasApi === "object" && canvasApi !== null;
  /** @type {RowEntry[]} */
  let rowEntries = [];
  /** @type {HTMLImageElement[]} */
  let images = [];
  let fallbackWired = false;
  const ensureFallbackRows = () => {
    if (fallbackWired) {
      return;
    }
    fallbackWired = true;
    rowEntries = [...cells.querySelectorAll(".site-atlas-row")].map((row) => {
      const tiles = row.querySelectorAll(".site-atlas-cell");
      return {
        row,
        images: [...row.querySelectorAll("img")],
        firstTile: tiles[0] ?? null,
        lastTile: tiles.length > 0 ? (tiles[tiles.length - 1] ?? null) : null,
      };
    });
    images = [...cells.querySelectorAll("img")];
  };
  if (!useCanvas) {
    ensureFallbackRows();
  }
  const rawMaxN = cells.dataset.atlasMaxN ?? grid.dataset.atlasMaxN ?? "";
  const parsedMaxN = /^\d+$/.test(rawMaxN) ? Number(rawMaxN) : 0;
  const maxN = parsedMaxN >= 1 ? parsedMaxN : images.length;
  /** @type {AtlasCanvasController | null} */
  let canvasController = null;
  // Decode visible and near-viewport rows first with bounded concurrency. Keep draining
  // off-screen rows at or below 324 cases for full readiness compatibility, while leaving
  // far off-screen rows lazy on larger corpora until scrolling or navigation approaches them.
  const eagerOffscreen = maxN <= 324;
  const MAX_IN_FLIGHT = 24;
  /** @type {HTMLImageElement[]} */
  const queue = [];
  /** @type {Set<HTMLImageElement>} */
  const queued = new Set();
  let readyToPrepare = false;
  let schedulePending = false;
  let pumpPending = false;
  let inFlight = 0;
  let decoded = 0;
  let generation = 0;

  /** @param {RowEntry} entry */
  const rowBounds = (entry) => {
    const box = entry.row.getBoundingClientRect();
    if (box.width > 0 || box.height > 0) {
      return { top: box.top, bottom: box.bottom };
    }
    if (!entry.firstTile || !entry.lastTile) {
      return { top: box.top, bottom: box.bottom };
    }
    const first = entry.firstTile.getBoundingClientRect();
    const last = entry.lastTile.getBoundingClientRect();
    return {
      top: Math.min(first.top, last.top),
      bottom: Math.max(first.bottom, last.bottom),
    };
  };

  /** @param {HTMLImageElement} image */
  const decodeImage = (image) => {
    image.dataset.atlasImageState = "preparing";
    image.loading = "eager";
    if (image.fetchPriority !== "high") {
      image.fetchPriority = "low";
    }
    const source = image.src;
    const started = generation;
    inFlight += 1;
    /** @param {"ready" | "failed"} nextState */
    const finish = (nextState) => {
      if (started !== generation) {
        return;
      }
      inFlight = Math.max(0, inFlight - 1);
      if (image.src === source && image.dataset.atlasImageState === "preparing") {
        // A missing drawing keeps its canonical case link and reserved geometry.
        image.dataset.atlasImageState = nextState;
        if (nextState === "ready") {
          decoded += 1;
          grid.dataset.atlasImagesReady = String(decoded);
        }
      }
      schedulePump();
    };
    void image.decode().then(
      () => finish("ready"),
      () => finish("failed"),
    );
  };

  const pump = () => {
    pumpPending = false;
    while (inFlight < MAX_IN_FLIGHT && queue.length > 0) {
      const image = queue.shift();
      if (!image) {
        break;
      }
      queued.delete(image);
      if (image.dataset.atlasImageState) {
        continue;
      }
      decodeImage(image);
    }
  };

  const schedulePump = () => {
    if (!pumpPending && queue.length > 0 && inFlight < MAX_IN_FLIGHT) {
      pumpPending = true;
      requestAnimationFrame(pump);
    }
  };

  const enqueueVisible = () => {
    schedulePending = false;
    if (!readyToPrepare || canvasController !== null) {
      return;
    }
    const viewportHeight = window.innerHeight || 900;
    const margin = Math.max(viewportHeight, 600);
    const center = viewportHeight / 2;
    /** @type {{ entry: RowEntry, distance: number }[]} */
    const near = [];
    /** @type {RowEntry[]} */
    const far = [];
    for (const entry of rowEntries) {
      if (!entry.images.some((image) => !image.dataset.atlasImageState)) {
        continue;
      }
      const bounds = rowBounds(entry);
      if (bounds.bottom >= -margin && bounds.top <= viewportHeight + margin) {
        const mid = (bounds.top + bounds.bottom) / 2;
        near.push({ entry, distance: Math.abs(mid - center) });
      } else if (eagerOffscreen) {
        far.push(entry);
      }
    }
    near.sort((left, right) => left.distance - right.distance);
    queue.length = 0;
    queued.clear();
    for (const { entry } of near) {
      for (const image of entry.images) {
        if (!image.dataset.atlasImageState && !queued.has(image)) {
          queued.add(image);
          queue.push(image);
        }
      }
    }
    for (const entry of far) {
      for (const image of entry.images) {
        if (!image.dataset.atlasImageState && !queued.has(image)) {
          queued.add(image);
          queue.push(image);
        }
      }
    }
    if (queue.length > 0) {
      pump();
    }
  };

  const schedule = () => {
    if (!readyToPrepare || schedulePending) {
      return;
    }
    schedulePending = true;
    requestAnimationFrame(enqueueVisible);
  };

  const views = SiteAtlasView.mount({
    block: grid,
    cells,
    tabs,
    sizes: sizes instanceof HTMLElement ? sizes : null,
    scales: scales instanceof HTMLElement ? scales : null,
    drawings: drawings instanceof HTMLElement ? drawings : null,
    ranges: ranges instanceof HTMLElement ? ranges : null,
    externalLayout: useCanvas,
    onViewChange: (next) => {
      canvasController?.setView(next);
    },
    onSizeChange: (next) => {
      canvasController?.setSize(next);
    },
    onScaleChange: (next) => {
      canvasController?.setScale(next);
    },
    onDrawingChange: (next) => {
      if (canvasController !== null) {
        canvasController.setDrawing(next === "original" ? "original" : "regularized");
        return;
      }
      generation += 1;
      inFlight = 0;
      readyToPrepare = true;
      for (const image of images) {
        if (image.dataset.atlasImageState !== "ready") {
          delete image.dataset.atlasImageState;
        }
      }
      decoded = images.filter((image) => image.dataset.atlasImageState === "ready").length;
      grid.dataset.atlasImagesReady = String(decoded);
      queue.length = 0;
      queued.clear();
      schedule();
    },
    onRangeChange: (next) => {
      if (canvasController !== null) {
        void canvasController.setMaxN(next).catch(() => {});
        return;
      }
      schedule();
    },
    scoped,
  });

  let fallbackListenersAttached = false;
  const attachFallbackListeners = () => {
    if (fallbackListenersAttached) {
      return;
    }
    fallbackListenersAttached = true;
    ensureFallbackRows();
    window.addEventListener("scroll", schedule, { passive: true });
    window.addEventListener("resize", schedule, { passive: true });
    if (typeof MutationObserver === "function") {
      const observer = new MutationObserver(schedule);
      observer.observe(grid, {
        attributes: true,
        attributeFilter: [
          "data-atlas-view",
          "data-atlas-size",
          "data-atlas-scale",
          "data-atlas-follow",
          "data-atlas-range",
        ],
      });
    }
  };

  if (useCanvas && typeof canvasApi === "object" && canvasApi !== null) {
    const rawInitialMaxN = cells.dataset.atlasMaxN ?? "";
    const initialMaxN = /^\d+$/.test(rawInitialMaxN) ? Number.parseInt(rawInitialMaxN, 10) : maxN;
    /** @type {AtlasView} */
    const initialView = grid.dataset.atlasView === "grid" ? "grid" : "triangle";
    const rawSize = grid.dataset.atlasSize;
    /** @type {AtlasSize} */
    const initialSize =
      rawSize === "medium" || rawSize === "large" || rawSize === "xlarge" ? rawSize : "small";
    const rawScale = grid.dataset.atlasScale;
    /** @type {AtlasScale} */
    const initialScale = rawScale === "fixed" || rawScale === "global" ? rawScale : "row";
    /** @type {AtlasDrawingMode} */
    const initialDrawing = grid.dataset.atlasDrawing === "original" ? "original" : "regularized";
    const followEnabled =
      document.documentElement.hasAttribute("data-site-atlas-follow") &&
      !grid.hasAttribute("data-atlas-size-explicit") &&
      initialView === "triangle";
    grid.dataset.atlasCanvasActive = "true";
    canvasController = canvasApi.mount({
      block: grid,
      cells,
      tabs: null,
      sizes: null,
      scales: null,
      drawings: null,
      ranges: null,
      bundleUrl: poseBundle,
      initialView,
      initialSize,
      initialScale,
      initialDrawing,
      initialMaxN,
      follow: followEnabled,
      scoped,
    });
    void canvasController.ready.catch(() => {
      canvasController?.destroy();
      canvasController = null;
      delete grid.dataset.atlasCanvasActive;
      grid.dataset.atlasCanvasFailed = "true";
      grid.dataset.atlasRange = "324";
      grid.dataset.atlasMaxN = "324";
      cells.dataset.atlasMaxN = "324";
      if (!scoped) {
        document.documentElement.dataset.siteAtlasMaxN = "324";
        document.documentElement.removeAttribute("data-site-atlas-follow");
      }
      if (ranges instanceof HTMLElement) {
        for (const tab of ranges.querySelectorAll('[role="tab"]')) {
          if (!(tab instanceof HTMLButtonElement)) {
            continue;
          }
          const isFallback = tab.dataset.atlasRangeTab === "324";
          tab.setAttribute("aria-selected", String(isFallback));
          tab.tabIndex = isFallback ? 0 : -1;
          tab.disabled = !isFallback;
        }
        ranges.style.display = "none";
      }
      attachFallbackListeners();
      readyToPrepare = true;
      schedule();
    });
  } else {
    attachFallbackListeners();
  }
  void views.fontsReady.then(() => {
    if (canvasController !== null) {
      return;
    }
    readyToPrepare = true;
    schedule();
  });

  // Diagram fragments name tiles separately from the survey's #n-N rows. A change of
  // layout may still be moving the tiles: finish the moves first, so a fragment lands
  // on the final layout rather than a tile still in transit.
  /** @param {string} hash */
  const reveal = (hash) => {
    if (!/^#atlas-n-\d+$/.test(hash)) {
      return false;
    }
    if (canvasController !== null) {
      const targetN = Number.parseInt(hash.slice("#atlas-n-".length), 10);
      if (!(targetN >= 1)) {
        return false;
      }
      canvasController.hold();
      canvasController.scrollToCase(targetN);
      return true;
    }
    const tile = document.getElementById(hash.slice(1));
    if (!(tile instanceof HTMLAnchorElement) || !cells.contains(tile)) {
      return false;
    }
    // A tile the reader asked for by name stays where it is put.
    views.hold();
    for (const animation of cells.getAnimations({ subtree: true })) {
      animation.finish();
    }
    tile.focus({ preventScroll: true });
    tile.scrollIntoView({ block: "center", behavior: "instant" });
    schedule();
    return true;
  };

  // A same-fragment anchor does not emit hashchange. Handling ordinary links on this
  // page also lets a reader who has scrolled on open the same case and return to its
  // diagram. Keep native navigation for other pages, queries, targets and modifiers.
  document.addEventListener("click", (event) => {
    if (
      event.defaultPrevented ||
      event.button !== 0 ||
      event.metaKey ||
      event.ctrlKey ||
      event.shiftKey ||
      event.altKey ||
      !(event.target instanceof Element)
    ) {
      return;
    }
    const link = event.target.closest("a[href]");
    if (!(link instanceof HTMLAnchorElement) || (link.target !== "" && link.target !== "_self")) {
      return;
    }
    const url = new URL(link.href, document.baseURI);
    if (
      url.origin !== location.origin ||
      url.pathname !== location.pathname ||
      url.search !== location.search ||
      !reveal(url.hash)
    ) {
      return;
    }
    event.preventDefault();
    if (url.hash !== location.hash) {
      // Native fragment navigation updates :target as well as history. hashchange
      // then reapplies the settled placement after the browser's fragment scroll.
      location.hash = url.hash;
    }
  });
  window.addEventListener("hashchange", () => reveal(location.hash));
  if (canvasController !== null) {
    void canvasController.ready
      .then(() => {
        reveal(location.hash);
      })
      .catch(() => {});
  } else {
    reveal(location.hash);
  }
  grid.dataset.atlasReady = "true";
})();
