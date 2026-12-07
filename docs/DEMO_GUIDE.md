# Instructor demonstration guide

## Before presenting

Open [StudyHub AZ · EN](https://fidan.pythonanywhere.com/). For the live moderation and quiz-authoring steps, sign in with the verified administrator account in a separate browser session. For an offline classroom fallback, use the local setup below. Prepare a small original PDF and keep a separate browser session available for the staff account.

## Start the application locally

From the project folder:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo
python manage.py createsuperuser
python manage.py runserver
```

Open `http://127.0.0.1:8000/`. Run `python manage.py seed_demo` again safely if the sample database needs to be restored.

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

The seed command creates six universities, six subject areas, five material categories, fourteen materials including three original sample practice papers, and four quizzes. No official university paper is bundled.

## Completion checklist — 7 December 2026

Planned dates are transcribed from the original October–December 2026 Gantt chart. Evidence dates show when a result was verified or documented. An unknown actual finish is left open.

| Task | Planned dates (2026) | Actual finish or dated evidence | Status and evidence |
| --- | --- | --- | --- |
| T1 Project planning | 20–22 Oct | Exact finish unknown | Original Gantt baseline exists. |
| T2 Requirements collection | 23–29 Oct | Exact finish unknown | The approved v2.0 report records the requirements. |
| T3 Requirements analysis | 30 Oct–5 Nov | Exact finish unknown | The approved report records functional and non-functional requirements. |
| T4 System design | 6–16 Nov | Exact finish and approval date unknown | Approved System Design Report v2.0 is preserved. v3.0 supplements it. |
| T5 UI prototype | 6–19 Nov | Verified by 6 Dec | The original prototype finish date is unknown. The implemented desktop and mobile interface passed browser checks. |
| T6 Core development | 17–30 Nov | Deployed by 6 Dec | The original Django baseline was deployed and verified. |
| T7 Study materials | 1–14 Dec | 7 Dec | Deployed catalogue verified with 14 original demo materials, three labelled practice papers and four quizzes across AZ and EN. |
| T8 Learning features | 20–26 Nov | 7 Dec | [FR-10](https://github.com/fidanvazirovaasoiu-byte/StudyHub-AZ-EN/pull/1) merged and deployed. Student submission, staff activation and scoring passed in an isolated browser. |
| T9 Integration and testing | 15–21 Dec | 7 Dec | Chromium covered registration, profiles, language switching, materials, access controls, moderation, ratings and quizzes. |
| T10 Fixes and retesting | 22–24 Dec | 7 Dec | Verified quiz-form fix and 13 passing tests. Docker runtime verification remains open because the runtime was unavailable. |
| T11 Documentation | 20 Nov–10 Dec | 7 Dec | README, guides, testing report and this checklist updated. |
| T12 Final demonstration | 31 Dec | Guide finalized 7 Dec | Ready for demonstration. Administrator sign-in and material moderation were verified on 7 Dec. The presentation to the professor is pending. |
