// Inspect live frontier table rows, range controls, filter bounds, and count readout.
() => {
  const tools = document.querySelector('.site-table-tools[data-table="frontier"]');
  const table = document.querySelector("#frontier-table table.site-table");
  const body = table instanceof HTMLTableElement ? (table.tBodies[0] ?? null) : null;
  const rows = body ? Array.from(body.rows) : [];
  const visible = rows.filter((row) => !row.hidden);
  const extended = rows.filter((row) => row.getAttribute("data-extended-row") === "true");
  const visibleExtended = extended.filter((row) => !row.hidden);
  const count = tools?.querySelector(".site-count") ?? null;
  const minInput = tools?.querySelector('input[data-filter="n"][data-bound="min"]') ?? null;
  const maxInput = tools?.querySelector('input[data-filter="n"][data-bound="max"]') ?? null;
  const selectedTab = tools?.querySelector('button[data-frontier-range][aria-selected="true"]');
  const firstVisible = visible[0];
  const lastVisible = visible[visible.length - 1];
  return {
    totalRows: rows.length,
    visibleRows: visible.length,
    extendedRows: extended.length,
    visibleExtendedRows: visibleExtended.length,
    countText: (count?.textContent ?? "").trim(),
    activeMaxN: tools?.getAttribute("data-frontier-max-n") ?? null,
    loading: tools?.getAttribute("data-frontier-loading") ?? null,
    nMinMaxAttr: minInput instanceof HTMLInputElement ? minInput.max : null,
    nMaxMaxAttr: maxInput instanceof HTMLInputElement ? maxInput.max : null,
    nMaxPlaceholder: maxInput instanceof HTMLInputElement ? maxInput.placeholder : null,
    selectedRange: selectedTab?.getAttribute("data-frontier-range") ?? null,
    firstVisibleN: firstVisible?.getAttribute("data-n") ?? null,
    lastVisibleN: lastVisible?.getAttribute("data-n") ?? null,
    urlSearch: location.search,
  };
};
