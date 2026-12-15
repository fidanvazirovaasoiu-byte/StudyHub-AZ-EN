# FR-10 quiz authoring

**Current status** · [15 December production results](FINAL_REPORT.md). The following dated observations describe earlier releases and retain their original counts.

## Historical record

Student submissions are inactive until a staff member activates them in Django Admin. The creator is recorded, and the quiz, questions, and answer options are saved in one transaction. Existing quizzes retain a nullable creator.

On 7 December 2026, Django checks, migrations, demo seeding, schema drift checks, and all 13 tests passed. The seeded baseline upgrade preserved all three pre-existing quiz rows. Chromium verified required question validation, unused blank forms, four answer options, private pending quizzes, staff-only moderation, public access after activation, and correct scoring and explanations. The initial walkthrough exposed a browser-selected default on blank extra forms. A blank choice fixed it, and the complete walkthrough passed on rerun.
