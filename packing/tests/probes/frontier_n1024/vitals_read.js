// Wait for fonts + two animation frames, then return recorded Web Vitals metrics.
async () => {
  await document.fonts.ready;
  await new Promise((resolve) => requestAnimationFrame(() => requestAnimationFrame(resolve)));
  const state = window.__frontierVitals;
  if (state === undefined) {
    return null;
  }
  return {
    supported: state.supported,
    cls: state.cls,
    lcpMs: state.lcpMs,
    longestTaskMs: state.longestTaskMs,
    blockingMs: state.blockingMs,
    shifts: state.shifts,
    longTaskCount: state.longTaskCount,
  };
};
