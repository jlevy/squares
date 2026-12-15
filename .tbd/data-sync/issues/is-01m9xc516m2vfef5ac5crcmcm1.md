---
type: is
id: is-01m9xc516m2vfef5ac5crcmcm1
title: "Validate: Linux x86-64 GCC/GMP/AVX2 replay of de Winter #1247 (n=240) and #1248 (n=71, 273, 304, 308) exact-side elimination bridges and global real-root counts (~1-1.5 CPU-h, T-411, T-413..T-416)"
kind: task
status: open
priority: 3
version: 1
labels:
  - validation
dependencies: []
created_at: 2026-12-15T17:31:38.068Z
updated_at: 2026-12-15T17:31:38.068Z
---
Replay Joost de Winter's upstream multi-modular C++/GMP elimination bridges and global real-root counts on Linux x86-64 with GCC, GMP, and AVX2 to promote T-411 (#1247, n=240, deg 1,566, n240/norm.cpp, ~70 CPU-s) and T-413..T-416 (#1248, n=71 deg 13,708 n71/norm.cpp with AVX2, n=273 deg 8,544 n273/{stage1,stage2,push}.cpp, n=304 deg 26,910 n304/{z,bi,side}.cpp, n=308 earlier T-354 deg 11,576 n308-earlier/{bivar,push}.cpp, ~1-1.5 CPU-h total) from V3/C1 to V3/C2 (or clean-room port for V3/C3). Blocked on macOS ARM64 Clang by non-standard #include <bits/stdc++.h> and x86-64 -mavx2 (reviews review-2026-12-14-de-winter-1247-exact-polys.md and review-2026-12-14-de-winter-1248-exact-polys.md, findings F-1 and F-3).
