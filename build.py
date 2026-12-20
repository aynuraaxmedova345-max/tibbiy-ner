"""Build a weakly annotated Uzbek medical corpus from the source Parquet."""
import argparse
import collections
import csv
import hashlib
import html
import json
import re
import unicodedata
from pathlib import Path

import pyarrow.parquet as pq

SOURCE = "uzinfocom/wikidata_articles_uz"
REVISION = "1f8bb035335036301a45fec3872d2d67a3c900f6"
LEXICON = {
    "DISEASE": "qandli diabet|diabet|gipertoniya|gipertenziya|ateroskleroz|miokard infarkti|infarkt|insult|aritmiya|stenokardiya|yurak yetishmovchiligi|bronxial astma|astma|pnevmoniya|bronxit|sil kasalligi|tuberkulyoz|gripp|qizamiq|qizilcha|koʻkyoʻtal|suvchechak|chechak|vabo|oʻlat|bezgak|gepatit|meningit|ensefalit|poliomiyelit|difteriya|qoqshol|quturish|OITS|COVID-19|anemiya|kamqonlik|leykemiya|limfoma|saraton|rak|melanoma|karsinoma|osteoporoz|artrit|artroz|podagra|revmatizm|skolioz|osteoxondroz|gastrit|appenditsit|pankreatit|kolit|tsirroz|sirroz|xoletsistit|nefrit|pielonefrit|sistit|buyrak yetishmovchiligi|psoriaz|dermatit|ekzema|allergiya|glaukoma|katarakta|konʼyunktivit|miopiya|astigmatizm|karies|gingivit|stomatit|otit|sinusit|rinit|tonzillit|epilepsiya|migren|autizm|depressiya|shizofreniya|demensiya|Altsgeymer kasalligi|Parkinson kasalligi|Daun sindromi|bepushtlik|endometrioz|semizlik|gipotireoz|gipertireoz",
    "SYMPTOM": "bosh ogʻrigʻi|qorin ogʻrigʻi|koʻkrak ogʻrigʻi|tomoq ogʻrigʻi|koʻngil aynishi|nafas qisilishi|bosh aylanishi|qusish|isitma|yoʻtal|diareya|ich ketishi|ich qotishi|toshma|holsizlik|sargʻayish|qon ketishi|shish|ogʻriq",
    "MEDICINE": "paratsetamol|ibuprofen|aspirin|atsetilsalitsil kislota|amoksitsillin|penitsillin|ampitsillin|azitromitsin|seftriakson|tetratsiklin|streptomitsin|metformin|insulin|atropin|lidokain|novokain|morfin|kodein|diazepam|omeprazol|diklofenak|metronidazol|geparin|varfarin|adrenalin|nitroglitserin|prednizolon|deksametazon|antibiotik|antiseptik",
    "PROCEDURE": "jarrohlik amaliyoti|jarrohlik operatsiyasi|kimyoterapiya|radioterapiya|nur terapiyasi|gemodializ|dializ|transplantatsiya|qon quyish|emlash|vaksinatsiya|reanimatsiya|fizioterapiya|anesteziya|laparoskopiya|angioplastika|mastektomiya|amputatsiya",
    "TEST": "qon tahlili|siydik tahlili|biopsiya|rentgenografiya|elektrokardiografiya|elektrokardiogramma|elektroensefalografiya|kompyuter tomografiyasi|magnit-rezonans tomografiya|ultratovush tekshiruvi|endoskopiya|gastroskopiya|kolonoskopiya|mammografiya|angiografiya|EKG|MRT|PCR|PZR",
    "ANATOMY": "yurak|miokard|aorta|arteriya|vena|oʻpka|bronx|traxeya|halqum|hiqildoq|qiziloʻngach|oshqozon|meʼda|jigar|oʻt pufagi|oshqozon osti bezi|ichak|yoʻgʻon ichak|ingichka ichak|buyrak|siydik pufagi|bachadon|tuxumdon|qalqonsimon bez|gipofiz|miya|bosh miya|orqa miya|retina|toʻr parda|shox parda|quloq pardasi|limfa tuguni|suyak iligi|taloq",
}
TOPICS = {
    "teri_kasalliklari": "dermatit|dermatolog|psoriaz|ekzema|atopik|teri kasalligi",
    "yurak_qon_tomir": "yurak|qon tomir|kardiolog|gipertoni|ateroskleroz|infarkt|aritmi|insult|stenokard|aorta",
    "yuqumli_kasalliklar": "infek[st]siya|infeksiya|yuqumli|virusli|bakterial|gepatit|gripp|qizamiq|bezgak|quturish|tuberkulyoz|oits|covid|vabo|vaksin|emlash",
    "onkologiya": "onkolog|saraton|karsinoma|leykemiya|limfoma|melanoma|kimyoterapiya|xavfli oʻsma",
    "asab_va_ruhiy_salomatlik": "nevrolog|psixiat|epilepsiya|migren|autizm|depressiya|shizofreniya|demensiya|parkinson|altsgeymer|asab tizimi|bosh miya",
    "nafas_olish": "oʻpka|nafas olish|bronx|pnevmoniya|astma|traxeya",
    "hazm_va_endokrinologiya": "oshqozon|meʼda|ichak|gastrit|jigar|sirroz|pankreatit|diabet|endokrin|qalqonsimon|insulin|metabol",
    "jarrohlik_va_diagnostika": "jarrohlik|xirurg|tashxis|diagnostik|biopsiya|tomografiya|endoskopiya|anesteziya",
    "dori_va_davolash": "farmakolog|antibiotik|preparat|paratsetamol|ibuprofen|penitsillin|terapiya|dori vosita",
}
WORD = re.compile(r"[^\W\d_]+(?:[ʻʼ'’-][^\W\d_]+)*", re.UNICODE)
APOSTROPHES = str.maketrans({c: "'" for c in "ʻʼ‘’`´"})
SUFFIX = r"(?:lar(?:i(?:ning|ni|ga|da|dan)?|ning|ni|ga|da|dan)?|ning|ni|ga|ka|qa|dan|da|si(?:ning|ni|ga|da|dan)?|i(?:ning|ni|ga|da|dan)?)?"
TERMS = {term.lower().translate(APOSTROPHES): label
         for label, values in LEXICON.items() for term in values.split("|")}
MATCH = re.compile(r"(?<!\w)(?P<term>" + "|".join(
    map(re.escape, sorted(TERMS, key=len, reverse=True))) + ")" + SUFFIX + r"(?!\w)", re.I)
SIGNAL = re.compile(r"\b(?:kasallik\w*|tibbiy\w*|bemor\w*|davola\w*|tashxis\w*|shifokor\w*|jarrohlik\w*|patolog\w*|farmakolog\w*|klinika\w*|infeksiya\w*|sindrom\w*)\b", re.I)
TOPIC_PATTERNS = {k: re.compile(v, re.I) for k, v in TOPICS.items()}
NOISE = re.compile(r"(?im)^\s*(?:manbalar|adabiyotlar|havolalar|tashqi havolalar|izohlar|foydalanilgan adabiyotlar|yana qarang|shuningdek qarang|references|external links)\s*[:.]?\s*$")
FOOTNOTE = re.compile(r"\[\s*\d+(?:\s*[,–-]\s*\d+)*\s*\]")
URL = re.compile(r"https?://[^\s<>]+")
MARKUP = re.compile(r"</?(?:ref|br|div|span|p|sup|sub|small|gallery)\b[^>]*>", re.I)
REDIRECT = re.compile(r"^\s*#\s*(?:redirect|yoʻnaltir|перенаправ)", re.I)


def clean(raw):
    text = unicodedata.normalize("NFC", html.unescape(raw))
    text = "".join(c for c in text if unicodedata.category(c) not in {"Cc", "Cf"} or c in "\n\r\t")
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = NOISE.split(text, maxsplit=1)[0]
    text = re.sub(r"<ref\b[^>]*>.*?</ref>", "", text, flags=re.I | re.S)
    text = re.sub(r"<ref\b[^>]*/>", "", text, flags=re.I)
    text = re.sub(r"\[\[(?:[^\[\]|]+\|)?([^\[\]]+)\]\]", r"\1", text)
    text = MARKUP.sub(" ", FOOTNOTE.sub("", URL.sub("", text)))
    text = "\n".join(re.sub(r"[^\S\n]+", " ", line).strip() for line in text.split("\n"))
    return re.sub(r"\n{3,}", "\n\n", text).strip()


def entities(text):
    for match in MATCH.finditer(text.translate(APOSTROPHES)):
        term = match.group("term").lower()
        if term in {"oits", "mrt", "pcr", "pzr", "ekg"} and not text[match.start():match.end("term")].isupper():
            continue
        start, end = match.span()
        yield {"start": start, "end": end, "label": TERMS[term], "text": text[start:end]}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("parquet")
    parser.add_argument("--target", type=int, default=500_000)
    parser.add_argument("--output", type=Path, default=Path("corpus"))
    args = parser.parse_args()
    out = args.output
    out.mkdir(parents=True, exist_ok=True)
    candidates = []
    audit = collections.Counter()
    hashes = set()
    for batch in pq.ParquetFile(args.parquet).iter_batches(batch_size=2048):
        for row in batch.to_pylist():
            audit["source_rows"] += 1
            title, raw = row["title"] or "", row["text"] or ""
            if title.casefold() in {"qalay oʻlati", "sil kasalligi kulbasi"}:
                audit["manual_exclusions"] += 1
                continue
            lead = raw[:1100]
            title_entities = list(entities(title))
            lead_entities = list(entities(lead))
            strong = {item["text"].lower() for item in lead_entities if item["label"] not in {"ANATOMY", "SYMPTOM"}}
            signals = {m.group().lower() for m in SIGNAL.finditer(lead)}
            if REDIRECT.search(raw) or not (any(e["label"] not in {"ANATOMY", "SYMPTOM"} for e in title_entities)
                or (signals and strong) or len(signals) >= 3 or len(strong) >= 2):
                continue
            audit["candidate_rows"] += 1
            for name, pattern in [("reference_sections", NOISE), ("inline_citations", FOOTNOTE), ("urls", URL), ("html_tags", MARKUP)]:
                audit[name] += bool(pattern.search(raw))
            text = clean(raw)
            words = len(WORD.findall(text))
            if words < 60:
                continue
            digest = hashlib.sha256(text.casefold().encode()).hexdigest()
            if digest in hashes:
                audit["exact_duplicates"] += 1
                continue
            hashes.add(digest)
            scores = {k: 5 * len(p.findall(title)) + len(p.findall(text[:1500]))
                      for k, p in TOPIC_PATTERNS.items()}
            topic = max(scores, key=scores.get) if max(scores.values()) else "umumiy_tibbiyot"
            score = 8 * bool(title_entities) + 2 * min(len(strong), 5) + min(len(signals), 6)
            candidates.append((score, row["id"], words, title, row["url"], topic, text, digest, raw != text))
    candidates.sort(key=lambda item: (-item[0], item[1]))
    selected = []
    total = 0
    for item in candidates:
        if abs(args.target - total - item[2]) < abs(args.target - total):
            selected.append(item)
            total += item[2]
        if total == args.target:
            break
    topics = collections.defaultdict(list)
    labels = collections.Counter()
    metadata = []
    for _, source_id, words, title, url, topic, text, digest, changed in selected:
        spans = list(entities(text))
        assert all(text[e["start"]:e["end"]] == e["text"] for e in spans)
        assert all(a["end"] <= b["start"] for a,b in zip(spans, spans[1:]))
        labels.update(e["label"] for e in spans)
        meta = dict(id=f"uzwiki-{source_id}", source_id=source_id, title=title, url=url,
                    topic=topic, language="uz", source_dataset=SOURCE, source_revision=REVISION,
                    word_count=words, utf8_bytes=len(text.encode()), text_hash=digest,
                    cleaned=changed, entity_count=len(spans), annotation="dictionary_weak")
        metadata.append(meta)
        topics[topic].append(dict(meta, text=text, entities=spans))
    for topic, docs in topics.items():
        with (out / f"{topic}.jsonl").open("w", encoding="utf-8") as file:
            for doc in docs:
                file.write(json.dumps(doc, ensure_ascii=False) + "\n")
    with (out / "metadata.csv").open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=list(metadata[0]))
        writer.writeheader()
        writer.writerows(metadata)
    stats = dict(documents=len(selected), words=total, bytes=sum(x["utf8_bytes"] for x in metadata),
                 changed_documents=sum(x["cleaned"] for x in metadata), entities=dict(labels), audit=dict(audit),
                 topics={k: dict(documents=len(v), words=sum(x["word_count"] for x in v)) for k,v in sorted(topics.items())})
    (out / "stats.json").write_text(json.dumps(stats, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(stats, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
