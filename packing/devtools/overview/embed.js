// Head bootstrap: preserve layout queries and navigation geometry before first paint.
(() => {
  const root = document.documentElement;
  root.dataset.siteNavEnhanced = "true";
  const query = new URLSearchParams(location.search);
  const maxN = query.get("max-n") ?? "";
  const parsedMaxN = Number(maxN);
  if (
    /^\d+$/.test(maxN) &&
    parsedMaxN >= 1 &&
    parsedMaxN <= 10000 &&
    /\/(atlas\.html|index\.html|frontier\.html)?$/.test(location.pathname)
  ) {
    root.setAttribute("data-site-atlas-max-n", String(parsedMaxN));
  }
  if (location.pathname.endsWith("/atlas.html")) {
    root.setAttribute("data-site-atlas-view", query.get("atlas") === "grid" ? "grid" : "triangle");
    const scale = query.get("scale");
    root.setAttribute(
      "data-site-atlas-scale",
      scale === "fixed" || scale === "global" ? scale : "row",
    );
  }
  const size = query.get("size") ?? "";
  if (["small", "medium", "large", "xlarge"].includes(size)) {
    root.setAttribute("data-site-atlas-size", size);
  } else if (
    /\/(atlas\.html|index\.html)?$/.test(location.pathname) &&
    location.hash.length < 2 &&
    query.get("atlas") !== "grid" &&
    query.get("view") !== "embed" &&
    !matchMedia("(prefers-reduced-motion: reduce)").matches
  ) {
    root.setAttribute("data-site-atlas-follow", "");
  }
  if (query.get("view") !== "embed") {
    return;
  }
  root.setAttribute("data-site-view", "embed");
  document.addEventListener(
    "click",
    (event) => {
      const link = event.target instanceof Element ? event.target.closest("a[href]") : null;
      if (!(link instanceof HTMLAnchorElement) || link.getAttribute("href")?.startsWith("#")) {
        return;
      }
      link.target = "_top";
    },
    true,
  );
})();
