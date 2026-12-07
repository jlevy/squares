# Filing checklist for the claim on s(27)

Written on 2 December 2026. Steps marked "owner" can only be done by the owner. Status of 3 December 2026: the owner
(wlo2) took the decisions of steps 1 and 2 (credit wlo2; MIT for code, Lean sources, certificates and data and CC BY 4.0
for documents; the stored certificates published in this repository), and this folder was published as `wlo2/s27-exact-proof`
with the tag `claim-2026-12-03`, from which the registration issue was filed.

## What establishes precedence at the tracker

The tracker's import runbook (`packing/campaign/result-import.md`) says the order of reports is the time each claim
reached the tracker's repository: the issue, comment or pull request that made it. The time stamp of the issue fixes the
date of the claim. Later evidence about a registered claim is an update of that claim, so a later run can be posted as
a comment with a new pinned commit.

## Conditions before filing

1. The run of `sqproj` on the 92 projection certificates is complete and recorded (`s27_lean_projections.receipt`,
   `s27_lean_projections.jsonl`), with every case accepted and the supports equal to `projA27`. If a case is rejected, do
   not file: that is a finding (a wrong certificate, a wrong leaf test or a bug in the checker) to understand first.
2. Every marker in the pre-flight check below is resolved.
3. The folder passes the checks below, and the working tree is clean after the commit.

Status of 2 December 2026: the `sqproj` run is complete (started 15:52, paused 15:56 to 16:31 for the second
implementation, ended 22:20: 92 of 92 accepted); every computation and every document in this repository is complete as far as this
checklist goes, except the owner's decisions.

## Pre-flight (before the first commit)

```sh
grep -rn "\[OWNER\|\[UPDATE" --include="*.md" --include="*.yaml" --include="LICENSE" . --exclude=FILING_CHECKLIST.md   # must print nothing
grep -rIln -E "/Us[e]rs/|/private/t[m]p|claude-50[1]|protonmai[l]|gmai[l]|YOUR_USER_NAME" . ; echo "private strings: done"   # must list nothing; put your own user name and addresses in place of YOUR_USER_NAME
python3 -B data/recount.py                                                                                          # must end with OK
python3 -B s27_cover_check.py                                                                                       # exact cover of the marks
```

## After the sqproj run (done on 2 December 2026; repeat only if the run is repeated, for example on another machine)

* `README.md`, `REVIEW_GUIDE.md`, `claims.yaml`, `docs/ISSUE_FINAL.md`, `docs/PREMISES.md`, `docs/PROJECTION_SPEC.md`,
  `docs/REPLAY.md`: the counts (92 of 92, cuts, `G` leaves, CPU-hours, wall time) from `s27_lean_projections.receipt`.
* `SUBMISSION_DRAFT.md` (table row of `sqproj`, "Not done", item 3 of section 3), `S27_LEAN_PROJECTION_PLAN.md` (status line, "Tests
  so far"), `lean_checker/README.md`, `lean27/README.md`, `lean27/PROJ_PLAN.md`: same.
* `S27_PROOF_STATUS.md`: a dated entry with the result and what remains.
* If the run found that no certificate contains the leaf `P` (all 92 accepted by `sqproj`, which refuses it), say so in
  `docs/PROJECTION_SPEC.md`, section 6.

## Steps

1. Owner: decide the credit name, the licence (the precedent uses MIT; `LICENSE` holds the MIT text with the holder left
   open, `THIRD_PARTY_NOTICES.md` reproduces the upstream notice that the derived Lean files require) and the
   AI-assistance statement (`docs/AI_ASSISTANCE.md` holds the facts and a place for the owner's words). Put them in
   `README.md`, `LICENSE`, `docs/AI_ASSISTANCE.md`, `docs/ISSUE_FINAL.md`.
2. Owner: decide whether to publish the certificates that this repository stores (about 74 MB: `s27_shared_exclusions.zip`
   30 MB and the six attained certificates 44 MB) or to move them to a data release. The tracker keeps certificates of more
   than a few megabytes out of its own commits and decides that itself. Moving them needs the scripts to read them from the
   release (`s27_verify_all.py`, `s27_class_table.py` and the drivers read the archive and the attained files from this
   folder). The 48 archived exclusion certificates and the six attained certificates have no recipes: they cannot be
   regenerated, only read from the files.
3. Owner: create an empty public repository on GitHub with no README, licence or `.gitignore`, so that the first push is the
   history as it stands.
4. Run the pre-flight checks above. Then, in this folder:

   ```sh
   git init -b main
   git add -A
   git status --short | head -50     # look at what will be committed
   git commit -m "s(27) = 5 + sqrt(2)/2: lower bound, certificates' recipes, checkers and Lean proofs"
   git tag claim-2026-12-XX          # the date of the commit
   git remote add origin https://github.com/OWNER/REPOSITORY.git
   git push -u origin main --tags
   git rev-parse HEAD                # the full 40-character commit id for the issue
   ```

5. Put the repository address, the commit id and the tag into `docs/ISSUE_FINAL.md` (section **Certificate**).
6. Owner: open the issue from `https://github.com/jlevy/squares/issues/new?template=result-registration.md` and paste the
   title and the body from `docs/ISSUE_FINAL.md`. The time stamp of this issue is the date of the claim.
7. Afterwards: any later change (a rerun, a review) is a new commit, a new tag and a comment on the issue with the new commit id.

## What the tracker will do with it

According to the runbook, the maintainers pin the source at the commit, list every claim, price the validation, retain the
source in a packet (credit read from the repository's own files, so `README.md` and `docs/AI_ASSISTANCE.md` are what they
will read), register each claim as reported, replay the certificate with the source's own checker after reading it, run
their own mathematical review with code of their own, and answer on the issue. They require mutated certificates refused
by every checker that accepted the original, held in a script (`s27_negative_control.py`, `s27_positive_control.py`,
`s27_lean_projections.py --control`), and a record of what each checker's author read (`docs/INDEPENDENCE.md`).

## Not needed for filing

A witness file for the packing: the tracker already verifies Göbel's packing exactly. A paper: the runbook asks for one
for a result of this significance, but after registration.
