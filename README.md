# StudyHub AZ · EN — Bilingual Study Material & Exam Prep Platform

**Deployed and verified on 15 December 2026.** [Final report](docs/FINAL_REPORT.md) · [Presentation](docs/SPEECH.md) · [Gantt](docs/GANTT.svg) · [ERD](docs/ERD.svg)

The public catalogue contains 28 materials and eight active quizzes. Six submissions remain private pending source review. The live application runs the merged PR #2 code. Later submission changes concern documentation, classroom data and tests.

A Django-based, server-rendered learning community for university students in Azerbaijan. It supports Azerbaijani and English interface preferences, reviewed study material, useful votes, ratings, practice quizzes and saved results. Demonstration content is explicitly labelled and is not represented as an official university document or exam paper.

## Problem statement

ASOIU and other Azerbaijani university students need a central place to discover study resources, share notes, and practise for exams across Azerbaijani and English.

## Objectives

- Make study materials discoverable by university, subject, category and language.
- Support moderated peer contributions and community feedback.
- Give learners a way to practise and review quiz results in their own account.

## Technology stack

Python 3.12, Django 5.2, SQLite, Django templates, HTML, CSS, JavaScript, Python-Markdown and Bleach. PythonAnywhere serves the application over HTTPS through WSGI.

**Live website** [StudyHub AZ · EN](https://fidan.pythonanywhere.com/)

## Features actually implemented

- Guest homepage, public approved-material catalogue, search, four filters (university, subject, category, language), material detail, About page and quiz catalogue.
- Django-authenticated registration, login/logout, student dashboard and profile editing (name, email, university, interface preference, short bio). The interface catalog translates navigation and many form labels, actions and messages. Some text and Django Admin remain in English.
- Student file/text submissions (PDF, DOCX, PPTX structure/signature checks, 10 MB cap) held pending administrator review; authors can view/download their own pending submission. Downloads are served through an authorization-checked Django endpoint rather than an exposed media URL.
- One rating (1–5) and one useful vote per user/material, enforced in code and database constraints.
- Multiple-choice quiz submission, server-calculated scores, persisted answers, correct answers and explanations; results are private to the attempt owner.
- Django Admin management and bulk approve/reject actions for study materials; model filters/search and quiz question/option editing.
- Responsive custom HTML/CSS interface and an AZ/EN session-based switch. Study-material language remains separate from interface language. Material notes support restricted Markdown rendered through Python-Markdown and sanitized with Bleach.
- Idempotent demonstration-data command: 6 universities, 6 subjects, 5 categories including Past exams & practice papers, bilingual study materials, three original sample papers, and 4 quizzes with 3 questions each.

## Requirements and local setup

The project was verified on Python 3.12 with Django 5.2.20. SQLite is configured by default. From this directory:

```bash
python -m venv .venv
source .venv/bin/activate            # Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
cp .env.example .env                 # optional: export values in your shell or use your preferred env loader
python demo_local.py
python manage.py createsuperuser
python manage.py runserver
```

Open <http://127.0.0.1:8000/>. Django does not automatically load `.env`; export its values before launching, or configure your hosting platform's environment variables directly. Example:

```bash
export DJANGO_SECRET_KEY='replace-with-a-long-random-secret'
export DJANGO_DEBUG=1
export DJANGO_ALLOWED_HOSTS='localhost,127.0.0.1'
export DJANGO_CSRF_TRUSTED_ORIGINS='https://your-preview-host.example'
```

### Demo sign-in

The classroom setup requires a clean folder without db.sqlite3 or settings overrides. It applies migrations and loads demo/catalogue.json with one inactive classroom_demo owner. No credentials are included. For the smaller original dataset, run migrate and seed_demo in a separate empty project instead. Create a student through **Create account**. A demo contributor named `demo_contributor` owns illustrative seeded materials; it has no usable password on newly seeded databases. Create a superuser to demonstrate moderation at `/admin/`.

## Tests and checks

```bash
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py test
```

Four attachment-dependent integration tests require STUDYHUB_SOURCE pointing to the original private SQLite file. They skip in the public ZIP. Tests cover public pages/search, registration/login/logout/dashboard and profile updates, PDF/Office upload validation and size limits, pending review and download access, admin moderation, rating/vote uniqueness, quiz scoring persistence, private results, bilingual switching, sanitized Markdown rendering, and sample-paper provenance. Tests run against Django's isolated test database.

## Data model

- `Offering` records each distinct university and subject pair. Quizzes can also identify a university.
- `University` has many `Profile` and `Material` rows.
- Django `User` has a one-to-one `Profile` and owns submitted `Material`, `MaterialRating`, `MaterialVote` and `QuizAttempt` rows.
- `Subject` and `Category` each classify many materials; a subject may also classify quizzes.
- `Material` references university, subject, category and author; it holds workflow status, original-language selection, optional text and optional file.
- `MaterialRating` and `MaterialVote` each reference user + material and have a unique database constraint on that pair.
- `Quiz` has ordered `Question` rows; each question has ordered `AnswerOption` rows. `QuizAttempt` stores a user's score snapshot; `QuizAnswer` records a selected option and correctness per question, unique per attempt/question.

## Architecture and security

`config` holds project settings, root routes and WSGI/ASGI entry points. `learning` contains domain models, forms, controllers/views, admin configuration, context translations, tests and the demo seed command. Django templates live under `templates/`; static CSS/JS are in `static/`. Django ORM, auth, CSRF middleware and password validators are enabled. Public discovery excludes pending/rejected materials. Material mutations and quiz attempts require login; result pages are owner-only. Production credentials should never be committed.

The primary interface text is bilingual in `learning/translations.py` and supplied through `learning/context_processors.py`; it is switched via a CSRF-protected form, not full Django gettext catalogs. Markdown output is sanitized before display. Paper provenance is explicit through `paper_type` and `source_note`; seeded papers are original samples, not official university papers. User-provided academic content is not auto-translated.

## Docker

`Dockerfile` and `docker-compose.yml` are provided. Build and run with `docker compose up --build`; the entrypoint runs migrations and seeds illustrative content, and creates the admin user only when `DJANGO_SUPERUSER_USERNAME` and `DJANGO_SUPERUSER_PASSWORD` are supplied. Set unique secrets outside source control. The SQLite database and uploads are persisted in named volumes.

Docker was not installed in the development environment, so the Docker image and Compose workflow were inspected but **not executed**; see [Testing Report](docs/TESTING_REPORT.md).

## Deployment preparation and limitations

See [PythonAnywhere deployment](docs/DEPLOYMENT_GUIDE.md) for the free hosting configuration and [Testing report](docs/TESTING_REPORT.md) for verified results and release status. The hosted configuration uses the provider's WSGI and static-file services, persistent SQLite and private disk storage for uploads. Browser downloads go through Django permissions.

The project is sized for a classroom demonstration. Students submit quizzes for review. Staff create quizzes and publish reviewed submissions through Django Admin. Email verification, password recovery, automatic translation and malware scanning are outside the current feature set. File validation checks size and expected format; administrators should approve only files they trust.

## Project layout

```text
config/                  Django settings and project routes
learning/                models, forms, views, admin, tests and seed command
templates/               server-rendered pages and auth templates
static/css, static/js/   responsive interface assets
media/                   local development uploads (ignored by git)
requirements.txt
Dockerfile, docker-compose.yml, .dockerignore
docs/                    user, technical, testing, demo and deployment guides
deployment/              PythonAnywhere bootstrap and WSGI example
```

## License and demo data

No third-party university materials are bundled. The seed data is original illustrative text for a student project demonstration and must not be cited as official curricula, lectures or examination questions.

## Author

Developed as a Software Engineering project at Azerbaijan State Oil and Industry University (ASOIU).

## Documentation

See the [documentation index](docs/README.md) for release and design-report status.
