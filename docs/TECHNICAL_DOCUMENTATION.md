# StudyHub AZ · EN — Technical documentation

## Implemented architecture

StudyHub is a server-rendered Django 5.2 monolith. `config` owns settings and root URL routing. The `learning` app owns the academic domain, forms, views, admin moderation, translations, seed command, Markdown filter, and tests. Django templates render HTML; CSS and small vanilla JavaScript provide the responsive interface. SQLite stores development data, while Django authentication provides password hashing, sessions, CSRF protection, and staff permissions.

```mermaid
flowchart LR
  Browser -->|HTTP/HTTPS| Django[Django URL dispatcher]
  Django --> Views[learning views]
  Views --> Forms[validated forms]
  Views --> ORM[Django ORM]
  ORM --> SQLite[(SQLite)]
  Views --> Templates[server-rendered templates]
  Templates --> Browser
  Templates --> Markdown[Markdown + Bleach filter]
  Admin[Django Admin] --> ORM
  Uploads[Authorized download endpoint] --> Media[(private media path)]
```

The temporary preview is not production hosting. Production deployments must supply an exact `DJANGO_ALLOWED_HOSTS` list and matching `DJANGO_CSRF_TRUSTED_ORIGINS`; the browser smoke test required those environment variables for the forwarding hostname.

## Data model and ER diagram

```mermaid
erDiagram
  USER ||--|| PROFILE : has
  UNIVERSITY ||--o{ PROFILE : hosts
  USER ||--o{ MATERIAL : authors
  UNIVERSITY ||--o{ MATERIAL : classifies
  SUBJECT ||--o{ MATERIAL : classifies
  CATEGORY ||--o{ MATERIAL : classifies
  MATERIAL ||--o{ MATERIAL_RATING : receives
  USER ||--o{ MATERIAL_RATING : gives
  MATERIAL ||--o{ MATERIAL_VOTE : receives
  USER ||--o{ MATERIAL_VOTE : gives
  SUBJECT ||--o{ QUIZ : groups
  QUIZ ||--o{ QUESTION : contains
  QUESTION ||--o{ ANSWER_OPTION : offers
  USER ||--o{ QUIZ_ATTEMPT : makes
  QUIZ ||--o{ QUIZ_ATTEMPT : records
  QUIZ_ATTEMPT ||--o{ QUIZ_ANSWER : contains
  QUESTION ||--o{ QUIZ_ANSWER : answers
  ANSWER_OPTION ||--o{ QUIZ_ANSWER : selected

  MATERIAL {
    int id PK
    string title
    text description
    text content_markdown
    string language
    string paper_type
    string source_note
    string status
    bool is_demo
  }
  MATERIAL_RATING { int material_id FK; int user_id FK; int score }
  MATERIAL_VOTE { int material_id FK; int user_id FK; bool useful }
  QUIZ_ATTEMPT { int quiz_id FK; int user_id FK; int score; int total_questions }
```

`Material.paper_type` is `not_exam`, `sample`, or `official`. The seed data only creates original sample papers; no official university paper is bundled. The dedicated category is **Past exams & practice papers**, and every sample page carries an explicit non-official disclosure. An administrator can record an official paper only after checking its `source_note` and provenance.

## UML component and workflow view

```mermaid
classDiagram
  class Material { +title; +content; +language; +paper_type; +status; +average_rating() }
  class Category { +name; +slug }
  class Subject { +name; +slug }
  class University { +name; +short_name }
  class MaterialRating { +score }
  class MaterialVote { +useful }
  class Quiz { +title; +language }
  class Question { +text; +order }
  class AnswerOption { +text; +is_correct; +order }
  class QuizAttempt { +score; +total_questions; +percentage }
  Material --> Category
  Material --> Subject
  Material --> University
  Material --> MaterialRating
  Material --> MaterialVote
  Quiz --> Question
  Question --> AnswerOption
  Quiz --> QuizAttempt
```

```mermaid
sequenceDiagram
  participant Student
  participant View as Django view
  participant Form as ModelForm
  participant DB as SQLite
  Student->>View: POST material with CSRF token
  View->>Form: validate fields and file signature
  Form-->>View: valid or bilingual errors
  View->>DB: save author + pending status
  DB-->>View: material id
  View-->>Student: redirect to owner-visible detail
  Note over Student,DB: Admin later approves or rejects in Django Admin
```

## Security and authorization

Public discovery returns approved materials only. Authors and staff may view pending material; other users receive 404. File uploads are limited to PDF, DOCX, and PPTX, capped at 10 MiB, and checked by signature plus OOXML structure. Downloads use an authorization-checked `FileResponse`; media is not mounted as a public URL. Rating and vote endpoints are POST-only, login-protected, CSRF-protected, and unique per user/material in both code and database constraints. Quiz answers are bound to the question's own options, scored server-side in a transaction, and results are owner-only.

Material Markdown is rendered with Python-Markdown and sanitized by Bleach. The allowlist keeps basic headings, lists, emphasis, code, tables, and HTTP(S)/mailto links while removing scripts, event-handler attributes, unsafe tags, and unsafe protocols. The tests and browser page both verify headings/lists render and unsafe markup is absent.

## Bilingual implementation

The interface uses the existing session-based `learning.translations.TRANSLATIONS` catalog rather than Django gettext files. `interface_language` supplies `ui_language` and `tr` to every template. The switch accepts only `az` or `en`, preserves a safe same-host destination, and is CSRF-protected. Navigation, forms, detail actions, provenance notices, common page copy, server messages, and the most important validation messages now have Azerbaijani and English entries. Academic material itself is not machine-translated; each material stores its original language.

## Discrepancies against the original design report

The original report described the core Django monolith, authentication, materials, ratings, votes, quizzes, SQLite persistence, and moderation accurately. The review found these discrepancies or previously incomplete areas:

1. The report implied a complete bilingual interface, but the actual templates contained hard-coded English headings, buttons, detail controls, empty states, and messages. The catalog and templates were expanded; the remaining academic content labels intentionally stay in the material's original language.
2. The report did not specify Markdown. The actual implementation originally rendered material text as escaped/plain text. A restricted Markdown filter and tests were added.
3. The report had no provenance model for examination papers. The actual implementation originally had only generic categories and `is_demo`. `paper_type`, `source_note`, a dedicated past-exam category, admin filters, seed samples, and disclosure notices were added.
4. The original setup/test notes did not include a dependency installation result. `Markdown` and `Bleach` are now declared in `requirements.txt`; migration `0002` records the schema change.
5. Docker files exist, but Docker was unavailable in this environment, so container build and Compose execution remain unverified.
6. The classroom deployment uses host-managed WSGI and SQLite on persistent disk. Email verification, password recovery, antivirus scanning, pagination, notifications and a database service are outside the current feature set.

## Operational commands

```bash
python manage.py migrate
python manage.py seed_demo
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py test
python manage.py runserver
```

For production-like settings, set a strong `DJANGO_SECRET_KEY`, `DJANGO_DEBUG=0`, exact `DJANGO_ALLOWED_HOSTS`, exact `DJANGO_CSRF_TRUSTED_ORIGINS`, HTTPS, private media storage, malware scanning, backups, and a production WSGI/ASGI deployment.

See [PythonAnywhere deployment](DEPLOYMENT_GUIDE.md) for exact production configuration. The application exposes login and logout routes. Students submit quizzes through `/quizzes/create/`. The application records the creator and saves the quiz and its questions atomically as inactive. Staff can author and publish quizzes in Django Admin. Migration `0003_quiz_creator` permits a null creator for older quizzes. Material detail pages show the contributor username.
