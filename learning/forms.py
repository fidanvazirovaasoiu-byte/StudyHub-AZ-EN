from pathlib import Path
from zipfile import BadZipFile, ZipFile
from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Profile, Material, University

class RegistrationForm(UserCreationForm):
    email = forms.EmailField(required=True)
    university = forms.ModelChoiceField(queryset=University.objects.all(), required=False)
    preferred_language = forms.ChoiceField(choices=Profile.LANGUAGES)
    class Meta:
        model = User
        fields = ("username", "email", "university", "preferred_language")
    def save(self, commit=True):
        user = super().save(commit=commit)
        if commit:
            profile, _ = Profile.objects.get_or_create(user=user)
            profile.university = self.cleaned_data.get("university")
            profile.preferred_language = self.cleaned_data["preferred_language"]
            profile.save()
        return user

class ProfileForm(forms.Form):
    first_name = forms.CharField(max_length=150, required=False)
    last_name = forms.CharField(max_length=150, required=False)
    email = forms.EmailField()
    university = forms.ModelChoiceField(queryset=University.objects.all(), required=False)
    preferred_language = forms.ChoiceField(choices=Profile.LANGUAGES)
    bio = forms.CharField(max_length=240, required=False, widget=forms.Textarea(attrs={"rows": 3}))
    def __init__(self, *args, user=None, **kwargs):
        self.user = user
        super().__init__(*args, **kwargs)
        if user and not self.is_bound:
            p, _ = Profile.objects.get_or_create(user=user)
            for field in ("first_name", "last_name", "email"): self.fields[field].initial = getattr(user, field)
            self.fields["university"].initial = p.university_id
            self.fields["preferred_language"].initial = p.preferred_language
            self.fields["bio"].initial = p.bio
    def save(self):
        u = self.user
        for field in ("first_name", "last_name", "email"): setattr(u, field, self.cleaned_data[field])
        u.save()
        p, _ = Profile.objects.get_or_create(user=u)
        p.university = self.cleaned_data["university"]
        p.preferred_language = self.cleaned_data["preferred_language"]
        p.bio = self.cleaned_data["bio"]
        p.save()
        return u

class MaterialForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["paper_type"].required = False
        self.fields["paper_type"].initial = "not_exam"

    class Meta:
        model = Material
        fields = ("title", "description", "content", "university", "subject", "category", "language", "paper_type", "source_note", "file")
        widgets = {"description": forms.Textarea(attrs={"rows": 3}), "content": forms.Textarea(attrs={"rows": 6})}
    def clean_file(self):
        f = self.cleaned_data.get("file")
        if not f: return f
        allowed = {".pdf", ".docx", ".pptx"}
        ext = Path(f.name).suffix.lower()
        if ext not in allowed: raise forms.ValidationError("Upload a PDF, DOCX or PPTX document only.")
        if f.size > 10 * 1024 * 1024: raise forms.ValidationError("The maximum file size is 10 MB.")
        header = f.read(8)
        f.seek(0)
        if ext == ".pdf" and not header.startswith(b"%PDF-"):
            raise forms.ValidationError("The file content does not look like a PDF document.")
        if ext in {".docx", ".pptx"} and not header.startswith(b"PK"):
            raise forms.ValidationError("The file content does not look like a DOCX or PPTX document.")
        if ext in {".docx", ".pptx"}:
            try:
                f.seek(0)
                with ZipFile(f) as archive:
                    names = set(archive.namelist())
                expected = "word/document.xml" if ext == ".docx" else "ppt/presentation.xml"
                if "[Content_Types].xml" not in names or expected not in names:
                    raise forms.ValidationError("The Office file is missing its expected document structure.")
            except BadZipFile:
                raise forms.ValidationError("The file is not a valid DOCX/PPTX package.")
            finally:
                f.seek(0)
        return f


from .models import Quiz

class QuizCreationForm(forms.ModelForm):
    language = forms.ChoiceField(choices=Material.LANGUAGES, initial="en")
    class Meta:
        model = Quiz
        fields = ('title', 'description', 'subject', 'language')

class QuizQuestionForm(forms.Form):
    text = forms.CharField(max_length=1000, widget=forms.Textarea(attrs={'rows': 2}))
    option_1 = forms.CharField(max_length=400)
    option_2 = forms.CharField(max_length=400)
    option_3 = forms.CharField(max_length=400)
    option_4 = forms.CharField(max_length=400)
    correct = forms.ChoiceField(choices=[('', 'Select the correct option')] + [(str(i), str(i)) for i in range(1, 5)])
    explanation = forms.CharField(required=False, max_length=2000, widget=forms.Textarea(attrs={'rows': 2}))

QuizQuestionFormSet = forms.formset_factory(QuizQuestionForm, extra=3, min_num=1, validate_min=True, max_num=10, validate_max=True)
