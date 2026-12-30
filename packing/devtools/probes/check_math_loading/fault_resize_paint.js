// Negative control for `--self-test`, injected into the page's head: a ResizeObserver that
// exposes mathematics on the first change of size, without waiting for the held fonts.
() => {
  document.addEventListener("DOMContentLoaded", () => {
    let deliveries = 0;
    new ResizeObserver(() => {
      deliveries++;
      if (deliveries !== 2) {
        return;
      }
      const fault = document.createElement("div");
      fault.innerHTML =
        '<span class="katex" style="visibility:visible!important">' +
        '<span class="katex-html">x + 1 = y</span></span>';
      document.body.prepend(fault);
    }).observe(document.documentElement);
  });
};
