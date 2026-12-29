---
type: is
id: is-01mb0kzfs1h6y4gnvtp61sg7da
title: "Fifty plain YAML values in 9 tracked files are cut short by an unquoted ' #' (results, verifiers, evidence, intake records)"
kind: bug
status: open
priority: 2
version: 2
labels: []
dependencies: []
parent_id: is-01manxmttnaxjg8ep9zygxpgd5
created_at: 2026-12-29T10:01:50.113Z
updated_at: 2026-12-29T10:19:23.501Z
---
Found by review B of PR 1497 (29 December 2026) and widened by its review C (finding C1), verified on main at dcbc2b22db. In YAML a ' #' outside quotes starts a comment, so a plain scalar whose text goes on with ' #' and a number loses its tail without any error. Review C scanned all 2,079 tracked YAML files on main and found 50 such values in 9 files:

- packing/frontier/results.yaml, 6: significance.by of T-244 ('think-9vai triage (draft), adopted by the', losing '#804 import (c-import-804-1025)'), T-530 and T-531 ('lane-g-1225 registration for', losing '#1444 (draft, think-6r7x), ...'), T-584 and T-585 ('lane-aq-1229 registration for', losing '#1494 (V0/C0 under owner decision A3), ...'), and T-081's evidence reviewer at line 8281 (losing '#316, separately prompted');
- packing/frontier/verifiers.yaml, 25 (for example line 2461, losing '#557 intake, ...');
- packing/frontier/evidence.yaml, 2 (lines 68633 and 82294);
- packing/campaign/issue-intake/, 15: upper-bounds-843-846-20261031/comments.yaml 11, upper-bounds-893-895-20261104/comments.yaml 2, upper-bounds-20261014/comments.yaml 1, upper-bounds-996-997-20261115/sources.yaml 1;
- packing/devtools/integrity-ceremony.yaml:525 and packing/resources/web/bengreff-s95-certificate-2026-10-15/register-plan.yaml:74, 1 each.

Fix: quote the 50 values so they parse whole (re-render what reads them), and add a repository-wide check over tracked YAML that refuses a plain scalar followed on its line by ' #' and a non-space (a lint over the raw text, since the parsed value has already lost it), run in the fast tier. Check which renderers and pages read the affected fields, and measure release impact for any paper input. T-586 and T-587 on lane-ar-1229 are plain scalars too; they are unaffected only because their text holds no '#'.
