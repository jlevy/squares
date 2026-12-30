// One reader action on the results table, timed from the action to the second animation
// frame after it: the first frame's callbacks run before that frame's style, layout and
// paint, so the second runs once the table's answer has been painted. A control with no
// `value` is pressed; one with a `value` is set to it and announced as a change, as the
// filter bar hears its own controls (`table.js`). Returns the time and the rows shown.
/** @param {{ selector: string, value: string | null }} action */
async ({ selector, value }) => {
  const control = document.querySelector(selector);
  if (!(control instanceof HTMLElement)) {
    throw new Error(`no control matches ${selector}`);
  }
  const frame = () => new Promise((resolve) => requestAnimationFrame(() => resolve(undefined)));
  await frame();
  await frame();
  const started = performance.now();
  if (value === null) {
    control.click();
  } else if (control instanceof HTMLSelectElement || control instanceof HTMLInputElement) {
    control.value = value;
    control.dispatchEvent(new Event("change", { bubbles: true }));
  } else {
    throw new Error(`${selector} takes no value`);
  }
  await frame();
  await frame();
  const ms = performance.now() - started;
  const rows = [...document.querySelectorAll(".site-results tbody tr")].filter(
    (row) => row instanceof HTMLElement && !row.hidden && row.offsetParent !== null,
  ).length;
  return { ms, rows };
};
