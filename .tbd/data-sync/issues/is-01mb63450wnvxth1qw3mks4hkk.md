---
type: is
id: is-01mb63450wnvxth1qw3mks4hkk
title: "Answer issue 1532 (Keita Yamakawa, s(530) <= 23.5194646774): withdrawn by its reporter and closed, above T-581 at 530; not registered; the final comment is owed"
kind: task
status: open
priority: 2
version: 1
labels:
  - intake
dependencies: []
parent_id: is-01m8thvyv7bhpcbrajgg1n4wbx
created_at: 2026-12-31T13:02:43.740Z
updated_at: 2026-12-31T13:02:43.740Z
---
Issue 1532 (https://github.com/jlevy/squares/issues/1532), opened 12:32:10Z on 31 December 2026 by Yamakawa2236, credit name given as "Keita Yamakawa (山川恵太)": s(530) <= 117597323387/5000000000 = 23.5194646774, a rational packing in Yamakawa2236/square-packing-530 at commit 72aada777d710f82a2f7b3f836929cc84a37e2b1, with two exact checkers of the reporter's own (verify.py, verify_support.py). At 12:42:01Z the reporter commented "I therefore withdraw this registration request." after learning of T-581 (issue 1488), and closed the issue as not planned at that moment. The intake label was added from the jlevy account at 12:55:49Z.

Main already held a smaller side at 530 when the issue was filed: T-581, s(530) <= 23.518345773449 (12-place ceiling), goodpjw2008's Union Register v324 of 28 December, V3/C3, registered and landed 29 December. The claim is above it by at least 0.001118903951, so by the owner's rule of 14 October 2026 (result-import.md, Several Reports at One Count) it is not recorded as a result, and the reporter withdrew it. Entered in packing/campaign/result-requests.yaml by lane-rec1231e (think-xo60) as closed, triage done, not registered and not queued: nothing retained, cloned, built or run, the claim stated and not checked. No import is owed, so this is the answer bead and not an import bead.

Owed (result-import.md, stage 7 and Close an Answered Issue): one final comment on the closed issue, rendered from main with `check_requests --draft 1532` after the pull request that enters it has merged and the deploy is verified, saying that the request was read, that nothing is registered and why (T-581 at 530), and that nothing asked for is queued; then the comment recorded under the entry's `replies` as `final`. GitHub already shows the issue closed, by its author, so no close is owed. Close this bead only after the records pull request that records the final comment has merged (`check_bead_tree --before-close`).
