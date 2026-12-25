---
type: is
id: is-01maq19seaypke07nhwdgj7gy3
title: "Import Joost de Winter: s(281) > 278171/16384 = 16.978210, s(315) > 73467/4096 = 17.936279 and s(316) > 147411/8192 = 17.994506 by board weights and a C checker, JoostdeWinter/square-packing three_lower_bounds_dec25 at 4a6ea01 (first in acb23a7); 281 and 316 below #1447's exact claims (no issue)"
kind: task
status: in_progress
priority: 2
version: 3
delegate: lane-n-1225b
labels:
  - result-import
dependencies: []
parent_id: is-01manxmttnaxjg8ep9zygxpgd5
child_order_hints:
  - is-01maq3ge31yfw8dgx99t881p54
hold: null
hold_until: null
created_at: 2026-12-25T16:42:14.858Z
updated_at: 2026-12-25T17:20:49.761Z
started_at: 2026-12-25T17:05:41.039Z
---
A result in a watched repository with no issue, found by the post-merge sweep of 25 December 2026 (main f259be8078) and opened by lane-k-1225b under think-sy2r: the runbook's disposition for it is an import bead and then a packet at the head (Intake Sources, watched repositories; stage 0). Nothing on GitHub reports it; nothing is retained, checked or run.

Source: JoostdeWinter/square-packing, folder three_lower_bounds_dec25/, first in acb23a7cd5a03835d2dc6358d0fe85ecf13ebe00 (09:30:02Z on 25 December 2026, "Add lower bounds for 281, 315 and 316 squares", 43 files, 4,463 added lines), with 8b5aeb34e5144a4678904f5874d01e4b6aed2753 (09:30:23Z, one SHA256SUMS line) and 4a6ea0134d7c72ff1d7f2255d597e2cd94510a4b (09:38:04Z, "Name the AI model for the bounds of 281 and 315", README.md and SHA256SUMS); unchanged at the head 4d6eee8452be (13:46:23Z), which adds n295_dec25/ (#1449, think-9g32). The folder at 4a6ea01: 42 files, 53,294,303 bytes, of which three guide.xz files are 33,327,784 (n316), 8,195,988 (s281) and 6,577,804 (s315) bytes. Each commit carries a Co-Authored-By trailer naming Claude Opus 5.6.

Claims, as the folder README states them and not checked: s(281) > 278171/16384 = 16.978210 (main: 1697/100 = 16.97, T-441, gain 0.008210), s(315) > 73467/4096 = 17.936279 (main: 1792741787/100000000 = 17.92741787, T-440, gain 0.008861) and s(316) > 147411/8192 = 17.994506 (main: 719/40 = 17.975, T-457, gain 0.019507), each by a board weight on fine cells and on grid lines of spacing slightly below one, proved by a branch-and-bound C checker in integer arithmetic (side 17 with spacing 1 - 42/32768 at 281, side 18 with 1 - 116/32768 at 315 and 1 - 10/32768 at 316), with the note n316/NOTE.md. Logs: evidence/guided_281_315.txt and guided_316.txt, guided mode on two threads, 170.1 s, 93.4 s and 309.3 s, each ending in PASS. Credit as stated: method and checker after Poojan Vachharajani, asa.jp (#1399) and Hakan Karakuş (#1424); 316 produced with GPT-6.3 Astra, 281 and 315 with Gemini Neon from the 316 package; Claude Opus 5.6 repeated the checks and wrote second_check/; all under Joost de Winter. NOTICE.md: the checkers are changed copies of Karakuş's eight-deletions code at 182e923 (Apache-2.0, text CC BY 4.0), asa.jp's squares-k2-minus-8 checker at c393827 (MIT) and de Winter's s476_proof (MIT).

Against the record: all three counts are open in the corpus with the grid above (17, 18, 18). #1447 (Hakan Karakuş, 09:08:55Z, 21 minutes before acb23a7, triage pending on think-qpaz) claims s(281) = 17 and s(316) = 18; these bounds are below those values, so where #1447 is registered they add nothing at 281 and 316. At 315 = 18² - 9 no other open report states a bound; #1450 (k² - 9) starts at k = 34. The report-order rule is for upper bounds and does not decide lower bounds.

Proposed disposition (for the epic, think-sy2r): import, stages 2 and 3 on a later slice: a packet at 4a6ea01 (or the head) with the guides kept as hosted data under OR-18, three lower-bound entries or one entry scoped to 281, 315 and 316, and a stage 4 replay priced at minutes by the source (about 9.5 minutes of wall on two threads in guided mode), runnable with no compute cap. Draft significance S3, as T-441 and T-457 at these counts were, so no project-opened issue (that is for S4 and above); the owner may score otherwise. Questions for the owner, not decided: whether 281 and 316 are registered while #1447's exact values wait (owner decision 20), and the credit with GPT-6.3 Astra, Gemini Neon and Claude Opus 5.6 disclosed.
