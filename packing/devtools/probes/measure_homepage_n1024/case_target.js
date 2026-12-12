// Scroll case `n` into view on the Canvas atlas and return its viewport click coordinates.
async (/** @type {number} */ targetN) => {
  const block = document.querySelector("[data-atlas-grid]");
  const controller = block instanceof HTMLElement ? block.atlasCanvas : undefined;
  if (controller === undefined) {
    throw new Error("homepage atlas canvas not mounted");
  }
  controller.scrollToCase(targetN);
  for (let i = 0; i < 4; i += 1) {
    await new Promise((resolve) => {
      requestAnimationFrame(resolve);
    });
  }
  controller.renderNow();
  const rect = controller.screenRectForCase(targetN);
  return {
    n: targetN,
    rect,
    maxN: controller.state().maxN,
  };
};
