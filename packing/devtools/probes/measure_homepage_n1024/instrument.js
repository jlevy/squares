// Installed before any page script runs: records paint (FP/FCP/LCP), CLS, Long Tasks,
// and exact milestones when the Canvas atlas paints its primary stage and reaches full readiness.
() => {
  /** @type {HomepageBenchState} */
  const state = {
    longTasks: [],
    cls: 0,
    clsEntries: 0,
    fcpMs: null,
    fpMs: null,
    lcpMs: null,
    lcpElement: null,
    firstCanvasPaintMs: null,
    primaryStageMs: null,
    readyMs: null,
  };
  window.__homepageBench = state;

  try {
    new PerformanceObserver((list) => {
      for (const entry of list.getEntries()) {
        if (entry.name === "first-paint" && state.fpMs === null) {
          state.fpMs = entry.startTime;
        }
        if (entry.name === "first-contentful-paint" && state.fcpMs === null) {
          state.fcpMs = entry.startTime;
        }
      }
    }).observe({ type: "paint", buffered: true });
  } catch {
    // Browser without paint observer.
  }

  try {
    new PerformanceObserver((list) => {
      for (const raw of list.getEntries()) {
        const entry = /** @type {PerformanceEntry & { element?: Element | null }} */ (raw);
        state.lcpMs = entry.startTime;
        const el = entry.element;
        if (el instanceof Element) {
          const id = el.id ? `#${el.id}` : "";
          const cls =
            typeof el.className === "string" && el.className.trim() !== ""
              ? `.${el.className.trim().split(/\s+/).slice(0, 2).join(".")}`
              : "";
          state.lcpElement = `${el.tagName.toLowerCase()}${id}${cls}`;
        }
      }
    }).observe({ type: "largest-contentful-paint", buffered: true });
  } catch {
    // Browser without LCP observer.
  }

  try {
    new PerformanceObserver((list) => {
      for (const raw of list.getEntries()) {
        const entry =
          /** @type {PerformanceEntry & { hadRecentInput?: boolean, value?: number }} */ (raw);
        if (!entry.hadRecentInput && typeof entry.value === "number") {
          state.cls += entry.value;
          state.clsEntries += 1;
        }
      }
    }).observe({ type: "layout-shift", buffered: true });
  } catch {
    // Browser without layout-shift observer.
  }

  try {
    new PerformanceObserver((list) => {
      for (const entry of list.getEntries()) {
        state.longTasks.push({ startTime: entry.startTime, duration: entry.duration });
      }
    }).observe({ type: "longtask", buffered: true });
  } catch {
    // Browser without longtask observer.
  }

  const pollMilestones = () => {
    const now = performance.now();
    const block = document.querySelector("[data-atlas-grid]");
    if (block instanceof HTMLElement) {
      const stage = block.dataset.atlasCanvasStage;
      const ready = block.dataset.atlasCanvasReady === "true";
      const controller = block.atlasCanvas;
      if (
        state.firstCanvasPaintMs === null &&
        controller !== undefined &&
        controller.state().renders > 0
      ) {
        state.firstCanvasPaintMs = now;
      }
      if (state.primaryStageMs === null && (stage === "primary" || stage === "complete" || ready)) {
        state.primaryStageMs = now;
      }
      if (state.readyMs === null && ready) {
        state.readyMs = now;
      }
    }
    if (state.readyMs === null && now < 60_000) {
      requestAnimationFrame(pollMilestones);
    }
  };
  requestAnimationFrame(pollMilestones);
};
