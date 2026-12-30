// `check_math_loading/early_events.js`: the early-input targets are frozen before any event can
// reset the sliders, and each ends at a value distinct from where it started.
import assert from "node:assert/strict";
import { probe } from "../probe.mjs";

const sliders = ["kslider-one", "phi-one", "kslider-two", "phi-two"].map((id) => ({
  id,
  min: "0",
  max: "450",
  step: "1",
  value: id.startsWith("phi-") ? "196" : "0",
  /** @type {string[]} */
  events: [],
  dispatchEvent() {
    this.events.push(this.value);
  },
}));
const initial = sliders.map((slider) => slider.value);
/** @type {(() => void)|null} */
let parsed = null;
const control = {
  timing: {
    /** @type {number|null} */
    earlyEventsStarted: null,
    /** @type {number|null} */
    earlyEventsCompleted: null,
    /** @type {number|null} */
    resizeObserved: null,
  },
};
/** The document's width at each frame. @type {string[]} */
const widths = [];
const documentElement = { style: { width: "" } };
Object.assign(globalThis, {
  __mathLoadControl: control,
  /** @param {() => void} callback */
  requestAnimationFrame(callback) {
    widths.push(documentElement.style.width);
    queueMicrotask(callback);
  },
  document: {
    documentElement,
    readyState: "loading",
    /** @param {string} name @param {() => void} callback */
    addEventListener(name, callback) {
      assert.equal(name, "DOMContentLoaded");
      parsed = callback;
    },
    querySelectorAll: () => sliders,
  },
  window: {
    dispatchEvent() {
      sliders.forEach((slider, i) => {
        slider.value = /** @type {string} */ (initial[i]);
      });
    },
  },
});

const pending = /** @type {() => Promise<readonly { id: string, value: string }[]>} */ (
  probe("devtools/probes/check_math_loading/early_events.js")
)();
assert.equal(control.timing.earlyEventsStarted, null, "input waits for the document");
/** @type {() => void} */ (/** @type {unknown} */ (parsed))();
const targets = await pending;
assert.ok(typeof control.timing.earlyEventsStarted === "number");
assert.ok(typeof control.timing.earlyEventsCompleted === "number");
assert.ok(control.timing.earlyEventsCompleted >= control.timing.earlyEventsStarted);
const narrowed = "calc(100% - 1px)";
assert.deepEqual(widths, [narrowed, narrowed], "the narrower size lasts two frames");
assert.equal(documentElement.style.width, "");
assert.ok(typeof control.timing.resizeObserved === "number");
assert.ok(control.timing.resizeObserved >= control.timing.earlyEventsCompleted);
assert.equal(Object.isFrozen(targets), true);
assert.equal(new Set(targets.map((target) => target.value)).size, sliders.length);
for (const [i, target] of targets.entries()) {
  const slider = /** @type {(typeof sliders)[number]} */ (sliders[i]);
  assert.equal(Object.isFrozen(target), true);
  assert.notEqual(target.value, initial[i], "dropping all input must change output");
  assert.notEqual(target.value, slider.value, "boot resets cannot revise expectations");
  assert.equal(slider.events.length, 2);
  assert.notEqual(slider.events[0], slider.events[1]);
  assert.equal(slider.events[1], target.value);
}
