"""Umumiy yordamchi funksiyalar: tokenlash, normallashtirish, qo'shimchalarni tanish.
Manba matni hech qachon o'zgartirilmaydi; normallashtirish faqat taqqoslash uchun
token darajasida qo'llanadi, ofsetlar asl matndan olinadi."""
import re, unicodedata

APOS = "ʻʼ'‘’`´ʹ"
_APOS_RE = re.compile("[" + re.escape(APOS) + "]")
TOKEN_RE = re.compile(r"[\w" + re.escape(APOS) + r"]+(?:-[\w" + re.escape(APOS) + r"]+)*", re.U)

# O'zbek tilidagi asosiy so'z o'zgartiruvchi qo'shimchalar (ko'plik, egalik, kelishik, yuklama).
# So'z yasovchi qo'shimchalar (-li, -siz, -lik, -chi ...) bu ro'yxatda yo'q: ular yangi so'z hosil qiladi.
SUF_RE = re.compile(
    r"(?:lar)?(?:i|si|im|ing|imiz|ingiz|lari)?"
    r"(?:ning|ni|ga|ka|qa|da|dan|dagi|dagilar|gacha|day|dek|niki)?"
    r"(?:dir|mi|gina|ku|u|yu|da)?$")


def norm(s):
    s = unicodedata.normalize("NFC", s)
    s = _APOS_RE.sub("'", s)
    return s.lower()


def tokenize(text):
    """[(start, end, surface, normalized)]"""
    out = []
    for m in TOKEN_RE.finditer(text):
        out.append((m.start(), m.end(), m.group(), norm(m.group())))
    return out


def _stem_variants(stem):
    v = [stem]
    # o'zak oxiridagi tovush almashinuvi: k~g (kasallik/kasalligi), q~g' (og'riq/og'rig'i)
    if stem.endswith("g'"):
        v.append(stem[:-2] + "q")
    elif stem.endswith("q"):
        v.append(stem[:-1] + "g'")
    elif stem.endswith("g"):
        v.append(stem[:-1] + "k")
    elif stem.endswith("k"):
        v.append(stem[:-1] + "g")
    return v


def stem_match(tok_norm, stem, exact=False):
    if tok_norm == stem:
        return True
    if exact:
        return False
    if len(stem) < 3:
        return False
    for st in _stem_variants(stem):
        if tok_norm == st or (tok_norm.startswith(st) and SUF_RE.match(tok_norm[len(st):]) is not None):
            return True
    return False


def gap_ok(text, end, start):
    """Ikki token orasida faqat bo'sh joy bo'lsa, ular bitta obyektga birlasha oladi."""
    g = text[end:start]
    return g != "" and g.strip(" \u00a0") == "" if start > end else False
