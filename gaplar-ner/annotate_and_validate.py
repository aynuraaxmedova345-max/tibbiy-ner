"""Apply the repository's medical rules and verify full sentence/metadata alignment."""
import collections
import csv
import hashlib
import json
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True
OUT = Path(__file__).resolve().parent
sys.path.insert(0, str(OUT.parent / 'annotations/tools'))
from med_annotate import LABELS, TAGSET_VERSION, annotate

WORD = re.compile(r"[^\W\d_]+(?:[ʻʼ'’\-][^\W\d_]+)*")
PUNCT = re.compile(r'[^\w]+')
APOS = str.maketrans({c:"'" for c in "ʻʼ‘’`´"})


def main():
    stats = json.loads((OUT/'stats.json').read_text())
    output, reviews, paths = [], [], {}
    ids, keys, source_ids = set(), set(), set()
    labels, topics, tiers = collections.Counter(), collections.Counter(), collections.Counter()
    for path in sorted(OUT.glob('*.jsonl')):
        if path.stem not in stats['topics']:
            continue
        rows=[]
        for line in path.open(encoding='utf-8'):
            d=json.loads(line)
            t=d['text']
            key=PUNCT.sub('', t.casefold().translate(APOS))
            assert d['id'] not in ids and key not in keys and d['topic']==path.stem
            ids.add(d['id'])
            keys.add(key)
            source_ids.add(d['source_id'])
            assert d['url'].startswith('https://uz.wikipedia.org/wiki/')
            assert len(WORD.findall(t))==d['word_count']
            tagged, ambiguous=annotate(t,title=d['title'])
            entities=[entity for entity, _flags in tagged]
            for e in ambiguous:
                assert t[e['start']:e['end']]==e['text']
                reviews.append(dict(sentence_id=d['id'], **e))
            end=0
            for e in entities:
                assert end<=e['start']<e['end']<=len(t)
                assert t[e['start']:e['end']]==e['text'] and e['label'] in LABELS
                end=e['end']
                labels[e['label']]+=1
            topics[d['topic']]+=1
            tiers[d['selection_tier']]+=1
            d.update(entities=entities,annotation_method='repository_lexicon_context_rules',
                     annotation_status='weak_unreviewed',tagset_version=TAGSET_VERSION)
            rows.append(d)
            output.append(d)
        paths[path]=rows
    assert len(output)==stats['sentences'] and dict(topics)==stats['topics']
    assert sum(r['word_count'] for r in output)==stats['words']
    assert len(source_ids)==stats['documents']
    for path,rows in paths.items():
        with path.open('w',encoding='utf-8') as f:
            for d in rows:
                f.write(json.dumps(d,ensure_ascii=False)+'\n')
    with (OUT/'review_list.jsonl').open('w',encoding='utf-8') as f:
        for row in reviews:
            f.write(json.dumps(row,ensure_ascii=False)+'\n')
    fields=[k for k in output[0] if k not in {'text','entities'}]+['entity_count','text_sha256']
    with (OUT/'metadata.csv').open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.DictWriter(f,fields,extrasaction='ignore',lineterminator='\n')
        writer.writeheader()
        writer.writerows(dict(d,entity_count=len(d['entities']),text_sha256=hashlib.sha256(d['text'].encode()).hexdigest()) for d in output)
    with (OUT/'metadata.csv').open(encoding='utf-8-sig',newline='') as f:
        meta={r['id']:r for r in csv.DictReader(f)}
    assert len(meta)==len(output)
    for d in output:
        r=meta[d['id']]
        assert r['text_sha256']==hashlib.sha256(d['text'].encode()).hexdigest()
        assert int(r['entity_count'])==len(d['entities'])
    stats.update(label_counts=dict(labels),entities=sum(labels.values()),tagset_version=TAGSET_VERSION,
                 sentences_with_entities=sum(bool(d['entities']) for d in output),ambiguous_spans=len(reviews),
                 shortfall=stats['target']-len(output))
    (OUT/'stats.json').write_text(json.dumps(stats,ensure_ascii=False,indent=2)+'\n')
    print(stats)


if __name__=='__main__':
    main()
