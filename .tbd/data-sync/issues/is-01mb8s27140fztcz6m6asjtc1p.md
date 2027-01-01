---
type: is
id: is-01mb8s27140fztcz6m6asjtc1p
title: "Import Hakan Karakuş: piercing density of unit squares, pi(U_n) = (2/sqrt 3) n^2 + O(n) with finite bounds for every real side, in Lean; claims the first question of Q-027 and asks to track it apart from Wegner's conjecture (Hakkush-07/square-packing da42491d5415) (#1545)"
kind: task
status: open
priority: 2
version: 1
labels:
  - intake
  - result-import
dependencies: []
parent_id: is-01m8thvyv7bhpcbrajgg1n4wbx
created_at: 2027-01-01T14:04:37.796Z
updated_at: 2027-01-01T14:04:37.796Z
---
Import bead for jlevy/squares issue 1545 (opened 13:47:05Z on 1 January 2027 by Hakkush-07, Hakan Karakuş): "Sharp piercing density for unit squares (Bašić–Slivková conjecture, Q-027)". Unclaimed. Entered in packing/campaign/result-requests.yaml at triage pending; nothing is registered, retained, built or run here, and every statement below is as the source states it, read and not checked.

Source pin, as the issue asks: Hakkush-07/square-packing at da42491d5415c590f08bab2ddeb1d154b51b87f9. The files it cites are older than that commit: SquarePacking/Piercing/Planar.lean last changed at f87a048 (12 December 2026), and the manuscript papers/on-the-optimal-piercing-density-of-unit-squares at 570d273 (21 December). The commit da42491 changes no file under SquarePacking/Piercing/.

Claims:
1. Density: for U_n the family of all open unit squares, in every orientation, contained in an n x n square, and pi(U_n) the fewest points meeting every member with only interior hits counting, pi(U_n) = (2/sqrt 3) n^2 + O(n); "Allowing boundary hits gives the same leading constant." The issue calls this the Bašić–Slivková conjecture and the first question of Q-027 (Lean density_eq: density 2 = 2/sqrt 3; tendsto_interior: interiorNumber 2 n / n^2 -> 2/sqrt 3).
2. Finite bounds: for every real L >= 1, (2/sqrt 3) max(L - sqrt 2, 0)^2 <= tau(L) <= tau°(L) <= floor(2 L^2 / sqrt 3), tau with boundary hits allowed and tau° with interior hits required (Lean finite_bounds; manuscript theorem "Finite squares").
Also in the same Lean file and manuscript and not in the issue: triangular_of_eq (every periodic minimizer is the unit triangular lattice up to isometry) and product_lower_numeric (a lower bound in dimension d from the planar one).

The issue also asks about the record's structure: "Could we track this result separately from Wegner's conjecture for axis-parallel squares of arbitrary sizes?" and says "G-022 already mentions an earlier version of the piercing result." That is the owner's to decide.

What main holds: Q-027 (open-questions.yaml, open_conjecture) is one entry with two questions, whether pi(U_n) ~ (2/sqrt 3) n^2 and Wegner's tau <= 2 nu - 1 for arbitrary-size axis-parallel squares; its current state says "Karakuş's unregistered Lean commit f87a048 (noted in G-022) reports rho_2 = 2/sqrt(3) (unreviewed here ...)". G-022 (general-theorems.yaml, adjacent): pi(U_n) = n^2 for n <= 7 and pi(U_n) up to (2/sqrt 3) n^2 as an upper estimate, from Bašić and Slivková 2018 (T-087), with the note "Karakuş's f87a048 also reports a Lean proof of rho_2 = 2/sqrt(3) (unregistered)". T-087 is the only register entry that uses piercing, for s(37) and s(61). The watch read of this repository at f87a048 described the piercing material for the owner and imported none of it.

The issue's own statements: "Please credit Hakan Karakuş. I used ChatGPT and Codex in developing the arguments and formalizing them in Lean. Independent review is welcome."

Owed: stage 1 triage, and the owner's decisions: whether a piercing result is registered, and as what; whether Q-027 is split from Wegner's conjecture; how G-022 and Q-027 are revised. The class, the rung and the credit are the owner's.
