"""Tibbiy korpus uchun kontekstga asoslangan NER annotator (tegset v1.0).

Usul: korpusni o'qish asosida tuzilgan lug'at (med_lexicon.txt) + o'zbek qo'shimchalarini
tanish + kontekst qoidalari (insulin, adrenalin, koronavirus, qovoq, "ko'zda tutilgan" va h.k.)
+ birikma qoidalari (ANATOMY + "saratoni" -> DISEASE va h.k.).
Aniq hal qilib bo'lmaydigan holatlar teglanmaydi va tekshiruv ro'yxatiga yoziladi.
Bu AI tomonidan yaratilgan annotatsiya; mustaqil ekspert tomonidan tasdiqlanmagan.
"""
import os, re, json
from nercore import tokenize, stem_match, gap_ok, norm, _stem_variants

HERE = os.path.dirname(os.path.abspath(__file__))
LABELS = ["DISEASE", "SYMPTOM", "MEDICINE", "ANATOMY", "PROCEDURE", "TEST"]
TAGSET_VERSION = "tibbiy-v1.0"


def load_lexicon(path=os.path.join(HERE, "med_lexicon.txt")):
    entries = []  # (words[list of (stem, mode)], label)
    label = None
    for line in open(path, encoding="utf-8"):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        m = re.match(r"\[(\w+)\]$", line)
        if m:
            label = m.group(1)
            assert label in LABELS, label
            continue
        for term in line.split(";"):
            term = term.strip()
            if not term:
                continue
            words = []
            for w in term.split():
                if w.startswith("~"):
                    words.append((w[1:], "case"))
                elif w.startswith("="):
                    words.append((norm(w[1:]), "exact"))
                else:
                    words.append((norm(w), "stem"))
            entries.append((words, label))
    return entries


ENTRIES = load_lexicon()
FIRST = {}       # stem -> [entry]
CASEFIRST = {}   # surface -> [entry]
for e in ENTRIES:
    w0, mode = e[0][0]
    if mode == "case":
        CASEFIRST.setdefault(w0, []).append(e)
    else:
        for v in _stem_variants(w0):
            FIRST.setdefault(v, []).append(e)
for d in (FIRST, CASEFIRST):
    for k in d:
        d[k].sort(key=lambda e: -len(e[0]))


def word_ok(tok, w):
    stem, mode = w
    if mode == "case":
        return tok[2] == stem or (tok[2].startswith(stem) and re.fullmatch(r"(-?(?:ning|ni|ga|da|dan|dagi|lar|larda|larni|ni))?", tok[2][len(stem):]) is not None)
    if mode == "exact":
        return tok[3] == stem
    return stem_match(tok[3], stem)


def candidates_at(toks, i, text):
    tok = toks[i]
    cands = []
    keys = set()
    tn = tok[3]
    for L in range(3, len(tn) + 1):
        keys.add(tn[:L])
    for k in keys:
        for e in FIRST.get(k, []):
            cands.append(e)
    for k, es in CASEFIRST.items():
        if tok[2].startswith(k):
            cands.extend(es)
    best = None
    for words, label in cands:
        n = len(words)
        if i + n > len(toks):
            continue
        ok = True
        for j, w in enumerate(words):
            if j > 0 and not gap_ok(text, toks[i + j - 1][1], toks[i + j][0]):
                ok = False
                break
            if not word_ok(toks[i + j], w):
                ok = False
                break
        if ok and (best is None or n > best[0]):
            best = (n, label)
    return best


# ---- kontekst qoidalari -------------------------------------------------------------
def window(toks, i, n=5):
    lo, hi = max(0, i - n), min(len(toks), i + n + 1)
    return [toks[k][3] for k in range(lo, hi) if k != i]


def score(toks, i, stems, n):
    """Kontekst belgilarining masofaga qarab tortilgan yig'indisi (yaqin so'z kuchliroq)."""
    sc = 0.0
    for k in range(max(0, i - n), min(len(toks), i + n + 1)):
        if k == i:
            continue
        w = toks[k][3]
        if any(w.startswith(st) for st in stems):
            sc += 1.0 / abs(k - i)
    return sc


def has(ws, stems):
    return any(w.startswith(s) for w in ws for s in stems)


INSULIN_DRUG = ["ishlat", "majmua", "peroral", "qand pasaytiruvchi", "terapiya", "inyek", "in'ek", "in'yek", "inʼyek", "yubor", "doza", "preparat", "pompa", "birlik", "shprits",
                "ukol", "buyuril", "buyur", "tayinla", "analog", "bolyus", "ultraqisqa", "flakon", "kartrij", "qalam", "qabul", "birlik/ml", "rejim", "glargin", "detemir", "lispro", "aspart", "qo'lla", "kiritil", "kiritish",
                "davola", "ekzogen", "inson insulini", "uzoq ta'sir", "qisqa ta'sir", "o'rtacha ta'sir"]
INSULIN_HORMONE = ["qon", "qondagi", "plazma", "miqdori", "gormon", "ishlab", "sekretsiya", "sekresiya", "ajral", "rezistent", "sezgir", "qarshilig", "qarshilik",
                   "yetishmov", "etishmov", "tanqis", "beta", "hujayra", "endogen", "retseptor", "sintez", "giperinsulin",
                   "darajasi", "konsentratsiya", "kontsentratsiya", "ta'sirida", "bog'liq", "faolligi", "signal"]
ADREN_HORMONE = ["gormon", "buyrak", "ajral", "ishlab", "stress", "simpatik", "sekretsiya", "mediator", "katexolamin"]
ADREN_DRUG = ["yubor", "eritma", "doza", "in'ek", "inyek", "anestetik", "lidokain", "novokain", "bilan birga", "qo'shil", "qo'lla", "preparat", "ampula"]
CORONA_DISEASE = ["infeksiya", "infektsiya", "kasallig", "pandemiya", "epidemiya", "holat", "tashxis", "bemor", "kasallan"]


MED_STEMS = None


def near_medicine(toks, i, n=4):
    """Yaqin atrofda boshqa dori nomi bo'lsa (sanab o'tish konteksti) True."""
    global MED_STEMS
    if MED_STEMS is None:
        MED_STEMS = {w[0][0] for w, lab in ENTRIES if lab == "MEDICINE" and len(w) == 1 and w[0][1] == "stem"
                     and not w[0][0].startswith(("insulin", "adrenalin", "vaksina", "zardob"))}
    for k in range(max(0, i - n), min(len(toks), i + n + 1)):
        if k == i:
            continue
        tn = toks[k][3]
        for L in range(4, len(tn) + 1):
            if tn[:L] in MED_STEMS and stem_match(tn, tn[:L]):
                return True
    return False


def resolve_ambiguous(toks, i, text):
    """(label or None, review_reason or None) - noaniq so'zlar uchun."""
    t = toks[i][3]
    if t.startswith("insulin") and stem_match(t, "insulin"):
        if t.startswith("insulinlar"):
            return "MEDICINE", None  # insulin turlari/preparatlari
        d = score(toks, i, INSULIN_DRUG, 6) + (1.0 if near_medicine(toks, i) else 0)
        h = score(toks, i, INSULIN_HORMONE, 6)
        joined = " ".join(window(toks, i, 6))
        if any(c in joined for c in ("uzoq ta'sir", "qisqa ta'sir", "diabetga qarshi")):
            d += 1.0
        if d > 0 and d >= 1.5 * h:
            return "MEDICINE", None
        if h > 0 and h >= 1.5 * d:
            return None, None
        return None, "insulin: dori (MEDICINE) yoki tabiiy gormon ma'nosi kontekstdan aniq emas"
    if (t.startswith("adrenalin") and stem_match(t, "adrenalin")) or (t.startswith("noradrenalin") and stem_match(t, "noradrenalin")):
        d = score(toks, i, ADREN_DRUG, 5) + (1.0 if near_medicine(toks, i) else 0)
        h = score(toks, i, ADREN_HORMONE, 5)
        if d > 0 and d >= 1.5 * h:
            return "MEDICINE", None
        if h > 0 and h >= 1.5 * d:
            return None, None
        return None, "adrenalin: dori yoki tabiiy gormon/mediator ma'nosi aniq emas"
    if t.startswith("interferon") and stem_match(t, "interferon"):
        ws = window(toks, i, 5)
        if has(ws, ["davola", "terapiya", "preparat", "qo'lla", "yubor", "buyur", "ribavirin", "doza", "kombinatsiya"]):
            return "MEDICINE", None
        return None, "interferon: dori yoki organizm oqsili ma'nosi aniq emas"
    if t.startswith("immunoglobulin") and stem_match(t, "immunoglobulin"):
        ws = window(toks, i, 5)
        if has(ws, ["yubor", "preparat", "doza", "davola", "qo'lla", "kiritil"]):
            return "MEDICINE", None
        return None, None
    if t.startswith("koronavirus") and stem_match(t, "koronavirus"):
        nxt = toks[i + 1][3] if i + 1 < len(toks) and gap_ok(text, toks[i][1], toks[i + 1][0]) else ""
        if any(nxt.startswith(s) for s in CORONA_DISEASE):
            return "DISEASE", None
        return None, None  # virus ma'nosi: PATHOGEN taklifiga kiradi (tegset_proposals.md)
    if t.startswith("qovo"):
        if stem_match(t, "qovoq") or stem_match(t, "qovog'"):
            ws = window(toks, i, 10)
            if has(ws, ["ko'z", "kon'yunktiv", "konyuktiv", "blefar", "kiprik", "ptoz", "qorachiq", "shox", "shilliq", "blenorey", "gonokok", "ustki", "pastki"]):
                return "ANATOMY", None
            if has(ws, ["ovqat", "sabzavot", "pishir", "taom", "meva", "sut", "bo'tqa", "parhez"]):
                return None, None
            return None, "qovoq: ko'z qovog'i (ANATOMY) yoki sabzavot ma'nosi aniq emas"
    return "NA", None


AMBIG_PREFIX = ("insulin", "adrenalin", "noradrenalin", "interferon", "immunoglobulin", "koronavirus", "qovo")

# ---- birikma qoidalari --------------------------------------------------------------
DIS_HEADS = ["kasallig", "kasallik", "saraton", "rak", "yallig'lanish", "yetishmovchilig", "etishmovchilig", "infarkt", "o'sma",
             "o'simta", "yara", "sirroz", "sil", "tuberkulyoz", "abssess", "emboliya", "anevrizma", "stenoz", "tosh", "shikastlanish",
             "jarohat", "sinish", "infeksiya", "infektsiya", "fibroz", "gipertrofiya", "distrofiya", "kista", "polip", "karsinoma",
             "adenokarsinoma", "zararlanish", "torayish", "kengayish", "yorilish", "teshilish", "falaj", "nuqson", "travma", "tromboz",
             "limfoma", "melanoma", "sarkoma", "gangrena", "nekroz", "metastaz", "atrofiya", "displaziya", "giperplaziya", "gipoplaziya", "aplaziya", "ishemiya", "spazm", "emfizema", "diseksiya"]
SYM_HEADS = ["og'rig'", "og'riq", "og'rish", "shish", "qichish", "qizarish", "kattalashish", "kattalashuv", "sanchig'", "sanchiq",
             "qon ketish", "qotish", "tortishish", "uvishish"]
TEST_HEADS = ["biopsiya", "rentgen", "rentgenografiya", "rentgenogramma", "tomografiya", "angiografiya", "angiogramma", "ultratovush",
              "tekshiruv", "punksiya", "skanerlash", "urografiya", "ssintigrafiya", "endoskopiya", "tasvir"]
PROC_HEADS = ["transplantatsiya", "transplantasiya", "rezeksiya", "rezektsiya", "amputatsiya", "operatsiya", "kateterizatsiya",
              "sanatsiya", "drenaj", "plastika", "ko'chirib", "shuntlash", "stentlash", "olib tashlash"]
ANAT_HEADS = ["yoy", "sinus", "ildiz", "segment", "bo'lag", "bo'lak", "devor", "to'qima", "hujayra", "parda", "qavat", "bo'shlig'", "bo'shliq", "tolasi", "tola", "kanal", "teshig", "ildiz", "qobig'", "po'stlog'"]
HEADS = [(h, "ANATOMY") for h in ANAT_HEADS] + [(h, "DISEASE") for h in DIS_HEADS] + [(h, "SYMPTOM") for h in SYM_HEADS] + [(h, "TEST") for h in TEST_HEADS] + [(h, "PROCEDURE") for h in PROC_HEADS]
HEADS.sort(key=lambda x: -len(x[0]))

DIS_MODS = {"o'tkir", "surunkali", "atipik", "birlamchi", "ikkilamchi", "tug'ma", "irsiy", "allergik", "virusli", "bakterial",
            "yiringli", "ishemik", "gemorragik", "xavfli", "xavfsiz", "2-tip", "1-tip", "1-toifa", "2-toifa", "1-toifali", "2-toifali", "i-tip", "ii-tip", "1-turdagi", "2-turdagi",
            "metastatik", "invaziv", "yuvenil", "diffuz", "o'choqli", "kataral", "septik", "idiopatik", "autoimmun", "reaktiv", "revmatik", "toksik",
            "tarqoq", "yengil", "og'ir", "zararli"}
DIS_MODS_SAFE = DIS_MODS - {"yengil", "og'ir", "zararli", "xavfsiz"}   # "og'ir/yengil" darajani bildiradi, nomga kirmaydi
EXT_DIS = ["kasallig", "kasallik", "sindrom", "infeksiya", "infektsiya", "xastalig"]
SYN_STOP = {"bu", "shu", "ushbu", "mazkur", "bir", "har", "klinik", "turli", "boshqa", "bunday", "shunday", "ma'lum", "quyidagi",
            "asosiy", "ushbu", "yangi", "o'xshash", "ko'p", "barcha", "kam", "ayrim", "ba'zi", "hamma", "u", "va", "yoki", "bilan",
            "kabi", "deb", "ham", "uning", "ularning", "bunda", "esa", "oldingi", "keyingi", "o'z", "bir-biriga"}


ANAT_STEMS = sorted({w[0][0] for w, lab in ENTRIES if lab == "ANATOMY"} | {w[-1][0] for w, lab in ENTRIES if lab == "ANATOMY"}, key=len, reverse=True)


def anat_case_suffix(tn):
    """A'zo nomi tushum/jo'nalish/o'rin/chiqish kelishigida bo'lsa True."""
    for st in ANAT_STEMS:
        if tn.startswith(st):
            r = tn[len(st):]
            return re.search(r"(ni|ga|ka|qa|da|dan)$", r) is not None
    return False


EPONYMS = {"reiter", "reyter", "lyme", "rett", "daun", "down", "martin-bell", "gardner", "peutz-jegers", "peutz-jeghers", "linch", "lynch", "muir-torre",
           "kron", "parkinson", "altsgeymer", "alzheimer", "addison", "kushing", "itsenko-kushing", "bexterev", "kanner", "asperger",
           "turett", "tourette", "gien-barre", "guillain-barre", "reye", "marfan", "shegren", "sjogren", "reyno", "raynaud", "xojkin",
           "hodgkin", "kaposi", "charga-strauss", "churg-strauss", "genoch-schönlein", "kavasaki", "kawasaki", "vilson", "wilson",
           "graves", "bazedov", "xashimoto", "hashimoto", "konn", "conn", "zollinger-ellison", "menyer", "meniere", "pikvik", "vernik",
           "korsakov", "tay-saks", "gaucher", "niemann-pick", "fabry", "pompe", "bruton", "di-jorj", "digeorge", "klaynfelter",
           "klinefelter", "terner", "turner", "edvards", "patau", "prader-villi", "angelman", "lesch-nyhan", "alport", "fanconi"}


POSS_RE = re.compile(r"^(?:lar)?(?:i|si|lari)(?:ning|ni|ga|da|dan|dagi|gacha|dir)?$")


def head_label(tok):
    """Bosh so'z izofa (egalik) shaklida bo'lishi kerak: "o'pka saratoni", "buyrak kasalliklari"."""
    tn = tok[3]
    for h, lab in HEADS:
        if " " in h:
            continue
        for st in _stem_variants(h):
            if tn.startswith(st) and stem_match(tn, st) and POSS_RE.match(tn[len(st):]):
                return lab
        if tn.startswith(h) and lab == "DISEASE" and h in ("kasallig",) and stem_match(tn, h):
            return lab
    # tanlangan egalik shakllari (og'rig'i, yuragi ...)
    return None


def sentence_initial(text, start):
    j = start - 1
    while j >= 0 and text[j] in " \t\u00a0\"'«“(":
        j -= 1
    return j < 0 or text[j] in ".!?\n:;"


def annotate(text, title=None):
    toks = tokenize(text)
    n = len(toks)
    spans = []   # [tok_i, tok_j(exclusive), label, flags]
    review = []
    i = 0
    while i < n:
        t = toks[i]
        if t[3].startswith(AMBIG_PREFIX):
            lab, why = resolve_ambiguous(toks, i, text)
            if lab != "NA":
                if why:
                    review.append({"start": t[0], "end": t[1], "text": t[2], "candidate_labels": ["MEDICINE" if not t[3].startswith(("qovo", "koronavirus")) else ("ANATOMY" if t[3].startswith("qovo") else "DISEASE"), "O"], "reason": why, "decision": "teglanmadi"})
                if lab:
                    # ko'p so'zli lug'at mosligi ustun ("koronavirus infeksiyasi", "insulin preparatlari")
                    best = candidates_at(toks, i, text)
                    if best and best[0] > 1:
                        spans.append([i, i + best[0], best[1], set()])
                        i += best[0]
                        continue
                    spans.append([i, i + 1, lab, set()])
                    i += 1
                    continue
                best = candidates_at(toks, i, text)
                if best and best[0] > 1:
                    spans.append([i, i + best[0], best[1], set()])
                    i += best[0]
                    continue
                i += 1
                continue
        best = candidates_at(toks, i, text)
        if best:
            nlen, lab = best
            # kontekst istisnolari
            if lab == "ANATOMY" and nlen == 1 and stem_match(t[3], "ko'z") and i + 1 < n and toks[i + 1][3].startswith(("tut", "tashlan", "kechir", "yum")):
                i += 1
                continue
            if lab == "PROCEDURE" and nlen == 1 and t[3].startswith("reanimatsiya") and i + 1 < n and toks[i + 1][3].startswith(("bo'lim", "markaz", "xona")):
                i += 1
                continue
            if lab == "TEST" and nlen == 1 and t[3].startswith("rentgen") and i + 1 < n and toks[i + 1][3].startswith(("nur",)):
                i += 1
                continue
            spans.append([i, i + nlen, lab, set()])
            i += nlen
        else:
            i += 1

    # 1) ANATOMY + bosh so'z -> DISEASE/SYMPTOM/TEST/PROCEDURE ("o'pka saratoni", "buyrak biopsiyasi")
    changed = True
    while changed:
        changed = False
        for s in spans:
            if s[2] != "ANATOMY":
                continue
            j = s[1]
            if anat_case_suffix(toks[j - 1][3]):
                continue  # vosita/tushum kelishigidagi a'zo fe'l birikmasiga tegishli ("yuraklarni transplantatsiya qilish")
            if j < n and gap_ok(text, toks[j - 1][1], toks[j][0]):
                nxt = [x for x in spans if x[0] == j]
                hl = head_label(toks[j])
                two = None
                if j + 1 < n and toks[j][3].startswith("ultratovush") and toks[j + 1][3].startswith("tekshiruv"):
                    two = "TEST"
                if j + 1 < n and toks[j][3].startswith("qon") and toks[j + 1][3].startswith("ketish") and gap_ok(text, toks[j][1], toks[j + 1][0]):
                    two = "SYMPTOM"
                if j + 1 < n and toks[j][3].startswith("olib") and re.match(r"tashlash", toks[j + 1][3]):
                    two = "PROCEDURE"
                if two:
                    for x in nxt:
                        spans.remove(x)
                    s[1] = j + 2
                    s[2] = two
                    s[3].add("birikma")
                    changed = True
                    break
                if hl:
                    if nxt:
                        x = nxt[0]
                        if x[2] in (hl, "DISEASE", "SYMPTOM", "TEST", "PROCEDURE") and x[1] - x[0] == 1:
                            spans.remove(x)
                        elif x[2] == "ANATOMY":
                            continue
                        else:
                            continue
                    s[1] = j + 1
                    s[2] = hl
                    s[3].add("birikma")
                    changed = True
                    break
            # ANATOMY + ANATOMY birikmasi ("buyrak arteriyalari" lug'atda bo'lmasa)
            nxt = [x for x in spans if x[0] == j and x[2] == "ANATOMY"]
            if nxt and gap_ok(text, toks[j - 1][1], toks[j][0]) and s[1] - s[0] + nxt[0][1] - nxt[0][0] <= 4:
                x = nxt[0]
                spans.remove(x)
                s[1] = x[1]
                s[3].add("birikma")
                changed = True
                break

    spans.sort()
    # 1a) gepatit + harf ("Gepatit C", "gepatit B ning", "Gepatit Adan")
    for s in spans:
        if s[2] == "DISEASE" and toks[s[1] - 1][3].startswith("gepatit") and s[1] < n and gap_ok(text, toks[s[1] - 1][1], toks[s[1]][0]):
            nx = toks[s[1]][2]
            if re.fullmatch(r"[A-EG](?:ga|ni|ning|da|dan|dir)?", nx) and not any(x[0] == s[1] for x in spans):
                s[1] += 1
    # 1c) appendiks/ko'richak + o'simta -> a'zo (chuvalchangsimon o'simta)
    for s in spans:
        if s[1] - s[0] == 2 and s[2] == "DISEASE" and toks[s[0]][3].startswith(("appendiks", "ko'richak")) and toks[s[0] + 1][3].startswith("o'simta"):
            s[2] = "ANATOMY"
    # 1b) kasallik nomi + "virusi/tayoqchasi/qo'zg'atuvchisi" -> qo'zg'atuvchi ma'nosi (v1.0 da toifa yo'q, PATHOGEN taklifi)
    for s in list(spans):
        if s[2] == "DISEASE" and s[1] < n and gap_ok(text, toks[s[1] - 1][1], toks[s[1]][0]):
            nx = toks[s[1]][3]
            if nx.startswith(("virus", "tayoqcha", "qo'zg'atuvchi", "bakteriya", "mikrob", "shtamm", "plazmodiy", "patogen")):
                spans.remove(s)
    # 2) DISEASE + "kasalligi/sindromi/infeksiyasi" kengaytmasi
    for s in spans:
        if s[2] == "DISEASE":
            j = s[1]
            if j < n and gap_ok(text, toks[j - 1][1], toks[j][0]) and not any(x[0] == j for x in spans):
                if any(toks[j][3].startswith(h) for h in EXT_DIS):
                    s[1] = j + 1
    # 3) aniqlovchi so'zlar (o'tkir, surunkali, 2-tip ...) DISEASE nomiga kiradi
    occupied = set()
    for s in spans:
        occupied.update(range(s[0], s[1]))
    for s in spans:
        if s[2] == "DISEASE":
            k = s[0] - 1
            while k >= 0 and k not in occupied and toks[k][3] in DIS_MODS_SAFE and gap_ok(text, toks[k][1], toks[k + 1][0]):
                occupied.add(k)
                s[0] = k
                k -= 1
    # 3b) gistologik/tur aniqlovchilari: "anaplastik saraton", "adenoskuamoz karsinoma", "eozinofil gastroenterit",
    #     "surunkali antral gastrit", "gigant hujayrali o'pka saratoni"
    TYPE_HEADS = ("saraton", "karsinoma", "adenokarsinoma", "sarkoma", "limfoma", "leykemiya", "leykoz", "gastrit", "kolit",
                  "pnevmoniya", "gastroenterit", "artrit", "dermatit", "nefrit", "anemiya", "meningit", "ensefalit", "melanoma",
                  "o'sma", "o'simta", "pankreatit", "bronxit", "rinit", "kon'yunktivit")
    TYPE_STOP = {"yangi", "ko'p", "kam", "har", "eng", "juda", "boshqa", "bunday", "ushbu", "shu", "bu", "tarixi", "turli", "prognoz",
                 "diagnoz", "tashxis", "qaysi", "bemorlarning", "simptomlari", "belgilari", "ayrim", "tipik", "klinik", "umumiy", "asosiy",
                 "ko'pchilik", "dastlabki", "oxirgi", "xalqaro", "jahon", "milliy", "har", "real", "potensial", "potentsial", "individual",
                 "lokal", "global", "aktual", "normal", "standart", "oddiy", "tibbiy", "rasmiy", "tabiiy", "ijtimoiy", "jismoniy"}
    TYPE_ADJ = re.compile(r"[a-z'ʻ\-]{4,}(?:ik|oz|al|ar|tik|iy|ral|lyar|fil|oid|ozli|li)$")
    occupied = set()
    for s in spans:
        occupied.update(range(s[0], s[1]))
    for s in spans:
        if s[2] != "DISEASE":
            continue
        if not any(toks[k][3].startswith(TYPE_HEADS) for k in range(s[0], s[1])):
            continue
        k = s[0] - 1
        while k >= 0 and s[1] - k <= 6 and gap_ok(text, toks[k][1], toks[k + 1][0]):
            w = toks[k][3]
            if k in occupied:
                cell = [x for x in spans if x[0] == k and x[1] == k + 1 and x[2] == "ANATOMY" and w in ("eozinofil", "neytrofil", "bazofil")]
                if not cell:
                    break
                spans.remove(cell[0])
                s[0] = k
                k -= 1
                continue
            if w in SYN_STOP or w in TYPE_STOP or w.endswith(("lik", "lig")):
                break
            if TYPE_ADJ.fullmatch(w) or w in DIS_MODS_SAFE or w in ("gigant", "mayda", "katta", "kichik") and toks[k + 1][3].startswith("hujayrali"):
                occupied.add(k)
                s[0] = k
                k -= 1
            else:
                break
    # 4) eponim va sindrom naqshlari ("Rett sindromi", "Kron kasalligi", "nefrotik sindrom")
    occupied = set()
    for s in spans:
        occupied.update(range(s[0], s[1]))
    for j in range(n):
        if j in occupied:
            continue
        tj = toks[j][3]
        is_syn = tj.startswith("sindrom") and stem_match(tj, "sindrom")
        is_kas = (tj.startswith("kasallig") and stem_match(tj, "kasallig")) or (tj.startswith("kasalligi"))
        if not (is_syn or is_kas):
            continue
        k = j - 1
        start = None
        while k >= 0 and k not in occupied and j - k <= 3 and gap_ok(text, toks[k][1], toks[k + 1][0]):
            surf = toks[k][2]
            low = toks[k][3]
            if low in SYN_STOP or low.isdigit():
                break
            cap = surf[:1].isupper()
            if is_kas and not cap:
                break
            if is_syn and not (cap or re.search(r"(ik|al|ar|iy|oz|tik|lik|li|ozli|-[a-z']+)$", low)):
                break
            start = k
            k -= 1
        if start is not None:
            flags = {"naqsh"}
            first = toks[start][3]
            known = first in EPONYMS or ("-" in first and toks[start][2][:1].isupper())
            if sentence_initial(text, toks[start][0]) and toks[start][2][:1].isupper() and not known:
                review.append({"start": toks[start][0], "end": toks[j][1], "text": text[toks[start][0]:toks[j][1]],
                               "candidate_labels": ["DISEASE", "O"], "reason": "gap boshidagi bosh harfli so'z + kasallik/sindrom: eponim ekanligi aniq emas",
                               "decision": "teglanmadi"})
                continue
            spans.append([start, j + 1, "DISEASE", flags])
            occupied.update(range(start, j + 1))
    spans.sort()
    # 4b) TEST + "skanerlash/tekshiruvi" ("AKT skanerlash", "KT tekshiruvi")
    occ = set()
    for s in spans:
        occ.update(range(s[0], s[1]))
    for s in spans:
        if s[2] == "TEST":
            j = s[1]
            if j < n and j not in occ and gap_ok(text, toks[j - 1][1], toks[j][0]) and toks[j][3].startswith(("skanerla", "tekshiruv", "skaneri")):
                s[1] = j + 1
                occ.add(j)
    # 5) qavs ichidagi qisqartma: "kompyuter tomografiyasi (KT)"
    extra = []
    for s in spans:
        j = s[1]
        if j < n:
            a, b = toks[j - 1][1], toks[j][0]
            if text[a:b].strip() == "(" and re.fullmatch(r"[A-ZА-Я][A-ZА-Я0-9\-]{1,7}", toks[j][2]) and text[toks[j][1]:toks[j][1] + 1] == ")":
                if not any(x[0] <= j < x[1] for x in spans):
                    extra.append([j, j + 1, s[2], {"qisqartma"}])
    spans += extra
    spans.sort()
    ents = []
    # 6) maqola sarlavhasining bir harfli qisqartmasi ("P.ga" = penitsillinga, "E." = ekzema).
    #    Faqat sarlavha matnda teglangan bo'lsa; har biri tekshiruv ro'yxatiga ham yoziladi.
    abbr = []
    if title:
        tl = norm(title.split("(")[0].strip())
        tlab = None
        for s in spans:
            st, en = toks[s[0]][0], toks[s[1] - 1][1]
            if norm(text[st:en]).startswith(tl[:max(4, len(tl) - 3)]) and len(tl) >= 4:
                tlab = s[2]
                break
        if tlab and title[:1].isalpha() and title[:1].isupper():
            for m in re.finditer(r"(?<![\w.])" + re.escape(title[0]) + r"\.(?:ga|ni|ning|da|dan|lar|larning)?(?=[\s,;:)]|$)", text):
                nxt = text[m.end():m.end() + 3].lstrip()
                if nxt[:1].isupper():
                    continue  # ism-sharif bosh harfi bo'lishi mumkin
                abbr.append((m.start(), m.end(), tlab))
    for s in spans:
        st, en = toks[s[0]][0], toks[s[1] - 1][1]
        e = {"start": st, "end": en, "label": s[2], "text": text[st:en]}
        ents.append((e, s[3]))
    for a, b, lab in abbr:
        if not any(e["start"] < b and a < e["end"] for e, _ in ents):
            ents.append(({"start": a, "end": b, "label": lab, "text": text[a:b]}, {"sarlavha_qisqartmasi"}))
            review.append({"start": a, "end": b, "text": text[a:b], "candidate_labels": [lab, "O"],
                           "reason": "bir harfli qisqartma maqola sarlavhasi deb taxmin qilindi", "decision": "teglandi (" + lab + ")"})
    # ustma-ust tushishni oldini olish (xavfsizlik uchun)
    out, last = [], -1
    for e, fl in sorted(ents, key=lambda x: (x[0]["start"], -x[0]["end"])):
        if e["start"] >= last:
            out.append((e, fl))
            last = e["end"]
    return out, review


if __name__ == "__main__":
    import sys
    t = sys.argv[1]
    for e, fl in annotate(t)[0]:
        print(e, fl)
