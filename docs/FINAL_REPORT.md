# StudyHub AZ/EN · Submission report

**15 December 2026 · Fidan Vazirova · ASOIU · ZU-025**  
[Website](https://fidan.pythonanywhere.com/) · [Repository](https://github.com/fidanvazirovaasoiu-byte/StudyHub-AZ-EN) · [Deployed application commit](https://github.com/fidanvazirovaasoiu-byte/StudyHub-AZ-EN/commit/278c45302ffeae7786c7d4d585648bd6273f96d1)

The Django application was deployed and checked on PythonAnywhere Beginner. The professor presentation remains pending. The original Gantt date for T12 is 31 December 2026.

## Production evidence

| Entity | Before PR #2 | After import | After review |
|---|---:|---:|---:|
| Accounts | 2 | 3 | 3 |
| Universities | 6 | 7 | 7 |
| Subjects | 6 | 6 | 6 |
| University and subject pairs | 0 | 36 | 36 |
| Categories | 5 | 5 | 5 |
| Materials | 14 | 34 | 34 |
| Approved materials | 14 | 14 | 28 |
| Pending materials | 0 | 20 | 6 |
| Quizzes | 4 | 8 | 8 |
| Active quizzes | 4 | 4 | 8 |
| Questions | 12 | 28 | 28 |
| Answer options | 48 | 112 | 112 |

The additional account is an inactive demonstration contributor with an unusable password. The three source accounts were excluded. The live database contained zero saved attempts, ratings and votes at the final check. Workflow tests used temporary data and rolled back their changes.

1. PythonAnywhere reported 71.9 MB used of 512 MB before release. A private backup outside the application data directory passed SQLite integrity, foreign key and media checks. There were zero uploaded files. A separate restore matched all rows. Migration, preview, apply and repeat on the copy added no duplicates.
2. PR #2 merged on 15 December. A first transaction rolled back when raw timestamp strings were compared with Django timestamps. Every original row matched the backup. Using matching SQLite type conversion resolved this in the verification script. The successful transaction applied learning.0004_catalogue_import and the reviewed import. Independent raw comparison confirmed preservation. The same domain and hosting plan remained in use.
3. After reload, the live homepage displayed seven institutions. A further verified backup preceded content review. The review matched all 20 original summaries and all 64 options to source. Fourteen summaries gained source and licence links. Four quizzes became active. Six materials stayed pending. All unrelated tables and the media inventory matched the pre-review copy.
4. The live browser showed the bilingual material entries, attribution links and eight quizzes. The production Django client verified that each approved import returned 200 and all six held entries returned 404 to guests. Django system and migration checks passed. SQLite reported integrity OK and zero foreign key violations.
5. A rollback-only production workflow passed registration, profile and dashboard checks, AZ/EN switching, logout and login, staff approval and rejection of a temporary submission, student access restrictions, scoring, result retrieval after another login and owner-only access. The database dump was identical before and after. The 18 automated tests used isolated test databases. A temporary file cleanup issue on network storage was resolved by running with local temporary storage. The submission test now explicitly consumes and closes the response.

## Submission scope

[Source and quiz review](CONTENT_REVIEW.md) · [Architecture and dictionary](DATABASE.md) · [ERD](ERD.svg) · [SQLite DDL](schema.sql) · [Schedule](GANTT.svg) · [Checklist and walkthrough](DEMO_GUIDE.md) · [Speech](SPEECH.md)

The local demonstration includes public learning content only. No hosted database, credentials, private source dump, sessions, private submissions or uploaded files are distributed. The optional Docker workflow remains unverified. Responsive checks used emulated Chromium widths. Some administrative labels remain in English. The quizzes are practice exercises with predictable answer positions. The project does not certify the resources as official university coursework.
