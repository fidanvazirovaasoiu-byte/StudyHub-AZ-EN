# Instructor demonstration guide

## Before presenting

Open [StudyHub AZ · EN](https://fidan.pythonanywhere.com/). For the live moderation and quiz-authoring steps, arrange staff access before presenting. For an offline classroom fallback, use the local setup below. Prepare a small original PDF and keep a separate browser session available for the staff account.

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
