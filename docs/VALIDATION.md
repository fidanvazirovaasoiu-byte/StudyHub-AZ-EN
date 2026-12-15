# Integration evidence · 15 December 2026

Base [874e7bf](https://github.com/fidanvazirovaasoiu-byte/StudyHub-AZ-EN/commit/874e7bfe2309bce1f1f0ac44fd01a42be32b248c). Python 3.12, Django 5.2.20, SQLite 3.55.0. All changes and writes tested locally. The existing live homepage loaded and displayed four quizzes. No production migration, deployment or post-release reload test has taken place.

## Counts

The populated database was a copy made after running the original seed_demo on main at migration 0003. It is not a snapshot of the hosted accounts. Both trials migrated to 0004. Dry runs rolled back and both second applications added zero rows.

| Entity | Supplied | Fresh after | Local baseline | Copy after | Net on copy |
|---|---:|---:|---:|---:|---:|
| Users | 3 | 1 | 1 | 2 | +1 inactive contributor |
| Universities | 6 | 6 | 6 | 7 | +1 |
| Global subjects | 6 distinct | 6 | 6 | 6 | 0 |
| Offerings | 36 | 36 | 0 | 36 | +36 |
| Categories | 0 | 1 | 5 | 5 | 0 |
| Materials | 20 | 20 | 14 | 34 | +20 |
| Quizzes | 4 | 4 | 4 | 8 | +4 |
| Questions | 16 | 16 | 12 | 28 | +16 |
| Options | 64 | 64 | 48 | 112 | +64 |

## Results

- SQLite iterdump matched every line inside the supplied SQL fence. No rating or vote rows. All 20 titles, summaries, URLs and licence strings matched the imported rows. Four source flags were 1 and sixteen were 0. External sources and licensing rights have not been independently verified.
- Compared all four bilingual titles and all question/option pairs, order and correctness to source. SQLite integrity_check returned ok and foreign_key_check returned no rows on fresh, populated and UI databases.
- Original suite 13/13. With STUDYHUB_SOURCE supplied, 18/18 passed, including rollback, refusal of unknown input, account conflict, rerun, preserved feedback/attempts and combined filters. Four attachment-dependent tests skip without the file. Django check reported zero issues and makemigrations --check --dry-run found no changes.
- Django HTTP tests covered registration, login/logout, profile updates, language switch, Markdown sanitization, file size/type/structure rejection, pending download permissions, staff moderation, rating/vote uniqueness, student quiz creation, admin activation, scoring and owner-only results.
- Local Chromium used a separate UI copy and synthetic staff session. Approved Algorithms: design techniques, activated Algorithms basics through the admin edit form, submitted four answers and reloaded a saved 4/4 result. Other workflows above used the Django test client.
- Checked document width at 320, 375, 390 and 1440 pixels for home, material list/detail/upload, quiz list/detail/create, profile and dashboard. Fixed overflowing attribution and file input. All 36 final page/width checks fit. This does not establish physical-device or cross-browser coverage.
- Rehearsed the backup helper with baseline SQLite and one synthetic media file. Copied the backup into a restore folder, backed that up again and compared identical verification manifests.

## Local Django Admin before review

Only generated demo accounts appear. Dates shown are local test timestamps. These are not production screenshots.

[University and subject pairs](evidence/offering.png) · [Material moderation](evidence/material.png) · [Quiz activation status](evidence/quiz.png)

![Offerings with Azerbaijani names](evidence/offering.png)
![Pending demo materials](evidence/material.png)
![Inactive bilingual quizzes](evidence/quiz.png)

## Hosted snapshot rehearsal

Two private downloads of the hosted SQLite file were byte-identical. Media directories contained zero files and the database referenced no missing uploads. A private SQLite backup matched the source logical dump. On a separate restore, migration 0004 succeeded. Dry run, apply and repeat matched the local baseline table above except that the restored copy began with two accounts and ended with three. Every original row retained all original column values. The hosted snapshot had no attempts, ratings or votes, so preservation of nonempty examples was tested with synthetic records. Integrity returned ok, foreign key checks were empty, guest catalogue pages returned 200 and a pending imported item returned 404. Refresh and verify the private backup at cutover because writes were not suspended for the rehearsal.
