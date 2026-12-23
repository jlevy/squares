// Progressive enhancement for the Results Activity stacked bar chart (news.html and homepage #news).
//
// Wires the By Week / By Day granularity toggle, clickable result-type legend filters
// (dynamically re-stacking segments S5 -> S1 from the baseline and rescaling the y-axis),
// and an accessible hover/keyboard-focus tooltip clamped inside the chart stage.
// Without scripts, the pre-rendered Weekly SVG and legend remain fully legible.

(() => {
  const SVG_NS = "http://www.w3.org/2000/svg";
  /** @type {readonly number[]} */
  const SIG_ORDER = [5, 4, 3, 2, 1];
  /** @type {Readonly<Record<string, string>>} */
  const TYPE_LABELS = {
    optimality: "Optimality",
    formalization: "Formalization & audits",
    "lower-bound": "Lower bounds",
    "upper-bound": "Upper bounds",
    structure: "Exact sides & structure",
  };
  /** @type {readonly string[]} */
  const TYPE_ORDER = ["optimality", "formalization", "lower-bound", "upper-bound", "structure"];

  /**
   * Choose a clean integer y-axis ceiling and 3-5 tick positions matching activity_chart.py.
   * @param {number} peak
   * @returns {{ top: number, ticks: number[] }}
   */
  function niceYMax(peak) {
    if (peak <= 0) {
      return { top: 4, ticks: [0, 2, 4] };
    }
    const rawStep = peak / 4;
    const magnitude = 10 ** Math.floor(Math.log10(rawStep));
    let step = magnitude;
    for (const mult of [1, 2, 2.5, 5, 10]) {
      const candidate = mult * magnitude;
      if (candidate >= rawStep) {
        step = Math.ceil(candidate);
        break;
      }
    }
    step = Math.max(1, step);
    const top = Math.ceil(peak / step) * step;
    /** @type {number[]} */
    const ticks = [];
    for (let v = 0; v <= top; v += step) {
      ticks.push(v);
    }
    return { top, ticks };
  }

  /**
   * Parse the JSON bucket metadata stored on one bar column.
   * @param {Element} col
   * @returns {{ label: string, start: string, end: string, total: number, cells: [number, string, number][] } | null}
   */
  function parseBucket(col) {
    const raw = col.getAttribute("data-activity-bucket");
    if (!raw) {
      return null;
    }
    try {
      return JSON.parse(raw);
    } catch {
      return null;
    }
  }

  /**
   * Wire one `[data-activity-chart]` figure.
   * @param {HTMLElement} root
   */
  function enhanceChart(root) {
    const granButtons = [...root.querySelectorAll("button[data-activity-granularity]")];
    const panels = [...root.querySelectorAll("[data-activity-panel]")].filter(
      (el) => el instanceof HTMLElement,
    );
    const typeButtons = [...root.querySelectorAll("button[data-activity-type]")];
    const resetButton = root.querySelector("button[data-activity-reset]");
    const summaryEl = root.querySelector("[data-activity-summary]");
    const rawStage = root.querySelector("[data-activity-stage]");
    const rawTooltip = root.querySelector("[data-activity-tooltip]");

    if (!(rawStage instanceof HTMLElement) || !(rawTooltip instanceof HTMLElement)) {
      return;
    }
    const stageEl = rawStage;
    const tooltipEl = rawTooltip;

    let granularity = root.dataset.granularity === "day" ? "day" : "week";
    const activeTypes = new Set(TYPE_ORDER);
    /** @type {Element | null} */
    let activeCol = null;

    /**
     * Re-stack all segments in one SVG panel for `activeTypes` and rescale its y-axis.
     * @param {SVGSVGElement} svg
     */
    function restackSvg(svg) {
      const plotBottom = Number(svg.getAttribute("data-plot-bottom") || "170");
      const plotHeight = Number(svg.getAttribute("data-plot-height") || "158");
      const cols = [...svg.querySelectorAll("[data-activity-col]")];

      let peak = 0;
      let visibleTotal = 0;
      let activeBins = 0;
      for (const col of cols) {
        let colSum = 0;
        for (const seg of col.querySelectorAll(".site-activity-seg")) {
          const typeKey = seg.getAttribute("data-type") || "";
          const count = Number(seg.getAttribute("data-count") || "0");
          if (activeTypes.has(typeKey)) {
            colSum += count;
          }
        }
        visibleTotal += colSum;
        if (colSum > 0) {
          activeBins += 1;
        }
        if (colSum > peak) {
          peak = colSum;
        }
      }

      const { top, ticks } = niceYMax(peak);
      const scale = top > 0 ? plotHeight / top : 0;

      // Redraw horizontal gridlines & y-axis labels cleanly.
      const grid = svg.querySelector("[data-activity-grid]");
      if (grid) {
        const lineRef = grid.querySelector("line");
        const x1 = lineRef?.getAttribute("x1") || "32";
        const x2 = lineRef?.getAttribute("x2") || "690";
        const labelX = String(Number(x1) - 6);
        grid.textContent = "";
        for (const tick of ticks) {
          const y = plotBottom - tick * scale;
          const line = document.createElementNS(SVG_NS, "line");
          line.setAttribute("class", tick === 0 ? "site-activity-axis" : "site-activity-gridline");
          line.setAttribute("x1", x1);
          line.setAttribute("x2", x2);
          line.setAttribute("y1", y.toFixed(2));
          line.setAttribute("y2", y.toFixed(2));
          grid.appendChild(line);

          const text = document.createElementNS(SVG_NS, "text");
          text.setAttribute("class", "site-activity-ylabel");
          text.setAttribute("x", labelX);
          text.setAttribute("y", (y + 3.5).toFixed(2));
          text.setAttribute("text-anchor", "end");
          text.textContent = String(tick);
          grid.appendChild(text);
        }
      }

      // Re-stack every bar strictly S5 -> S1 from plotBottom upward.
      for (const col of cols) {
        let yCursor = plotBottom;
        for (const seg of col.querySelectorAll(".site-activity-seg")) {
          const typeKey = seg.getAttribute("data-type") || "";
          const count = Number(seg.getAttribute("data-count") || "0");
          if (!activeTypes.has(typeKey) || count <= 0) {
            seg.setAttribute("height", "0");
            seg.setAttribute("y", yCursor.toFixed(2));
            seg.setAttribute("data-hidden", "true");
          } else {
            const h = count * scale;
            const yTop = yCursor - h;
            seg.setAttribute("y", yTop.toFixed(2));
            seg.setAttribute("height", h.toFixed(2));
            seg.removeAttribute("data-hidden");
            yCursor = yTop;
          }
        }
      }

      return { visibleTotal, peak, bins: cols.length, activeBins };
    }

    /**
     * Render and position the tooltip for a hovered or focused column.
     * @param {Element} col
     */
    function showTooltip(col) {
      const bucket = parseBucket(col);
      if (!bucket) {
        return;
      }
      activeCol = col;
      const filteredCells = bucket.cells.filter(([, typeKey]) => activeTypes.has(typeKey));
      const total = filteredCells.reduce((acc, [, , n]) => acc + n, 0);

      /** @type {Record<number, number>} */
      const bySig = {};
      /** @type {Record<string, number>} */
      const byType = {};
      for (const [sig, typeKey, n] of filteredCells) {
        bySig[sig] = (bySig[sig] || 0) + n;
        byType[typeKey] = (byType[typeKey] || 0) + n;
      }

      tooltipEl.textContent = "";

      const header = document.createElement("div");
      header.className = "site-activity-tip-head";
      const labelSpan = document.createElement("strong");
      labelSpan.textContent = bucket.label;
      const totalSpan = document.createElement("span");
      totalSpan.className = "site-activity-tip-total";
      totalSpan.textContent = `${total} result${total === 1 ? "" : "s"}`;
      header.append(labelSpan, totalSpan);
      tooltipEl.appendChild(header);

      if (total > 0) {
        const sigRow = document.createElement("div");
        sigRow.className = "site-activity-tip-sigs";
        for (const sig of SIG_ORDER) {
          const n = bySig[sig] || 0;
          if (n > 0) {
            const chip = document.createElement("span");
            chip.className = "site-activity-tip-sig";
            chip.setAttribute("data-s", String(sig));
            chip.textContent = `S${sig}: ${n}`;
            sigRow.appendChild(chip);
          }
        }
        tooltipEl.appendChild(sigRow);

        const typeList = document.createElement("ul");
        typeList.className = "site-activity-tip-types";
        for (const typeKey of TYPE_ORDER) {
          const n = byType[typeKey] || 0;
          if (n > 0) {
            const li = document.createElement("li");
            const dot = document.createElement("span");
            dot.className = "site-activity-swatch";
            dot.setAttribute("data-type", typeKey);
            dot.setAttribute("data-s", "4");
            const name = document.createElement("span");
            name.textContent = TYPE_LABELS[typeKey] || typeKey;
            const val = document.createElement("b");
            val.textContent = String(n);
            li.append(dot, name, val);
            typeList.appendChild(li);
          }
        }
        tooltipEl.appendChild(typeList);
      }

      tooltipEl.hidden = false;

      // Position neatly beside the bar column (never covering the hovered bar or legend).
      const stageRect = stageEl.getBoundingClientRect();
      const hitRect = (col.querySelector(".site-activity-hit") || col).getBoundingClientRect();
      const tipRect = tooltipEl.getBoundingClientRect();
      const colLeft = hitRect.left - stageRect.left;
      const colRight = hitRect.right - stageRect.left;
      const gap = 12;
      const placeLeft = colLeft > stageRect.width * 0.55;
      const desiredLeft = placeLeft ? colLeft - tipRect.width - gap : colRight + gap;
      const clampedLeft = Math.max(8, Math.min(desiredLeft, stageRect.width - tipRect.width - 8));
      const clampedTop = Math.max(4, Math.min(10, stageRect.height - tipRect.height - 4));
      tooltipEl.style.left = `${clampedLeft}px`;
      tooltipEl.style.top = `${clampedTop}px`;
    }

    function hideTooltip() {
      activeCol = null;
      tooltipEl.hidden = true;
    }

    function sync() {
      root.dataset.granularity = granularity;
      for (const btn of granButtons) {
        btn.setAttribute(
          "aria-pressed",
          String(btn.getAttribute("data-activity-granularity") === granularity),
        );
      }
      for (const panel of panels) {
        panel.hidden = panel.dataset.activityPanel !== granularity;
      }
      for (const btn of typeButtons) {
        const key = btn.getAttribute("data-activity-type") || "";
        btn.setAttribute("aria-pressed", String(activeTypes.has(key)));
      }
      const isFiltered = activeTypes.size < TYPE_ORDER.length;
      if (resetButton instanceof HTMLElement) {
        resetButton.hidden = !isFiltered;
      }

      const activePanel = panels.find((p) => p.dataset.activityPanel === granularity);
      const svg = activePanel?.querySelector("svg");
      if (svg instanceof SVGSVGElement) {
        const stats = restackSvg(svg);
        if (summaryEl instanceof HTMLElement) {
          const sinceLabel = summaryEl.dataset.sinceLabel || "2026";
          if (!isFiltered) {
            summaryEl.textContent =
              granularity === "week"
                ? summaryEl.dataset.weekSummary || ""
                : summaryEl.dataset.daySummary || "";
          } else if (granularity === "week") {
            summaryEl.textContent = `${stats.visibleTotal} filtered since ${sinceLabel} · ${stats.bins} weeks · peak ${stats.peak}/wk`;
          } else {
            summaryEl.textContent = `${stats.visibleTotal} filtered since ${sinceLabel} · ${stats.bins} days (${stats.activeBins} active) · peak ${stats.peak}/day`;
          }
        }
      }
      if (activeCol && activePanel?.contains(activeCol)) {
        showTooltip(activeCol);
      } else {
        hideTooltip();
      }
    }

    for (const btn of granButtons) {
      btn.addEventListener("click", () => {
        const next = btn.getAttribute("data-activity-granularity");
        if (next === "week" || next === "day") {
          granularity = next;
          hideTooltip();
          sync();
        }
      });
    }

    for (const btn of typeButtons) {
      btn.addEventListener("click", () => {
        const key = btn.getAttribute("data-activity-type");
        if (!key) {
          return;
        }
        // If all types are currently active, clicking one isolates it for quick comparison;
        // otherwise toggle it on/off (restoring all if the last active type is unchecked).
        if (activeTypes.size === TYPE_ORDER.length) {
          activeTypes.clear();
          activeTypes.add(key);
        } else if (activeTypes.has(key)) {
          activeTypes.delete(key);
          if (activeTypes.size === 0) {
            for (const k of TYPE_ORDER) {
              activeTypes.add(k);
            }
          }
        } else {
          activeTypes.add(key);
        }
        sync();
      });
    }

    if (resetButton instanceof HTMLElement) {
      resetButton.addEventListener("click", () => {
        for (const k of TYPE_ORDER) {
          activeTypes.add(k);
        }
        sync();
      });
    }

    for (const col of root.querySelectorAll("[data-activity-col]")) {
      col.addEventListener("mouseenter", () => showTooltip(col));
      col.addEventListener("focus", () => showTooltip(col));
      col.addEventListener("click", () => showTooltip(col));
    }
    stageEl.addEventListener("mouseleave", hideTooltip);
    root.addEventListener("keydown", (event) => {
      if (event.key === "Escape") {
        hideTooltip();
      }
    });
  }

  for (const el of document.querySelectorAll("[data-activity-chart]")) {
    if (el instanceof HTMLElement) {
      enhanceChart(el);
    }
  }
})();
