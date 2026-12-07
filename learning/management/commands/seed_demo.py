from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from learning.models import University, Subject, Category, Material, Quiz, Question, AnswerOption

class Command(BaseCommand):
    help = "Load clearly labelled illustrative demonstration content."
    def handle(self, *args, **options):
        universities_data = [("Azerbaijan State Oil and Industry University", "ASOIU"), ("ADA University", "ADA"), ("Baku State University", "BSU"), ("Azerbaijan State University of Economics", "UNEC"), ("Azerbaijan Technical University", "AzTU"), ("Azerbaijan Medical University", "AMU")]
        universities = [University.objects.get_or_create(name=n, defaults={"short_name": s})[0] for n, s in universities_data]
        subjects = [Subject.objects.get_or_create(name=n, defaults={"description": "Illustrative learning resources and practice."})[0] for n in ["Computer Science", "Mathematics", "Economics", "English for Academic Purposes", "Physics", "Data Analytics"]]
        categories = [Category.objects.get_or_create(name=n)[0] for n in ["Lecture notes", "Study guide", "Concept summary", "Practice questions", "Past exams & practice papers"]]
        demo, created = User.objects.get_or_create(username="demo_contributor", defaults={"email":"demo@example.invalid", "first_name":"Demo", "last_name":"Contributor"})
        if created:
            demo.set_unusable_password()
            demo.save(update_fields=["password"])
        materials = [
            ("Algorithms: Big-O at a glance", "A short illustrative guide to reading common complexity classes.", "Big-O notation describes how running time scales as input grows. O(1): constant; O(log n): logarithmic; O(n): linear; O(n log n): common efficient sorting; O(n²): nested comparisons. This is original demonstration text, not an official course handout.", 0, 0, 0, "en"),
            ("Alqoritmlər: Big-O qısa bələdçisi", "Mürəkkəblik siniflərini oxumaq üçün qısa nümunə.", "Big-O qeydi giriş ölçüsü artdıqca icra vaxtının necə dəyişdiyini göstərir. O(1): sabit; O(log n): loqarifmik; O(n): xətti; O(n log n): səmərəli çeşidləmə; O(n²): iç-içə müqayisələr. Bu mətn nümayiş məqsədi daşıyır və rəsmi dərs vəsaiti deyil.", 0, 0, 1, "az"),
            ("Linear algebra: vectors and spaces", "Core definitions with small worked examples.", "A vector is an element of a vector space. Linear combinations form the span of a set; independence means no vector in the set can be formed from the others. Demonstration content only.", 1, 1, 2, "en"),
            ("Xətti cəbr: vektorlar və fəza", "Əsas anlayışların qısa xülasəsi.", "Vektor xətti fəzanın elementidir. Xətti kombinasiyalar çoxluğun gərdiyini yaradır; xətti asılı olmayan çoxluqda heç bir vektor digərlərinin kombinasiyası deyil. Nümayiş məzmunudur.", 1, 1, 0, "az"),
            ("Microeconomics: opportunity cost", "A plain-language economics concept summary.", "Opportunity cost is the value of the next-best alternative forgone when a choice is made. It helps compare options even when some benefits are not monetary. Illustrative text.", 3, 2, 2, "en"),
            ("Mikroiqtisadiyyat: alternativ xərc", "İqtisadi anlayışın sadə dildə izahı.", "Alternativ xərc seçim edərkən imtina edilmiş ən yaxşı növbəti imkanın dəyəridir. Müxtəlif variantları müqayisə etməyə kömək edir. Nümayiş mətni.", 3, 2, 1, "az"),
            ("Academic writing: claim and evidence", "A tiny checklist for building a clear paragraph.", "State one focused claim, give relevant evidence, explain how that evidence supports the claim, then connect the point to the wider argument. This is an original sample guide.", 2, 3, 2, "en"),
            ("Fizika: ölçü vahidləri və SI", "SI vahidlərinin qısa yaddaş kartı.", "Uzunluq metr (m), kütlə kiloqram (kg), zaman saniyə (s), elektrik cərəyanı amper (A) ilə ölçülür. Hesablamada vahidləri də izləyin. Nümayiş materialı.", 4, 4, 0, "az"),
            ("Data analysis: mean and median", "Choosing a useful measure of centre.", "The mean uses every value but can be shifted by outliers. The median is the middle value after sorting and is often more robust for skewed data. Illustrative learning note.", 5, 5, 1, "en"),
            ("Verilənlərin təhlili: orta və median", "Mərkəzi göstərici seçimi barədə qısa qeydlər.", "Ədədi orta bütün qiymətlərdən istifadə edir, lakin kənar qiymətlərdən təsirlənə bilər. Median sıralanmış sıranın ortasındakı qiymətdir və əyri paylanmalarda daha dayanıqlı ola bilər. Nümayiş qeydi.", 5, 5, 0, "az"),
            ("Algorithms practice paper — sample", "An original, openly shareable practice paper for algorithm revision.", "# Algorithms practice paper\n\n**Status:** Sample practice paper — not an official university examination.\n\n1. Explain why binary search requires a sorted sequence.\n2. Give the time complexity of merge sort and one reason it is useful.\n3. Write a loop invariant for finding the maximum value in an array.\n\nThese questions are original demonstration content prepared for StudyHub.", 0, 0, 4, "en"),
            ("Riyaziyyat məşq imtahanı — nümunə", "Xətti cəbr və analiz üzrə orijinal məşq sualları.", "# Riyaziyyat məşq imtahanı\n\n**Status:** Nümunə məşq imtahanıdır — universitetin rəsmi imtahanı deyil.\n\n1. `f(x)=x²-4x+3` funksiyasının minimum nöqtəsini tapın.\n2. `(1,2)` və `(3,6)` nöqtələrindən keçən xəttin meylini hesablayın.\n3. İki ədədin ədədi ortası ilə median arasındakı fərqi izah edin.\n\nSuallar StudyHub nümayişi üçün orijinal hazırlanıb.", 1, 1, 4, "az"),
            ("Data literacy practice paper — sample", "Original questions on percentages, outliers and interpretation.", "# Data literacy practice paper\n\n1. A survey records 18 positive responses out of 30. Calculate the percentage.\n2. Compare the mean and median of 2, 3, 3, 4 and 18. Which better describes a typical value?\n3. Explain why a survey of one class may not represent an entire university.\n\n**Answer checkpoints:** 60%; mean 6, median 3, median is less affected by the outlier; the class may differ systematically from other classes.", 0, 5, 4, "en"),
            ("Məlumat savadlılığı — işlənmiş nümunə", "Faiz bəndi və nisbi artımın fərqini hesablama ilə öyrənin.", "# Faiz bəndi və nisbi artım\n\nGöstərici 40%-dən 50%-ə qalxırsa, fərq **10 faiz bəndi** olur. Nisbi artım isə (50 − 40) / 40 = **25%** təşkil edir.\n\n**Məşq:** Göstərici 20%-dən 30%-ə qalxır. Fərq neçə faiz bəndidir? Nisbi artım neçə faizdir?\n\n**Cavab:** 10 faiz bəndi və 50% nisbi artım.", 0, 5, 1, "az"),
        ]
        for title, desc, content, ui, si, ci, lang in materials:
            paper_type = "sample" if ci == 4 else "not_exam"
            Material.objects.get_or_create(title=title, defaults={"description":desc, "content":content, "university":universities[ui], "subject":subjects[si], "category":categories[ci], "language":lang, "paper_type":paper_type, "source_note":"Original demonstration content prepared for StudyHub." if paper_type == "sample" else "Original illustrative text.", "author":demo, "status":"approved", "is_demo":True})
        quizzes = [
            ("Programming fundamentals", "en", subjects[0], [("Which notation commonly describes algorithm growth?", "Big-O", "HTML", "CSV", "CSS", "Big-O notation expresses how resource use scales with input size."), ("Which structure follows FIFO order?", "Queue", "Stack", "Tree", "Graph", "A queue serves the earliest inserted item first."), ("What does O(n) indicate?", "Linear growth", "Constant growth", "Quadratic growth", "No growth", "Work grows proportionally to input size.")]),
            ("Riyaziyyat əsasları", "az", subjects[1], [("2x = 10 olduqda x neçədir?", "5", "2", "10", "20", "Hər iki tərəfi 2-yə bölün: x = 5."), ("Üçbucağın daxili bucaqlarının cəmi neçə dərəcədir?", "180°", "90°", "270°", "360°", "Evklid həndəsəsində üçbucağın bucaqlarının cəmi 180°-dir."), ("7-nin kvadratı neçədir?", "49", "14", "42", "77", "7 × 7 = 49.")]),
            ("Economics: core concepts", "en", subjects[2], [("What is opportunity cost?", "The value of the next-best forgone alternative", "Only the cash price", "Total revenue", "A tax rate", "Opportunity cost captures the best alternative not chosen."), ("If demand rises while supply is unchanged, equilibrium price typically…", "Rises", "Falls to zero", "Never changes", "Becomes a wage", "A demand shift right tends to raise price, all else equal."), ("GDP measures the value of…", "Final goods and services produced domestically", "Only exports", "All household savings", "Stock prices alone", "GDP summarizes domestic production over a period.")]),
            ("Məlumat savadlılığı: faizlər və median", "az", subjects[5], [
                ("40%-dən 50%-ə dəyişmə neçə faiz bəndidir?", "10", "25", "50", "90", "Faiz bəndi üçün iki göstəricinin fərqini tapın."),
                ("2, 3, 3, 4, 18 sırasının medianı neçədir?", "3", "6", "4", "18", "Beş qiymətin ortasında üçüncü qiymət dayanır."),
                ("15 cavabın 6-sı müsbətdirsə, müsbət cavabların payı nə qədərdir?", "40%", "25%", "60%", "90%", "6 / 15 × 100% = 40%."),
            ]),
        ]
        for title, lang, subject, items in quizzes:
            quiz, _ = Quiz.objects.get_or_create(title=title, defaults={"description":"Illustrative practice quiz. Sample questions are for demonstration and are not official examination questions.", "language":lang, "subject":subject, "is_demo":True, "is_active":True})
            for idx, (prompt, correct, wrong1, wrong2, wrong3, explanation) in enumerate(items, 1):
                question, _ = Question.objects.get_or_create(quiz=quiz, order=idx, defaults={"text":prompt, "explanation":explanation})
                for oi, text in enumerate([correct, wrong1, wrong2, wrong3], 1):
                    AnswerOption.objects.get_or_create(question=question, order=oi, defaults={"text":text, "is_correct":oi == 1})
        self.stdout.write(self.style.SUCCESS(f"Demo content ready: {University.objects.count()} universities, {Subject.objects.count()} subjects, {Material.objects.filter(is_demo=True).count()} materials, {Quiz.objects.filter(is_demo=True).count()} quizzes."))
