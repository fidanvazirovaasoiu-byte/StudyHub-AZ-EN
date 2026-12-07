from .translations import TRANSLATIONS

def interface_language(request):
    lang = request.session.get("ui_language", "en")
    if lang not in TRANSLATIONS:
        lang = "en"
    return {"ui_language": lang, "tr": TRANSLATIONS[lang]}
