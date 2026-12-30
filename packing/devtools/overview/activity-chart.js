// Progressive enhancement for the Results Activity stacked bar chart (news.html and homepage #news).
//
// Wires the By Year / By Week / By Day granularity toggle (materializing the Daily and
// By-Year SVGs lazily from a single compact JSON data script to keep initial HTML light),
// the By Type / By Significance color and key toggle, clickable legend filters
// (dynamically re-stacking segments S5 -> S1 from the baseline, rescaling the y-axis, and
// applying an honest broken-axis cap on the By-Year view when one modern year dwarfs
// earlier decades), and an accessible hover/keyboard-focus tooltip clamped inside the
// chart stage. Without scripts, the pre-rendered Weekly SVG and key remain fully legible
// with identical layout geometry.

(() => {
  const SVG_NS = "http://www.w3.org/2000/svg";
  /** @type {readonly number[]} */
  const SIG_ORDER = [5, 4, 3, 2, 1];
  /** @type {readonly string[]} */
  const MONTHS = [
    "Jan",
    "Feb",
    "Mar",
    "Apr",
    "May",
    "Jun",
    "Jul",
    "Aug",
    "Sep",
    "Oct",
    "Nov",
    "Dec",
  ];
  /** @type {Readonly<Record<string, string>>} */
  const TYPE_LABELS = {
    optimality: "Optimality",
    formalization: "Formalization & audits",
    "lower-bound": "Lower bounds",
    "upper-bound": "Upper bounds",
    structure: "Exact sides & structure",
  };
  /** @type {Readonly<Record<string, string>>} */
  const TYPE_SHORT_LABELS = {
    optimality: "Optimality",
    formalization: "Formalization",
    "lower-bound": "Lower bounds",
    "upper-bound": "Upper bounds",
    structure: "Exact & structure",
  };
  /** @type {readonly string[]} */
  const TYPE_ORDER = ["optimality", "formalization", "lower-bound", "upper-bound", "structure"];
  const MAX_TOOLTIP_CREDITS = 16;

  /**
   * @typedef {[number, number, ...number[]]} ActivityItem
   * @typedef {{
   *   view: [number, number, number, number, number, number],
   *   yMax: number,
   *   yTicks: number[],
   *   xTicks: [number, string][],
   *   d0: string,
   *   names: string[],
   *   days: ActivityItem[][],
   *   y0?: number,
   *   yEnd?: number,
   *   earlierYears?: Record<string, ActivityItem[]>,
   * }} ActivityPayload
   * @typedef {{ year: number, month: number, day: number, startWeekday: number }} SeriesOrigin
   * @typedef {{ years: number[], itemsByYear: ActivityItem[][] }} YearSeries
   */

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
   * Read bucket metadata directly from one `<g data-activity-col>` and its `<rect>` children.
   * @param {Element} col
   * @returns {{ label: string, cells: [number, string, number][] }}
   */
  function readBucket(col) {
    const label = col.getAttribute("data-label") || "";
    /** @type {[number, string, number][]} */
    const cells = [];
    for (const seg of col.querySelectorAll(".site-activity-seg")) {
      const sig = Number(seg.getAttribute("data-s") || "0");
      const typeKey = seg.getAttribute("data-type") || "";
      const count = Number(seg.getAttribute("data-count") || "0");
      if (sig > 0 && typeKey && count > 0) {
        cells.push([sig, typeKey, count]);
      }
    }
    return { label, cells };
  }

  /**
   * Parse the compact JSON payload carrying both daily SVG data and bar credit items.
   * @param {HTMLElement} root
   * @returns {ActivityPayload | null}
   */
  function readPayload(root) {
    const dataEl = root.querySelector("script[data-activity-daily]");
    if (!dataEl?.textContent) {
      return null;
    }
    try {
      /** @type {ActivityPayload} */
      const parsed = JSON.parse(dataEl.textContent);
      return parsed;
    } catch {
      return null;
    }
  }

  /**
   * Parse `YYYY-MM-DD` start date into UTC parts and Monday=0..Sunday=6 weekday.
   * @param {string} iso
   * @returns {SeriesOrigin}
   */
  function parseOrigin(iso) {
    const [y = 2026, m = 1, d = 1] = iso.split("-").map((part) => Number.parseInt(part, 10));
    const startWeekday = (new Date(Date.UTC(y, m - 1, d)).getUTCDay() + 6) % 7;
    return { year: y, month: m, day: d, startWeekday };
  }

  /**
   * Format calendar day `origin + dayIdx` matching Python's `_day_label` (`16 Dec 2026`).
   * @param {SeriesOrigin} origin
   * @param {number} dayIdx
   * @returns {string}
   */
  function formatDayLabel(origin, dayIdx) {
    const dt = new Date(Date.UTC(origin.year, origin.month - 1, origin.day + dayIdx));
    const mon = MONTHS[dt.getUTCMonth()] || "";
    return `${dt.getUTCDate()} ${mon} ${dt.getUTCFullYear()}`;
  }

  /**
   * Aggregate per-result items for one day into `(sig, typeKey, count)` cells in
   * deterministic `SIG_ORDER` × `TYPE_ORDER` stacking order.
   * @param {ActivityItem[]} items
   * @returns {[number, string, number][]}
   */
  function cellsFromItems(items) {
    /** @type {Map<string, number>} */
    const counts = new Map();
    for (const item of items) {
      const [sig, typeIdx] = item;
      const typeKey = TYPE_ORDER[typeIdx];
      if (!typeKey) {
        continue;
      }
      const key = `${sig}:${typeKey}`;
      counts.set(key, (counts.get(key) || 0) + 1);
    }
    /** @type {[number, string, number][]} */
    const cells = [];
    for (const sig of SIG_ORDER) {
      for (const typeKey of TYPE_ORDER) {
        const n = counts.get(`${sig}:${typeKey}`) || 0;
        if (n > 0) {
          cells.push([sig, typeKey, n]);
        }
      }
    }
    return cells;
  }

  /**
   * Build the full-span yearly series (`y0..yEnd`) combining `earlierYears` (pre-SERIES_START)
   * with modern `days` items mapped to their calendar year.
   * @param {ActivityPayload | null} payload
   * @param {SeriesOrigin | null} origin
   * @returns {YearSeries | null}
   */
  function buildYearSeries(payload, origin) {
    if (!payload || !origin || !Array.isArray(payload.days)) {
      return null;
    }
    const y0 = typeof payload.y0 === "number" ? payload.y0 : origin.year;
    const yEnd = typeof payload.yEnd === "number" ? payload.yEnd : origin.year;
    if (yEnd < y0) {
      return null;
    }
    const earlier = payload.earlierYears || {};
    /** @type {number[]} */
    const years = [];
    /** @type {ActivityItem[][]} */
    const itemsByYear = [];
    /** @type {Map<number, number>} */
    const yearToIdx = new Map();
    for (let y = y0; y <= yEnd; y += 1) {
      yearToIdx.set(y, years.length);
      years.push(y);
      const prior = earlier[String(y)];
      itemsByYear.push(Array.isArray(prior) ? [...prior] : []);
    }
    for (let d = 0; d < payload.days.length; d += 1) {
      const items = payload.days[d];
      if (!items || items.length === 0) {
        continue;
      }
      const dt = new Date(Date.UTC(origin.year, origin.month - 1, origin.day + d));
      const idx = yearToIdx.get(dt.getUTCFullYear());
      if (idx === undefined) {
        continue;
      }
      const bucket = itemsByYear[idx];
      if (bucket) {
        for (const item of items) {
          bucket.push(item);
        }
      }
    }
    return { years, itemsByYear };
  }

  /**
   * Collect primary contributor credits for one bar, filtered by the active legend state,
   * sorted by significance descending (S5 -> S1) then time ascending, and deduplicated
   * preserving first-seen priority.
   * @param {ActivityPayload | null} payload
   * @param {SeriesOrigin | null} origin
   * @param {YearSeries | null} yearSeries
   * @param {"year" | "week" | "day"} gran
   * @param {number} colIdx
   * @param {(sig: number, typeKey: string) => boolean} isVisible
   * @returns {{ name: string, count: number }[]}
   */
  function collectBarCredits(payload, origin, yearSeries, gran, colIdx, isVisible) {
    if (!payload || !origin || !Array.isArray(payload.names) || !Array.isArray(payload.days)) {
      return [];
    }
    /** @type {{ sig: number, dayIdx: number, itemIdx: number, nameIndices: number[] }[]} */
    const matching = [];
    if (gran === "year") {
      const items = yearSeries?.itemsByYear[colIdx];
      if (items) {
        for (let i = 0; i < items.length; i += 1) {
          const item = items[i];
          if (!item) {
            continue;
          }
          const [sig, typeIdx, ...nameIndices] = item;
          const typeKey = TYPE_ORDER[typeIdx] || "";
          if (typeKey && isVisible(sig, typeKey)) {
            matching.push({ sig, dayIdx: 0, itemIdx: i, nameIndices });
          }
        }
      }
    } else {
      const startDay = gran === "day" ? colIdx : Math.max(0, colIdx * 7 - origin.startWeekday);
      const endDay =
        gran === "day"
          ? Math.min(payload.days.length - 1, colIdx)
          : Math.min(payload.days.length - 1, (colIdx + 1) * 7 - origin.startWeekday - 1);

      for (let d = startDay; d <= endDay; d += 1) {
        const items = payload.days[d];
        if (!items) {
          continue;
        }
        for (let i = 0; i < items.length; i += 1) {
          const item = items[i];
          if (!item) {
            continue;
          }
          const [sig, typeIdx, ...nameIndices] = item;
          const typeKey = TYPE_ORDER[typeIdx] || "";
          if (typeKey && isVisible(sig, typeKey)) {
            matching.push({ sig, dayIdx: d, itemIdx: i, nameIndices });
          }
        }
      }
    }

    matching.sort((a, b) => b.sig - a.sig || a.dayIdx - b.dayIdx || a.itemIdx - b.itemIdx);

    /** @type {Map<string, number>} */
    const counts = new Map();
    for (const entry of matching) {
      for (const nameIdx of entry.nameIndices) {
        const name = payload.names[nameIdx];
        if (!name) {
          continue;
        }
        counts.set(name, (counts.get(name) || 0) + 1);
      }
    }

    /** @type {{ name: string, count: number }[]} */
    const result = [];
    for (const [name, count] of counts) {
      result.push({ name, count });
    }
    return result;
  }

  /**
   * Build the By-Year inline SVG lazily from the parsed activity payload.
   * Segment heights and broken-axis cap overlays are positioned by `restackSvg`.
   * @param {HTMLElement} panel
   * @param {ActivityPayload | null} payload
   * @param {YearSeries | null} yearSeries
   * @param {(col: Element) => void} bindCol
   */
  function ensureYearSvg(panel, payload, yearSeries, bindCol) {
    if (panel.querySelector("svg") || !payload || !yearSeries) {
      return;
    }
    const [vw, vh, padL, padR, padT, padB] = payload.view;
    const plotW = vw - padL - padR;
    const plotH = vh - padT - padB;
    const plotBottom = padT + plotH;
    const count = Math.max(1, yearSeries.years.length);
    const slot = plotW / count;
    const gap = Math.max(1.2, Math.min(4.0, slot * 0.22));
    const barW = Math.max(1.8, slot - gap);

    const svg = document.createElementNS(SVG_NS, "svg");
    svg.setAttribute("class", "site-activity-svg");
    svg.setAttribute("viewBox", `0 0 ${vw} ${vh}`);
    svg.setAttribute("role", "img");
    svg.setAttribute(
      "aria-label",
      "Published results per year across the all-time timeline, stacked from S5 (most significant, darkest) at the bottom to S1 (lightest) at the top, color-coded by result type",
    );
    svg.setAttribute("data-activity-svg", "year");
    svg.setAttribute("data-plot-top", String(padT));
    svg.setAttribute("data-plot-bottom", String(plotBottom));
    svg.setAttribute("data-plot-height", String(plotH));
    svg.setAttribute("data-pad-left", String(padL));
    svg.setAttribute("data-pad-right", String(padR));
    svg.setAttribute("data-view-width", String(vw));

    const grid = document.createElementNS(SVG_NS, "g");
    grid.setAttribute("class", "site-activity-grid");
    grid.setAttribute("data-activity-grid", "true");
    const axis = document.createElementNS(SVG_NS, "line");
    axis.setAttribute("class", "site-activity-axis");
    axis.setAttribute("x1", String(padL));
    axis.setAttribute("x2", String(vw - padR));
    axis.setAttribute("y1", String(plotBottom));
    axis.setAttribute("y2", String(plotBottom));
    grid.appendChild(axis);
    svg.appendChild(grid);

    const xaxis = document.createElementNS(SVG_NS, "g");
    xaxis.setAttribute("class", "site-activity-xaxis");
    const step = count > 36 ? 5 : count > 18 ? 2 : 1;
    /** @type {number[]} */
    const tickIndices = [];
    for (let i = 0; i < count; i += 1) {
      const y = yearSeries.years[i] || 0;
      if (i === 0 || i === count - 1 || y % step === 0) {
        const prev = tickIndices[tickIndices.length - 1];
        if (prev !== undefined && i === count - 1 && i - prev < 3) {
          tickIndices[tickIndices.length - 1] = i;
        } else if (prev === undefined || i - prev >= Math.max(2, step - 1)) {
          tickIndices.push(i);
        }
      }
    }
    for (const idx of tickIndices) {
      const cx = padL + (idx + 0.5) * slot;
      const tickLine = document.createElementNS(SVG_NS, "line");
      tickLine.setAttribute("class", "site-activity-xtick");
      tickLine.setAttribute("x1", cx.toFixed(2));
      tickLine.setAttribute("x2", cx.toFixed(2));
      tickLine.setAttribute("y1", String(plotBottom));
      tickLine.setAttribute("y2", String(plotBottom + 4));
      xaxis.appendChild(tickLine);

      const text = document.createElementNS(SVG_NS, "text");
      text.setAttribute("class", "site-activity-xlabel");
      text.setAttribute("x", cx.toFixed(2));
      text.setAttribute("y", String(plotBottom + 17));
      text.setAttribute("text-anchor", "middle");
      text.textContent = String(yearSeries.years[idx] || "");
      xaxis.appendChild(text);
    }
    svg.appendChild(xaxis);

    const bars = document.createElementNS(SVG_NS, "g");
    bars.setAttribute("class", "site-activity-bars");
    yearSeries.years.forEach((year, idx) => {
      const items = yearSeries.itemsByYear[idx] || [];
      const label = String(year);
      const cells = cellsFromItems(items);
      const slotX = padL + idx * slot;
      const barX = slotX + gap / 2;
      const total = items.length;
      const col = document.createElementNS(SVG_NS, "g");
      col.setAttribute("class", "site-activity-col");
      col.setAttribute("tabindex", "0");
      col.setAttribute("role", "button");
      col.setAttribute("aria-label", `${label}: ${total} result${total === 1 ? "" : "s"}`);
      col.setAttribute("data-activity-col", String(idx));
      col.setAttribute("data-label", label);
      col.setAttribute("data-bar-x", barX.toFixed(2));
      col.setAttribute("data-bar-w", barW.toFixed(2));

      const hit = document.createElementNS(SVG_NS, "rect");
      hit.setAttribute("class", "site-activity-hit");
      hit.setAttribute("x", slotX.toFixed(2));
      hit.setAttribute("y", String(padT));
      hit.setAttribute("width", slot.toFixed(2));
      hit.setAttribute("height", String(plotH));
      col.appendChild(hit);

      for (const [sig, typeKey, n] of cells) {
        const rect = document.createElementNS(SVG_NS, "rect");
        rect.setAttribute("class", "site-activity-seg");
        rect.setAttribute("data-s", String(sig));
        rect.setAttribute("data-type", typeKey);
        rect.setAttribute("data-count", String(n));
        rect.setAttribute("x", barX.toFixed(2));
        rect.setAttribute("y", String(plotBottom));
        rect.setAttribute("width", barW.toFixed(2));
        rect.setAttribute("height", "0");
        col.appendChild(rect);
      }
      bindCol(col);
      bars.appendChild(col);
    });
    svg.appendChild(bars);
    panel.appendChild(svg);
  }

  /**
   * Build the Daily inline SVG lazily from the parsed activity payload.
   * @param {HTMLElement} panel
   * @param {ActivityPayload | null} payload
   * @param {SeriesOrigin | null} origin
   * @param {(col: Element) => void} bindCol
   */
  function ensureDailySvg(panel, payload, origin, bindCol) {
    if (panel.querySelector("svg") || !payload || !origin) {
      return;
    }
    const [vw, vh, padL, padR, padT, padB] = payload.view;
    const plotW = vw - padL - padR;
    const plotH = vh - padT - padB;
    const plotBottom = padT + plotH;
    const count = Math.max(1, payload.days.length);
    const slot = plotW / count;
    const gap = Math.max(0.5, slot * 0.18);
    const barW = Math.max(1.4, slot - gap);
    const scale = payload.yMax > 0 ? plotH / payload.yMax : 0;

    const svg = document.createElementNS(SVG_NS, "svg");
    svg.setAttribute("class", "site-activity-svg");
    svg.setAttribute("viewBox", `0 0 ${vw} ${vh}`);
    svg.setAttribute("role", "img");
    svg.setAttribute(
      "aria-label",
      "Published results per day, stacked from S5 (most significant, darkest) at the bottom to S1 (lightest) at the top, color-coded by result type",
    );
    svg.setAttribute("data-activity-svg", "day");
    svg.setAttribute("data-plot-top", String(padT));
    svg.setAttribute("data-plot-bottom", String(plotBottom));
    svg.setAttribute("data-plot-height", String(plotH));
    svg.setAttribute("data-y-max", String(payload.yMax));

    const grid = document.createElementNS(SVG_NS, "g");
    grid.setAttribute("class", "site-activity-grid");
    grid.setAttribute("data-activity-grid", "true");
    for (const tick of payload.yTicks) {
      const y = plotBottom - tick * scale;
      const line = document.createElementNS(SVG_NS, "line");
      line.setAttribute("class", tick === 0 ? "site-activity-axis" : "site-activity-gridline");
      line.setAttribute("x1", String(padL));
      line.setAttribute("x2", String(vw - padR));
      line.setAttribute("y1", y.toFixed(2));
      line.setAttribute("y2", y.toFixed(2));
      grid.appendChild(line);

      const text = document.createElementNS(SVG_NS, "text");
      text.setAttribute("class", "site-activity-ylabel");
      text.setAttribute("x", String(padL - 6));
      text.setAttribute("y", (y + 3.5).toFixed(2));
      text.setAttribute("text-anchor", "end");
      text.textContent = String(tick);
      grid.appendChild(text);
    }
    svg.appendChild(grid);

    const xaxis = document.createElementNS(SVG_NS, "g");
    xaxis.setAttribute("class", "site-activity-xaxis");
    for (const [idx, label] of payload.xTicks) {
      const cx = padL + (idx + 0.5) * slot;
      const tickLine = document.createElementNS(SVG_NS, "line");
      tickLine.setAttribute("class", "site-activity-xtick");
      tickLine.setAttribute("x1", cx.toFixed(2));
      tickLine.setAttribute("x2", cx.toFixed(2));
      tickLine.setAttribute("y1", String(plotBottom));
      tickLine.setAttribute("y2", String(plotBottom + 4));
      xaxis.appendChild(tickLine);

      const text = document.createElementNS(SVG_NS, "text");
      text.setAttribute("class", "site-activity-xlabel");
      text.setAttribute("x", cx.toFixed(2));
      text.setAttribute("y", String(plotBottom + 17));
      text.setAttribute("text-anchor", "middle");
      text.textContent = label;
      xaxis.appendChild(text);
    }
    svg.appendChild(xaxis);

    const bars = document.createElementNS(SVG_NS, "g");
    bars.setAttribute("class", "site-activity-bars");
    payload.days.forEach((items, idx) => {
      const label = formatDayLabel(origin, idx);
      const cells = cellsFromItems(items);
      const slotX = padL + idx * slot;
      const barX = slotX + gap / 2;
      const total = items.length;
      const col = document.createElementNS(SVG_NS, "g");
      col.setAttribute("class", "site-activity-col");
      col.setAttribute("tabindex", "0");
      col.setAttribute("role", "button");
      col.setAttribute("aria-label", `${label}: ${total} result${total === 1 ? "" : "s"}`);
      col.setAttribute("data-activity-col", String(idx));
      col.setAttribute("data-label", label);

      const hit = document.createElementNS(SVG_NS, "rect");
      hit.setAttribute("class", "site-activity-hit");
      hit.setAttribute("x", slotX.toFixed(2));
      hit.setAttribute("y", String(padT));
      hit.setAttribute("width", slot.toFixed(2));
      hit.setAttribute("height", String(plotH));
      col.appendChild(hit);

      let yCursor = plotBottom;
      for (const [sig, typeKey, n] of cells) {
        const h = n * scale;
        const yTop = yCursor - h;
        const rect = document.createElementNS(SVG_NS, "rect");
        rect.setAttribute("class", "site-activity-seg");
        rect.setAttribute("data-s", String(sig));
        rect.setAttribute("data-type", typeKey);
        rect.setAttribute("data-count", String(n));
        rect.setAttribute("x", barX.toFixed(2));
        rect.setAttribute("y", yTop.toFixed(2));
        rect.setAttribute("width", barW.toFixed(2));
        rect.setAttribute("height", h.toFixed(2));
        col.appendChild(rect);
        yCursor = yTop;
      }
      bindCol(col);
      bars.appendChild(col);
    });
    svg.appendChild(bars);
    panel.appendChild(svg);
  }

  /**
   * Wire one `[data-activity-chart]` figure.
   * @param {HTMLElement} root
   */
  function enhanceChart(root) {
    const granButtons = [...root.querySelectorAll("button[data-activity-granularity]")];
    const modeButtons = [...root.querySelectorAll("button[data-activity-mode]")];
    const panels = [...root.querySelectorAll("[data-activity-panel]")].filter(
      (el) => el instanceof HTMLElement,
    );
    const keyPanels = [...root.querySelectorAll("[data-activity-key]")].filter(
      (el) => el instanceof HTMLElement,
    );
    const typeButtons = [...root.querySelectorAll("button[data-activity-type]")];
    const sigButtons = [...root.querySelectorAll("button[data-activity-sig]")];
    const resetTypeBtn = root.querySelector('button[data-activity-reset="type"]');
    const resetSigBtn = root.querySelector('button[data-activity-reset="significance"]');
    const summaryEl = root.querySelector("[data-activity-summary]");
    const rawStage = root.querySelector("[data-activity-stage]");
    const rawTooltip = root.querySelector("[data-activity-tooltip]");

    if (!(rawStage instanceof HTMLElement) || !(rawTooltip instanceof HTMLElement)) {
      return;
    }
    const stageEl = rawStage;
    const tooltipEl = rawTooltip;
    const payload = readPayload(root);
    const origin = payload?.d0 ? parseOrigin(payload.d0) : null;
    const yearSeries = buildYearSeries(payload, origin);

    /** @type {"year" | "week" | "day"} */
    let granularity =
      root.dataset.granularity === "day"
        ? "day"
        : root.dataset.granularity === "year"
          ? "year"
          : "week";
    let colorMode = root.dataset.colorMode === "significance" ? "significance" : "type";
    const activeTypes = new Set(TYPE_ORDER);
    const activeSigs = new Set(SIG_ORDER);
    /** @type {Element | null} */
    let activeCol = null;

    /**
     * Whether a `(sig, typeKey)` cell passes the active mode's legend filter.
     * @param {number} sig
     * @param {string} typeKey
     */
    function cellVisible(sig, typeKey) {
      return colorMode === "significance" ? activeSigs.has(sig) : activeTypes.has(typeKey);
    }

    function isFiltered() {
      return colorMode === "significance"
        ? activeSigs.size < SIG_ORDER.length
        : activeTypes.size < TYPE_ORDER.length;
    }

    /**
     * Re-stack all segments in one SVG panel for the active filter and rescale its y-axis.
     * In the By-Year view, applies an honest broken-axis cap whenever `peak > 4 * secondPeak`
     * so earlier decades remain tall and proportional while the capped bar displays its
     * exact count and diagonal break glyph.
     * @param {SVGSVGElement} svg
     */
    function restackSvg(svg) {
      const plotTop = Number(svg.getAttribute("data-plot-top") || "12");
      const plotBottom = Number(svg.getAttribute("data-plot-bottom") || "170");
      const plotHeight = Number(svg.getAttribute("data-plot-height") || "158");
      const isYear = svg.getAttribute("data-activity-svg") === "year";
      const cols = [...svg.querySelectorAll("[data-activity-col]")];

      /** @type {number[]} */
      const colSums = [];
      let peak = 0;
      let secondPeak = 0;
      let visibleTotal = 0;
      let activeBins = 0;
      for (const col of cols) {
        let colSum = 0;
        for (const seg of col.querySelectorAll(".site-activity-seg")) {
          const sig = Number(seg.getAttribute("data-s") || "0");
          const typeKey = seg.getAttribute("data-type") || "";
          const count = Number(seg.getAttribute("data-count") || "0");
          if (cellVisible(sig, typeKey)) {
            colSum += count;
          }
        }
        colSums.push(colSum);
        visibleTotal += colSum;
        if (colSum > 0) {
          activeBins += 1;
        }
        if (colSum > peak) {
          secondPeak = peak;
          peak = colSum;
        } else if (colSum > secondPeak) {
          secondPeak = colSum;
        }
      }

      svg.querySelector("[data-activity-cap-overlay]")?.remove();

      const broken = isYear && secondPeak > 0 && peak > 4 * secondPeak;
      const grid = svg.querySelector("[data-activity-grid]");
      const lineRef = grid?.querySelector("line");
      const x1 = lineRef?.getAttribute("x1") || svg.getAttribute("data-pad-left") || "32";
      const x2 = lineRef?.getAttribute("x2") || "690";
      const labelX = String(Number(x1) - 6);

      if (broken) {
        const { top: lowerTop, ticks: lowerTicks } = niceYMax(secondPeak);
        const capLabelHeadroom = 10;
        const breakGap = 7;
        const usableH = plotHeight - capLabelHeadroom;
        const lowerH = Math.round(usableH * 0.72);
        const yLowerTop = plotBottom - lowerH;
        const yBreakMid = yLowerTop - breakGap / 2;
        const yCapTop = plotTop + capLabelHeadroom;
        const lowerScale = lowerTop > 0 ? lowerH / lowerTop : 0;
        const fullCapH = plotBottom - yCapTop;

        if (grid) {
          grid.textContent = "";
          for (const tick of lowerTicks) {
            const y = plotBottom - tick * lowerScale;
            const line = document.createElementNS(SVG_NS, "line");
            line.setAttribute(
              "class",
              tick === 0 ? "site-activity-axis" : "site-activity-gridline",
            );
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

          const breakLine = document.createElementNS(SVG_NS, "line");
          breakLine.setAttribute("class", "site-activity-break-line");
          breakLine.setAttribute("x1", x1);
          breakLine.setAttribute("x2", x2);
          breakLine.setAttribute("y1", yBreakMid.toFixed(2));
          breakLine.setAttribute("y2", yBreakMid.toFixed(2));
          grid.appendChild(breakLine);

          const peakText = document.createElementNS(SVG_NS, "text");
          peakText.setAttribute("class", "site-activity-ylabel");
          peakText.setAttribute("x", labelX);
          peakText.setAttribute("y", (yCapTop + 3.5).toFixed(2));
          peakText.setAttribute("text-anchor", "end");
          peakText.textContent = String(peak);
          grid.appendChild(peakText);
        }

        const overlay = document.createElementNS(SVG_NS, "g");
        overlay.setAttribute("class", "site-activity-cap-overlay");
        overlay.setAttribute("data-activity-cap-overlay", "true");

        cols.forEach((col, idx) => {
          const colSum = colSums[idx] || 0;
          const isCapped = colSum > lowerTop;
          const segScale = isCapped ? fullCapH / colSum : lowerScale;
          let yCursor = plotBottom;
          for (const seg of col.querySelectorAll(".site-activity-seg")) {
            const sig = Number(seg.getAttribute("data-s") || "0");
            const typeKey = seg.getAttribute("data-type") || "";
            const count = Number(seg.getAttribute("data-count") || "0");
            if (!cellVisible(sig, typeKey) || count <= 0) {
              seg.setAttribute("height", "0");
              seg.setAttribute("y", yCursor.toFixed(2));
              seg.setAttribute("data-hidden", "true");
            } else {
              const h = count * segScale;
              const yTop = yCursor - h;
              seg.setAttribute("y", yTop.toFixed(2));
              seg.setAttribute("height", h.toFixed(2));
              seg.removeAttribute("data-hidden");
              yCursor = yTop;
            }
          }

          if (isCapped) {
            const barX = Number(col.getAttribute("data-bar-x") || "0");
            const barW = Number(col.getAttribute("data-bar-w") || "8");
            const mask = document.createElementNS(SVG_NS, "rect");
            mask.setAttribute("class", "site-activity-break-mask");
            mask.setAttribute("x", (barX - 1).toFixed(2));
            mask.setAttribute("y", (yBreakMid - 2.6).toFixed(2));
            mask.setAttribute("width", (barW + 2).toFixed(2));
            mask.setAttribute("height", "5.2");
            overlay.appendChild(mask);

            for (const dy of [-2.4, 2.4]) {
              const slash = document.createElementNS(SVG_NS, "line");
              slash.setAttribute("class", "site-activity-break-slash");
              slash.setAttribute("x1", (barX - 1.5).toFixed(2));
              slash.setAttribute("y1", (yBreakMid + dy + 2.2).toFixed(2));
              slash.setAttribute("x2", (barX + barW + 1.5).toFixed(2));
              slash.setAttribute("y2", (yBreakMid + dy - 2.2).toFixed(2));
              overlay.appendChild(slash);
            }

            const capLabel = document.createElementNS(SVG_NS, "text");
            capLabel.setAttribute("class", "site-activity-cap-label");
            capLabel.setAttribute("x", (barX + barW / 2).toFixed(2));
            capLabel.setAttribute("y", (yCapTop - 3).toFixed(2));
            capLabel.setAttribute("text-anchor", "middle");
            capLabel.textContent = String(colSum);
            overlay.appendChild(capLabel);
          }
        });
        svg.appendChild(overlay);
        svg.setAttribute("data-broken-axis", "true");
        return { visibleTotal, peak, secondPeak, broken: true, bins: cols.length, activeBins };
      }

      svg.removeAttribute("data-broken-axis");
      const { top, ticks } = niceYMax(peak);
      const scale = top > 0 ? plotHeight / top : 0;

      // Redraw horizontal gridlines & y-axis labels cleanly.
      if (grid) {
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
          const sig = Number(seg.getAttribute("data-s") || "0");
          const typeKey = seg.getAttribute("data-type") || "";
          const count = Number(seg.getAttribute("data-count") || "0");
          if (!cellVisible(sig, typeKey) || count <= 0) {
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

      return { visibleTotal, peak, secondPeak, broken: false, bins: cols.length, activeBins };
    }

    /**
     * Render and position the tooltip for a hovered or focused column.
     * @param {Element} col
     */
    function showTooltip(col) {
      const bucket = readBucket(col);
      activeCol = col;
      const filteredCells = bucket.cells.filter(([sig, typeKey]) => cellVisible(sig, typeKey));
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

        const colIdx = Number(col.getAttribute("data-activity-col") || "-1");
        const credits =
          colIdx >= 0
            ? collectBarCredits(payload, origin, yearSeries, granularity, colIdx, cellVisible)
            : [];
        if (credits.length > 0) {
          const creditsBox = document.createElement("div");
          creditsBox.className = "site-activity-tip-credits";
          const creditsLabel = document.createElement("span");
          creditsLabel.className = "site-activity-tip-credits-label";
          creditsLabel.textContent = "Credits: ";
          creditsBox.appendChild(creditsLabel);

          const shown = credits.slice(0, MAX_TOOLTIP_CREDITS);
          shown.forEach(({ name, count }, index) => {
            if (index > 0) {
              creditsBox.appendChild(document.createTextNode(", "));
            }
            const itemSpan = document.createElement("span");
            itemSpan.className = "site-activity-tip-credit";
            itemSpan.textContent = name;
            if (count > 1) {
              const mult = document.createElement("span");
              mult.className = "site-activity-tip-mult";
              mult.textContent = `\u00a0\u00d7${count}`;
              itemSpan.appendChild(mult);
            }
            creditsBox.appendChild(itemSpan);
          });

          if (credits.length > MAX_TOOLTIP_CREDITS) {
            const remaining = credits.length - MAX_TOOLTIP_CREDITS;
            const others = document.createElement("span");
            others.className = "site-activity-tip-others";
            others.textContent = ` and ${remaining} other${remaining === 1 ? "" : "s"}`;
            creditsBox.appendChild(others);
          }
          tooltipEl.appendChild(creditsBox);
        }
      }

      tooltipEl.hidden = false;

      // Position neatly beside the bar column (never covering the hovered bar or legend).
      const stageRect = stageEl.getBoundingClientRect();
      const hitRect = (col.querySelector(".site-activity-hit") || col).getBoundingClientRect();
      const tipRect = tooltipEl.getBoundingClientRect();
      const colLeft = hitRect.left - stageRect.left;
      const colRight = hitRect.right - stageRect.left;
      const gap = 12;
      const placeLeft = colLeft > stageRect.width - colRight;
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

    /** @param {Element} col */
    function bindCol(col) {
      col.addEventListener("mouseenter", () => showTooltip(col));
      col.addEventListener("focus", () => showTooltip(col));
      col.addEventListener("click", () => showTooltip(col));
    }

    /**
     * Format a clear, unambiguous summary when a type or significance subset is selected.
     * @param {{ visibleTotal: number, peak: number, bins: number, activeBins: number }} stats
     * @param {string} scopeLabel
     * @param {number} totalInScope
     */
    function filteredSummary(stats, scopeLabel, totalInScope) {
      const span =
        granularity === "year"
          ? `${stats.bins} years (${stats.activeBins} active) · peak ${stats.peak}/yr`
          : granularity === "week"
            ? `${stats.bins} weeks · peak ${stats.peak}/wk`
            : `${stats.bins} days (${stats.activeBins} active) · peak ${stats.peak}/day`;

      if (colorMode === "significance") {
        const chosen = SIG_ORDER.filter((s) => activeSigs.has(s)).map((s) => `S${s}`);
        const omitted = SIG_ORDER.filter((s) => !activeSigs.has(s)).map((s) => `S${s}`);
        if (chosen.length === 1) {
          return `${stats.visibleTotal} ${chosen[0]} results ${scopeLabel} · ${span}`;
        }
        const scope = omitted.length === 1 ? `excluding ${omitted[0]}` : chosen.join(", ");
        return `${stats.visibleTotal} of ${totalInScope} results (${scope}) · ${span}`;
      }

      const chosen = TYPE_ORDER.filter((k) => activeTypes.has(k)).map(
        (k) => TYPE_SHORT_LABELS[k] || k,
      );
      const omitted = TYPE_ORDER.filter((k) => !activeTypes.has(k)).map(
        (k) => TYPE_SHORT_LABELS[k] || k,
      );
      if (chosen.length === 1) {
        return `${stats.visibleTotal} ${chosen[0]} results ${scopeLabel} · ${span}`;
      }
      const scope = omitted.length === 1 ? `excluding ${omitted[0]}` : chosen.join(", ");
      return `${stats.visibleTotal} of ${totalInScope} results (${scope}) · ${span}`;
    }

    function syncLegendCounts() {
      const attr = granularity === "year" ? "data-all-count" : "data-modern-count";
      for (const el of root.querySelectorAll(".site-activity-type-count")) {
        const val = el.getAttribute(attr);
        if (val !== null) {
          el.textContent = val;
        }
      }
    }

    function sync() {
      root.dataset.granularity = granularity;
      root.dataset.colorMode = colorMode;

      for (const btn of granButtons) {
        btn.setAttribute(
          "aria-pressed",
          String(btn.getAttribute("data-activity-granularity") === granularity),
        );
      }
      for (const btn of modeButtons) {
        btn.setAttribute(
          "aria-pressed",
          String(btn.getAttribute("data-activity-mode") === colorMode),
        );
      }
      for (const panel of panels) {
        panel.hidden = panel.dataset.activityPanel !== granularity;
      }
      for (const keyPanel of keyPanels) {
        keyPanel.hidden = keyPanel.dataset.activityKey !== colorMode;
      }
      for (const btn of typeButtons) {
        const key = btn.getAttribute("data-activity-type") || "";
        btn.setAttribute("aria-pressed", String(activeTypes.has(key)));
      }
      for (const btn of sigButtons) {
        const sig = Number(btn.getAttribute("data-activity-sig") || "0");
        btn.setAttribute("aria-pressed", String(activeSigs.has(sig)));
      }
      if (resetTypeBtn instanceof HTMLElement) {
        resetTypeBtn.hidden = activeTypes.size === TYPE_ORDER.length;
      }
      if (resetSigBtn instanceof HTMLElement) {
        resetSigBtn.hidden = activeSigs.size === SIG_ORDER.length;
      }
      syncLegendCounts();

      const activePanel = panels.find((p) => p.dataset.activityPanel === granularity);
      if (activePanel && granularity === "day") {
        ensureDailySvg(activePanel, payload, origin, bindCol);
      } else if (activePanel && granularity === "year") {
        ensureYearSvg(activePanel, payload, yearSeries, bindCol);
      }
      const svg = activePanel?.querySelector("svg");
      if (svg instanceof SVGSVGElement) {
        const stats = restackSvg(svg);
        if (summaryEl instanceof HTMLElement) {
          const sinceLabel = summaryEl.dataset.sinceLabel || "2026";
          const yearSpan = summaryEl.dataset.yearSpan || "1975\u20132026";
          const totalModern = Number(summaryEl.dataset.totalModern || String(stats.visibleTotal));
          const totalAll = Number(summaryEl.dataset.totalAll || String(stats.visibleTotal));
          if (!isFiltered()) {
            summaryEl.textContent =
              granularity === "year"
                ? summaryEl.dataset.yearSummary || ""
                : granularity === "week"
                  ? summaryEl.dataset.weekSummary || ""
                  : summaryEl.dataset.daySummary || "";
          } else {
            const scopeLabel =
              granularity === "year" ? `across ${yearSpan}` : `since ${sinceLabel}`;
            const totalInScope = granularity === "year" ? totalAll : totalModern;
            summaryEl.textContent = filteredSummary(stats, scopeLabel, totalInScope);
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
        if (next === "year" || next === "week" || next === "day") {
          granularity = next;
          hideTooltip();
          sync();
        }
      });
    }

    for (const btn of modeButtons) {
      btn.addEventListener("click", () => {
        const next = btn.getAttribute("data-activity-mode");
        if (next === "type" || next === "significance") {
          colorMode = next;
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

    for (const btn of sigButtons) {
      btn.addEventListener("click", () => {
        const sig = Number(btn.getAttribute("data-activity-sig") || "0");
        if (!SIG_ORDER.includes(sig)) {
          return;
        }
        if (activeSigs.size === SIG_ORDER.length) {
          activeSigs.clear();
          activeSigs.add(sig);
        } else if (activeSigs.has(sig)) {
          activeSigs.delete(sig);
          if (activeSigs.size === 0) {
            for (const s of SIG_ORDER) {
              activeSigs.add(s);
            }
          }
        } else {
          activeSigs.add(sig);
        }
        sync();
      });
    }

    if (resetTypeBtn instanceof HTMLElement) {
      resetTypeBtn.addEventListener("click", () => {
        for (const k of TYPE_ORDER) {
          activeTypes.add(k);
        }
        sync();
      });
    }

    if (resetSigBtn instanceof HTMLElement) {
      resetSigBtn.addEventListener("click", () => {
        for (const s of SIG_ORDER) {
          activeSigs.add(s);
        }
        sync();
      });
    }

    for (const col of root.querySelectorAll("[data-activity-col]")) {
      bindCol(col);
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
