// Execute one controller action on the mounted atlas canvas and wait for frames to paint.
async (
  /** @type {{
   *   kind:
   *     | "setView"
   *     | "setSize"
   *     | "setScale"
   *     | "setDrawing"
   *     | "setMaxN"
   *     | "hold"
   *     | "scrollToCase"
   *     | "screenRectForCase"
   *     | "waitSettled"
   *     | "focusCanvas"
   *     | "scrollPage",
   *   view?: "grid" | "triangle",
   *   size?: "small" | "medium" | "large" | "xlarge",
   *   scale?: "row" | "fixed" | "global",
   *   drawing?: "regularized" | "original",
   *   maxN?: number,
   *   n?: number,
   *   scrollY?: number,
   *   settle?: boolean,
   * }} */ req,
) => {
  const block = document.querySelector("[data-atlas-grid]");
  const controller = block instanceof HTMLElement ? block.atlasCanvas : undefined;
  if (controller === undefined) {
    throw new Error("atlas canvas not mounted");
  }

  /** @param {number} count */
  const waitFrames = async (count) => {
    for (let i = 0; i < count; i += 1) {
      await new Promise((resolve) => {
        requestAnimationFrame(resolve);
      });
    }
  };

  if (req.kind === "setView" && req.view !== undefined) {
    controller.setView(req.view);
  } else if (req.kind === "setSize" && req.size !== undefined) {
    controller.setSize(req.size);
  } else if (req.kind === "setScale" && req.scale !== undefined) {
    controller.setScale(req.scale);
  } else if (req.kind === "setDrawing" && req.drawing !== undefined) {
    controller.setDrawing(req.drawing);
  } else if (req.kind === "setMaxN" && req.maxN !== undefined) {
    await controller.setMaxN(req.maxN);
  } else if (req.kind === "hold") {
    controller.hold();
  } else if (req.kind === "scrollToCase" && req.n !== undefined) {
    controller.scrollToCase(req.n);
    await waitFrames(4);
    controller.renderNow();
  } else if (req.kind === "screenRectForCase" && req.n !== undefined) {
    controller.renderNow();
    return {
      rect: controller.screenRectForCase(req.n),
      state: controller.state(),
    };
  } else if (req.kind === "focusCanvas") {
    controller.canvas.focus();
    await waitFrames(2);
  } else if (req.kind === "scrollPage" && req.scrollY !== undefined) {
    window.scrollTo({ top: req.scrollY, behavior: "instant" });
    await waitFrames(3);
  }

  if (req.settle !== false) {
    await controller.whenSettled();
  }
  await waitFrames(3);
  return {
    rect: req.n !== undefined ? controller.screenRectForCase(req.n) : null,
    state: controller.state(),
  };
};
