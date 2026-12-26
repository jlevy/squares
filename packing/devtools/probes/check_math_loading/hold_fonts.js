// Installed before parsing: holds successful font loads until `__mathLoadControl.release()`,
// or for `holdMs` after the first font request, whichever comes first. The runtime shows native
// MathML when its fonts take longer than `FACE_WAIT_MS`; a hold past that would time how fast
// the runner answers Playwright and report the page's intended recovery as an early paint.
// Gate successful loads only when CSS actually matches a declared face. Empty
// unicode-range/system-family results remain immediate. CSS and the independent
// oracle can decode fonts normally; this tests the explicit readiness contract.
// `prepare_n11_lower_bounds_explainer_math.check_geometry` separately holds real font requests.
/** @param {{ holdMs: number }} options */
({ holdMs }) => {
  /** @type {(value?: unknown) => void} */
  let release = () => undefined;
  const gate = new Promise((resolve) => {
    release = resolve;
  });
  // `nativeLoad` is added below, once the prototype's own `load` is in hand.
  const control = /** @type {SquaresMathLoadControl} */ ({
    heldLoads: 0,
    released: false,
    timing: {
      started: performance.now(),
      firstFontCall: null,
      firstHeldLoad: null,
      domContentLoaded: null,
      earlyEventsStarted: null,
      earlyEventsCompleted: null,
      resizeObserved: null,
      released: null,
    },
    release() {
      if (this.released) {
        return;
      }
      this.timing.released = performance.now();
      this.released = true;
      release();
    },
  });
  globalThis.__mathLoadControl = control;
  const requested = () => {
    if (control.timing.firstFontCall === null) {
      control.timing.firstFontCall = performance.now();
      setTimeout(() => control.release(), holdMs);
    }
  };
  document.addEventListener(
    "DOMContentLoaded",
    () => {
      control.timing.domContentLoaded = performance.now();
    },
    { once: true },
  );
  const fontSet = Object.getPrototypeOf(document.fonts),
    loadSet = fontSet.load;
  control.nativeLoad = loadSet.bind(document.fonts);
  // Some pinned Chromium versions have no global FontFaceSet constructor.
  /** @param {Parameters<FontFaceSet["load"]>} args */
  fontSet.load = function (...args) {
    requested();
    const promise = loadSet.apply(this, args);
    if (control.released) {
      return promise;
    }
    return promise.then((/** @type {FontFace[]} */ faces) => {
      if (!faces.length) {
        return faces;
      }
      control.heldLoads++;
      control.timing.firstHeldLoad ??= performance.now();
      return gate.then(() => faces);
    });
  };
  const loadFace = FontFace.prototype.load;
  /** @this {FontFace} @param {unknown[]} args */
  FontFace.prototype.load = function (...args) {
    requested();
    if (control.released) {
      return loadFace.apply(this, /** @type {[]} */ (args));
    }
    control.heldLoads++;
    control.timing.firstHeldLoad ??= performance.now();
    return gate.then(() => loadFace.apply(this, /** @type {[]} */ (args)));
  };
};
