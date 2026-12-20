---
type: is
id: is-01m9z7v9r4dysxdqdr4p8xftg5
title: "Import Gold14526: s(38) > 6.580002039 by near-axis refinement and shrinking, and a restricted Göbel staircase result, squares38-verification.zip (#1286)"
kind: task
status: closed
priority: 2
version: 2
labels:
  - result-import
  - intake
dependencies: []
parent_id: is-01m8thvyv7bhpcbrajgg1n4wbx
review: null
created_at: 2026-12-16T10:54:53.700Z
updated_at: 2026-12-20T21:18:12.746Z
closed_at: 2026-12-20T21:18:12.746Z
close_reason: "Completed in Wave 2C (PR #1346, 51ab45e72a): registered as T-449 (V3/C3), deployed live, issue #1286 closed."
resolution: null
duplicate_of: null
---
Issue 1286 (account Gold14526, opened 2026-12-16T09:57:42Z, no comments at triage): "s(38) > 6.580002039 by near-axis refinement and shrinking, with a restricted Göbel staircase theorem: registration request". Entered in result-requests.yaml at triage by lane rec1216 (pull request 1288). Nothing was downloaded, unpacked, checked or run.

Claims, as the issue states them: (1) the strict lower bound s(38) > 6.580002039 for freely rotated unit squares, from a whole-board check at side 6.58000202 (84 root bins in tan(theta/2), 14 nodes added to the angular tree near zero, 664 orbit rows, 5,288 rectangles, total mass 37.999999999) and a shrinking argument (a tightened half-plane cap in upstream/coverage.cpp, scaling by r = 1 - 4/2^30) that adds 0.000000019; the issue gives the gain over T-403 at 6.5800012 as 0.000000839. (2) A restricted result for 6 <= L < 6 + 1/sqrt 2: fixing the ten rim cells of the two corner staircases permits at most 36 squares, and fixing nine with the inward edge-neighbours of the freed rim cell permits at most 37. Göbel's upper bound is unchanged; the unrestricted optimum is stated open.

Files, as the issue names them: squares38-verification.zip (https://github.com/user-attachments/files/36427801/squares38-verification.zip), stated SHA-256 10a643d340a165fa1610b7c7c9688bcf1367c6e7d1beb04ac54efe23a46cec74, not measured; a Chinese note squares38(1).pdf (https://github.com/user-attachments/files/36427802/squares38.1.pdf), which by the issue derives 6.58000000025 from T-392 by a two-core argument and predates T-403; and an external input, SquarePacking-LowerBounds.zip of JoostdeWinter/square-packing at 284c9ff0e939c6b0ef180048f1b8eb0e6d02d604 (the source of issue 1246's import). The issue states no licence for the archive.

Stated lineage and credit: credit name Gold14526; the field from Joost de Winter's issues 1225 and 1246 after Hiroaki Hosono; the integer coverage kernels build on work by Hakan Karakuş and Joost de Winter; the endpoint packing is Göbel's. Stated AI assistance: OpenAI ChatGPT/Codex checked the note, reconstructed its two missing scripts, developed the refinement and scaling argument and prepared the package. Stated limits: no outside review, no formalization; the extension runs share the field, driver, angular tree and related C++ source.

Open, for the project owner, not decided here: credit (the account, the unnamed author of the Chinese note if different, the upstream authors); the evidence class given the shared kernels and a modified upstream source file; whether the restricted staircase result is recorded and as what kind; licence and retention of the archive and of the PDF; whether the weaker 6.58000000025 of the note is recorded at all. Not looked up: T-403 and T-392 as the register holds them. No case label exists for 38. The stage 4 blind review is think-8ew7's.
