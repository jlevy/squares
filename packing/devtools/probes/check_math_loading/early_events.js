// Early input, before fonts are released: moves every slider twice and fires the resize and
// print events the page listens to, then returns the frozen values each slider was left at.
// Playwright retains this snapshot outside the page, independently of boot resets.
// The document is a pixel narrower meanwhile, and the probe waits for the frame that shows what
// a ResizeObserver did with that. All of it runs inside the page, so a busy runner's round
// trips are not part of the time the fonts are held.
/** @returns {Promise<ReadonlyArray<Readonly<{ id: string, value: string }>>>} */
async () => {
  if (document.readyState === "loading") {
    await new Promise((resolve) => {
      document.addEventListener("DOMContentLoaded", () => setTimeout(resolve, 0), { once: true });
    });
  }
  const control = globalThis.__mathLoadControl;
  if (control) {
    control.timing.earlyEventsStarted = performance.now();
  }
  const sliders = [
    .../** @type {NodeListOf<HTMLInputElement>} */ (
      document.querySelectorAll('input[type="range"]')
    ),
  ];
  const targets = sliders.map((slider, index) => {
    const min = Number(slider.min || 0),
      max = Number(slider.max || 100);
    const step = Number(slider.step) || 1;
    const steps = Math.floor((max - min) / step);
    let value = min + step * ((index + 1) % (steps + 1));
    if (value === Number(slider.value)) {
      value = value === max ? min : max;
    }
    if (value === Number(slider.value)) {
      throw new Error(`No distinct target for ${slider.id}`);
    }
    return Object.freeze({ id: slider.id, value: String(value) });
  });
  Object.freeze(targets);
  const root = document.documentElement;
  const width = root.style.width;
  root.style.width = "calc(100% - 1px)";
  for (const [index, slider] of sliders.entries()) {
    const target = /** @type {{ id: string, value: string }} */ (targets[index]);
    slider.value = target.value === slider.max ? slider.min : slider.max;
    slider.dispatchEvent(new Event("input", { bubbles: true }));
    slider.value = target.value;
    slider.dispatchEvent(new Event("input", { bubbles: true }));
  }
  window.dispatchEvent(new Event("resize"));
  window.dispatchEvent(new Event("beforeprint"));
  window.dispatchEvent(new Event("afterprint"));
  if (control) {
    control.timing.earlyEventsCompleted = performance.now();
  }
  // Observers run after a frame's callbacks, so the second frame is the first to show it.
  await new Promise((resolve) => requestAnimationFrame(resolve));
  await new Promise((resolve) => requestAnimationFrame(resolve));
  root.style.width = width;
  if (control) {
    control.timing.resizeObserved = performance.now();
  }
  return targets;
};
