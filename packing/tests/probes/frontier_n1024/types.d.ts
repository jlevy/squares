/** Group-local ambient declarations for `packing/tests/probes/frontier_n1024/`. */

interface FrontierVitalsState {
  supported: boolean;
  cls: number;
  windowValue: number;
  windowStart: number;
  lastShift: number;
  lcpMs: number;
  longestTaskMs: number;
  blockingMs: number;
  shifts: number;
  longTaskCount: number;
}

interface Window {
  __frontierVitals?: FrontierVitalsState;
}
