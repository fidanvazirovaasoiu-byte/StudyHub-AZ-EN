-- SQLite schema after learning.0004. Structure only, generated on an isolated database.
PRAGMA foreign_keys=ON;
CREATE TABLE "auth_group" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "name" varchar(150) NOT NULL UNIQUE);

CREATE TABLE "auth_group_permissions" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "group_id" integer NOT NULL REFERENCES "auth_group" ("id") DEFERRABLE INITIALLY DEFERRED, "permission_id" integer NOT NULL REFERENCES "auth_permission" ("id") DEFERRABLE INITIALLY DEFERRED);

CREATE TABLE "auth_permission" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "content_type_id" integer NOT NULL REFERENCES "django_content_type" ("id") DEFERRABLE INITIALLY DEFERRED, "codename" varchar(100) NOT NULL, "name" varchar(255) NOT NULL);

CREATE TABLE "auth_user" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "password" varchar(128) NOT NULL, "last_login" datetime NULL, "is_superuser" bool NOT NULL, "username" varchar(150) NOT NULL UNIQUE, "last_name" varchar(150) NOT NULL, "email" varchar(254) NOT NULL, "is_staff" bool NOT NULL, "is_active" bool NOT NULL, "date_joined" datetime NOT NULL, "first_name" varchar(150) NOT NULL);

CREATE TABLE "auth_user_groups" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "user_id" integer NOT NULL REFERENCES "auth_user" ("id") DEFERRABLE INITIALLY DEFERRED, "group_id" integer NOT NULL REFERENCES "auth_group" ("id") DEFERRABLE INITIALLY DEFERRED);

CREATE TABLE "auth_user_user_permissions" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "user_id" integer NOT NULL REFERENCES "auth_user" ("id") DEFERRABLE INITIALLY DEFERRED, "permission_id" integer NOT NULL REFERENCES "auth_permission" ("id") DEFERRABLE INITIALLY DEFERRED);

CREATE TABLE "django_admin_log" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "object_id" text NULL, "object_repr" varchar(200) NOT NULL, "action_flag" smallint unsigned NOT NULL CHECK ("action_flag" >= 0), "change_message" text NOT NULL, "content_type_id" integer NULL REFERENCES "django_content_type" ("id") DEFERRABLE INITIALLY DEFERRED, "user_id" integer NOT NULL REFERENCES "auth_user" ("id") DEFERRABLE INITIALLY DEFERRED, "action_time" datetime NOT NULL);

CREATE TABLE "django_content_type" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "app_label" varchar(100) NOT NULL, "model" varchar(100) NOT NULL);

CREATE TABLE "django_migrations" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "app" varchar(255) NOT NULL, "name" varchar(255) NOT NULL, "applied" datetime NOT NULL);

CREATE TABLE "django_session" ("session_key" varchar(40) NOT NULL PRIMARY KEY, "session_data" text NOT NULL, "expire_date" datetime NOT NULL);

CREATE TABLE "learning_answeroption" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "created_at" datetime NOT NULL, "updated_at" datetime NOT NULL, "text" varchar(400) NOT NULL, "is_correct" bool NOT NULL, "order" integer unsigned NOT NULL CHECK ("order" >= 0), "question_id" bigint NOT NULL REFERENCES "learning_question" ("id") DEFERRABLE INITIALLY DEFERRED, CONSTRAINT "unique_option_order_per_question" UNIQUE ("question_id", "order"));

CREATE TABLE "learning_category" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "created_at" datetime NOT NULL, "updated_at" datetime NOT NULL, "name" varchar(80) NOT NULL UNIQUE, "slug" varchar(50) NOT NULL UNIQUE);

CREATE TABLE "learning_material" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "created_at" datetime NOT NULL, "updated_at" datetime NOT NULL, "title" varchar(220) NOT NULL, "description" text NOT NULL, "content" text NOT NULL, "language" varchar(2) NOT NULL, "file" varchar(100) NULL, "status" varchar(10) NOT NULL, "is_demo" bool NOT NULL, "author_id" integer NOT NULL REFERENCES "auth_user" ("id") DEFERRABLE INITIALLY DEFERRED, "category_id" bigint NOT NULL REFERENCES "learning_category" ("id") DEFERRABLE INITIALLY DEFERRED, "subject_id" bigint NOT NULL REFERENCES "learning_subject" ("id") DEFERRABLE INITIALLY DEFERRED, "university_id" bigint NOT NULL REFERENCES "learning_university" ("id") DEFERRABLE INITIALLY DEFERRED, "paper_type" varchar(10) NOT NULL, "source_note" varchar(300) NOT NULL, "import_key" varchar(64) NULL UNIQUE);

CREATE TABLE "learning_materialrating" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "created_at" datetime NOT NULL, "updated_at" datetime NOT NULL, "score" smallint unsigned NOT NULL CHECK ("score" >= 0), "material_id" bigint NOT NULL REFERENCES "learning_material" ("id") DEFERRABLE INITIALLY DEFERRED, "user_id" integer NOT NULL REFERENCES "auth_user" ("id") DEFERRABLE INITIALLY DEFERRED, CONSTRAINT "unique_material_rating_per_user" UNIQUE ("material_id", "user_id"), CONSTRAINT "rating_score_1_to_5" CHECK (("score" >= 1 AND "score" <= 5)));

CREATE TABLE "learning_materialvote" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "created_at" datetime NOT NULL, "updated_at" datetime NOT NULL, "useful" bool NOT NULL, "material_id" bigint NOT NULL REFERENCES "learning_material" ("id") DEFERRABLE INITIALLY DEFERRED, "user_id" integer NOT NULL REFERENCES "auth_user" ("id") DEFERRABLE INITIALLY DEFERRED, CONSTRAINT "unique_material_vote_per_user" UNIQUE ("material_id", "user_id"));

CREATE TABLE "learning_offering" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "university_az" varchar(180) NOT NULL, "subject_az" varchar(120) NOT NULL, "source_code" varchar(30) NOT NULL, "subject_id" bigint NOT NULL REFERENCES "learning_subject" ("id") DEFERRABLE INITIALLY DEFERRED, "university_id" bigint NOT NULL REFERENCES "learning_university" ("id") DEFERRABLE INITIALLY DEFERRED, CONSTRAINT "unique_offering" UNIQUE ("university_id", "subject_id"));

CREATE TABLE "learning_profile" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "created_at" datetime NOT NULL, "updated_at" datetime NOT NULL, "preferred_language" varchar(2) NOT NULL, "bio" varchar(240) NOT NULL, "user_id" integer NOT NULL UNIQUE REFERENCES "auth_user" ("id") DEFERRABLE INITIALLY DEFERRED, "university_id" bigint NULL REFERENCES "learning_university" ("id") DEFERRABLE INITIALLY DEFERRED);

CREATE TABLE "learning_question" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "created_at" datetime NOT NULL, "updated_at" datetime NOT NULL, "text" text NOT NULL, "explanation" text NOT NULL, "order" integer unsigned NOT NULL CHECK ("order" >= 0), "quiz_id" bigint NOT NULL REFERENCES "learning_quiz" ("id") DEFERRABLE INITIALLY DEFERRED, CONSTRAINT "unique_question_order_per_quiz" UNIQUE ("quiz_id", "order"));

CREATE TABLE "learning_quiz" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "created_at" datetime NOT NULL, "updated_at" datetime NOT NULL, "title" varchar(180) NOT NULL, "description" text NOT NULL, "language" varchar(2) NOT NULL, "is_active" bool NOT NULL, "is_demo" bool NOT NULL, "subject_id" bigint NULL REFERENCES "learning_subject" ("id") DEFERRABLE INITIALLY DEFERRED, "creator_id" integer NULL REFERENCES "auth_user" ("id") DEFERRABLE INITIALLY DEFERRED, "import_key" varchar(64) NULL UNIQUE, "university_id" bigint NULL REFERENCES "learning_university" ("id") DEFERRABLE INITIALLY DEFERRED);

CREATE TABLE "learning_quizanswer" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "is_correct" bool NOT NULL, "question_id" bigint NOT NULL REFERENCES "learning_question" ("id") DEFERRABLE INITIALLY DEFERRED, "selected_option_id" bigint NULL REFERENCES "learning_answeroption" ("id") DEFERRABLE INITIALLY DEFERRED, "attempt_id" bigint NOT NULL REFERENCES "learning_quizattempt" ("id") DEFERRABLE INITIALLY DEFERRED, CONSTRAINT "unique_question_per_attempt" UNIQUE ("attempt_id", "question_id"));

CREATE TABLE "learning_quizattempt" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "created_at" datetime NOT NULL, "updated_at" datetime NOT NULL, "score" integer unsigned NOT NULL CHECK ("score" >= 0), "total_questions" integer unsigned NOT NULL CHECK ("total_questions" >= 0), "quiz_id" bigint NOT NULL REFERENCES "learning_quiz" ("id") DEFERRABLE INITIALLY DEFERRED, "user_id" integer NOT NULL REFERENCES "auth_user" ("id") DEFERRABLE INITIALLY DEFERRED);

CREATE TABLE "learning_subject" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "created_at" datetime NOT NULL, "updated_at" datetime NOT NULL, "name" varchar(120) NOT NULL UNIQUE, "slug" varchar(50) NOT NULL UNIQUE, "description" varchar(240) NOT NULL);

CREATE TABLE "learning_university" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "created_at" datetime NOT NULL, "updated_at" datetime NOT NULL, "name" varchar(180) NOT NULL UNIQUE, "short_name" varchar(30) NOT NULL, "city" varchar(80) NOT NULL, "slug" varchar(50) NOT NULL UNIQUE);

CREATE INDEX "auth_group_permissions_group_id_b120cbf9" ON "auth_group_permissions" ("group_id");

CREATE UNIQUE INDEX "auth_group_permissions_group_id_permission_id_0cd325b0_uniq" ON "auth_group_permissions" ("group_id", "permission_id");

CREATE INDEX "auth_group_permissions_permission_id_84c5c92e" ON "auth_group_permissions" ("permission_id");

CREATE INDEX "auth_permission_content_type_id_2f476e4b" ON "auth_permission" ("content_type_id");

CREATE UNIQUE INDEX "auth_permission_content_type_id_codename_01ab375a_uniq" ON "auth_permission" ("content_type_id", "codename");

CREATE INDEX "auth_user_groups_group_id_97559544" ON "auth_user_groups" ("group_id");

CREATE INDEX "auth_user_groups_user_id_6a12ed8b" ON "auth_user_groups" ("user_id");

CREATE UNIQUE INDEX "auth_user_groups_user_id_group_id_94350c0c_uniq" ON "auth_user_groups" ("user_id", "group_id");

CREATE INDEX "auth_user_user_permissions_permission_id_1fbb5f2c" ON "auth_user_user_permissions" ("permission_id");

CREATE INDEX "auth_user_user_permissions_user_id_a95ead1b" ON "auth_user_user_permissions" ("user_id");

CREATE UNIQUE INDEX "auth_user_user_permissions_user_id_permission_id_14a6b632_uniq" ON "auth_user_user_permissions" ("user_id", "permission_id");

CREATE INDEX "django_admin_log_content_type_id_c4bce8eb" ON "django_admin_log" ("content_type_id");

CREATE INDEX "django_admin_log_user_id_c564eba6" ON "django_admin_log" ("user_id");

CREATE UNIQUE INDEX "django_content_type_app_label_model_76bd3d3b_uniq" ON "django_content_type" ("app_label", "model");

CREATE INDEX "django_session_expire_date_a5c62663" ON "django_session" ("expire_date");

CREATE INDEX "learning_answeroption_question_id_2a7367c7" ON "learning_answeroption" ("question_id");

CREATE INDEX "learning_ma_categor_c2f219_idx" ON "learning_material" ("category_id", "paper_type");

CREATE INDEX "learning_ma_status_cf8d16_idx" ON "learning_material" ("status", "language");

CREATE INDEX "learning_material_author_id_ffa89f69" ON "learning_material" ("author_id");

CREATE INDEX "learning_material_category_id_5aa9cd3b" ON "learning_material" ("category_id");

CREATE INDEX "learning_material_subject_id_2154338a" ON "learning_material" ("subject_id");

CREATE INDEX "learning_material_university_id_04f143d0" ON "learning_material" ("university_id");

CREATE INDEX "learning_materialrating_material_id_dd785939" ON "learning_materialrating" ("material_id");

CREATE INDEX "learning_materialrating_user_id_c88ff11a" ON "learning_materialrating" ("user_id");

CREATE INDEX "learning_materialvote_material_id_a8bfe87c" ON "learning_materialvote" ("material_id");

CREATE INDEX "learning_materialvote_user_id_8f86143b" ON "learning_materialvote" ("user_id");

CREATE INDEX "learning_offering_subject_id_b6a57a05" ON "learning_offering" ("subject_id");

CREATE INDEX "learning_offering_university_id_6f24dca2" ON "learning_offering" ("university_id");

CREATE INDEX "learning_profile_university_id_53d0c947" ON "learning_profile" ("university_id");

CREATE INDEX "learning_question_quiz_id_ebebc8d1" ON "learning_question" ("quiz_id");

CREATE INDEX "learning_quiz_creator_id_0ecb7a14" ON "learning_quiz" ("creator_id");

CREATE INDEX "learning_quiz_subject_id_9905e223" ON "learning_quiz" ("subject_id");

CREATE INDEX "learning_quiz_university_id_dd4a1fec" ON "learning_quiz" ("university_id");

CREATE INDEX "learning_quizanswer_attempt_id_956885d4" ON "learning_quizanswer" ("attempt_id");

CREATE INDEX "learning_quizanswer_question_id_43d1de0a" ON "learning_quizanswer" ("question_id");

CREATE INDEX "learning_quizanswer_selected_option_id_4601294f" ON "learning_quizanswer" ("selected_option_id");

CREATE INDEX "learning_quizattempt_quiz_id_aea4244a" ON "learning_quizattempt" ("quiz_id");

CREATE INDEX "learning_quizattempt_user_id_c62ba933" ON "learning_quizattempt" ("user_id");

