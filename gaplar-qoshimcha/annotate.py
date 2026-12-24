"""Annotate the selected Digitaluz sentences using the repository tagset."""
import collections
import csv
import hashlib
import json
import re
import sys
from contextlib import ExitStack
from pathlib import Path

sys.dont_write_bytecode = True
OUT = Path(__file__).resolve().parent
sys.path.insert(0, str(OUT.parent / 'annotations/tools'))
from med_annotate import LABELS, TAGSET_VERSION, annotate

APOSTROPHES = str.maketrans({c: "'" for c in "ʻʼ‘’`´"})
KEY = re.compile(r'[^\w]+')
TOPIC = re.compile(r'[a-z_]+')
IDENTIFIER = re.compile(r'\[[A-Z][A-Z_]{2,}\]|[\w.+-]+@[\w.-]+\.[a-z]+|(?:\+?998[\s()-]*)?(?:\d[\s()-]*){9,}|(?i:\bpasport|pinfl|jshshir)\b')


def normalized(text):
    return KEY.sub('', text.casefold().translate(APOSTROPHES))


def spans(text, entities):
    end = 0
    for e in entities:
        assert end <= e['start'] < e['end'] <= len(text)
        assert text[e['start']:e['end']] == e['text'] and e['label'] in LABELS
        end = e['end']


def main(source):
    baseline = OUT.parent / 'gaplar-ner'
    existing = json.loads((baseline/'stats.json').read_text())
    ids, texts, docs = set(), set(), set()
    all_labels, new_labels = collections.Counter(), collections.Counter()
    for name in existing['topics']:
        with (baseline/f'{name}.jsonl').open(encoding='utf-8') as f:
            for row in map(json.loads, f):
                assert row['id'] not in ids and normalized(row['text']) not in texts
                spans(row['text'], row['entities'])
                ids.add(row['id'])
                texts.add(normalized(row['text']))
                all_labels.update(e['label'] for e in row['entities'])
    assert len(ids) == existing['sentences'] == 21_599
    assert sum(all_labels.values()) == existing['entities']
    topics, files = collections.Counter(), {}
    num, words, review_count, with_tags = 0, 0, 0, 0
    with ExitStack() as stack:
        data = stack.enter_context(source.open(encoding='utf-8'))
        meta = stack.enter_context((OUT/'metadata.csv').open('w',encoding='utf-8-sig',newline=''))
        review_out = stack.enter_context((OUT/'review_list.jsonl').open('w',encoding='utf-8'))
        writer = None
        for row in map(json.loads, data):
            t, rid, topic = row['text'], row['id'], row['topic']
            assert row['source_dataset']=='Digitaluz/uzbek-language-corpus' and row['source']=='Tahrirchi'
            assert not IDENTIFIER.search(t)
            assert row['text_sha256'] == hashlib.sha256(t.encode()).hexdigest()
            k = normalized(t)
            assert rid not in ids and k not in texts and TOPIC.fullmatch(topic)
            ids.add(rid)
            texts.add(k)
            docs.add(row['document_id'])
            # The snapshot contains document IDs but no book title field.
            tagged, review = annotate(t)
            entities = [entity for entity, _flags in tagged]
            spans(t, entities)
            for item in review:
                assert 0 <= item['start'] < item['end'] <= len(t)
                assert t[item['start']:item['end']] == item['text']
                review_out.write(json.dumps(dict(sentence_id=rid,**item),ensure_ascii=False,separators=(',',':'))+'\n')
            review_count += len(review)
            words += row['word_count']
            with_tags += bool(entities)
            num += 1
            new_labels.update(e['label'] for e in entities)
            row.update(entities=entities, annotation_status='weak_unreviewed',
                       annotation_method='repository_lexicon_context_rules', tagset_version=TAGSET_VERSION)
            shard = topics[topic]//20_000 + 1
            name = f'{topic}-{shard:02}.jsonl'
            if name not in files:
                files[name] = stack.enter_context((OUT/name).open('w',encoding='utf-8'))
            files[name].write(json.dumps(row,ensure_ascii=False,separators=(',',':'))+'\n')
            record = {key:val for key,val in row.items() if key not in {'text','entities'}}
            record.update(entity_count=len(entities), data_file=name)
            if writer is None:
                writer = csv.DictWriter(meta,list(record),lineterminator='\n')
                writer.writeheader()
            writer.writerow(record)
            topics[topic] += 1
    assert num == 78_401 and len(ids) == len(texts) == 100_000
    all_labels.update(new_labels)
    stats = dict(tagset_version=TAGSET_VERSION, new_sentences=num, new_documents=len(docs),
                 new_words=words, new_entities=sum(new_labels.values()), new_label_counts=dict(new_labels),
                 new_sentences_with_entities=with_tags, ambiguous_spans=review_count,
                 existing_sentences=existing['sentences'], existing_entities=existing['entities'],
                 total_sentences=len(ids), total_entities=sum(all_labels.values()), total_label_counts=dict(all_labels),
                 topic_counts=dict(topics), data_files=sorted(files))
    (OUT/'stats.json').write_text(json.dumps(stats,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(stats,ensure_ascii=False),flush=True)


if __name__ == '__main__':
    main(Path(sys.argv[1]))
