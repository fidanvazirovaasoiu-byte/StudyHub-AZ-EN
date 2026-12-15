# StudyHub AZ/EN · Presentation speech

Good morning. I’m Fidan Vazirova, and I developed StudyHub to help students find study materials and practise for exams in Azerbaijani and English.

Let me show you how it works. I can switch the interface language, choose ASOIU and filter the materials by subject. A student can upload notes, and an administrator reviews them before other students can find them.

The frontend is what you see on the screen. Django templates generate the HTML, CSS adapts the layout to different screen sizes, and JavaScript supports small interactions.

On the backend, Django checks permissions, processes forms and calculates quiz scores. Its object-relational mapper, or ORM, translates Python operations into SQL queries. SQLite stores the records in a database file.

For example, one subject can belong to several universities. A linking table connects them without duplicating the subject. Each quiz has questions, each question has answer options, and each attempt connects a student to a quiz and a score.

Students can also rate materials, vote and create their own quizzes for review. I’ll finish by reopening a saved result to show how the system remembers progress and keeps it private. Thank you.
