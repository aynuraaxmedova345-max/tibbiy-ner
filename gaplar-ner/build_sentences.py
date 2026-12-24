"""Build an attributed Uzbek medical NER corpus from a pinned Wikipedia snapshot."""
import collections
import csv
import hashlib
import importlib.util
import json
import re
import sys
import unicodedata
from pathlib import Path

import pyarrow.parquet as pq

sys.dont_write_bytecode = True
OUT = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("medical", OUT.parent / "build.py")
med = importlib.util.module_from_spec(spec)
spec.loader.exec_module(med)
TARGET = 100_000

STRUCTURE = re.compile(r'https?://|\bwww\.|\[\[|\]\]|\{\{|<[^>]+>|\ufffd|\bISBN\b|^\s*(?:turkum|category|fayl|file):', re.I)
END = re.compile(r'[.!?…]+[»”"\)\]]*(?=\s|$)')
ABBR = re.compile(r'(?i)\b(?:mas|masal|sh|va h|va b|h|boshq|prof|dr|dots|mln|mlrd|y|mil|avv|taxm|qoʻsh|qarang|qar|rus|lot|ingl|yun|oʻzb)\.$|(?:\b[A-ZА-Я]\.)+$')
EXCLUDE = re.compile(r'COVID.19 pandemiyasi|choʻchqa oʻlati|itlar gepatiti|faberg|\bveterinar|hayvonlar kasalligi|hayvonlarda|itlarda|mushuklarda|qoramollarda|parrandalarda|sut sogʻish|qalay oʻlati|sil kasalligi kulbasi',re.I)
SUBJECT = re.compile(r'\b(?:tibbiyot|tibbiy|kasallik|sindrom|shifoxona|jarrohlik|tashxis|davolash|diagnostika|kasalxona|farmakologiya|patologiya|infek[st]siya|reabilitatsiya|simptom|odontologiya)\w*\b',re.I)
CONTEXT = re.compile(r'\b(?:kasallik|bemor|shifokor|shifoxona|davola|muolaja|tashxis|jarrohlik|xirurgiya|simptom|infek[st]siya|klinika|patolog|farmakolog|tibbiy|pediatr|reanimatsiya|profilaktika|epidemiolog|onkolog|psixiat|nevrolog|antibiotik|vaksina|emlash|dispanser|poliklinika)\w*\b',re.I)
CLINICAL_TITLE = re.compile(r'\b(?:oftalmologiya|dermatologiya|stomatologiya|ginekologiya|kardiologiya|nevrologiya|anatomiya|urologiya|nefrologiya|endokrinologiya|rentgenologiya|revmatologiya|gematologiya|immunologiya|travmatologiya|ortopediya|anesteziologiya|diagnostika|tibbiyot|farmakologiya|jarrohlik|terapiya|sindrom|kasallik)\b',re.I)
AMBIG = {'rak','insult','adrenalin','insulin','shish','ogʻriq','vena','toshma','depressiya'}
DRUG_USE = re.compile(r'\b(?:dori|preparat|inyek[st]siya|inʼyek[st]siya|doza|terapiya|davola\w*|yubor\w*)\b',re.I)
KEY = re.compile(r'[^\w]+')
MIXED_LATIN = re.compile(r'[A-Za-z]')
PREDICATE = re.compile(r"\b(?:boʻl\w+|hisoblan\w+|etil\w+|qilin\w+|ega|kerak|mumkin|lozim|bor|yoʻq|uchra\w+|kuzatil\w+|sabab\w*|paydo|qoʻllan\w+|oʻt\w+|boradi|xos|aytil\w+|tushunil\w+|tashkil)\b", re.I)


def spans(text):
    for entity in med.entities(text):
        token = entity['text'].casefold()
        if token.startswith(('insulin','adrenalin')) and not DRUG_USE.search(text):
            continue
        if token in {'rak','insult'} and not CONTEXT.search(text) and not re.search(r'saraton|oʻsma|miya|qon tomir',text,re.I):
            continue
        yield entity


def sentences(raw):
    for paragraph in med.clean(raw).splitlines():
        paragraph=re.sub(r'\(\s*(?:,\s*)*\)', '',paragraph)
        paragraph=' '.join(paragraph.split())
        if STRUCTURE.search(paragraph):
            continue
        start=0
        for boundary in END.finditer(paragraph):
            snippet=paragraph[start:boundary.end()].strip()
            if boundary.group()=='.' and (ABBR.search(snippet) or re.fullmatch(r'\d+\.', snippet)):
                continue
            start=boundary.end()
            words=med.WORD.findall(snippet)
            if not 6<=len(words)<=65 or not words:
                continue
            if not snippet[0].isupper() and not snippet[0].isdigit() and snippet[0] not in '«“"(':
                continue
            if re.search(r"\b(?:va|yoki|bilan|uchun|hamda|jumladan|maʼlumotlarni)\s*[.!?…]+$",snippet,re.I):
                continue
            if snippet.count('(')!=snippet.count(')') or snippet.count('[')!=snippet.count(']'):
                continue
            letters=[c for c in snippet if c.isalpha()]
            if sum('CYRILLIC' in unicodedata.name(c,'') for c in letters)>.05*len(letters):
                continue
            yield snippet, len(words)


def main():
    candidates=[]
    preserved = set()
    if len(sys.argv)>2:
        for p in Path(sys.argv[2]).glob('*.jsonl'):
            preserved.update(json.loads(line)['source_id'] for line in p.open())
    for batch in pq.ParquetFile(sys.argv[1]).iter_batches(batch_size=2048):
        for row in batch.to_pylist():
            title,raw=row.get('title') or '',row.get('text') or ''
            if len(raw)<300 or EXCLUDE.search(title) or not (row.get('url') or '').startswith('https://uz.wikipedia.org/wiki/'):
                continue
            lead=raw[:1100]
            clinical=CONTEXT.findall(lead)
            title_mark=bool(CLINICAL_TITLE.search(title) or SUBJECT.search(title))
            if not title_mark and not clinical and row['id'] not in preserved:
                continue
            title_entities=tuple(spans(title))
            disease_title=any(e['label'] in {'DISEASE','MEDICINE','PROCEDURE','TEST'} and e['text'].casefold() not in AMBIG for e in title_entities)
            lead_entities={e['text'].casefold() for e in spans(lead) if e['label'] not in {'ANATOMY','SYMPTOM'}}
            strict=row['id'] in preserved or disease_title or (title_mark and (len(clinical)>=2 or lead_entities)) or (len(clinical)>=3 and len(lead_entities)>=2)
            if not (strict or clinical):
                continue
            qs={k: len(p.findall(title))*4+len(p.findall(lead)) for k,p in med.TOPIC_PATTERNS.items()}
            topic=max(qs,key=qs.get) if max(qs.values()) else 'umumiy_tibbiyot'
            for index,(text,w) in enumerate(sentences(raw)):
                if EXCLUDE.search(text):
                    continue
                entities=list(spans(text))
                signals={x.lower() for x in CONTEXT.findall(text)}
                classes={e['label'] for e in entities}
                key=KEY.sub('',text.casefold().translate(med.APOSTROPHES))
                if len(key)<26:
                    continue
                strong=bool(classes & {'DISEASE','MEDICINE','PROCEDURE','TEST','SYMPTOM'})
                if strict and (strong or signals):
                    tier=0
                elif strict and (classes or PREDICATE.search(text)):
                    tier=1
                elif (strong and signals) or (len(signals)>=2 and bool(classes)):
                    tier=2
                else:
                    continue
                if tier>=2 and re.search(r'\b(?:futbolchi|chempionat|liga|gollar|transfer|qishloq xoʻjaligi)\b',text,re.I):
                    continue
                identifier=f"uzwiki-{row['id']}-s{index+1}"
                candidates.append((tier,hashlib.sha256(identifier.encode()).hexdigest(),key,dict(
                    id=identifier,document_id=f"uzwiki-{row['id']}",source_id=row['id'],title=title,
                    url=row['url'],source_dataset=med.SOURCE,source_revision=med.REVISION,topic=topic,
                    sentence_index=index+1,word_count=w,text=text,entities=entities,
                    annotation_method='dictionary_context_heuristics_v1',annotation_status='weak_unreviewed')))
    candidates.sort(key=lambda r:(r[0],r[1]))
    seen=set()
    chosen=[]
    tier_counts=collections.Counter()
    for tier,_salt,key,d in candidates:
        if key in seen: continue
        seen.add(key)
        chosen.append(d)
        tier_counts[tier]+=1
        d['selection_tier']=tier
        if len(chosen)==TARGET: break
    topics=collections.defaultdict(list)
    for d in chosen: topics[d['topic']].append(d)
    for topic, ds in sorted(topics.items()):
        with (OUT/f'{topic}.jsonl').open('w',encoding='utf-8') as f:
            for d in ds: f.write(json.dumps(d,ensure_ascii=False)+'\n')
    keys=[k for k in chosen[0] if k not in {'text','entities'}]
    with (OUT/'metadata.csv').open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.DictWriter(f,keys+['entity_count','text_sha256'],extrasaction='ignore',lineterminator='\n')
        writer.writeheader()
        writer.writerows(dict(d,entity_count=len(d['entities']),text_sha256=hashlib.sha256(d['text'].encode()).hexdigest()) for d in chosen)
    labels=collections.Counter(e['label'] for d in chosen for e in d['entities'])
    info=dict(target=TARGET,sentences=len(chosen),words=sum(d['word_count'] for d in chosen),
        documents=len({d['source_id'] for d in chosen}),sentences_with_entities=sum(bool(d['entities']) for d in chosen),
        label_counts=dict(labels),selection_tiers=dict(tier_counts),candidate_counts=dict(collections.Counter(t for t,*_ in candidates)),
        topics={k:len(v) for k,v in sorted(topics.items())})
    (OUT/'stats.json').write_text(json.dumps(info,ensure_ascii=False,indent=2)+'\n')
    print(info)


if __name__=='__main__': main()
