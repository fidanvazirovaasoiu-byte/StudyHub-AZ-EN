# StudyHub AZ · EN verification report

**Current status** · [15 December production results](FINAL_REPORT.md). The following dated observations describe earlier releases and retain their original counts.

## Historical record

Verified on 6 December 2026 with Python 3.12.16, Django 5.2.20, Markdown 3.11.4, Bleach 6.4.0 and headless Chromium.

| Check | Observed result |
| --- | --- |
| Supplied project and database | Source and documents inspected. The supplied database contained one demo contributor, 12 materials, 3 quizzes and no quiz attempts. Its migrations were already current. |
| Fresh SQLite setup | All migrations applied. Seeding twice retained 6 universities, 6 subjects, 12 materials and 3 quizzes. |
| Django checks | Standard system check passed. No missing migrations. |
| Django test suite | 11 passed. Added regression coverage for missing attachments and invalid quiz option identifiers. |
| Static files | 129 files collected, including the site assets and Django Admin assets. |
| Production bootstrap | Ran locally in a new virtualenv. Generated WSGI loaded the homepage and admin login under production settings. Host restrictions, CSRF enforcement and HSTS header verified. |
| Deployment checklist | Edge redirection is configured through the host, so Django flags `security.W008` because HTTPS enforcement is handled by PythonAnywhere. The checker also flags `security.W005` and `security.W021` for the decision to use host-only HSTS without preload. |
| Docker | Configuration inspected. Docker was unavailable for execution. |
| Public HTTPS deployment | Live at [fidan.pythonanywhere.com](https://fidan.pythonanywhere.com/). Verified force-HTTPS, HSTS, static assets and persistent database and media after a provider reload. |

## Chromium walkthrough

- Loaded the home, About, materials, quizzes and account pages. Verified the stylesheet, script, mobile navigation and anonymous dashboard redirect.
- Switched between Azerbaijani and English, preserving the filtered URL. Tested search and all four material filters. Verified rendered Markdown and sample-paper labeling.
- Registered a student, updated the profile, uploaded an attachment and verified permission checks on pending content. Approved the submission in Django Admin and confirmed that a signed-out visitor could find it and download the exact bytes.
- Submitted a rating and a useful vote. Completed a quiz, found the result on the dashboard, verified another account could not open it, and tested logout and login.

Browser flows used isolated test data. The source package recreates the original demo materials with the seed command and excludes SQLite and test uploads. Some labels, seeded academic content and Django Admin remain in their original language. Registration collects email but does not verify it. File validation checks format and size, without malware scanning. The free host is intended here for a small supervised class demonstration.

## Live deployment verification

PythonAnywhere runs the project with Python 3.12, Django 5.2.20 and its managed WSGI server. The SQLite database and private upload directory are on the provider's persistent filesystem. The public browser loaded the homepage in English and Azerbaijani. Independent HTTPS requests verified the HTTP redirect, HSTS, site and admin static assets, catalogues and admin sign-in page.

A temporary student registered, uploaded a test attachment and completed a quiz. Anonymous requests received 404 for the pending material and its file. After moderation and a provider reload, the approved material reappeared in public search, its saved attachment matched the original bytes, and the quiz attempt was still in SQLite. The temporary account and test data were removed after the check.

The first renewal date shown by PythonAnywhere is 6 January 2027. The owner can extend it from the Web dashboard. A personal Django staff account still needs to be set up for the owner to access moderation and quiz authoring.

## Git repository verification

A clean virtual environment installed the declared requirements. Fresh SQLite migrations, demo seeding and system checks passed on the stable branch. The schema matched its migrations and all 11 automated tests passed. The separate FR-10 branch records its own verification. Docker was unavailable for execution.

## 7 December 2026 release verification

Django checks, schema drift checks, fresh migrations, and all 13 automated tests passed. Running the seed command twice retained 6 universities, 6 subjects, 14 demonstration materials and 4 quizzes. The updated catalogue adds an English original data-literacy practice paper, an Azerbaijani worked note and an Azerbaijani quiz.

Chromium passed the public catalogue, four filters and search, language switching, Markdown, mobile navigation and desktop workflows. It also passed registration, profile editing, login/logout, upload review and permissions, downloads, ratings and voting, quiz submission validation, staff moderation, quiz scoring and private history. This run used an isolated database.

The verified release was merged in PR #1 and applied on PythonAnywhere. The host applied migration 0003 and served the updated catalogue after reload. Before deployment, the SQLite backup passed its integrity check and the uploaded files were copied into a restricted-access backup. The live database passed its integrity check. Comparing 21 tables to the backup showed that the existing records were preserved, with one session row updated during language switching. Uploaded files matched the backup. Deployment file checksums matched the staged release.

## Docker configuration review — 7 December 2026

The Dockerfile, startup script and Compose file were reviewed. The Compose demo port is bound to loopback, and the build context excludes environment variants, local environments, SQLite sidecar files and archives. The Compose YAML parsed successfully and the startup script passed shell syntax checking. Docker CLI and a Docker daemon socket were unavailable. Image build, container startup, container migrations and container tests were therefore unverified.

## Production administrator verification — 7 December 2026

Verified successful browser sign-in to Django Admin and confirmed the live Materials page exposes approval and rejection actions. On the deployed Django application, a rollback-only integration check verified that a pending test material was hidden from guests, became visible after approval, and became hidden again after rejection. The transaction was rolled back and the temporary record was absent afterward.
