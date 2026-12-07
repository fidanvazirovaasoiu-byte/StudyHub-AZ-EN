# FR-10 quiz authoring candidate

The deployed baseline supports staff quiz creation through Django Admin. This branch adds a student submission form that saves an inactive quiz, records its author, and leaves publication to staff. It adds migration `learning.0003_quiz_creator`.

- Clean database setup, demo seeding, Django checks and migration drift checks passed.
- All 13 automated tests passed. Candidate-specific tests cover authenticated student submission with creator attribution, inactive status and correct-option persistence, plus the anonymous-access redirect.
- An upgrade of a seeded baseline database applied migration 0003 and preserved all three original quizzes with null creator.
- Manual browser review of the candidate and a full staff activation walkthrough remain pending. The creation form contains English labels.
- This branch has not been merged or deployed.
