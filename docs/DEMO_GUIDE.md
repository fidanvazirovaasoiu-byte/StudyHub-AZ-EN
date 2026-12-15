# Instructor demonstration guide

[Speech](SPEECH.md) · [Original schedule redrawn](GANTT.svg) · [Review evidence](FINAL_REPORT.md)

## Before presenting

Open [StudyHub AZ · EN](https://fidan.pythonanywhere.com/). For the moderation and authoring steps, use a local classroom administrator in a separate browser session. For an offline classroom fallback, use the local setup below. Prepare a small original PDF and keep a separate browser session available for the staff account.

## Start the application locally

From the project folder:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python demo_local.py
python manage.py createsuperuser
python manage.py runserver
```

Open `http://127.0.0.1:8000/`. Use a clean folder. The classroom loader refuses to replace an existing database.

## Suggested walkthrough

1. Open the homepage and switch between English and Azerbaijani. The switch preserves the current route and translates navigation and major interface copy.
2. Open **Study materials**, search for “Big-O”, and inspect a material detail page. Demonstrate the original-language label, Markdown headings/lists, and the illustrative-content disclosure.
3. Filter **Past exams & practice papers**. Open **Algorithms practice paper — sample** or **Riyaziyyat məşq imtahanı — nümunə** and point out that each is explicitly a sample, not an official university paper.
4. Create a student account. The app logs the student in and opens the dashboard.
5. Submit a Markdown note or small PDF/DOCX/PPTX. It becomes pending and is visible to its author, but not to public search. Invalid extensions, signatures, structures, and files over 10 MiB are rejected.
6. In `/admin/`, review the submission and choose **Approve selected materials**. It then appears in public search.
7. In a signed-out tab, find the approved item and download the original file. As the student, rate the approved note and mark it useful. Repeated feedback remains unique per account/material.
8. Open **Quizzes**, submit answers, and show the saved score, explanations, and owner-only attempt page. Return to the dashboard to show the saved history.
9. As a student, use **Quizzes → Create quiz** to submit a question with four answer options. Show that the submission is absent from the catalogue until staff review. In the staff session, check the author and question, activate the quiz, and return to the student session to take it and show the score.

## Demo-data provenance

The classroom loader creates seven universities, 36 links, 28 approved materials and eight quizzes. The separate original seed_demo command creates six universities, six subject areas, five material categories, fourteen materials including three original sample practice papers, and four quizzes. No official university paper is bundled.

## Database demonstration

Use an isolated rehearsal site for new writes. In Profile, select ASOIU. Filter by ASOIU, Computer Science, Concept summary and English. Open Algorithms: design techniques and read its source note. In Admin → Offerings, point to the same university and subject. Compare AMU and AzUAC by full name. Show the four options in a question and reload the saved attempt from the dashboard. Use a second student session to demonstrate that the attempt URL returns 404 and Admin is restricted. Keep real accounts and individual results off the projector.

**Short explanation for the instructor**

“StudyHub is a bilingual Django 5.2 application. Its views use the ORM to read and write related SQLite tables. One subject can be taught at several universities. An offering records that link even before anyone uploads notes. Students submit content and staff decide what becomes public. Django sessions identify the user, CSRF protection guards forms and the results view checks ownership. The database keeps each attempt and prevents duplicate votes. These checks turn our requirements into behaviours we can demonstrate and retest.”

## Completion checklist · 15 December 2026

Dates follow the supplied chart’s Start and Finish columns. Evidence dates do not establish original completion dates. See [release record](../deployment/RELEASE_VERIFICATION.md), [earlier tests](TESTING_REPORT.md), [FR-10](FR10_VERIFICATION.md) and [current tests](VALIDATION.md).

| Task | Planned start | Planned finish | Actual completion | Verification evidence | Remaining work |
|---|---|---|---|---|---|
| T1 Project planning | 20 Oct | 22 Oct | Unknown | Original Gantt reviewed 15 Dec | Confirm original finish |
| T2 Requirements collection | 23 Oct | 29 Oct | Unknown | 7 Dec guide references v2 report | Check original collection record |
| T3 Requirements analysis | 30 Oct | 05 Nov | Unknown | 7 Dec guide references functional and quality requirements | Confirm analysis sign-off |
| T4 System design | 06 Nov | 16 Nov | Unknown | v2 referenced on 7 Dec, ORM and ERD reviewed 15 Dec | Confirm original approval date |
| T5 UI prototype | 06 Nov | 19 Nov | Unknown | Earlier browser checks by 6 Dec, four widths 15 Dec | Confirm prototype date |
| T6 Core development | 17 Nov | 30 Nov | Exact date unknown | Deployed by 6 Dec, baseline tests 15 Dec | Preserve baseline during release |
| T7 Study materials | 01 Dec | 14 Dec | 7 Dec baseline | 15 Dec · 14 new approvals, 28 public | Six held for precise references |
| T8 Learning features | 20 Nov | 26 Nov | 7 Dec baseline | 15 Dec · 8 active quizzes, scoring and privacy passed | None for submitted scope |
| T9 Integration and testing | 15 Dec | 21 Dec | 15 Dec | Production restore, migration, import and integrity checks | Complete for this release |
| T10 Fixes and retesting | 22 Dec | 24 Dec | Release fixes 15 Dec | Mobile layout and file test cleanup verified | Scheduled regression window still ahead |
| T11 Documentation | 20 Nov | 10 Dec | 7 Dec baseline | 15 Dec · final report, ERD, DDL and speech | Record presentation outcome later |
| T12 Final demonstration | 31 Dec | 31 Dec | Pending | Walkthrough prepared 15 Dec | Present to the professor |
