# StudyHub AZ/EN · Database review

[Final production results](FINAL_REPORT.md) · [Printable ERD](ERD.svg) · [Schema only](schema.sql). Pending and inactive states below describe import defaults before the 15 December review.

ASOIU · 15 December 2026 · [Results and screenshots](VALIDATION.md) · [Demo and schedule](DEMO_GUIDE.md)

A request to /materials/ reaches material_list through config/urls.py. The view builds a Django QuerySet for approved materials and filters by related slugs and language. Django turns it into SQL using the SQLite backend selected in settings. The template receives model objects. Admin saves to the same tables. A file field stores the relative path while the file itself lives in MEDIA_ROOT. The supplied SQLite file is only an import source.

## Logical ERD

Each line connects a parent to zero or more children unless marked one-to-one. Optional parents use a circle. Each entity has an integer id primary key. Django stores foreign keys with the suffix _id.

```mermaid
erDiagram
    User ||--o| Profile : has
    University |o--o{ Profile : enrols
    University ||--o{ Offering : lists
    Subject ||--o{ Offering : appears_in
    University ||--o{ Material : labels
    Subject ||--o{ Material : covers
    Category ||--o{ Material : groups
    User ||--o{ Material : authors
    Material ||--o{ MaterialRating : receives
    User ||--o{ MaterialRating : rates
    Material ||--o{ MaterialVote : receives
    User ||--o{ MaterialVote : votes
    University |o--o{ Quiz : labels
    Subject |o--o{ Quiz : covers
    User |o--o{ Quiz : creates
    Quiz ||--o{ Question : contains
    Question ||--o{ AnswerOption : offers
    Quiz ||--o{ QuizAttempt : records
    User ||--o{ QuizAttempt : takes
    QuizAttempt ||--o{ QuizAnswer : stores
    Question ||--o{ QuizAnswer : answers
    AnswerOption |o--o{ QuizAnswer : selected
    Offering {
        int id PK
        int university_id FK
        int subject_id FK
    }
    Material {
        int id PK
        int author_id FK
        int subject_id FK
        int category_id FK
        int university_id FK
        string import_key UK
    }
    Quiz {
        int id PK
        int subject_id FK
        int university_id FK
        int creator_id FK
        string import_key UK
    }
    QuizAnswer {
        int id PK
        int attempt_id FK
        int question_id FK
        int selected_option_id FK
    }
```

## Mapping and dictionary

Table names below omit the learning_ prefix except for auth_user. Fields ending in _id reference the corresponding parent. The [migration](../learning/migrations/0004_catalogue_import.py) preserves existing rows and leaves legacy import keys and quiz universities null.

| Source | Django table and principal fields | Mapping and constraints |
|---|---|---|
| user (3) | auth_user · username unique, password, is_active, is_staff | Skip all identities, emails, roles and hashes. One new inactive studyhub_snapshot contributor with unusable password owns the demo items. A conflicting active or privileged account stops the transaction. |
| None | profile · user_id unique, university_id optional, preferred_language, bio | Student preferences stay independent. |
| university (6) | university · name and slug unique, short_name, city | Match English name and check code and slug conflicts. Strip the UNEC suffix. Baku, Azerbaijan throughout. Source AMU describes Architecture and Construction. Use the local alias AzUAC and keep the Medical AMU unchanged. |
| subject (36) | subject · name and slug unique, description | Reuse six English names and slugs. |
| subject.university_id | offering · unique (university_id, subject_id), university_az, subject_az, source_code | Keep all 36 pairs including those without content. Retain original AZ names and AMU code. These are sample associations, not verified programmes. Existing independent selectors remain unrestricted. |
| None | category · name and slug unique | Use Concept summary. |
| study_material | material · title, description, content, file, author_id, university_id, subject_id, category_id, language, source_note, status, is_demo, import_key | Resolve both parents from subject_id. Copy summary into description and Markdown body. Preserve URL, licence, source flag and uploader number. No attachment supplied. Published becomes pending, paper_type stays not_exam. |
| quiz | quiz · title, description, creator_id, university_id, subject_id, language, is_active, is_demo, import_key | Add nullable university so the original association survives. One AZ / EN title per quiz, bi language, source creator number in description. Inactive until reviewed. |
| question | question · quiz_id, text, order, explanation | Combine AZ / EN, ascending source ID within quiz. Unique order per quiz. |
| answer | answeroption · question_id, text, order, is_correct | Same bilingual order. Four options and exactly one correct per imported question. |
| rating and vote (empty) | materialrating · material_id, user_id, score 1–5. materialvote · material_id, user_id, useful boolean | One of each per user and material. No conversion of signed votes. |
| None | quizattempt · quiz_id, user_id, score, total_questions | Each submission holds a separate result. |
| None | quizanswer · attempt_id, question_id, selected_option_id nullable, is_correct | Unique attempt and question pair. |

Legacy material and quiz rows only identify subjects with existing content. They cannot represent all empty associations. Offering adds those links without splitting subjects or changing existing material constraints. The institution names and subject translations are available to staff in Admin → Offerings.

## Reproduce privately

Use Python 3.12 with SQLite deserialize support and the repository requirements. Keep the original DB outside Git. The importer checks the exact SHA-256 in [the command](../learning/management/commands/import_studyhub.py), reads a private in-memory image, checks integrity and foreign keys, then uses one Django transaction. A changed file requires new review. The Markdown dump is never executed.

```bash
export STUDYHUB_SOURCE=/private/studyhub_seed.db
export DJANGO_DB_PATH="$(mktemp -d)/trial.sqlite3"
python manage.py migrate
python manage.py import_studyhub "$STUDYHUB_SOURCE" --dry-run
python manage.py import_studyhub "$STUDYHUB_SOURCE" --apply
python manage.py import_studyhub "$STUDYHUB_SOURCE" --apply
python manage.py test
```

For a populated rehearsal, use a separate writable copy of the verified backup as DJANGO_DB_PATH and point DJANGO_MEDIA_ROOT at a copied media directory. Use local settings. Hosted settings ignore these overrides. Never rehearse on the sole backup.

Without --apply the importer rolls back. Stable unique keys combine dec26, entity type and source ID. Reruns leave moderated or edited records alone. Older unkeyed materials match by title, language and university/subject pair. Quizzes match either title or combined title within the subject and same or unspecified university. Title collisions are reported and skipped, including all children. Review near matches manually because SQLite case folding is limited for non-ASCII text. Ambiguous catalogue names abort. Stop on unexpected counts.

## Repeatable release and recovery procedure

The completed release used a private folder outside the data directory. For any future run, choose a new absolute destination.

1. Confirm free disk space, record the current code revision and WSGI/static paths, pause writes and keep the current app and private configuration recoverable. Use a private directory outside the web root. Run the reviewed helper without switching the live code.
2. Run `python deployment/backup_snapshot.py ~/.studyhub ~/studyhub-backup-20261215` with a fresh destination. Require verified.json, clean SQLite checks and matching media hashes. Rehearse a restore to a separate folder and compare table counts, file hashes, permissions and sample downloads. Keep credentials and backups private.
3. Migrate and test the restored copy as above. Check admin accounts, profiles, feedback, attempts, files and title conflicts. Obtain explicit review and production approval before changing the site. If writes resume, repeat backup and rehearsal before release.
4. Only after approval, install the reviewed revision at the existing app path. Use the existing virtualenv and append `--settings=config.pythonanywhere` to manage.py commands for check, migrate, collectstatic --noinput, import_studyhub /private/studyhub_seed.db --dry-run and finally the approved --apply. Do not run the provisioning script. Preserve the domain, plan and private data paths.
5. Reload the existing web app. Verify HTTPS, static assets, guest restrictions, existing login, pending queue, approved downloads and private results after reload. Recheck counts, integrity and foreign keys. Review licences and content before publication.
6. On failure keep writes paused, stop workers, retain the failed state separately including SQLite sidecars, restore the previous code/static assets and verified database and media together into clean paths. Preserve config.json and permissions. Restart, compare counts and file hashes and repeat smoke checks. Reconcile any intervening writes before reopening. Never restore from the supplied seed.
