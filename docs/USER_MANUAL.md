# StudyHub user manual

15 December 2026 · [Live catalogue and moderation status](FINAL_REPORT.md)

Website: https://fidan.pythonanywhere.com/

## 1. Getting started

StudyHub is a bilingual learning platform for browsing study materials, sharing notes and practising quizzes. Open the website in a web browser. No local installation is required for normal use.

Visitors can browse approved materials. Registered students can upload materials, give feedback and save quiz attempts. Authorized staff manage content through Django Admin.

## 2. Create an account and sign in

1. Select Register on the homepage.

2. Enter a username, email address and password. Confirm the password. Select a preferred language and, optionally, a university.

3. Submit the form. Successful registration signs you in and opens the dashboard.

4. For future visits, select Login and enter your username and password. Select Logout when finished, especially on shared computers.

## 3. Language and profile

Use the AZ or EN button in the navigation bar to switch the interface language. Materials retain their original language; switching the interface does not translate their content. Some labels and administrative pages may remain in English.

Open Profile to update your name, email, university, preferred language and short biography. Save the changes.

## 4. Find and read study materials

1. Open Study materials.

2. Enter a keyword, for example Big-O. Filter by university, subject, category or language as needed. Select Search.

3. Open a result to read its description and formatted Markdown content.

4. If an attachment is available, use the download option. Approved attachments can be downloaded by visitors.

5. For practice papers, check the paper type and source information. Sample papers are not official university examinations.

## 5. Share study materials

1. Sign in and open the material upload page from the dashboard.

2. Enter a title, description and study content. Markdown can be used for headings and lists.

3. Choose the university, subject, category and content language. Specify the paper type and source information when applicable.

4. Optionally attach a PDF, DOCX or PPTX file. The maximum size is 10 MiB (10,485,760 bytes).

5. Submit the material. It remains pending until reviewed by staff. Check its status in your dashboard.

Only upload content you created or have permission to share. Invalid file formats, oversized files and invalid document structures are rejected. Pending submissions are not shown in public search.

## 6. Give feedback

Sign in and open an approved material. Choose a rating from 1 to 5 and use the useful-vote option to provide feedback. Each account has one rating and one vote per material; repeated submissions update the existing feedback rather than creating duplicates.

## 7. Take a quiz

1. Sign in and open Quizzes.

2. Choose an available quiz and read the questions. Select your answers.

3. Submit the quiz to see your score and available explanations.

4. Open the dashboard to review saved attempts. Attempt details are restricted to their owner.

## 8. Staff administration

Authorized staff can sign in at https://fidan.pythonanywhere.com/admin/. A normal student account does not grant administrative access.

## Review materials

1. Open Materials in Django Admin and locate pending submissions.

2. Review the content, source information and attachment.

3. Select the relevant records and choose Approve selected materials or Reject selected materials. Approved items become publicly discoverable.

## Create quizzes

1. Open Quizzes in Django Admin and add a quiz with its title, description, subject and language.

2. Add questions, their order and explanations. Save the quiz.

3. Open each question in Questions and add answer options. Mark the correct option and save.

4. Check that the quiz is active and verify it using a student account.

## 9. Troubleshooting and scope

No search results: remove filters or use a broader keyword. Upload rejected: check the file type, size and document integrity. Missing public submission: check its moderation status. Access denied: sign in with the appropriate account or contact the project administrator.

From **Quizzes**, select **Create quiz**. Fill in the quiz title and language, write at least one question, enter four options and choose the correct option number. Leave unused question forms blank. A staff member reviews the submission and selects **Is active** in Django Admin when it is ready to appear in the quiz catalogue.

See [the presentation guide](DEMO_GUIDE.md). Staff can inspect university and subject pairs in Offerings. Imported bilingual quizzes display both languages together.
