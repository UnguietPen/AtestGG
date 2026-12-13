import gettext
import locale
from pathlib import Path


locales = Path(__file__).parent.parent / "locales"

_translation = gettext.NullTranslations()

def _(message):
    return _translation.gettext(message)

def detect_language():
    lang = locale.getlocale()[0]
    return lang.split("_")[0] if lang else "en"

def setup(l = None):
    lang = l or detect_language()
    _translation = gettext.translation("messages", localedir=locales, languages=[lang], fallback=True)
