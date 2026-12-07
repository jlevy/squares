"""Independent continuous multi-start SLP search for 15-flat + 3-tilted packings of n=18."""

from __future__ import annotations

import json
import math
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import Any

import numpy as np
from scipy.optimize import linprog

OUT_PATH = Path(
    "/Volumes/spud-ext3/squares-intake-2026-12-06/staging/review-1131/"
    "packing/resources/web/zeng-n18-1131-review-2026-12-06/out/counterexample-search.json"
)
WIDE_EXACT_PATH = Path(
    "/Volumes/spud-ext3/squares-intake-2026-12-06/sources/zeng-1131/n18-14flat-wide-exact.json"
)

N = 18
TARGET_L = 4.82288
H_SIDE = (7.0 + math.sqrt(7.0)) / 2.0


def eval_packing(
    x: np.ndarray, y: np.ndarray, theta: np.ndarray, side_l: float
) -> tuple[float, float]:
    """Exact max wall violation and max pairwise overlap violation (positive = overlap)."""
    c = np.cos(theta)
    s = np.sin(theta)
    hw = 0.5 * (np.abs(c) + np.abs(s))
    wall_viol = float(
        max(np.max(hw - x), np.max(x + hw - side_l), np.max(hw - y), np.max(y + hw - side_l))
    )

    max_ov = -1e9
    for i in range(N):
        ci, si = c[i], s[i]
        for j in range(i + 1, N):
            dx = x[j] - x[i]
            dy = y[j] - y[i]
            if abs(dx) >= hw[i] + hw[j] - 1e-12 or abs(dy) >= hw[i] + hw[j] - 1e-12:
                continue
            cj, sj = c[j], s[j]
            best_sep = -1e9
            for nx, ny in ((ci, si), (-si, ci), (cj, sj), (-sj, cj)):
                proj = abs(dx * nx + dy * ny)
                rad_i = 0.5 * (abs(ci * nx + si * ny) + abs(-si * nx + ci * ny))
                rad_j = 0.5 * (abs(cj * nx + sj * ny) + abs(-sj * nx + cj * ny))
                sep = proj - (rad_i + rad_j)
                best_sep = max(best_sep, sep)
            max_ov = max(max_ov, -best_sep)
    return max(0.0, wall_viol), max(0.0, max_ov)


def _pair_sep_value(
    dx: float,
    dy: float,
    ti: float,
    tj: float,
    *,
    owner: int,
    use_first_axis: bool,
    axis_sign: float,
) -> float:
    ci_, si_ = math.cos(ti), math.sin(ti)
    cj_, sj_ = math.cos(tj), math.sin(tj)
    if owner == 0:
        anx, any_ = (ci_ * axis_sign, si_ * axis_sign) if use_first_axis else (
            -si_ * axis_sign,
            ci_ * axis_sign,
        )
    else:
        anx, any_ = (cj_ * axis_sign, sj_ * axis_sign) if use_first_axis else (
            -sj_ * axis_sign,
            cj_ * axis_sign,
        )
    ri_ = 0.5 * (abs(ci_ * anx + si_ * any_) + abs(-si_ * anx + ci_ * any_))
    rj_ = 0.5 * (abs(cj_ * anx + sj_ * any_) + abs(-sj_ * anx + cj_ * any_))
    return dx * anx + dy * any_ - (ri_ + rj_)


def slp_step_matrix(
    x: np.ndarray,
    y: np.ndarray,
    th: np.ndarray,
    free_map: dict[int, int],
    n_free: int,
    *,
    with_slack: bool,
) -> tuple[np.ndarray, np.ndarray]:
    """Build linearized wall and pairwise separation constraints."""
    nv = 2 * N + n_free + 1 + (1 if with_slack else 0)
    idx_l = 2 * N + n_free
    idx_s = idx_l + 1 if with_slack else -1

    c = np.cos(th)
    s = np.sin(th)
    hw = 0.5 * (np.abs(c) + np.abs(s))
    dhw = 0.5 * (-np.sign(c) * s + np.sign(s) * c)

    rows: list[np.ndarray] = []
    rhs: list[float] = []

    for i in range(N):
        r = np.zeros(nv)
        r[i] = -1.0
        if i in free_map:
            r[2 * N + free_map[i]] = dhw[i]
        if with_slack:
            r[idx_s] = -1.0
        rows.append(r)
        rhs.append(x[i] - hw[i])

        r = np.zeros(nv)
        r[i] = 1.0
        r[idx_l] = -1.0
        if i in free_map:
            r[2 * N + free_map[i]] = dhw[i]
        if with_slack:
            r[idx_s] = -1.0
        rows.append(r)
        rhs.append(-x[i] - hw[i])

        r = np.zeros(nv)
        r[N + i] = -1.0
        if i in free_map:
            r[2 * N + free_map[i]] = dhw[i]
        if with_slack:
            r[idx_s] = -1.0
        rows.append(r)
        rhs.append(y[i] - hw[i])

        r = np.zeros(nv)
        r[N + i] = 1.0
        r[idx_l] = -1.0
        if i in free_map:
            r[2 * N + free_map[i]] = dhw[i]
        if with_slack:
            r[idx_s] = -1.0
        rows.append(r)
        rhs.append(-y[i] - hw[i])

    for i in range(N):
        ci, si = float(c[i]), float(s[i])
        for j in range(i + 1, N):
            dx = float(x[j] - x[i])
            dy = float(y[j] - y[i])
            if abs(dx) > 1.85 or abs(dy) > 1.85:
                continue
            cj, sj = float(c[j]), float(s[j])
            best_sep = -1e9
            best_owner = 0
            best_first = True
            best_axis = (1.0, 0.0)
            best_sign = 1.0
            for owner, is_first, (nx, ny) in (
                (0, True, (ci, si)),
                (0, False, (-si, ci)),
                (1, True, (cj, sj)),
                (1, False, (-sj, cj)),
            ):
                dot = dx * nx + dy * ny
                sgn = 1.0 if dot >= 0.0 else -1.0
                rad_i = 0.5 * (abs(ci * nx + si * ny) + abs(-si * nx + ci * ny))
                rad_j = 0.5 * (abs(cj * nx + sj * ny) + abs(-sj * nx + cj * ny))
                sep = sgn * dot - (rad_i + rad_j)
                if sep > best_sep:
                    best_sep = sep
                    best_owner = owner
                    best_first = is_first
                    best_axis = (nx, ny)
                    best_sign = sgn
            nx, ny = best_axis[0] * best_sign, best_axis[1] * best_sign
            r = np.zeros(nv)
            r[i] = nx
            r[j] = -nx
            r[N + i] = ny
            r[N + j] = -ny
            if with_slack:
                r[idx_s] = -1.0

            eps = 1e-6
            ti_val, tj_val = float(th[i]), float(th[j])
            if i in free_map:
                f_plus = _pair_sep_value(
                    dx,
                    dy,
                    ti_val + eps,
                    tj_val,
                    owner=best_owner,
                    use_first_axis=best_first,
                    axis_sign=best_sign,
                )
                f_minus = _pair_sep_value(
                    dx,
                    dy,
                    ti_val - eps,
                    tj_val,
                    owner=best_owner,
                    use_first_axis=best_first,
                    axis_sign=best_sign,
                )
                r[2 * N + free_map[i]] = -(f_plus - f_minus) / (2 * eps)
            if j in free_map:
                f_plus = _pair_sep_value(
                    dx,
                    dy,
                    ti_val,
                    tj_val + eps,
                    owner=best_owner,
                    use_first_axis=best_first,
                    axis_sign=best_sign,
                )
                f_minus = _pair_sep_value(
                    dx,
                    dy,
                    ti_val,
                    tj_val - eps,
                    owner=best_owner,
                    use_first_axis=best_first,
                    axis_sign=best_sign,
                )
                r[2 * N + free_map[j]] = -(f_plus - f_minus) / (2 * eps)
            rows.append(r)
            rhs.append(best_sep)

    return np.vstack(rows), np.array(rhs, dtype=float)


def slp_compact(
    x0: np.ndarray,
    y0: np.ndarray,
    th0: np.ndarray,
    free_mask: np.ndarray,
    side_l0: float,
    *,
    iters: int = 80,
) -> tuple[float, float, np.ndarray, np.ndarray, np.ndarray]:
    """Two-phase SLP compactor: Phase 1 removes overlap via slack, Phase 2 minimizes side."""
    x = x0.copy()
    y = y0.copy()
    th = th0.copy()
    side_l = float(side_l0)
    free_indices = np.flatnonzero(free_mask)
    n_free = len(free_indices)
    free_map = {int(sq): idx for idx, sq in enumerate(free_indices)}

    nv_s = 2 * N + n_free + 2
    c_s = np.zeros(nv_s, dtype=float)
    c_s[-1] = 100.0
    c_s[-2] = 0.1
    step_p = 0.25
    step_a = 0.15
    for _ in range(30):
        wv, ov = eval_packing(x, y, th, side_l)
        if max(wv, ov) < 1e-7:
            break
        a_ub, b_ub = slp_step_matrix(x, y, th, free_map, n_free, with_slack=True)
        bounds_lp = [
            *[(-step_p, step_p)] * (2 * N),
            *[(-step_a, step_a)] * n_free,
            (4.4, 6.2),
            (0.0, 5.0),
        ]
        res = linprog(c_s, A_ub=a_ub, b_ub=b_ub, bounds=bounds_lp, method="highs")
        if res.status != 0 or res.x is None:
            step_p *= 0.5
            step_a *= 0.5
            continue
        sol = res.x
        x_new = x + sol[:N]
        y_new = y + sol[N : 2 * N]
        th_new = th.copy()
        for k_idx, sq in enumerate(free_indices):
            th_new[sq] = th[sq] + sol[2 * N + k_idx]
        l_new = float(sol[-2])
        wv_n, ov_n = eval_packing(x_new, y_new, th_new, l_new)
        if max(wv_n, ov_n) <= max(wv, ov) + 1e-4:
            x, y, th, side_l = x_new, y_new, th_new, l_new
        else:
            step_p *= 0.5
            step_a *= 0.5

    nv = 2 * N + n_free + 1
    c_obj = np.zeros(nv, dtype=float)
    c_obj[-1] = 1.0
    step_pos = 0.14
    step_ang = 0.12
    for it in range(iters):
        freeze_ang = it >= iters - 12
        cur_step_ang = 0.0 if freeze_ang else step_ang
        a_ub, b_ub = slp_step_matrix(x, y, th, free_map, n_free, with_slack=False)
        bounds_lp = [
            *[(-step_pos, step_pos)] * (2 * N),
            *[(-cur_step_ang, cur_step_ang)] * n_free,
            (4.2, 6.5),
        ]
        res = linprog(c_obj, A_ub=a_ub, b_ub=b_ub, bounds=bounds_lp, method="highs")
        if res.status != 0 or res.x is None:
            step_pos *= 0.5
            step_ang *= 0.5
            if step_pos < 1e-9:
                break
            continue
        sol = res.x
        x_new = x + sol[:N]
        y_new = y + sol[N : 2 * N]
        th_new = th.copy()
        for k_idx, sq in enumerate(free_indices):
            th_new[sq] = th[sq] + sol[2 * N + k_idx]
        l_new = float(sol[-1])
        wv, ov = eval_packing(x_new, y_new, th_new, l_new)
        old_wv, old_ov = eval_packing(x, y, th, side_l)
        if max(wv, ov) <= max(old_wv, old_ov) + 1e-6 or max(wv, ov) < 1e-8:
            x, y, th, side_l = x_new, y_new, th_new, l_new
            step_pos = min(0.14, step_pos * 1.05) if it < 20 else step_pos * 0.87
            step_ang = step_ang * 0.87
        else:
            step_pos *= 0.5
            step_ang *= 0.5
        if step_pos < 1e-10:
            break

    wv, ov = eval_packing(x, y, th, side_l)
    return side_l, max(wv, ov), x, y, th


def load_wide_14flat() -> tuple[np.ndarray, np.ndarray, np.ndarray, float]:
    data = json.loads(WIDE_EXACT_PATH.read_text(encoding="utf-8"))
    s7 = math.sqrt(7.0)

    def val(pair: list[str]) -> float:
        a_num, a_den = ([*pair[0].split("/"), "1"])[:2]
        b_num, b_den = ([*pair[1].split("/"), "1"])[:2]
        return int(a_num) / int(a_den) + (int(b_num) / int(b_den)) * s7

    side_l = val(data["side"])
    c_val = val(data["cos"])
    s_val = val(data["sin"])
    ang = math.atan2(s_val, c_val)
    xs, ys, ths = [], [], []
    for sq in data["squares"]:
        xs.append(val(sq["center"][0]))
        ys.append(val(sq["center"][1]))
        ths.append(0.0 if sq["orientation"] == "flat" else ang)
    return np.array(xs), np.array(ys), np.array(ths), side_l


def run_worker_batch(args: tuple[int, int, str]) -> dict[str, Any]:
    seed, n_starts, mode = args
    rng = np.random.default_rng(seed)
    free_mask = np.zeros(N, dtype=bool)
    free_mask[15:] = True

    best_l = 999.0
    best_pose: dict[str, Any] | None = None
    best_arrs: tuple[np.ndarray, np.ndarray, np.ndarray] | None = None
    valid_count = 0

    wx, wy, wth, wl = load_wide_14flat()

    for trial in range(n_starts):
        if mode == "grid_holes":
            hx, hy = ((0, 0), (0, 1), (1, 1))[trial % 3]
            l_init = 5.4
            xs, ys, ths = [], [], []
            for i in range(4):
                for j in range(4):
                    if (i, j) == (hx, hy):
                        continue
                    xs.append(0.6 + i * 1.15 + rng.uniform(-0.1, 0.1))
                    ys.append(0.6 + j * 1.15 + rng.uniform(-0.1, 0.1))
                    ths.append(0.0)
            for k in range(3):
                if k == 0:
                    xs.append(0.6 + hx * 1.15 + rng.uniform(-0.35, 0.35))
                    ys.append(0.6 + hy * 1.15 + rng.uniform(-0.35, 0.35))
                elif k == 1 and rng.random() < 0.7:
                    xs.append(0.6 + hx * 1.15 + rng.uniform(-0.5, 0.5))
                    ys.append(0.6 + hy * 1.15 + rng.uniform(-0.5, 0.5))
                else:
                    xs.append(rng.uniform(0.7, l_init - 0.7))
                    ys.append(rng.uniform(0.7, l_init - 0.7))
                ths.append(rng.uniform(-math.pi / 4, math.pi / 4))
            x0, y0, th0 = np.array(xs), np.array(ys), np.array(ths)
        elif mode == "from_14flat":
            flatten_idx = 14 + (trial % 4)
            scale = rng.uniform(1.03, 1.14)
            x0 = wx * scale + rng.uniform(-0.1, 0.1, size=N)
            y0 = wy * scale + rng.uniform(-0.1, 0.1, size=N)
            th0 = wth.copy()
            th0[flatten_idx] = 0.0
            order = [
                *[i for i in range(N) if i != flatten_idx and i < 14],
                flatten_idx,
                *[i for i in range(14, N) if i != flatten_idx],
            ]
            x0, y0, th0 = x0[order], y0[order], th0[order]
            th0[15:] += rng.uniform(-0.35, 0.35, size=3)
            l_init = wl * scale + 0.25
        elif mode == "basin_hop" and best_arrs is not None:
            bx, by, bth = best_arrs
            scale = rng.uniform(1.01, 1.06)
            x0 = bx * scale + rng.uniform(-0.15, 0.15, size=N)
            y0 = by * scale + rng.uniform(-0.15, 0.15, size=N)
            th0 = bth.copy()
            th0[15:] += rng.uniform(-0.3, 0.3, size=3)
            l_init = best_l * scale + 0.1
        else:
            l_init = 5.6
            x0 = rng.uniform(0.6, l_init - 0.6, size=N)
            y0 = rng.uniform(0.6, l_init - 0.6, size=N)
            th0 = np.zeros(N)
            th0[15:] = rng.uniform(-math.pi / 4, math.pi / 4, size=3)

        l_fin, viol, xf, yf, thf = slp_compact(x0, y0, th0, free_mask, l_init, iters=70)
        if viol < 1e-7:
            valid_count += 1
            if l_fin < best_l:
                best_l = l_fin
                best_arrs = (xf.copy(), yf.copy(), thf.copy())
                best_pose = {
                    "L": l_fin,
                    "max_viol": viol,
                    "x": xf.tolist(),
                    "y": yf.tolist(),
                    "theta_deg": [math.degrees(a) for a in thf.tolist()],
                }
    return {
        "mode": mode,
        "starts": n_starts,
        "valid": valid_count,
        "best_L": best_l if best_pose is not None else None,
        "best_pose": best_pose,
    }


def main() -> None:
    t0 = time.perf_counter()
    wx, wy, wth, wl = load_wide_14flat()
    wv0, ov0 = eval_packing(wx, wy, wth, wl)
    free_14 = np.zeros(N, dtype=bool)
    free_14[14:] = True
    l_c, viol_c, _, _, _ = slp_compact(wx, wy, wth, free_14, wl + 0.02, iters=60)

    batches = [
        (113111, 100, "grid_holes"),
        (113112, 100, "grid_holes"),
        (113113, 100, "from_14flat"),
        (113114, 100, "from_14flat"),
        (113115, 60, "random"),
        (113116, 60, "random"),
    ]
    with ProcessPoolExecutor(max_workers=4) as pool:
        results = list(pool.map(run_worker_batch, batches))

    by_mode: dict[str, dict[str, Any]] = {}
    overall_best: dict[str, Any] | None = None
    for r in results:
        m = r["mode"]
        if m not in by_mode:
            by_mode[m] = {"starts": 0, "valid": 0, "best_L": None}
        by_mode[m]["starts"] += r["starts"]
        by_mode[m]["valid"] += r["valid"]
        if r["best_L"] is not None:
            if by_mode[m]["best_L"] is None or r["best_L"] < by_mode[m]["best_L"]:
                by_mode[m]["best_L"] = r["best_L"]
            if overall_best is None or r["best_L"] < overall_best["L"]:
                overall_best = r["best_pose"]

    if overall_best is not None:
        bx = np.array(overall_best["x"])
        by = np.array(overall_best["y"])
        bth = np.array([math.radians(a) for a in overall_best["theta_deg"]])
        free_mask = np.zeros(N, dtype=bool)
        free_mask[15:] = True
        rng = np.random.default_rng(113199)
        hop_valid = 0
        hop_best = overall_best["L"]
        for _ in range(80):
            sc = rng.uniform(1.005, 1.05)
            x0 = bx * sc + rng.uniform(-0.12, 0.12, size=N)
            y0 = by * sc + rng.uniform(-0.12, 0.12, size=N)
            th0 = bth.copy()
            th0[15:] += rng.uniform(-0.25, 0.25, size=3)
            lf, vf, xf, yf, thf = slp_compact(
                x0, y0, th0, free_mask, hop_best * sc + 0.08, iters=75
            )
            if vf < 1e-7:
                hop_valid += 1
                if lf < hop_best:
                    hop_best = lf
                    bx, by, bth = xf.copy(), yf.copy(), thf.copy()
                    overall_best = {
                        "L": lf,
                        "max_viol": vf,
                        "x": xf.tolist(),
                        "y": yf.tolist(),
                        "theta_deg": [math.degrees(a) for a in thf.tolist()],
                    }
        by_mode["basin_hop"] = {"starts": 80, "valid": hop_valid, "best_L": hop_best}

    summary = {
        "target_L": TARGET_L,
        "H_side": H_SIDE,
        "control_14flat_exact_eval": {"L": wl, "wall_viol": wv0, "ov_viol": ov0},
        "control_14flat_compacted": {"L": l_c, "max_viol": viol_c},
        "total_starts": sum(v["starts"] for v in by_mode.values()),
        "total_valid": sum(v["valid"] for v in by_mode.values()),
        "by_mode": by_mode,
        "overall_best_L": overall_best["L"] if overall_best else None,
        "any_below_target_L": bool(overall_best and overall_best["L"] < TARGET_L),
        "best_pose": overall_best,
        "wall_seconds": round(time.perf_counter() - t0, 2),
    }
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    sys.stdout.write(
        json.dumps({k: v for k, v in summary.items() if k != "best_pose"}, indent=2) + "\n"
    )


if __name__ == "__main__":
    main()
