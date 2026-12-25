---
type: is
id: is-01map704a1yxjqsn9f1xaagr9c
title: "Tool defects from #1444's import: documentation-pass.md names a missing devtools.render_results_headline; check_results reads 'Lean 4' in a headline as a stated value of 4"
kind: bug
status: open
priority: 3
version: 1
labels:
  - result-import
dependencies: []
parent_id: is-01manxmttnaxjg8ep9zygxpgd5
created_at: 2026-12-25T09:02:35.329Z
updated_at: 2026-12-25T09:02:35.329Z
---
Found by lane G of the 2026-12-25 intake pass (think-6r7x) while registering T-530 and T-531:

1. documentation-pass.md, New Result Publication, step 2, names devtools.render_results_headline, which does not exist in packing/devtools/. Name the tool that does that step, or remove the step.
2. devtools.check_results reads the words 'Lean 4' in a result headline as a stated value of 4 and fails the headline. Lane G worded T-530's and T-531's headlines 'a Lean proof' to get past it; the check should not read a proof assistant's version number as a bound.

Neither was fixed in the pass, which was records only.
