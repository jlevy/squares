---
type: is
id: is-01maq4gqx61yryepy7x16aayfm
title: "News tests: derive the homepage lead from the record instead of pinning literal ids (PR #1451 A2)"
kind: task
status: open
priority: 3
version: 2
labels:
  - result-import
dependencies: []
parent_id: is-01manxmttnaxjg8ep9zygxpgd5
created_at: 2026-12-25T17:38:28.390Z
updated_at: 2026-12-25T20:09:59.179Z
---
From review A of PR 1451 (https://github.com/jlevy/squares/pull/1451#pullrequestreview-6509408639), finding A2. packing/tests/test_news_highlights.py (test_homepage_leads_with_the_s12_and_s19_lean_proof_reports, test_homepage_and_archive_link_preferred_names_directly_to_reviewed_profiles) and packing/tests/test_changelog_publication.py (test_news_has_one_card_per_entry_and_home_shows_the_newest_at_its_opening_levels) pin the newest S5 ids and dates by literal value, so every S4/S5 News item that becomes the newest at its level breaks suite-b and suite-d (Wave 5B, 86f16a89dd, and PR 1451's 0d7be7f8dc both had to edit them). Alternative to the runbook line PR 1451 adds: derive the expected lead from news_highlights.highlights(document) and assert its structure (order by date, the opening levels), while still checking each shown card's date, result ids, rungs and contributor profile links. Keep the literal checks that guard real record content (the qualification text of reported proofs) where they still add something.
