// Sorting and filtering for the site's tables: the frontier atlas, the results table and
// the overview's recent results.
//
// A classic script, inlined into each page by `devtools.render_overview`. It enhances
// every `table.site-table`, with optional filters in its preceding `.site-table-tools`
// bar (`toolsBefore`). The table is complete in the HTML, so with scripting off every
// row is present and nothing is lost.
//
// Headings with `data-sort="num"` or `data-sort="text"` sort on click (a numeric sort
// reads each cell's `data-value`, else its text). Filters are the bar's controls, each
// naming a row attribute with `data-filter`; `data-bound` says how the control's value
// is held against the row's:
//   <select data-filter="status">                 row's data-status equals the value
//   <input type="checkbox" data-filter="open">     row's data-open is "true"
//   <input type="number" data-filter="n" data-bound="min|max">  row's data-n in range
//   <select data-filter="s" data-bound="min">     row's data-s at least the value
//   <input type="number" data-filter="date" data-bound="age">
//                                                 row's data-date, an ISO date, at most
//                                                 that many days before the reader's day;
//                                                 data-filter="added" holds data-added,
//                                                 the day a row reached the site, the same
//                                                 way (`?added-age=1`)
//   <input type="date" data-filter="added" data-bound="since">
//                                                 row's data-added on or after the value
//   <input type="number" data-filter="n" data-bound="covers">
//                                                 row's data-n, a list of numbers and
//                                                 ranges ("27 28 31-32"), holds the value
//   <select data-filter="project" data-bound="has">
//                                                 row's data-project, a list of names a
//                                                 space apart, has the value among them
// An empty value passes every row, and filters compose: a row shows when it passes every
// one. A control's state in the HTML is its default, so a bar can start filtered, with
// the rows it hides already `hidden` and its count already written. An age is the one
// filter the page cannot settle when it is built: there its rows are hidden as of a day
// the build takes from the register, and here, on load, as of the reader's.
//
// One row is placed by more than the filters: the row the page's fragment names
// (`results.html#t-018`) always shows, so a link to a row never lands on nothing.
// A filtered table is one flat list, with no heading row among its rows.
//
// The bar's `.site-count` shows how many rows remain. A link can open the table
// filtered: each query parameter presets the control it names, `status=proved`,
// `recent=true`, `n-max=100` for a bound, `n=11` for a `covers` control, `age=180`
// for the age of a row's date, `added-age=1` for the age of its arrival and
// `added-since=2026-10-06` for its first day, or `project=evand-square-packing` for a
// `has` control, so a card can point at a filtered view. A control marked
// `data-preset` is for such links alone: its label is `hidden` in the HTML and shows
// only while the control filters, so a reader sees what narrows the table and can set
// it back. A preset value no option offers, such as a day nothing reached the site on,
// is added to its select as a disabled option and applied, so the table shows none of
// its rows and the bar names the value, rather than quietly showing every row.
// The pure functions are published
// on `globalThis.SiteTable` for the Node tests; nothing else leaves this file.

(() => {
  /**
   * The sort key of a cell: its `data-value`, else its visible text.
   * @param {Element | undefined} cell
   * @returns {string}
   */
  function cellKey(cell) {
    if (!cell) {
      return "";
    }
    const value = cell.getAttribute("data-value");
    return value ?? (cell.textContent ?? "").trim();
  }

  /**
   * Compare two sort keys; a key that is not a number sorts after every number.
   * @param {string} left
   * @param {string} right
   * @param {SiteTableSortType} type
   * @returns {number}
   */
  function compareKeys(left, right, type) {
    if (type === "num") {
      const a = Number.parseFloat(left);
      const b = Number.parseFloat(right);
      const aMissing = Number.isNaN(a);
      const bMissing = Number.isNaN(b);
      if (aMissing || bMissing) {
        return Number(aMissing) - Number(bMissing);
      }
      return a - b;
    }
    return left.localeCompare(right, undefined, { numeric: true, sensitivity: "base" });
  }

  /**
   * The order that sorts `keys`, stable, as indices into `keys`.
   * @param {readonly string[]} keys
   * @param {SiteTableSortType} type
   * @param {"ascending" | "descending"} direction
   * @param {boolean} [missingLast=false] Keep absent values last in either direction.
   * @returns {number[]}
   */
  function sortOrder(keys, type, direction, missingLast = false) {
    const sign = direction === "ascending" ? 1 : -1;
    return keys
      .map((key, index) => ({ key, index }))
      .sort((a, b) => {
        if (missingLast) {
          const aMissing = type === "num" ? Number.isNaN(Number.parseFloat(a.key)) : !a.key.trim();
          const bMissing = type === "num" ? Number.isNaN(Number.parseFloat(b.key)) : !b.key.trim();
          if (aMissing !== bMissing) {
            return Number(aMissing) - Number(bMissing);
          }
        }
        return sign * compareKeys(a.key, b.key, type) || a.index - b.index;
      })
      .map((entry) => entry.index);
  }

  /**
   * Whether a list of numbers and ranges, "27 28 31-32", holds `value`.
   * @param {string} list
   * @param {number} value
   * @returns {boolean}
   */
  function covers(list, value) {
    return list.split(/\s+/).some((entry) => {
      const [low = "", high = low] = entry.split("-");
      return entry !== "" && Number(low) <= value && value <= Number(high);
    });
  }

  /**
   * Whether a row with these attributes passes every active filter.
   * @param {Readonly<Record<string, string | undefined>>} row
   * @param {readonly SiteTableFilter[]} filters
   * @returns {boolean}
   */
  function rowMatches(row, filters) {
    return filters.every((filter) => {
      const actual = row[filter.key];
      switch (filter.kind) {
        case "equals":
          return filter.value === "" || actual === filter.value;
        case "one-of":
          return filter.value !== "" && filter.value.split(",").includes(actual ?? "");
        case "flag":
          return filter.value !== "true" || actual === "true";
        case "min":
        case "max": {
          const bound = Number.parseFloat(filter.value);
          if (Number.isNaN(bound)) {
            return true;
          }
          const value = Number.parseFloat(actual ?? "");
          return filter.kind === "min" ? value >= bound : value <= bound;
        }
        case "since": {
          // ISO dates order as text, so no date is parsed.
          const value = actual ?? "";
          return filter.value === "" || (value !== "" && value >= filter.value);
        }
        case "covers": {
          const wanted = Number.parseFloat(filter.value);
          return Number.isNaN(wanted) || covers(actual ?? "", wanted);
        }
        case "has":
          return filter.value === "" || (actual ?? "").split(/\s+/).includes(filter.value);
        default:
          return true;
      }
    });
  }

  /**
   * The live count's words.
   * @param {number} shown
   * @param {number} total
   * @param {string} noun
   * @returns {string}
   */
  function countText(shown, total, noun) {
    return shown === total ? `${total} ${noun}` : `${shown} of ${total} ${noun}`;
  }

  /**
   * A day as an ISO date, by the clock of whoever is reading.
   * @param {Date} now
   * @returns {string}
   */
  function localDay(now) {
    const month = String(now.getMonth() + 1).padStart(2, "0");
    const day = String(now.getDate()).padStart(2, "0");
    return `${String(now.getFullYear()).padStart(4, "0")}-${month}-${day}`;
  }

  /**
   * A day as an ISO date in UTC, the day the register's `landed` dates are written in,
   * so an age of arrival counts whole UTC days wherever the reader is.
   * @param {Date} now
   * @returns {string}
   */
  function utcDay(now) {
    return now.toISOString().slice(0, 10);
  }

  /**
   * The first day a row may be dated to be no older than `days` on `today`, both ISO
   * dates: 180 days on 2026-09-30 is 2026-04-03. Empty, which is no limit, when `days`
   * is not a number or reaches past the calendar.
   * @param {string} today
   * @param {string} days
   * @returns {string}
   */
  function ageCutoff(today, days) {
    const age = Number.parseFloat(days);
    const [year = Number.NaN, month = Number.NaN, day = Number.NaN] = today.split("-").map(Number);
    const time = Date.UTC(year, month - 1, day - Math.max(age, 0));
    if (Number.isNaN(time) || new Date(time).getUTCFullYear() < 1) {
      return "";
    }
    return new Date(time).toISOString().slice(0, 10);
  }

  /**
   * The query parameter that presets a filter control: its key, with its bound if it
   * is one end of a range or an age, `added-age` for how long ago a row was added; and
   * `age` alone for the age of the date a row shows, Max age, which the links in use
   * already carry.
   * @param {string} key
   * @param {string | null} bound
   * @returns {string}
   */
  function controlParam(key, bound) {
    if (bound === "age") {
      return key === "date" ? bound : `${key}-${bound}`;
    }
    return bound && bound !== "covers" && bound !== "has" ? `${key}-${bound}` : key;
  }

  /**
   * Set a tools bar's controls from a page's query string.
   * @param {Element} tools
   * @param {URLSearchParams} params
   */
  function presetFilters(tools, params) {
    for (const control of tools.querySelectorAll("[data-filter]")) {
      const name = controlParam(
        control.getAttribute("data-filter") ?? "",
        control.getAttribute("data-bound"),
      );
      const value = params.get(name);
      if (value === null) {
        continue;
      }
      if (control instanceof HTMLInputElement && control.type === "checkbox") {
        control.checked = value === "true";
      } else if (control instanceof HTMLInputElement || control instanceof HTMLSelectElement) {
        control.value = value;
        if (
          control instanceof HTMLInputElement &&
          control.value !== value &&
          value !== "" &&
          control.hasAttribute("data-preset")
        ) {
          // A date input empties a value it cannot read (`2026-10-6`); it is kept here and
          // applied as matching no row, and dropped once the reader edits the control.
          control.setAttribute("data-unmatched", value);
          control.addEventListener("input", () => control.removeAttribute("data-unmatched"), {
            once: true,
          });
        } else if (
          control instanceof HTMLSelectElement &&
          control.value !== value &&
          value !== "" &&
          control.hasAttribute("data-preset")
        ) {
          const missing = control.ownerDocument.createElement("option");
          missing.value = value;
          missing.textContent = value;
          missing.disabled = true;
          control.append(missing);
          control.value = value;
        }
      }
    }
  }

  /**
   * What each `data-bound` makes of its control.
   * @type {Readonly<Record<string, SiteTableFilter["kind"]>>}
   */
  const BOUNDS = { min: "min", max: "max", covers: "covers", has: "has", since: "since" };

  /**
   * Show each preset-only control's label while the control filters, and only then.
   * @param {Element} tools
   */
  function showPresets(tools) {
    for (const control of tools.querySelectorAll("[data-preset]")) {
      const label = control.closest("label");
      if (
        control.getAttribute("data-filter") === "s" &&
        tools.querySelector("[data-site-significance]") &&
        label instanceof HTMLElement
      ) {
        label.hidden = true;
        continue;
      }
      if (
        label instanceof HTMLElement &&
        (control instanceof HTMLSelectElement || control instanceof HTMLInputElement)
      ) {
        label.hidden = control.value === "" && control.getAttribute("data-unmatched") === null;
      }
    }
  }

  /**
   * The id the page's fragment names: "" for none, or for one that does not decode.
   * @returns {string}
   */
  function fragmentTarget() {
    try {
      return decodeURIComponent(location.hash.slice(1));
    } catch {
      return "";
    }
  }

  /**
   * The filters a tools bar's controls currently express. An age becomes the day it
   * reaches back to from `today`, so a row is held to a date and never to a clock; an age
   * of arrival (`data-filter="added"`) from `utcToday`, since the days a row arrived on
   * are UTC days. A preset value a date input could not read matches no row.
   * @param {Element} tools
   * @param {string} today an ISO date, the reader's local day
   * @param {string} [utcToday] an ISO date, the day in UTC
   * @returns {SiteTableFilter[]}
   */
  function readFilters(tools, today, utcToday = today) {
    /** @type {SiteTableFilter[]} */
    const filters = [];
    const significance = tools.querySelector("[data-site-significance]");
    for (const control of tools.querySelectorAll("[data-filter]")) {
      const key = control.getAttribute("data-filter") ?? "";
      if (key === "s" && significance) {
        continue;
      }
      const bound = control.getAttribute("data-bound");
      const unmatched = control.getAttribute("data-unmatched");
      if (control instanceof HTMLInputElement && unmatched !== null && control.value === "") {
        filters.push({ key, kind: "equals", value: unmatched });
      } else if (control instanceof HTMLSelectElement && !bound) {
        filters.push({ key, kind: "equals", value: control.value });
      } else if (control instanceof HTMLInputElement && control.type === "checkbox") {
        filters.push({ key, kind: "flag", value: control.checked ? "true" : "false" });
      } else if (control instanceof HTMLInputElement && bound === "age") {
        const day = key === "added" ? utcToday : today;
        filters.push({ key, kind: "since", value: ageCutoff(day, control.value) });
      } else if (control instanceof HTMLInputElement || control instanceof HTMLSelectElement) {
        filters.push({ key, kind: BOUNDS[bound ?? ""] ?? "min", value: control.value });
      }
    }
    if (significance) {
      const selected = [
        ...significance.querySelectorAll('button[data-site-score][aria-pressed="true"]'),
      ].map((button) => button.getAttribute("data-site-score") ?? "");
      filters.push({ key: "s", kind: "one-of", value: selected.join(",") });
    }
    return filters;
  }

  /**
   * A row's `data-*` attributes, by name without the prefix.
   * @param {HTMLTableRowElement} row
   * @returns {Record<string, string | undefined>}
   */
  function rowData(row) {
    return { ...row.dataset };
  }

  const SVG_NS = "http://www.w3.org/2000/svg";
  const ROW_CONTROLS = "a[href], button, input, select, textarea, label, summary";
  const GRID_THUMB_PATH = "M25 0v100M50 0v100M75 0v100M0 25h100M0 50h100M0 75h100";
  const TILTED_THUMB_PATH =
    "M0 25h100M0 75h100M25 0v25M50 0v25M75 0v25M25 75v25M50 75v25M75 75v25" +
    "M26 50l14-14 14 14-14 14zM60 50l14-14 14 14-14 14z";

  /**
   * Numeric sort key extracted from a formatted bound or its decimal approximation.
   * @param {string} primary
   * @param {string} [approx=""]
   * @returns {string}
   */
  function numericSortValue(primary, approx = "") {
    const trimmed = primary.trim();
    if (/^-?\d+(?:\.\d+)?…?$/.test(trimmed)) {
      return trimmed.replace(/…$/, "");
    }
    const cleaned = approx
      .trim()
      .replace(/^[≈=\s]+/, "")
      .replace(/…$/, "");
    if (cleaned !== "" && !Number.isNaN(Number.parseFloat(cleaned))) {
      return cleaned;
    }
    return trimmed.replace(/…$/, "");
  }

  /**
   * Parse `?max-n=N` from `search`, matching an allowed stop or falling back to `defaultMaxN`.
   * @param {string} search
   * @param {number} defaultMaxN
   * @param {readonly number[]} stops
   * @returns {number}
   */
  function parseFrontierMaxN(search, defaultMaxN, stops) {
    const raw = new URLSearchParams(search).get("max-n");
    if (raw === null || !/^\d+$/.test(raw)) {
      return defaultMaxN;
    }
    const parsed = Number.parseInt(raw, 10);
    return stops.includes(parsed) ? parsed : defaultMaxN;
  }

  /**
   * Compact inline SVG icon for an extended frontier row (zero network requests).
   * @param {Document} doc
   * @param {boolean} isGrid
   * @returns {SVGSVGElement}
   */
  function buildThumbSvg(doc, isGrid) {
    const svg = doc.createElementNS(SVG_NS, "svg");
    svg.setAttribute("viewBox", "-1 -1 102 102");
    svg.setAttribute("aria-hidden", "true");
    svg.setAttribute("focusable", "false");
    const frame = doc.createElementNS(SVG_NS, "rect");
    frame.setAttribute("x", "0");
    frame.setAttribute("y", "0");
    frame.setAttribute("width", "100");
    frame.setAttribute("height", "100");
    frame.setAttribute("fill", "none");
    frame.setAttribute("stroke", "currentColor");
    frame.setAttribute("stroke-width", "1.2");
    const detail = doc.createElementNS(SVG_NS, "path");
    detail.setAttribute("d", isGrid ? GRID_THUMB_PATH : TILTED_THUMB_PATH);
    detail.setAttribute("fill", "none");
    detail.setAttribute("stroke", "currentColor");
    detail.setAttribute("stroke-width", "0.6");
    detail.setAttribute("stroke-linejoin", "round");
    svg.append(frame, detail);
    return svg;
  }

  /**
   * Construct one extended frontier table row purely through DOM APIs (no `innerHTML`).
   * @param {Document} doc
   * @param {FrontierExtraCase} item
   * @param {string} popoverId
   * @returns {HTMLTableRowElement}
   */
  function buildExtendedRow(doc, item, popoverId) {
    const tr = doc.createElement("tr");
    const nStr = String(item.n);
    tr.id = `n-${nStr}`;
    tr.dataset.n = nStr;
    const isRecent = item.recent === true;
    tr.dataset.status = item.status;
    tr.dataset.open = String(item.status === "open");
    tr.dataset.recent = String(isRecent);
    tr.dataset.caseRow = nStr;
    tr.dataset.caseHref = item.caseHref;
    tr.dataset.extendedRow = "true";
    tr.setAttribute("aria-label", `n = ${nStr}, ${item.status}: open its case record`);
    tr.tabIndex = 0;
    tr.setAttribute("aria-expanded", "false");
    if (popoverId !== "") {
      tr.setAttribute("aria-controls", popoverId);
    }

    // 0: Packing thumbnail icon
    const thumbCell = doc.createElement("td");
    thumbCell.className = "site-thumb";
    thumbCell.append(buildThumbSvg(doc, item.isGrid));

    // 1: Case number link
    const nCell = doc.createElement("td");
    nCell.className = "num site-col-n";
    nCell.setAttribute("data-value", nStr);
    const nLink = doc.createElement("a");
    nLink.href = item.caseHref;
    nLink.setAttribute("data-case", nStr);
    nLink.setAttribute("aria-label", `n = ${nStr}: open its case record`);
    nLink.textContent = nStr;
    nCell.append(nLink);

    // 2: Recent
    const recentCell = doc.createElement("td");
    recentCell.setAttribute("data-value", isRecent ? "1" : "0");

    // 3: Status
    const statusCell = doc.createElement("td");
    statusCell.setAttribute("data-value", item.status);
    const chip = doc.createElement("span");
    chip.className = "site-chip";
    chip.setAttribute("data-case-status", item.status);
    chip.textContent = item.status;
    statusCell.append(chip);
    if (item.reportedStatus !== "" && item.reportedStatus !== item.status) {
      statusCell.append(doc.createTextNode(` (reported ${item.reportedStatus})`));
    }

    // 4: Best known packing
    const upperCell = doc.createElement("td");
    upperCell.className = "num";
    upperCell.setAttribute("data-value", numericSortValue(item.upper, item.upperApprox));
    const upperVal = doc.createElement("span");
    upperVal.className = "site-decimal";
    upperVal.textContent = item.upper;
    upperCell.append(upperVal);
    if (item.upperApprox !== "") {
      const approx = doc.createElement("span");
      approx.className = "site-approx";
      approx.textContent = item.upperApprox;
      upperCell.append(approx);
    }
    if (item.upperCredit !== "") {
      const credit = doc.createElement("span");
      credit.className = "site-frontier-note site-cell-quiet";
      credit.textContent = item.upperCredit;
      upperCell.append(credit);
    }
    if (item.claimOnly) {
      const claimNote = doc.createElement("span");
      claimNote.className = "site-frontier-note site-cell-quiet";
      claimNote.textContent = "claim-only";
      upperCell.append(claimNote);
    }

    // 5: Verified upper
    const verifiedUpperCell = doc.createElement("td");
    verifiedUpperCell.className = "num";
    verifiedUpperCell.setAttribute("data-value", numericSortValue(item.verifiedUpper));
    if (item.verifiedUpperSame) {
      const same = doc.createElement("span");
      same.className = "site-frontier-same";
      same.textContent = "\u2713 same";
      verifiedUpperCell.append(same);
    } else {
      const val = doc.createElement("span");
      val.className = "site-decimal";
      val.textContent = item.verifiedUpper;
      verifiedUpperCell.append(val);
    }

    // 6: Reported lower
    const lowerCell = doc.createElement("td");
    lowerCell.className = "num";
    lowerCell.setAttribute("data-value", numericSortValue(item.lower));
    const lowerVal = doc.createElement("span");
    lowerVal.className = "site-decimal";
    lowerVal.textContent = item.lower;
    lowerCell.append(lowerVal);
    if (item.lowerCredit !== "") {
      const lowerCredit = doc.createElement("span");
      lowerCredit.className = "site-frontier-note site-cell-quiet";
      lowerCredit.textContent = item.lowerCredit;
      lowerCell.append(lowerCredit);
    }

    // 7: Verified lower
    const verifiedLowerCell = doc.createElement("td");
    verifiedLowerCell.className = "num";
    verifiedLowerCell.setAttribute("data-value", numericSortValue(item.verifiedLower));
    if (item.verifiedLowerSame) {
      const same = doc.createElement("span");
      same.className = "site-frontier-same";
      same.textContent = "\u2713 same";
      verifiedLowerCell.append(same);
    } else {
      const val = doc.createElement("span");
      val.className = "site-decimal";
      val.textContent = item.verifiedLower;
      verifiedLowerCell.append(val);
    }

    // 8: Gap
    const gapCell = doc.createElement("td");
    gapCell.className = "num";
    gapCell.setAttribute("data-value", item.gapVal);
    if (item.gap === "0") {
      gapCell.textContent = "0";
    } else {
      const gapSpan = doc.createElement("span");
      gapSpan.className = "site-decimal";
      gapSpan.textContent = item.gap;
      gapCell.append(gapSpan);
    }

    // 9: Records
    const recordsCell = doc.createElement("td");
    recordsCell.className = "site-records";
    const fileLink = doc.createElement("a");
    fileLink.href = item.caseHref;
    fileLink.setAttribute("data-case", nStr);
    fileLink.textContent = item.recordLabel;
    const recordLink = doc.createElement("a");
    recordLink.className = "site-cell-quiet";
    recordLink.href = item.caseHref;
    recordLink.setAttribute("data-case", nStr);
    recordLink.textContent = "Record";
    recordsCell.append(fileLink, doc.createTextNode(" "), recordLink);

    tr.append(
      thumbCell,
      nCell,
      recentCell,
      statusCell,
      upperCell,
      verifiedUpperCell,
      lowerCell,
      verifiedLowerCell,
      gapCell,
      recordsCell,
    );
    return tr;
  }

  /**
   * Runtime check for one extended frontier payload entry.
   * @param {unknown} raw
   * @returns {raw is FrontierExtraCase}
   */
  function isFrontierExtraCase(raw) {
    if (typeof raw !== "object" || raw === null) {
      return false;
    }
    const candidate = /** @type {Record<string, unknown>} */ (raw);
    return (
      typeof candidate.n === "number" &&
      Number.isInteger(candidate.n) &&
      typeof candidate.status === "string" &&
      typeof candidate.caseHref === "string" &&
      typeof candidate.recordLabel === "string"
    );
  }

  /**
   * Wire one table to its tools bar. Safe to call twice: a wired table is skipped.
   * @param {HTMLTableElement} table
   * @param {Element | null} tools
   */
  function enhance(table, tools) {
    if (table.hasAttribute("data-site-table-ready")) {
      return;
    }
    table.setAttribute("data-site-table-ready", "");
    const body = table.tBodies[0];
    if (!body) {
      return;
    }
    const count = tools?.querySelector(".site-count") ?? null;
    const noun = count?.getAttribute("data-noun") ?? "rows";
    /** @type {number | null} */
    let activeMaxN = null;
    /** @type {{ column: number, type: SiteTableSortType, direction: "ascending" | "descending", missingLast: boolean } | null} */
    let activeSort = null;

    const applyFilters = () => {
      if (!tools) {
        return;
      }
      showPresets(tools);
      const now = new Date();
      const filters = readFilters(tools, localDay(now), utcDay(now));
      const target = fragmentTarget();
      const rows = Array.from(body.rows);
      let total = 0;
      let shown = 0;
      for (const row of rows) {
        if (activeMaxN !== null) {
          const rowN = Number.parseInt(row.dataset.n ?? "", 10);
          if (!Number.isNaN(rowN) && rowN > activeMaxN) {
            row.hidden = true;
            continue;
          }
        }
        total += 1;
        const matches = rowMatches(rowData(row), filters) || (row.id !== "" && row.id === target);
        row.hidden = !matches;
        if (matches) {
          shown += 1;
        }
      }
      if (count) {
        count.textContent = countText(shown, total, noun);
      }
    };

    /**
     * Reorder `body.rows` according to `state`.
     * @param {{ column: number, type: SiteTableSortType, direction: "ascending" | "descending", missingLast: boolean }} state
     */
    const reorderRows = (state) => {
      const current = Array.from(body.rows);
      const keys = current.map((row) => cellKey(row.cells[state.column]));
      const order = sortOrder(keys, state.type, state.direction, state.missingLast);
      body.append(...order.flatMap((index) => current[index] ?? []));
    };

    const headings = Array.from(table.tHead?.rows[0]?.cells ?? []);
    headings.forEach((heading, column) => {
      const type = heading.getAttribute("data-sort");
      if (type !== "num" && type !== "text") {
        return;
      }
      heading.tabIndex = 0;
      const initial = heading.getAttribute("aria-sort");
      heading.setAttribute(
        "aria-sort",
        initial === "ascending" || initial === "descending" ? initial : "none",
      );
      const sort = () => {
        const direction =
          heading.getAttribute("aria-sort") === "ascending" ? "descending" : "ascending";
        for (const other of headings) {
          if (other.hasAttribute("aria-sort")) {
            other.setAttribute("aria-sort", "none");
          }
        }
        heading.setAttribute("aria-sort", direction);
        activeSort = {
          column,
          type,
          direction,
          missingLast: heading.getAttribute("data-sort-empty") === "last",
        };
        reorderRows(activeSort);
        applyFilters();
      };
      heading.addEventListener("click", sort);
      heading.addEventListener("keydown", (event) => {
        if (event.key === "Enter" || event.key === " ") {
          event.preventDefault();
          sort();
        }
      });
    });

    if (tools) {
      tools.removeAttribute("hidden");
      const significance = tools.querySelector("[data-site-significance]");
      const scoreButtons = [
        ...(significance?.querySelectorAll("button[data-site-score]") ?? []),
      ].filter((button) => button instanceof HTMLButtonElement);
      const restoreSignificance = () => {
        const params = new URLSearchParams(location.search);
        const exact = params.get("s");
        const floor = Number(
          params.get("s-min") ?? significance?.getAttribute("data-default-floor") ?? "",
        );
        const ceiling = params.get("s-max");
        const maximum = ceiling ? Number(ceiling) : Number.POSITIVE_INFINITY;
        for (const button of scoreButtons) {
          const value = button.getAttribute("data-site-score") ?? "";
          const wanted = !exact || exact.split(",").includes(value);
          const selected =
            wanted &&
            (Number.isNaN(floor) || Number(value) >= floor) &&
            (Number.isNaN(maximum) || Number(value) <= maximum);
          button.setAttribute("aria-pressed", String(selected));
        }
      };
      significance?.addEventListener("click", (event) => {
        const button =
          event.target instanceof Element ? event.target.closest("button[data-site-score]") : null;
        if (!(button instanceof HTMLButtonElement)) {
          return;
        }
        button.setAttribute("aria-pressed", String(button.getAttribute("aria-pressed") !== "true"));
        const selected = scoreButtons
          .filter((score) => score.getAttribute("aria-pressed") === "true")
          .map((score) => score.getAttribute("data-site-score") ?? "");
        const url = new URL(location.href);
        url.searchParams.delete("s-min");
        url.searchParams.delete("s-max");
        if (selected.length === scoreButtons.length) {
          url.searchParams.delete("s");
        } else {
          url.searchParams.set("s", selected.join(",") || "none");
        }
        if (url.href !== location.href) {
          history.pushState(null, "", url);
        }
        applyFilters();
      });

      const extraUrl =
        typeof tools.getAttribute === "function" ? tools.getAttribute("data-frontier-extra") : null;
      /** @type {(() => void) | null} */
      let restoreFrontierRange = null;
      if (extraUrl !== null && extraUrl !== "") {
        let baseMaxN = 0;
        for (const row of Array.from(body.rows)) {
          const rowN = Number.parseInt(row.dataset.n ?? "", 10);
          if (!Number.isNaN(rowN) && rowN > baseMaxN) {
            baseMaxN = rowN;
          }
        }
        const rawDefault = Number.parseInt(tools.getAttribute("data-default-max-n") ?? "", 10);
        const rawAvailable = Number.parseInt(tools.getAttribute("data-available-max-n") ?? "", 10);
        const defaultMaxN = Number.isNaN(rawDefault) ? baseMaxN : rawDefault;
        const availableMaxN = Number.isNaN(rawAvailable) ? baseMaxN : rawAvailable;
        const rangeGroup = tools.querySelector("[data-frontier-ranges]");
        const rangeButtons = [
          ...(rangeGroup?.querySelectorAll("button[data-frontier-range]") ?? []),
        ].filter((button) => button instanceof HTMLButtonElement);
        const stops = rangeButtons
          .map((button) => Number.parseInt(button.getAttribute("data-frontier-range") ?? "", 10))
          .filter((stop) => !Number.isNaN(stop) && stop > 0);
        const effectiveStops =
          stops.length > 0 ? stops : [...new Set([baseMaxN, defaultMaxN, availableMaxN])];
        const minInput = tools.querySelector('input[data-filter="n"][data-bound="min"]');
        const maxInput = tools.querySelector('input[data-filter="n"][data-bound="max"]');
        const casePopover = document.querySelector("[data-case-popover]");
        const popoverId = casePopover instanceof HTMLElement ? casePopover.id : "";

        /** @type {Promise<FrontierExtraPayload> | null} */
        let extraPromise = null;
        let extendedAppended = false;
        let loadToken = 0;

        /**
         * Update `n` min/max input constraints for the active horizon.
         * @param {number} limit
         * @param {number | null} previousLimit
         */
        const syncNumberInputs = (limit, previousLimit) => {
          const limitStr = String(limit);
          if (minInput instanceof HTMLInputElement) {
            minInput.max = limitStr;
            if (
              previousLimit !== null &&
              limit < previousLimit &&
              minInput.value !== "" &&
              Number.parseFloat(minInput.value) > limit
            ) {
              minInput.value = "";
            }
          }
          if (maxInput instanceof HTMLInputElement) {
            maxInput.max = limitStr;
            maxInput.placeholder = limitStr;
            if (
              previousLimit !== null &&
              limit < previousLimit &&
              maxInput.value !== "" &&
              Number.parseFloat(maxInput.value) > limit
            ) {
              maxInput.value = "";
            }
          }
        };

        /** @param {number} limit */
        const markRangeButtons = (limit) => {
          const limitStr = String(limit);
          tools.setAttribute("data-frontier-max-n", limitStr);
          for (const button of rangeButtons) {
            const selected = button.getAttribute("data-frontier-range") === limitStr;
            button.setAttribute("aria-selected", String(selected));
            button.tabIndex = selected ? 0 : -1;
          }
        };

        /** @param {number} limit */
        const syncRangeUrl = (limit) => {
          if (
            typeof URL !== "function" ||
            typeof history === "undefined" ||
            typeof history.replaceState !== "function" ||
            typeof location.href !== "string"
          ) {
            return;
          }
          const url = new URL(location.href);
          if (limit === defaultMaxN) {
            url.searchParams.delete("max-n");
          } else {
            url.searchParams.set("max-n", String(limit));
          }
          if (url.href !== location.href) {
            history.replaceState(null, "", url);
          }
        };

        /**
         * Fetch and cache `atlas-data/frontier-cases-325-1024.json` once.
         * @returns {Promise<FrontierExtraPayload>}
         */
        const fetchExtraCases = () => {
          if (extraPromise === null) {
            extraPromise = fetch(extraUrl).then(async (response) => {
              if (!response.ok) {
                throw new Error(`HTTP ${String(response.status)}`);
              }
              /** @type {unknown} */
              const parsed = await response.json();
              if (
                typeof parsed !== "object" ||
                parsed === null ||
                !Array.isArray(/** @type {{ cases?: unknown }} */ (parsed).cases)
              ) {
                throw new Error("Invalid frontier extra payload");
              }
              return /** @type {FrontierExtraPayload} */ (parsed);
            });
          }
          return extraPromise;
        };

        /**
         * Switch active frontier range, lazily fetching extended rows on first expansion.
         * @param {number} targetMaxN
         * @param {boolean} updateHistory
         * @returns {Promise<void>}
         */
        const activateRange = async (targetMaxN, updateHistory) => {
          loadToken += 1;
          const token = loadToken;
          markRangeButtons(targetMaxN);
          if (updateHistory) {
            syncRangeUrl(targetMaxN);
          }
          if (targetMaxN <= baseMaxN || extendedAppended) {
            const previousLimit = activeMaxN;
            activeMaxN = targetMaxN;
            syncNumberInputs(targetMaxN, previousLimit);
            if (activeSort !== null) {
              reorderRows(activeSort);
            }
            applyFilters();
            return;
          }
          tools.setAttribute("data-frontier-loading", "true");
          if (count) {
            count.textContent = `Loading 1\u2013${String(targetMaxN)}\u2026`;
          }
          try {
            const payload = await fetchExtraCases();
            if (!extendedAppended) {
              const doc = table.ownerDocument;
              const fragment = doc.createDocumentFragment();
              for (const entry of payload.cases) {
                if (!isFrontierExtraCase(entry) || entry.n <= baseMaxN) {
                  continue;
                }
                if (doc.getElementById(`n-${String(entry.n)}`) !== null) {
                  continue;
                }
                fragment.append(buildExtendedRow(doc, entry, popoverId));
              }
              body.append(fragment);
              extendedAppended = true;
            }
            tools.removeAttribute("data-frontier-loading");
            if (token === loadToken) {
              const previousLimit = activeMaxN;
              activeMaxN = targetMaxN;
              syncNumberInputs(targetMaxN, previousLimit);
              if (activeSort !== null) {
                reorderRows(activeSort);
              }
              applyFilters();
              const targetId = fragmentTarget();
              if (targetId !== "") {
                const targetEl = table.ownerDocument.getElementById(targetId);
                if (targetEl instanceof HTMLElement && !targetEl.hidden) {
                  targetEl.scrollIntoView({ block: "nearest" });
                }
              }
            } else {
              applyFilters();
            }
          } catch {
            extraPromise = null;
            tools.removeAttribute("data-frontier-loading");
            if (token === loadToken) {
              const previousLimit = activeMaxN;
              activeMaxN = baseMaxN;
              markRangeButtons(baseMaxN);
              syncNumberInputs(baseMaxN, previousLimit);
              applyFilters();
            }
          }
        };

        // Delegate clicks and keyboard activation on dynamically appended extended rows to
        // their native `a[data-case][href]` link, which `case-popover.js` intercepts on document.
        body.addEventListener("click", (event) => {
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
          const row = event.target.closest('tr[data-extended-row="true"]');
          if (!(row instanceof HTMLTableRowElement) || !body.contains(row)) {
            return;
          }
          const control = event.target.closest(ROW_CONTROLS);
          if (control !== null && row.contains(control)) {
            return;
          }
          const selection = document.getSelection();
          if (
            selection !== null &&
            !selection.isCollapsed &&
            selection.anchorNode !== null &&
            row.contains(selection.anchorNode)
          ) {
            return;
          }
          const link = row.querySelector("a[data-case][href]");
          if (link instanceof HTMLAnchorElement) {
            event.preventDefault();
            link.click();
          }
        });
        body.addEventListener("keydown", (event) => {
          if (
            !(event.target instanceof HTMLTableRowElement) ||
            event.target.getAttribute("data-extended-row") !== "true" ||
            (event.key !== "Enter" && event.key !== " ") ||
            event.altKey ||
            event.ctrlKey ||
            event.metaKey
          ) {
            return;
          }
          const link = event.target.querySelector("a[data-case][href]");
          if (link instanceof HTMLAnchorElement) {
            event.preventDefault();
            link.click();
          }
        });

        rangeGroup?.addEventListener("click", (event) => {
          const button =
            event.target instanceof Element
              ? event.target.closest("button[data-frontier-range]")
              : null;
          if (!(button instanceof HTMLButtonElement)) {
            return;
          }
          const stop = Number.parseInt(button.getAttribute("data-frontier-range") ?? "", 10);
          if (!Number.isNaN(stop)) {
            void activateRange(stop, true);
          }
        });
        rangeGroup?.addEventListener("keydown", (event) => {
          if (!(event instanceof KeyboardEvent)) {
            return;
          }
          const focused = document.activeElement;
          const index = focused instanceof HTMLButtonElement ? rangeButtons.indexOf(focused) : -1;
          if (index < 0 || event.altKey || event.ctrlKey || event.metaKey) {
            return;
          }
          /** @type {Record<string, number>} */
          const move = {
            ArrowRight: (index + 1) % rangeButtons.length,
            ArrowLeft: (index + rangeButtons.length - 1) % rangeButtons.length,
            Home: 0,
            End: rangeButtons.length - 1,
          };
          const nextIndex = move[event.key];
          if (nextIndex === undefined) {
            return;
          }
          const next = rangeButtons[nextIndex];
          if (next === undefined) {
            return;
          }
          event.preventDefault();
          next.focus();
          const stop = Number.parseInt(next.getAttribute("data-frontier-range") ?? "", 10);
          if (!Number.isNaN(stop)) {
            void activateRange(stop, true);
          }
        });

        restoreFrontierRange = () => {
          const target = parseFrontierMaxN(location.search, defaultMaxN, effectiveStops);
          void activateRange(target, false);
        };

        let initialStop = parseFrontierMaxN(location.search, defaultMaxN, effectiveStops);
        const hashMatch = /^n-(\d+)$/.exec(fragmentTarget());
        if (hashMatch !== null) {
          const hashN = Number.parseInt(hashMatch[1] ?? "", 10);
          if (!Number.isNaN(hashN) && hashN > initialStop && hashN <= availableMaxN) {
            const needed = effectiveStops.find((stop) => stop >= hashN);
            if (needed !== undefined) {
              initialStop = needed;
            }
          }
        }
        if (initialStop > baseMaxN) {
          activeMaxN = baseMaxN;
          void activateRange(initialStop, false);
        } else {
          activeMaxN = initialStop;
          markRangeButtons(initialStop);
          syncNumberInputs(initialStop, null);
        }
      }

      tools.addEventListener("input", applyFilters);
      tools.addEventListener("change", applyFilters);
      window.addEventListener("hashchange", applyFilters);
      window.addEventListener("popstate", () => {
        restoreSignificance();
        if (restoreFrontierRange !== null) {
          restoreFrontierRange();
        } else {
          applyFilters();
        }
      });
      presetFilters(tools, new URLSearchParams(location.search));
      restoreSignificance();
      if (tools.getAttribute?.("data-frontier-loading") !== "true") {
        applyFilters();
      }
    }
  }

  /**
   * The tools bar a table's wrapper follows: the element right before it. Null where
   * there is none.
   * @param {Element | null} wrap
   * @returns {Element | null}
   */
  function toolsBefore(wrap) {
    const before = wrap?.previousElementSibling ?? null;
    return before?.classList.contains("site-table-tools") ? before : null;
  }

  /**
   * One chronological table keeps its earlier rows in a second, native row group.
   * @param {HTMLTableElement} table
   */
  function enhanceRecent(table) {
    if (table.hasAttribute("data-site-table-ready")) {
      return;
    }
    const button = table.querySelector("button[data-recent-toggle]");
    const row = table.querySelector("[data-recent-toggle-row]");
    const older = document.getElementById(button?.getAttribute("aria-controls") ?? "");
    if (
      !(button instanceof HTMLButtonElement) ||
      !(row instanceof HTMLTableRowElement) ||
      !(older instanceof HTMLTableSectionElement) ||
      older.parentElement !== table
    ) {
      return;
    }
    const label = button.querySelector("[data-recent-label]");
    const icon = button.querySelector(".site-icon-arrow");
    const hasEarlier = older.rows.length > 0;
    /** @param {boolean} open */
    const setOpen = (open) => {
      if (!open && older.contains(document.activeElement)) {
        button.focus();
      }
      button.setAttribute("aria-expanded", String(open));
      table.dataset.recentExpanded = String(open);
      older.hidden = !open;
      if (label) {
        label.textContent = open
          ? (button.dataset.labelLess ?? "Hide earlier results")
          : (button.dataset.labelMore ?? "Earlier results");
      }
      if (icon instanceof HTMLElement) {
        icon.dataset.arrow = open ? "double-up" : "double-down";
      }
    };
    table.dataset.recentReady = "true";
    table.setAttribute("data-site-table-ready", "");
    button.disabled = !hasEarlier;
    row.hidden = !hasEarlier;
    setOpen(false);
    button.addEventListener("click", () => {
      setOpen(button.getAttribute("aria-expanded") !== "true");
    });
    const revealFragment = () => {
      const target = document.getElementById(fragmentTarget());
      if (hasEarlier && target && (older.contains(target) || row.contains(target))) {
        setOpen(true);
        target.scrollIntoView({ block: "start" });
      }
    };
    revealFragment();
    window.addEventListener("hashchange", revealFragment);
  }

  /** Enhance every site table on the page. */
  function init() {
    // The overview has a bounded recent set. Its complete-table link carries supported
    // filter query state, so a query selecting older results reaches the full dataset.
    const all = document.querySelector("a[data-all-results]");
    if (all instanceof HTMLAnchorElement) {
      const destination = all.href;
      const updateDestination = () => {
        const fragment = fragmentTarget();
        const retired = (() => {
          try {
            const aliases = JSON.parse(all.getAttribute("data-retired-results") ?? "{}");
            return /^t-\d+$/.test(fragment) &&
              Object.hasOwn(aliases, fragment) &&
              aliases[fragment] === `result/${fragment}.html`
              ? aliases[fragment]
              : null;
          } catch {
            return null;
          }
        })();
        const target = new URL(retired ?? destination, destination);
        const source = new URLSearchParams(location.search);
        for (const [key, value] of source) {
          if (
            [
              "status",
              "kind",
              "activity",
              "source",
              "project",
              "n",
              "n-min",
              "n-max",
              "s",
              "s-min",
              "s-max",
              "v",
              "v-min",
              "v-max",
              "c",
              "c-min",
              "c-max",
              "age",
              "age-max",
              "added",
              "added-age",
              "added-since",
              "superseded",
              "current",
              "search",
            ].includes(key)
          ) {
            target.searchParams.set(key, value);
          }
        }
        const known = (all.getAttribute("data-result-ids") ?? "").split(/\s+/);
        if (fragment && (retired || known.includes(fragment))) {
          target.hash = location.hash;
        }
        all.href = target.href;
      };
      updateDestination();
      window.addEventListener("hashchange", updateDestination);
    }
    for (const table of document.querySelectorAll("table.site-table")) {
      if (!(table instanceof HTMLTableElement)) {
        continue;
      }
      if (table.hasAttribute("data-recent-results")) {
        enhanceRecent(table);
      } else {
        enhance(table, toolsBefore(table.closest(".site-table-wrap")));
      }
    }
  }

  globalThis.SiteTable = {
    compareKeys,
    sortOrder,
    covers,
    rowMatches,
    countText,
    localDay,
    utcDay,
    ageCutoff,
    controlParam,
    init,
  };

  if (typeof document === "undefined") {
    return;
  }
  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init, { once: true });
  } else {
    init();
  }
})();
