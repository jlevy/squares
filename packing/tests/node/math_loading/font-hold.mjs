// `check_math_loading/hold_fonts.js`: holds both font-loading APIs without a global
// `FontFaceSet` constructor, lets empty matches through, and gives the observer a native load.
import assert from "node:assert/strict";
import { probe } from "../probe.mjs";

/** @type {unknown[][]} */
const calls = [];
Object.assign(globalThis, {
  FontFace: class {
    /** @param {unknown[]} args */
    load(...args) {
      calls.push(["face", ...args]);
      return Promise.resolve(this);
    }
  },
});
const document = {
  /** @type {Map<string, () => void>} */
  events: new Map(),
  /** @param {string} name @param {() => void} callback */
  addEventListener(name, callback) {
    this.events.set(name, callback);
  },
  fonts: new (class {
    /** @param {string[]} args */
    load(...args) {
      calls.push(["set", ...args]);
      return Promise.resolve(String(args[0]).includes("excluded") ? [] : ["matched face"]);
    }
    /**
     * @param {string} spec
     * @param {string} text
     */
    check(spec, text) {
      return spec === "16px test" && text === "x";
    }
  })(),
};
Object.assign(globalThis, { document });
assert.equal("FontFaceSet" in globalThis, false);

/** @type {{ callback: () => void, delay: number }[]} */
const timers = [];
Object.assign(globalThis, {
  /** @param {() => void} callback @param {number} delay */
  setTimeout(callback, delay) {
    timers.push({ callback, delay });
  },
});
const hold = /** @type {(options: { holdMs: number }) => void} */ (
  probe("devtools/probes/check_math_loading/hold_fonts.js")
);
hold({ holdMs: 2400 });
/** @type {{ heldLoads: number, timing: { firstFontCall: number|null, firstHeldLoad: number|null, domContentLoaded: number|null, released: number|null }, release(): void, nativeLoad(spec: string): Promise<unknown> }} */
const control = Reflect.get(globalThis, "__mathLoadControl");
const FontFace = Reflect.get(globalThis, "FontFace");

let matchedDone = false,
  emptyDone = false;
const requests = [
  new FontFace().load("face argument"),
  document.fonts.load("12px test").then(() => {
    matchedDone = true;
  }),
  document.fonts.load("12px excluded").then(() => {
    emptyDone = true;
  }),
];
document.events.get("DOMContentLoaded")?.();
assert.equal(typeof control.timing.firstFontCall, "number");
assert.equal(typeof control.timing.firstHeldLoad, "number");
assert.equal(typeof control.timing.domContentLoaded, "number");
assert.equal(control.timing.released, null);
assert.equal(document.fonts.check("16px test", "x"), true);
assert.deepEqual(
  await control.nativeLoad("16px test"),
  ["matched face"],
  "the independent observer bypasses the test gate",
);
await Promise.resolve();
assert.equal(control.heldLoads, 2);
assert.equal(matchedDone, false);
assert.equal(emptyDone, true, "excluded Unicode/system families must not be held");
assert.equal(
  calls.some(([kind]) => kind === "face"),
  false,
);
control.release();
assert.equal(typeof control.timing.released, "number");
await Promise.all(requests);
assert.equal(matchedDone, true);
const released = control.timing.released;
assert.deepEqual(
  timers.map(({ delay }) => delay),
  [2400],
  "one limit, counted from the first request",
);
timers[0]?.callback();
assert.equal(control.timing.released, released, "the limit cannot move an earlier release");
assert.equal(document.fonts.check("16px missing", "x"), false);
assert.deepEqual(calls, [
  ["set", "12px test"],
  ["set", "12px excluded"],
  ["set", "16px test"],
  ["face", "face argument"],
]);

// Without a release from outside, the limit alone ends the hold.
hold({ holdMs: 2400 });
/** @type {typeof control & { released: boolean }} */
const limited = Reflect.get(globalThis, "__mathLoadControl");
const late = document.fonts.load("14px test");
assert.equal(limited.released, false);
timers[1]?.callback();
assert.equal(limited.released, true);
await late;
